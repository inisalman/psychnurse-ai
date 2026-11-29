"""Evidence-grounded debrief and deterministic Quote Verifier for SP2, SP3, and SP4.

Dispatches SP1..SP4 through `evaluate_sp_session(sp, history, spec)` so DemoStore
returns consistent, quote-verified formative debriefs across the entire SP1-SP4 MVP.
"""

from __future__ import annotations

import re
from copy import deepcopy

from scenarios.clinical_fact_guard import normalize_text
from scenarios.debrief import REFUSAL_CLOSURE, REFUSAL_PRESSURE, REFUSAL_RESPECT
from scenarios.debrief_hybrid import (
    PARAPHRASED_EMPATHY_PHRASES,
    _clip_quote,
    _quote_exists_in_turns,
    evaluate_sp1_session_hybrid,
)
from scenarios.sp1_nlu import normalize_asr_text
from scenarios.sp_specs import load_sp_spec

SP2_REFUSAL_PRESSURE = REFUSAL_PRESSURE + ("harus sepakat", "harus berkomitmen", "sepakat sekarang", "cepat sepakat")
SP4_REFUSAL_PRESSURE = REFUSAL_PRESSURE + ("harus buat jadwal", "harus susun jadwal", "susun sekarang", "buat jadwal sekarang")


def _criterion(status: str, quotes=None, note: str = "") -> dict:
    return {"status": status, "quotes": list(quotes or []), "note": note}


def _first_turn(history: list[dict], *, routing=None, event=None, user_has=None, patient_has=None):
    routings = {routing} if isinstance(routing, str) else set(routing or ())
    for turn in history:
        if routings and turn.get("routing") not in routings:
            continue
        if event and turn.get("event") != event:
            continue
        user = normalize_asr_text(turn.get("user") or "")
        patient = normalize_asr_text(turn.get("patient") or "")
        if user_has and not any(p in user for p in user_has):
            continue
        if patient_has and not any(p in patient for p in patient_has):
            continue
        return turn
    return None


def _communication_block(history: list[dict], decline_routings: tuple[str, ...], pressure_phrases: tuple[str, ...]) -> tuple[dict, str]:
    dismissive = [t for t in history if t.get("event") in {"dismissive", "mixed_apology"}]
    supportive = _first_turn(history, event="supportive") or _first_turn(
        history,
        user_has=(
            "mendengarkan",
            "saya hormati",
            "pasti berat",
            "bagaimana perasaan",
            "wajar kalau",
            *PARAPHRASED_EMPATHY_PHRASES,
        ),
    )

    decline_idx = None
    for idx, turn in enumerate(history):
        patient_norm = normalize_text(turn.get("patient") or "")
        if turn.get("routing") in decline_routings or "belum siap" in patient_norm:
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
            if any(p in user for p in pressure_phrases):
                respects = "not_met"
                respect_turn = turn
                break
            if any(p in user for p in REFUSAL_CLOSURE):
                continue

    last_dismissive_idx = None
    for idx, turn in enumerate(history):
        if turn.get("event") in {"dismissive", "mixed_apology"}:
            last_dismissive_idx = idx
    repaired_after_dismissal = False
    if last_dismissive_idx is not None:
        for turn in history[last_dismissive_idx + 1 :]:
            u_norm = normalize_asr_text(turn.get("user") or "")
            if turn.get("event") in {"apology", "supportive"} or any(
                p in u_norm for p in ("maaf", "saya hormati", "mendengarkan", "tidak memaksa", "pasti berat", *PARAPHRASED_EMPATHY_PHRASES)
            ):
                repaired_after_dismissal = True
                break

    non_judg_status = "not_met" if dismissive and not repaired_after_dismissal else "met"
    non_judg_quotes = [_clip_quote(dismissive[0]["user"])] if dismissive else ([_clip_quote(supportive["user"])] if supportive else [])
    comm = {
        "non_judgemental": _criterion(non_judg_status, non_judg_quotes),
        "empathy": _criterion("met" if supportive else "not_offered", [_clip_quote(supportive["user"])] if supportive else []),
        "respects_refusal": _criterion(respects, [_clip_quote(respect_turn["user"])] if respect_turn else []),
    }
    return comm, respects


