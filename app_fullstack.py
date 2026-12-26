"""PsychNurse AI Full-Stack Server (Student & Lecturer Dashboard, SP1–SP4).

Run locally:
  python3 app_fullstack.py
  python3 app_fullstack.py --seed-demo
  python3 app_fullstack.py --llm-url http://127.0.0.1:8081 --llm-model student-qwen3-1.7b-sp1-v1
"""

from __future__ import annotations

import argparse
import json
import os
import re
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from scenarios.demo_runtime import CASE_VARIATIONS, DemoStore, PROFILE, ROOT, SP_SPECS
from scenarios.diagnosis_registry import list_diagnosis_catalog
from scenarios.fullstack_store import AuthError, ConflictError, FullStackStore
from scenarios.live_rewrite import LiveRewriteAdapter

COOKIE_NAME = "psychnurse_token"
MAX_BODY_BYTES = 32_768


def _extract_token(headers) -> str | None:
    auth = headers.get("Authorization") or ""
    if auth.lower().startswith("bearer "):
        tok = auth[7:].strip()
        if tok:
            return tok
    cookie_header = headers.get("Cookie")
    if cookie_header:
        cookie = SimpleCookie()
        try:
            cookie.load(cookie_header)
        except Exception:
            return None
        morsel = cookie.get(COOKIE_NAME)
        if morsel and morsel.value:
            return morsel.value
    return None


