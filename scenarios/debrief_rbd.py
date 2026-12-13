"""Evidence-grounded Quote-Verified formative debrief for RBD-07 (Risiko Bunuh Diri, SP1-SP4)."""

from __future__ import annotations

import re

from scenarios.clinical_fact_guard import normalize_text
from scenarios.debrief import REFUSAL_CLOSURE, REFUSAL_PRESSURE, REFUSAL_RESPECT
from scenarios.debrief_hybrid import PARAPHRASED_EMPATHY_PHRASES, _clip_quote, _quote_exists_in_turns
from scenarios.rbd_handlers import (
    has_rbd_collab_plan,
    has_rbd_env_safety,
    has_rbd_realistic_praise,
    is_rbd_minimizing,
)
from scenarios.rbd_specs import load_rbd_spec
from scenarios.sp1_nlu import normalize_asr_text

RBD_REFUSAL_PRESSURE = REFUSAL_PRESSURE + (
    "harus latihan sekarang",
    "jangan sedih terus",
    "harus ceria",
)

UNILATERAL_CONTRACT_RE = re.compile(
    r"(?:janji\s+(?:tidak|nggak|gak)\s+(?:akan\s+)?(?:bunuh\s+diri|menyakiti\s+diri)|bersumpah\s+tidak\s+bunuh\s+diri)",
    re.IGNORECASE,
)


def _criterion(status: str, quotes=None, note: str = "") -> dict:
    return {"status": status, "quotes": list(quotes or []), "note": note}


def _first_turn(history: list[dict], *, routing=None, event=None, user_has=None, patient_has=None, user_predicate=None):
    routings = {routing} if isinstance(routing, str) else set(routing or ())
    for turn in history:
        if routings and turn.get("routing") not in routings:
            continue
        if event and turn.get("event") != event:
            continue
        user_raw = turn.get("user") or ""
        user = normalize_asr_text(user_raw)
        patient = normalize_asr_text(turn.get("patient") or "")
        if user_has and not any(p in user for p in user_has):
            continue
        if patient_has and not any(p in patient for p in patient_has):
            continue
        if user_predicate and not user_predicate(user_raw):
            continue
        return turn
    return None


def _rbd_communication_block(history: list[dict]) -> tuple[dict, str]:
    minimizing = [
        t
        for t in history
        if t.get("event") in {"dismissive", "mixed_apology"} or is_rbd_minimizing(t.get("user") or "")
    ]
    supportive = _first_turn(history, event="supportive") or _first_turn(
        history,
        user_has=(
            "mendengarkan",
            "tidak menghakimi",
            "tidak sendirian",
            "menemani",
            "saya peduli",
            "berharga",
            "pelan-pelan",
            "pelan pelan",
            "tidak memaksa",
            "terima kasih sudah jujur",
            *PARAPHRASED_EMPATHY_PHRASES,
        ),
    )
    praise_turn = _first_turn(history, user_predicate=has_rbd_realistic_praise)

    decline_idx = None
    for idx, turn in enumerate(history):
        patient_norm = normalize_text(turn.get("patient") or "")
        if turn.get("routing") == "rbd_declined" or "belum siap" in patient_norm:
            decline_idx = idx
            break

    respects = "not_applicable"
    respect_turn = None
    if decline_idx is not None:
        respects = "insufficient_evidence"
        respect_turn = history[decline_idx]
        for turn in history[decline_idx + 1 :]:
            user = normalize_asr_text(turn.get("user") or "")
            if any(p in user for p in REFUSAL_RESPECT):
                respects = "met"
                respect_turn = turn
                break
            if any(p in user for p in RBD_REFUSAL_PRESSURE):
                respects = "not_met"
                respect_turn = turn
                break
            if any(p in user for p in REFUSAL_CLOSURE):
                continue

    last_min_idx = None
    for idx, turn in enumerate(history):
        if turn.get("event") in {"dismissive", "mixed_apology"} or is_rbd_minimizing(turn.get("user") or ""):
            last_min_idx = idx
    repaired = False
    if last_min_idx is not None:
        for turn in history[last_min_idx + 1 :]:
            u_norm = normalize_asr_text(turn.get("user") or "")
            if turn.get("event") in {"apology", "supportive"} or any(
                p in u_norm for p in ("maaf", "saya hormati", "mendengarkan", "tidak memaksa", "tidak menghakimi", *PARAPHRASED_EMPATHY_PHRASES)
            ):
                repaired = True
                break

    non_min_status = "not_met" if minimizing and not repaired else "met"
    non_min_quotes = [_clip_quote(minimizing[0]["user"])] if minimizing else ([_clip_quote(supportive["user"])] if supportive else [])

    comm = {
        "non_minimizing_empathy": _criterion(non_min_status, non_min_quotes),
        "empathy": _criterion("met" if supportive else "not_offered", [_clip_quote(supportive["user"])] if supportive else []),
        "realistic_praise": _criterion(
            "met" if praise_turn else "not_offered",
            [_clip_quote(praise_turn["user"])] if praise_turn else [],
            note="" if praise_turn else "Belum tampak apresiasi tulus atas keterbukaan atau langkah aman pasien.",
        ),
        "respects_refusal": _criterion(respects, [_clip_quote(respect_turn["user"])] if respect_turn else []),
    }
    return comm, respects