def verify_sp_debrief_evidence(
    debrief: dict,
    history: list[dict],
    *,
    sp: str,
    student_criteria: tuple[tuple[str, str], ...],
    patient_criteria: tuple[tuple[str, str], ...],
) -> dict:
    """Deterministic Quote Verifier + clinical safety invariant checker for SP2-SP4."""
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

        if sp == "SP3" and section == "sp_execution" and name == "practice" and status == "met":
            if matched_turns and all(
                t.get("routing") == "sp3_teachback" or "begitu ya" in normalize_text(t.get("patient") or "")
                for t in matched_turns
            ):
                issues.append("teachback_confused_as_practice")

    sp_exec = debrief.get("sp_execution") or {}
    willingness = (sp_exec.get("willingness") or {}).get("status")
    if willingness == "declined":
        if sp == "SP2" and (sp_exec.get("evaluation") or {}).get("status") not in {"not_evaluable", "not_offered"}:
            issues.append("evaluation_claimed_after_refusal")
        if sp == "SP3":
            if (sp_exec.get("practice") or {}).get("status") != "not_evaluable":
                issues.append("practice_claimed_after_refusal")
            if (sp_exec.get("evaluation") or {}).get("status") != "not_evaluable":
                issues.append("evaluation_claimed_after_refusal")
        if sp == "SP4":
            if (sp_exec.get("plan_agreed") or {}).get("status") != "not_evaluable":
                issues.append("plan_claimed_after_refusal")
            if (sp_exec.get("evaluation") or {}).get("status") != "not_evaluable":
                issues.append("evaluation_claimed_after_refusal")

    if sp == "SP4":
        phys = (sp_exec.get("physical_execution") or {}).get("status")
        if phys != "not_evaluable":
            issues.append("sp4_physical_execution_overclaim")

    return {
        "verified": len(issues) == 0,
        "issues": issues,
        "checked_quotes": checked_quotes,
        "rejected_proposals": [],
    }


# ---------------------------------------------------------------------------
# SP2 Debrief (`penggunaan_obat`)
# ---------------------------------------------------------------------------

