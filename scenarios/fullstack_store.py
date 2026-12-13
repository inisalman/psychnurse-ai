"""Full-stack persistence, authentication, privacy isolation, and class analytics.

Wraps DemoStore (or LiveRewriteAdapter wrapping DemoStore) with:
- Salted scrypt password hashing and hashed bearer/cookie session tokens
- Strict ownership & role-based access control (student vs lecturer)
- Privacy invariant: student self-practice attempts remain strictly private
  even after the student joins a lecturer's class
- Class creation, join codes, SP1-SP4 station assignments, completion stats,
  and missed-criteria aggregation from quote-verified debriefs
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scenarios.demo_runtime import CASE_VARIATIONS, DemoStore, PROFILE, SP_SPECS, get_profile, resolve_profile_id
from scenarios.diagnosis_registry import (
    DIAGNOSIS_CATALOG_LABELS,
    detect_diagnosis_id,
    get_modular_pack,
    list_diagnosis_catalog,
)

USERNAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,39}$")
JOIN_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
TOKEN_TTL_DAYS = 14

CRITERION_LABELS = {
    "communication.non_judgemental": "Komunikasi: Tidak menghakimi",
    "communication.empathy": "Komunikasi: Empati",
    "communication.realistic_praise": "Komunikasi: Pujian realistis",
    "communication.respects_refusal": "Komunikasi: Menghormati penolakan",
    "communication.non_pressuring_empathy": "Komunikasi: Empati tanpa memaksa",
    "communication.non_shaming_support": "Komunikasi: Dukungan tanpa mempermalukan",
    "communication.verbal_deescalation": "Komunikasi: De-eskalasi verbal",
    "communication.non_confrontational": "Komunikasi: Non-konfrontatif (tidak membantah frontal)",
    "communication.non_collusion": "Komunikasi: Non-kolusi (tidak membenarkan isi waham)",
    "communication.emotion_need_validation": "Komunikasi: Validasi perasaan & kebutuhan",
    "communication.non_minimizing_empathy": "Komunikasi: Empati tanpa meremehkan",
    "sp_execution.assessment": "SP: Pengkajian",
    "sp_execution.explanation": "SP: Penjelasan",
    "sp_execution.teach_back": "SP: Teach-back (pemahaman)",
    "sp_execution.pros_cons": "SP: Keuntungan interaksi & kerugian menyendiri",
    "sp_execution.positive_aspects": "SP: Identifikasi aspek positif",
    "sp_execution.safe_boundaries": "SP: Penegasan batas aman fisik",
    "sp_execution.gentle_reality_orientation": "SP: Orientasi realita lembut",
    "sp_execution.safety_assessment": "SP: Skrining keamanan",
    "sp_execution.environment_safety_plan": "SP: Pengamanan lingkungan umum",
    "sp_execution.collaborative_safety_planning": "SP: Rencana keselamatan kolaboratif",
    "sp_execution.offer": "SP: Tawaran latihan/rencana",
    "sp_execution.willingness": "SP: Kesediaan pasien",
    "sp_execution.practice": "SP: Percobaan verbal",
    "sp_execution.plan_agreed": "SP: Kesepakatan rencana",
    "sp_execution.physical_execution": "SP: Pelaksanaan fisik",
    "sp_execution.evaluation": "SP: Evaluasi mahasiswa",
}

MISSED_STATUSES = {
    "not_met",
    "not_offered",
    "not_practiced",
    "not_agreed",
    "incorrect",
    "insufficient_evidence",
}

NON_EVALUABLE_STATUSES = {"not_applicable", "not_evaluable"}


class AuthError(Exception):
    """Raised when credentials or session token are missing or invalid (HTTP 401)."""


class ConflictError(Exception):
    """Raised on duplicate unique identifiers or revision conflicts (HTTP 409)."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hash_password(password: str, salt_hex: str | None = None) -> str:
    if not isinstance(password, str) or len(password) < 6 or len(password) > 128:
        raise ValueError("Kata sandi harus 6–128 karakter.")
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    n, r, p = 16384, 8, 1
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=32)
    return f"scrypt${n}${r}${p}${salt.hex()}${derived.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        scheme, n_s, r_s, p_s, salt_hex, expected_hex = stored.split("$")
        if scheme != "scrypt":
            return False
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n_s),
            r=int(r_s),
            p=int(p_s),
            dklen=32,
        )
        return hmac.compare_digest(derived.hex(), expected_hex)
    except (ValueError, TypeError):
        return False


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _normalize_username(username: str) -> str:
    if not isinstance(username, str):
        raise ValueError("Username harus berupa teks.")
    norm = username.strip().lower()
    if not USERNAME_RE.match(norm):
        raise ValueError("Username 3–40 karakter (huruf kecil, angka, titik, garis bawah, atau strip).")
    return norm


def _make_join_code() -> str:
    body = "".join(secrets.choice(JOIN_CODE_ALPHABET) for _ in range(6))
    return f"PSYCH-{body}"


