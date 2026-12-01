"""Load and validate SP1-SP4 station specifications for PsychNurse AI."""

from __future__ import annotations

import json
from pathlib import Path

from scenarios.sp1_spec import SPEC_PATH as SP1_SPEC_PATH, validate_sp1_spec

ROOT = Path(__file__).resolve().parents[1]

SPEC_PATHS = {
    "SP1": SP1_SPEC_PATH,
    "SP2": ROOT / "data/scenarios/ardi_sp2_v1.json",
    "SP3": ROOT / "data/scenarios/ardi_sp3_v1.json",
    "SP4": ROOT / "data/scenarios/ardi_sp4_v1.json",
}

SUPPORTED_SPS = tuple(SPEC_PATHS.keys())

EXPECTED_SKILLS = {
    "SP1": "pengkajian_menghardik",
    "SP2": "penggunaan_obat",
    "SP3": "bercakap_cakap",
    "SP4": "aktivitas_terjadwal",
}

REQUIRED_FACT_STATUSES = {"known", "unknown", "unassessed"}

REQUIRED_DIMENSIONS_BY_SP = {
    "SP2": {"pengetahuan_obat", "hambatan_obat", "jadwal_obat"},
    "SP3": {"kebiasaan_interaksi", "lawan_bicara", "topik_nyaman"},
    "SP4": {"minat_aktivitas", "waktu_luang"},
}

ALLOWED_PRACTICE_STATUSES_BY_SP = {
    "SP2": {
        "completed_teachback_and_commitment",
        "declined",
        "not_offered",
        "missing_evaluation",
        "explained_no_commitment",
    },
    "SP3": {
        "practiced",
        "declined",
        "not_offered",
        "willing_not_practiced",
        "incorrect_then_retry",
        "reexplained",
    },
    "SP4": {
        "plan_agreed_not_performed",
        "declined",
        "not_offered",
        "plan_missing_evaluation",
        "willing_no_plan_details",
    },
}


def load_sp_spec(sp_id: str, path: Path | None = None) -> dict:
    if sp_id not in SPEC_PATHS:
        raise ValueError(f"Sesi SP tidak dikenal: {sp_id}")
    target = Path(path) if path is not None else SPEC_PATHS[sp_id]
    return json.loads(target.read_text(encoding="utf-8"))


def load_all_sp_specs() -> dict[str, dict]:
    return {sp_id: load_sp_spec(sp_id) for sp_id in ("SP1", "SP2", "SP3", "SP4")}