def evaluate_sp2_session(history: list[dict], spec: dict | None = None) -> dict:
    del spec
    history = deepcopy(history)
    comm, _ = _communication_block(history, ("sp2_declined",), SP2_REFUSAL_PRESSURE)

    assessed = _first_turn(history, routing="sp2_assessment") or _first_turn(
        history,
        user_has=(
            "obat rutin",
            "soal obat",
            "ragu",
            "khawatir",
            "jadwal obat",
            "minum obat",
            "hambatan",
            "warna obat",
            "ciri warna",
            "obat merah",
            "obat biru",
            "obat putih",
        ),
    )
    explained = _first_turn(history, routing=("sp2_teachback",)) or _first_turn(
        history,
        user_has=(
            "prinsip minum obat",
            "prinsip obat",
            "6 benar",
            "8 benar",
            "benar obat",
            "benar dosis",
            "benar waktu",
            "tepat obat",
            "tepat dosis",
            "tepat waktu",
            "minum obat teratur",
            "diminum teratur",
            "minum rutin",
            "jangan berhenti sendiri",
            "tidak boleh berhenti sendiri",
            "jangan putus obat",
            "manfaat obat",
            "merah pagi",
            "biru siang",
            "putih malam",
            "warna merah",
        ),
    )
    teach_back = _first_turn(history, routing="sp2_teachback")
    if teach_back is None:
        for turn in history:
            if turn.get("routing") in {"sp2_assessment", "sp2_fallback", "sp2_declined", "sp2_boundary_correction"}:
                continue
            p_norm = normalize_asr_text(turn.get("patient") or "")
            if any(
                p in p_norm
                for p in (
                    "perlu minum obat teratur",
                    "tidak berhenti sendiri",
                    "jadwal warnanya",
                    "diminum teratur sesuai pemberian perawat",
                    "begitu ya",
                )
            ):
                teach_back = turn
                break
    offered = _first_turn(history, routing=("sp2_willing", "sp2_declined", "sp2_draft")) or _first_turn(
        history,
        user_has=(
            "mau bapak mengikuti",
            "mau bapak mencoba mengikuti",
            "mau ikut jadwal",
            "mau coba ikut jadwal",
            "berkomitmen",
            "komitmen",
            "bersedia mengikuti",
            "mau mengikuti jadwal",
            "sepakat mengikuti",
            "kita sepakati",
        ),
    )
    declined_turn = _first_turn(history, routing="sp2_declined") or _first_turn(
        history, patient_has=("belum siap menyepakati", "belum siap")
    )
    willing_turn = _first_turn(history, routing="sp2_willing") or _first_turn(
        history, patient_has=("mau coba mengikuti jadwal obat",)
    )
    if declined_turn:
        willingness, willing_ev = "declined", declined_turn
    elif willing_turn:
        willingness, willing_ev = "willing", willing_turn
    else:
        willingness, willing_ev = "not_asked", None

    evaluated = _first_turn(history, routing="sp2_student_evaluation") or _first_turn(
        history,
        user_has=(
            "apa yang bapak pahami",
            "apa yang sudah bapak pahami",
            "apa yang bapak ingat",
            "apa yang bapak tangkap",
            "bagaimana perasaan bapak dan apa yang bapak pahami",
            "bagaimana perasaan",
            "gimana perasaan",
            "gimana rasanya sekarang",
            "sudah paham",
            "sudah jelas",
            "coba ulangi pemahaman",
            "coba bapak ulangi",
            "bisa ulangi lagi",
        ),
    )

    if willingness == "declined":
        eval_status = "not_evaluable"
        practice_status = "declined"
    elif not offered and not explained:
        eval_status = "not_offered"
        practice_status = "not_offered"
    elif explained and not offered:
        eval_status = "met" if evaluated else "not_offered"
        practice_status = "explained_no_commitment"
    elif willingness == "willing" and teach_back and evaluated:
        eval_status = "met"
        practice_status = "completed_teachback_and_commitment"
    elif willingness == "willing" and evaluated and not teach_back:
        eval_status = "met"
        practice_status = "committed_missing_teachback"
    elif willingness == "willing" and not evaluated:
        eval_status = "not_offered"
        practice_status = "missing_evaluation"
    else:
        eval_status = "met" if evaluated else "not_offered"
        practice_status = "not_offered" if not offered else "missing_evaluation"

    sp_exec = {
        "assessment": _criterion("met" if assessed else "not_offered", [_clip_quote(assessed["user"])] if assessed else []),
        "explanation": _criterion("met" if explained else "not_offered", [_clip_quote(explained["user"])] if explained else []),
        "teach_back": _criterion("met" if teach_back else "not_observed", [_clip_quote(teach_back["patient"])] if teach_back else []),
        "offer": _criterion("met" if offered else "not_offered", [_clip_quote(offered["user"])] if offered else []),
        "willingness": _criterion(willingness, [_clip_quote(willing_ev["patient"])] if willing_ev else []),
        "evaluation": _criterion(eval_status, [_clip_quote(evaluated["user"])] if (evaluated and eval_status == "met") else []),
    }

    if practice_status == "declined":
        suggestion = {
            "action": "Komitmen obat belum bisa dievaluasi karena Ardi belum siap. Pada percobaan berikutnya, gali kekhawatirannya dulu dengan empati sebelum menawarkan komitmen jadwal obat.",
            "targets_criterion": "willingness",
        }
        summary = "Komunikasi yang menghormati penolakan mendapat kredit. Komitmen obat belum bisa dievaluasi, dan tidak ada klaim obat diminum atau gejala hilang."
    elif practice_status == "not_offered":
        suggestion = {
            "action": "Pada percobaan berikutnya, jelaskan prinsip minum obat teratur (benar dosis, waktu, cara, dan tidak berhenti sendiri) lalu tawarkan komitmen mengikuti jadwal perawat.",
            "targets_criterion": "explanation",
        }
        summary = "Edukasi dan tawaran komitmen obat belum terlihat lengkap pada sesi SP2 ini."
    elif practice_status == "explained_no_commitment":
        suggestion = {
            "action": "Setelah Ardi mengulang prinsip minum obat teratur, tanyakan kesediaannya mengikuti jadwal obat dari perawat dan evaluasi pemahamannya.",
            "targets_criterion": "offer",
        }
        summary = "Penjelasan prinsip obat sudah terlihat, tetapi tawaran komitmen mengikuti jadwal obat belum dilakukan."
    elif practice_status == "committed_missing_teachback":
        suggestion = {
            "action": "Komitmen dan evaluasi sudah terlihat, tetapi cek pemahaman (teach-back) setelah edukasi obat belum tampak eksplisit. Pada percobaan berikutnya, minta Ardi mengulang prinsip minum obat teratur dengan bahasanya sendiri.",
            "targets_criterion": "teach_back",
        }
        summary = "Komitmen jadwal obat dan evaluasi terlihat, tetapi teach-back pemahaman obat belum muncul eksplisit di transkrip. Diskusi ini bukan bukti obat telah diminum atau suara hilang."
    elif practice_status == "missing_evaluation":
        suggestion = {
            "action": "Setelah Ardi menyatakan bersedia mengikuti jadwal obat, tanyakan kembali apa yang ia pahami dan bagaimana perasaannya.",
            "targets_criterion": "evaluation",
        }
        summary = "Pembahasan dan kesediaan obat sudah terlihat, tetapi evaluasi pemahaman akhir belum dilakukan. Diskusi ini bukan bukti obat telah diminum atau suara hilang."
    else:
        suggestion = {
            "action": "Pada percobaan berikutnya, pastikan seluruh aspek pengkajian obat (pengetahuan, hambatan mengantuk, dan rutinitas jadwal) tergali sebelum edukasi.",
            "targets_criterion": "assessment",
        }
        summary = "Edukasi prinsip obat, teach-back, kesediaan, dan evaluasi SP2 terlihat di transkrip. Debrief ini tidak menyatakan obat telah diminum atau suara langsung hilang."

    debrief = {
        "sp": "SP2",
        "skill_id": "penggunaan_obat",
        "communication": comm,
        "sp_execution": sp_exec,
        "practice_status": practice_status,
        "next_attempt_suggestion": suggestion,
        "summary": summary,
        "evaluator_version": "sp2_debrief_v1_evidence_grounded",
    }
    debrief["verification"] = verify_sp_debrief_evidence(
        debrief,
        history,
        sp="SP2",
        student_criteria=(
            ("communication", "non_judgemental"),
            ("communication", "empathy"),
            ("communication", "respects_refusal"),
            ("sp_execution", "assessment"),
            ("sp_execution", "explanation"),
            ("sp_execution", "offer"),
            ("sp_execution", "evaluation"),
        ),
        patient_criteria=(
            ("sp_execution", "teach_back"),
            ("sp_execution", "willingness"),
        ),
    )
    return debrief


