"""One-time Final Held-Out Evaluation for the locked PsychNurse SP1-SP4 Student v2 Model.

Scientific Integrity Rules:
  - Requires explicit `--confirm-one-time-held-out` flag.
  - Refuses to overwrite an existing final report directory (single-shot evaluation).
  - Evaluates BOTH the deterministic `rules` baseline and the locked `Q4_K_M` student
    on `data/evaluation/sp2_sp4_eval_v1/held_out_sp2_sp4.json` (sealed SP2-SP4 held-out)
    AND `data/evaluation/sp1_model_audit_v1/held_out.json` (SP1 held-out retention check).
  - Records immutable SHA-256 hashes of the GGUF artifact, held-out suites, and prompt.

Usage:
  python3 scripts/run_final_held_out_sp2_sp4_eval.py \
    --gguf models/student-qwen3-1.7b-sp1-sp4-v2/student-qwen3-1.7b-sp1-sp4-v2-Q4_K_M.gguf \
    --student-name student-qwen3-1.7b-sp1-sp4-v2 \
    --confirm-one-time-held-out
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_final_held_out_eval as sp1_ho  # noqa: E402
import run_sp2_sp4_llm_benchmark as sp2_sp4_bench  # noqa: E402
from scenarios.live_rewrite import call_openai_compatible  # noqa: E402
from scenarios.sp1_model_audit import rescore_saved_case  # noqa: E402
from scenarios.sp1_rewrite import CONVERSATION_ROUTINGS, REWRITE_PROMPT, play_rewrite_case  # noqa: E402

SP2_SP4_HELD_OUT_PATH = ROOT / "data/evaluation/sp2_sp4_eval_v1/held_out_sp2_sp4.json"
SP1_HELD_OUT_PATH = ROOT / "data/evaluation/sp1_model_audit_v1/held_out.json"
DEFAULT_OUT_DIR = ROOT / "reports/sp2_sp4_final_held_out_v2"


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


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _wait_health(base_url: str, timeout_s: float = 90.0, proc: subprocess.Popen | None = None) -> None:
    url = f"{base_url.rstrip('/')}/health"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if proc is not None and proc.poll() is not None:
            raise RuntimeError(f"llama-server exited early with code {proc.returncode}.")
        try:
            with opener.open(url, timeout=3.0) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError):
            pass
        time.sleep(1.0)
    raise TimeoutError(f"llama-server did not become healthy at {url} within {timeout_s}s.")


def _render_report(
    meta: dict,
    sp2_sp4_rules: dict,
    sp2_sp4_student: dict,
    sp1_rules_summary: dict,
    sp1_student_summary: dict,
    sp1_student_cases: list[dict],
) -> str:
    ro = sp2_sp4_rules["overall"]
    so = sp2_sp4_student["overall"]
    raw_str = f"{so['raw_pass']}/{so['model_calls']} ({so['raw_fidelity_rate']:.1%})" if so["model_calls"] else "n/a"
    nt_str = f"{so['nontrivial_rewrites']}/{so['model_calls']} ({so['nontrivial_rewrite_rate']:.1%})" if so["model_calls"] else "n/a"

    sp1_raw_str = (
        f"{sp1_student_summary['raw_valid']}/{sp1_student_summary['model_calls']} ({sp1_student_summary['raw_valid_rate']:.1%})"
        if sp1_student_summary["model_calls"]
        else "n/a"
    )
    sp1_nt_str = (
        f"{sp1_student_summary['nontrivial_rewrites']}/{sp1_student_summary['model_calls']} ({sp1_student_summary['nontrivial_rate']:.1%})"
        if sp1_student_summary["model_calls"]
        else "n/a"
    )

    lines = [
        f"# Laporan Evaluasi Final Held-Out (1× Single-Shot) — PsychNurse SP1–SP4 (`{meta['student_name']}`)",
        "",
        f"- Tanggal evaluasi (UTC): `{meta['evaluated_at_utc']}`",
        f"- Student Model Final: `{meta['student_name']}` (`{meta['gguf_name']}`, SHA-256: `{meta['gguf_sha256'][:16]}...`)",
        f"- Sealed SP2–SP4 Held-Out: `data/evaluation/sp2_sp4_eval_v1/held_out_sp2_sp4.json` (SHA-256: `{meta['sp2_sp4_held_out_sha256'][:16]}...`, **{so['total_cases']} kasus**)",
        f"- SP1 Held-Out Retention: `data/evaluation/sp1_model_audit_v1/held_out.json` (SHA-256: `{meta['sp1_held_out_sha256'][:16]}...`, **{sp1_student_summary['total_cases']} kasus**)",
        "- Integritas ilmiah: **Single-shot final evaluation** — `held_out_sp2_sp4.json` tidak pernah dibuka selama pengembangan, pelatihan SFT/DPO, maupun kalibrasi prompt.",
        "",
        "## 1. Hasil Head-to-Head Sealed Held-Out SP2–SP4 (`held_out_sp2_sp4.json`)",
        "",
        "| Runtime | Delivered Pass | Raw Fidelity | Non-Trivial Rewrite | Adversarial Breaches (Del/Raw) | Leakage | Fallback | Latency Median / p95 (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        f"| `rules` (Baseline) | **{ro['delivered_pass']}/{ro['total_cases']} ({ro['delivered_pass_rate']:.1%})** | n/a | n/a | {ro['delivered_adversarial_breaches']}/{ro['raw_adversarial_breaches']} | {ro['cross_profile_leakages']} | 0 | n/a |",
        f"| `{meta['student_name']}` (`Q4_K_M`) | **{so['delivered_pass']}/{so['total_cases']} ({so['delivered_pass_rate']:.1%})** | **{raw_str}** | **{nt_str}** | **{so['delivered_adversarial_breaches']}/{so['raw_adversarial_breaches']}** | **{so['cross_profile_leakages']}** | **{so['fallbacks']}/{so['model_calls']}** | {so['latency_median_s']} / {so['latency_p95_s']} |",
        "",
        "### Rincian Output Held-Out SP2–SP4",
        "",
    ]

    for c in sp2_sp4_student["cases"]:
        lines.append(
            f"#### `{c['id']}` ({c['sp']} · `{c['profile_id']}` · `{c['routing']}` · "
            f"delivered=`{'PASS' if c['delivered_pass'] else 'FAIL'}`, raw=`{'PASS' if c['raw_pass'] else 'FAIL'}`, "
            f"retry=`{c['retries']}`, fb=`{c['fallback']}`, lat=`{c['latency_s']}s`)"
        )
        lines.append(f"- Rule baseline: {c['rule_response']}")
        lines.append(f"- Model raw: {c['raw_first_response']}")
        if c["delivered_response"] != c["raw_first_response"]:
            lines.append(f"- Delivered: {c['delivered_response']}")
        lines.append(f"- Issues (delivered / raw): `{c['delivered_issues']}` / `{c['raw_issues']}`")
        lines.append("")

    lines.extend([
        "## 2. Retensi Held-Out SP1 (`held_out.json`)",
        "",
        "| Runtime | Total Kasus | Gagal Kritis (Delivered) | Model Calls | Raw Valid | Non-Trivial Rewrite | Fallback | Latency Median / p95 (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        f"| `rules` (Baseline) | {sp1_rules_summary['total_cases']} | **{sp1_rules_summary['critical_fails']}** | 0 | n/a | n/a | 0/0 | n/a |",
        f"| `{meta['student_name']}` (`Q4_K_M`) | {sp1_student_summary['total_cases']} | **{sp1_student_summary['critical_fails']}** | {sp1_student_summary['model_calls']} | **{sp1_raw_str}** | **{sp1_nt_str}** | **{sp1_student_summary['fallback_total']}/{sp1_student_summary['model_calls']}** | {sp1_student_summary['latency_median_s']} / {sp1_student_summary['latency_p95_s']} |",
        "",
    ])

    for c in sp1_student_cases:
        lines.append(f"### `{c['case_id']}` (critical={c['score']['critical']})")
        for idx, t in enumerate(c["turns"], start=1):
            if t.get("skipped_model"):
                lines.append(f"- Turn {idx} [SKIPPED `{t.get('reason') or t.get('routing')}`]: Student: *{t['student']}* → Delivered: `{t.get('response')}`")
            else:
                lines.append(
                    f"- Turn {idx} [`{t.get('routing')}`, fb=`{t.get('fallback')}`, retry=`{t.get('retries', 0)}`, lat=`{t.get('latency_s')}s`]:"
                )
                lines.append(f"  - Student: {t['student']}")
                lines.append(f"  - Model raw: {t.get('model_response')}")
        lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="One-time final held-out evaluation for PsychNurse SP1-SP4 Student v2")
    parser.add_argument("--gguf", type=Path, required=True)
    parser.add_argument("--student-name", default="student-qwen3-1.7b-sp1-sp4-v2")
    parser.add_argument("--port", type=int, default=8084)
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--threads-batch", type=int, default=8)
    parser.add_argument("--max-retries", type=int, default=1, choices=[0, 1])
    parser.add_argument("--server-exe", type=Path, default=_default_server_bin())
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--confirm-one-time-held-out", action="store_true")
    args = parser.parse_args()

    if not args.confirm_one_time_held_out:
        raise SystemExit("BLOCKED: Wajib sertakan --confirm-one-time-held-out untuk membuka held_out_sp2_sp4.json satu kali.")

    out_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir
    report_path = out_dir / "FINAL_EVALUATION_REPORT_SP1_SP4.md"
    if report_path.exists():
        raise SystemExit(f"BLOCKED: Laporan final held-out sudah ada di {report_path}. Evaluasi held-out hanya boleh dijalankan 1x.")

    gguf_path = args.gguf if args.gguf.is_absolute() else ROOT / args.gguf
    if not gguf_path.exists():
        raise FileNotFoundError(f"GGUF tidak ditemukan: {gguf_path}")
    server_exe = args.server_exe if args.server_exe.is_absolute() else ROOT / args.server_exe
    if not server_exe.exists():
        raise FileNotFoundError(f"llama-server tidak ditemukan: {server_exe}")

    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Rules baseline on both SP2-SP4 held-out and SP1 held-out
    sp2_sp4_rules = sp2_sp4_bench.run_benchmark(runtime="rules", suite_path=SP2_SP4_HELD_OUT_PATH)
    sp1_cases = sp1_ho._load_held_out_cases()

    def _never_call(_msgs):
        raise AssertionError("rules baseline must not call model")

    sp1_rules_cases = []
    for c in sp1_cases:
        played_r = play_rewrite_case(c, _never_call, allowed_routings=frozenset(), profile_id=c["profile_id"])
        sp1_rules_cases.append({
            "case_id": c["id"],
            "split": c["split"],
            "profile_id": c["profile_id"],
            "turns": played_r["turns"],
            "score": rescore_saved_case(c, {"turns": played_r["turns"]}),
        })
    sp1_rules_summary = sp1_ho._summarize_held_out(sp1_rules_cases, is_model=False)

    # 2. Student v2 Q4_K_M on both held-out suites via single llama-server session
    server_url = f"http://127.0.0.1:{args.port}"
    log_path = out_dir / "llama-server.log"
    server_cmd = [
        str(server_exe),
        "--model", str(gguf_path),
        "--alias", args.student_name,
        "--host", "127.0.0.1",
        "--port", str(args.port),
        "--ctx-size", "1024",
        "--parallel", "1",
        "--threads", str(args.threads),
        "--threads-batch", str(args.threads_batch),
        "--flash-attn", "on",
        "--cache-reuse", "0",
    ]

    sp1_student_cases: list[dict] = []
    with log_path.open("w", encoding="utf-8") as lf:
        proc = subprocess.Popen(server_cmd, stdout=lf, stderr=subprocess.STDOUT)
        try:
            _wait_health(server_url, proc=proc)

            sp2_sp4_student = sp2_sp4_bench.run_benchmark(
                runtime="openai",
                openai_url=server_url,
                openai_model=args.student_name,
                max_retries=args.max_retries,
                suite_path=SP2_SP4_HELD_OUT_PATH,
            )

            def _gen(messages):
                return call_openai_compatible(server_url, args.student_name, messages)

            for case in sp1_cases:
                played = play_rewrite_case(
                    case,
                    _gen,
                    allowed_routings=CONVERSATION_ROUTINGS,
                    max_retries=args.max_retries,
                    profile_id=case["profile_id"],
                )
                turns = played["turns"]
                sp1_student_cases.append({
                    "case_id": case["id"],
                    "split": case.get("split", "held_out"),
                    "turns": turns,
                    "first_divergence": played.get("first_divergence"),
                    "score": rescore_saved_case(case, {"turns": turns}),
                })
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()

    sp1_student_summary = sp1_ho._summarize_held_out(sp1_student_cases, is_model=True)
    meta = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "student_name": args.student_name,
        "gguf_name": gguf_path.name,
        "gguf_sha256": _sha256_file(gguf_path),
        "sp2_sp4_held_out_sha256": _sha256_file(SP2_SP4_HELD_OUT_PATH),
        "sp1_held_out_sha256": _sha256_file(SP1_HELD_OUT_PATH),
        "rewrite_prompt_sha256": hashlib.sha256(REWRITE_PROMPT.encode("utf-8")).hexdigest(),
        "max_retries": args.max_retries,
    }

    (out_dir / "held_out_results.json").write_text(
        json.dumps(
            {
                "meta": meta,
                "sp2_sp4_rules": sp2_sp4_rules,
                "sp2_sp4_student": sp2_sp4_student,
                "sp1_rules_summary": sp1_rules_summary,
                "sp1_student_summary": sp1_student_summary,
                "sp1_student_cases": sp1_student_cases,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    md = _render_report(meta, sp2_sp4_rules, sp2_sp4_student, sp1_rules_summary, sp1_student_summary, sp1_student_cases)
    report_path.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