def _extract_missed_criteria(debrief: dict | None) -> list[dict]:
    """Return list of missed student criteria from a quote-verified debrief."""
    if not isinstance(debrief, dict):
        return []
    missed: list[dict] = []
    for section in ("communication", "sp_execution"):
        block = debrief.get(section)
        if not isinstance(block, dict):
            continue
        for name, item in block.items():
            if not isinstance(item, dict):
                continue
            # willingness is patient readiness, not a missed student criterion by itself
            if section == "sp_execution" and name in {"willingness", "physical_execution"}:
                continue
            status = item.get("status")
            if status in MISSED_STATUSES:
                key = f"{section}.{name}"
                missed.append({
                    "key": key,
                    "section": section,
                    "name": name,
                    "label": CRITERION_LABELS.get(key, key),
                    "status": status,
                })
    return missed


def _variation_label(profile_id: str, variation_id: str, session: dict | None = None) -> str:
    if session and session.get("variation_label"):
        return session["variation_label"]
    try:
        prof = get_profile(profile_id)
        vars_map = prof.get("variations") or CASE_VARIATIONS
        if variation_id in vars_map:
            return vars_map[variation_id].get("label", variation_id)
    except Exception:
        pass
    return CASE_VARIATIONS.get(variation_id, {}).get("label", variation_id)


def _diagnosis_badge(profile_id: str, session: dict | None = None) -> tuple[str, str]:
    diag_id = (session or {}).get("diagnosis_id") or detect_diagnosis_id(profile_id)
    code, title = DIAGNOSIS_CATALOG_LABELS.get(diag_id, ("HAL-01", "Halusinasi Auditori"))
    return diag_id, f"{code} · {title}"


def _attempt_summary_dict(record: dict, session: dict, extra: dict | None = None) -> dict:
    debrief = session.get("debrief")
    missed = _extract_missed_criteria(debrief)
    verification = (debrief or {}).get("verification") or {}
    profile_id = session.get("profile_id", record["profile_id"])
    diag_id, diag_label = _diagnosis_badge(profile_id, session)
    out = {
        "session_id": record["session_id"],
        "owner_user_id": record["owner_user_id"],
        "context_type": record["context_type"],
        "class_id": record["class_id"],
        "assignment_id": record["assignment_id"],
        "retry_of": record["retry_of"],
        "diagnosis_id": diag_id,
        "diagnosis_label": diag_label,
        "sp": session.get("sp", record["sp"]),
        "profile_id": profile_id,
        "variation": session.get("variation", record["variation"]),
        "variation_label": _variation_label(profile_id, session.get("variation", record["variation"]), session),
        "lifecycle": (session.get("state") or {}).get("lifecycle", record["lifecycle"]),
        "revision": session.get("revision", 0),
        "turn_count": len(session.get("history") or []),
        "has_debrief": debrief is not None,
        "practice_status": (debrief or {}).get("practice_status"),
        "debrief_summary": (debrief or {}).get("summary"),
        "debrief_verified": bool(verification.get("verified")) if debrief else None,
        "missed_criteria": missed,
        "created_at": record["created_at"],
        "updated_at": record["updated_at"],
        "closed_at": record["closed_at"],
    }
    if extra:
        out.update(extra)
    return out


