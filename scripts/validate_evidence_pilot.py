"""Validate evidence references and report readiness without granting approval."""
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/evidence/pilot_v1"


def validate(sources, items):
    errors = []
    source_ids = [s.get("source_id") for s in sources]
    evidence_ids = [e.get("evidence_id") for e in items]
    if len(set(source_ids)) != len(source_ids):
        errors.append("Duplicate source_id")
    if len(set(evidence_ids)) != len(evidence_ids):
        errors.append("Duplicate evidence_id")
    lookup = {s.get("source_id"): s for s in sources}
    for s in sources:
        for key in ("source_id", "citation", "url", "source_type", "retrieved_on", "access_observation", "rights_observation", "limitations", "review_status", "training_permission"):
            if not isinstance(s.get(key), str) or not s[key].strip():
                errors.append(f"{s.get('source_id')}: missing/invalid {key}")
        u = urlparse(s.get("url", ""))
        if u.scheme not in {"https", "http"} or not u.netloc:
            errors.append(f"{s.get('source_id')}: invalid URL")
    ready = []
    for e in items:
        eid = e.get("evidence_id")
        for key in ("evidence_id", "source_location", "finding_paraphrase_id", "clinical_interpretation_draft", "simulation_proposal", "uncertainty", "extraction_confidence", "review_status"):
            if not isinstance(e.get(key), str) or not e[key].strip():
                errors.append(f"{eid}: missing/invalid {key}")
        refs = e.get("source_ids")
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) for x in refs):
            errors.append(f"{eid}: source_ids must be nonempty string list")
            refs = []
        unknown = [x for x in refs if x not in lookup]
        if unknown:
            errors.append(f"{eid}: unknown sources {unknown}")
        if type(e.get("approved_for_generation")) is not bool:
            errors.append(f"{eid}: approved_for_generation must be boolean")
        if e.get("approved_for_generation"):
            if e.get("review_status") != "approved":
                errors.append(f"{eid}: generation approval without approved evidence review")
            if any(lookup.get(x, {}).get("review_status") != "approved" for x in refs):
                errors.append(f"{eid}: unapproved source review")
            if any(lookup.get(x, {}).get("training_permission") != "cleared_for_intended_use" for x in refs):
                errors.append(f"{eid}: intended-use permission not cleared")
            if not e.get("reviewer") or not e.get("reviewed_on"):
                errors.append(f"{eid}: missing reviewer/date")
            if refs and not unknown and not any(x.startswith(f"{eid}:") for x in errors):
                ready.append(eid)
    return errors, ready


def main():
    sources = json.loads((BASE / "sources.json").read_text())
    items = [json.loads(line) for line in (BASE / "evidence.jsonl").read_text().splitlines() if line.strip()]
    errors, ready = validate(sources, items)
    report = {
        "structural_validation": "fail" if errors else "pass",
        "source_count": len(sources), "evidence_count": len(items),
        "errors": errors, "generation_ready_ids": ready,
        "readiness": "not_ready" if not ready or errors else "approved_subset_only",
        "limits": "Checks data structure and approval consistency only; does not verify truth, legal permission, source passage accuracy or clinical validity.",
    }
    out = ROOT / "reports/evidence_pilot_validation.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
