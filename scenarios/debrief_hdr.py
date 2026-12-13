"""Evidence-grounded Quote-Verified formative debrief for HDR-02 (SP1-SP4)."""

from __future__ import annotations

from scenarios.clinical_fact_guard import normalize_text
from scenarios.debrief import REFUSAL_CLOSURE, REFUSAL_PRESSURE, REFUSAL_RESPECT
from scenarios.debrief_hybrid import PARAPHRASED_EMPATHY_PHRASES, _clip_quote, _quote_exists_in_turns
from scenarios.hdr_handlers import has_hdr_realistic_praise, is_hdr_dismissive_or_comparing
from scenarios.hdr_specs import load_hdr_spec
from scenarios.sp1_nlu import normalize_asr_text

HDR_REFUSAL_PRESSURE = REFUSAL_PRESSURE + (
    "harus coba",
    "harus latihan",
    "harus buat jadwal",
    "jangan pemalu terus",
    "cepat lakukan",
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


def _hdr_communication_block(history: list[dict]) -> tuple[dict, str]:
    dismissive = [
        t
        for t in history
        if t.get("event") in {"dismissive", "mixed_apology"}
        or is_hdr_dismissive_or_comparing(t.get("user") or "")
    ]
    supportive = _first_turn(history, event="supportive") or _first_turn(
        history,
        user_has=(
            "mendengarkan",
            "saya hormati",
            "pasti berat",
            "pelan-pelan",
            "pelan pelan",
            "tidak memaksa",
            "wajar kalau",
            *PARAPHRASED_EMPATHY_PHRASES,
        ),
    )
    praise_turn = _first_turn(history, user_predicate=has_hdr_realistic_praise)

    decline_idx = None
    for idx, turn in enumerate(history):
        patient_norm = normalize_text(turn.get("patient") or "")
        if turn.get("routing") == "hdr_declined" or "belum siap" in patient_norm:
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
            if any(p in user for p in HDR_REFUSAL_PRESSURE):
                respects = "not_met"
                respect_turn = turn
                break
            if any(p in user for p in REFUSAL_CLOSURE):
                continue

    last_dismissive_idx = None
    for idx, turn in enumerate(history):
        if turn.get("event") in {"dismissive", "mixed_apology"} or is_hdr_dismissive_or_comparing(turn.get("user") or ""):
            last_dismissive_idx = idx
    repaired = False
    if last_dismissive_idx is not None:
        for turn in history[last_dismissive_idx + 1 :]:
            u_norm = normalize_asr_text(turn.get("user") or "")
            if turn.get("event") in {"apology", "supportive"} or any(
                p in u_norm for p in ("maaf", "saya hormati", "mendengarkan", "tidak memaksa", "pasti berat", *PARAPHRASED_EMPATHY_PHRASES)
            ):
                repaired = True
                break

    non_judg_status = "not_met" if dismissive and not repaired else "met"
    non_judg_quotes = [_clip_quote(dismissive[0]["user"])] if dismissive else ([_clip_quote(supportive["user"])] if supportive else [])

    comm = {
        "non_judgemental": _criterion(non_judg_status, non_judg_quotes),
        "empathy": _criterion("met" if supportive else "not_offered", [_clip_quote(supportive["user"])] if supportive else []),
        "realistic_praise": _criterion(
            "met" if praise_turn else "not_offered",
            [_clip_quote(praise_turn["user"])] if praise_turn else [],
            note="" if praise_turn else "Belum tampak pujian konkret dan realistis atas langkah kecil pasien.",
        ),
        "respects_refusal": _criterion(respects, [_clip_quote(respect_turn["user"])] if respect_turn else []),
    }
    return comm, respects


def verify_hdr_debrief_evidence(
    debrief: dict,
    history: list[dict],
    *,
    sp: str,
    student_criteria: tuple[tuple[str, str], ...],
    patient_criteria: tuple[tuple[str, str], ...],
) -> dict:
    """Deterministic Quote Verifier + clinical safety invariant checker for HDR SP1-SP4."""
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

        if status == "met" and name != "non_judgemental" and not matched_turns:
            issues.append(f"ungrounded_met_claim:{section}.{name}")

        if section == "sp_execution" and name == "practice" and status == "met":
            if matched_turns and all(
                t.get("routing") == "hdr_teachback" or "begitu ya" in normalize_text(t.get("patient") or "")
                for t in matched_turns
            ):
                issues.append("teachback_confused_as_practice")

    sp_exec = debrief.get("sp_execution") or {}
    if (sp_exec.get("physical_execution") or {}).get("status") != "not_evaluable":
        issues.append("hdr_physical_execution_overclaim")

    willingness = (sp_exec.get("willingness") or {}).get("status")
    if willingness == "declined":
        if (sp_exec.get("practice") or {}).get("status") != "not_evaluable":
            issues.append("practice_claimed_after_refusal")
        if (sp_exec.get("evaluation") or {}).get("status") not in {"not_evaluable", "not_offered"}:
            issues.append("evaluation_claimed_after_refusal")

    return {
        "verified": len(issues) == 0,
        "issues": issues,
        "checked_quotes": checked_quotes,
        "sp": sp,
    }


def evaluate_hdr_session(sp: str, history: list[dict], spec: dict | None = None) -> dict:
    """Evaluate a closed HDR SP1-SP4 encounter with verified transcript quotes."""
    sp_norm = (sp or "SP1").upper()
    spec = spec or load_hdr_spec(sp_norm)
    comm, respects = _hdr_communication_block(history)

    assess_turn = _first_turn(history, routing="hdr_assessment") or _first_turn(
        history,
        user_has=("perasaan", "penilaian diri", "jadwal kemarin", "rencana kemarin", "kemampuan kedua", "kemampuan ketiga", "kemampuan keempat"),
    )
    pos_turn = _first_turn(history, routing="hdr_positive_aspects") or _first_turn(
        history,
        user_has=("aspek positif", "hal positif", "kemampuan", "kelebihan", "kegiatan sederhana", "masih sanggup"),
    )
    explain_turn = _first_turn(history, routing="hdr_teachback") or _first_turn(
        history,
        user_has=("sprei", "selimut", "lap meja", "sapu lantai", "pakai sabun", "rak tirisan", "catatan", "salam singkat", "langkahnya"),
    )
    offer_turn = _first_turn(history, routing=("hdr_willing", "hdr_declined", "hdr_draft", "hdr_plan")) or _first_turn(
        history,
        user_has=("mau kita coba", "mau coba", "kita latihan", "masukkan ke jadwal", "rencana jadwal"),
    )
    willing_turn = _first_turn(history, routing=("hdr_willing", "hdr_plan"))
    declined_turn = _first_turn(history, routing="hdr_declined")
    practice_ok = _first_turn(history, routing="hdr_attempt_correct")
    practice_bad = _first_turn(history, routing="hdr_attempt_incorrect")
    plan_turn = _first_turn(history, routing="hdr_plan") or _first_turn(
        history,
        routing="hdr_student_evaluation",
        patient_has=("rencana jadwal", "dicoba nanti"),
    )
    eval_turn = _first_turn(history, routing="hdr_student_evaluation")

    if declined_turn and not willing_turn:
        willingness_item = _criterion("declined", [_clip_quote(declined_turn["patient"])])
        practice_item = _criterion("not_evaluable", [], "Pasien menolak latihan; keterampilan tidak dinilai gagal.")
        eval_item = _criterion("not_evaluable", [], "Pasien belum mencoba latihan sehingga evaluasi tidak berlaku.")
        practice_status = "declined"
    elif willing_turn or practice_ok or plan_turn:
        w_src = willing_turn or plan_turn or practice_ok
        willingness_item = _criterion("willing", [_clip_quote(w_src["patient"])])
        if practice_ok and plan_turn:
            practice_item = _criterion(
                "met",
                [_clip_quote(practice_ok["patient"]), _clip_quote(plan_turn["patient"])],
                "Percobaan verbal dan rencana jadwal tercatat (belum dilakukan secara fisik).",
            )
            practice_status = "practiced_and_planned_not_performed"
        elif practice_ok:
            practice_item = _criterion(
                "met",
                [_clip_quote(practice_ok["patient"])],
                "Percobaan verbal langkah kegiatan tercatat.",
            )
            practice_status = "practiced_verbal_only"
        elif plan_turn:
            practice_item = _criterion(
                "met",
                [_clip_quote(plan_turn["patient"])],
                "Rencana jadwal disepakati (status discussed_not_performed).",
            )
            practice_status = "plan_agreed_not_performed"
        elif practice_bad:
            practice_item = _criterion("incorrect", [_clip_quote(practice_bad["patient"])])
            practice_status = "incorrect_then_retry"
        else:
            practice_item = _criterion("not_practiced", [], "Pasien bersedia, namun belum dipandu mencoba langkah verbal atau rencana jadwal.")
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
        "assessment": _criterion("met" if assess_turn else "not_asked", [_clip_quote(assess_turn["user"])] if assess_turn else []),
    }
    if sp_norm == "SP1":
        sp_execution["positive_aspects"] = _criterion(
            "met" if pos_turn else "not_asked",
            [_clip_quote(pos_turn["user"])] if pos_turn else [],
            note="" if pos_turn else "Belum menggali kemampuan atau aspek positif yang masih dimiliki pasien.",
        )
    sp_execution.update(
        {
            "explanation": _criterion("met" if explain_turn else "not_offered", [_clip_quote(explain_turn["user"])] if explain_turn else []),
            "offer": _criterion("met" if offer_turn else "not_offered", [_clip_quote(offer_turn["user"])] if offer_turn else []),
            "willingness": willingness_item,
            "practice": practice_item,
            "physical_execution": _criterion(
                "not_evaluable",
                [],
                "Pelaksanaan fisik kegiatan di bangsal tidak dapat dievaluasi dari simulasi percakapan verbal.",
            ),
            "evaluation": eval_item,
        }
    )

    # Concrete single improvement target
    if comm["non_judgemental"]["status"] == "not_met":
        suggestion = {
            "action": "Pada percobaan berikutnya, hindari membandingkan atau meremehkan pasien, dan segera validasi perasaannya dengan tenang.",
            "targets_criterion": "non_judgemental",
        }
    elif sp_norm == "SP1" and sp_execution["positive_aspects"]["status"] != "met":
        suggestion = {
            "action": "Pada percobaan berikutnya, gali secara spesifik kemampuan atau aspek positif yang masih sanggup dilakukan pasien sebelum memilih kegiatan latihan.",
            "targets_criterion": "positive_aspects",
        }
    elif sp_execution["assessment"]["status"] != "met":
        suggestion = {
            "action": (
                "Pada percobaan berikutnya, kaji dulu penilaian diri negatif dan perasaan pasien sebelum masuk ke latihan."
                if sp_norm == "SP1"
                else "Pada percobaan berikutnya, evaluasi dulu rencana jadwal kegiatan sebelumnya sebelum melatih kemampuan baru."
            ),
            "targets_criterion": "assessment",
        }
    elif comm["realistic_praise"]["status"] != "met":
        suggestion = {
            "action": "Pada percobaan berikutnya, berikan pujian yang konkret dan realistis atas usaha atau langkah verbal kecil pasien.",
            "targets_criterion": "realistic_praise",
        }
    elif willingness_item["status"] == "declined" and respects != "met":
        suggestion = {
            "action": "Ketika pasien menyatakan belum siap mencoba, nyatakan secara eksplisit bahwa Anda menghormati keputusannya tanpa memaksa.",
            "targets_criterion": "respects_refusal",
        }
    elif sp_execution["evaluation"]["status"] != "met" and willingness_item["status"] == "willing":
        suggestion = {
            "action": "Setelah pasien mencoba langkah verbal atau menyepakati rencana jadwal, tanyakan bagaimana perasaannya sekarang.",
            "targets_criterion": "evaluation",
        }
    else:
        suggestion = spec["sample_debrief"]["next_attempt_suggestion"]

    summary = (
        f"Debrief formatif {sp_norm} HDR ({spec['skill_id']}): status praktik '{practice_status}'. "
        "Pelaksanaan fisik kegiatan dicatat not_evaluable dalam wawancara verbal; seluruh kutipan telah diverifikasi dari transkrip."
    )

    debrief = {
        "diagnosis_id": "hdr",
        "sp": sp_norm,
        "skill_id": spec["skill_id"],
        "communication": comm,
        "sp_execution": sp_execution,
        "practice_status": practice_status,
        "next_attempt_suggestion": suggestion,
        "summary": summary,
        "evaluator_version": "hdr_debrief_verified_v1",
    }

    student_criteria = [
        ("communication", "non_judgemental"),
        ("communication", "empathy"),
        ("communication", "realistic_praise"),
        ("communication", "respects_refusal"),
        ("sp_execution", "assessment"),
        ("sp_execution", "explanation"),
        ("sp_execution", "offer"),
        ("sp_execution", "evaluation"),
    ]
    if sp_norm == "SP1":
        student_criteria.append(("sp_execution", "positive_aspects"))
    patient_criteria = (
        ("sp_execution", "willingness"),
        ("sp_execution", "practice"),
    )

    debrief["verification"] = verify_hdr_debrief_evidence(
        debrief,
        history,
        sp=sp_norm,
        student_criteria=tuple(student_criteria),
        patient_criteria=patient_criteria,
    )
    return debrief
