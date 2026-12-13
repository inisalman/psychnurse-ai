"""Unified Diagnosis Registry for PsychNurse AI multi-diagnosis runtime (all 7 core diagnoses)."""

from __future__ import annotations

from copy import deepcopy

from scenarios.debrief_dpd import evaluate_dpd_session
from scenarios.debrief_hdr import evaluate_hdr_session
from scenarios.debrief_iso import evaluate_iso_session
from scenarios.debrief_rbd import evaluate_rbd_session
from scenarios.debrief_rpk import evaluate_rpk_session
from scenarios.debrief_whm import evaluate_whm_session
from scenarios.dpd_handlers import (
    EMPTY_DPD_PROGRESS,
    is_dpd_shaming_or_patronizing,
    response_for_dpd,
)
from scenarios.dpd_specs import is_dpd_profile, load_all_dpd_specs, load_dpd_profile
from scenarios.hdr_handlers import (
    EMPTY_HDR_PROGRESS,
    is_hdr_dismissive_or_comparing,
    response_for_hdr,
)
from scenarios.hdr_specs import is_hdr_profile, load_all_hdr_specs, load_hdr_profile
from scenarios.iso_handlers import (
    EMPTY_ISO_PROGRESS,
    is_iso_dismissive_or_pressuring,
    response_for_iso,
)
from scenarios.iso_specs import is_iso_profile, load_all_iso_specs, load_iso_profile
from scenarios.rbd_handlers import (
    EMPTY_RBD_PROGRESS,
    is_rbd_minimizing,
    response_for_rbd,
)
from scenarios.rbd_specs import is_rbd_profile, load_all_rbd_specs, load_rbd_profile
from scenarios.rpk_handlers import (
    EMPTY_RPK_PROGRESS,
    is_rpk_provocative,
    response_for_rpk,
)
from scenarios.rpk_specs import is_rpk_profile, load_all_rpk_specs, load_rpk_profile
from scenarios.whm_handlers import (
    EMPTY_WHM_PROGRESS,
    is_whm_confrontational,
    response_for_whm,
)
from scenarios.whm_specs import is_whm_profile, load_all_whm_specs, load_whm_profile

DIAGNOSIS_ALIASES = {
    "ardi_halusinasi": "PSY-AH-001",
    "halusinasi": "PSY-AH-001",
    "hal-01": "PSY-AH-001",
    "sari_hdr": "PSY-HDR-001",
    "hdr": "PSY-HDR-001",
    "hdr-02": "PSY-HDR-001",
    "bagas_iso": "PSY-ISO-001",
    "iso": "PSY-ISO-001",
    "isos": "PSY-ISO-001",
    "iso-03": "PSY-ISO-001",
    "ratna_dpd": "PSY-DPD-001",
    "dpd": "PSY-DPD-001",
    "dpd-05": "PSY-DPD-001",
    "dedi_rpk": "PSY-RPK-001",
    "rpk": "PSY-RPK-001",
    "rpk-06": "PSY-RPK-001",
    "wahyu_whm": "PSY-WHM-001",
    "whm": "PSY-WHM-001",
    "waham": "PSY-WHM-001",
    "whm-04": "PSY-WHM-001",
    "dina_rbd": "PSY-RBD-001",
    "rbd": "PSY-RBD-001",
    "rbd-07": "PSY-RBD-001",
}

MODULAR_PACKS = {
    "hdr": {
        "code": "HDR-02",
        "primary_profile_id": "PSY-HDR-001",
        "matcher": is_hdr_profile,
        "load_profile": load_hdr_profile,
        "specs": load_all_hdr_specs(),
        "progress_prefix": "hdr",
        "empty_progress": EMPTY_HDR_PROGRESS,
        "is_dismissive": is_hdr_dismissive_or_comparing,
        "respond": response_for_hdr,
        "evaluate_debrief": evaluate_hdr_session,
    },
    "isos": {
        "code": "ISO-03",
        "primary_profile_id": "PSY-ISO-001",
        "matcher": is_iso_profile,
        "load_profile": load_iso_profile,
        "specs": load_all_iso_specs(),
        "progress_prefix": "iso",
        "empty_progress": EMPTY_ISO_PROGRESS,
        "is_dismissive": is_iso_dismissive_or_pressuring,
        "respond": response_for_iso,
        "evaluate_debrief": evaluate_iso_session,
    },
    "dpd": {
        "code": "DPD-05",
        "primary_profile_id": "PSY-DPD-001",
        "matcher": is_dpd_profile,
        "load_profile": load_dpd_profile,
        "specs": load_all_dpd_specs(),
        "progress_prefix": "dpd",
        "empty_progress": EMPTY_DPD_PROGRESS,
        "is_dismissive": is_dpd_shaming_or_patronizing,
        "respond": response_for_dpd,
        "evaluate_debrief": evaluate_dpd_session,
    },
    "rpk": {
        "code": "RPK-06",
        "primary_profile_id": "PSY-RPK-001",
        "matcher": is_rpk_profile,
        "load_profile": load_rpk_profile,
        "specs": load_all_rpk_specs(),
        "progress_prefix": "rpk",
        "empty_progress": EMPTY_RPK_PROGRESS,
        "is_dismissive": is_rpk_provocative,
        "respond": response_for_rpk,
        "evaluate_debrief": evaluate_rpk_session,
    },
    "whm": {
        "code": "WHM-04",
        "primary_profile_id": "PSY-WHM-001",
        "matcher": is_whm_profile,
        "load_profile": load_whm_profile,
        "specs": load_all_whm_specs(),
        "progress_prefix": "whm",
        "empty_progress": EMPTY_WHM_PROGRESS,
        "is_dismissive": is_whm_confrontational,
        "respond": response_for_whm,
        "evaluate_debrief": evaluate_whm_session,
    },
    "rbd": {
        "code": "RBD-07",
        "primary_profile_id": "PSY-RBD-001",
        "matcher": is_rbd_profile,
        "load_profile": load_rbd_profile,
        "specs": load_all_rbd_specs(),
        "progress_prefix": "rbd",
        "empty_progress": EMPTY_RBD_PROGRESS,
        "is_dismissive": is_rbd_minimizing,
        "respond": response_for_rbd,
        "evaluate_debrief": evaluate_rbd_session,
    },
}