class FullStackStore:
    """SQLite-backed full-stack store wrapping DemoStore / LiveRewriteAdapter."""

    def __init__(self, db_path: str | Path, sim_store=None):
        self.path = str(db_path)
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.base_demo_store = DemoStore(self.path)
        self.sim_store = sim_store if sim_store is not None else self.base_demo_store
        self._init_schema()

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def _init_schema(self):
        with self.connect() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    display_name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('student', 'lecturer')),
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS auth_tokens (
                    token_hash TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS classes (
                    id TEXT PRIMARY KEY,
                    lecturer_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    join_code TEXT UNIQUE NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS class_members (
                    class_id TEXT NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
                    student_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    joined_at TEXT NOT NULL,
                    PRIMARY KEY (class_id, student_id)
                );

                CREATE TABLE IF NOT EXISTS assignments (
                    id TEXT PRIMARY KEY,
                    class_id TEXT NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
                    title TEXT NOT NULL,
                    sp TEXT NOT NULL CHECK(sp IN ('SP1', 'SP2', 'SP3', 'SP4')),
                    variation TEXT NOT NULL DEFAULT 'standard',
                    profile_id TEXT NOT NULL DEFAULT 'PSY-AH-001',
                    instructions TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS attempt_records (
                    session_id TEXT PRIMARY KEY,
                    owner_user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    context_type TEXT NOT NULL CHECK(context_type IN ('self_practice', 'class_assignment')),
                    class_id TEXT REFERENCES classes(id) ON DELETE SET NULL,
                    assignment_id TEXT REFERENCES assignments(id) ON DELETE SET NULL,
                    retry_of TEXT,
                    sp TEXT NOT NULL,
                    profile_id TEXT NOT NULL,
                    variation TEXT NOT NULL,
                    lifecycle TEXT NOT NULL DEFAULT 'active',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    closed_at TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_attempts_owner ON attempt_records(owner_user_id, updated_at DESC);
                CREATE INDEX IF NOT EXISTS idx_attempts_assignment ON attempt_records(assignment_id, context_type);
                CREATE INDEX IF NOT EXISTS idx_classes_lecturer ON classes(lecturer_id);
                """
            )

    @staticmethod
    def _public_user(row: sqlite3.Row | dict) -> dict:
        return {
            "id": row["id"],
            "username": row["username"],
            "display_name": row["display_name"],
            "role": row["role"],
            "created_at": row["created_at"],
        }

    @staticmethod
    def _learner_key(user_id: str) -> str:
        return f"user:{user_id}"

    # ------------------------------------------------------------------
    # Authentication & Accounts
    # ------------------------------------------------------------------

    def register_user(self, username: str, display_name: str, password: str, role: str = "student") -> dict:
        norm_user = _normalize_username(username)
        if not isinstance(display_name, str) or not display_name.strip() or len(display_name.strip()) > 80:
            raise ValueError("Nama tampilan wajib diisi (1–80 karakter).")
        if role not in {"student", "lecturer"}:
            raise ValueError("Peran akun harus 'student' atau 'lecturer'.")
        pw_hash = _hash_password(password)
        user_id = uuid.uuid4().hex
        now = _utc_now()
        try:
            with self.connect() as db:
                db.execute(
                    "INSERT INTO users (id, username, display_name, role, password_hash, created_at) VALUES (?,?,?,?,?,?)",
                    (user_id, norm_user, display_name.strip(), role, pw_hash, now),
                )
        except sqlite3.IntegrityError as exc:
            raise ConflictError("Username sudah terdaftar.") from exc
        return {
            "id": user_id,
            "username": norm_user,
            "display_name": display_name.strip(),
            "role": role,
            "created_at": now,
        }

    def login(self, username: str, password: str) -> dict:
        norm_user = (username or "").strip().lower()
        if not norm_user or not isinstance(password, str) or not password:
            raise AuthError("Username dan kata sandi wajib diisi.")
        with self.connect() as db:
            row = db.execute("SELECT * FROM users WHERE username = ?", (norm_user,)).fetchone()
            if not row or not _verify_password(password, row["password_hash"]):
                raise AuthError("Username atau kata sandi salah.")
            raw_token = secrets.token_urlsafe(32)
            now = datetime.now(timezone.utc)
            expires = now + timedelta(days=TOKEN_TTL_DAYS)
            db.execute(
                "INSERT INTO auth_tokens (token_hash, user_id, created_at, expires_at) VALUES (?,?,?,?)",
                (_hash_token(raw_token), row["id"], now.isoformat(), expires.isoformat()),
            )
            return {"user": self._public_user(row), "token": raw_token, "expires_at": expires.isoformat()}

    def authenticate_token(self, raw_token: str | None) -> dict:
        if not raw_token or not isinstance(raw_token, str):
            raise AuthError("Silakan masuk terlebih dahulu.")
        token_hash = _hash_token(raw_token.strip())
        now_iso = _utc_now()
        with self.connect() as db:
            row = db.execute(
                """
                SELECT u.*, t.expires_at
                FROM auth_tokens t
                JOIN users u ON u.id = t.user_id
                WHERE t.token_hash = ?
                """,
                (token_hash,),
            ).fetchone()
            if not row:
                raise AuthError("Sesi masuk tidak valid atau telah berakhir.")
            if row["expires_at"] < now_iso:
                db.execute("DELETE FROM auth_tokens WHERE token_hash = ?", (token_hash,))
                raise AuthError("Sesi masuk telah kedaluwarsa. Silakan masuk kembali.")
            return self._public_user(row)

    def logout(self, raw_token: str | None) -> None:
        if not raw_token:
            return
        with self.connect() as db:
            db.execute("DELETE FROM auth_tokens WHERE token_hash = ?", (_hash_token(raw_token.strip()),))

    # ------------------------------------------------------------------
    # Classes & Assignments
    # ------------------------------------------------------------------

    def create_class(self, lecturer: dict, name: str, description: str = "") -> dict:
        if lecturer["role"] != "lecturer":
            raise PermissionError("Hanya akun dosen yang dapat membuat kelas.")
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
            raise ValueError("Nama kelas wajib diisi (1–100 karakter).")
        desc = (description or "").strip()[:400]
        class_id = uuid.uuid4().hex
        now = _utc_now()
        with self.connect() as db:
            join_code = None
            for _ in range(10):
                candidate = _make_join_code()
                if not db.execute("SELECT 1 FROM classes WHERE join_code = ?", (candidate,)).fetchone():
                    join_code = candidate
                    break
            if not join_code:
                raise RuntimeError("Gagal menghasilkan kode kelas unik.")
            db.execute(
                "INSERT INTO classes (id, lecturer_id, name, description, join_code, created_at) VALUES (?,?,?,?,?,?)",
                (class_id, lecturer["id"], name.strip(), desc, join_code, now),
            )
        return {
            "id": class_id,
            "lecturer_id": lecturer["id"],
            "name": name.strip(),
            "description": desc,
            "join_code": join_code,
            "created_at": now,
        }

    def list_lecturer_classes(self, lecturer: dict) -> list[dict]:
        if lecturer["role"] != "lecturer":
            raise PermissionError("Hanya akun dosen yang dapat mengakses daftar kelas dosen.")
        with self.connect() as db:
            rows = db.execute(
                """
                SELECT c.*,
                    (SELECT COUNT(*) FROM class_members cm WHERE cm.class_id = c.id) AS student_count,
                    (SELECT COUNT(*) FROM assignments a WHERE a.class_id = c.id) AS assignment_count
                FROM classes c
                WHERE c.lecturer_id = ?
                ORDER BY c.created_at DESC
                """,
                (lecturer["id"],),
            ).fetchall()
            return [dict(r) for r in rows]

    def join_class(self, student: dict, join_code: str) -> dict:
        if student["role"] != "student":
            raise PermissionError("Hanya akun mahasiswa yang dapat bergabung ke kelas.")
        code = (join_code or "").strip().upper()
        if not code:
            raise ValueError("Kode kelas wajib diisi.")
        with self.connect() as db:
            cls = db.execute(
                """
                SELECT c.*, u.display_name AS lecturer_name
                FROM classes c
                JOIN users u ON u.id = c.lecturer_id
                WHERE c.join_code = ?
                """,
                (code,),
            ).fetchone()
            if not cls:
                raise LookupError("Kode kelas tidak ditemukan.")
            now = _utc_now()
            db.execute(
                "INSERT OR IGNORE INTO class_members (class_id, student_id, joined_at) VALUES (?,?,?)",
                (cls["id"], student["id"], now),
            )
            return {
                "id": cls["id"],
                "name": cls["name"],
                "description": cls["description"],
                "join_code": cls["join_code"],
                "lecturer_name": cls["lecturer_name"],
                "privacy_notice": "Riwayat latihan mandiri Anda tetap pribadi dan tidak dibagikan ke dosen kelas ini.",
            }

    def create_assignment(
        self,
        lecturer: dict,
        class_id: str,
        title: str,
        sp: str = "SP1",
        variation: str = "standard",
        instructions: str = "",
        profile_id: str = "PSY-AH-001",
        diagnosis_id: str | None = None,
    ) -> dict:
        if lecturer["role"] != "lecturer":
            raise PermissionError("Hanya akun dosen yang dapat membuat penugasan.")
        if sp not in SP_SPECS:
            raise ValueError("Sesi SP tidak dikenal.")
        resolved_pid = resolve_profile_id(
            profile_id=None if (profile_id == "PSY-AH-001" and diagnosis_id) else profile_id,
            diagnosis_id=diagnosis_id,
        )
        profile = get_profile(resolved_pid)
        diag_id, diag_label = _diagnosis_badge(resolved_pid)
        pack = get_modular_pack(diag_id)
        vars_map = (profile.get("variations") or CASE_VARIATIONS) if pack is not None else CASE_VARIATIONS
        if variation not in vars_map:
            raise ValueError("Variasi kasus tidak dikenal.")
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 120:
            raise ValueError("Judul penugasan wajib diisi (1–120 karakter).")
        instr = (instructions or "").strip()[:500]
        with self.connect() as db:
            cls = db.execute("SELECT * FROM classes WHERE id = ?", (class_id,)).fetchone()
            if not cls:
                raise LookupError("Kelas tidak ditemukan.")
            if cls["lecturer_id"] != lecturer["id"]:
                raise PermissionError("Anda tidak berwenang mengelola kelas ini.")
            asg_id = uuid.uuid4().hex
            now = _utc_now()
            db.execute(
                """
                INSERT INTO assignments (id, class_id, title, sp, variation, profile_id, instructions, created_at)
                VALUES (?,?,?,?,?,?,?,?)
                """,
                (asg_id, class_id, title.strip(), sp, variation, resolved_pid, instr, now),
            )
            return {
                "id": asg_id,
                "class_id": class_id,
                "title": title.strip(),
                "diagnosis_id": diag_id,
                "diagnosis_label": diag_label,
                "sp": sp,
                "variation": variation,
                "variation_label": vars_map[variation]["label"],
                "profile_id": resolved_pid,
                "instructions": instr,
                "created_at": now,
            }

    def list_student_classes(self, student: dict) -> list[dict]:
        if student["role"] != "student":
            raise PermissionError("Daftar kelas mahasiswa hanya untuk akun mahasiswa.")
        with self.connect() as db:
            classes = db.execute(
                """
                SELECT c.*, u.display_name AS lecturer_name, cm.joined_at
                FROM class_members cm
                JOIN classes c ON c.id = cm.class_id
                JOIN users u ON u.id = c.lecturer_id
                WHERE cm.student_id = ?
                ORDER BY cm.joined_at DESC
                """,
                (student["id"],),
            ).fetchall()
            out: list[dict] = []
            for cls in classes:
                asgs = db.execute(
                    "SELECT * FROM assignments WHERE class_id = ? ORDER BY created_at DESC",
                    (cls["id"],),
                ).fetchall()
                asg_list: list[dict] = []
                for asg in asgs:
                    attempts = db.execute(
                        """
                        SELECT * FROM attempt_records
                        WHERE owner_user_id = ? AND context_type = 'class_assignment' AND assignment_id = ?
                        ORDER BY updated_at DESC
                        """,
                        (student["id"], asg["id"]),
                    ).fetchall()
                    status = "not_started"
                    latest_id = None
                    latest_practice_status = None
                    if attempts:
                        latest_id = attempts[0]["session_id"]
                        has_closed = any(a["lifecycle"] == "closed" for a in attempts)
                        status = "completed" if has_closed else "in_progress"
                        sess = self._load_session_raw(db, latest_id)
                        if sess and sess.get("debrief"):
                            latest_practice_status = sess["debrief"].get("practice_status")
                    asg_diag_id, asg_diag_label = _diagnosis_badge(asg["profile_id"])
                    asg_list.append({
                        "id": asg["id"],
                        "class_id": asg["class_id"],
                        "title": asg["title"],
                        "diagnosis_id": asg_diag_id,
                        "diagnosis_label": asg_diag_label,
                        "sp": asg["sp"],
                        "variation": asg["variation"],
                        "variation_label": _variation_label(asg["profile_id"], asg["variation"]),
                        "profile_id": asg["profile_id"],
                        "instructions": asg["instructions"],
                        "created_at": asg["created_at"],
                        "student_status": status,
                        "attempt_count": len(attempts),
                        "latest_session_id": latest_id,
                        "latest_practice_status": latest_practice_status,
                    })
                out.append({
                    "id": cls["id"],
                    "name": cls["name"],
                    "description": cls["description"],
                    "join_code": cls["join_code"],
                    "lecturer_name": cls["lecturer_name"],
                    "joined_at": cls["joined_at"],
                    "assignments": asg_list,
                })
            return out

    # ------------------------------------------------------------------
    # Attempts (Self-Practice & Class Assignment)
    # ------------------------------------------------------------------

    def _load_session_raw(self, db: sqlite3.Connection, session_id: str) -> dict | None:
        row = db.execute("SELECT data FROM sessions WHERE id = ?", (session_id,)).fetchone()
        return json.loads(row["data"]) if row else None

    def _sync_session_data(self, session: dict) -> None:
        """Persist session JSON back to DemoStore table (preserves optional LLM rewrites)."""
        with self.connect() as db:
            db.execute("UPDATE sessions SET data = ? WHERE id = ?", (json.dumps(session), session["id"]))

    def create_attempt(
        self,
        user: dict,
        *,
        sp: str = "SP1",
        variation: str = "standard",
        profile_id: str = "PSY-AH-001",
        diagnosis_id: str | None = None,
        assignment_id: str | None = None,
    ) -> dict:
        context_type = "self_practice"
        class_id = None
        asg_meta = None
        resolved_pid = resolve_profile_id(
            profile_id=None if (profile_id == "PSY-AH-001" and diagnosis_id) else profile_id,
            diagnosis_id=diagnosis_id,
        )

        if assignment_id:
            if user["role"] != "student":
                raise PermissionError("Hanya mahasiswa yang dapat memulai percobaan tugas kelas.")
            with self.connect() as db:
                asg = db.execute(
                    """
                    SELECT a.*, c.name AS class_name
                    FROM assignments a
                    JOIN classes c ON c.id = a.class_id
                    WHERE a.id = ?
                    """,
                    (assignment_id,),
                ).fetchone()
                if not asg:
                    raise LookupError("Penugasan tidak ditemukan.")
                member = db.execute(
                    "SELECT 1 FROM class_members WHERE class_id = ? AND student_id = ?",
                    (asg["class_id"], user["id"]),
                ).fetchone()
                if not member:
                    raise PermissionError("Anda belum bergabung di kelas untuk penugasan ini.")
                context_type = "class_assignment"
                class_id = asg["class_id"]
                sp = asg["sp"]
                variation = asg["variation"]
                resolved_pid = asg["profile_id"]
                asg_meta = {"class_name": asg["class_name"], "assignment_title": asg["title"]}

        session = self.sim_store.create(
            self._learner_key(user["id"]),
            sp=sp,
            profile_id=resolved_pid,
            variation=variation,
        )
        now = _utc_now()
        with self.connect() as db:
            db.execute(
                """
                INSERT INTO attempt_records (
                    session_id, owner_user_id, context_type, class_id, assignment_id,
                    retry_of, sp, profile_id, variation, lifecycle, created_at, updated_at, closed_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    session["id"],
                    user["id"],
                    context_type,
                    class_id,
                    assignment_id,
                    None,
                    session["sp"],
                    session["profile_id"],
                    session["variation"],
                    session["state"]["lifecycle"],
                    now,
                    now,
                    None,
                ),
            )
            record = dict(db.execute("SELECT * FROM attempt_records WHERE session_id = ?", (session["id"],)).fetchone())

        return {
            "attempt": _attempt_summary_dict(record, session, asg_meta),
            "session": session,
        }

    def list_my_attempts(
        self,
        user: dict,
        *,
        context_type: str | None = None,
        sp: str | None = None,
    ) -> list[dict]:
        clauses = ["ar.owner_user_id = ?"]
        params: list[str] = [user["id"]]
        if context_type in {"self_practice", "class_assignment"}:
            clauses.append("ar.context_type = ?")
            params.append(context_type)
        if sp in SP_SPECS:
            clauses.append("ar.sp = ?")
            params.append(sp)
        where_sql = " AND ".join(clauses)
        with self.connect() as db:
            rows = db.execute(
                f"""
                SELECT ar.*, c.name AS class_name, a.title AS assignment_title
                FROM attempt_records ar
                LEFT JOIN classes c ON c.id = ar.class_id
                LEFT JOIN assignments a ON a.id = ar.assignment_id
                WHERE {where_sql}
                ORDER BY ar.updated_at DESC
                """,
                params,
            ).fetchall()
            out: list[dict] = []
            for row in rows:
                sess = self._load_session_raw(db, row["session_id"])
                if not sess:
                    continue
                extra = {
                    "class_name": row["class_name"],
                    "assignment_title": row["assignment_title"],
                }
                out.append(_attempt_summary_dict(dict(row), sess, extra))
            return out

    def get_attempt(self, user: dict, session_id: str) -> dict:
        with self.connect() as db:
            row = db.execute(
                """
                SELECT ar.*,
                       u.display_name AS owner_display_name,
                       u.username AS owner_username,
                       c.name AS class_name,
                       c.lecturer_id AS class_lecturer_id,
                       a.title AS assignment_title
                FROM attempt_records ar
                JOIN users u ON u.id = ar.owner_user_id
                LEFT JOIN classes c ON c.id = ar.class_id
                LEFT JOIN assignments a ON a.id = ar.assignment_id
                WHERE ar.session_id = ?
                """,
                (session_id,),
            ).fetchone()
            if not row:
                raise LookupError("Percobaan tidak ditemukan.")

            is_owner = row["owner_user_id"] == user["id"]
            if not is_owner:
                if user["role"] != "lecturer":
                    raise PermissionError("Anda hanya dapat mengakses riwayat latihan milik Anda sendiri.")
                if row["context_type"] != "class_assignment":
                    raise PermissionError("Riwayat latihan mandiri mahasiswa bersifat pribadi dan tidak dapat diakses dosen.")
                if row["class_lecturer_id"] != user["id"]:
                    raise PermissionError("Anda tidak berwenang mengakses percobaan dari kelas lain.")

            sess = self._load_session_raw(db, session_id)
            if not sess:
                raise LookupError("Data sesi percobaan tidak ditemukan.")

            extra = {
                "owner_display_name": row["owner_display_name"],
                "owner_username": row["owner_username"],
                "class_name": row["class_name"],
                "assignment_title": row["assignment_title"],
                "read_only": not is_owner,
            }
            return {
                "attempt": _attempt_summary_dict(dict(row), sess, extra),
                "session": sess,
            }

    def act_on_attempt(
        self,
        user: dict,
        session_id: str,
        *,
        revision: int,
        request_id: str,
        kind: str,
        message: str = "",
        sp: str | None = None,
    ) -> dict:
        with self.connect() as db:
            row = db.execute(
                """
                SELECT ar.*, c.name AS class_name, a.title AS assignment_title
                FROM attempt_records ar
                LEFT JOIN classes c ON c.id = ar.class_id
                LEFT JOIN assignments a ON a.id = ar.assignment_id
                WHERE ar.session_id = ?
                """,
                (session_id,),
            ).fetchone()
            if not row:
                raise LookupError("Percobaan tidak ditemukan.")
            if row["owner_user_id"] != user["id"]:
                raise PermissionError("Hanya pemilik percobaan yang dapat menjalankan aksi pada sesi ini.")
            record = dict(row)

        try:
            result = self.sim_store.action(
                session_id,
                self._learner_key(user["id"]),
                revision,
                request_id,
                kind,
                message=message,
                sp=sp,
            )
        except ValueError as exc:
            if "telah berubah" in str(exc):
                raise ConflictError(str(exc)) from exc
            raise

        session = result["session"]
        # Persist any rewritten patient text (if LiveRewriteAdapter modified it)
        if result.get("rewrite_meta") and result["rewrite_meta"].get("mode") == "llm_rewrite":
            self._sync_session_data(session)

        now = _utc_now()
        new_sid = session["id"]
        with self.connect() as db:
            if new_sid != session_id:
                # retry_same or try_variation spawned a new independent session!
                # Preserve ownership & context (self_practice stays private; assignment retry stays linked).
                db.execute(
                    """
                    INSERT OR IGNORE INTO attempt_records (
                        session_id, owner_user_id, context_type, class_id, assignment_id,
                        retry_of, sp, profile_id, variation, lifecycle, created_at, updated_at, closed_at
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        new_sid,
                        record["owner_user_id"],
                        record["context_type"],
                        record["class_id"],
                        record["assignment_id"],
                        session_id,
                        session["sp"],
                        session["profile_id"],
                        session.get("variation", record["variation"]),
                        session["state"]["lifecycle"],
                        now,
                        now,
                        None,
                    ),
                )
            else:
                lifecycle = session["state"]["lifecycle"]
                closed_at = record["closed_at"]
                if lifecycle == "closed" and not closed_at:
                    closed_at = now
                db.execute(
                    """
                    UPDATE attempt_records
                    SET sp = ?, variation = ?, lifecycle = ?, updated_at = ?, closed_at = ?
                    WHERE session_id = ?
                    """,
                    (
                        session["sp"],
                        session.get("variation", record["variation"]),
                        lifecycle,
                        now,
                        closed_at,
                        session_id,
                    ),
                )
            updated_row = dict(
                db.execute(
                    """
                    SELECT ar.*, c.name AS class_name, a.title AS assignment_title
                    FROM attempt_records ar
                    LEFT JOIN classes c ON c.id = ar.class_id
                    LEFT JOIN assignments a ON a.id = ar.assignment_id
                    WHERE ar.session_id = ?
                    """,
                    (new_sid,),
                ).fetchone()
            )

        extra = {
            "class_name": updated_row["class_name"],
            "assignment_title": updated_row["assignment_title"],
        }
        return {
            **result,
            "attempt": _attempt_summary_dict(updated_row, session, extra),
        }

    # ------------------------------------------------------------------
    # Lecturer Analytics (Strictly Scoped to class_assignment Only)
    # ------------------------------------------------------------------

    def get_lecturer_class_overview(self, lecturer: dict, class_id: str) -> dict:
        if lecturer["role"] != "lecturer":
            raise PermissionError("Hanya dosen yang dapat melihat ringkasan kelas.")
        with self.connect() as db:
            cls = db.execute("SELECT * FROM classes WHERE id = ?", (class_id,)).fetchone()
            if not cls:
                raise LookupError("Kelas tidak ditemukan.")
            if cls["lecturer_id"] != lecturer["id"]:
                raise PermissionError("Anda tidak berwenang melihat data kelas ini.")

            members = db.execute(
                """
                SELECT u.id, u.username, u.display_name, cm.joined_at
                FROM class_members cm
                JOIN users u ON u.id = cm.student_id
                WHERE cm.class_id = ?
                ORDER BY u.display_name ASC
                """,
                (class_id,),
            ).fetchall()
            member_list = [dict(m) for m in members]
            enrolled_count = len(member_list)

            assignments = db.execute(
                "SELECT * FROM assignments WHERE class_id = ? ORDER BY created_at DESC",
                (class_id,),
            ).fetchall()

            class_missed_totals: dict[str, dict] = {}
            class_evaluated_attempts = 0
            assignment_views: list[dict] = []

            for asg in assignments:
                # CRITICAL PRIVACY INVARIANT:
                # ONLY select attempts explicitly bound to context_type='class_assignment' AND this assignment_id!
                attempt_rows = db.execute(
                    """
                    SELECT ar.*, u.display_name AS student_name, u.username AS student_username
                    FROM attempt_records ar
                    JOIN users u ON u.id = ar.owner_user_id
                    WHERE ar.context_type = 'class_assignment'
                      AND ar.class_id = ?
                      AND ar.assignment_id = ?
                    ORDER BY ar.updated_at DESC
                    """,
                    (class_id, asg["id"]),
                ).fetchall()

                attempts_by_student: dict[str, list[dict]] = {}
                attempt_summaries: list[dict] = []
                missed_map: dict[str, dict] = {}
                closed_attempts_count = 0

                for arow in attempt_rows:
                    sess = self._load_session_raw(db, arow["session_id"])
                    if not sess:
                        continue
                    summary = _attempt_summary_dict(
                        dict(arow),
                        sess,
                        {
                            "student_name": arow["student_name"],
                            "student_username": arow["student_username"],
                            "class_name": cls["name"],
                            "assignment_title": asg["title"],
                        },
                    )
                    attempt_summaries.append(summary)
                    attempts_by_student.setdefault(arow["owner_user_id"], []).append(summary)

                    if summary["lifecycle"] == "closed" and sess.get("debrief"):
                        closed_attempts_count += 1
                        class_evaluated_attempts += 1
                        for m in summary["missed_criteria"]:
                            for bucket in (missed_map, class_missed_totals):
                                entry = bucket.setdefault(
                                    m["key"],
                                    {
                                        "key": m["key"],
                                        "section": m["section"],
                                        "label": m["label"],
                                        "missed_count": 0,
                                        "statuses": {},
                                    },
                                )
                                entry["missed_count"] += 1
                                entry["statuses"][m["status"]] = entry["statuses"].get(m["status"], 0) + 1

                student_progress: list[dict] = []
                started_students = 0
                completed_students = 0
                for member in member_list:
                    st_attempts = attempts_by_student.get(member["id"], [])
                    if not st_attempts:
                        st_status = "not_started"
                        latest = None
                    else:
                        started_students += 1
                        has_closed = any(x["lifecycle"] == "closed" for x in st_attempts)
                        if has_closed:
                            completed_students += 1
                            st_status = "completed"
                        else:
                            st_status = "in_progress"
                        latest = st_attempts[0]
                    student_progress.append({
                        "student_id": member["id"],
                        "display_name": member["display_name"],
                        "username": member["username"],
                        "status": st_status,
                        "attempt_count": len(st_attempts),
                        "latest_session_id": latest["session_id"] if latest else None,
                        "latest_practice_status": latest["practice_status"] if latest else None,
                        "latest_summary": latest["debrief_summary"] if latest else None,
                        "latest_updated_at": latest["updated_at"] if latest else None,
                    })

                missed_ranked = sorted(
                    [
                        {
                            **v,
                            "evaluated_attempts": closed_attempts_count,
                            "missed_rate": round(v["missed_count"] / closed_attempts_count, 3) if closed_attempts_count else 0.0,
                        }
                        for v in missed_map.values()
                    ],
                    key=lambda x: (-x["missed_count"], x["key"]),
                )

                asg_diag_id, asg_diag_label = _diagnosis_badge(asg["profile_id"])
                assignment_views.append({
                    "id": asg["id"],
                    "class_id": asg["class_id"],
                    "title": asg["title"],
                    "diagnosis_id": asg_diag_id,
                    "diagnosis_label": asg_diag_label,
                    "sp": asg["sp"],
                    "profile_id": asg["profile_id"],
                    "variation": asg["variation"],
                    "variation_label": _variation_label(asg["profile_id"], asg["variation"]),
                    "instructions": asg["instructions"],
                    "created_at": asg["created_at"],
                    "enrolled_count": enrolled_count,
                    "started_students_count": started_students,
                    "completed_students_count": completed_students,
                    "completion_rate": round(completed_students / enrolled_count, 3) if enrolled_count else 0.0,
                    "total_attempts": len(attempt_summaries),
                    "closed_attempts": closed_attempts_count,
                    "missed_criteria": missed_ranked,
                    "student_progress": student_progress,
                    "attempts": attempt_summaries,
                })

            overall_missed = sorted(
                [
                    {
                        **v,
                        "evaluated_attempts": class_evaluated_attempts,
                        "missed_rate": round(v["missed_count"] / class_evaluated_attempts, 3) if class_evaluated_attempts else 0.0,
                    }
                    for v in class_missed_totals.values()
                ],
                key=lambda x: (-x["missed_count"], x["key"]),
            )

            return {
                "class": dict(cls),
                "enrolled_count": enrolled_count,
                "students": member_list,
                "assignments": assignment_views,
                "overall_missed_criteria": overall_missed,
                "privacy_boundary": "Hanya percobaan dari penugasan kelas yang ditampilkan; latihan mandiri mahasiswa tetap pribadi.",
            }

    # ------------------------------------------------------------------
    # Optional Demo Seed
    # ------------------------------------------------------------------

    def seed_demo_data(self) -> dict:
        """Idempotently seed local demo accounts (1 lecturer, 2 students, 1 class, 1 SP1 assignment)."""
        with self.connect() as db:
            existing = db.execute("SELECT 1 FROM users WHERE username = 'dosen.salman'").fetchone()
            if existing:
                cls = db.execute("SELECT join_code FROM classes LIMIT 1").fetchone()
                return {
                    "seeded": False,
                    "lecturer": "dosen.salman / demo1234",
                    "students": ["mhs.ayu / demo1234", "mhs.bima / demo1234"],
                    "join_code": cls["join_code"] if cls else None,
                }
        lecturer = self.register_user("dosen.salman", "Ns. Salman Al Farisi, S.Kep", "demo1234", role="lecturer")
        s1 = self.register_user("mhs.ayu", "Ayu Kartika", "demo1234", role="student")
        s2 = self.register_user("mhs.bima", "Bima Pratama", "demo1234", role="student")
        cls = self.create_class(
            lecturer,
            "Praktikum Keperawatan Jiwa — Kelas A",
            "Stasiun komunikasi terapeutik pasien halusinasi auditori (SP1–SP4).",
        )
        self.join_class(s1, cls["join_code"])
        self.join_class(s2, cls["join_code"])
        self.create_assignment(
            lecturer,
            cls["id"],
            "Tugas 1: Pengkajian & Menghardik (SP1 Ardi)",
            sp="SP1",
            variation="standard",
            instructions="Lakukan pengkajian halusinasi, ajarkan teknik menghardik, pandu percobaan verbal, dan evaluasi respons pasien.",
        )
        return {
            "seeded": True,
            "lecturer": "dosen.salman / demo1234",
            "students": ["mhs.ayu / demo1234", "mhs.bima / demo1234"],
            "join_code": cls["join_code"],
        }
