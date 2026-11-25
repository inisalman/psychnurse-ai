"""Run: python3 app_demo.py; local demonstration without model dependencies.

Optional experimental live LLM rewrite (OpenAI-compatible / llama-server):
  python3 app_demo.py --llm-url http://127.0.0.1:8081 --llm-model qwen3-4b-q4
"""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from scenarios.demo_runtime import DemoStore, ROOT
from scenarios.live_rewrite import LiveRewriteAdapter


def make_handler(store):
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
            if self.path == "/":
                return self.send(200, (ROOT / "web/demo.html").read_bytes(), "text/html; charset=utf-8")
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
                    result = store.create(data["learner"], data.get("sp", "SP1"), variation=data.get("variation", "standard"))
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
        help="Opsional: URL server OpenAI-compatible (mis. http://127.0.0.1:8081) untuk mode rewrite eksperimental.",
    )
    parser.add_argument("--llm-model", default="qwen3-4b-q4")
    parser.add_argument("--llm-max-retries", type=int, default=1, choices=[0, 1])
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    base_store = DemoStore(ROOT / "data/local_demo/sessions.sqlite3")
    store = (
        LiveRewriteAdapter(
            base_store,
            llm_url=args.llm_url,
            llm_model=args.llm_model,
            max_retries=args.llm_max_retries,
        )
        if args.llm_url
        else base_store
    )
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store))
    mode = f"EXPERIMENTAL LLM REWRITE ({args.llm_model} @ {args.llm_url})" if args.llm_url else "DETERMINISTIC RULES BASELINE"
    print(f"PsychNurse demo: http://127.0.0.1:{args.port} [{mode}]", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
