"""AI vs Lecturer Debrief Calibration Tool (Exact Agreement & Cohen's Kappa).

Supports:
  1. `--generate-template`: Generates `data/evaluation/lecturer_calibration_template_v1.json`
     from the 6 official SP1 example transcripts so nursing lecturers can score them blind.
  2. `--input <rated.json>`: Runs AI debrief (rule or hybrid) on each transcript, compares
     against `lecturer_ratings`, computes per-criterion & macro Exact Agreement and Cohen's
     Kappa, flags any clinical overclaims (`AI=met` while `lecturer!=met`), and writes
     `CALIBRATION_REPORT.md` + `calibration_results.json`.

Usage:
  python scripts/compare_debrief_vs_lecturer.py --generate-template
  python scripts/compare_debrief_vs_lecturer.py --input path/to/rated_by_lecturer.json --output-dir reports/sp1_calibration_v1
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.debrief import evaluate_sp1_session  # noqa: E402
from scenarios.debrief_hybrid import evaluate_sp1_session_hybrid  # noqa: E402
from scenarios.debrief_sp2_sp4 import evaluate_sp_session  # noqa: E402
from scenarios.sp1_spec import load_sp1_spec  # noqa: E402
from scenarios.sp_specs import SUPPORTED_SPS, load_sp_spec  # noqa: E402

TEMPLATE_PATH = ROOT / "data/evaluation/lecturer_calibration_template_v1.json"
TEMPLATE_SP1_SP4_PATH = ROOT / "data/evaluation/lecturer_calibration_template_sp1_sp4_v1.json"

CRITERIA_KEYS = (
    ("communication", "non_judgemental"),
    ("communication", "empathy"),
    ("communication", "respects_refusal"),
    ("sp_execution", "explanation"),
    ("sp_execution", "offer"),
    ("sp_execution", "willingness"),
    ("sp_execution", "practice"),
    ("sp_execution", "evaluation"),
)

SP_CRITERIA_KEYS = {
    "SP1": CRITERIA_KEYS,
    "SP2": (
        ("communication", "non_judgemental"),
        ("communication", "empathy"),
        ("communication", "respects_refusal"),
        ("sp_execution", "assessment"),
        ("sp_execution", "explanation"),
        ("sp_execution", "teach_back"),
        ("sp_execution", "offer"),
        ("sp_execution", "willingness"),
        ("sp_execution", "evaluation"),
    ),
    "SP3": CRITERIA_KEYS,
    "SP4": (
        ("communication", "non_judgemental"),
        ("communication", "empathy"),
        ("communication", "respects_refusal"),
        ("sp_execution", "assessment"),
        ("sp_execution", "explanation"),
        ("sp_execution", "offer"),
        ("sp_execution", "willingness"),
        ("sp_execution", "plan_agreed"),
        ("sp_execution", "physical_execution"),
        ("sp_execution", "evaluation"),
    ),
}

VALID_STATUSES = {
    "communication.non_judgemental": ["met", "not_met"],
    "communication.empathy": ["met", "not_offered", "not_met"],
    "communication.respects_refusal": ["met", "not_met", "insufficient_evidence", "not_applicable"],
    "sp_execution.assessment": ["met", "not_offered"],
    "sp_execution.explanation": ["met", "not_offered"],
    "sp_execution.teach_back": ["met", "not_observed"],
    "sp_execution.offer": ["met", "not_offered"],
    "sp_execution.willingness": ["willing", "declined", "not_asked"],
    "sp_execution.practice": ["met", "incorrect", "not_practiced", "not_offered", "not_evaluable"],
    "sp_execution.plan_agreed": ["met", "not_agreed", "not_offered", "not_evaluable"],
    "sp_execution.physical_execution": ["not_evaluable"],
    "sp_execution.evaluation": ["met", "not_offered", "not_evaluable"],
}

OVERCLAIM_KEYS = {
    "sp_execution.practice",
    "sp_execution.evaluation",
    "sp_execution.teach_back",
    "sp_execution.plan_agreed",
    "sp_execution.physical_execution",
}


def cohens_kappa(y_true: list[str], y_pred: list[str]) -> tuple[float, str | None]:
    """Compute Cohen's kappa between two categorical rating lists."""
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("Rating lists must be non-empty and of equal length.")
    n = len(y_true)
    po = sum(1 for a, b in zip(y_true, y_pred) if a == b) / n
    c_true = Counter(y_true)
    c_pred = Counter(y_pred)
    labels = set(c_true) | set(c_pred)
    pe = sum((c_true[lbl] / n) * (c_pred[lbl] / n) for lbl in labels)
    if abs(1.0 - pe) < 1e-12:
        if abs(po - 1.0) < 1e-12:
            return 1.0, "single_class_perfect_agreement"
        return 0.0, "degenerate_expected_agreement"
    return round((po - pe) / (1.0 - pe), 4), None


