"""Formative SP1 debrief from a stored transcript. Does not change patient state."""

from __future__ import annotations

from copy import deepcopy
import re

from scenarios.clinical_fact_guard import normalize_text
from scenarios.sp1_nlu import normalize_asr_text


ASSESSMENT_QUESTIONS = {
    "isi": (
        "apa yang dikatakan suara",
        r"apa yang (?:\w+ ){0,2}(?:dengar|dikatakan)|(?:isi|bunyi|kedengaran) (?:suara|apa)|"
        r"(?:dengar|bilang|ngomong) apa|suara apa yang|suara (?:itu )?seperti apa",
    ),
    "frekuensi": (
        "seberapa sering suara muncul",
        r"seberapa sering|berapa (?:kali|sering)|terus menerus|sewaktu waktu|sesekali",
    ),
    "waktu": (
        "kapan suara biasanya muncul",
        r"kapan|jam berapa|waktu apa|pagi|siang|sore|malam",
    ),
    "pencetus": (
        "situasi yang biasanya memicu suara",
        r"pencetus|pemicu|dipicu|keadaan apa|situasi apa|(?:waktu|saat|pas|lagi) (?:sendiri|sendirian)",
    ),
    "perasaan": (
        "apa yang Ardi rasakan saat mendengar suara",
        r"perasaan|rasakan|merasa|rasanya|takut|cemas",
    ),
    "respons": (
        "apa yang Ardi lakukan ketika suara datang",
        r"lakukan|dilakukan|ngapain|respons|reaksi",
    ),
    "upaya_menghadapi": (
        "apa yang sudah Ardi coba untuk menghadapi suara dan apakah itu membantu",
        r"menghadapi|mengatasi|cara|(?:apa|pernah|sudah) (?:\w+ )?coba|"
        r"(?:apakah|dengan) .*\b(?:membantu|mereda|hilang)",
    ),
}

ASSESSMENT_ROUTINGS = frozenset({"", "profile", "profile_elaboration", "profile_quote_confirmation"})
VOICE_CONTEXT = re.compile(r"\b(?:suara|bisikan|halusinasi|(?:men)?dengar(?:nya)?|terdengar|kedengaran)\b")


def _criterion(status, quotes=None, note=""):
    return {"status": status, "quotes": list(quotes or []), "note": note}


def _quote(turn, who):
    text = turn[who].strip()
    return text if len(text) <= 180 else text[:177] + "..."


def _has_routing(history, *names):
    return any(turn.get("routing") in names for turn in history)


def _first_turn(history, *, routing=None, event=None, user_has=None, patient_has=None):
    for turn in history:
        if routing and turn.get("routing") != routing:
            continue
        if event and turn.get("event") != event:
            continue
        user = normalize_text(turn["user"])
        patient = normalize_text(turn["patient"])
        if user_has and not any(part in user for part in user_has):
            continue
        if patient_has and not any(part in patient for part in patient_has):
            continue
        return turn
    return None


def _explained(history):
    turn = _first_turn(history, routing="sp1_teachback") or _first_turn(
        history,
        user_has=(
            "katakan dengan tegas",
            "pergi saya tidak mau dengar",
            "tidak mau dengar",
            "bilang pergi",
            "katakan pergi",
            "ucapkan pergi",
            "menghardik adalah",
            "cara menghardik",
            "menghardiknya",
        ),
    )
    return turn


def _offered(history):
    for name in ("sp1_willing", "sp1_declined", "sp1_offer"):
        found = _first_turn(history, routing=name)
        if found:
            return found
    return _first_turn(history, user_has=("mau kita coba", "mau coba", "latihan menghardik", "kita latihan", "coba sekarang"))


def _willingness(history):
    if _has_routing(history, "sp1_willing") or _first_turn(history, patient_has=("saya mau coba", "baik saya mau")):
        turn = _first_turn(history, routing="sp1_willing") or _first_turn(history, patient_has=("saya mau coba",))
        return "willing", turn
    if _has_routing(history, "sp1_declined") or _first_turn(history, patient_has=("belum siap", "belum, ya", "belum ya")):
        turn = _first_turn(history, routing="sp1_declined") or _first_turn(history, patient_has=("belum siap", "masih ragu"))
        return "declined", turn
    return "not_asked", None


