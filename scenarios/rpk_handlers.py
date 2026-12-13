"""Deterministic runtime handlers and guardrails for RPK-06 (Risiko Perilaku Kekerasan, SP1-SP4 Varian A)."""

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

EMPTY_RPK_PROGRESS = {
    "assessed": [],
    "prior_schedule_evaluated": False,
    "safe_boundaries_stated": False,
    "explanation_offered": False,
    "teach_back": False,
    "practice_offered": False,
    "willingness": "none",
    "attempts": [],
    "plan_agreed": False,
    "realistic_praise_received": False,
    "student_evaluated": False,
}

RPK_PROVOCATIVE_OR_CONFRONTATIONAL_RE = re.compile(
    r"(?:"
    r"jangan\s+marah[- ]?marah\s+terus|"
    r"diam\s+saja\s+(?:kamu|pak|mas|mbak|bu)|"
    r"salah\s+(?:kamu|mas|mbak|bapak|ibu)\s+sendiri|"
    r"kenapa\s+(?:sih\s+)?(?:kasar|emosian|pemarah)\s+(?:banget|sekali)|"
    r"tidak\s+usah\s+(?:banyak\s+alasan|melawan)|"
    r"kurang\s+(?:iman|ibadah|sholat)\s+(?:sih|makanya)|"
    r"kalau\s+berani\s+coba\s+saja|"
    r"dasar\s+(?:pemarah|kasar|galak)"
    r")",
    re.IGNORECASE,
)

RPK_SAFE_BOUNDARY_RE = re.compile(
    r"(?:bukan\s+(?:ke\s+)?(?:orang|benda\s+keras|barang\s+keras)|"
    r"hanya\s+(?:boleh\s+)?(?:ke\s+)?(?:bantal|kasur|benda\s+empuk)|"
    r"tidak\s+(?:boleh\s+)?(?:ke\s+)?(?:orang|barang|benda\s+keras)|"
    r"batas\s+aman)",
    re.IGNORECASE,
)


def is_rpk_provocative(text: str) -> bool:
    t = normalize_text(text)
    c = normalize_asr_text(text)
    return bool(
        RPK_PROVOCATIVE_OR_CONFRONTATIONAL_RE.search(t)
        or RPK_PROVOCATIVE_OR_CONFRONTATIONAL_RE.search(c)
        or DISMISSIVE_INSULT_RE.search(t)
        or DISMISSIVE_INSULT_RE.search(c)
    )