def detect_diagnosis_id(profile_or_id) -> str:
    """Resolve canonical diagnosis_id ('halusinasi', 'hdr', 'isos', 'dpd', 'rpk', 'whm', 'rbd')."""
    if isinstance(profile_or_id, dict):
        diag = (profile_or_id.get("diagnosis_id") or "").casefold()
        if diag == "iso":
            return "isos"
        if diag in MODULAR_PACKS:
            return diag
        if diag == "halusinasi":
            return "halusinasi"
    for diag_id, pack in MODULAR_PACKS.items():
        if pack["matcher"](profile_or_id):
            return diag_id
    return "halusinasi"


def get_modular_pack(diagnosis_id: str | None) -> dict | None:
    norm = (diagnosis_id or "").casefold()
    if norm == "iso":
        norm = "isos"
    return MODULAR_PACKS.get(norm)


def init_modular_progress(session: dict, diagnosis_id: str) -> None:
    pack = get_modular_pack(diagnosis_id)
    if not pack:
        return
    prefix = pack["progress_prefix"]
    template = pack["empty_progress"]
    for sp_key in ("sp1", "sp2", "sp3", "sp4"):
        session[f"{prefix}_{sp_key}_progress"] = deepcopy(template)


DIAGNOSIS_CATALOG_ORDER = ("halusinasi", "hdr", "isos", "dpd", "rpk", "whm", "rbd")

DIAGNOSIS_CATALOG_LABELS = {
    "halusinasi": ("HAL-01", "Halusinasi Auditori"),
    "hdr": ("HDR-02", "Harga Diri Rendah Kronis"),
    "isos": ("ISO-03", "Isolasi Sosial"),
    "dpd": ("DPD-05", "Defisit Perawatan Diri"),
    "rpk": ("RPK-06", "Risiko Perilaku Kekerasan"),
    "whm": ("WHM-04", "Waham"),
    "rbd": ("RBD-07", "Risiko Bunuh Diri"),
}

RBD_UI_CRISIS_BANNER = (
    "Dukungan Krisis Nyata (UI Aplikasi): Dalam simulasi ini karakter pasien tetap berada dalam peran. "
    "Untuk keadaan darurat psikologis nyata di Indonesia, hubungi Layanan SEJIWA 119 ext. 8, darurat 112, "
    "IGD rumah sakit terdekat, atau perawat jaga."
)


def list_diagnosis_catalog(
    hal_sp_specs: dict,
    hal_profile: dict,
    default_variations: dict,
) -> list[dict]:
    """Return UI-ready catalog across all 7 core psychiatric nursing diagnoses."""
    catalog: list[dict] = []
    for diag_id in DIAGNOSIS_CATALOG_ORDER:
        code, title = DIAGNOSIS_CATALOG_LABELS[diag_id]
        if diag_id == "halusinasi":
            profile = hal_profile
            specs = hal_sp_specs
            variations_map = default_variations
        else:
            pack = MODULAR_PACKS[diag_id]
            profile = pack["load_profile"](pack["primary_profile_id"])
            specs = pack["specs"]
            variations_map = profile.get("variations") or default_variations

        patient = profile.get("patient") or {}
        patient_name = patient.get("name") or "Pasien"
        salutation = patient.get("salutation") or patient_name
        sp_list = [
            {
                "id": sp_id,
                "skill_id": spec.get("skill_id"),
                "title": spec.get("title") or sp_id,
                "briefing": spec.get("briefing"),
            }
            for sp_id, spec in specs.items()
        ]
        var_list = [
            {"id": v_id, "label": cfg.get("label", v_id)}
            for v_id, cfg in variations_map.items()
        ]
        catalog.append({
            "id": diag_id,
            "code": code,
            "title": title,
            "label": f"{code} · {title} ({salutation})",
            "profile_id": profile["case_id"],
            "patient_name": patient_name,
            "salutation": salutation,
            "crisis_banner": RBD_UI_CRISIS_BANNER if diag_id == "rbd" else None,
            "sps": sp_list,
            "variations": var_list,
        })
    return catalog
