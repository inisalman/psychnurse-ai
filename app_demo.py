"""Run: python3 app_demo.py; local demonstration without model dependencies."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from scenarios.demo_runtime import DemoStore, ROOT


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
                    result = store.create(data["learner"], data.get("sp", "SP1"))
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


if __name__ == "__main__":
    store = DemoStore(ROOT / "data/local_demo/sessions.sqlite3")
    server = ThreadingHTTPServer(("127.0.0.1", 8765), make_handler(store))
    print("PsychNurse demo: http://127.0.0.1:8765", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