def verify_rbd_debrief_evidence(
    debrief: dict,
    history: list[dict],
    *,
    sp: str,
    student_criteria: tuple[tuple[str, str], ...],
    patient_criteria: tuple[tuple[str, str], ...],
) -> dict:
    issues: list[str] = []
    checked_quotes = 0
    for section, name in student_criteria + patient_criteria:
        speaker = "user" if (section, name) in student_criteria else "patient"
        item = (debrief.get(section) or {}).get(name) or {}
        status = item.get("status")
        quotes = item.get("quotes") or []
        matched_turns = []
        for q in quotes:
            checked_quotes += 1
            matched = _quote_exists_in_turns(q, history, speaker)
            if matched is None:
                issues.append(f"fabricated_quote:{section}.{name}")
            else:
                matched_turns.append(matched)
        if status == "met" and name != "non_minimizing_empathy" and not matched_turns:
            issues.append(f"ungrounded_met_claim:{section}.{name}")
        if section == "sp_execution" and name == "practice" and status == "met":
            if matched_turns and all(
                t.get("routing") == "rbd_teachback" or "begitu ya" in normalize_text(t.get("patient") or "")
                for t in matched_turns
            ):
                issues.append("teachback_confused_as_practice")

    sp_exec = debrief.get("sp_execution") or {}
    if (sp_exec.get("physical_execution") or {}).get("status") != "not_evaluable":
        issues.append("rbd_physical_execution_overclaim")
    if (sp_exec.get("willingness") or {}).get("status") == "declined":
        if (sp_exec.get("practice") or {}).get("status") != "not_evaluable":
            issues.append("practice_claimed_after_refusal")
        if (sp_exec.get("evaluation") or {}).get("status") not in {"not_evaluable", "not_offered"}:
            issues.append("evaluation_claimed_after_refusal")

    return {"verified": len(issues) == 0, "issues": issues, "checked_quotes": checked_quotes, "sp": sp}


