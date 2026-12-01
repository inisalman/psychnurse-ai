"""Managed local llama-server.exe launcher for 1-command local demos.

Starts `.tools/llama-cpp/llama-server.exe` with the verified SP1 student model
(`models/student-qwen3-1.7b-sp1-v1/student-qwen3-1.7b-sp1-v1-Q4_K_M.gguf`),
polls `/health` until ready, falls back cleanly when binary/model is absent or
unresponsive, and terminates the child process cleanly on shutdown.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _default_llama_bin() -> Path:
    for candidate in (
        ROOT / ".tools/llama-cpp/llama-server",
        ROOT / ".tools/llama-cpp/llama-server.exe",
    ):
        if candidate.is_file():
            return candidate
    found = shutil.which("llama-server")
    if found:
        return Path(found)
    return ROOT / (".tools/llama-cpp/llama-server.exe" if os.name == "nt" else ".tools/llama-cpp/llama-server")


DEFAULT_LLAMA_BIN = _default_llama_bin()
DEFAULT_STUDENT_GGUF = ROOT / "models/student-qwen3-1.7b-sp1-v1/student-qwen3-1.7b-sp1-v1-Q4_K_M.gguf"
DEFAULT_STUDENT_MODEL_ALIAS = "student-qwen3-1.7b-sp1-v1"


def probe_health(base_url: str, timeout: float = 1.5) -> bool:
    """Return True when llama-server /health responds with HTTP 200 and ready status."""
    url = f"{base_url.rstrip('/')}/health"
    req = urllib.request.Request(url, method="GET")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False
            raw = resp.read().decode("utf-8", errors="ignore").strip()
            if not raw:
                return True
            try:
                payload = json.loads(raw)
                return payload.get("status") in {"ok", "no slot available", None}
            except json.JSONDecodeError:
                return True
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


class ManagedLlamaServer:
    """Lifecycle wrapper around local llama-server.exe."""

    def __init__(
        self,
        *,
        binary_path: str | Path = DEFAULT_LLAMA_BIN,
        model_path: str | Path = DEFAULT_STUDENT_GGUF,
        host: str = "127.0.0.1",
        port: int = 8081,
        alias: str = DEFAULT_STUDENT_MODEL_ALIAS,
        ctx_size: int = 2048,
        threads: int | None = None,
        startup_timeout_s: float = 45.0,
    ):
        self.binary_path = Path(binary_path)
        self.model_path = Path(model_path)
        self.host = host
        self.port = int(port)
        self.alias = alias
        self.ctx_size = int(ctx_size)
        self.threads = threads or max(2, min(8, (os.cpu_count() or 4)))
        self.startup_timeout_s = float(startup_timeout_s)
        self.base_url = f"http://{self.host}:{self.port}"
        self.proc: subprocess.Popen | None = None
        self.reused_existing = False
        self.last_error: str | None = None

    def start(self) -> tuple[bool, str]:
        """Start llama-server (or reuse healthy instance on same port).

        Returns `(ready, status_message)`. Never raises on missing files or startup failure
        so callers can fall back transparently to deterministic rules.
        """
        if probe_health(self.base_url):
            self.reused_existing = True
            return True, f"Menggunakan llama-server aktif di {self.base_url}"

        if not self.binary_path.is_file():
            self.last_error = f"Binary llama-server tidak ditemukan: {self.binary_path}"
            return False, self.last_error
        if not self.model_path.is_file():
            self.last_error = f"Model GGUF tidak ditemukan: {self.model_path}"
            return False, self.last_error

        cmd = [
            str(self.binary_path),
            "-m",
            str(self.model_path),
            "--alias",
            self.alias,
            "--host",
            self.host,
            "--port",
            str(self.port),
            "-c",
            str(self.ctx_size),
            "-t",
            str(self.threads),
            "--log-disable",
        ]
        try:
            self.proc = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=str(self.binary_path.parent),
            )
        except OSError as exc:
            self.last_error = f"Gagal menjalankan llama-server: {exc}"
            self.proc = None
            return False, self.last_error

        deadline = time.monotonic() + self.startup_timeout_s
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                self.last_error = f"llama-server berhenti dini (exit code {self.proc.returncode})."
                self.proc = None
                return False, self.last_error
            if probe_health(self.base_url, timeout=1.0):
                return True, f"Student GGUF siap di {self.base_url} ({self.model_path.name})"
            time.sleep(0.5)

        self.last_error = f"Timeout menunggu llama-server siap ({self.startup_timeout_s:.0f}s)."
        self.stop()
        return False, self.last_error

    def stop(self) -> None:
        """Terminate child llama-server process cleanly if spawned by this instance."""
        if self.proc is None or self.reused_existing:
            return
        try:
            if self.proc.poll() is None:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                    self.proc.wait(timeout=3)
        finally:
            self.proc = None
