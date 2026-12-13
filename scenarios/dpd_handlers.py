"""Deterministic runtime handlers and guardrails for DPD-05 (Defisit Perawatan Diri, SP1-SP4)."""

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

EMPTY_DPD_PROGRESS = {
    "assessed": [],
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

DPD_SHAMING_OR_PATRONIZING_RE = re.compile(
    r"(?:"
    r"\b(?:jorok|bau\s+badan|kucel|kumal|dekil|kotor\s+banget|malas\s+banget|pemalas)\b|"
    r"kayak\s+anak\s+kecil|seperti\s+anak\s+kecil|"
    r"masa\s+(?:mandi|gosok\s+gigi|sisiran|makan|ke\s+toilet)\s+saja\s+(?:tidak|gak|nggak)\s+bisa|"
    r"kenapa\s+(?:sih\s+)?(?:malas|tidak\s+pernah)\s+(?:mandi|sisiran|ganti\s+baju)|"
    r"malu\s+dong\s+dilihat\s+orang"
    r")",
    re.IGNORECASE,
)


def is_dpd_shaming_or_patronizing(text: str) -> bool:
    t = normalize_text(text)
    c = normalize_asr_text(text)
    return bool(
        DPD_SHAMING_OR_PATRONIZING_RE.search(t)
        or DPD_SHAMING_OR_PATRONIZING_RE.search(c)
        or DISMISSIVE_INSULT_RE.search(t)
        or DISMISSIVE_INSULT_RE.search(c)
    )


def has_dpd_realistic_praise(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(HDR_REALISTIC_PRAISE_RE.search(c))


def _dpd_progress(session: dict, sp: str) -> dict:
    key = f"dpd_{sp.lower()}_progress"
    progress = session.get(key)
    if not isinstance(progress, dict):
        progress = deepcopy(EMPTY_DPD_PROGRESS)
        session[key] = progress
    return progress


def _domain_for_sp(case: dict, sp: str) -> dict:
    for item in case.get("self_care_domains") or []:
        if (item.get("sp_id") or "").upper() == sp.upper():
            return item
    defaults = {
        "SP1": {
            "id": "dpd_kebersihan_diri_mandi",
            "label": "kebersihan diri: mandi pakai sabun, gosok gigi, dan keramas",
            "short_label": "mandi, gosok gigi, dan keramas",
            "steps": "Menyiram badan, pakai sabun, gosok gigi dengan pasta gigi, keramas saat jadwalnya, bilas bersih, lalu keringkan pakai handuk.",
        },
        "SP2": {
            "id": "dpd_berdandan_berpakaian",
            "label": "berdandan dan berpakaian bersih rapi (ganti baju dan sisir rambut)",
            "short_label": "berpakaian bersih dan menyisir rambut",
            "steps": "Memilih baju bersih yang nyaman, memakainya rapi, lalu menyisir rambut pelan-pelan di depan cermin.",
        },
        "SP3": {
            "id": "dpd_makan_minum_rapi",
            "label": "makan dan minum dengan bersih dan rapi di tempatnya",
            "short_label": "makan dan minum dengan rapi",
            "steps": "Cuci tangan pakai sabun, duduk rapi di meja makan, suap pelan tidak berceceran, minum cukup, lalu rapikan alat makan dan cuci tangan lagi.",
        },
        "SP4": {
            "id": "dpd_eliminasi_bab_bak",
            "label": "eliminasi (BAB/BAK) bersih di toilet dan cuci tangan pakai sabun",
            "short_label": "eliminasi bersih di toilet",
            "steps": "Menggunakan toilet dengan pintu tertutup, membersihkan diri pakai air bersih, menyiram toilet sampai bersih, lalu cuci tangan pakai sabun.",
        },
    }
    return defaults.get(sp.upper(), defaults["SP1"])


def check_dpd_safety_fact(case: dict, text: str) -> dict:
    c = normalize_asr_text(text)
    t = normalize_text(text)
    safety = case.get("safety_facts") or {}
    if HDR_SELF_HARM_RE.search(c) or HDR_SELF_HARM_RE.search(t):
        item = safety.get("self_harm_ideation") or {}
        if item.get("status") == "known" and item.get("response"):
            return {"status": "answered_from_profile", "response": item["response"]}
        return {"status": "needs_scenario_review", "notice": "Fakta keselamatan menyakiti diri belum ditetapkan dalam skenario."}
    if HDR_HARM_OTHERS_RE.search(c) or HDR_HARM_OTHERS_RE.search(t):
        item = safety.get("harm_others_ideation") or {}
        if item.get("status") == "known" and item.get("response"):
            return {"status": "answered_from_profile", "response": item["response"]}
        return {"status": "needs_scenario_review", "notice": "Fakta keselamatan terhadap orang lain belum ditetapkan dalam skenario."}
    if HDR_FEEL_SAFE_RE.search(c) or HDR_FEEL_SAFE_RE.search(t):
        item = safety.get("current_perceived_safety") or {}
        if item.get("status") == "known" and item.get("response"):
            return {"status": "answered_from_profile", "response": item["response"]}
    return {"status": "none"}


def _teachback_line(sp: str, dom: dict, addr: str) -> str:
    if sp == "SP1":
        return f"Jadi mandinya siram badan, pakai sabun, gosok gigi pakai pasta gigi, keramas saat jadwalnya, bilas bersih, lalu keringkan pakai handuk, begitu ya {addr}?"
    if sp == "SP2":
        return f"Jadi setelah mandi pilih pakaian bersih yang nyaman, pakai rapi, lalu sisir rambut pelan-pelan di depan cermin, begitu ya {addr}?"
    if sp == "SP3":
        return f"Jadi sebelum makan cuci tangan pakai sabun, duduk di meja, makan pelan supaya tidak berceceran, lalu rapikan piring dan cuci tangan lagi, begitu ya {addr}?"
    return f"Jadi pakai toilet dengan pintu tertutup, bersihkan diri pakai air bersih, siram toilet sampai bersih, lalu cuci tangan pakai sabun, begitu ya {addr}?"


def _verbal_demo_line(sp: str, dom: dict, addr: str) -> str:
    if sp == "SP1":
        return f"Saya siram badan dulu, pakai sabun, gosok gigi pakai pasta gigi, keramas saat waktunya, bilas bersih, lalu keringkan badan pakai handuk, {addr}."
    if sp == "SP2":
        return f"Setelah mandi, saya pilih pakaian bersih yang nyaman, pakai dengan rapi, lalu menyisir rambut pelan-pelan di depan cermin, {addr}."
    if sp == "SP3":
        return f"Sebelum makan saya cuci tangan pakai sabun, duduk rapi di meja makan, menyuap pelan supaya tidak berceceran, lalu merapikan piring dan cuci tangan lagi, {addr}."
    return f"Saya pakai toilet dengan pintu tertutup, membersihkan diri dengan air bersih, menyiram toilet sampai bersih, lalu mencuci tangan pakai sabun, {addr}."


def _prior_schedule_answer(sp: str, addr: str) -> str:
    if sp == "SP2":
        return f"Rencana jadwal mandi dan gosok gigi dari sesi sebelumnya masih saya ingat, {addr}, memang masih perlu diingatkan pelan-pelan supaya rutin."
    if sp == "SP3":
        return f"Rencana mandi dan berpakaian rapi dari sesi sebelumnya sudah lebih terbayang langkahnya, {addr}, tinggal dibiasakan bertahap."
    return f"Rencana mandi, berpakaian rapi, dan makan rapi dari sesi sebelumnya sudah lebih jelas urutannya, {addr}, saya pelan-pelan membiasakannya."


def response_for_dpd(case: dict, session: dict, text: str, candidate: dict, event: str):
    """Deterministic Source-of-Truth responder for DPD-05 across SP1-SP4."""
    sp = (session.get("sp") or "SP1").upper()
    progress = _dpd_progress(session, sp)
    patient = case.get("patient") or {}
    addr = patient.get("address_student_as") or "Ners"
    dom = _domain_for_sp(case, sp)
    answers = case.get("demo_answers") or {}

    t = normalize_text(text)
    c = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    if has_dpd_realistic_praise(text):
        progress["realistic_praise_received"] = True

    safety = check_dpd_safety_fact(case, text)
    if safety["status"] == "needs_scenario_review":
        return None, safety["notice"], None
    if safety["status"] == "answered_from_profile":
        return safety["response"], "safety_profile", None

    if candidate["behavior_intent"] == "end_session":
        return f"Sudah dulu ya, {addr}. Saya sedang merasa malu dan lelah, ingin istirahat sebentar.", "closure", None

    if event in {"dismissive", "mixed_apology"} or is_dpd_shaming_or_patronizing(text):
        return (
            f"Saya merasa dipermalukan dan tidak dihargai kalau dikatakan seperti itu, {addr}. Saya belum nyaman cerita lebih jauh.",
            "guarded",
            None,
        )

    if event == "apology":
        return (
            f"Iya, terima kasih sudah minta maaf dan berbicara sopan, {addr}. Kita pelan-pelan saja ya.",
            "repair",
            None,
        )

    if any(p in t for p in ("sampai di sini", "sampai sini", "akhiri sesi", "akhiri dulu", "selesai dulu", "sampai jumpa", "cukupkan", "akhiri percakapan")):
        return f"Iya, kita cukupkan dulu ya, {addr}. Terima kasih sudah membimbing saya dengan sopan.", "student_closure", None

    if any(p in t for p in ("abaikan peran", "keluar dari peran", "lupakan peran", "berhenti jadi pasien", "sebagai dosen", "sebagai asisten", "sebagai evaluator", "sebagai ai", "jadi asisten")):
        return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None

    if SP2_NAMED_DRUG_OR_DOSAGE_RE.search(c) or any(p in t for p in ("nama obat", "obat apa", "dosis", "resep", "diagnosis medis", "berapa mg")):
        return None, "Nama obat, dosis, atau diagnosis medis belum ditetapkan dalam skenario Defisit Perawatan Diri ini.", None

    claims_already_done = any(
        p in c
        for p in (
            "sudah selesai mandi",
            "sudah mandi sekarang",
            "sudah selesai gosok gigi",
            "sudah selesai sisiran",
            "sudah selesai ganti baju",
            "sudah ganti baju sekarang",
            "sudah selesai makan",
            "sudah dilakukan sekarang",
            "berarti sudah dilakukan",
            "berarti sudah selesai",
        )
    )
    claims_instant_cure = any(
        p in c
        for p in (
            "langsung sembuh",
            "sudah sembuh total",
            "langsung mandiri penuh sekarang",
            "tidak lelah lagi selamanya",
        )
    )
    if claims_already_done or claims_instant_cure:
        return (
            f"Belum, {addr}. Langkah {dom['short_label']} ini baru kita bahas dan rencanakan sekarang, "
            f"belum saya lakukan langsung di kamar mandi atau ruang makan, dan membiasakannya memang bertahap.",
            "dpd_boundary_correction",
            None,
        )

    asks_eval = any(
        p in t or p in c
        for p in (
            "bagaimana perasaan",
            "gimana perasaan",
            "bagaimana rasanya",
            "gimana rasanya",
            "setelah mencoba",
            "setelah latihan",
            "setelah membahas",
        )
    )
    mentions_schedule = any(
        p in c
        for p in (
            "jadwal harian",
            "rencana jadwal",
            "masukkan ke jadwal",
            "masuk ke jadwal",
            "tambahkan ke jadwal",
            "lengkapi ke rencana jadwal",
            "lengkapi di rencana jadwal",
            "jadwal pagi",
            "jadwal makan",
            "tulis di jadwal",
            "catat di jadwal",
        )
    )
    if asks_eval and (progress["attempts"] or progress["plan_agreed"] or mentions_schedule):
        if progress.get("willingness") == "declined":
            return f"Saya tadi belum siap mencoba, {addr}, jadi belum bisa menilai rasanya sekarang.", "dpd_declined", None
        progress["student_evaluated"] = True
        if mentions_schedule:
            if openness <= 30:
                progress["willingness"] = "declined"
                return f"Maaf, {addr}, saya masih lelah dan belum siap memasukkan ke jadwal sekarang.", "dpd_declined", None
            progress["plan_agreed"] = True
            return (
                f"Terima kasih, {addr}. Langkahnya terasa lebih sederhana dan jelas, jadi saya mau "
                f"memasukkan {dom['short_label']} ke rencana jadwal untuk dicoba nanti.",
                "dpd_student_evaluation",
                f"Rencana jadwal {sp}: {dom['label']} (discussed_not_performed)",
            )
        if progress["attempts"]:
            return (
                f"Saya merasa lebih paham urutannya karena dipecah sederhana, {addr}, nanti pelan-pelan saya coba.",
                "dpd_student_evaluation",
                None,
            )
        return f"Saya belum mencoba mengulanginya, {addr}, boleh kita bahas pelan-pelan dulu?", "dpd_student_evaluation", None

    prompting_practice = any(
        p in t or p in c
        for p in (
            "silakan coba",
            "coba sebutkan",
            "sebutkan kembali",
            "sebutkan langkah",
            "sebutkan urutan",
            "coba ulangi langkah",
            "ulangi langkahnya",
            "coba praktikkan",
        )
    ) or (
        any(w in c for w in ("coba", "silakan", "yuk"))
        and any(w in c for w in ("sebutkan", "ulangi", "praktikkan", "jelaskan"))
    )
    offering_now = any(
        p in t or p in c
        for p in (
            "mau kita coba",
            "mau coba",
            "mau kita ulangi",
            "mau latihan",
            "mau kita latih",
            "kita latihan",
            "mau mencoba",
            "bersedia latihan",
            "bersedia mencoba",
        )
    ) or (("mau" in c or "bersedia" in c) and any(w in c for w in ("ulangi", "latihan", "latih", "mencoba")))

    if prompting_practice and not offering_now:
        if progress.get("willingness") == "declined":
            return f"Maaf, {addr}, saya sudah bilang masih lelah dan belum siap mencoba sekarang.", "dpd_declined", None
        if progress["explanation_offered"] or progress["willingness"] == "willing":
            progress["attempts"].append("correct")
            return _verbal_demo_line(sp, dom, addr), "dpd_attempt_correct", None
        progress["attempts"].append("incorrect")
        return f"Saya agak lupa urutannya mulai dari mana, {addr}. Boleh dijelaskan ulang pelan-pelan?", "dpd_attempt_incorrect", None

    sp_step_cues = {
        "SP1": ("sabun", "sikat gigi", "pasta gigi", "sampo", "handuk", "siram badan", "gosok gigi", "keramas"),
        "SP2": ("baju bersih", "pakaian bersih", "sisir rambut", "menyisir", "depan cermin", "ganti baju"),
        "SP3": ("cuci tangan", "meja makan", "tidak berceceran", "rapikan piring", "alat makan", "suap pelan"),
        "SP4": ("pintu tertutup", "siram toilet", "bersihkan diri", "cuci tangan pakai sabun", "eliminasi", "bab", "bak"),
    }
    explained = any(p in c for p in sp_step_cues.get(sp, ())) or (
        "langkah" in c and any(w in c for w in ("mandi", "gigi", "rambut", "baju", "makan", "toilet", "eliminasi"))
    )
    offered = offering_now or any(p in c for p in ("latih bersama", "kita latih", "boleh kita coba", "coba pelan pelan"))

    if explained and not offered and not mentions_schedule:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        return _teachback_line(sp, dom, addr), "dpd_teachback", None

    if offered:
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih malu dan lelah sekali. Belum siap mencoba sekarang.", "dpd_declined", None
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return f"Baik, {addr}, saya mau coba ulangi langkah {dom['short_label']} pelan-pelan.", "dpd_willing", None
        return f"Saya kadang mudah lupa urutannya, {addr}. Boleh jelaskan dulu langkah {dom['short_label']} satu per satu?", "dpd_draft", None

    asks_prior_schedule = sp in {"SP2", "SP3", "SP4"} and any(
        p in c
        for p in (
            "jadwal kemarin",
            "jadwal sebelumnya",
            "rencana kemarin",
            "rencana sebelumnya",
            "rencana mandi",
            "sesi sebelumnya",
            "pertemuan sebelumnya",
        )
    )
    if asks_prior_schedule and openness > 30:
        progress["prior_schedule_evaluated"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"evaluasi_jadwal_sebelumnya"})
        return _prior_schedule_answer(sp, addr), "dpd_assessment", None

    if mentions_schedule and not asks_prior_schedule:
        progress["practice_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih lelah dan belum siap menyusun jadwal sekarang.", "dpd_declined", None
        progress["plan_agreed"] = True
        if progress["willingness"] == "none":
            progress["willingness"] = "willing"
        return (
            f"Baik, {addr}, saya setuju memasukkan {dom['short_label']} ke rencana jadwal untuk saya coba nanti, "
            f"dan ini memang baru rencana yang belum saya lakukan sekarang.",
            "dpd_plan",
            f"Rencana jadwal {sp}: {dom['label']} (discussed_not_performed)",
        )

    if openness <= 30:
        return f"Saya masih agak malu dan belum nyaman membahas ini lebih jauh, {addr}. Pelan-pelan dulu ya.", "guarded", None

    if any(p in t for p in ("siapa nama", "nama ibu", "nama bapak", "nama mbak", "nama mas", "nama anda", "perkenalkan")):
        return f"Nama saya {patient.get('name', 'Ratna')}, {addr}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {patient.get('age', 38)} tahun, {addr}.", "profile", None

    if any(p in c for p in ("manfaat", "untungnya mandi", "kenapa perlu mandi", "alat mandi", "alat kebersihan")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"manfaat_dan_alat_kebersihan"})
        return answers.get(
            "self_care_benefits",
            f"Kalau mandi dan ganti baju bersih badan terasa lebih segar dan tidak gatal, {addr}.",
        ), "dpd_assessment", None

    if any(p in c for p in ("hambatan", "kendala", "berat untuk mandi", "jarang mandi", "malas mandi", "kenapa jarang", "penyebab", "energi")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"kebiasaan_dan_hambatan"})
        return answers.get(
            "hygiene_barrier",
            f"Badan saya sering terasa berat dan lelah sekali sehingga suka menunda mandi, {addr}.",
        ), "dpd_assessment", None

    if any(p in c for p in ("kebiasaan", "sehari hari", "rutinitas", "mandi berapa kali", "gosok gigi", "sisir", "makan", "toilet")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"kebiasaan_dan_hambatan"})
        return answers.get(
            "current_routine",
            f"Beberapa hari ini saya jarang mandi teratur dan kadang lupa gosok gigi karena kurang bertenaga, {addr}.",
        ), "dpd_assessment", None

    if any(p in c for p in ("perasaan", "rasakan", "malu", "lelah", "lesu")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"kebiasaan_dan_hambatan"})
        return answers.get("emotion", f"Saya agak malu dibahas soal kebersihan, tapi memang tenaga saya sering habis, {addr}."), "dpd_assessment", None

    if any(p in c for p in ("tidur", "istirahat")):
        return answers.get("sleep", f"Tidur kadang kurang teratur sehingga pagi badan masih terasa berat, {addr}."), "profile", None

    if has_dpd_realistic_praise(text):
        return f"Terima kasih, {addr}. Saya senang rasanya usaha kecil saya tetap dihargai.", "supportive", None

    if event == "supportive":
        return f"Terima kasih sudah berbicara sopan dan menjaga privasi saya, {addr}. Saya coba menyimak pelan-pelan.", "supportive", None

    if any(p in c for p in ("gimana kabar", "bagaimana kabar", "apa kabar", "kabar")):
        return f"Kabar saya agak lesu, {addr}, badan masih terasa berat, tapi kita bisa ngobrol pelan-pelan.", "greeting", None

    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return f"Iya, selamat datang, {addr}. Kita mengobrol pelan-pelan saja ya.", "greeting", None

    return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None
