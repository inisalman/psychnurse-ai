"""One-command local CPU evaluation & release gate runner for a trained student GGUF.

Workflow:
  1. Boots local `.tools/llama-cpp/llama-server.exe` with the downloaded student `.gguf`.
  2. Waits for `/health` readiness.
  3. Runs:
     - `dialogs_v2` (12 cases, `--max-retries 1`)
     - `open_development` (open SP1 cases, `--max-retries 1`)
     - `Budi` & `Damar` unseen generalization benchmark (`--max-retries 1`)
  4. Runs `evaluate_student_release_gate.py` -> `reports/<student-name>/RELEASE_GATE.md`.
  5. Shuts down `llama-server.exe` cleanly.

NEVER opens `held_out.json`. Only recommends unlocking `held_out.json` (1x final)
if ALL 5 Fase 3 release gate criteria return PASS.

Usage:
  python scripts/run_local_student_eval.py \
    --gguf models/student-qwen3-1.7b-sp1-v1/student-qwen3-1.7b-sp1-v1-Q4_K_M.gguf \
    --student-name student-qwen3-1.7b-sp1-v1
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _default_server_bin() -> Path:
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


DEFAULT_SERVER = _default_server_bin()


def _wait_health(base_url: str, timeout_s: float = 90.0, proc: subprocess.Popen | None = None) -> None:
    url = f"{base_url.rstrip('/')}/health"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if proc is not None and proc.poll() is not None:
            raise RuntimeError(f"llama-server exited early with code {proc.returncode} before becoming healthy.")
        try:
            with opener.open(url, timeout=3.0) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError):
            pass
        time.sleep(1.0)
    raise TimeoutError(f"llama-server did not become healthy at {url} within {timeout_s}s.")


def build_eval_commands(
    python_exe: str,
    *,
    student_name: str,
    server_url: str,
    out_dir: Path,
    max_retries: int = 1,
    include_sp2_sp4: bool = False,
) -> list[list[str]]:
    v2_dir = out_dir / "v2-dialogs"
    dev_dir = out_dir / "open-dev"
    gen_dir = out_dir / "generalization"

    safe_name = "gguf-" + student_name.replace(":", "-").replace("/", "-")
    v2_json = v2_dir / f"{safe_name}.json"
    dev_json = dev_dir / f"{safe_name}.json"
    gen_json = gen_dir / f"{safe_name}.json"

    commands = [
        [
            python_exe,
            str(ROOT / "scripts/run_sp1_model_audit.py"),
            "--runtime", "openai",
            "--openai-url", server_url,
            "--openai-model", student_name,
            "--split", "development",
            "--prompt-mode", "simulator_facts",
            "--rewrite-scope", "conversation",
            "--dialog-jsonl", "data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl",
            "--max-retries", str(max_retries),
            "--output-dir", str(v2_dir),
        ],
        [
            python_exe,
            str(ROOT / "scripts/run_sp1_model_audit.py"),
            "--runtime", "openai",
            "--openai-url", server_url,
            "--openai-model", student_name,
            "--split", "development",
            "--prompt-mode", "simulator_facts",
            "--rewrite-scope", "conversation",
            "--max-retries", str(max_retries),
            "--output-dir", str(dev_dir),
        ],
        [
            python_exe,
            str(ROOT / "scripts/run_generalization_benchmark.py"),
            "--runtime", "openai",
            "--openai-url", server_url,
            "--openai-model", student_name,
            "--max-retries", str(max_retries),
            "--output-dir", str(gen_dir),
        ],
        [
            python_exe,
            str(ROOT / "scripts/evaluate_student_release_gate.py"),
            "--student-name", student_name,
            "--v2-run", str(v2_json),
            "--open-dev-run", str(dev_json),
            "--gen-run", str(gen_json),
            "--output-dir", str(out_dir),
        ],
    ]
    if include_sp2_sp4:
        sp2_sp4_dir = out_dir / "sp2-sp4-llm"
        sp2_sp4_json = sp2_sp4_dir / f"{safe_name}.json"
        commands.extend([
            [
                python_exe,
                str(ROOT / "scripts/run_sp2_sp4_llm_benchmark.py"),
                "--runtime", "openai",
                "--openai-url", server_url,
                "--openai-model", student_name,
                "--max-retries", str(max_retries),
                "--output-dir", str(sp2_sp4_dir),
            ],
            [
                python_exe,
                str(ROOT / "scripts/evaluate_sp2_sp4_release_gate.py"),
                "--student-name", student_name,
                "--sp2-sp4-run", str(sp2_sp4_json),
                "--sp1-v2-run", str(v2_json),
                "--sp1-open-dev-run", str(dev_json),
                "--sp1-gen-run", str(gen_json),
                "--output-dir", str(out_dir),
            ],
        ])
    return commands


def main() -> None:
    parser = argparse.ArgumentParser(description="Run full local CPU evaluation & Fase 3 release gate for a student GGUF")
    parser.add_argument("--gguf", type=Path, required=True, help="Path to student Q4_K_M .gguf file")
    parser.add_argument("--student-name", default="student-qwen3-1.7b-sp1-v1")
    parser.add_argument("--port", type=int, default=8082)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--threads-batch", type=int, default=4)
    parser.add_argument("--parallel", type=int, default=1)
    parser.add_argument("--ctx-size", type=int, default=1024)
    parser.add_argument("--cache-reuse", type=int, default=0)
    parser.add_argument("--flash-attn", choices=["on", "off", "auto"], default="on")
    parser.add_argument("--max-retries", type=int, default=1, choices=[0, 1])
    parser.add_argument("--server-exe", type=Path, default=DEFAULT_SERVER)
    parser.add_argument("--include-sp2-sp4", action="store_true", help="Jalankan juga benchmark & release gate SP2-SP4 full LLM rewrite")
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true", help="Print planned commands without launching llama-server")
    args = parser.parse_args()

    out_dir = args.output_dir or (ROOT / "reports" / args.student_name)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    server_url = f"http://127.0.0.1:{args.port}"
    commands = build_eval_commands(
        sys.executable,
        student_name=args.student_name,
        server_url=server_url,
        out_dir=out_dir,
        max_retries=args.max_retries,
        include_sp2_sp4=args.include_sp2_sp4,
    )

    if args.dry_run:
        print(json.dumps({
            "mode": "dry_run",
            "gguf": str(args.gguf),
            "server_url": server_url,
            "output_dir": str(out_dir),
            "commands": [" ".join(c) for c in commands],
        }, indent=2))
        return

    gguf_path = args.gguf if args.gguf.is_absolute() else ROOT / args.gguf
    if not gguf_path.exists():
        raise FileNotFoundError(f"GGUF file not found: {gguf_path}")
    server_exe = args.server_exe if args.server_exe.is_absolute() else ROOT / args.server_exe
    if not server_exe.exists():
        raise FileNotFoundError(f"llama-server executable not found: {server_exe}")

    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / "llama-server.log"
    server_cmd = [
        str(server_exe),
        "--model", str(gguf_path),
        "--alias", args.student_name,
        "--host", "127.0.0.1",
        "--port", str(args.port),
        "--ctx-size", str(args.ctx_size),
        "--parallel", str(args.parallel),
        "--threads", str(args.threads),
        "--threads-batch", str(args.threads_batch),
        "--flash-attn", args.flash_attn,
        "--cache-reuse", str(args.cache_reuse),
    ]
    print(f"Starting llama-server on {server_url} with {gguf_path.name}...", flush=True)
    with log_path.open("w", encoding="utf-8") as log_file:
        proc = subprocess.Popen(server_cmd, stdout=log_file, stderr=subprocess.STDOUT)
        try:
            _wait_health(server_url, proc=proc)
            print("llama-server healthy. Running evaluation suites...", flush=True)
            for idx, cmd in enumerate(commands, start=1):
                print(f"[{idx}/{len(commands)}] Running: {' '.join(cmd)}", flush=True)
                subprocess.run(cmd, cwd=ROOT, check=True)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
            print("llama-server stopped.", flush=True)


if __name__ == "__main__":
    main()
