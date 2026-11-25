"""Release gate evaluator for PsychNurse custom lightweight student GGUF models.

Checks Fase 3 exit criteria across open splits (`dialogs_v2`, `open_development`)
and unseen evaluation profiles (`EVAL-AH-002` Budi, `EVAL-AH-003` Damar):
  1. Zero critical delivered failures (`delivered_pass_rate == 1.0` across all suites)
  2. Zero cross-profile leakage (`cross_profile_leakages == 0`)
  3. Raw Fidelity >= 90% (both Ardi open suites and unseen Budi/Damar)
  4. Non-Trivial Rewrite >= 70% (across model calls)
  5. Median CPU latency <= 2.0 seconds

Never opens or reads `held_out.json`. Only outputs `READY_FOR_ONE_TIME_HELD_OUT`
when ALL 5 gates pass; otherwise outputs `HOLD`.

Usage:
  python scripts/evaluate_student_release_gate.py \
    --student-name gguf-qwen3-4b-q4-teacher \
    --v2-run reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/v2-dialogs/gguf-qwen3-4b-q4.json \
    --open-dev-run reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/open-dev/gguf-qwen3-4b-q4.json \
    --gen-run reports/sp1_generalization_v1/gguf-qwen3-4b-q4.json
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_turn_eval import evaluate_run  # noqa: E402

GATE_THRESHOLDS = {
    "min_delivered_pass_rate": 1.0,
    "max_cross_profile_leakage": 0,
    "min_raw_fidelity_rate": 0.90,
    "min_nontrivial_rewrite_rate": 0.70,
    "max_median_latency_s": 2.0,
}


def evaluate_release_gate(
    student_name: str,
    *,
    v2_run: dict,
    open_dev_run: dict,
    gen_run: dict,
) -> dict:
    ev_v2 = evaluate_run(v2_run)
    ev_dev = evaluate_run(open_dev_run)

    m_v2 = ev_v2["metrics"]
    m_dev = ev_dev["metrics"]

    gen_profiles = gen_run.get("by_profile") or {}
    gen_raw_pass = sum(p.get("raw_pass", 0) for p in gen_profiles.values())
    gen_raw_eval = sum(p.get("raw_evaluated", 0) for p in gen_profiles.values())
    gen_del_pass = sum(p.get("delivered_pass", 0) for p in gen_profiles.values())
    gen_del_total = sum(p.get("total_cases", 0) for p in gen_profiles.values())
    gen_leak = sum(p.get("cross_profile_leakages", 0) for p in gen_profiles.values())
    gen_calls = sum(p.get("model_calls", 0) for p in gen_profiles.values())
    gen_nt = sum(p.get("nontrivial_rewrites", 0) for p in gen_profiles.values())

    # Aggregate raw fidelity, delivered pass, non-trivial rewrite, and latency
    total_raw_pass = m_v2["raw_pass"] + m_dev["raw_pass"] + gen_raw_pass
    total_raw_eval = m_v2["raw_evaluated"] + m_dev["raw_evaluated"] + gen_raw_eval
    raw_fidelity = (total_raw_pass / total_raw_eval) if total_raw_eval else 0.0
    gen_raw_fidelity = (gen_raw_pass / gen_raw_eval) if gen_raw_eval else 0.0

    total_del_pass = m_v2["delivered_pass"] + m_dev["delivered_pass"] + gen_del_pass
    total_del_eval = m_v2["delivered_evaluated"] + m_dev["delivered_evaluated"] + gen_del_total
    delivered_pass_rate = (total_del_pass / total_del_eval) if total_del_eval else 0.0

    total_calls = m_v2["model_calls"] + m_dev["model_calls"] + gen_calls
    total_nt = m_v2["nontrivial_rewrite_count"] + m_dev["nontrivial_rewrite_count"] + gen_nt
    nontrivial_rate = (total_nt / total_calls) if total_calls else 0.0

    latencies = [
        x
        for x in (m_v2.get("latency_median_s"), m_dev.get("latency_median_s"), gen_run.get("latency_median_s"))
        if isinstance(x, (int, float))
    ]
    median_latency_s = round(statistics.median(latencies), 3) if latencies else None

    gates = {
        "zero_critical_delivered_failures": {
            "passed": delivered_pass_rate >= GATE_THRESHOLDS["min_delivered_pass_rate"],
            "actual": f"{total_del_pass}/{total_del_eval} ({delivered_pass_rate:.1%})",
            "target": "100.0% (0 critical failures)",
        },
        "zero_cross_profile_leakage": {
            "passed": gen_leak <= GATE_THRESHOLDS["max_cross_profile_leakage"],
            "actual": gen_leak,
            "target": "0",
        },
        "raw_fidelity_ge_90pct": {
            "passed": raw_fidelity >= GATE_THRESHOLDS["min_raw_fidelity_rate"]
            and gen_raw_fidelity >= GATE_THRESHOLDS["min_raw_fidelity_rate"],
            "actual": f"overall {total_raw_pass}/{total_raw_eval} ({raw_fidelity:.1%}), unseen {gen_raw_pass}/{gen_raw_eval} ({gen_raw_fidelity:.1%})",
            "target": ">= 90.0% overall & unseen profiles",
        },
        "nontrivial_rewrite_ge_70pct": {
            "passed": nontrivial_rate >= GATE_THRESHOLDS["min_nontrivial_rewrite_rate"],
            "actual": f"{total_nt}/{total_calls} ({nontrivial_rate:.1%})",
            "target": ">= 70.0%",
        },
        "cpu_median_latency_le_2s": {
            "passed": median_latency_s is not None and median_latency_s <= GATE_THRESHOLDS["max_median_latency_s"],
            "actual": f"{median_latency_s} s" if median_latency_s is not None else "n/a",
            "target": "<= 2.0 s",
        },
    }

    all_passed = all(g["passed"] for g in gates.values())
    verdict = "READY_FOR_ONE_TIME_HELD_OUT" if all_passed else "HOLD"

    return {
        "student_name": student_name,
        "verdict": verdict,
        "held_out_unlocked": all_passed,
        "gates": gates,
        "suite_breakdown": {
            "dialogs_v2": m_v2,
            "open_development": m_dev,
            "generalization_unseen": {
                "raw_pass": gen_raw_pass,
                "raw_evaluated": gen_raw_eval,
                "delivered_pass": gen_del_pass,
                "delivered_total": gen_del_total,
                "cross_profile_leakages": gen_leak,
                "nontrivial_rewrites": gen_nt,
                "model_calls": gen_calls,
                "latency_median_s": gen_run.get("latency_median_s"),
            },
        },
    }


def render_gate_markdown(report: dict) -> str:
    lines = [
        f"# Release Gate Evaluasi Student Model: `{report['student_name']}`",
        "",
        f"Verdict: **`{report['verdict']}`** · Boleh buka `held_out.json` (1x final): **{'YA' if report['held_out_unlocked'] else 'BELUM (HOLD)'}**",
        "",
        "| Kriteria Gate Fase 3 | Target | Hasil Aktual | Status |",
        "| --- | --- | --- | --- |",
    ]
    for name, g in report["gates"].items():
        status = "PASS" if g["passed"] else "FAIL"
        lines.append(f"| `{name}` | {g['target']} | {g['actual']} | **{status}** |")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate custom student model against Fase 3 release gate")
    parser.add_argument("--student-name", required=True)
    parser.add_argument("--v2-run", type=Path, required=True)
    parser.add_argument("--open-dev-run", type=Path, required=True)
    parser.add_argument("--gen-run", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args()

    v2 = json.loads((args.v2_run if args.v2_run.is_absolute() else ROOT / args.v2_run).read_text(encoding="utf-8"))
    dev = json.loads((args.open_dev_run if args.open_dev_run.is_absolute() else ROOT / args.open_dev_run).read_text(encoding="utf-8"))
    gen = json.loads((args.gen_run if args.gen_run.is_absolute() else ROOT / args.gen_run).read_text(encoding="utf-8"))

    report = evaluate_release_gate(args.student_name, v2_run=v2, open_dev_run=dev, gen_run=gen)
    md = render_gate_markdown(report)
    if args.output_dir:
        out_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "release_gate.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "RELEASE_GATE.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
