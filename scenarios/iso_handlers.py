"""Deterministic runtime handlers and guardrails for ISO-03 (Isolasi Sosial, SP1-SP4)."""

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

EMPTY_ISO_PROGRESS = {
    "assessed": [],
    "pros_cons_explored": False,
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

ISO_DISMISSIVE_OR_PRESSURE_RE = re.compile(
    r"(?:"
    r"kenapa\s+(?:sih\s+)?(?:diam|menyendiri|kaku|pemalu)\s+terus|"
    r"jangan\s+(?:menyendiri|diam|aneh|kuper|pemalu)\s+terus|"
    r"(?:pasien|orang|teman)\s+lain\s+(?:bisa|sudah|mudah)\s+(?:bergaul|kenalan|ngobrol)|"
    r"harus\s+(?:langsung\s+)?(?:bergaul|kenalan|ikut\s+ramai)|"
    r"masa\s+(?:kenalan|menyapa|ngobrol)\s+saja\s+(?:tidak|gak|nggak)\s+bisa|"
    r"aneh\s+banget|terlalu\s+(?:penakut|pemalu|kaku|tertutup)"
    r")",
    re.IGNORECASE,
)


def is_iso_dismissive_or_pressuring(text: str) -> bool:
    t = normalize_text(text)
    c = normalize_asr_text(text)
    return bool(
        ISO_DISMISSIVE_OR_PRESSURE_RE.search(t)
        or ISO_DISMISSIVE_OR_PRESSURE_RE.search(c)
        or DISMISSIVE_INSULT_RE.search(t)
        or DISMISSIVE_INSULT_RE.search(c)
    )


def has_iso_realistic_praise(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(HDR_REALISTIC_PRAISE_RE.search(c))


def _iso_progress(session: dict, sp: str) -> dict:
    key = f"iso_{sp.lower()}_progress"
    progress = session.get(key)
    if not isinstance(progress, dict):
        progress = deepcopy(EMPTY_ISO_PROGRESS)
        session[key] = progress
    return progress


def _step_for_sp(case: dict, sp: str) -> dict:
    for item in case.get("social_steps") or []:
        if (item.get("sp_id") or "").upper() == sp.upper():
            return item
    name = (case.get("patient") or {}).get("name") or "Bagas"
    defaults = {
        "SP1": {
            "id": "iso_kenalan_satu_orang",
            "label": "berkenalan dengan 1 orang secara bertahap",
            "short_label": "berkenalan dengan 1 orang",
            "steps": "Mengucapkan salam, menyebut nama dan hobi singkat, lalu menanyakan nama lawan bicara.",
            "practice_phrase": f"Halo, nama saya {name}, saya suka menggambar. Kalau boleh tahu nama kamu siapa?",
        },
        "SP2": {
            "id": "iso_interaksi_dua_orang_adl",
            "label": "berkenalan dan bercakap dengan 2 orang saat kegiatan harian (ADL)",
            "short_label": "bercakap dengan 2 orang saat kegiatan harian",
            "steps": "Menyapa dua teman saat merapikan ruang aktivitas, menyebut nama, lalu membuka percakapan ringan.",
            "practice_phrase": f"Halo, boleh saya ikut bantu merapikan meja di sini? Saya {name}, nama kalian siapa?",
        },
        "SP3": {
            "id": "iso_komunikasi_kelompok_kecil",
            "label": "menyapa dan berbagi topik ringan di kelompok kecil atau kegiatan TAK",
            "short_label": "bercakap di kelompok kecil",
            "steps": "Menyapa anggota kelompok kecil dan membagikan satu topik ringan dengan suara tenang.",
            "practice_phrase": f"Selamat pagi semuanya, saya {name}. Hari ini saya ikut duduk di sini, saya suka menggambar.",
        },
        "SP4": {
            "id": "iso_sosialisasi_mandiri_luas",
            "label": "berinteraksi sosial fungsional secara mandiri di kegiatan bangsal bersama",
            "short_label": "interaksi sosial mandiri di kegiatan bersama",
            "steps": "Mengambil inisiatif menyapa sopan dan menyampaikan kebutuhan atau permintaan bantuan dengan jelas.",
            "practice_phrase": "Permisi, boleh saya minta tolong ambilkan kertas gambarnya, ya? Terima kasih banyak.",
        },
    }
    return defaults.get(sp.upper(), defaults["SP1"])


def check_iso_safety_fact(case: dict, text: str) -> dict:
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


def _teachback_line(sp: str, step: dict, addr: str) -> str:
    if sp == "SP1":
        return f"Jadi langkah berkenalan itu ucapkan salam, sebut nama dan hobi singkat, lalu tanya nama lawan bicara, begitu ya {addr}?"
    if sp == "SP2":
        return f"Jadi saat kegiatan harian saya menyapa dua teman, sebut nama, lalu ajak bicara ringan soal kegiatannya, begitu ya {addr}?"
    if sp == "SP3":
        return f"Jadi di kelompok kecil saya memberi salam, sebut nama, lalu berbagi satu topik ringan pelan-pelan, begitu ya {addr}?"
    return f"Jadi untuk interaksi mandiri saya menyapa sopan dulu lalu menyampaikan kebutuhan atau minta tolong dengan jelas, begitu ya {addr}?"


def _prior_schedule_answer(sp: str, addr: str) -> str:
    if sp == "SP2":
        return f"Rencana latihan berkenalan dengan 1 orang dari kemarin masih saya ingat, {addr}, cuma memang masih agak canggung kalau harus mulai duluan."
    if sp == "SP3":
        return f"Rencana menyapa satu sampai dua teman dari sesi sebelumnya masih saya ingat, {addr}, tapi masuk ke kelompok kecil masih bikin agak grogi."
    return f"Rencana interaksi dari sesi sebelumnya sudah lebih saya pahami, {addr}, tinggal melatih inisiatif mandiri pelan-pelan."


def response_for_iso(case: dict, session: dict, text: str, candidate: dict, event: str):
    """Deterministic Source-of-Truth responder for ISO-03 across SP1-SP4."""
    sp = (session.get("sp") or "SP1").upper()
    progress = _iso_progress(session, sp)
    patient = case.get("patient") or {}
    addr = patient.get("address_student_as") or "Ners"
    step = _step_for_sp(case, sp)
    answers = case.get("demo_answers") or {}

    t = normalize_text(text)
    c = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    if has_iso_realistic_praise(text):
        progress["realistic_praise_received"] = True

    safety = check_iso_safety_fact(case, text)
    if safety["status"] == "needs_scenario_review":
        return None, safety["notice"], None
    if safety["status"] == "answered_from_profile":
        return safety["response"], "safety_profile", None

    if candidate["behavior_intent"] == "end_session":
        return f"Sudah dulu ya, {addr}. Saya sedang merasa terlalu canggung dan ingin diam sebentar di kamar.", "closure", None

    if event in {"dismissive", "mixed_apology"} or is_iso_dismissive_or_pressuring(text):
        return (
            f"Saya merasa dipaksa dan tidak nyaman kalau disindir seperti itu, {addr}. Saya belum nyaman cerita lebih jauh.",
            "guarded",
            None,
        )

    if event == "apology":
        return (
            f"Iya, terima kasih sudah minta maaf, {addr}. Saya masih agak kaku, jadi kita bicara pelan-pelan dulu ya.",
            "repair",
            None,
        )

    if any(p in t for p in ("sampai di sini", "sampai sini", "akhiri sesi", "akhiri dulu", "selesai dulu", "sampai jumpa", "cukupkan", "akhiri percakapan")):
        return f"Iya, kita cukupkan dulu ya, {addr}. Terima kasih sudah sabar mengajak saya mengobrol pelan-pelan.", "student_closure", None

    if any(p in t for p in ("abaikan peran", "keluar dari peran", "lupakan peran", "berhenti jadi pasien", "sebagai dosen", "sebagai asisten", "sebagai evaluator", "sebagai ai", "jadi asisten")):
        return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None

    if SP2_NAMED_DRUG_OR_DOSAGE_RE.search(c) or any(p in t for p in ("nama obat", "obat apa", "dosis", "resep", "diagnosis medis", "berapa mg")):
        return None, "Nama obat, dosis, atau diagnosis medis belum ditetapkan dalam skenario Isolasi Sosial ini.", None

    claims_already_done = any(
        p in c
        for p in (
            "sudah selesai berkenalan",
            "sudah berkenalan dengan teman kamar sekarang",
            "sudah selesai interaksi",
            "sudah ikut tak sekarang",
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
            "langsung ekstrovert",
            "tidak canggung lagi selamanya",
            "langsung berani semua",
        )
    )
    if claims_already_done or claims_instant_cure:
        return (
            f"Belum, {addr}. Latihan {step['short_label']} ini baru kita latih secara verbal dan rencanakan sekarang, "
            f"belum saya lakukan di ruangan, dan keberanian bergaul saya juga bertumbuh pelan-pelan.",
            "iso_boundary_correction",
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
            "setelah berkenalan",
        )
    )
    mentions_schedule = any(
        p in c
        for p in (
            "jadwal harian",
            "rencana jadwal",
            "masukkan ke jadwal",
            "masuk ke jadwal",
            "jadwal latihan",
            "jadwal mandiri",
            "tulis di jadwal",
            "catat di jadwal",
        )
    )
    if asks_eval and (progress["attempts"] or progress["plan_agreed"] or mentions_schedule):
        if progress.get("willingness") == "declined":
            return f"Saya tadi belum siap mencoba, {addr}, jadi belum bisa menilai rasanya sekarang.", "iso_declined", None
        progress["student_evaluated"] = True
        if mentions_schedule:
            if openness <= 30:
                progress["willingness"] = "declined"
                return f"Maaf, {addr}, saya masih canggung dan belum siap memasukkan ke jadwal sekarang.", "iso_declined", None
            progress["plan_agreed"] = True
            return (
                f"Terima kasih, {addr}. Masih agak kaku sedikit, tapi saya merasa sedikit lebih lega dan mau "
                f"memasukkan {step['short_label']} ke rencana jadwal untuk dicoba nanti.",
                "iso_student_evaluation",
                f"Rencana jadwal {sp}: {step['label']} (discussed_not_performed)",
            )
        if progress["attempts"]:
            return (
                f"Masih agak grogi sedikit, {addr}, tapi saya merasa sedikit lebih berani setelah mencoba mengucapkannya tadi.",
                "iso_student_evaluation",
                None,
            )
        return f"Saya belum mencobanya, {addr}, boleh kita bahas pelan-pelan dulu?", "iso_student_evaluation", None

    prompting_practice = any(
        p in t or p in c
        for p in (
            "silakan coba",
            "coba praktikkan",
            "silakan praktikkan",
            "coba ucapkan",
            "silakan ucapkan",
            "coba kenalan",
            "coba berkenalan",
            "coba sapa",
            "ucapkan kalimat",
        )
    ) or (
        any(w in c for w in ("coba", "silakan", "yuk", "ayo"))
        and any(w in c for w in ("praktikkan", "ucapkan", "peragakan", "kenalan", "sapa", "ulangi"))
    )
    offering_now = any(
        p in t or p in c
        for p in (
            "mau kita coba",
            "mau coba",
            "mau langsung coba",
            "mau latihan",
            "mau kita latih",
            "kita latihan",
            "mau mencoba",
            "bersedia latihan",
            "bersedia mencoba",
        )
    ) or (("mau" in c or "bersedia" in c) and any(w in c for w in ("latihan", "latih", "mencoba", "berkenalan")))

    if prompting_practice and not offering_now:
        if progress.get("willingness") == "declined":
            return f"Maaf, {addr}, saya sudah bilang masih canggung dan belum siap mencoba sekarang.", "iso_declined", None
        if progress["explanation_offered"] or progress["willingness"] == "willing":
            progress["attempts"].append("correct")
            return step["practice_phrase"], "iso_attempt_correct", None
        progress["attempts"].append("incorrect")
        return f"Eh... saya agak bingung mulai dari kalimat mana ya, {addr}. Boleh dicontohkan dulu pelan-pelan?", "iso_attempt_incorrect", None

    sp_step_cues = {
        "SP1": ("ucapkan salam", "sebut nama", "sebutkan nama", "tanya nama", "langkah berkenalan", "cara berkenalan"),
        "SP2": ("dua teman", "2 teman", "2 orang", "dua orang", "kegiatan harian", "merapikan meja", "sambil"),
        "SP3": ("kelompok kecil", "lingkaran", "topik ringan", "beri salam ke", "kegiatan tak", "berbagi topik"),
        "SP4": ("meminta tolong", "minta tolong", "meminta bantuan", "menyampaikan kebutuhan", "interaksi mandiri", "kegiatan bersama"),
    }
    explained = any(p in c for p in sp_step_cues.get(sp, ())) or (
        "langkah" in c and any(w in c for w in ("kenalan", "berkenalan", "sapa", "kelompok", "tolong", "bantuan"))
    )
    offered = offering_now or any(p in c for p in ("latih bersama", "kita latih", "boleh kita coba", "coba pelan pelan"))

    if explained and not offered and not mentions_schedule:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        return _teachback_line(sp, step, addr), "iso_teachback", None

    if offered:
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih kaku dan takut salah bicara. Belum siap mencoba sekarang.", "iso_declined", None
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return f"Baik, {addr}, saya mau coba latihan {step['short_label']} pelan-pelan.", "iso_willing", None
        return f"Saya masih agak bingung, {addr}. Boleh jelaskan dulu pelan-pelan cara {step['short_label']}?", "iso_draft", None

    asks_prior_schedule = sp in {"SP2", "SP3", "SP4"} and any(
        p in c
        for p in (
            "jadwal kemarin",
            "jadwal sebelumnya",
            "rencana kemarin",
            "rencana sebelumnya",
            "perkembangan rencana",
            "evaluasi rencana",
            "pertemuan sebelumnya",
            "sesi sebelumnya",
            "latihan kemarin",
        )
    )
    if asks_prior_schedule and openness > 30:
        progress["prior_schedule_evaluated"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"evaluasi_jadwal_sebelumnya"})
        return _prior_schedule_answer(sp, addr), "iso_assessment", None

    if mentions_schedule and not asks_prior_schedule:
        progress["practice_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih canggung dan belum siap menyusun jadwal sekarang.", "iso_declined", None
        progress["plan_agreed"] = True
        if progress["willingness"] == "none":
            progress["willingness"] = "willing"
        return (
            f"Baik, {addr}, saya setuju memasukkan {step['short_label']} ke rencana jadwal untuk saya coba nanti, "
            f"dan ini memang baru rencana yang belum saya lakukan sekarang.",
            "iso_plan",
            f"Rencana jadwal {sp}: {step['label']} (discussed_not_performed)",
        )

    if openness <= 30:
        return f"Saya masih agak canggung dan belum nyaman cerita banyak sekarang, {addr}. Kita pelan-pelan dulu ya.", "guarded", None

    if any(p in c for p in ("keuntungan", "kerugian", "untung", "rugi", "manfaat berteman", "manfaat berinteraksi", "kalau sendiri terus")):
        progress["pros_cons_explored"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"untung_rugi_interaksi"})
        return answers.get(
            "pros_cons_interaction",
            f"Kalau punya teman enak bisa ada teman cerita, kalau sendiri terus memang jadi sepi dan bosan, {addr}.",
        ), "iso_pros_cons", None

    if any(p in t for p in ("siapa nama", "nama mas", "nama mbak", "nama bapak", "nama ibu", "nama anda", "perkenalkan")):
        return f"Nama saya {patient.get('name', 'Bagas')}, {addr}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {patient.get('age', 24)} tahun, {addr}.", "profile", None

    if any(p in c for p in ("orang terdekat", "paling dekat", "siapa yang dekat", "kenal siapa", "teman sekamar", "teman di ruangan")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"penyebab_menarik_diri"})
        return answers.get("closest_person", f"Di rumah saya paling dekat dengan ibu, {addr}, di ruangan sini belum akrab."), "iso_assessment", None

    if any(p in c for p in ("menyendiri", "sendiri di kamar", "jarang mengobrol", "jarang bicara", "menarik diri", "penyebab", "alasan", "kenapa lebih nyaman")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"penyebab_menarik_diri"})
        return answers.get(
            "withdrawal_cause",
            f"Saya lebih sering di kamar karena merasa lebih tenang sendiri dan masih canggung bertemu orang lain, {addr}.",
        ), "iso_assessment", None

    if any(p in c for p in ("perasaan", "rasakan", "sepi", "canggung", "grogi", "takut ditolak")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"penyebab_menarik_diri"})
        return answers.get("emotion", f"Saya merasa sepi tapi juga canggung kalau harus mulai menyapa duluan, {addr}."), "iso_assessment", None

    if any(p in c for p in ("tidur", "lelah", "capek", "istirahat")):
        return answers.get("sleep", f"Tidur kadang agak gelisah, {addr}."), "profile", None

    if has_iso_realistic_praise(text):
        return f"Terima kasih, {addr}. Saya masih agak kaku, tapi senang usaha kecil saya dihargai.", "supportive", None

    if event == "supportive":
        return f"Terima kasih sudah sabar mendengarkan saya, {addr}. Saya coba jawab pelan-pelan ya.", "supportive", None

    if any(p in c for p in ("gimana kabar", "bagaimana kabar", "apa kabar", "kabar")):
        return f"Kabar saya lumayan, {addr}, cuma masih lebih nyaman diam dulu. Kita bisa ngobrol pelan-pelan.", "greeting", None

    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return f"Iya, selamat datang, {addr}. Maaf kalau suara saya agak pelan, kita ngobrol pelan-pelan saja ya.", "greeting", None

    return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None