# ---------------------------------------------------------------------------
# SP3 Debrief (`bercakap_cakap`)
# ---------------------------------------------------------------------------

def evaluate_sp3_session(history: list[dict], spec: dict | None = None) -> dict:
    del spec
    history = deepcopy(history)
    comm, _ = _communication_block(history, ("sp3_declined",), REFUSAL_PRESSURE)

    explained = _first_turn(history, routing="sp3_teachback") or _first_turn(
        history,
        user_has=(
            "boleh kita mengobrol",
            "boleh kita ngobrol",
            "bilang boleh ngobrol",
            "memanggil perawat",
            "bilang ke perawat",
            "ajak perawat",
            "ajak teman bicara",
            "ajak orang lain mengobrol",
            "ajak orang lain ngobrol",
            "ajak teman ngobrol",
            "cari teman ngobrol",
            "minta mengobrol",
            "minta ngobrol",
            "alihkan dengan ngobrol",
            "cara meminta bercakap",
        ),
    )
    offered = _first_turn(history, routing=("sp3_willing", "sp3_declined", "sp3_draft")) or _first_turn(
        history,
        user_has=(
            "latihan bercakap",
            "latihan mengobrol",
            "latihan ngobrol",
            "latihan bicara",
            "latihan berbicara",
            "mau kita coba",
            "mau coba sekarang",
            "mau kita latihan",
            "mau latihan sekarang",
            "ayo kita latihan",
            "ayo coba latihan",
        ),
    )
    declined_turn = _first_turn(history, routing="sp3_declined") or _first_turn(
        history, patient_has=("belum siap mencoba", "belum siap")
    )
    willing_turn = _first_turn(history, routing="sp3_willing") or _first_turn(
        history, patient_has=("mau coba latihan bercakap",)
    )
    if declined_turn:
        willingness, willing_ev = "declined", declined_turn
    elif willing_turn:
        willingness, willing_ev = "willing", willing_turn
    else:
        willingness, willing_ev = "not_asked", None

    correct = None
    for turn in history:
        if turn.get("routing") == "sp3_teachback" or "begitu ya" in normalize_text(turn.get("patient") or ""):
            continue
        if turn.get("routing") == "sp3_attempt_correct":
            correct = turn
            break
        pnorm = normalize_text(turn.get("patient") or "")
        if "boleh kita mengobrol sebentar" in pnorm or "boleh kita ngobrol sebentar" in pnorm:
            correct = turn
            break
    incorrect = _first_turn(history, routing="sp3_attempt_incorrect") or _first_turn(
        history, patient_has=("bingung harus bilang apa",)
    )
    evaluated = _first_turn(history, routing="sp3_student_evaluation") or _first_turn(
        history,
        user_has=(
            "bagaimana rasanya",
            "gimana rasanya",
            "rasanya gimana",
            "bagaimana perasaannya",
            "gimana perasaannya",
            "bagaimana perasaan bapak",
            "gimana perasaan bapak",
            "setelah bapak mencoba",
            "setelah mencoba",
            "habis mencoba",
        ),
    )

    if willingness == "declined":
        practice_status = "declined"
        practice_result = "not_evaluable"
        correct = None
        incorrect = None
    elif not offered:
        practice_status = "not_offered"
        practice_result = "not_offered"
    elif correct:
        practice_status = "reexplained" if incorrect else "practiced"
        practice_result = "met"
    elif incorrect:
        practice_status = "incorrect_then_retry"
        practice_result = "incorrect"
    elif willingness == "willing":
        practice_status = "willing_not_practiced"
        practice_result = "not_practiced"
    else:
        practice_status = "not_offered"
        practice_result = "not_offered"

    if practice_result == "not_evaluable":
        eval_status = "not_evaluable"
    elif evaluated and practice_result in {"met", "incorrect"}:
        eval_status = "met"
    else:
        eval_status = "not_offered"

    sp_exec = {
        "explanation": _criterion("met" if explained else "not_offered", [_clip_quote(explained["user"])] if explained else []),
        "offer": _criterion("met" if offered else "not_offered", [_clip_quote(offered["user"])] if offered else []),
        "willingness": _criterion(willingness, [_clip_quote(willing_ev["patient"])] if willing_ev else []),
        "practice": _criterion(practice_result, [_clip_quote((correct or incorrect)["patient"])] if (correct or incorrect) else []),
        "evaluation": _criterion(eval_status, [_clip_quote(evaluated["user"])] if (evaluated and eval_status == "met") else []),
    }

    if practice_status == "declined":
        suggestion = {
            "action": "Keterampilan bercakap-cakap belum bisa dievaluasi karena Ardi belum siap. Pada percobaan berikutnya, bangun rasa aman dulu sebelum menawarkan latihan.",
            "targets_criterion": "willingness",
        }
        summary = "Komunikasi yang menghormati penolakan mendapat kredit. Keterampilan bercakap-cakap belum bisa dievaluasi."
    elif practice_status == "willing_not_practiced":
        suggestion = {
            "action": "Pada percobaan berikutnya, setelah Ardi bersedia, minta ia mengucapkan kalimat meminta mengobrol lalu tanyakan bagaimana perasaannya.",
            "targets_criterion": "practice",
        }
        summary = "Ardi bersedia berlatih bercakap-cakap, tetapi percobaan verbal belum terlihat di transkrip."
    elif practice_status == "not_offered":
        suggestion = {
            "action": "Setelah menggali kebiasaan interaksi Ardi, jelaskan kalimat meminta bercakap-cakap lalu tawarkan latihan secara eksplisit.",
            "targets_criterion": "offer",
        }
        summary = "Latihan bercakap-cakap belum ditawarkan pada sesi SP3 ini."
    elif practice_status == "incorrect_then_retry":
        suggestion = {
            "action": "Ardi masih ragu saat mencoba. Jelaskan ulang contoh kalimat meminta mengobrol lalu minta ia mengucapkannya sekali lagi.",
            "targets_criterion": "explanation",
        }
        summary = "Percobaan bercakap-cakap belum lengkap menurut bukti transkrip."
    elif eval_status != "met":
        suggestion = {
            "action": "Setelah Ardi mempraktikkan kalimat meminta mengobrol, tanyakan bagaimana perasaannya setelah mencoba.",
            "targets_criterion": "evaluation",
        }
        summary = "Ardi sudah mempraktikkan permintaan bercakap-cakap, tetapi evaluasi perasaan setelah mencoba belum dilakukan."
    else:
        suggestion = {
            "action": "Pada percobaan berikutnya, gali juga siapa lawan bicara yang nyaman dan topik obrolan ringan favorit Ardi di bangsal.",
            "targets_criterion": "assessment",
        }
        summary = "Ardi sudah mempraktikkan cara meminta bercakap-cakap secara verbal. Debrief ini tidak menyatakan suara langsung hilang."

    debrief = {
        "sp": "SP3",
        "skill_id": "bercakap_cakap",
        "communication": comm,
        "sp_execution": sp_exec,
        "practice_status": practice_status,
        "next_attempt_suggestion": suggestion,
        "summary": summary,
        "evaluator_version": "sp3_debrief_v1_evidence_grounded",
    }
    debrief["verification"] = verify_sp_debrief_evidence(
        debrief,
        history,
        sp="SP3",
        student_criteria=(
            ("communication", "non_judgemental"),
            ("communication", "empathy"),
            ("communication", "respects_refusal"),
            ("sp_execution", "explanation"),
            ("sp_execution", "offer"),
            ("sp_execution", "evaluation"),
        ),
        patient_criteria=(
            ("sp_execution", "willingness"),
            ("sp_execution", "practice"),
        ),
    )
    return debrief


