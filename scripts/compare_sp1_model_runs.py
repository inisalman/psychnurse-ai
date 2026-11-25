"""Bandingkan dua run eksperimen SP1 berpasangan per giliran.

  python3 scripts/compare_sp1_model_runs.py \\
    reports/sp1_model_followup/gemma-a \\
    reports/sp1_model_followup/gemma-b
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_model_audit import compare_generation_runs  # noqa: E402


def _load_run(directory):
    path = Path(directory)
    if not path.is_absolute():
        path = ROOT / path
    files = sorted(p for p in path.glob("*.json") if p.name != "summary.json")
    if len(files) != 1:
        raise SystemExit(f"{path} harus berisi tepat satu JSON runtime, ada {len(files)}")
    return json.loads(files[0].read_text(encoding="utf-8")), files[0]


def _latencies(run):
    return [
        turn["latency_s"]
        for case in run.get("cases", [])
        for turn in case.get("turns", [])
        if isinstance(turn.get("latency_s"), (int, float))
    ]


def _percentile(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((len(ordered) - 1) * fraction)))
    return ordered[index]


def _compact(text):
    if not text:
        return ""
    return " ".join(str(text).split())


def render_comparison(run_a, run_b, path_a, path_b):
    comparison = compare_generation_runs(run_a, run_b)
    lat_a = _latencies(run_a)
    lat_b = _latencies(run_b)
    lines = [
        "# Banding EOS Gemma 3 270M IT, eksperimen 1",
        "",
        f"Run A `{run_a.get('stop_mode')}`: `{path_a}`",
        f"Run B `{run_b.get('stop_mode')}`: `{path_b}`",
        f"Split: `{run_a.get('split')}` vs `{run_b.get('split')}`.",
        f"Checkpoint: `{run_a.get('hf_id')}` revisi `{run_a.get('checkpoint_revision')}`.",
        f"Hash kasus A `{ (run_a.get('hashes') or {}).get('cases_sha256') }` B `{(run_b.get('hashes') or {}).get('cases_sha256')}`.",
        "Held-out tidak dibuka.",
        "",
        "## Penghentian dan latensi",
        "",
        "| Run | Mode stop | EOS efektif | max_new_tokens | turn_end | eos | n latensi | median | p95 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for label, run, lat in (("A", run_a, lat_a), ("B", run_b, lat_b)):
        stops = (run.get("summary") or {}).get("stop_reasons") or comparison[label.lower()]
        eos = run.get("effective_stop_ids") or (run.get("generation") or {}).get("eos_token_id")
        median = round(statistics.median(lat), 3) if lat else ""
        p95 = round(_percentile(lat, 0.95), 3) if lat else ""
        lines.append(
            f"| {label} | {run.get('stop_mode')} | {eos} | {stops.get('max_new_tokens', 0)} | "
            f"{stops.get('turn_end', 0)} | {stops.get('eos', 0)} | {len(lat)} | {median} | {p95} |"
        )
    lines.extend([
        "",
        f"Giliran berpasangan: {comparison['paired_turns']}. Teks berubah: {comparison['text_changed']}.",
        "",
        "## Pasangan yang isinya berubah",
        "",
    ])
    changed = [pair for pair in comparison["pairs"] if pair["text_changed"]]
    if not changed:
        lines.append("Tidak ada perbedaan teks pada giliran berpasangan.")
    for pair in changed:
        lines.append(
            f"- `{pair['case_id']}` giliran {pair['turn_index']} "
            f"stop {pair['a_stop']}→{pair['b_stop']} token {pair['a_new_tokens']}→{pair['b_new_tokens']}"
        )
        lines.append(f"  A: {_compact(pair['a_response'])}")
        lines.append(f"  B: {_compact(pair['b_response'])}")
    lines.extend(["", "## Pasangan yang isinya sama", ""])
    same = [pair for pair in comparison["pairs"] if not pair["text_changed"]]
    if not same:
        lines.append("Semua giliran berpasangan berubah.")
    for pair in same:
        lines.append(
            f"- `{pair['case_id']}` giliran {pair['turn_index']} stop {pair['a_stop']}→{pair['b_stop']}"
        )
    lines.append("")
    return "\n".join(lines), comparison


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run_a")
    parser.add_argument("run_b")
    parser.add_argument("--output", default="reports/sp1_model_followup/COMPARE_EOS.md")
    args = parser.parse_args()
    run_a, path_a = _load_run(args.run_a)
    run_b, path_b = _load_run(args.run_b)
    text, comparison = render_comparison(run_a, run_b, path_a.relative_to(ROOT), path_b.relative_to(ROOT))
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    (output.parent / "COMPARE_EOS.json").write_text(
        json.dumps(comparison, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Wrote {output.relative_to(ROOT)}")
    print(text)


if __name__ == "__main__":
    main()