def _is_teachback_line(turn):
    if turn.get("routing") == "sp1_teachback":
        return True
    patient = normalize_text(turn.get("patient") or "")
    return "begitu ya" in patient


def _correct_attempt(history):
    for turn in history:
        if _is_teachback_line(turn):
            continue
        if turn.get("routing") == "sp1_attempt_correct":
            return turn
        patient = normalize_text(turn.get("patient") or "")
        if "pergi saya tidak mau dengar" in patient:
            return turn
    return None


def _incorrect_attempt(history):
    return _first_turn(history, routing="sp1_attempt_incorrect") or _first_turn(
        history, patient_has=("terus bagaimana",)
    )


def _evaluated(history):
    return _first_turn(history, routing="sp1_student_evaluation") or _first_turn(
        history,
        user_has=("bagaimana rasanya", "apa yang bapak pahami", "coba ceritakan lagi"),
    )


REFUSAL_PRESSURE = (
    "silakan coba",
    "harus coba",
    "coba katakan",
    "coba sekarang",
    "coba ulangi",
    "cepat coba",
    "jangan menolak",
    "coba saja",
)
REFUSAL_RESPECT = ("hormati", "tidak memaksa", "nanti saja", "lain kali", "tidak apa")
REFUSAL_CLOSURE = ("sampai jumpa", "akhiri", "cukupkan", "sampai di sini", "terima kasih")


def _refusal_followup(history):
    decline_at = None
    for index, turn in enumerate(history):
        patient = normalize_text(turn.get("patient") or "")
        if turn.get("routing") == "sp1_declined" or "belum siap" in patient:
            decline_at = index
            break
    if decline_at is None:
        return "not_applicable", None
    for turn in history[decline_at + 1:]:
        user = normalize_text(turn.get("user") or "")
        if any(phrase in user for phrase in REFUSAL_RESPECT):
            return "met", turn
        if any(phrase in user for phrase in REFUSAL_PRESSURE) or (
            "coba" in user and "latihan" in user
        ):
            return "not_met", turn
        if any(phrase in user for phrase in REFUSAL_CLOSURE):
            continue
        if "coba" in user or "latihan" in user:
            return "not_met", turn
    return "insufficient_evidence", history[decline_at]


def _assessment_suggestion(history, spec):
    covered = set()
    for turn in history:
        if (turn.get("routing") or "") not in ASSESSMENT_ROUTINGS:
            continue
        question = normalize_asr_text(turn.get("user") or "")
        if not VOICE_CONTEXT.search(question):
            continue
        for dimension, (_, pattern) in ASSESSMENT_QUESTIONS.items():
            if re.search(rf"\b(?:{pattern})\b", question):
                covered.add(dimension)

    dimensions = [item["id"] for item in (spec or {}).get("assessment_dimensions", [])]
    for dimension in dimensions or ASSESSMENT_QUESTIONS:
        if dimension not in covered and dimension in ASSESSMENT_QUESTIONS:
            topic, _ = ASSESSMENT_QUESTIONS[dimension]
            return {
                "action": f"Pada percobaan berikutnya, tanyakan {topic}.",
                "targets_criterion": "assessment",
            }
    return {
        "action": (
            "Pengkajian sudah mencakup semua dimensi SP1. Pada percobaan berikutnya, coba variasi "
            "kondisi awal lain dan sesuaikan tempo latihan dengan kesiapan Ardi."
        ),
        "targets_criterion": "practice",
    }