def _normalize_origin_host(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return ""
    if "://" in raw:
        return urlparse(raw).netloc.strip().lower()
    return raw.rstrip("/").lower()


def make_fullstack_handler(
    store: FullStackStore,
    *,
    mode_label: str = "DETERMINISTIC RULES BASELINE",
    demo_seeded: bool = False,
    allowed_origins: frozenset[str] = frozenset(),
    sim_status: dict | None = None,
):
    diagnoses_catalog = list_diagnosis_catalog(SP_SPECS, PROFILE, CASE_VARIATIONS)
    playground_sim_status = sim_status or {
        "connected": True,
        "ok": True,
        "service": "psychnurse-fullstack",
        "mode": mode_label,
        "llm_enabled": False,
        "llm_model": None,
        "allowed_sps": ["SP1", "SP2", "SP3", "SP4"],
        "supported_diagnoses": [d["id"] for d in diagnoses_catalog],
        "supported_profiles": [d["profile_id"] for d in diagnoses_catalog],
        "diagnoses": diagnoses_catalog,
        "rewrite_sp_core": False,
    }

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            # Keep test output clean while still usable in server mode if overridden
            return

        def send_json(self, status: int, data: dict, *, set_cookie: str | None = None):
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            if set_cookie is not None:
                self.send_header("Set-Cookie", set_cookie)
            self.end_headers()
            self.wfile.write(body)

        def send_html(self, status: int, path: Path):
            body = path.read_bytes()
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(body)

        def send_png(self, path: Path):
            body = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "public, max-age=3600")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _read_json_body(self) -> dict:
            raw_len = self.headers.get("Content-Length", "0")
            try:
                length = int(raw_len)
            except ValueError as exc:
                raise ValueError("Header Content-Length tidak valid.") from exc
            if length == 0:
                return {}
            if not 0 < length <= MAX_BODY_BYTES:
                raise ValueError("Ukuran permintaan melebihi batas.")
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError("Format JSON tidak valid.") from exc
            if not isinstance(data, dict):
                raise ValueError("Permintaan harus berupa objek JSON.")
            return data

        def _require_user(self) -> dict:
            return store.authenticate_token(_extract_token(self.headers))

        def _is_https(self) -> bool:
            return (self.headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower() == "https"

        def _cookie_value(self, token: str) -> str:
            secure = "; Secure" if self._is_https() else ""
            return f"{COOKIE_NAME}={token}; HttpOnly; SameSite=Lax; Path=/{secure}"

        def _clear_cookie_value(self) -> str:
            secure = "; Secure" if self._is_https() else ""
            return f"{COOKIE_NAME}=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0{secure}"

        def _handle_exception(self, exc: Exception):
            if isinstance(exc, AuthError):
                return self.send_json(401, {"error": str(exc)})
            if isinstance(exc, PermissionError):
                return self.send_json(403, {"error": str(exc)})
            if isinstance(exc, LookupError):
                return self.send_json(404, {"error": str(exc)})
            if isinstance(exc, ConflictError):
                return self.send_json(409, {"error": str(exc)})
            if isinstance(exc, (ValueError, KeyError, TypeError)):
                return self.send_json(400, {"error": str(exc)})
            return self.send_json(500, {"error": "Terjadi kesalahan internal server."})

        def do_GET(self):
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = parse_qs(parsed.query)
            try:
                if path == "/health":
                    return self.send_json(200, {"ok": True, "service": "psychnurse-fullstack", "mode": mode_label})
                if path == "/":
                    return self.send_html(200, ROOT / "web/app.html")
                if path == "/demo":
                    return self.send_html(200, ROOT / "web/demo.html")
                if path.startswith("/assets/portraits/"):
                    fname = path.split("/")[-1]
                    if re.fullmatch(r"[a-z0-9_]+\.png", fname):
                        for candidate in (
                            ROOT / "playground/apps/client/public/assets/portraits" / fname,
                            ROOT / "deploy/cloudflare/public/assets/portraits" / fname,
                        ):
                            if candidate.is_file():
                                return self.send_png(candidate)
                    return self.send_json(404, {"error": "Aset tidak ditemukan."})
                if path in ("/api/status", "/api/sim/status"):
                    return self.send_json(200, playground_sim_status)
                if path in ("/api/tts/status", "/api/stt/status"):
                    return self.send_json(200, {"configured": False, "sttConfigured": False, "provider": "browser"})
                if path == "/api/meta":
                    sps = [
                        {
                            "id": sp_id,
                            "skill_id": spec.get("skill_id"),
                            "title": spec.get("title") or sp_id,
                            "briefing": spec.get("briefing"),
                        }
                        for sp_id, spec in SP_SPECS.items()
                    ]
                    diagnoses = list_diagnosis_catalog(SP_SPECS, PROFILE, CASE_VARIATIONS)
                    return self.send_json(
                        200,
                        {
                            "sps": sps,
                            "variations": list(CASE_VARIATIONS.values()),
                            "diagnoses": diagnoses,
                            "mode": mode_label,
                            "llm_enabled": bool(playground_sim_status.get("llm_enabled")),
                            "llm_model": playground_sim_status.get("llm_model"),
                            "demo_seeded": demo_seeded,
                        },
                    )
                if path == "/api/auth/me":
                    user = self._require_user()
                    return self.send_json(200, {"user": user})
                if path == "/api/attempts":
                    user = self._require_user()
                    ctx = (query.get("context_type") or [None])[0]
                    sp = (query.get("sp") or [None])[0]
                    return self.send_json(200, {"attempts": store.list_my_attempts(user, context_type=ctx, sp=sp)})
                if path.startswith("/api/attempts/"):
                    parts = path.split("/")
                    if len(parts) == 4 and parts[3]:
                        user = self._require_user()
                        return self.send_json(200, store.get_attempt(user, parts[3]))
                if path == "/api/student/classes":
                    user = self._require_user()
                    return self.send_json(200, {"classes": store.list_student_classes(user)})
                if path == "/api/lecturer/classes":
                    user = self._require_user()
                    return self.send_json(200, {"classes": store.list_lecturer_classes(user)})
                if path.startswith("/api/lecturer/classes/"):
                    parts = path.split("/")
                    if len(parts) == 5 and parts[4]:
                        user = self._require_user()
                        return self.send_json(200, store.get_lecturer_class_overview(user, parts[4]))
                return self.send_json(404, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:
                return self._handle_exception(exc)

        def do_POST(self):
            origin = self.headers.get("Origin")
            if origin:
                origin_host = urlparse(origin).netloc.strip().lower()
                req_host = (self.headers.get("Host") or "").strip().lower()
                fwd_host = (self.headers.get("X-Forwarded-Host") or "").split(",")[0].strip().lower()
                permitted = {req_host} | ({fwd_host} if fwd_host else set()) | set(allowed_origins)
                if origin_host not in permitted:
                    return self.send_json(403, {"error": "Asal permintaan tidak sesuai."})
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            try:
                data = self._read_json_body()

                if path in ("/api/create", "/api/sim/create"):
                    result = store.sim_store.create(
                        data["learner"],
                        data.get("sp", "SP1"),
                        profile_id=data.get("profile_id", "PSY-AH-001"),
                        variation=data.get("variation", "standard"),
                        case_id=data.get("case_id"),
                        diagnosis_id=data.get("diagnosis_id"),
                    )
                    return self.send_json(200, result)

                if path in ("/api/load", "/api/sim/load"):
                    result = store.sim_store.load(data["id"], data["learner"])
                    return self.send_json(200, result)

                if path in ("/api/action", "/api/sim/action"):
                    result = store.sim_store.action(
                        data["id"],
                        data["learner"],
                        data["revision"],
                        data["request_id"],
                        data["kind"],
                        data.get("message", ""),
                        data.get("sp"),
                    )
                    return self.send_json(200, result)

                if path == "/api/auth/register":
                    user = store.register_user(
                        data.get("username", ""),
                        data.get("display_name", ""),
                        data.get("password", ""),
                        role=data.get("role", "student"),
                    )
                    login_res = store.login(data.get("username", ""), data.get("password", ""))
                    return self.send_json(
                        201,
                        {"user": user, "token": login_res["token"]},
                        set_cookie=self._cookie_value(login_res["token"]),
                    )

                if path == "/api/auth/login":
                    login_res = store.login(data.get("username", ""), data.get("password", ""))
                    return self.send_json(
                        200,
                        {"user": login_res["user"], "token": login_res["token"]},
                        set_cookie=self._cookie_value(login_res["token"]),
                    )

                if path == "/api/auth/logout":
                    store.logout(_extract_token(self.headers))
                    return self.send_json(200, {"ok": True}, set_cookie=self._clear_cookie_value())

                user = self._require_user()

                if path == "/api/attempts":
                    res = store.create_attempt(
                        user,
                        sp=data.get("sp", "SP1"),
                        variation=data.get("variation", "standard"),
                        profile_id=data.get("profile_id", "PSY-AH-001"),
                        diagnosis_id=data.get("diagnosis_id"),
                        assignment_id=data.get("assignment_id"),
                    )
                    return self.send_json(201, res)

                if path.startswith("/api/attempts/") and path.endswith("/action"):
                    parts = path.split("/")
                    if len(parts) == 5 and parts[3]:
                        res = store.act_on_attempt(
                            user,
                            parts[3],
                            revision=int(data["revision"]),
                            request_id=data["request_id"],
                            kind=data["kind"],
                            message=data.get("message", ""),
                            sp=data.get("sp"),
                        )
                        return self.send_json(200, res)

                if path == "/api/student/classes/join":
                    cls = store.join_class(user, data.get("join_code", ""))
                    return self.send_json(200, {"class": cls})

                if path == "/api/lecturer/classes":
                    cls = store.create_class(user, data.get("name", ""), data.get("description", ""))
                    return self.send_json(201, {"class": cls})

                if path.startswith("/api/lecturer/classes/") and path.endswith("/assignments"):
                    parts = path.split("/")
                    if len(parts) == 6 and parts[4]:
                        asg = store.create_assignment(
                            user,
                            parts[4],
                            title=data.get("title", ""),
                            sp=data.get("sp", "SP1"),
                            variation=data.get("variation", "standard"),
                            instructions=data.get("instructions", ""),
                            profile_id=data.get("profile_id", "PSY-AH-001"),
                            diagnosis_id=data.get("diagnosis_id"),
                        )
                        return self.send_json(201, {"assignment": asg})

                return self.send_json(404, {"error": "Endpoint tidak ditemukan."})
            except Exception as exc:
                return self._handle_exception(exc)

    return Handler


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PsychNurse AI Full-Stack Server (Student & Lecturer Dashboard)")
    parser.add_argument("--host", default="127.0.0.1", help="Host bind address (gunakan 0.0.0.0 di dalam Docker).")
    parser.add_argument("--port", type=int, default=8780)
    parser.add_argument(
        "--allowed-origins",
        default=os.environ.get("PSYCHNURSE_ALLOWED_ORIGINS", ""),
        help="Daftar origin/host tambahan dipisah koma untuk reverse proxy (mis. psychnurse.ngaskep.web.id).",
    )
    parser.add_argument("--db", default=str(ROOT / "data/local_demo/fullstack.sqlite3"))
    parser.add_argument("--seed-demo", action="store_true", help="Isi akun & kelas contoh lokal secara idempoten.")
    parser.add_argument(
        "--llm-url",
        default=None,
        help="Opsional: URL server OpenAI-compatible (mis. http://127.0.0.1:8081) untuk mode rewrite student/teacher.",
    )
    parser.add_argument("--llm-model", default="student-qwen3-1.7b-all7-v1")
    parser.add_argument("--llm-max-retries", type=int, default=1, choices=[0, 1])
    parser.add_argument(
        "--llm-sps",
        default="SP1",
        help="Daftar SP yang boleh memakai LLM rewrite, dipisah koma (mis. SP1,SP2,SP3,SP4).",
    )
    parser.add_argument(
        "--llm-rewrite-sp-core",
        action="store_true",
        help="Izinkan LLM me-rewrite turn inti SP1–SP4 lintas 7 diagnosis.",
    )
    return parser


def create_server(
    *,
    db_path: str | Path,
    host: str = "127.0.0.1",
    port: int = 8780,
    seed_demo: bool = False,
    llm_url: str | None = None,
    llm_model: str = "student-qwen3-1.7b-all7-v1",
    llm_max_retries: int = 1,
    llm_sps: tuple[str, ...] | set[str] | frozenset[str] = ("SP1",),
    llm_rewrite_sp_core: bool = False,
    allowed_origins: tuple[str, ...] | set[str] | frozenset[str] = (),
) -> tuple[ThreadingHTTPServer, FullStackStore]:
    base_demo = DemoStore(db_path)
    sim_store = (
        LiveRewriteAdapter(
            base_demo,
            llm_url=llm_url,
            llm_model=llm_model,
            max_retries=llm_max_retries,
            allowed_sps=llm_sps,
            rewrite_sp_core=llm_rewrite_sp_core,
        )
        if llm_url
        else base_demo
    )
    store = FullStackStore(db_path, sim_store=sim_store)
    if seed_demo:
        store.seed_demo_data()
    sps_label = ",".join(sorted(sp.upper() for sp in llm_sps))
    mode = f"LLM REWRITE ({llm_model} @ {llm_url} [{sps_label}])" if llm_url else "DETERMINISTIC RULES BASELINE"
    diagnoses_catalog = list_diagnosis_catalog(SP_SPECS, PROFILE, CASE_VARIATIONS)
    sim_status = {
        "connected": True,
        "ok": True,
        "service": "psychnurse-fullstack",
        "mode": mode,
        "llm_enabled": bool(llm_url),
        "llm_model": llm_model if llm_url else None,
        "allowed_sps": sorted(sp.upper() for sp in llm_sps),
        "supported_diagnoses": [d["id"] for d in diagnoses_catalog],
        "supported_profiles": [d["profile_id"] for d in diagnoses_catalog],
        "diagnoses": diagnoses_catalog,
        "rewrite_sp_core": bool(llm_rewrite_sp_core) if llm_url else False,
    }
    normalized_origins = frozenset(h for h in (_normalize_origin_host(o) for o in allowed_origins) if h)
    server = ThreadingHTTPServer(
        (host, port),
        make_fullstack_handler(
            store,
            mode_label=mode,
            demo_seeded=seed_demo,
            allowed_origins=normalized_origins,
            sim_status=sim_status,
        ),
    )
    return server, store


if __name__ == "__main__":
    args = build_parser().parse_args()
    parsed_sps = tuple(s.strip().upper() for s in args.llm_sps.split(",") if s.strip()) or ("SP1",)
    parsed_origins = tuple(s.strip() for s in (args.allowed_origins or "").split(",") if s.strip())
    server, store = create_server(
        db_path=args.db,
        host=args.host,
        port=args.port,
        seed_demo=args.seed_demo,
        llm_url=args.llm_url,
        llm_model=args.llm_model,
        llm_max_retries=args.llm_max_retries,
        llm_sps=parsed_sps,
        llm_rewrite_sp_core=args.llm_rewrite_sp_core,
        allowed_origins=parsed_origins,
    )
    sps_label = ",".join(sorted(parsed_sps))
    mode = f"LLM REWRITE ({args.llm_model} @ {args.llm_url} [{sps_label}])" if args.llm_url else "DETERMINISTIC RULES BASELINE"
    print(f"PsychNurse Full-Stack: http://{args.host}:{args.port} [{mode}]", flush=True)
    if args.seed_demo:
        print("Akun demo aktif: dosen.salman / demo1234 | mhs.ayu / demo1234 | mhs.bima / demo1234", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