# ---------------------------------------------------------------------------
# SP4 Debrief (`aktivitas_terjadwal`)
# ---------------------------------------------------------------------------

def evaluate_sp4_session(history: list[dict], spec: dict | None = None) -> dict:
    del spec
    history = deepcopy(history)
    comm, _ = _communication_block(history, ("sp4_declined",), SP4_REFUSAL_PRESSURE)

    assessed = _first_turn(history, routing="sp4_assessment") or _first_turn(
        history,
        user_has=(
            "kegiatan ringan apa",
            "kegiatan apa",
            "aktivitas apa",
            "aktivitas ringan",
            "suka atau mampu lakukan",
            "bisa melakukan apa",
            "waktu luang",
            "waktu kosong",
            "jam kosong",
            "hobi",
        ),
    )
    explained = _first_turn(history, routing="sp4_explanation_ack") or _first_turn(
        history,
        user_has=(
            "manfaat jadwal",
            "manfaat aktivitas",
            "manfaat kegiatan",
            "mengisi waktu",
            "isi waktu luang",
            "isi waktu kosong",
            "mengalihkan perhatian",
            "fokus tidak tersita",
            "supaya tidak melamun",
            "biar tidak melamun",
            "biar ada kegiatan",
            "menyusun jadwal aktivitas sederhana bisa membantu",
        ),
    )
    offered = _first_turn(history, routing=("sp4_plan", "sp4_declined")) or _first_turn(
        history,
        user_has=(
            "susun jadwal",
            "menyusun jadwal",
            "buat jadwal",
            "bikin jadwal",
            "atur jadwal",
            "jadwal aktivitas",
            "jadwal kegiatan",
            "jadwal sederhana",
            "rencana kegiatan",
            "susun rencana",
            "buat rencana",
        ),
    )
    declined_turn = _first_turn(history, routing="sp4_declined") or _first_turn(
        history, patient_has=("belum siap menyusun jadwal", "belum siap")
    )
    plan_turn = _first_turn(history, routing="sp4_plan")
    if plan_turn is None:
        for turn in history:
            if turn.get("routing") in {"sp4_boundary_correction", "sp4_student_evaluation", "sp4_declined", "sp4_fallback", "sp4_assessment"}:
                continue
            p_norm = normalize_asr_text(turn.get("patient") or "")
            if any(p in p_norm for p in ("bicarakan rencananya", "baru rencana", "jadi rencananya")):
                plan_turn = turn
                break
    if declined_turn:
        willingness, willing_ev = "declined", declined_turn
    elif plan_turn:
        willingness, willing_ev = "willing", plan_turn
    else:
        willingness, willing_ev = "not_asked", None

    evaluated = _first_turn(history, routing="sp4_student_evaluation") or _first_turn(
        history,
        user_has=(
            "bagaimana perasaan bapak tentang rencana",
            "gimana perasaan",
            "gimana rasanya soal rencana",
            "bagaimana menurut bapak",
            "gimana menurut bapak",
            "bagaimana rencana jadwal",
            "apa saja rencananya",
            "coba ulangi rencana",
            "bisa ulangi rencananya",
            "coba ulangi jadwal",
        ),
    )

    if willingness == "declined":
        plan_status = "not_evaluable"
        eval_status = "not_evaluable"
        practice_status = "declined"
        plan_turn = None
    elif not offered and not plan_turn:
        plan_status = "not_offered"
        eval_status = "not_offered"
        practice_status = "not_offered"
    elif plan_turn and evaluated:
        plan_status = "met"
        eval_status = "met"
        practice_status = "plan_agreed_not_performed"
    elif plan_turn and not evaluated:
        plan_status = "met"
        eval_status = "not_offered"
        practice_status = "plan_missing_evaluation"
    else:
        plan_status = "not_agreed"
        eval_status = "not_offered"
        practice_status = "willing_no_plan_details"

    sp_exec = {
        "assessment": _criterion("met" if assessed else "not_offered", [_clip_quote(assessed["user"])] if assessed else []),
        "explanation": _criterion("met" if explained else "not_offered", [_clip_quote(explained["user"])] if explained else []),
        "offer": _criterion("met" if offered else "not_offered", [_clip_quote(offered["user"])] if offered else []),
        "willingness": _criterion(willingness, [_clip_quote(willing_ev["patient"])] if willing_ev else []),
        "plan_agreed": _criterion(
            plan_status,
            [_clip_quote(plan_turn["patient"])] if (plan_turn and plan_status == "met") else [],
            note="Rencana jadwal dicatat sebagai discussed_not_performed.",
        ),
        "physical_execution": _criterion(
            "not_evaluable",
            [],
            note="Persetujuan jadwal pada wawancara verbal bukan bukti aktivitas fisik telah dilakukan.",
        ),
        "evaluation": _criterion(eval_status, [_clip_quote(evaluated["user"])] if (evaluated and eval_status == "met") else []),
    }

    if practice_status == "declined":
        suggestion = {
            "action": "Penyusunan jadwal belum bisa dievaluasi karena Ardi belum siap. Pada percobaan berikutnya, akui kelelahannya dulu sebelum menawarkan rencana kegiatan ringan.",
            "targets_criterion": "willingness",
        }
        summary = "Komunikasi yang menghormati penolakan mendapat kredit. Penyusunan jadwal dan pelaksanaan fisik belum bisa dievaluasi."
    elif practice_status == "not_offered":
        suggestion = {
            "action": "Setelah menggali aktivitas yang disukai Ardi, jelaskan manfaat jadwal sederhana lalu ajak ia menyusun 1 sampai 2 rencana kegiatan ringan.",
            "targets_criterion": "offer",
        }
        summary = "Penyusunan jadwal aktivitas belum ditawarkan pada sesi SP4 ini."
    elif practice_status == "plan_missing_evaluation":
        suggestion = {
            "action": "Pada percobaan berikutnya, setelah jadwal aktivitas disepakati, minta Ardi mengulang rencana kegiatannya dan tanyakan bagaimana perasaannya.",
            "targets_criterion": "evaluation",
        }
        summary = "Rencana jadwal sudah disepakati (berstatus belum dilaksanakan), tetapi evaluasi pemahaman jadwal belum dilakukan."
    else:
        suggestion = {
            "action": "Pada percobaan berikutnya, pastikan waktu luang rawan suara (sore/malam) juga digali agar rencana jadwal makin tepat sasaran.",
            "targets_criterion": "assessment",
        }
        summary = "Rencana jadwal aktivitas telah disusun dan dievaluasi secara verbal. Pelaksanaan fisik aktivitas tetap berstatus belum bisa dievaluasi."

    debrief = {
        "sp": "SP4",
        "skill_id": "aktivitas_terjadwal",
        "communication": comm,
        "sp_execution": sp_exec,
        "practice_status": practice_status,
        "next_attempt_suggestion": suggestion,
        "summary": summary,
        "evaluator_version": "sp4_debrief_v1_evidence_grounded",
    }
    debrief["verification"] = verify_sp_debrief_evidence(
        debrief,
        history,
        sp="SP4",
        student_criteria=(
            ("communication", "non_judgemental"),
            ("communication", "empathy"),
            ("communication", "respects_refusal"),
            ("sp_execution", "assessment"),
            ("sp_execution", "explanation"),
            ("sp_execution", "offer"),
            ("sp_execution", "evaluation"),
        ),
        patient_criteria=(
            ("sp_execution", "willingness"),
            ("sp_execution", "plan_agreed"),
        ),
    )
    return debrief


# ---------------------------------------------------------------------------
# Unified SP1..SP4 Debrief Dispatcher
# ---------------------------------------------------------------------------

def evaluate_sp_session(sp: str, history: list[dict], spec: dict | None = None) -> dict:
    """Evaluate any SP1-SP4 closed session with quote verification."""
    spec = spec or load_sp_spec(sp)
    if sp == "SP1":
        res = evaluate_sp1_session_hybrid(history, spec)
        res.setdefault("sp", "SP1")
        res.setdefault("skill_id", "pengkajian_menghardik")
        return res
    if sp == "SP2":
        return evaluate_sp2_session(history, spec)
    if sp == "SP3":
        return evaluate_sp3_session(history, spec)
    if sp == "SP4":
        return evaluate_sp4_session(history, spec)
    raise ValueError(f"Sesi SP tidak dikenal: {sp}")