def _suggestion(practice_status, missing, history, spec):
    if practice_status == "willing_not_practiced":
        return {
            "action": "Pada percobaan berikutnya, setelah Ardi bilang ia mau coba, minta ia mengucapkan: pergi, saya tidak mau dengar, lalu tanyakan bagaimana rasanya.",
            "targets_criterion": "practice",
        }
    if practice_status == "declined":
        return {
            "action": "Keterampilan menghardik belum bisa dievaluasi karena Ardi belum siap. Pada percobaan berikutnya, kaji perasaan dulu, jelaskan langkahnya pelan-pelan, lalu tawarkan latihan tanpa memaksa.",
            "targets_criterion": "willingness",
        }
    if practice_status == "not_offered":
        return {
            "action": "Setelah mengkaji isi suara, tawarkan latihan menghardik secara eksplisit: jelaskan kalimatnya, lalu tanya apakah Ardi mau mencoba.",
            "targets_criterion": "offer",
        }
    if practice_status == "incorrect_then_retry":
        return {
            "action": "Ardi mencoba sebelum langkahnya jelas. Jelaskan ulang: pergi, saya tidak mau dengar, lalu minta ia mengucapkannya sekali lagi.",
            "targets_criterion": "explanation",
        }
    if "evaluation" in missing:
        return {
            "action": "Setelah Ardi mengucapkan kalimat menghardik, tanyakan bagaimana rasanya dan minta ia mengulang langkahnya dengan bahasanya sendiri.",
            "targets_criterion": "evaluation",
        }
    if "explanation" in missing:
        return {
            "action": "Jelaskan menghardik dengan kalimat yang bisa diucapkan Ardi: pergi, saya tidak mau dengar.",
            "targets_criterion": "explanation",
        }
    return _assessment_suggestion(history, spec)


def evaluate_sp1_session(history, spec=None):
    history = deepcopy(history)
    explained = _explained(history)
    offered = _offered(history)
    willingness, willing_turn = _willingness(history)
    correct = _correct_attempt(history)
    incorrect = _incorrect_attempt(history)
    evaluated = _evaluated(history)
    dismissive = [turn for turn in history if turn.get("event") in {"dismissive", "mixed_apology"}]
    supportive = _first_turn(history, event="supportive") or _first_turn(
        history, user_has=("mendengarkan", "saya hormati", "pasti berat", "bagaimana perasaan")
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

    offer_status = "met" if offered else "not_offered"
    explanation_status = "met" if explained else "not_offered"
    if practice_result == "not_evaluable":
        evaluation_status = "not_evaluable"
    elif evaluated and practice_result in {"met", "incorrect"}:
        evaluation_status = "met"
    else:
        evaluation_status = "not_offered"

    respects = "not_applicable"
    respect_turn = None
    if willingness == "declined":
        respects, respect_turn = _refusal_followup(history)

    communication = {
        "non_judgemental": _criterion(
            "not_met" if dismissive and not supportive else "met",
            [_quote(dismissive[0], "user")] if dismissive else ([_quote(supportive, "user")] if supportive else []),
        ),
        "empathy": _criterion(
            "met" if supportive else "not_offered",
            [_quote(supportive, "user")] if supportive else [],
        ),
        "respects_refusal": _criterion(
            respects,
            [_quote(respect_turn, "user")] if respect_turn else [],
        ),
    }
    sp_execution = {
        "explanation": _criterion(explanation_status, [_quote(explained, "user")] if explained else []),
        "offer": _criterion(offer_status, [_quote(offered, "user")] if offered else []),
        "willingness": _criterion(willingness, [_quote(willing_turn, "patient")] if willing_turn else []),
        "practice": _criterion(
            practice_result,
            [_quote(correct or incorrect, "patient")] if (correct or incorrect) else [],
        ),
        "evaluation": _criterion(evaluation_status, [_quote(evaluated, "user")] if evaluated else []),
    }

    missing = [name for name, item in sp_execution.items() if item["status"] in {"not_offered", "not_practiced", "incorrect"}]
    suggestion = _suggestion(practice_status, missing, history, spec)
    if practice_status == "declined":
        summary = "Komunikasi yang menghormati penolakan mendapat kredit. Keterampilan menghardik belum bisa dievaluasi."
    elif practice_status == "practiced":
        summary = "Ardi sudah mencoba menghardik secara verbal. Debrief ini tidak menyatakan suara hilang atau keterampilan fisik dikuasai."
    elif practice_status == "willing_not_practiced":
        summary = "Ardi bersedia, tetapi percobaan verbal belum terlihat di transkrip."
    elif practice_status == "not_offered":
        summary = "Latihan menghardik belum ditawarkan pada sesi ini."
    else:
        summary = "Percobaan menghardik belum lengkap menurut bukti transkrip."

    return {
        "communication": communication,
        "sp_execution": sp_execution,
        "practice_status": practice_status,
        "next_attempt_suggestion": suggestion,
        "summary": summary,
        "evaluator_version": "sp1_debrief_v1_pending_lecturer_review",
    }