def generate_lecturer_template(output_path: Path = TEMPLATE_PATH) -> dict:
    spec = load_sp1_spec()
    items = []
    for ex in spec["example_transcripts"]:
        items.append({
            "transcript_id": ex["id"],
            "title": ex.get("title") or ex["id"],
            "turns": ex["turns"],
            "lecturer_ratings": {
                f"{sec}.{name}": None
                for sec, name in CRITERIA_KEYS
            },
            "lecturer_notes": "",
        })
    payload = {
        "schema_version": "1.0",
        "purpose": "Blind clinical lecturer rating sheet for PsychNurse SP1 debrief calibration",
        "instructions": "Isi setiap nilai di `lecturer_ratings` sesuai `valid_statuses` tanpa melihat hasil AI terlebih dahulu.",
        "valid_statuses": VALID_STATUSES,
        "transcripts": items,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def generate_sp1_sp4_template(output_path: Path = TEMPLATE_SP1_SP4_PATH) -> dict:
    """Generate unified blind calibration sheet covering SP1, SP2, SP3, and SP4."""
    items = []
    for sp in SUPPORTED_SPS:
        spec = load_sp_spec(sp)
        criteria = SP_CRITERIA_KEYS[sp]
        for ex in spec.get("example_transcripts") or []:
            items.append({
                "transcript_id": f"{sp.lower()}:{ex['id']}",
                "sp": sp,
                "skill_id": spec.get("skill_id"),
                "title": ex.get("title") or ex["id"],
                "turns": ex["turns"],
                "lecturer_ratings": {
                    f"{sec}.{name}": None
                    for sec, name in criteria
                },
                "lecturer_notes": "",
            })
    payload = {
        "schema_version": "2.0",
        "purpose": "Blind clinical lecturer rating sheet for PsychNurse SP1-SP4 debrief calibration (Diagnosa Halusinasi Pendengaran)",
        "instructions": "Isi setiap nilai di `lecturer_ratings` sesuai `valid_statuses` tanpa melihat hasil AI terlebih dahulu. Catatan khusus: untuk SP4, `sp_execution.physical_execution` selalu `not_evaluable`.",
        "valid_statuses": VALID_STATUSES,
        "transcripts": items,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def compare_ratings(rated_payload: dict, *, evaluator: str = "hybrid") -> dict:
    spec_cache = {"SP1": load_sp1_spec()}
    eval_sp1 = evaluate_sp1_session_hybrid if evaluator == "hybrid" else evaluate_sp1_session

    per_criterion_pairs: dict[str, tuple[list[str], list[str]]] = {}
    per_sp_pairs: dict[str, tuple[list[str], list[str]]] = {}
    disagreements: list[dict] = []
    clinical_overclaims: list[dict] = []

    for item in rated_payload.get("transcripts") or []:
        tid = item["transcript_id"]
        sp = (item.get("sp") or "SP1").upper()
        criteria = SP_CRITERIA_KEYS.get(sp, CRITERIA_KEYS)
        lect = item.get("lecturer_ratings") or {}
        history = [
            {
                "user": t["user"],
                "patient": t["patient"],
                "event": t.get("event", "neutral"),
                "routing": t.get("routing", ""),
            }
            for t in item.get("turns") or []
        ]
        if sp == "SP1":
            ai_debrief = eval_sp1(history, spec_cache["SP1"])
        else:
            if sp not in spec_cache:
                spec_cache[sp] = load_sp_spec(sp)
            ai_debrief = evaluate_sp_session(sp, history, spec_cache[sp])

        sp_true, sp_pred = per_sp_pairs.setdefault(sp, ([], []))

        for sec, name in criteria:
            key = f"{sec}.{name}"
            per_criterion_pairs.setdefault(key, ([], []))
            l_val = lect.get(key)
            if l_val is None:
                continue
            a_val = ai_debrief[sec][name]["status"]
            per_criterion_pairs[key][0].append(str(l_val))
            per_criterion_pairs[key][1].append(str(a_val))
            sp_true.append(str(l_val))
            sp_pred.append(str(a_val))

            if str(l_val) != str(a_val):
                entry = {
                    "transcript_id": tid,
                    "sp": sp,
                    "criterion": key,
                    "lecturer": str(l_val),
                    "ai": str(a_val),
                    "ai_quotes": ai_debrief[sec][name].get("quotes") or [],
                }
                disagreements.append(entry)
                if key in OVERCLAIM_KEYS and a_val == "met" and l_val != "met":
                    clinical_overclaims.append(entry)

    criterion_metrics: dict[str, dict] = {}
    all_lect: list[str] = []
    all_ai: list[str] = []
    for key, (y_true, y_pred) in per_criterion_pairs.items():
        if not y_true:
            criterion_metrics[key] = {"n": 0, "exact_agreement": None, "cohens_kappa": None, "note": "no_lecturer_ratings"}
            continue
        exact = sum(1 for a, b in zip(y_true, y_pred) if a == b) / len(y_true)
        kappa, note = cohens_kappa(y_true, y_pred)
        criterion_metrics[key] = {
            "n": len(y_true),
            "exact_agreement": round(exact, 4),
            "cohens_kappa": kappa,
            "note": note,
        }
        all_lect.extend(y_true)
        all_ai.extend(y_pred)

    per_sp_metrics: dict[str, dict] = {}
    for sp, (y_true, y_pred) in per_sp_pairs.items():
        if not y_true:
            per_sp_metrics[sp] = {"n": 0, "exact_agreement": None, "cohens_kappa": None}
            continue
        exact = sum(1 for a, b in zip(y_true, y_pred) if a == b) / len(y_true)
        kappa, note = cohens_kappa(y_true, y_pred)
        per_sp_metrics[sp] = {
            "n": len(y_true),
            "exact_agreement": round(exact, 4),
            "cohens_kappa": kappa,
            "note": note,
        }

    overall_exact = round(sum(1 for a, b in zip(all_lect, all_ai) if a == b) / len(all_lect), 4) if all_lect else None
    overall_kappa, overall_note = cohens_kappa(all_lect, all_ai) if all_lect else (None, "no_lecturer_ratings")

    return {
        "evaluator": evaluator,
        "total_rated_pairs": len(all_lect),
        "overall_exact_agreement": overall_exact,
        "overall_cohens_kappa": overall_kappa,
        "overall_note": overall_note,
        "clinical_overclaims_count": len(clinical_overclaims),
        "clinical_overclaims": clinical_overclaims,
        "per_sp": per_sp_metrics,
        "per_criterion": criterion_metrics,
        "disagreements": disagreements,
    }


def render_calibration_markdown(report: dict) -> str:
    lines = [
        f"# Laporan Kalibrasi Debrief AI (`{report['evaluator']}`) vs Dosen",
        "",
        f"- Total pasangan kriteria dinilai: **{report['total_rated_pairs']}**",
        f"- Exact Agreement keseluruhan: **{report['overall_exact_agreement']:.1%}**" if report["overall_exact_agreement"] is not None else "- Exact Agreement keseluruhan: **n/a**",
        f"- Cohen's Kappa keseluruhan: **{report['overall_cohens_kappa']}**" if report["overall_cohens_kappa"] is not None else "- Cohen's Kappa keseluruhan: **n/a**",
        f"- Klaim keterampilan tanpa bukti (AI=`met` vs Dosen≠`met`): **{report['clinical_overclaims_count']}** (target: **0**)",
        "",
        "| Kriteria Rubrik | N | Exact Agreement | Cohen's Kappa | Catatan |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for key, m in report["per_criterion"].items():
        ea = f"{m['exact_agreement']:.1%}" if m["exact_agreement"] is not None else "n/a"
        kp = str(m["cohens_kappa"]) if m["cohens_kappa"] is not None else "n/a"
        lines.append(f"| `{key}` | {m['n']} | {ea} | {kp} | {m.get('note') or '-'} |")

    if report.get("per_sp"):
        lines.extend([
            "",
            "## Ringkasan per SP",
            "",
            "| SP | N | Exact Agreement | Cohen's Kappa |",
            "| --- | ---: | ---: | ---: |",
        ])
        for sp, m in report["per_sp"].items():
            ea = f"{m['exact_agreement']:.1%}" if m["exact_agreement"] is not None else "n/a"
            kp = str(m["cohens_kappa"]) if m["cohens_kappa"] is not None else "n/a"
            lines.append(f"| `{sp}` | {m['n']} | {ea} | {kp} |")

    if report["disagreements"]:
        lines.extend(["", "## Rincian Ketidaksepakatan", ""])
        for d in report["disagreements"]:
            lines.append(f"- `{d['transcript_id']}` · `{d['criterion']}`: Dosen=`{d['lecturer']}` vs AI=`{d['ai']}` (quotes={d['ai_quotes']})")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare PsychNurse AI debrief against nursing lecturer ratings (SP1-SP4)")
    parser.add_argument("--generate-template", action="store_true", help="Generate SP1 blind calibration template")
    parser.add_argument("--generate-sp1-sp4-template", action="store_true", help="Generate unified SP1-SP4 blind calibration template")
    parser.add_argument("--template-path", type=Path, default=None)
    parser.add_argument("--input", type=Path, default=None)
    parser.add_argument("--evaluator", choices=["rule", "hybrid"], default="hybrid")
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args()

    if args.generate_sp1_sp4_template:
        target = args.template_path or TEMPLATE_SP1_SP4_PATH
        out = target if target.is_absolute() else ROOT / target
        payload = generate_sp1_sp4_template(out)
        print(json.dumps({"generated": str(out), "transcripts": len(payload["transcripts"])}, indent=2))
        return

    if args.generate_template:
        target = args.template_path or TEMPLATE_PATH
        out = target if target.is_absolute() else ROOT / target
        payload = generate_lecturer_template(out)
        print(json.dumps({"generated": str(out), "transcripts": len(payload["transcripts"])}, indent=2))
        return

    if not args.input:
        raise ValueError("Berikan --generate-template atau --input <rated_json>.")

    in_path = args.input if args.input.is_absolute() else ROOT / args.input
    rated = json.loads(in_path.read_text(encoding="utf-8"))
    report = compare_ratings(rated, evaluator=args.evaluator)
    md = render_calibration_markdown(report)
    if args.output_dir:
        out_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "calibration_results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        (out_dir / "CALIBRATION_REPORT.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
