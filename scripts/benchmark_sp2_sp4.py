"""Run SP2-SP4 basic evaluation & guardrail benchmark and write reports."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp_turn_eval import render_sp2_sp4_summary_markdown, run_sp2_sp4_benchmark


def main() -> int:
    out_dir = ROOT / "reports/sp2_sp4_eval_v1"
    out_dir.mkdir(parents=True, exist_ok=True)
    report = run_sp2_sp4_benchmark()
    (out_dir / "results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md = render_sp2_sp4_summary_markdown(report)
    (out_dir / "SUMMARY.md").write_text(md, encoding="utf-8")
    o = report["overall"]
    print(f"SP2-SP4 Evaluation: {o['passed']}/{o['total']} ({o['rate']:.1%})")
    for sp, stat in report["by_sp"].items():
        print(f"  {sp}: {stat['passed']}/{stat['total']} ({stat['rate']:.0%})")
    return 0 if o["passed"] == o["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
