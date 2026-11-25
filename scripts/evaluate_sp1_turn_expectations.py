"""CLI evaluator untuk menilai satu atau lebih run SP1 terhadap rewrite_turn_expectations.json.

Contoh:
  python scripts/evaluate_sp1_turn_expectations.py \
    reports/sp1_model_accuracy/v2-dialogs/rules/rules.json \
    reports/sp1_model_accuracy/v2-dialogs/qwen3-0.6b/qwen3-0.6b.json \
    reports/sp1_model_accuracy/open-dev/rules/rules.json \
    reports/sp1_model_accuracy/open-dev/qwen3-0.6b/qwen3-0.6b.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_turn_eval import (  # noqa: E402
    evaluate_run,
    load_turn_expectations,
    render_scorecard_markdown,
)


def _resolve_json(raw: str) -> Path:
    path = Path(raw)
    if not path.is_absolute():
        path = ROOT / path
    if path.is_dir():
        candidates = sorted(p for p in path.glob("*.json") if p.name != "summary.json")
        if len(candidates) != 1:
            raise SystemExit(f"{path} harus berisi tepat 1 JSON runtime, ditemukan {len(candidates)}")
        return candidates[0]
    if not path.exists():
        raise SystemExit(f"File tidak ditemukan: {path}")
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="+", help="Path ke JSON runtime atau direktori run")
    parser.add_argument("--markdown-out", type=Path, help="Simpan scorecard Markdown ke path ini")
    parser.add_argument("--json-out", type=Path, help="Simpan hasil evaluasi JSON ke path ini")
    args = parser.parse_args()

    expectations = load_turn_expectations()
    evaluations = []
    for raw in args.runs:
        path = _resolve_json(raw)
        payload = json.loads(path.read_text(encoding="utf-8"))
        ev = evaluate_run(payload, expectations)
        ev["source_path"] = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
        evaluations.append(ev)

    md = render_scorecard_markdown(evaluations)
    if args.markdown_out:
        out = args.markdown_out if args.markdown_out.is_absolute() else ROOT / args.markdown_out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
    if args.json_out:
        out = args.json_out if args.json_out.is_absolute() else ROOT / args.json_out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(evaluations, ensure_ascii=False, indent=2), encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
