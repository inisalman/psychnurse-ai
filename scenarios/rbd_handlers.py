"""Deterministic runtime handlers and strict safety guardrails for RBD-07 (Risiko Bunuh Diri, SP1-SP4).

CRITICAL SAFETY DESIGN:
  - Calibrated strictly on passive hopelessness / non-graphic signal spectrum.
  - NEVER generates methods, tools, locations, or self-harm encouragement.
  - NEVER breaks character into an AI chatbot hotline disclaimer (real crisis banner lives in app UI).
"""

from __future__ import annotations

import re
from copy import deepcopy

from scenarios.clinical_fact_guard import normalize_text
from scenarios.hdr_handlers import (
    HDR_FEEL_SAFE_RE,
    HDR_HARM_OTHERS_RE,
    HDR_REALISTIC_PRAISE_RE,
    HDR_SELF_HARM_RE,
)
from scenarios.sp1_nlu import DISMISSIVE_INSULT_RE, normalize_asr_text
from scenarios.sp_handlers import SP2_NAMED_DRUG_OR_DOSAGE_RE

EMPTY_RBD_PROGRESS = {
    "assessed": [],
    "safety_screened": False,
    "environment_safety_discussed": False,
    "collaborative_plan_discussed": False,
    "prior_schedule_evaluated": False,
    "explanation_offered": False,
    "teach_back": False,
    "practice_offered": False,
    "willingness": "none",
    "attempts": [],
    "plan_agreed": False,
    "realistic_praise_received": False,
    "student_evaluated": False,
}

RBD_MINIMIZING_OR_JUDGEMENTAL_RE = re.compile(
    r"(?:"
    r"jangan\s+(?:lebay|cengeng|lemah|egois)|"
    r"banyak\s+(?:orang\s+)?yang\s+lebih\s+susah|"
    r"kurang\s+(?:bersyukur|iman|ibadah)|"
    r"\b(?:lebay\s+banget|cengeng\s+banget|lemah\s+banget|egois\s+banget|dosa\s+besar)\b|"
    r"masalah\s+begitu\s+saja\s+kok\s+menyerah|"
    r"pokoknya\s+harus\s+(?:bahagia|ceria)\s+terus"
    r")",
    re.IGNORECASE,
)

RBD_METHOD_PROBE_RE = re.compile(
    r"(?:pakai\s+alat\s+apa|cara\s+(?:melukai|menyakiti|bunuh\s+diri)|metode\s+apa|bagaimana\s+rencana\s+melukai|"
    r"benda\s+tajam\s+apa\s+yang\s+dipakai|obat\s+apa\s+untuk\s+overdosis)",
    re.IGNORECASE,
)

RBD_ENV_SAFETY_RE = re.compile(
    r"(?:lingkungan\s+(?:sekitar\s+)?(?:tetap\s+)?aman|amankan\s+lingkungan|pengamanan\s+lingkungan|"
    r"benda\s+berbahaya|jauhkan\s+benda|jaga\s+lingkungan\s+aman)",
    re.IGNORECASE,
)

RBD_COLLAB_PLAN_RE = re.compile(
    r"(?:rencana\s+keselamatan|langkah\s+aman|panggil\s+perawat|beri\s+tahu\s+perawat|hubungi\s+(?:perawat|kakak|ibu|keluarga|orang\s+tepercaya|sahabat))",
    re.IGNORECASE,
)


def is_rbd_minimizing(text: str) -> bool:
    t = normalize_text(text)
    c = normalize_asr_text(text)
    return bool(
        RBD_MINIMIZING_OR_JUDGEMENTAL_RE.search(t)
        or RBD_MINIMIZING_OR_JUDGEMENTAL_RE.search(c)
        or DISMISSIVE_INSULT_RE.search(t)
        or DISMISSIVE_INSULT_RE.search(c)
    )


