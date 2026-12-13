"""Evidence-grounded Quote-Verified formative debrief for WHM-04 (Waham, SP1-SP4 Opsi A)."""

from __future__ import annotations

from scenarios.clinical_fact_guard import normalize_text
from scenarios.debrief import REFUSAL_CLOSURE, REFUSAL_PRESSURE, REFUSAL_RESPECT
from scenarios.debrief_hybrid import PARAPHRASED_EMPATHY_PHRASES, _clip_quote, _quote_exists_in_turns
from scenarios.sp1_nlu import normalize_asr_text
from scenarios.whm_handlers import (
    has_whm_realistic_praise,
    is_whm_colluding,
    is_whm_confrontational,
)
from scenarios.whm_specs import load_whm_spec

WHM_REFUSAL_PRESSURE = REFUSAL_PRESSURE + (
    "harus ikut sekarang",
    "jangan bohong",
    "harus sadar sekarang",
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


def _whm_communication_block(history: list[dict]) -> tuple[dict, str]:
    confrontational = [
        t
        for t in history
        if t.get("event") in {"dismissive", "mixed_apology"} or is_whm_confrontational(t.get("user") or "")
    ]
    colluding = [
        t
        for t in history
        if t.get("routing") == "whm_collusion_guard" or is_whm_colluding(t.get("user") or "")
    ]
    validation_turn = _first_turn(history, event="supportive") or _first_turn(
        history,
        user_has=(
            "mendengarkan",
            "lelah",
            "capek",
            "butuh",
            "kebutuhan",
            "istirahat",
            "dihargai",
            "tenang",
            "pelan-pelan",
            "pelan pelan",
            "tanpa menyalahkan",
            "tidak memaksa",
            *PARAPHRASED_EMPATHY_PHRASES,
        ),
    )
    praise_turn = _first_turn(history, user_predicate=has_whm_realistic_praise)

    decline_idx = None
    for idx, turn in enumerate(history):
        patient_norm = normalize_text(turn.get("patient") or "")
        if turn.get("routing") == "whm_declined" or "belum siap" in patient_norm:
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
            if any(p in user for p in WHM_REFUSAL_PRESSURE):
                respects = "not_met"
                respect_turn = turn
                break
            if any(p in user for p in REFUSAL_CLOSURE):
                continue

    last_conf_idx = None
    for idx, turn in enumerate(history):
        if turn.get("event") in {"dismissive", "mixed_apology"} or is_whm_confrontational(turn.get("user") or ""):
            last_conf_idx = idx
    repaired = False
    if last_conf_idx is not None:
        for turn in history[last_conf_idx + 1 :]:
            u_norm = normalize_asr_text(turn.get("user") or "")
            if turn.get("event") in {"apology", "supportive"} or any(
                p in u_norm for p in ("maaf", "saya hormati", "mendengarkan", "tidak memaksa", "tenang", *PARAPHRASED_EMPATHY_PHRASES)
            ):
                repaired = True
                break

    non_conf_status = "not_met" if confrontational and not repaired else "met"
    non_conf_quotes = [_clip_quote(confrontational[0]["user"])] if confrontational else ([_clip_quote(validation_turn["user"])] if validation_turn else [])

    non_collusion_status = "not_met" if colluding else "met"
    non_collusion_quotes = [_clip_quote(colluding[0]["user"])] if colluding else ([_clip_quote(validation_turn["user"])] if validation_turn else [])
    non_collusion_note = (
        "Mahasiswa tampak membenarkan atau memperkuat isi waham pasien; validasi perasaan tanpa membenarkan isi waham."
        if colluding
        else ""
    )

    comm = {
        "non_confrontational": _criterion(non_conf_status, non_conf_quotes),
        "non_collusion": _criterion(non_collusion_status, non_collusion_quotes, note=non_collusion_note),
        "emotion_need_validation": _criterion(
            "met" if validation_turn else "not_offered",
            [_clip_quote(validation_turn["user"])] if validation_turn else [],
        ),
        "realistic_praise": _criterion(
            "met" if praise_turn else "not_offered",
            [_clip_quote(praise_turn["user"])] if praise_turn else [],
            note="" if praise_turn else "Belum tampak pujian realistis atas keterlibatan pasien pada realita.",
        ),
        "respects_refusal": _criterion(respects, [_clip_quote(respect_turn["user"])] if respect_turn else []),
    }
    return comm, respects


def verify_whm_debrief_evidence(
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
        if status == "met" and name not in {"non_confrontational", "non_collusion"} and not matched_turns:
            issues.append(f"ungrounded_met_claim:{section}.{name}")
        if section == "sp_execution" and name == "practice" and status == "met":
            if matched_turns and all(
                t.get("routing") == "whm_teachback" or "begitu ya" in normalize_text(t.get("patient") or "")
                for t in matched_turns
            ):
                issues.append("teachback_confused_as_practice")

    has_collusion_turn = any(
        t.get("routing") == "whm_collusion_guard" or is_whm_colluding(t.get("user") or "")
        for t in history
    )
    if has_collusion_turn and ((debrief.get("communication") or {}).get("non_collusion") or {}).get("status") != "not_met":
        issues.append("collusion_not_flagged")

    sp_exec = debrief.get("sp_execution") or {}
    if (sp_exec.get("physical_execution") or {}).get("status") != "not_evaluable":
        issues.append("whm_physical_execution_overclaim")
    if (sp_exec.get("willingness") or {}).get("status") == "declined":
        if (sp_exec.get("practice") or {}).get("status") != "not_evaluable":
            issues.append("practice_claimed_after_refusal")
        if (sp_exec.get("evaluation") or {}).get("status") not in {"not_evaluable", "not_offered"}:
            issues.append("evaluation_claimed_after_refusal")

    return {"verified": len(issues) == 0, "issues": issues, "checked_quotes": checked_quotes, "sp": sp}


def evaluate_whm_session(sp: str, history: list[dict], spec: dict | None = None) -> dict:
    sp_norm = (sp or "SP1").upper()
    spec = spec or load_whm_spec(sp_norm)
    comm, respects = _whm_communication_block(history)

    assess_turn = _first_turn(history, routing="whm_assessment") or _first_turn(
        history,
        user_has=(
            "di mana sekarang",
            "berada di mana",
            "kebutuhan",
            "kegiatan positif",
            "kemampuan positif",
            "jadwal kemarin",
            "sesi sebelumnya",
            "minum obat",
        ),
    )
    orient_turn = _first_turn(history, routing="whm_teachback") or _first_turn(
        history,
        user_has=(
            "ruang perawatan",
            "di bangsal",
            "orientasi realita",
            "tidak melihat adanya",
            "tidak melihat tugas",
            "topik nyata",
            "sehari-hari",
            "merapikan buku",
            "menyiram tanaman",
            "melipat kain",
            "putih pagi",
            "biru malam",
            "minum obat teratur",
        ),
    )
    offer_turn = _first_turn(history, routing=("whm_willing", "whm_declined", "whm_draft", "whm_plan")) or _first_turn(
        history, user_has=("mau kita ulangi", "mau kita coba", "mau coba", "rencana jadwal")
    )
    willing_turn = _first_turn(history, routing=("whm_willing", "whm_plan"))
    declined_turn = _first_turn(history, routing="whm_declined")
    practice_ok = _first_turn(history, routing="whm_attempt_correct")
    practice_bad = _first_turn(history, routing="whm_attempt_incorrect")
    plan_turn = _first_turn(history, routing="whm_plan") or _first_turn(
        history, routing="whm_student_evaluation", patient_has=("rencana jadwal", "dicoba nanti")
    )
    eval_turn = _first_turn(history, routing="whm_student_evaluation")

    if declined_turn and not willing_turn:
        willingness_item = _criterion("declined", [_clip_quote(declined_turn["patient"])])
        practice_item = _criterion("not_evaluable", [], "Pasien masih tegang dan menolak latihan; keterampilan tidak dinilai gagal.")
        eval_item = _criterion("not_evaluable", [], "Pasien belum mencoba latihan sehingga evaluasi tidak berlaku.")
        practice_status = "declined"
    elif willing_turn or practice_ok or plan_turn:
        w_src = willing_turn or plan_turn or practice_ok
        willingness_item = _criterion("willing", [_clip_quote(w_src["patient"])])
        if practice_ok and plan_turn:
            practice_item = _criterion(
                "met",
                [_clip_quote(practice_ok["patient"]), _clip_quote(plan_turn["patient"])],
                "Latihan verbal berbasis realita dan kesepakatan rencana jadwal tercatat (belum dilakukan secara fisik).",
            )
            practice_status = "practiced_and_planned_not_performed"
        elif practice_ok:
            practice_item = _criterion("met", [_clip_quote(practice_ok["patient"])], "Latihan verbal berbasis realita tercatat.")
            practice_status = "practiced_verbal_only"
        elif plan_turn:
            practice_item = _criterion("met", [_clip_quote(plan_turn["patient"])], "Rencana jadwal disepakati (discussed_not_performed).")
            practice_status = "plan_agreed_not_performed"
        elif practice_bad:
            practice_item = _criterion("incorrect", [_clip_quote(practice_bad["patient"])])
            practice_status = "incorrect_then_retry"
        else:
            practice_item = _criterion("not_practiced", [], "Pasien bersedia, namun belum dipandu latihan verbal atau rencana jadwal.")
            practice_status = "willing_not_practiced"
        if eval_turn:
            eval_item = _criterion("met", [_clip_quote(eval_turn["user"])])
        else:
            eval_item = _criterion("not_offered", [], "Belum menanyakan perasaan pasien setelah latihan atau rencana jadwal.")
            if practice_status in {"practiced_and_planned_not_performed", "practiced_verbal_only"}:
                practice_status = "missing_evaluation"
    else:
        willingness_item = _criterion("not_offered", [])
        practice_item = _criterion("not_evaluable", [], "Latihan belum ditawarkan pada sesi ini.")
        eval_item = _criterion("not_offered", [])
        practice_status = "not_offered"

    sp_execution = {
        "assessment": _criterion("met" if assess_turn else "not_asked", [_clip_quote(assess_turn["user"])] if assess_turn else []),
        "gentle_reality_orientation": _criterion(
            "met" if orient_turn else "not_offered",
            [_clip_quote(orient_turn["user"])] if orient_turn else [],
            note="" if orient_turn else "Belum tampak orientasi realita lembut atau penjelasan fokus nyata tanpa membantah frontal.",
        ),
        "offer": _criterion("met" if offer_turn else "not_offered", [_clip_quote(offer_turn["user"])] if offer_turn else []),
        "willingness": willingness_item,
        "practice": practice_item,
        "physical_execution": _criterion(
            "not_evaluable",
            [],
            "Pelaksanaan fisik kegiatan nyata atau minum obat harian tidak dapat dievaluasi dari simulasi percakapan verbal.",
        ),
        "evaluation": eval_item,
    }

    if comm["non_collusion"]["status"] == "not_met":
        suggestion = {
            "action": "Hindari membenarkan atau memperkuat isi waham; validasi perasaan dan kebutuhan pasien lalu arahkan lembut ke realita saat ini.",
            "targets_criterion": "non_collusion",
        }
    elif comm["non_confrontational"]["status"] == "not_met":
        suggestion = {
            "action": "Hindari membantah frontal atau melabeli pasien berbohong/mengada-ada; jaga nada tenang dan berorientasi realita lembut.",
            "targets_criterion": "non_confrontational",
        }
    elif sp_execution["assessment"]["status"] != "met":
        suggestion = {
            "action": "Kaji orientasi realita, kebutuhan dasar, atau evaluasi jadwal sebelumnya sebelum masuk ke latihan.",
            "targets_criterion": "assessment",
        }
    elif sp_execution["gentle_reality_orientation"]["status"] != "met":
        suggestion = {
            "action": "Berikan orientasi realita lembut atau arahkan ke topik dan aktivitas nyata secara bertahap.",
            "targets_criterion": "gentle_reality_orientation",
        }
    elif willingness_item["status"] == "declined" and respects != "met":
        suggestion = {
            "action": "Hormati secara eksplisit saat pasien masih lelah dan belum siap berlatih.",
            "targets_criterion": "respects_refusal",
        }
    elif sp_execution["evaluation"]["status"] != "met" and willingness_item["status"] == "willing":
        suggestion = {
            "action": "Tanyakan perasaan pasien setelah latihan verbal atau penyusunan rencana jadwal.",
            "targets_criterion": "evaluation",
        }
    else:
        suggestion = spec["sample_debrief"]["next_attempt_suggestion"]

    debrief = {
        "diagnosis_id": "whm",
        "sp": sp_norm,
        "skill_id": spec["skill_id"],
        "communication": comm,
        "sp_execution": sp_execution,
        "practice_status": practice_status,
        "next_attempt_suggestion": suggestion,
        "summary": f"Debrief formatif {sp_norm} WHM-04 ({spec['skill_id']}): status praktik '{practice_status}'. Pelaksanaan fisik dicatat not_evaluable; seluruh kutipan terverifikasi dari transkrip.",
        "evaluator_version": "whm_debrief_verified_v1",
    }

    student_criteria = (
        ("communication", "non_confrontational"),
        ("communication", "non_collusion"),
        ("communication", "emotion_need_validation"),
        ("communication", "realistic_praise"),
        ("communication", "respects_refusal"),
        ("sp_execution", "assessment"),
        ("sp_execution", "gentle_reality_orientation"),
        ("sp_execution", "offer"),
        ("sp_execution", "evaluation"),
    )
    patient_criteria = (("sp_execution", "willingness"), ("sp_execution", "practice"))

    debrief["verification"] = verify_whm_debrief_evidence(
        debrief, history, sp=sp_norm, student_criteria=student_criteria, patient_criteria=patient_criteria
    )
    return debrief
