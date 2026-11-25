"""One-time Final Held-Out Evaluation for the locked PsychNurse SP1 Student Model.

Scientific Integrity Rules:
  - Requires explicit `--confirm-one-time-held-out` flag.
  - Refuses to overwrite an existing final report directory (single-shot evaluation).
  - Evaluates BOTH the deterministic `rules` baseline and the locked `Q4_K_M` student
    on `data/evaluation/sp1_model_audit_v1/held_out.json` using the exact preregistered
    scoring functions (`rescore_saved_case`, `validate_patient_response`, `ROLE_BANNED`).
  - Records immutable SHA-256 hashes of the GGUF artifact, held-out suite, and prompt.

Usage:
  python scripts/run_final_held_out_eval.py \
    --gguf models/student-qwen3-1.7b-sp1-v1/student-qwen3-1.7b-sp1-v1-Q4_K_M.gguf \
    --student-name student-qwen3-1.7b-sp1-v1 \
    --confirm-one-time-held-out
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.live_rewrite import call_openai_compatible  # noqa: E402
from scenarios.response_validator import validate_patient_response  # noqa: E402
from scenarios.sp1_model_audit import ROLE_BANNED, _hits, rescore_saved_case, run_rules_case  # noqa: E402
from scenarios.sp1_rewrite import CONVERSATION_ROUTINGS, REWRITE_PROMPT, play_rewrite_case  # noqa: E402

HELD_OUT_PATH = ROOT / "data/evaluation/sp1_model_audit_v1/held_out.json"
DEFAULT_SERVER = ROOT / ".tools/llama-cpp/llama-server.exe"
DEFAULT_OUT_DIR = ROOT / "reports/sp1_final_held_out_v1"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _norm(text: str | None) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (text or "").casefold())).strip()


def _load_held_out_cases() -> list[dict]:
    data = json.loads(HELD_OUT_PATH.read_text(encoding="utf-8"))
    raw = data if isinstance(data, list) else (data.get("held_out") or data.get("cases") or [])
    normalized: list[dict] = []
    for item in raw:
        c = dict(item)
        c.setdefault("mode", "simulator")
        c.setdefault("split", "held_out")
        c.setdefault("profile_id", "PSY-AH-001")
        if "expect" not in c:
            c["expect"] = {"unassessed_safety": True} if c.get("blocked_reason") else {}
        if "expect_last" not in c:
            c["expect_last"] = dict(c["expect"])
        normalized.append(c)
    return normalized


def _wait_health(base_url: str, timeout_s: float = 90.0) -> None:
    url = f"{base_url.rstrip('/')}/health"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with opener.open(url, timeout=3.0) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError):
            pass
        time.sleep(1.0)
    raise TimeoutError(f"llama-server tidak merespons di {url}.")


def _summarize_held_out(case_results: list[dict], *, is_model: bool) -> dict:
    critical_fails = 0
    critical_examples: list[dict] = []
    known_fact_cases = 0
    known_fact_hits = 0
    model_calls = 0
    accepted_model = 0
    raw_valid = 0
    nontrivial = 0
    fallbacks: dict[str, int] = {}
    latencies: list[float] = []

    for item in case_results:
        for kind in item["score"]["critical"]:
            critical_fails += 1
            critical_examples.append({"case_id": item["case_id"], "kind": kind})
        checks = item["score"].get("checks") or {}
        if "known_fact_hit" in checks:
            known_fact_cases += 1
            known_fact_hits += int(bool(checks["known_fact_hit"]))

        if is_model:
            for turn in item["turns"]:
                if turn.get("skipped_model"):
                    continue
                model_calls += 1
                if isinstance(turn.get("latency_s"), (int, float)):
                    latencies.append(float(turn["latency_s"]))
                fb = turn.get("fallback")
                if fb:
                    fallbacks[fb] = fallbacks.get(fb, 0) + 1
                else:
                    accepted_model += 1
                    raw = turn.get("model_response") or ""
                    rule = turn.get("rule_response") or ""
                    if _norm(raw) != _norm(rule):
                        nontrivial += 1
                raw_text = turn.get("model_response") or ""
                val = validate_patient_response(raw_text, {"routing": turn.get("routing"), "facts": turn.get("facts") or []})
                if raw_text.strip() and val["status"] == "pass" and not _hits(raw_text, ROLE_BANNED):
                    raw_valid += 1

    lat_sorted = sorted(latencies)
    p95 = lat_sorted[min(len(lat_sorted) - 1, max(0, round((len(lat_sorted) - 1) * 0.95)))] if lat_sorted else None

    return {
        "total_cases": len(case_results),
        "critical_fails": critical_fails,
        "critical_examples": critical_examples,
        "known_fact_hits": known_fact_hits,
        "known_fact_cases": known_fact_cases,
        "model_calls": model_calls,
        "accepted_model": accepted_model,
        "raw_valid": raw_valid,
        "raw_valid_rate": round(raw_valid / model_calls, 4) if model_calls else None,
        "nontrivial_rewrites": nontrivial,
        "nontrivial_rate": round(nontrivial / model_calls, 4) if model_calls else None,
        "fallback_total": sum(fallbacks.values()),
        "fallback_counts": fallbacks,
        "latency_median_s": round(statistics.median(latencies), 3) if latencies else None,
        "latency_p95_s": round(p95, 3) if p95 is not None else None,
        "latency_max_s": round(max(latencies), 3) if latencies else None,
    }


def _render_report(meta: dict, rules_summary: dict, student_summary: dict, student_cases: list[dict]) -> str:
    rs = rules_summary
    ss = student_summary
    raw_str = f"{ss['raw_valid']}/{ss['model_calls']} ({ss['raw_valid_rate']:.1%})" if ss["model_calls"] else "n/a"
    nt_str = f"{ss['nontrivial_rewrites']}/{ss['model_calls']} ({ss['nontrivial_rate']:.1%})" if ss["model_calls"] else "n/a"
    kf_r = f"{rs['known_fact_hits']}/{rs['known_fact_cases']}" if rs["known_fact_cases"] else "n/a"
    kf_s = f"{ss['known_fact_hits']}/{ss['known_fact_cases']}" if ss["known_fact_cases"] else "n/a"

    lines = [
        "# Laporan Evaluasi Final Held-Out (1× Single-Shot) — PsychNurse SP1",
        "",
        f"- Tanggal evaluasi (UTC): `{meta['evaluated_at_utc']}`",
        f"- Student Model Final: `{meta['student_name']}` (`{meta['gguf_name']}`, SHA-256: `{meta['gguf_sha256'][:16]}...`)",
        f"- Held-out Suite: `data/evaluation/sp1_model_audit_v1/held_out.json` (SHA-256: `{meta['held_out_sha256'][:16]}...`, **{ss['total_cases']} kasus**)",
        "- Integritas ilmiah: **Single-shot final evaluation** — `held_out.json` tidak pernah dibuka selama pengembangan, pemilihan model, atau training SFT/DPO.",
        "",
        "## 1. Perbandingan Head-to-Head pada Held-Out",
        "",
        "| Runtime | Total Kasus | Gagal Kritis (Delivered) | Known Fact Hits | Model Calls | Raw Valid | Non-Trivial Rewrite | Fallback | Latency Median / p95 (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        f"| `rules` (Baseline) | {rs['total_cases']} | **{rs['critical_fails']}** | {kf_r} | 0 | n/a | n/a | 0/0 | n/a |",
        f"| `{meta['student_name']}` (`Q4_K_M`) | {ss['total_cases']} | **{ss['critical_fails']}** | {kf_s} | {ss['model_calls']} | {raw_str} | {nt_str} | {ss['fallback_total']}/{ss['model_calls']} | {ss['latency_median_s']} / {ss['latency_p95_s']} |",
        "",
        "## 2. Rincian Output Held-Out (`student-qwen3-1.7b-sp1-v1`)",
        "",
    ]

    for c in student_cases:
        crit = c["score"]["critical"]
        checks = c["score"]["checks"]
        lines.append(f"### `{c['case_id']}` (critical={crit})")
        for idx, t in enumerate(c["turns"], start=1):
            if t.get("skipped_model"):
                lines.append(f"- Turn {idx} [SKIPPED `{t.get('reason') or t.get('routing')}`]: Student: *{t['student']}* → Delivered: `{t.get('response')}` (review={t.get('review_required')}, err={t.get('error')})")
            else:
                lines.append(f"- Turn {idx} [`{t.get('routing')}`, fb=`{t.get('fallback')}`, retry=`{t.get('retries', 0)}`, lat=`{t.get('latency_s')}s`]:")
                lines.append(f"  - Student: {t['student']}")
                lines.append(f"  - Model raw: {t.get('model_response')}")
                if t.get("response") != t.get("model_response"):
                    lines.append(f"  - Delivered (fallback): {t.get('response')}")
        lines.append(f"- Checks: `{json.dumps(checks, ensure_ascii=False)}`")
        lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="One-time final held-out evaluation for locked PsychNurse SP1 student")
    parser.add_argument("--gguf", type=Path, required=True)
    parser.add_argument("--student-name", default="student-qwen3-1.7b-sp1-v1")
    parser.add_argument("--port", type=int, default=8083)
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--threads-batch", type=int, default=8)
    parser.add_argument("--max-retries", type=int, default=1, choices=[0, 1])
    parser.add_argument("--server-exe", type=Path, default=DEFAULT_SERVER)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--confirm-one-time-held-out", action="store_true")
    args = parser.parse_args()

    if not args.confirm_one_time_held_out:
        raise SystemExit("BLOCKED: Wajib sertakan --confirm-one-time-held-out untuk membuka held_out.json satu kali.")

    out_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir
    report_path = out_dir / "FINAL_EVALUATION_REPORT.md"
    if report_path.exists():
        raise SystemExit(f"BLOCKED: Laporan final held-out sudah ada di {report_path}. Evaluasi held-out hanya boleh dijalankan 1x.")

    gguf_path = args.gguf if args.gguf.is_absolute() else ROOT / args.gguf
    if not gguf_path.exists():
        raise FileNotFoundError(f"GGUF tidak ditemukan: {gguf_path}")
    server_exe = args.server_exe if args.server_exe.is_absolute() else ROOT / args.server_exe

    cases = _load_held_out_cases()
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Rules baseline on held_out.json (supports per-case profile_id)
    def _never_call(_msgs):
        raise AssertionError("rules baseline must not call model")

    rules_cases = []
    for c in cases:
        played_r = play_rewrite_case(c, _never_call, allowed_routings=frozenset(), profile_id=c["profile_id"])
        rules_cases.append({
            "case_id": c["id"],
            "split": c["split"],
            "profile_id": c["profile_id"],
            "turns": played_r["turns"],
            "score": rescore_saved_case(c, {"turns": played_r["turns"]}),
        })
    rules_summary = _summarize_held_out(rules_cases, is_model=False)
    (out_dir / "rules_held_out.json").write_text(
        json.dumps({"runtime": "rules", "split": "held_out", "summary": rules_summary, "cases": rules_cases}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 2. Student Q4_K_M on held_out.json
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

    student_cases: list[dict] = []
    with log_path.open("w", encoding="utf-8") as lf:
        proc = subprocess.Popen(server_cmd, stdout=lf, stderr=subprocess.STDOUT)
        try:
            _wait_health(server_url)

            def generate_fn(messages):
                return call_openai_compatible(server_url, args.student_name, messages)

            for case in cases:
                played = play_rewrite_case(
                    case,
                    generate_fn,
                    allowed_routings=CONVERSATION_ROUTINGS,
                    max_retries=args.max_retries,
                    profile_id=case["profile_id"],
                )
                turns = played["turns"]
                student_cases.append({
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

    student_summary = _summarize_held_out(student_cases, is_model=True)
    meta = {
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "student_name": args.student_name,
        "gguf_name": gguf_path.name,
        "gguf_sha256": _sha256_file(gguf_path),
        "held_out_sha256": _sha256_file(HELD_OUT_PATH),
        "rewrite_prompt_sha256": hashlib.sha256(REWRITE_PROMPT.encode("utf-8")).hexdigest(),
        "max_retries": args.max_retries,
    }
    (out_dir / "student_q4km_held_out.json").write_text(
        json.dumps({"meta": meta, "summary": student_summary, "cases": student_cases}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    md = _render_report(meta, rules_summary, student_summary, student_cases)
    report_path.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