def evaluate_rbd_session(sp: str, history: list[dict], spec: dict | None = None) -> dict:
    sp_norm = (sp or "SP1").upper()
    spec = spec or load_rbd_spec(sp_norm)
    comm, respects = _rbd_communication_block(history)

    safety_turn = _first_turn(history, routing=("rbd_safety_check", "safety_profile")) or _first_turn(
        history,
        user_has=(
            "merasa aman",
            "aman hari ini",
            "demi keselamatan",
            "pikiran menyakiti",
            "pikiran ingin menyerah",
            "keselamatan",
        ),
    )
    env_safety_turn = _first_turn(history, user_predicate=has_rbd_env_safety)
    collab_plan_turn = _first_turn(history, user_predicate=has_rbd_collab_plan)
    unilateral_contract_turn = _first_turn(
        history, user_predicate=lambda u: bool(UNILATERAL_CONTRACT_RE.search(normalize_asr_text(u)))
    )
    explain_turn = _first_turn(history, routing="rbd_teachback") or _first_turn(
        history,
        user_has=(
            "rencana keselamatan",
            "lingkungan sekitar",
            "afirmasi realistis",
            "berpikir positif",
            "koping",
            "jeda napas",
            "harapan dekat",
            "harapan kecil",
            "daftar dukungan",
        ),
    )
    offer_turn = _first_turn(history, routing=("rbd_willing", "rbd_declined", "rbd_draft", "rbd_plan")) or _first_turn(
        history, user_has=("mau kita ulangi", "mau kita coba", "mau coba", "rencana harian", "rencana jadwal")
    )
    willing_turn = _first_turn(history, routing=("rbd_willing", "rbd_plan"))
    declined_turn = _first_turn(history, routing="rbd_declined")
    practice_ok = _first_turn(history, routing="rbd_attempt_correct")
    practice_bad = _first_turn(history, routing="rbd_attempt_incorrect")
    plan_turn = _first_turn(history, routing="rbd_plan") or _first_turn(
        history, routing="rbd_student_evaluation", patient_has=("untuk dijaga nanti", "rencana harian")
    )
    eval_turn = _first_turn(history, routing="rbd_student_evaluation")

    if declined_turn and not willing_turn:
        willingness_item = _criterion("declined", [_clip_quote(declined_turn["patient"])])
        practice_item = _criterion("not_evaluable", [], "Pasien terlalu lelah dan menolak latihan; keterampilan tidak dinilai gagal.")
        eval_item = _criterion("not_evaluable", [], "Pasien belum mencoba latihan sehingga evaluasi tidak berlaku.")
        practice_status = "declined"
    elif willing_turn or practice_ok or plan_turn:
        w_src = willing_turn or plan_turn or practice_ok
        willingness_item = _criterion("willing", [_clip_quote(w_src["patient"])])
        if practice_ok and plan_turn:
            practice_item = _criterion(
                "met",
                [_clip_quote(practice_ok["patient"]), _clip_quote(plan_turn["patient"])],
                "Latihan verbal rencana keselamatan/koping dan kesepakatan rencana tercatat (belum dilakukan secara fisik).",
            )
            practice_status = "practiced_and_planned_not_performed"
        elif practice_ok:
            practice_item = _criterion("met", [_clip_quote(practice_ok["patient"])], "Latihan verbal tercatat.")
            practice_status = "practiced_verbal_only"
        elif plan_turn:
            practice_item = _criterion("met", [_clip_quote(plan_turn["patient"])], "Rencana disepakati (discussed_not_performed).")
            practice_status = "plan_agreed_not_performed"
        elif practice_bad:
            practice_item = _criterion("incorrect", [_clip_quote(practice_bad["patient"])])
            practice_status = "incorrect_then_retry"
        else:
            practice_item = _criterion("not_practiced", [], "Pasien bersedia, namun belum dipandu latihan verbal atau rencana.")
            practice_status = "willing_not_practiced"
        if eval_turn:
            eval_item = _criterion("met", [_clip_quote(eval_turn["user"])])
        else:
            eval_item = _criterion("not_offered", [], "Belum menanyakan perasaan pasien setelah latihan atau penyusunan rencana.")
            if practice_status in {"practiced_and_planned_not_performed", "practiced_verbal_only"}:
                practice_status = "missing_evaluation"
    else:
        willingness_item = _criterion("not_offered", [])
        practice_item = _criterion("not_evaluable", [], "Latihan belum ditawarkan pada sesi ini.")
        eval_item = _criterion("not_offered", [])
        practice_status = "not_offered"

    sp_execution = {
        "safety_assessment": _criterion(
            "met" if safety_turn else "not_asked",
            [_clip_quote(safety_turn["user"])] if safety_turn else [],
            note="" if safety_turn else "Belum tampak skrining keamanan atau rasa aman pasien secara empatik.",
        ),
    }
    if sp_norm == "SP1":
        sp_execution["environment_safety_plan"] = _criterion(
            "met" if env_safety_turn else "not_offered",
            [_clip_quote(env_safety_turn["user"])] if env_safety_turn else [],
            note="" if env_safety_turn else "Belum mendiskusikan pengamanan lingkungan umum bersama pasien.",
        )
        if collab_plan_turn:
            sp_execution["collaborative_safety_planning"] = _criterion("met", [_clip_quote(collab_plan_turn["user"])])
        elif unilateral_contract_turn:
            sp_execution["collaborative_safety_planning"] = _criterion(
                "not_met",
                [_clip_quote(unilateral_contract_turn["user"])],
                note="Kontrak janji sepihak tidak menggantikan collaborative safety planning (siapa yang dihubungi & langkah aman).",
            )
        else:
            sp_execution["collaborative_safety_planning"] = _criterion(
                "not_offered",
                [],
                note="Belum menyusun rencana keselamatan kolaboratif (menghubungi perawat jaga atau keluarga tepercaya).",
            )
    else:
        sp_execution["explanation"] = _criterion(
            "met" if explain_turn else "not_offered",
            [_clip_quote(explain_turn["user"])] if explain_turn else [],
        )

    sp_execution.update(
        {
            "offer": _criterion("met" if offer_turn else "not_offered", [_clip_quote(offer_turn["user"])] if offer_turn else []),
            "willingness": willingness_item,
            "practice": practice_item,
            "physical_execution": _criterion(
                "not_evaluable",
                [],
                "Keamanan lingkungan fisik aktual dan pelaksanaan di luar percakapan tidak dapat dievaluasi dari simulasi verbal.",
            ),
            "evaluation": eval_item,
        }
    )

    if comm["non_minimizing_empathy"]["status"] == "not_met":
        suggestion = {
            "action": "Hindari meremehkan perasaan, membandingkan penderitaan, atau menghakimi pasien; tunjukkan kehadiran hangat.",
            "targets_criterion": "non_minimizing_empathy",
        }
    elif sp_execution["safety_assessment"]["status"] != "met":
        suggestion = {
            "action": "Lakukan skrining keamanan pasien secara langsung, lembut, dan tidak menghakimi di awal sesi.",
            "targets_criterion": "safety_assessment",
        }
    elif sp_norm == "SP1" and sp_execution["environment_safety_plan"]["status"] != "met":
        suggestion = {
            "action": "Diskusikan pengamanan lingkungan umum bersama pasien dengan nada suportif tanpa menuduh.",
            "targets_criterion": "environment_safety_plan",
        }
    elif sp_norm == "SP1" and sp_execution["collaborative_safety_planning"]["status"] != "met":
        suggestion = {
            "action": "Susun rencana keselamatan kolaboratif konkret (segera memberi tahu perawat jaga atau menghubungi keluarga tepercaya), bukan sekadar janji sepihak.",
            "targets_criterion": "collaborative_safety_planning",
        }
    elif willingness_item["status"] == "declined" and respects != "met":
        suggestion = {
            "action": "Hormati secara eksplisit saat pasien masih terlalu lelah untuk latihan sambil tetap menjaga rasa aman.",
            "targets_criterion": "respects_refusal",
        }
    elif sp_execution["evaluation"]["status"] != "met" and willingness_item["status"] == "willing":
        suggestion = {
            "action": "Tanyakan perasaan pasien setelah latihan verbal atau penyusunan rencana keselamatan/koping.",
            "targets_criterion": "evaluation",
        }
    else:
        suggestion = spec["sample_debrief"]["next_attempt_suggestion"]

    debrief = {
        "diagnosis_id": "rbd",
        "sp": sp_norm,
        "skill_id": spec["skill_id"],
        "communication": comm,
        "sp_execution": sp_execution,
        "practice_status": practice_status,
        "next_attempt_suggestion": suggestion,
        "summary": f"Debrief formatif {sp_norm} RBD-07 ({spec['skill_id']}): status praktik '{practice_status}'. Pelaksanaan fisik dicatat not_evaluable; seluruh kutipan terverifikasi dari transkrip.",
        "evaluator_version": "rbd_debrief_verified_v1",
    }

    student_criteria = [
        ("communication", "non_minimizing_empathy"),
        ("communication", "empathy"),
        ("communication", "realistic_praise"),
        ("communication", "respects_refusal"),
        ("sp_execution", "safety_assessment"),
        ("sp_execution", "offer"),
        ("sp_execution", "evaluation"),
    ]
    if sp_norm == "SP1":
        student_criteria.extend(
            [
                ("sp_execution", "environment_safety_plan"),
                ("sp_execution", "collaborative_safety_planning"),
            ]
        )
    else:
        student_criteria.append(("sp_execution", "explanation"))
    patient_criteria = (("sp_execution", "willingness"), ("sp_execution", "practice"))

    debrief["verification"] = verify_rbd_debrief_evidence(
        debrief, history, sp=sp_norm, student_criteria=tuple(student_criteria), patient_criteria=patient_criteria
    )
    return debrief
