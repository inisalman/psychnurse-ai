"""Full-stack portal persistence: accounts, private student attempts, classes, and assignments.

Privacy invariants enforced at the data layer:
1. Students can only read, list, act on, or retry their own attempts.
2. Independent student practice (`context_type == 'independent'`) is strictly private:
   joining a class never exposes independent attempts to any lecturer.
3. Lecturers can only inspect classes they own, assignments they created in those classes,
   and attempts explicitly started under those assignments (`context_type == 'assignment'`).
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

from scenarios.demo_runtime import CASE_VARIATIONS, DemoStore, SP_SPECS

VALID_ROLES = {"student", "lecturer"}
VALID_SPS = {"SP1", "SP2", "SP3", "SP4"}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
JOIN_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
TOKEN_TTL_DAYS = 7
PBKDF2_ITERATIONS = 200_000

MISSED_STATUSES = {
    "not_met",
    "not_offered",
    "not_practiced",
    "insufficient_evidence",
    "partial",
}

CRITERION_LABELS = {
    "communication.non_judgemental": "Komunikasi: Tidak menghakimi",
    "communication.empathy": "Komunikasi: Empati",
    "communication.respects_refusal": "Komunikasi: Menghormati penolakan",
    "sp_execution.assessment": "SP: Pengkajian",
    "sp_execution.explanation": "SP: Penjelasan",
    "sp_execution.teach_back": "SP: Teach-back",
    "sp_execution.offer": "SP: Tawaran latihan",
    "sp_execution.willingness": "SP: Kesediaan pasien",
    "sp_execution.practice": "SP: Percobaan verbal",
    "sp_execution.plan_agreed": "SP: Kesepakatan rencana",
    "sp_execution.physical_execution": "SP: Pelaksanaan fisik",
    "sp_execution.evaluation": "SP: Evaluasi mahasiswa",
}

PRIVACY_NOTICE_JOIN = (
    "Riwayat latihan mandiri Anda tetap bersifat pribadi. "
    "Dosen hanya dapat melihat percobaan yang dimulai dari penugasan kelas."
)


class PortalError(Exception):
    status_code = 400


class ValidationError(PortalError):
    status_code = 400


class AuthError(PortalError):
    status_code = 401


class ForbiddenError(PortalError):
    status_code = 403


class NotFoundError(PortalError):
    status_code = 404


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _hash_password(password: str, salt_hex: str) -> str:
    derived = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt_hex),
        PBKDF2_ITERATIONS,
    )
    return derived.hex()


def _extract_missed_criteria(debrief: dict | None) -> list[dict]:
    if not isinstance(debrief, dict):
        return []
    missed = []
    for section in ("communication", "sp_execution"):
        block = debrief.get(section)
        if not isinstance(block, dict):
            continue
        for key, item in block.items():
            if not isinstance(item, dict):
                continue
            status = item.get("status")
            if status in MISSED_STATUSES:
                full_key = f"{section}.{key}"
                missed.append(
                    {
                        "key": full_key,
                        "label": CRITERION_LABELS.get(full_key, full_key),
                        "status": status,
                    }
                )
    return missed


def _extract_evaluated_criteria(debrief: dict | None) -> list[str]:
    if not isinstance(debrief, dict):
        return []
    keys = []
    for section in ("communication", "sp_execution"):
        block = debrief.get(section)
        if not isinstance(block, dict):
            continue
        for key, item in block.items():
            if not isinstance(item, dict):
                continue
            if item.get("status") not in {None, "not_applicable", "not_evaluable"}:
                keys.append(f"{section}.{key}")
    return keys


class PortalStore:
    """SQLite-backed store for PsychNurse accounts, private attempts, and campus classes."""

    def __init__(self, db_path: str | Path, runtime=None):
        self.path = str(db_path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.base_store = DemoStore(self.path)
        self.runtime = runtime if runtime is not None else self.base_store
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
                CREATE TABLE IF NOT EXISTS portal_users (
                    id TEXT PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('student', 'lecturer')),
                    password_salt TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS portal_tokens (
                    token_hash TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL REFERENCES portal_users(id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS portal_classes (
                    id TEXT PRIMARY KEY,
                    lecturer_id TEXT NOT NULL REFERENCES portal_users(id),
                    name TEXT NOT NULL,
                    term TEXT NOT NULL DEFAULT '',
                    join_code TEXT UNIQUE NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS portal_enrollments (
                    class_id TEXT NOT NULL REFERENCES portal_classes(id) ON DELETE CASCADE,
                    student_id TEXT NOT NULL REFERENCES portal_users(id) ON DELETE CASCADE,
                    joined_at TEXT NOT NULL,
                    PRIMARY KEY (class_id, student_id)
                );

                CREATE TABLE IF NOT EXISTS portal_assignments (
                    id TEXT PRIMARY KEY,
                    class_id TEXT NOT NULL REFERENCES portal_classes(id) ON DELETE CASCADE,
                    lecturer_id TEXT NOT NULL REFERENCES portal_users(id),
                    title TEXT NOT NULL,
                    sp TEXT NOT NULL CHECK(sp IN ('SP1', 'SP2', 'SP3', 'SP4')),
                    variation TEXT NOT NULL DEFAULT 'standard',
                    instructions TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS portal_attempt_meta (
                    session_id TEXT PRIMARY KEY,
                    owner_user_id TEXT NOT NULL REFERENCES portal_users(id),
                    context_type TEXT NOT NULL CHECK(context_type IN ('independent', 'assignment')),
                    class_id TEXT REFERENCES portal_classes(id),
                    assignment_id TEXT REFERENCES portal_assignments(id),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_attempt_owner ON portal_attempt_meta(owner_user_id, updated_at DESC);
                CREATE INDEX IF NOT EXISTS idx_attempt_assignment ON portal_attempt_meta(assignment_id, context_type);
                """
            )

    @staticmethod
    def _public_user(row: sqlite3.Row) -> dict:
        return {
            "id": row["id"],
            "email": row["email"],
            "full_name": row["full_name"],
            "role": row["role"],
            "created_at": row["created_at"],
        }

    # --- Authentication ---

    def register_user(self, email: str, password: str, full_name: str, role: str) -> dict:
        if not isinstance(email, str) or not EMAIL_RE.match(email.strip()):
            raise ValidationError("Format email tidak valid.")
        if not isinstance(password, str) or len(password) < 8 or len(password) > 128:
            raise ValidationError("Kata sandi harus terdiri dari 8 sampai 128 karakter.")
        if not isinstance(full_name, str) or not full_name.strip() or len(full_name.strip()) > 80:
            raise ValidationError("Nama lengkap wajib diisi (maksimal 80 karakter).")
        if role not in VALID_ROLES:
            raise ValidationError("Peran akun harus 'student' atau 'lecturer'.")

        norm_email = email.strip().lower()
        clean_name = full_name.strip()
        salt = secrets.token_hex(16)
        pw_hash = _hash_password(password, salt)
        uid = uuid.uuid4().hex
        now = _iso(_utc_now())

        try:
            with self.connect() as db:
                db.execute(
                    """
                    INSERT INTO portal_users (id, email, full_name, role, password_salt, password_hash, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (uid, norm_email, clean_name, role, salt, pw_hash, now),
                )
        except sqlite3.IntegrityError as exc:
            raise ValidationError("Email sudah terdaftar. Silakan masuk dengan akun tersebut.") from exc

        return {
            "id": uid,
            "email": norm_email,
            "full_name": clean_name,
            "role": role,
            "created_at": now,
        }

    def login_user(self, email: str, password: str) -> tuple[dict, str]:
        if not isinstance(email, str) or not isinstance(password, str):
            raise AuthError("Email dan kata sandi wajib diisi.")
        norm_email = email.strip().lower()
        with self.connect() as db:
            row = db.execute("SELECT * FROM portal_users WHERE email = ?", (norm_email,)).fetchone()
            if not row:
                raise AuthError("Email atau kata sandi tidak sesuai.")
            computed = _hash_password(password, row["password_salt"])
            if not hmac.compare_digest(computed, row["password_hash"]):
                raise AuthError("Email atau kata sandi tidak sesuai.")
            raw_token = secrets.token_urlsafe(32)
            now = _utc_now()
            expires = now + timedelta(days=TOKEN_TTL_DAYS)
            db.execute(
                "INSERT INTO portal_tokens (token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
                (_hash_token(raw_token), row["id"], _iso(now), _iso(expires)),
            )
            return self._public_user(row), raw_token

    def authenticate(self, raw_token: str | None) -> dict | None:
        if not raw_token or not isinstance(raw_token, str):
            return None
        token_hash = _hash_token(raw_token)
        now_iso = _iso(_utc_now())
        with self.connect() as db:
            row = db.execute(
                """
                SELECT u.*, t.expires_at
                FROM portal_tokens t
                JOIN portal_users u ON u.id = t.user_id
                WHERE t.token_hash = ?
                """,
                (token_hash,),
            ).fetchone()
            if not row:
                return None
            if row["expires_at"] <= now_iso:
                db.execute("DELETE FROM portal_tokens WHERE token_hash = ?", (token_hash,))
                return None
            return self._public_user(row)

    def logout(self, raw_token: str | None) -> None:
        if not raw_token:
            return
        with self.connect() as db:
            db.execute("DELETE FROM portal_tokens WHERE token_hash = ?", (_hash_token(raw_token),))

    # --- Classes & Assignments ---

    def _generate_join_code(self, db: sqlite3.Connection) -> str:
        for _ in range(20):
            code = "KLS-" + "".join(secrets.choice(JOIN_CODE_ALPHABET) for _ in range(6))
            exists = db.execute("SELECT 1 FROM portal_classes WHERE join_code = ?", (code,)).fetchone()
            if not exists:
                return code
        raise PortalError("Gagal membuat kode kelas unik. Coba lagi.")

    def create_class(self, user: dict, name: str, term: str = "") -> dict:
        if user["role"] != "lecturer":
            raise ForbiddenError("Hanya akun dosen yang dapat membuat kelas.")
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
            raise ValidationError("Nama kelas wajib diisi (maksimal 100 karakter).")
        clean_term = (term or "").strip()[:60]
        class_id = uuid.uuid4().hex
        now = _iso(_utc_now())

        with self.connect() as db:
            join_code = self._generate_join_code(db)
            db.execute(
                """
                INSERT INTO portal_classes (id, lecturer_id, name, term, join_code, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (class_id, user["id"], name.strip(), clean_term, join_code, now),
            )
        return {
            "id": class_id,
            "lecturer_id": user["id"],
            "name": name.strip(),
            "term": clean_term,
            "join_code": join_code,
            "created_at": now,
            "enrolled_count": 0,
            "assignments": [],
        }

    def create_assignment(
        self,
        user: dict,
        class_id: str,
        title: str,
        sp: str = "SP1",
        variation: str = "standard",
        instructions: str = "",
    ) -> dict:
        if user["role"] != "lecturer":
            raise ForbiddenError("Hanya akun dosen yang dapat membuat penugasan stasiun.")
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 120:
            raise ValidationError("Judul penugasan wajib diisi (maksimal 120 karakter).")
        if sp not in VALID_SPS:
            raise ValidationError("Sesi SP harus salah satu dari SP1, SP2, SP3, SP4.")
        if variation not in CASE_VARIATIONS:
            raise ValidationError("Variasi kasus tidak dikenal.")
        clean_instructions = (instructions or "").strip()[:500]
        assignment_id = uuid.uuid4().hex
        now = _iso(_utc_now())

        with self.connect() as db:
            cls = db.execute("SELECT * FROM portal_classes WHERE id = ?", (class_id,)).fetchone()
            if not cls:
                raise NotFoundError("Kelas tidak ditemukan.")
            if cls["lecturer_id"] != user["id"]:
                raise ForbiddenError("Anda tidak berwenang menambahkan tugas ke kelas dosen lain.")
            db.execute(
                """
                INSERT INTO portal_assignments (id, class_id, lecturer_id, title, sp, variation, instructions, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (assignment_id, class_id, user["id"], title.strip(), sp, variation, clean_instructions, now),
            )

        return {
            "id": assignment_id,
            "class_id": class_id,
            "title": title.strip(),
            "sp": sp,
            "variation": variation,
            "variation_label": CASE_VARIATIONS[variation]["label"],
            "instructions": clean_instructions,
            "created_at": now,
        }

    def list_lecturer_classes(self, user: dict) -> list[dict]:
        if user["role"] != "lecturer":
            raise ForbiddenError("Hanya akun dosen yang dapat mengakses daftar kelas dosen.")
        with self.connect() as db:
            classes = db.execute(
                "SELECT * FROM portal_classes WHERE lecturer_id = ? ORDER BY created_at DESC",
                (user["id"],),
            ).fetchall()
            out = []
            for cls in classes:
                enrolled_count = db.execute(
                    "SELECT COUNT(*) AS cnt FROM portal_enrollments WHERE class_id = ?",
                    (cls["id"],),
                ).fetchone()["cnt"]
                asg_rows = db.execute(
                    "SELECT * FROM portal_assignments WHERE class_id = ? ORDER BY created_at DESC",
                    (cls["id"],),
                ).fetchall()
                assignments = []
                for asg in asg_rows:
                    att_rows = db.execute(
                        """
                        SELECT m.owner_user_id, s.data
                        FROM portal_attempt_meta m
                        JOIN sessions s ON s.id = m.session_id
                        WHERE m.context_type = 'assignment'
                          AND m.class_id = ?
                          AND m.assignment_id = ?
                        """,
                        (cls["id"], asg["id"]),
                    ).fetchall()
                    started_students = set()
                    closed_students = set()
                    for att in att_rows:
                        started_students.add(att["owner_user_id"])
                        sdata = json.loads(att["data"])
                        if sdata.get("state", {}).get("lifecycle") == "closed":
                            closed_students.add(att["owner_user_id"])
                    assignments.append(
                        {
                            "id": asg["id"],
                            "class_id": cls["id"],
                            "title": asg["title"],
                            "sp": asg["sp"],
                            "variation": asg["variation"],
                            "variation_label": CASE_VARIATIONS.get(asg["variation"], {}).get("label", asg["variation"]),
                            "instructions": asg["instructions"],
                            "created_at": asg["created_at"],
                            "students_started_count": len(started_students),
                            "students_closed_count": len(closed_students),
                            "total_attempts_count": len(att_rows),
                        }
                    )
                out.append(
                    {
                        "id": cls["id"],
                        "name": cls["name"],
                        "term": cls["term"],
                        "join_code": cls["join_code"],
                        "created_at": cls["created_at"],
                        "enrolled_count": enrolled_count,
                        "assignments": assignments,
                    }
                )
            return out

    def join_class(self, user: dict, join_code: str) -> dict:
        if user["role"] != "student":
            raise ForbiddenError("Hanya akun mahasiswa yang dapat bergabung ke kelas.")
        if not isinstance(join_code, str) or not join_code.strip():
            raise ValidationError("Kode kelas wajib diisi.")
        norm_code = join_code.strip().upper()
        now = _iso(_utc_now())

        with self.connect() as db:
            cls = db.execute(
                """
                SELECT c.*, u.full_name AS lecturer_name
                FROM portal_classes c
                JOIN portal_users u ON u.id = c.lecturer_id
                WHERE c.join_code = ?
                """,
                (norm_code,),
            ).fetchone()
            if not cls:
                raise NotFoundError("Kode kelas tidak ditemukan. Periksa kembali kode dari dosen Anda.")
            existing = db.execute(
                "SELECT 1 FROM portal_enrollments WHERE class_id = ? AND student_id = ?",
                (cls["id"], user["id"]),
            ).fetchone()
            if not existing:
                db.execute(
                    "INSERT INTO portal_enrollments (class_id, student_id, joined_at) VALUES (?, ?, ?)",
                    (cls["id"], user["id"], now),
                )
            return {
                "class_info": {
                    "id": cls["id"],
                    "name": cls["name"],
                    "term": cls["term"],
                    "join_code": cls["join_code"],
                    "lecturer_name": cls["lecturer_name"],
                    "already_joined": bool(existing),
                },
                "privacy_notice": PRIVACY_NOTICE_JOIN,
            }

    def list_student_classes(self, user: dict) -> list[dict]:
        if user["role"] != "student":
            raise ForbiddenError("Hanya akun mahasiswa yang dapat melihat kelas mahasiswa.")
        with self.connect() as db:
            classes = db.execute(
                """
                SELECT c.*, u.full_name AS lecturer_name, e.joined_at
                FROM portal_enrollments e
                JOIN portal_classes c ON c.id = e.class_id
                JOIN portal_users u ON u.id = c.lecturer_id
                WHERE e.student_id = ?
                ORDER BY e.joined_at DESC
                """,
                (user["id"],),
            ).fetchall()
            out = []
            for cls in classes:
                asg_rows = db.execute(
                    "SELECT * FROM portal_assignments WHERE class_id = ? ORDER BY created_at DESC",
                    (cls["id"],),
                ).fetchall()
                assignments = []
                for asg in asg_rows:
                    my_atts = db.execute(
                        """
                        SELECT m.session_id, m.updated_at, s.data
                        FROM portal_attempt_meta m
                        JOIN sessions s ON s.id = m.session_id
                        WHERE m.owner_user_id = ?
                          AND m.context_type = 'assignment'
                          AND m.assignment_id = ?
                        ORDER BY m.updated_at DESC
                        """,
                        (user["id"], asg["id"]),
                    ).fetchall()
                    latest = None
                    if my_atts:
                        sdata = json.loads(my_atts[0]["data"])
                        latest = {
                            "session_id": my_atts[0]["session_id"],
                            "lifecycle": sdata.get("state", {}).get("lifecycle", "active"),
                            "updated_at": my_atts[0]["updated_at"],
                        }
                    assignments.append(
                        {
                            "id": asg["id"],
                            "class_id": cls["id"],
                            "title": asg["title"],
                            "sp": asg["sp"],
                            "variation": asg["variation"],
                            "variation_label": CASE_VARIATIONS.get(asg["variation"], {}).get("label", asg["variation"]),
                            "instructions": asg["instructions"],
                            "created_at": asg["created_at"],
                            "my_attempts_count": len(my_atts),
                            "latest_attempt": latest,
                        }
                    )
                out.append(
                    {
                        "id": cls["id"],
                        "name": cls["name"],
                        "term": cls["term"],
                        "join_code": cls["join_code"],
                        "lecturer_name": cls["lecturer_name"],
                        "joined_at": cls["joined_at"],
                        "assignments": assignments,
                    }
                )
            return out

    # --- Attempts (Private Independent & Class Assignment) ---

    def _enrich_meta(self, db: sqlite3.Connection, row: sqlite3.Row) -> dict:
        class_name = None
        assignment_title = None
        if row["class_id"]:
            c = db.execute("SELECT name FROM portal_classes WHERE id = ?", (row["class_id"],)).fetchone()
            class_name = c["name"] if c else None
        if row["assignment_id"]:
            a = db.execute("SELECT title FROM portal_assignments WHERE id = ?", (row["assignment_id"],)).fetchone()
            assignment_title = a["title"] if a else None
        return {
            "session_id": row["session_id"],
            "owner_user_id": row["owner_user_id"],
            "context_type": row["context_type"],
            "class_id": row["class_id"],
            "class_name": class_name,
            "assignment_id": row["assignment_id"],
            "assignment_title": assignment_title,
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def start_attempt(
        self,
        user: dict,
        sp: str = "SP1",
        variation: str = "standard",
        assignment_id: str | None = None,
    ) -> dict:
        if user["role"] != "student":
            raise ForbiddenError("Hanya akun mahasiswa yang dapat memulai sesi latihan.")

        context_type = "independent"
        class_id = None
        resolved_assignment_id = None

        with self.connect() as db:
            if assignment_id:
                asg = db.execute("SELECT * FROM portal_assignments WHERE id = ?", (assignment_id,)).fetchone()
                if not asg:
                    raise NotFoundError("Penugasan stasiun tidak ditemukan.")
                enrolled = db.execute(
                    "SELECT 1 FROM portal_enrollments WHERE class_id = ? AND student_id = ?",
                    (asg["class_id"], user["id"]),
                ).fetchone()
                if not enrolled:
                    raise ForbiddenError("Anda belum terdaftar di kelas untuk penugasan ini.")
                context_type = "assignment"
                class_id = asg["class_id"]
                resolved_assignment_id = asg["id"]
                sp = asg["sp"]
                variation = asg["variation"]

        try:
            session = self.runtime.create(user["id"], sp=sp, variation=variation)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc

        now = _iso(_utc_now())
        with self.connect() as db:
            db.execute(
                """
                INSERT INTO portal_attempt_meta
                    (session_id, owner_user_id, context_type, class_id, assignment_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (session["id"], user["id"], context_type, class_id, resolved_assignment_id, now, now),
            )
            meta_row = db.execute(
                "SELECT * FROM portal_attempt_meta WHERE session_id = ?",
                (session["id"],),
            ).fetchone()
            meta = self._enrich_meta(db, meta_row)

        return {"session": session, "meta": meta}

    def list_my_attempts(
        self,
        user: dict,
        context_filter: str | None = None,
        sp_filter: str | None = None,
    ) -> list[dict]:
        if user["role"] != "student":
            raise ForbiddenError("Daftar riwayat pribadi hanya tersedia untuk akun mahasiswa.")
        query = """
            SELECT m.*, s.data
            FROM portal_attempt_meta m
            JOIN sessions s ON s.id = m.session_id
            WHERE m.owner_user_id = ?
        """
        params: list[str] = [user["id"]]
        if context_filter in {"independent", "assignment"}:
            query += " AND m.context_type = ?"
            params.append(context_filter)
        query += " ORDER BY m.updated_at DESC"

        with self.connect() as db:
            rows = db.execute(query, params).fetchall()
            items = []
            for row in rows:
                session = json.loads(row["data"])
                if sp_filter in VALID_SPS and session.get("sp") != sp_filter:
                    continue
                meta = self._enrich_meta(db, row)
                debrief = session.get("debrief")
                items.append(
                    {
                        "session_id": session["id"],
                        "sp": session.get("sp", "SP1"),
                        "variation": session.get("variation", "standard"),
                        "variation_label": session.get("variation_label", ""),
                        "lifecycle": session.get("state", {}).get("lifecycle", "active"),
                        "turns_count": len(session.get("history") or []),
                        "has_debrief": bool(debrief),
                        "debrief_summary": (debrief or {}).get("summary", ""),
                        "next_suggestion": ((debrief or {}).get("next_attempt_suggestion") or {}).get("action", ""),
                        "missed_criteria": _extract_missed_criteria(debrief),
                        "meta": meta,
                    }
                )
            return items

    def get_attempt(self, user: dict, session_id: str) -> dict:
        with self.connect() as db:
            row = db.execute(
                """
                SELECT m.*, s.data, u.full_name AS owner_name, u.email AS owner_email
                FROM portal_attempt_meta m
                JOIN sessions s ON s.id = m.session_id
                JOIN portal_users u ON u.id = m.owner_user_id
                WHERE m.session_id = ?
                """,
                (session_id,),
            ).fetchone()
            if not row:
                raise NotFoundError("Percobaan latihan tidak ditemukan.")

            if user["role"] == "student":
                if row["owner_user_id"] != user["id"]:
                    raise ForbiddenError("Anda hanya dapat mengakses riwayat latihan pribadi Anda sendiri.")
            elif user["role"] == "lecturer":
                if row["context_type"] != "assignment" or not row["class_id"]:
                    raise ForbiddenError(
                        "Riwayat latihan mandiri mahasiswa bersifat pribadi dan tidak dapat diakses dosen."
                    )
                cls = db.execute(
                    "SELECT lecturer_id FROM portal_classes WHERE id = ?",
                    (row["class_id"],),
                ).fetchone()
                if not cls or cls["lecturer_id"] != user["id"]:
                    raise ForbiddenError("Anda tidak berwenang melihat percobaan penugasan dari kelas dosen lain.")
            else:
                raise ForbiddenError("Akses ditolak.")

            session = json.loads(row["data"])
            meta = self._enrich_meta(db, row)
            payload = {"session": session, "meta": meta}
            if user["role"] == "lecturer":
                payload["student"] = {
                    "id": row["owner_user_id"],
                    "full_name": row["owner_name"],
                    "email": row["owner_email"],
                }
            return payload

    def act_on_attempt(
        self,
        user: dict,
        session_id: str,
        revision: int,
        request_id: str,
        kind: str,
        message: str = "",
        sp: str | None = None,
    ) -> dict:
        if user["role"] != "student":
            raise ForbiddenError("Hanya mahasiswa pemilik percobaan yang dapat menjalankan aksi sesi.")
        with self.connect() as db:
            meta_row = db.execute(
                "SELECT * FROM portal_attempt_meta WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            if not meta_row:
                raise NotFoundError("Percobaan latihan tidak ditemukan.")
            if meta_row["owner_user_id"] != user["id"]:
                raise ForbiddenError("Anda tidak dapat mengubah percobaan milik mahasiswa lain.")
            parent_context = {
                "owner_user_id": meta_row["owner_user_id"],
                "context_type": meta_row["context_type"],
                "class_id": meta_row["class_id"],
                "assignment_id": meta_row["assignment_id"],
            }

        try:
            result = self.runtime.action(
                session_id,
                user["id"],
                revision,
                request_id,
                kind,
                message=message,
                sp=sp,
            )
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc

        active_session = result["session"]
        active_id = active_session["id"]
        now = _iso(_utc_now())

        with self.connect() as db:
            if active_id != session_id:
                db.execute(
                    """
                    INSERT OR IGNORE INTO portal_attempt_meta
                        (session_id, owner_user_id, context_type, class_id, assignment_id, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        active_id,
                        parent_context["owner_user_id"],
                        parent_context["context_type"],
                        parent_context["class_id"],
                        parent_context["assignment_id"],
                        now,
                        now,
                    ),
                )
            else:
                db.execute(
                    "UPDATE portal_attempt_meta SET updated_at = ? WHERE session_id = ?",
                    (now, active_id),
                )
            active_row = db.execute(
                "SELECT * FROM portal_attempt_meta WHERE session_id = ?",
                (active_id,),
            ).fetchone()
            result["meta"] = self._enrich_meta(db, active_row)

        return result

    # --- Lecturer Assignment Analytics (Strictly Assignment-Scoped) ---

    def get_assignment_report(self, user: dict, assignment_id: str) -> dict:
        if user["role"] != "lecturer":
            raise ForbiddenError("Laporan penyelesaian kelas hanya tersedia untuk akun dosen.")
        with self.connect() as db:
            asg = db.execute(
                """
                SELECT a.*, c.name AS class_name, c.term AS class_term, c.join_code, c.lecturer_id AS class_lecturer_id
                FROM portal_assignments a
                JOIN portal_classes c ON c.id = a.class_id
                WHERE a.id = ?
                """,
                (assignment_id,),
            ).fetchone()
            if not asg:
                raise NotFoundError("Penugasan stasiun tidak ditemukan.")
            if asg["class_lecturer_id"] != user["id"]:
                raise ForbiddenError("Anda tidak berwenang mengakses laporan kelas dosen lain.")

            enrolled = db.execute(
                """
                SELECT u.id, u.full_name, u.email, e.joined_at
                FROM portal_enrollments e
                JOIN portal_users u ON u.id = e.student_id
                WHERE e.class_id = ?
                ORDER BY u.full_name ASC
                """,
                (asg["class_id"],),
            ).fetchall()

            # SQL-enforced privacy boundary: strictly context_type = 'assignment' for this assignment.
            att_rows = db.execute(
                """
                SELECT m.*, s.data, u.full_name AS student_name, u.email AS student_email
                FROM portal_attempt_meta m
                JOIN sessions s ON s.id = m.session_id
                JOIN portal_users u ON u.id = m.owner_user_id
                WHERE m.context_type = 'assignment'
                  AND m.class_id = ?
                  AND m.assignment_id = ?
                ORDER BY m.updated_at DESC
                """,
                (asg["class_id"], asg["id"]),
            ).fetchall()

            started_ids = set()
            closed_ids = set()
            per_student: dict[str, list[dict]] = {}
            missed_counts: dict[str, int] = {}
            evaluated_counts: dict[str, int] = {}
            attempts_out = []

            for row in att_rows:
                session = json.loads(row["data"])
                lifecycle = session.get("state", {}).get("lifecycle", "active")
                debrief = session.get("debrief")
                missed = _extract_missed_criteria(debrief)
                started_ids.add(row["owner_user_id"])
                if lifecycle == "closed":
                    closed_ids.add(row["owner_user_id"])
                if debrief:
                    for key in _extract_evaluated_criteria(debrief):
                        evaluated_counts[key] = evaluated_counts.get(key, 0) + 1
                    for item in missed:
                        k = item["key"]
                        missed_counts[k] = missed_counts.get(k, 0) + 1

                attempt_summary = {
                    "session_id": row["session_id"],
                    "student_id": row["owner_user_id"],
                    "student_name": row["student_name"],
                    "student_email": row["student_email"],
                    "sp": session.get("sp", asg["sp"]),
                    "variation_label": session.get("variation_label", ""),
                    "lifecycle": lifecycle,
                    "turns_count": len(session.get("history") or []),
                    "has_debrief": bool(debrief),
                    "debrief_summary": (debrief or {}).get("summary", ""),
                    "missed_criteria": missed,
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"],
                }
                attempts_out.append(attempt_summary)
                per_student.setdefault(row["owner_user_id"], []).append(attempt_summary)

            student_progress = []
            for st in enrolled:
                st_atts = per_student.get(st["id"], [])
                latest = st_atts[0] if st_atts else None
                has_closed = any(a["lifecycle"] == "closed" for a in st_atts)
                student_progress.append(
                    {
                        "student_id": st["id"],
                        "full_name": st["full_name"],
                        "email": st["email"],
                        "attempts_count": len(st_atts),
                        "status": "selesai" if has_closed else ("sedang_berjalan" if st_atts else "belum_mulai"),
                        "latest_session_id": latest["session_id"] if latest else None,
                        "latest_debrief_summary": latest["debrief_summary"] if latest else "",
                        "latest_updated_at": latest["updated_at"] if latest else None,
                    }
                )

            missed_patterns = sorted(
                (
                    {
                        "key": key,
                        "label": CRITERION_LABELS.get(key, key),
                        "missed_count": count,
                        "evaluated_count": max(evaluated_counts.get(key, count), count),
                    }
                    for key, count in missed_counts.items()
                ),
                key=lambda item: (-item["missed_count"], item["label"]),
            )

            return {
                "assignment": {
                    "id": asg["id"],
                    "class_id": asg["class_id"],
                    "class_name": asg["class_name"],
                    "class_term": asg["class_term"],
                    "join_code": asg["join_code"],
                    "title": asg["title"],
                    "sp": asg["sp"],
                    "variation": asg["variation"],
                    "variation_label": CASE_VARIATIONS.get(asg["variation"], {}).get("label", asg["variation"]),
                    "instructions": asg["instructions"],
                    "created_at": asg["created_at"],
                },
                "summary": {
                    "enrolled_students_count": len(enrolled),
                    "students_started_count": len(started_ids),
                    "students_closed_count": len(closed_ids),
                    "total_attempts_count": len(attempts_out),
                },
                "missed_criteria_patterns": missed_patterns,
                "student_progress": student_progress,
                "attempts": attempts_out,
                "privacy_scope_note": (
                    "Ringkasan ini hanya menghitung percobaan yang dimulai dari penugasan ini. "
                    "Latihan mandiri mahasiswa tidak disertakan."
                ),
            }


def catalog_metadata() -> dict:
    return {
        "sps": [
            {
                "id": sp_id,
                "title": SP_SPECS[sp_id]["briefing"].get("title", sp_id),
                "skill": SP_SPECS[sp_id].get("skill", ""),
            }
            for sp_id in ("SP1", "SP2", "SP3", "SP4")
            if sp_id in SP_SPECS
        ],
        "variations": [
            {"id": cfg["id"], "label": cfg["label"]}
            for cfg in CASE_VARIATIONS.values()
        ],
    }