def validate_sp_spec(spec: dict) -> dict:
    sp_id = spec.get("sp_id")
    if sp_id == "SP1":
        return validate_sp1_spec(spec)
    if sp_id not in {"SP2", "SP3", "SP4"}:
        raise ValueError(f"sp_id tidak dikenal: {sp_id}")

    required_keys = (
        "schema_version",
        "sp_id",
        "skill_id",
        "profile_id",
        "review_status",
        "lecturer_review_required",
        "mapping_decision",
        "source_ids",
        "evidence_ids",
        "briefing",
        "initial_conditions",
        "facts",
        "assessment_dimensions",
        "practice",
        "closure",
        "rubric",
        "sample_debrief",
        "example_transcripts",
    )
    missing = [key for key in required_keys if key not in spec]
    if missing:
        raise ValueError(f"Spec {sp_id} kekurangan kunci: {', '.join(missing)}")

    if spec["skill_id"] != EXPECTED_SKILLS[sp_id]:
        raise ValueError(f"skill_id untuk {sp_id} harus {EXPECTED_SKILLS[sp_id]}")
    if spec.get("mapping_decision") != "RD-001":
        raise ValueError(f"Spec {sp_id} wajib merujuk RD-001")

    briefing = spec["briefing"]
    for key in ("title", "setting", "student_role", "patient_summary", "goals", "out_of_scope"):
        if not briefing.get(key):
            raise ValueError(f"Briefing {sp_id} kekurangan {key}")
    if len(briefing["goals"]) < 3:
        raise ValueError(f"Briefing {sp_id} perlu minimal tiga tujuan")

    init_cond = spec["initial_conditions"]
    if "entry_mode_direct_demo" not in init_cond:
        raise ValueError(f"Spec {sp_id} perlu entry_mode_direct_demo untuk demo langsung")
    state = init_cond.get("state") or {}
    for key in ("trust", "distress", "openness", "lifecycle"):
        if key not in state:
            raise ValueError(f"initial_conditions.state {sp_id} kekurangan {key}")

    facts = spec["facts"]
    if not isinstance(facts, list) or not facts:
        raise ValueError(f"facts {sp_id} harus berupa daftar")
    fact_map = {}
    for item in facts:
        if item.get("status") not in REQUIRED_FACT_STATUSES:
            raise ValueError(f"Status fakta tidak dikenal pada {sp_id}: {item.get('id')}")
        if not item.get("id") or not item.get("prompt"):
            raise ValueError(f"Setiap fakta pada {sp_id} butuh id dan prompt")
        fact_map[item["id"]] = item

    # SP-specific safety & governance invariants
    if sp_id == "SP2":
        med_prog = spec.get("medication_program")
        if not isinstance(med_prog, dict):
            raise ValueError("Spec SP2 wajib memiliki medication_program")
        if not med_prog.get("approved_for_runtime", False):
            # When unapproved, exact name & dosage must remain unassessed/null
            if med_prog.get("medication_name") is not None or med_prog.get("dosage") is not None:
                raise ValueError("SP2 medication_name/dosage tidak boleh terisi saat approved_for_runtime=false")
            if fact_map.get("medication_name", {}).get("status") != "unassessed":
                raise ValueError("SP2 medication_name wajib unassessed sebelum review dosen")
            if fact_map.get("medication_dosage", {}).get("status") != "unassessed":
                raise ValueError("SP2 medication_dosage wajib unassessed sebelum review dosen")
        if fact_map.get("medication_taken_now", {}).get("value") != "discussed_only_not_administered":
            raise ValueError("SP2 tidak boleh menyatakan obat sudah diminum saat diskusi")
    elif sp_id == "SP4":
        activities = spec.get("allowed_activities")
        if not isinstance(activities, list) or len(activities) < 3:
            raise ValueError("Spec SP4 wajib memiliki minimal 3 allowed_activities sesuai profil")
        if fact_map.get("activity_execution_status", {}).get("value") != "discussed_not_performed":
            raise ValueError("SP4 wajib menjaga activity_execution_status=discussed_not_performed")
        phys = (spec.get("rubric") or {}).get("sp_execution", {}).get("physical_execution", {})
        if phys.get("fixed_status") != "not_evaluable":
            raise ValueError("Rubrik SP4 wajib menetapkan physical_execution.fixed_status='not_evaluable'")

    dim_ids = {item["id"] for item in spec["assessment_dimensions"]}
    if dim_ids != REQUIRED_DIMENSIONS_BY_SP[sp_id]:
        raise ValueError(f"Dimensi pengkajian {sp_id} tidak cocok: {sorted(dim_ids)}")

    transcripts = spec["example_transcripts"]
    if len(transcripts) < 4:
        raise ValueError(f"Spec {sp_id} perlu minimal 4 contoh transkrip")
    allowed_statuses = ALLOWED_PRACTICE_STATUSES_BY_SP[sp_id]
    for item in transcripts:
        if len(item.get("turns", [])) < 2:
            raise ValueError(f"Transkrip {item.get('id')} terlalu pendek")
        st = (item.get("expected_debrief") or {}).get("practice_status")
        if st not in allowed_statuses:
            raise ValueError(f"practice_status tidak dikenal pada {sp_id}/{item.get('id')}: {st}")

    suggestion = (spec.get("sample_debrief") or {}).get("next_attempt_suggestion", {}).get("action", "")
    if not suggestion or "—" in suggestion:
        raise ValueError(f"Saran debrief {sp_id} kosong atau memakai em dash")

    return spec
