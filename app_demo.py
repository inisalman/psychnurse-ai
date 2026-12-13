"""Run: python3 app_demo.py; local demonstration without model dependencies.

Optional live LLM rewrite (OpenAI-compatible / llama-server):
  python3 app_demo.py --llm-url http://127.0.0.1:8081 --llm-model student-qwen3-1.7b-sp1-sp4-v2 --llm-sps SP1,SP2,SP3,SP4 --llm-rewrite-sp-core
"""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from scenarios.demo_runtime import CASE_VARIATIONS, DemoStore, PROFILE, ROOT, SP_SPECS
from scenarios.diagnosis_registry import list_diagnosis_catalog
from scenarios.live_rewrite import LiveRewriteAdapter


def make_handler(store, *, status_info=None):
    diagnoses_catalog = list_diagnosis_catalog(SP_SPECS, PROFILE, CASE_VARIATIONS)
    runtime_status = status_info or {
        "ok": True,
        "service": "psychnurse-demo",
        "mode": "DETERMINISTIC RULES BASELINE",
        "llm_enabled": False,
        "llm_model": None,
        "allowed_sps": ["SP1", "SP2", "SP3", "SP4"],
        "supported_diagnoses": [d["id"] for d in diagnoses_catalog],
        "supported_profiles": [d["profile_id"] for d in diagnoses_catalog],
        "diagnoses": diagnoses_catalog,
        "rewrite_sp_core": False,
    }

    class Handler(BaseHTTPRequestHandler):
        def send(self, status, data, content_type="application/json; charset=utf-8"):
            body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlparse(self.path).path.rstrip("/") or "/"
            if path == "/":
                return self.send(200, (ROOT / "web/demo.html").read_bytes(), "text/html; charset=utf-8")
            if path == "/api/status":
                return self.send(200, runtime_status)
            self.send(404, {"error": "Halaman tidak ditemukan"})

        def do_POST(self):
            origin = self.headers.get("Origin")
            if origin and urlparse(origin).netloc != self.headers.get("Host"):
                return self.send(403, {"error": "Asal permintaan tidak sesuai"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 20000:
                    raise ValueError("Ukuran permintaan tidak valid")
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError("Permintaan harus berupa objek")
                if self.path == "/api/create":
                    result = store.create(
                        data["learner"],
                        data.get("sp", "SP1"),
                        profile_id=data.get("profile_id", "PSY-AH-001"),
                        variation=data.get("variation", "standard"),
                        case_id=data.get("case_id"),
                        diagnosis_id=data.get("diagnosis_id"),
                    )
                elif self.path == "/api/load":
                    result = store.load(data["id"], data["learner"])
                elif self.path == "/api/action":
                    result = store.action(data["id"], data["learner"], data["revision"],
                                          data["request_id"], data["kind"], data.get("message", ""), data.get("sp"))
                else:
                    return self.send(404, {"error": "Aksi tidak ditemukan"})
                self.send(200, result)
            except (ValueError, KeyError, TypeError) as exc:
                self.send(400, {"error": str(exc)})
    return Handler


def build_parser():
    parser = argparse.ArgumentParser(description="PsychNurse AI local demo server")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--llm-url",
        default=None,
        help="Opsional: URL server OpenAI-compatible (mis. http://127.0.0.1:8081) untuk mode rewrite.",
    )
    parser.add_argument("--llm-model", default="student-qwen3-1.7b-all7-v1")
    parser.add_argument("--llm-max-retries", type=int, default=1, choices=[0, 1])
    parser.add_argument(
        "--llm-sps",
        default="SP1",
        help="Daftar SP dipisah koma yang diizinkan di-rewrite LLM (default: SP1; mis. SP1,SP2,SP3,SP4).",
    )
    parser.add_argument(
        "--llm-rewrite-sp-core",
        action="store_true",
        help="Izinkan LLM me-rewrite turn inti SP1–SP4 lintas 7 diagnosis.",
    )
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    parsed_sps = tuple(s.strip().upper() for s in args.llm_sps.split(",") if s.strip()) or ("SP1",)
    base_store = DemoStore(ROOT / "data/local_demo/sessions.sqlite3")
    store = (
        LiveRewriteAdapter(
            base_store,
            llm_url=args.llm_url,
            llm_model=args.llm_model,
            max_retries=args.llm_max_retries,
            allowed_sps=parsed_sps,
            rewrite_sp_core=args.llm_rewrite_sp_core,
        )
        if args.llm_url
        else base_store
    )
    sps_label = ",".join(sorted(parsed_sps))
    mode = (
        f"LLM REWRITE ({args.llm_model} @ {args.llm_url} [{sps_label}])"
        if args.llm_url
        else "DETERMINISTIC RULES BASELINE"
    )
    diagnoses_catalog = list_diagnosis_catalog(SP_SPECS, PROFILE, CASE_VARIATIONS)
    status_info = {
        "ok": True,
        "service": "psychnurse-demo",
        "mode": mode,
        "llm_enabled": bool(args.llm_url),
        "llm_model": args.llm_model if args.llm_url else None,
        "allowed_sps": list(sorted(parsed_sps)),
        "supported_diagnoses": [d["id"] for d in diagnoses_catalog],
        "supported_profiles": [d["profile_id"] for d in diagnoses_catalog],
        "diagnoses": diagnoses_catalog,
        "rewrite_sp_core": bool(args.llm_rewrite_sp_core) if args.llm_url else False,
    }
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store, status_info=status_info))
    print(f"PsychNurse demo: http://127.0.0.1:{args.port} [{mode}]", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
