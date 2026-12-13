"""Load and validate HDR-02 (Harga Diri Rendah Kronis) profiles and SP1-SP4 specs."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

HDR_PROFILE_PATH = ROOT / "data/scenarios/sari_hdr_profile_v1.json"
HDR_EVAL_PATH = ROOT / "data/evaluation/hdr_profiles_v1.json"
HDR_SPEC_PATHS = {
    "SP1": ROOT / "data/scenarios/sari_hdr_sp1_v1.json",
    "SP2": ROOT / "data/scenarios/sari_hdr_sp2_v1.json",
    "SP3": ROOT / "data/scenarios/sari_hdr_sp3_v1.json",
    "SP4": ROOT / "data/scenarios/sari_hdr_sp4_v1.json",
}

HDR_EXPECTED_SKILLS = {
    "SP1": "hdr_identifikasi_latih1",
    "SP2": "hdr_latih_kemampuan2",
    "SP3": "hdr_latih_kemampuan3",
    "SP4": "hdr_latih_kemampuan4",
}

HDR_REQUIRED_FACT_STATUSES = {"known", "unknown", "unassessed"}

HDR_REQUIRED_DIMENSIONS_BY_SP = {
    "SP1": {"penilaian_diri", "pencetus_perasaan", "aspek_positif"},
    "SP2": {"evaluasi_jadwal_sebelumnya", "pilihan_kemampuan_2"},
    "SP3": {"evaluasi_jadwal_sebelumnya", "pilihan_kemampuan_3"},
    "SP4": {"evaluasi_jadwal_keseluruhan", "pilihan_kemampuan_4"},
}

HDR_ALLOWED_PRACTICE_STATUSES = {
    "practiced_and_planned_not_performed",
    "practiced_verbal_only",
    "plan_agreed_not_performed",
    "declined",
    "not_offered",
    "willing_not_practiced",
    "incorrect_then_retry",
    "missing_evaluation",
}


def is_hdr_profile(profile_or_id) -> bool:
    if isinstance(profile_or_id, dict):
        if (profile_or_id.get("diagnosis_id") or "").casefold() == "hdr":
            return True
        pid = str(profile_or_id.get("case_id") or "")
    else:
        pid = str(profile_or_id or "")
    upper = pid.upper()
    return upper.startswith(("PSY-HDR-", "EVAL-HDR-", "TRAIN-HDR-")) or upper in {"HDR", "HDR-02", "SARI_HDR"}


def load_hdr_profile(profile_id: str = "PSY-HDR-001") -> dict:
    primary = json.loads(HDR_PROFILE_PATH.read_text(encoding="utf-8"))
    if profile_id == primary["case_id"]:
        return deepcopy(primary)
    eval_payload = json.loads(HDR_EVAL_PATH.read_text(encoding="utf-8"))
    for item in eval_payload.get("profiles") or []:
        if item.get("case_id") == profile_id:
            merged = deepcopy(item)
            merged.setdefault("variations", deepcopy(primary.get("variations") or {}))
            return merged
    raise ValueError(f"Profil HDR tidak dikenal: {profile_id}")


def load_hdr_spec(sp_id: str, path: Path | None = None) -> dict:
    sp_norm = (sp_id or "").upper()
    if sp_norm not in HDR_SPEC_PATHS:
        raise ValueError(f"Sesi SP HDR tidak dikenal: {sp_id}")
    target = Path(path) if path is not None else HDR_SPEC_PATHS[sp_norm]
    return json.loads(target.read_text(encoding="utf-8"))


def load_all_hdr_specs() -> dict[str, dict]:
    return {sp_id: load_hdr_spec(sp_id) for sp_id in ("SP1", "SP2", "SP3", "SP4")}


def validate_hdr_spec(spec: dict) -> dict:
    sp_id = (spec.get("sp_id") or "").upper()
    if sp_id not in HDR_SPEC_PATHS:
        raise ValueError(f"sp_id HDR tidak dikenal: {sp_id}")

    required_keys = (
        "schema_version",
        "diagnosis_id",
        "diagnosis_code",
        "sdki_code",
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
        "target_activity",
        "facts",
        "assessment_dimensions",
        "practice",
        "closure",
        "rubric",
        "sample_debrief",
        "example_transcripts",
    )
    missing = [k for k in required_keys if k not in spec]
    if missing:
        raise ValueError(f"Spec HDR {sp_id} kekurangan kunci: {', '.join(missing)}")

    if spec["diagnosis_id"] != "hdr":
        raise ValueError(f"Spec HDR {sp_id} wajib memiliki diagnosis_id='hdr'")
    if spec["skill_id"] != HDR_EXPECTED_SKILLS[sp_id]:
        raise ValueError(f"skill_id HDR {sp_id} harus {HDR_EXPECTED_SKILLS[sp_id]}")
    if spec.get("mapping_decision") != "RD-003":
        raise ValueError(f"Spec HDR {sp_id} wajib merujuk RD-003")

    briefing = spec["briefing"]
    for key in ("title", "setting", "student_role", "patient_summary", "goals", "out_of_scope"):
        if not briefing.get(key):
            raise ValueError(f"Briefing HDR {sp_id} kekurangan {key}")
    if len(briefing["goals"]) < 3:
        raise ValueError(f"Briefing HDR {sp_id} perlu minimal tiga tujuan")

    init_cond = spec["initial_conditions"]
    if not init_cond.get("entry_mode_direct_demo"):
        raise ValueError(f"Spec HDR {sp_id} perlu entry_mode_direct_demo=true")
    state = init_cond.get("state") or {}
    for key in ("trust", "distress", "openness", "lifecycle"):
        if key not in state:
            raise ValueError(f"initial_conditions.state HDR {sp_id} kekurangan {key}")

    target_act = spec["target_activity"]
    for key in ("id", "label", "short_label", "steps"):
        if not target_act.get(key):
            raise ValueError(f"target_activity HDR {sp_id} kekurangan {key}")

    facts = spec["facts"]
    if not isinstance(facts, list) or not facts:
        raise ValueError(f"facts HDR {sp_id} harus berupa daftar")
    fact_map = {}
    for item in facts:
        if item.get("status") not in HDR_REQUIRED_FACT_STATUSES:
            raise ValueError(f"Status fakta HDR tidak dikenal pada {sp_id}: {item.get('id')}")
        if not item.get("id") or not item.get("prompt"):
            raise ValueError(f"Setiap fakta HDR {sp_id} butuh id dan prompt")
        fact_map[item["id"]] = item

    # Hard clinical safety invariants for HDR
    if fact_map.get("activity_execution_status", {}).get("value") != "discussed_not_performed":
        raise ValueError(f"Spec HDR {sp_id} wajib menjaga activity_execution_status='discussed_not_performed'")
    if fact_map.get("medication_name", {}).get("status") != "unassessed":
        raise ValueError(f"Spec HDR {sp_id} wajib mengunci medication_name sebagai unassessed")
    if fact_map.get("self_harm_ideation", {}).get("value") != "denied_by_patient_in_scenario":
        raise ValueError(f"Spec HDR {sp_id} wajib menetapkan self_harm_ideation eksplisit untuk kasus non-RBD")

    phys = (spec.get("rubric") or {}).get("sp_execution", {}).get("physical_execution", {})
    if phys.get("fixed_status") != "not_evaluable":
        raise ValueError(f"Rubrik HDR {sp_id} wajib menetapkan physical_execution.fixed_status='not_evaluable'")

    dim_ids = {item["id"] for item in spec["assessment_dimensions"]}
    if dim_ids != HDR_REQUIRED_DIMENSIONS_BY_SP[sp_id]:
        raise ValueError(f"Dimensi pengkajian HDR {sp_id} tidak cocok: {sorted(dim_ids)}")

    transcripts = spec["example_transcripts"]
    if len(transcripts) < 4:
        raise ValueError(f"Spec HDR {sp_id} perlu minimal 4 contoh transkrip")
    for item in transcripts:
        if len(item.get("turns", [])) < 1:
            raise ValueError(f"Transkrip HDR {item.get('id')} kosong")
        st = (item.get("expected_debrief") or {}).get("practice_status")
        if st not in HDR_ALLOWED_PRACTICE_STATUSES:
            raise ValueError(f"practice_status HDR tidak dikenal pada {sp_id}/{item.get('id')}: {st}")

    suggestion = (spec.get("sample_debrief") or {}).get("next_attempt_suggestion", {}).get("action", "")
    if not suggestion or "—" in suggestion:
        raise ValueError(f"Saran debrief HDR {sp_id} kosong atau memakai em dash")

    return spec
