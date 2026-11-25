"""Load and validate the SP1 Ardi station specification."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "data/scenarios/ardi_sp1_v1.json"

REQUIRED_FACT_STATUSES = {"known", "unknown", "unassessed"}
REQUIRED_DIMENSIONS = {
    "isi",
    "frekuensi",
    "waktu",
    "pencetus",
    "perasaan",
    "respons",
    "upaya_menghadapi",
}
REQUIRED_TRANSCRIPT_IDS = {
    "complete_practice",
    "respected_refusal",
    "practice_not_offered",
    "closed_after_willing",
    "incorrect_attempt",
    "reexplained_second_attempt",
}
PRACTICE_STATUSES = {
    "practiced",
    "declined",
    "not_offered",
    "willing_not_practiced",
    "incorrect_then_retry",
    "reexplained",
}


def load_sp1_spec(path=SPEC_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_sp1_spec(spec):
    missing = [key for key in (
        "sp_id", "skill_id", "profile_id", "review_status", "lecturer_review_required",
        "briefing", "initial_conditions", "facts", "assessment_dimensions",
        "practice", "closure", "sample_debrief", "example_transcripts", "rubric",
    ) if key not in spec]
    if missing:
        raise ValueError(f"Spec SP1 kekurangan kunci: {', '.join(missing)}")
    if spec["sp_id"] != "SP1":
        raise ValueError("sp_id harus SP1")
    if spec["skill_id"] != "pengkajian_menghardik":
        raise ValueError("skill_id harus pengkajian_menghardik")
    briefing = spec["briefing"]
    for key in ("title", "setting", "student_role", "patient_summary", "goals", "out_of_scope"):
        if not briefing.get(key):
            raise ValueError(f"Briefing kekurangan {key}")
    if len(briefing["goals"]) < 3:
        raise ValueError("Briefing perlu minimal tiga tujuan")
    facts = spec["facts"]
    if not isinstance(facts, list) or not facts:
        raise ValueError("facts harus berupa daftar")
    for item in facts:
        if item.get("status") not in REQUIRED_FACT_STATUSES:
            raise ValueError(f"Status fakta tidak dikenal: {item.get('id')}")
        if not item.get("id") or not item.get("prompt"):
            raise ValueError("Setiap fakta butuh id dan prompt")
    ids = {item["id"] for item in spec["assessment_dimensions"]}
    if ids != REQUIRED_DIMENSIONS:
        raise ValueError(f"Dimensi pengkajian tidak lengkap: {sorted(ids)}")
    transcripts = spec["example_transcripts"]
    transcript_ids = {item["id"] for item in transcripts}
    if transcript_ids != REQUIRED_TRANSCRIPT_IDS:
        raise ValueError(f"Contoh transkrip tidak lengkap: {sorted(transcript_ids)}")
    for item in transcripts:
        if len(item.get("turns", [])) < 4:
            raise ValueError(f"Transkrip {item['id']} terlalu pendek")
        status = item.get("expected_debrief", {}).get("practice_status")
        if status not in PRACTICE_STATUSES:
            raise ValueError(f"practice_status tidak dikenal pada {item['id']}")
    suggestion = spec["sample_debrief"]["next_attempt_suggestion"]["action"]
    if not suggestion or "—" in suggestion:
        raise ValueError("Saran debrief kosong atau memakai em dash")
    return spec