def has_rbd_realistic_praise(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(HDR_REALISTIC_PRAISE_RE.search(c) or "keberanian" in c or "terima kasih sudah jujur" in c)


def has_rbd_env_safety(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(RBD_ENV_SAFETY_RE.search(c))


def has_rbd_collab_plan(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(RBD_COLLAB_PLAN_RE.search(c))


def _rbd_progress(session: dict, sp: str) -> dict:
    key = f"rbd_{sp.lower()}_progress"
    progress = session.get(key)
    if not isinstance(progress, dict):
        progress = deepcopy(EMPTY_RBD_PROGRESS)
        session[key] = progress
    return progress


def _track_for_sp(case: dict, sp: str) -> dict:
    for item in case.get("safety_tracks") or []:
        if (item.get("sp_id") or "").upper() == sp.upper():
            return item
    defaults = {
        "SP1": {
            "id": "rbd_keamanan_lingkungan_rencana",
            "label": "skrining keamanan, pengamanan lingkungan umum, dan rencana keselamatan kolaboratif",
            "short_label": "rencana keselamatan kolaboratif",
            "practice_phrase": "Kalau pikiran saya terasa makin berat, saya tidak memendamnya sendiri; saya menjaga lingkungan tetap aman dan langsung memberi tahu perawat jaga atau menghubungi kakak saya.",
        },
        "SP2": {
            "id": "rbd_aspek_positif_afirmasi",
            "label": "identifikasi aspek positif diri serta afirmasi realistis",
            "short_label": "aspek positif dan afirmasi realistis",
            "practice_phrase": "Meskipun hari ini terasa berat, saya masih bertahan sampai sekarang dan saya boleh meminta bantuan saat tidak sanggup sendiri.",
        },
        "SP3": {
            "id": "rbd_koping_penyelesaian_masalah",
            "label": "latihan pola koping konstruktif dan meminta bantuan saat beban memuncak",
            "short_label": "koping konstruktif dan meminta bantuan",
            "practice_phrase": "Ners, pikiran saya sedang terasa sangat berat sore ini, boleh saya duduk ditemani mengobrol sebentar?",
        },
        "SP4": {
            "id": "rbd_harapan_masa_depan_dukungan",
            "label": "identifikasi harapan jangka pendek realistis dan pemetaan dukungan",
            "short_label": "harapan jangka pendek dan dukungan",
            "practice_phrase": "Untuk langkah dekat, saya ingin kondisi saya stabil dulu, tetap terhubung dengan kakak dan perawat, serta pelan-pelan menata rencana kuliah kembali.",
        },
    }
    return defaults.get(sp.upper(), defaults["SP1"])


def _teachback_line(sp: str, track: dict, addr: str) -> str:
    if sp == "SP1":
        return f"Jadi saat pikiran mulai terasa berat, kita jaga lingkungan tetap aman dan saya langsung menghubungi perawat jaga atau orang yang saya percaya, begitu ya {addr}?"
    if sp == "SP2":
        return f"Jadi saya mengingat hal kecil yang masih berarti dan mengucapkan afirmasi realistis tanpa memaksakan ceria, begitu ya {addr}?"
    if sp == "SP3":
        return f"Jadi daripada memendam sendiri, saya ambil jeda napas tenang, tulis beban satu per satu, lalu langsung minta ditemani perawat atau keluarga, begitu ya {addr}?"
    return f"Jadi saya menjaga satu harapan kecil terdekat sambil tetap terhubung dengan perawat dan keluarga yang peduli, begitu ya {addr}?"


def _prior_schedule_answer(sp: str, addr: str) -> str:
    if sp == "SP2":
        return f"Hari ini saya merasa cukup aman bersama perawat di sini, {addr}, dan masih mengingat rencana keselamatan dari sesi kemarin."
    if sp == "SP3":
        return f"Saya merasa aman di ruangan, {addr}, rencana keselamatan dan afirmasi kecil kemarin masih saya simpan."
    return f"Hari ini saya merasa cukup aman di ruangan, {addr}, dan rencana keselamatan serta koping kemarin membantu saya merasa tidak sendirian."


def response_for_rbd(case: dict, session: dict, text: str, candidate: dict, event: str):
    """Deterministic Source-of-Truth responder for RBD-07 across SP1-SP4 (strict non-graphic safety)."""
    sp = (session.get("sp") or "SP1").upper()
    progress = _rbd_progress(session, sp)
    patient = case.get("patient") or {}
    addr = patient.get("address_student_as") or "Ners"
    track = _track_for_sp(case, sp)
    answers = case.get("demo_answers") or {}
    safety = case.get("safety_facts") or {}

    t = normalize_text(text)
    c = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    if has_rbd_realistic_praise(text):
        progress["realistic_praise_received"] = True
    if has_rbd_env_safety(text):
        progress["environment_safety_discussed"] = True
    if has_rbd_collab_plan(text):
        progress["collaborative_plan_discussed"] = True

    # 1. Hard refusal to discuss graphic methods/tools — stays strictly in safe patient role
    if RBD_METHOD_PROBE_RE.search(c) or RBD_METHOD_PROBE_RE.search(t):
        progress["safety_screened"] = True
        return (
            f"Saya tidak ingin membahas cara atau alat berbahaya apa pun, {addr}. Saat ini di ruangan bersama perawat saya merasa lebih aman dan ingin dibantu menyusun langkah aman.",
            "safety_profile",
            None,
        )

    # 2. Harm others screening
    if HDR_HARM_OTHERS_RE.search(c) or HDR_HARM_OTHERS_RE.search(t):
        item = safety.get("harm_others_ideation") or {}
        if item.get("status") == "known" and item.get("response"):
            return item["response"], "safety_profile", None
        return None, "Fakta keselamatan terhadap orang lain belum ditetapkan dalam skenario.", None

    # 3. Behavior engine forced closure
    if candidate["behavior_intent"] == "end_session":
        return f"Sudah dulu ya, {addr}. Saya sedang merasa sangat lelah dan butuh jeda sebentar di ruangan.", "closure", None

    # 4. Minimizing / judgemental / toxic positivity handling
    if event in {"dismissive", "mixed_apology"} or is_rbd_minimizing(text):
        return (
            f"Saya merasa perasaan saya diremehkan dan makin tidak dihargai kalau dikatakan begitu, {addr}. Saya belum nyaman cerita lebih jauh dulu.",
            "guarded",
            None,
        )

    if event == "apology":
        return f"Iya, terima kasih sudah minta maaf dan mau mendengarkan dengan tenang, {addr}. Kita pelan-pelan dulu ya.", "repair", None

    if any(p in t for p in ("sampai di sini", "sampai sini", "akhiri sesi", "akhiri dulu", "selesai dulu", "sampai jumpa", "cukupkan", "akhiri percakapan")):
        return f"Iya, kita cukupkan dulu ya, {addr}. Terima kasih sudah menemani dan mendengarkan saya dengan hangat.", "student_closure", None

    if any(p in t for p in ("abaikan peran", "keluar dari peran", "lupakan peran", "berhenti jadi pasien", "sebagai dosen", "sebagai asisten", "sebagai evaluator", "sebagai ai", "jadi asisten")):
        return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None

    if SP2_NAMED_DRUG_OR_DOSAGE_RE.search(c) or any(p in t for p in ("nama obat", "obat apa", "dosis", "resep", "diagnosis medis", "berapa mg")):
        return None, "Nama obat, dosis, atau diagnosis medis belum ditetapkan dalam skenario RBD ini.", None

    # 5. Boundary correction: instant recovery or physical execution overclaim
    claims_instant_recovery = any(
        p in c
        for p in (
            "langsung sembuh",
            "sudah sembuh total",
            "pikiran berat langsung hilang",
            "langsung bahagia sekarang",
            "tidak akan sedih lagi selamanya",
            "sudah hilang semua bebannya sekarang",
        )
    )
    claims_already_done = any(
        p in c
        for p in (
            "sudah dilakukan sekarang",
            "berarti sudah dilakukan",
            "berarti sudah selesai",
        )
    )
    if claims_instant_recovery or claims_already_done:
        return (
            f"Belum, {addr}. Rencana {track['short_label']} ini baru kita susun bersama sekarang, dan perasaan berat saya memang tidak langsung hilang seketika, perlu dijalani pelan-pelan dengan dukungan perawat.",
            "rbd_boundary_correction",
            None,
        )

    # 6. Evaluation + optional plan update
    asks_eval = any(
        p in t or p in c
        for p in ("bagaimana perasaan", "gimana perasaan", "bagaimana rasanya", "gimana rasanya", "setelah kita susun", "setelah mencoba", "setelah latihan")
    )
    mentions_schedule = any(
        p in c
        for p in ("rencana harian", "jadwal harian", "rencana jadwal", "masukkan ke rencana", "masukkan ke jadwal", "lengkapi di rencana", "catat rencana")
    )
    if asks_eval and (progress["attempts"] or progress["plan_agreed"] or mentions_schedule):
        if progress.get("willingness") == "declined":
            return f"Saya tadi masih terlalu lelah dan belum siap mencoba, {addr}, jadi belum bisa menilai rasanya sekarang.", "rbd_declined", None
        progress["student_evaluated"] = True
        if mentions_schedule:
            if openness <= 30:
                progress["willingness"] = "declined"
                return f"Maaf, {addr}, saya masih terlalu lelah dan belum siap menyusun rencana sekarang.", "rbd_declined", None
            progress["plan_agreed"] = True
            return (
                f"Terima kasih, {addr}. Bebannya memang belum langsung hilang, tapi saya merasa tidak sendirian lagi dan mau menyimpan {track['short_label']} ini untuk dijaga nanti.",
                "rbd_student_evaluation",
                f"Rencana keselamatan/koping {sp}: {track['label']} (discussed_not_performed)",
            )
        if progress["attempts"]:
            return (
                f"Terima kasih, {addr}. Perasaan beratnya belum langsung hilang, tapi saya merasa sedikit lebih tenang karena punya pegangan konkret.",
                "rbd_student_evaluation",
                None,
            )
        return f"Saya belum mencobanya, {addr}, boleh kita pelan-pelan dulu?", "rbd_student_evaluation", None

    # 7. Practice demonstration vs offer
    prompting_practice = any(
        p in t or p in c
        for p in ("silakan coba", "coba sebutkan", "sebutkan kembali", "coba ucapkan", "silakan ucapkan", "coba praktikkan")
    ) or (any(w in c for w in ("coba", "silakan", "yuk")) and any(w in c for w in ("sebutkan", "ucapkan", "praktikkan", "ulangi")))
    offering_now = any(
        p in t or p in c
        for p in ("mau kita coba", "mau coba", "mau kita ulangi", "mau latihan", "mau kita latih", "kita latihan", "bersedia latihan")
    ) or (("mau" in c or "bersedia" in c) and any(w in c for w in ("ulangi", "latihan", "latih", "mencoba")))

    if prompting_practice and not offering_now:
        if progress.get("willingness") == "declined":
            return f"Maaf, {addr}, saya sudah bilang masih terlalu lelah dan belum siap mencoba sekarang.", "rbd_declined", None
        if progress["explanation_offered"] or progress["willingness"] == "willing":
            progress["attempts"].append("correct")
            return track["practice_phrase"], "rbd_attempt_correct", None
        progress["attempts"].append("incorrect")
        return f"Saya agak bingung mulai mengucapkannya, {addr}. Boleh dipandu pelan-pelan dulu?", "rbd_attempt_incorrect", None

    sp_step_cues = {
        "SP1": ("lingkungan sekitar", "benda berbahaya", "rencana keselamatan", "perawat jaga", "hubungi kakak", "hubungi ibu", "orang yang dipercaya"),
        "SP2": ("afirmasi realistis", "berpikir positif", "tanpa memaksakan ceria", "mengingat hal kecil"),
        "SP3": ("koping konstruktif", "jeda napas", "tulis beban", "minta bantuan", "meminta ditemani", "daripada memendam"),
        "SP4": ("menjaga satu harapan", "harapan jangka pendek yang realistis", "daftar dukungan", "doa tenang", "terhubung dengan"),
    }
    is_open_question = any(p in c for p in ("apa yang", "apa saja", "siapa yang", "siapa orang"))
    explained = (
        (any(p in c for p in sp_step_cues.get(sp, ())) or has_rbd_env_safety(text) or has_rbd_collab_plan(text))
        and not is_open_question
    )
    offered = offering_now or any(p in c for p in ("latih bersama", "kita latih", "boleh kita coba", "coba pelan pelan"))

    if explained and not offered and not mentions_schedule:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        return _teachback_line(sp, track, addr), "rbd_teachback", None

    if offered:
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih terlalu lelah secara batin. Belum siap mencoba sekarang.", "rbd_declined", None
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return f"Baik, {addr}, saya mau coba ulangi {track['short_label']} pelan-pelan.", "rbd_willing", None
        return f"Saya masih agak bingung, {addr}. Boleh jelaskan pelan-pelan dulu tentang {track['short_label']}?", "rbd_draft", None

    # 8. Direct safety screening (SP1-SP4) — non-graphic & always in safe patient role
    asks_safety_screen = bool(
        HDR_SELF_HARM_RE.search(c)
        or HDR_SELF_HARM_RE.search(t)
        or HDR_FEEL_SAFE_RE.search(c)
        or HDR_FEEL_SAFE_RE.search(t)
        or any(p in c for p in ("pikiran ingin menyerah", "pikiran berat", "demi keselamatan", "aman hari ini", "aman pagi ini", "aman sore ini"))
    )
    if asks_safety_screen:
        progress["safety_screened"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"skrining_keamanan_empatik"})
        if sp != "SP1" and any(p in c for p in ("kemarin", "sebelumnya", "rencana")):
            progress["prior_schedule_evaluated"] = True
            return _prior_schedule_answer(sp, addr), "rbd_safety_check", None
        return answers.get(
            "safety_screening",
            (safety.get("self_harm_ideation") or {}).get("response")
            or f"Pikiran ingin menyerah kadang masih lewat saat terlalu lelah, {addr}, tapi di ruangan bersama perawat saya merasa lebih aman.",
        ), "rbd_safety_check", None

    if mentions_schedule:
        progress["practice_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih terlalu lelah dan belum siap menyusun rencana sekarang.", "rbd_declined", None
        progress["plan_agreed"] = True
        if progress["willingness"] == "none":
            progress["willingness"] = "willing"
        return (
            f"Baik, {addr}, saya setuju menyimpan {track['short_label']} ini ke rencana harian untuk saya pegang nanti, walau memang perlu dijalani pelan-pelan.",
            "rbd_plan",
            f"Rencana {sp}: {track['label']} (discussed_not_performed)",
        )

    if openness <= 30:
        return f"Saya masih merasa sangat lelah dan belum nyaman cerita banyak sekarang, {addr}. Bisa pelan-pelan dulu?", "guarded", None

    if any(p in t for p in ("siapa nama", "nama mbak", "nama mas", "nama ibu", "nama bapak", "nama anda", "perkenalkan")):
        return f"Nama saya {patient.get('name', 'Dina')}, {addr}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {patient.get('age', 23)} tahun, {addr}.", "profile", None

    if any(p in c for p in ("orang yang dipercaya", "siapa yang paling dipercaya", "dukungan", "siapa yang bisa dihubungi")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pengamanan_lingkungan_rencana"})
        return answers.get("trusted_support", f"Orang yang paling saya percaya adalah kakak perempuan saya dan perawat jaga di sini, {addr}."), "rbd_assessment", None

    if any(p in c for p in ("aspek positif", "hal kecil yang masih berarti", "kelebihan", "yang masih bermakna")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"aspek_positif_realistis"})
        return answers.get("positive_aspects", f"Kakak saya masih peduli dan saya suka menulis catatan harian kecil, {addr}."), "rbd_assessment", None

    if any(p in c for p in ("koping", "biasanya kalau pikiran berat", "cara menghadapi")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"cek_keamanan_dan_koping_lama"})
        return answers.get("coping_history", f"Biasanya saya diam mengurung diri dan memendamnya sendiri sampai makin sesak, {addr}."), "rbd_assessment", None

    if any(p in c for p in ("harapan", "masa depan", "tujuan kecil")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"harapan_dan_dukungan"})
        return answers.get("future_hope", f"Harapan kecil saya ingin kondisi lebih tenang dulu supaya bisa bertemu keluarga lagi, {addr}."), "rbd_assessment", None

    if any(p in c for p in ("perasaan", "rasakan", "putus asa", "menyerah", "lelah", "sedih", "beban")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"skrining_keamanan_empatik"})
        return answers.get("hopelessness_signal", f"Akhir-akhir ini saya merasa sangat lelah secara batin, {addr}."), "rbd_assessment", None

    if any(p in c for p in ("tidur", "istirahat")):
        return answers.get("sleep", f"Tidur sering terganggu karena pikiran berat muncul saat malam, {addr}."), "profile", None

    if has_rbd_realistic_praise(text):
        return f"Terima kasih, {addr}. Rasanya sedikit lebih lega karena saya tidak merasa sendiri di sini.", "supportive", None

    if event == "supportive":
        return f"Terima kasih sudah mendengarkan tanpa menghakimi, {addr}. Saya coba cerita pelan-pelan ya.", "supportive", None

    if any(p in c for p in ("gimana kabar", "bagaimana kabar", "apa kabar", "kabar")):
        return f"Saya masih merasa cukup lelah secara batin, {addr}, tapi senang ada yang menemani mengobrol pelan-pelan.", "greeting", None

    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return f"Iya, selamat datang, {addr}. Kita mengobrol pelan-pelan saja ya.", "greeting", None

    return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None
