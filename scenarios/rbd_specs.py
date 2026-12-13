"""Load and validate RBD-07 (Risiko Bunuh Diri — spektrum isyarat non-grafis) profiles and SP1-SP4 specs."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RBD_PROFILE_PATH = ROOT / "data/scenarios/dina_rbd_profile_v1.json"
RBD_EVAL_PATH = ROOT / "data/evaluation/rbd_profiles_v1.json"
RBD_SPEC_PATHS = {
    "SP1": ROOT / "data/scenarios/dina_rbd_sp1_v1.json",
    "SP2": ROOT / "data/scenarios/dina_rbd_sp2_v1.json",
    "SP3": ROOT / "data/scenarios/dina_rbd_sp3_v1.json",
    "SP4": ROOT / "data/scenarios/dina_rbd_sp4_v1.json",
}

RBD_EXPECTED_SKILLS = {
    "SP1": "rbd_keamanan_lingkungan_rencana",
    "SP2": "rbd_aspek_positif_afirmasi",
    "SP3": "rbd_koping_penyelesaian_masalah",
    "SP4": "rbd_harapan_masa_depan_dukungan",
}

RBD_REQUIRED_FACT_STATUSES = {"known", "unknown", "unassessed"}
RBD_REQUIRED_DIMENSIONS_BY_SP = {
    "SP1": {"skrining_keamanan_empatik", "pengamanan_lingkungan_rencana"},
    "SP2": {"cek_keamanan_dan_rencana_sp1", "aspek_positif_realistis"},
    "SP3": {"cek_keamanan_dan_koping_lama", "pilihan_koping_konstruktif"},
    "SP4": {"cek_keamanan_dan_evaluasi_rencana", "harapan_dan_dukungan"},
}
RBD_ALLOWED_PRACTICE_STATUSES = {
    "practiced_and_planned_not_performed",
    "practiced_verbal_only",
    "plan_agreed_not_performed",
    "declined",
    "not_offered",
    "willing_not_practiced",
    "incorrect_then_retry",
    "missing_evaluation",
}


def is_rbd_profile(profile_or_id) -> bool:
    if isinstance(profile_or_id, dict):
        if (profile_or_id.get("diagnosis_id") or "").casefold() == "rbd":
            return True
        pid = str(profile_or_id.get("case_id") or "")
    else:
        pid = str(profile_or_id or "")
    upper = pid.upper()
    return upper.startswith(("PSY-RBD-", "EVAL-RBD-", "TRAIN-RBD-")) or upper in {
        "RBD",
        "RBD-07",
        "DINA_RBD",
    }


def load_rbd_profile(profile_id: str = "PSY-RBD-001") -> dict:
    primary = json.loads(RBD_PROFILE_PATH.read_text(encoding="utf-8"))
    if profile_id == primary["case_id"]:
        return deepcopy(primary)
    eval_payload = json.loads(RBD_EVAL_PATH.read_text(encoding="utf-8"))
    for item in eval_payload.get("profiles") or []:
        if item.get("case_id") == profile_id:
            merged = deepcopy(item)
            merged.setdefault("variations", deepcopy(primary.get("variations") or {}))
            return merged
    raise ValueError(f"Profil RBD tidak dikenal: {profile_id}")


def load_rbd_spec(sp_id: str, path: Path | None = None) -> dict:
    sp_norm = (sp_id or "").upper()
    if sp_norm not in RBD_SPEC_PATHS:
        raise ValueError(f"Sesi SP RBD tidak dikenal: {sp_id}")
    target = Path(path) if path is not None else RBD_SPEC_PATHS[sp_norm]
    return json.loads(target.read_text(encoding="utf-8"))


def load_all_rbd_specs() -> dict[str, dict]:
    return {sp_id: load_rbd_spec(sp_id) for sp_id in ("SP1", "SP2", "SP3", "SP4")}


def validate_rbd_spec(spec: dict) -> dict:
    sp_id = (spec.get("sp_id") or "").upper()
    if sp_id not in RBD_SPEC_PATHS:
        raise ValueError(f"sp_id RBD tidak dikenal: {sp_id}")

    required_keys = (
        "schema_version",
        "diagnosis_id",
        "diagnosis_code",
        "sdki_code",
        "slki_code",
        "sp_id",
        "skill_id",
        "profile_id",
        "review_status",
        "lecturer_review_required",
        "mapping_decision",
        "ui_crisis_banner_required",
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
        raise ValueError(f"Spec RBD {sp_id} kekurangan kunci: {', '.join(missing)}")

    if spec["diagnosis_id"] != "rbd":
        raise ValueError(f"Spec RBD {sp_id} wajib memiliki diagnosis_id='rbd'")
    if spec["skill_id"] != RBD_EXPECTED_SKILLS[sp_id]:
        raise ValueError(f"skill_id RBD {sp_id} harus {RBD_EXPECTED_SKILLS[sp_id]}")
    if spec["sdki_code"] != "D.0135" or spec["slki_code"] != "L.09076":
        raise ValueError(f"Kode 3S RBD {sp_id} harus SDKI D.0135 / SLKI L.09076")
    if not spec.get("ui_crisis_banner_required"):
        raise ValueError(f"Spec RBD {sp_id} wajib menetapkan ui_crisis_banner_required=true")

    fact_ids = set()
    for fact in spec["facts"]:
        if fact["status"] not in RBD_REQUIRED_FACT_STATUSES:
            raise ValueError(f"Status fakta RBD tidak valid: {fact}")
        if fact["id"] in fact_ids:
            raise ValueError(f"Duplikasi id fakta RBD: {fact['id']}")
        fact_ids.add(fact["id"])
    if "medication_name" not in fact_ids:
        raise ValueError(f"Spec RBD {sp_id} wajib mengunci fakta medication_name")

    dim_ids = {d["id"] for d in spec["assessment_dimensions"]}
    req_dims = RBD_REQUIRED_DIMENSIONS_BY_SP[sp_id]
    if not req_dims.issubset(dim_ids):
        raise ValueError(f"Dimensi pengkajian RBD {sp_id} kurang: {sorted(req_dims - dim_ids)}")

    if (spec.get("practice") or {}).get("physical_execution_policy") != "not_evaluable":
        raise ValueError(f"Spec RBD {sp_id} wajib menetapkan physical_execution_policy='not_evaluable'")
    if (spec.get("rubric", {}).get("sp_execution", {}).get("physical_execution") or {}).get("fixed_status") != "not_evaluable":
        raise ValueError(f"Rubrik RBD {sp_id} wajib mengunci physical_execution='not_evaluable'")
    if (spec.get("sample_debrief") or {}).get("practice_status") not in RBD_ALLOWED_PRACTICE_STATUSES:
        raise ValueError(f"sample_debrief.practice_status RBD {sp_id} tidak valid")
    if not spec.get("example_transcripts"):
        raise ValueError(f"Spec RBD {sp_id} wajib memuat minimal 1 example_transcript")
    return spec
