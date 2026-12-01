"""Full-stack PsychNurse AI portal server (Student & Lecturer dashboards + voice simulator).

Run:
  python3 app_portal.py --port 8766

Optional live LLM rewrite (OpenAI-compatible / llama-server):
  python3 app_portal.py --port 8766 --llm-url http://127.0.0.1:8081 --llm-model student-qwen3-1.7b-sp1-v1
"""

from __future__ import annotations

import argparse
import json
import re
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from scenarios.demo_runtime import DemoStore, ROOT
from scenarios.live_rewrite import LiveRewriteAdapter
from scenarios.portal_store import (
    AuthError,
    PortalError,
    PortalStore,
    ValidationError,
    catalog_metadata,
)

SESSION_COOKIE = "psychnurse_session"
ATTEMPT_DETAIL_RE = re.compile(r"^/api/attempts/([a-f0-9]+)$")
ATTEMPT_ACTION_RE = re.compile(r"^/api/attempts/([a-f0-9]+)/action$")
CLASS_ASSIGNMENTS_RE = re.compile(r"^/api/lecturer/classes/([a-f0-9]+)/assignments$")
ASSIGNMENT_REPORT_RE = re.compile(r"^/api/lecturer/assignments/([a-f0-9]+)/report$")


def make_portal_handler(portal: PortalStore):
    class PortalHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return super().log_message(format, *args)

        def _send(self, status: int, data, content_type: str = "application/json; charset=utf-8", extra_headers=None):
            body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            for k, v in (extra_headers or []):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _read_cookie_token(self) -> str | None:
            raw = self.headers.get("Cookie")
            if not raw:
                return None
            jar = SimpleCookie()
            jar.load(raw)
            morsel = jar.get(SESSION_COOKIE)
            return morsel.value if morsel else None

        def _current_user(self) -> dict | None:
            return portal.authenticate(self._read_cookie_token())

        def _require_user(self) -> dict:
            user = self._current_user()
            if not user:
                raise AuthError("Silakan masuk ke akun Anda terlebih dahulu.")
            return user

        def _read_json(self) -> dict:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError as exc:
                raise ValidationError("Header Content-Length tidak valid.") from exc
            if length == 0:
                return {}
            if not 0 < length <= 40_000:
                raise ValidationError("Ukuran permintaan melebihi batas yang diizinkan.")
            try:
                data = json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValidationError("Format JSON tidak valid.") from exc
            if not isinstance(data, dict):
                raise ValidationError("Isi permintaan harus berupa objek JSON.")
            return data

        def _check_origin(self):
            origin = self.headers.get("Origin")
            if origin and urlparse(origin).netloc != self.headers.get("Host"):
                raise PortalError("Asal permintaan tidak sesuai dengan host aplikasi.")

        def do_GET(self):
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)
            try:
                if path in {"/", "/portal"}:
                    return self._send(200, (ROOT / "web/portal.html").read_bytes(), "text/html; charset=utf-8")
                if path == "/demo":
                    return self._send(200, (ROOT / "web/demo.html").read_bytes(), "text/html; charset=utf-8")
                if path == "/api/me":
                    user = self._current_user()
                    return self._send(200, {"user": user, "catalog": catalog_metadata()})
                if path == "/api/attempts":
                    user = self._require_user()
                    context_filter = (qs.get("context") or [None])[0]
                    sp_filter = (qs.get("sp") or [None])[0]
                    return self._send(200, {"attempts": portal.list_my_attempts(user, context_filter, sp_filter)})
                match = ATTEMPT_DETAIL_RE.match(path)
                if match:
                    user = self._require_user()
                    return self._send(200, portal.get_attempt(user, match.group(1)))
                if path == "/api/student/classes":
                    user = self._require_user()
                    return self._send(200, {"classes": portal.list_student_classes(user)})
                if path == "/api/lecturer/classes":
                    user = self._require_user()
                    return self._send(200, {"classes": portal.list_lecturer_classes(user)})
                match = ASSIGNMENT_REPORT_RE.match(path)
                if match:
                    user = self._require_user()
                    return self._send(200, portal.get_assignment_report(user, match.group(1)))
                return self._send(404, {"error": "Halaman atau endpoint tidak ditemukan."})
            except PortalError as exc:
                return self._send(exc.status_code, {"error": str(exc)})
            except (ValueError, KeyError, TypeError) as exc:
                return self._send(400, {"error": str(exc)})

        def do_POST(self):
            parsed = urlparse(self.path)
            path = parsed.path
            try:
                self._check_origin()
                data = self._read_json()

                if path == "/api/auth/register":
                    user = portal.register_user(
                        data.get("email", ""),
                        data.get("password", ""),
                        data.get("full_name", ""),
                        data.get("role", "student"),
                    )
                    user, token = portal.login_user(user["email"], data.get("password", ""))
                    cookie = f"{SESSION_COOKIE}={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7 * 86400}"
                    return self._send(201, {"user": user}, extra_headers=[("Set-Cookie", cookie)])

                if path == "/api/auth/login":
                    user, token = portal.login_user(data.get("email", ""), data.get("password", ""))
                    cookie = f"{SESSION_COOKIE}={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7 * 86400}"
                    return self._send(200, {"user": user}, extra_headers=[("Set-Cookie", cookie)])

                if path == "/api/auth/logout":
                    portal.logout(self._read_cookie_token())
                    cookie = f"{SESSION_COOKIE}=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0"
                    return self._send(200, {"ok": True}, extra_headers=[("Set-Cookie", cookie)])

                if path == "/api/attempts":
                    user = self._require_user()
                    result = portal.start_attempt(
                        user,
                        sp=data.get("sp", "SP1"),
                        variation=data.get("variation", "standard"),
                        assignment_id=data.get("assignment_id") or None,
                    )
                    return self._send(201, result)

                match = ATTEMPT_ACTION_RE.match(path)
                if match:
                    user = self._require_user()
                    result = portal.act_on_attempt(
                        user,
                        match.group(1),
                        data["revision"],
                        data["request_id"],
                        data["kind"],
                        message=data.get("message", ""),
                        sp=data.get("sp"),
                    )
                    return self._send(200, result)

                if path == "/api/student/classes/join":
                    user = self._require_user()
                    result = portal.join_class(user, data.get("join_code", ""))
                    return self._send(200, result)

                if path == "/api/lecturer/classes":
                    user = self._require_user()
                    cls = portal.create_class(user, data.get("name", ""), data.get("term", ""))
                    return self._send(201, {"class_info": cls})

                match = CLASS_ASSIGNMENTS_RE.match(path)
                if match:
                    user = self._require_user()
                    asg = portal.create_assignment(
                        user,
                        match.group(1),
                        data.get("title", ""),
                        sp=data.get("sp", "SP1"),
                        variation=data.get("variation", "standard"),
                        instructions=data.get("instructions", ""),
                    )
                    return self._send(201, {"assignment": asg})

                return self._send(404, {"error": "Aksi tidak ditemukan."})
            except PortalError as exc:
                return self._send(exc.status_code, {"error": str(exc)})
            except (ValueError, KeyError, TypeError) as exc:
                return self._send(400, {"error": str(exc)})

    return PortalHandler