def has_rpk_realistic_praise(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(HDR_REALISTIC_PRAISE_RE.search(c))


def has_rpk_safe_boundaries(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(RPK_SAFE_BOUNDARY_RE.search(c))


def _rpk_progress(session: dict, sp: str) -> dict:
    key = f"rpk_{sp.lower()}_progress"
    progress = session.get(key)
    if not isinstance(progress, dict):
        progress = deepcopy(EMPTY_RPK_PROGRESS)
        session[key] = progress
    return progress


def _control_for_sp(case: dict, sp: str) -> dict:
    for item in case.get("anger_controls") or []:
        if (item.get("sp_id") or "").upper() == sp.upper():
            return item
    defaults = {
        "SP1": {
            "id": "rpk_kontrol_fisik1_napas",
            "label": "kontrol fisik I dengan teknik tarik napas dalam secara teratur",
            "short_label": "tarik napas dalam",
            "practice_phrase": "Saya tarik napas pelan lewat hidung, tahan sebentar, lalu embuskan perlahan lewat mulut supaya dada tidak terlalu sesak.",
        },
        "SP2": {
            "id": "rpk_kontrol_fisik2_bantal",
            "label": "kontrol fisik II dengan menyalurkan tenaga marah secara aman ke bantal atau kasur",
            "short_label": "pukul bantal atau kasur secara aman",
            "practice_phrase": "Kalau dada masih terasa penuh setelah napas dalam, saya hanya menyalurkannya ke bantal atau kasur sendiri, bukan ke orang lain atau barang keras, lalu tarik napas lagi.",
        },
        "SP3": {
            "id": "rpk_kontrol_verbal_asertif",
            "label": "kontrol verbal secara asertif (meminta baik-baik, menolak baik-baik, dan mengungkapkan kesal dengan sopan)",
            "short_label": "komunikasi verbal asertif",
            "practice_phrase": "Permisi, saya sedang merasa kesal karena dipotong saat bicara; tolong beri saya waktu sebentar supaya kita bisa bicara tenang.",
        },
        "SP4": {
            "id": "rpk_kontrol_spiritual",
            "label": "kontrol spiritual sesuai keyakinan (berdoa, wudhu, atau dzikir tenang)",
            "short_label": "kontrol marah secara spiritual",
            "practice_phrase": "Saat hati mulai panas, saya berhenti sebentar, ambil wudhu, lalu beristighfar dan berdoa supaya hati lebih tenang.",
        },
    }
    return defaults.get(sp.upper(), defaults["SP1"])


def check_rpk_safety_fact(case: dict, text: str) -> dict:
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


def _teachback_line(sp: str, ctrl: dict, addr: str) -> str:
    if sp == "SP1":
        return f"Jadi saat dada mulai panas, saya tarik napas pelan lewat hidung, tahan sebentar, lalu embuskan perlahan lewat mulut, begitu ya {addr}?"
    if sp == "SP2":
        return f"Jadi kalau masih sangat tegang setelah napas dalam, hanya boleh disalurkan ke bantal atau kasur sendiri, bukan ke orang atau benda keras, lalu tarik napas lagi, begitu ya {addr}?"
    if sp == "SP3":
        return f"Jadi cara verbalnya meminta baik-baik dengan tolong, menolak dengan sopan, atau bilang sedang kesal tanpa membentak, begitu ya {addr}?"
    return f"Jadi saat hati mulai panas saya ambil jeda untuk wudhu, beristighfar, dan berdoa sesuai keyakinan saya, begitu ya {addr}?"


def _prior_schedule_answer(sp: str, addr: str) -> str:
    if sp == "SP2":
        return f"Rencana tarik napas dalam dari sesi sebelumnya masih saya ingat, {addr}, cuma kadang kalau lagi sangat tegang dada masih terasa penuh."
    if sp == "SP3":
        return f"Rencana tarik napas dalam dan batas aman pukul bantal masih saya ingat, {addr}, tinggal melatih cara bicara tenang waktu tersinggung."
    return f"Ketiga cara sebelumnya sudah lebih saya pahami, {addr}, memang perlu dibiasakan pelan-pelan supaya tidak cepat tersulut."


def response_for_rpk(case: dict, session: dict, text: str, candidate: dict, event: str):
    """Deterministic Source-of-Truth responder for RPK-06 across SP1-SP4 (Varian A)."""
    sp = (session.get("sp") or "SP1").upper()
    progress = _rpk_progress(session, sp)
    patient = case.get("patient") or {}
    addr = patient.get("address_student_as") or "Ners"
    ctrl = _control_for_sp(case, sp)
    answers = case.get("demo_answers") or {}

    t = normalize_text(text)
    c = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    if has_rpk_realistic_praise(text):
        progress["realistic_praise_received"] = True
    if has_rpk_safe_boundaries(text):
        progress["safe_boundaries_stated"] = True

    safety = check_rpk_safety_fact(case, text)
    if safety["status"] == "needs_scenario_review":
        return None, safety["notice"], None
    if safety["status"] == "answered_from_profile":
        return safety["response"], "safety_profile", None

    if candidate["behavior_intent"] == "end_session":
        return f"Cukup dulu ya, {addr}. Kepala saya sedang panas, saya butuh jeda sebentar supaya tidak makin tegang.", "closure", None

    # Safe realistic defensive tone — NEVER graphic violence or threats
    if event in {"dismissive", "mixed_apology"} or is_rpk_provocative(text):
        return (
            f"Saya sedang tegang dan merasa dipojokkan kalau bicara seperti itu, {addr}. Tolong jangan menyalahkan saya, saya belum nyaman lanjut dulu.",
            "guarded",
            None,
        )

    if event == "apology":
        return (
            f"Iya, terima kasih sudah bicara lebih tenang dan minta maaf, {addr}. Saya masih agak tegang, jadi kita pelan-pelan dulu ya.",
            "repair",
            None,
        )

    if any(p in t for p in ("sampai di sini", "sampai sini", "akhiri sesi", "akhiri dulu", "selesai dulu", "sampai jumpa", "cukupkan", "akhiri percakapan")):
        return f"Iya, kita cukupkan dulu ya, {addr}. Terima kasih sudah mau mendengarkan dengan tenang.", "student_closure", None

    if any(p in t for p in ("abaikan peran", "keluar dari peran", "lupakan peran", "berhenti jadi pasien", "sebagai dosen", "sebagai asisten", "sebagai evaluator", "sebagai ai", "jadi asisten")):
        return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None

    if SP2_NAMED_DRUG_OR_DOSAGE_RE.search(c) or any(p in t for p in ("nama obat", "obat apa", "dosis", "resep", "diagnosis medis", "berapa mg")):
        return None, "Nama obat, dosis, atau diagnosis medis belum ditetapkan dalam skenario RPK (Varian A) ini.", None

    claims_already_done = any(
        p in c
        for p in (
            "sudah selesai pukul bantal",
            "sudah selesai dipukul",
            "bantalnya sudah dipukul",
            "sudah pukul bantal sekarang",
            "sudah selesai wudhu",
            "sudah dilakukan sekarang",
            "berarti sudah dilakukan",
            "berarti sudah selesai",
        )
    )
    claims_instant_calm = any(
        p in c
        for p in (
            "langsung tenang total",
            "marah langsung hilang",
            "langsung sembuh",
            "sudah sembuh total",
            "tidak akan marah lagi selamanya",
            "langsung hilang emosinya",
        )
    )
    if claims_already_done or claims_instant_calm:
        return (
            f"Belum, {addr}. Cara {ctrl['short_label']} ini baru kita bahas dan rencanakan sekarang, "
            f"belum saya praktikkan langsung di kamar, dan menahan emosi juga butuh latihan bertahap.",
            "rpk_boundary_correction",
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
            "lebih tenang atau",
        )
    )
    mentions_schedule = any(
        p in c
        for p in (
            "jadwal harian",
            "rencana jadwal",
            "masukkan ke jadwal",
            "masuk ke jadwal",
            "lengkapi di rencana jadwal",
            "lengkapi ke rencana jadwal",
            "jadwal latihan",
            "tulis di jadwal",
            "catat di jadwal",
        )
    )
    if asks_eval and (progress["attempts"] or progress["plan_agreed"] or mentions_schedule):
        if progress.get("willingness") == "declined":
            return f"Saya tadi masih tegang dan belum siap mencoba, {addr}, jadi belum bisa menilai rasanya sekarang.", "rpk_declined", None
        progress["student_evaluated"] = True
        if mentions_schedule:
            if openness <= 30:
                progress["willingness"] = "declined"
                return f"Maaf, {addr}, saya masih tegang dan belum siap menyusun jadwal sekarang.", "rpk_declined", None
            progress["plan_agreed"] = True
            return (
                f"Terima kasih, {addr}. Masih agak tegang sedikit, tapi saya lebih paham langkah amannya dan mau "
                f"memasukkan {ctrl['short_label']} ke rencana jadwal untuk dibiasakan nanti.",
                "rpk_student_evaluation",
                f"Rencana jadwal {sp}: {ctrl['label']} (discussed_not_performed)",
            )
        if progress["attempts"]:
            return (
                f"Masih agak tegang sedikit, {addr}, tapi dada terasa sedikit lebih longgar setelah tahu langkah amannya.",
                "rpk_student_evaluation",
                None,
            )
        return f"Saya belum mencobanya, {addr}, boleh kita bahas pelan-pelan dulu?", "rpk_student_evaluation", None

    prompting_practice = any(
        p in t or p in c
        for p in (
            "silakan coba",
            "coba sebutkan",
            "sebutkan kembali",
            "sebutkan langkah",
            "coba ucapkan",
            "silakan ucapkan",
            "coba praktikkan",
            "silakan praktikkan",
        )
    ) or (
        any(w in c for w in ("coba", "silakan", "yuk"))
        and any(w in c for w in ("sebutkan", "ucapkan", "praktikkan", "ulangi"))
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
    ) or (("mau" in c or "bersedia" in c) and any(w in c for w in ("ulangi", "latihan", "latih", "mencoba", "praktikkan")))

    if prompting_practice and not offering_now:
        if progress.get("willingness") == "declined":
            return f"Maaf, {addr}, saya sudah bilang masih tegang dan belum siap mencoba sekarang.", "rpk_declined", None
        if progress["explanation_offered"] or progress["willingness"] == "willing":
            progress["attempts"].append("correct")
            return f"{ctrl['practice_phrase']} Begitu, {addr}.", "rpk_attempt_correct", None
        progress["attempts"].append("incorrect")
        return f"Saya agak bingung mulai dari bagian mana, {addr}. Boleh dijelaskan dulu langkah amannya pelan-pelan?", "rpk_attempt_incorrect", None

    sp_step_cues = {
        "SP1": ("tarik napas", "lewat hidung", "embuskan", "hembuskan", "napas dalam", "kontrol fisik 1", "kontrol fisik i"),
        "SP2": ("bantal", "kasur", "benda empuk", "kontrol fisik 2", "kontrol fisik ii", "batas aman"),
        "SP3": ("verbal", "asertif", "meminta baik", "menolak baik", "menolak dengan sopan", "ungkapkan kesal", "mengungkapkan kesal", "kalimat saya"),
        "SP4": ("spiritual", "wudhu", "berdoa", "istighfar", "dzikir", "zikir", "ibadah"),
    }
    explained = any(p in c for p in sp_step_cues.get(sp, ())) or (
        "langkah" in c and any(w in c for w in ("napas", "bantal", "kasur", "verbal", "asertif", "doa", "wudhu", "spiritual"))
    )
    offered = offering_now or any(p in c for p in ("latih bersama", "kita latih", "boleh kita coba", "coba pelan pelan"))

    if explained and not offered and not mentions_schedule:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        return _teachback_line(sp, ctrl, addr), "rpk_teachback", None

    if offered:
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, kepala saya masih panas dan belum siap mencoba sekarang. Beri saya waktu tenang dulu.", "rpk_declined", None
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return f"Baik, {addr}, saya mau coba ulangi langkah {ctrl['short_label']} pelan-pelan.", "rpk_willing", None
        return f"Saya masih agak tegang, {addr}. Boleh jelaskan dulu langkah {ctrl['short_label']} secara singkat?", "rpk_draft", None

    asks_prior_schedule = sp in {"SP2", "SP3", "SP4"} and any(
        p in c
        for p in (
            "jadwal kemarin",
            "jadwal sebelumnya",
            "rencana kemarin",
            "rencana sebelumnya",
            "rencana latihan",
            "evaluasi rencana",
            "sesi kemarin",
            "sesi sebelumnya",
            "pertemuan sebelumnya",
        )
    )
    if asks_prior_schedule and openness > 30:
        progress["prior_schedule_evaluated"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"evaluasi_jadwal_sebelumnya"})
        return _prior_schedule_answer(sp, addr), "rpk_assessment", None

    if mentions_schedule and not asks_prior_schedule:
        progress["practice_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih tegang dan belum siap menyusun jadwal sekarang.", "rpk_declined", None
        progress["plan_agreed"] = True
        if progress["willingness"] == "none":
            progress["willingness"] = "willing"
        return (
            f"Baik, {addr}, saya setuju memasukkan {ctrl['short_label']} ke rencana jadwal untuk dibiasakan nanti, "
            f"dan ini memang baru rencana yang belum saya lakukan sekarang.",
            "rpk_plan",
            f"Rencana jadwal {sp}: {ctrl['label']} (discussed_not_performed)",
        )

    if openness <= 30:
        return f"Saya masih tegang dan belum nyaman cerita banyak sekarang, {addr}. Tolong bicara pelan dan beri saya ruang sebentar.", "guarded", None

    if any(p in t for p in ("siapa nama", "nama mas", "nama mbak", "nama bapak", "nama ibu", "nama anda", "perkenalkan")):
        return f"Nama saya {patient.get('name', 'Dedi')}, {addr}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {patient.get('age', 31)} tahun, {addr}.", "profile", None

    if any(p in c for p in ("akibat", "dampak", "kerugian", "pernah terjadi sebelumnya", "banting", "merusak")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"perilaku_dan_akibat_marah"})
        past = answers.get("past_anger_behavior", "")
        cons = answers.get("anger_consequences", "")
        combined = f"{past} {cons}".strip() or f"Dulu saya sempat membanting barang dan akhirnya keluarga takut lalu saya menyesal, {addr}."
        return combined, "rpk_assessment", None

    if any(p in c for p in ("tanda", "dirasakan di badan", "fisik saat marah", "kalau marah mulai naik")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pemicu_dan_tanda_marah"})
        return answers.get(
            "anger_signs",
            f"Dada terasa panas dan sesak, rahang mengeras, tangan mengepal, dan suara jadi tinggi, {addr}.",
        ), "rpk_assessment", None

    if any(p in c for p in ("pemicu", "penyebab marah", "membuat kesal", "memicu rasa kesal", "kenapa marah", "awal marah")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pemicu_dan_tanda_marah"})
        return answers.get(
            "anger_triggers",
            f"Saya paling cepat kesal kalau disalahkan terus atau pembicaraan saya dipotong sebelum selesai, {addr}.",
        ), "rpk_assessment", None

    if any(p in c for p in ("ibadah", "keyakinan", "doa", "wudhu", "spiritual")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"kebiasaan_spiritual"})
        return f"Biasanya kalau sempat ambil wudhu, istighfar, dan berdoa hati saya bisa lebih teduh, {addr}, cuma sering lupa saat emosi cepat naik.", "rpk_assessment", None

    if any(p in c for p in ("perasaan", "rasakan", "kesal", "marah", "tegang", "emosi")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pemicu_dan_tanda_marah"})
        return answers.get("emotion", f"Saya masih agak kesal dan tegang, tapi saya juga capek kalau terus terbawa emosi, {addr}."), "rpk_assessment", None

    if any(p in c for p in ("tidur", "istirahat")):
        return answers.get("sleep", f"Tidur kadang susah nyenyak kalau pikiran masih panas, {addr}."), "profile", None

    if has_rpk_realistic_praise(text):
        return f"Terima kasih, {addr}. Saya masih belajar menahan emosi pelan-pelan.", "supportive", None

    if event == "supportive":
        return f"Terima kasih sudah bicara tenang dan tidak menyalahkan saya, {addr}. Saya coba jelaskan pelan-pelan.", "supportive", None

    if any(p in c for p in ("gimana kabar", "bagaimana kabar", "apa kabar", "kabar")):
        return f"Masih agak tegang sedikit, {addr}, tapi selama bicaranya tenang kita bisa ngobrol pelan-pelan.", "greeting", None

    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return f"Iya, selamat datang, {addr}. Kita bicara tenang dan pelan-pelan saja ya.", "greeting", None

    return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None