def build_parser():
    parser = argparse.ArgumentParser(description="PsychNurse AI Full-Stack Portal (Mahasiswa & Dosen)")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--db", default=str(ROOT / "data/local_demo/portal.sqlite3"))
    parser.add_argument(
        "--llm-url",
        default=None,
        help="Opsional: URL server OpenAI-compatible untuk mode rewrite eksperimental.",
    )
    parser.add_argument("--llm-model", default="student-qwen3-1.7b-sp1-v1")
    parser.add_argument("--llm-max-retries", type=int, default=1, choices=[0, 1])
    return parser


def create_portal(db_path: str | Path, llm_url: str | None = None, llm_model: str = "student-qwen3-1.7b-sp1-v1", max_retries: int = 1) -> PortalStore:
    base_store = DemoStore(db_path)
    runtime = (
        LiveRewriteAdapter(base_store, llm_url=llm_url, llm_model=llm_model, max_retries=max_retries)
        if llm_url
        else base_store
    )
    return PortalStore(db_path, runtime=runtime)


if __name__ == "__main__":
    args = build_parser().parse_args()
    portal = create_portal(args.db, args.llm_url, args.llm_model, args.llm_max_retries)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_portal_handler(portal))
    mode = f"LIVE LLM REWRITE ({args.llm_model} @ {args.llm_url})" if args.llm_url else "DETERMINISTIC RULES BASELINE"
    print(f"PsychNurse Portal: http://127.0.0.1:{args.port} [{mode}]", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
