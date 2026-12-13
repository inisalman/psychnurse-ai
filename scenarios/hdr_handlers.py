"""Deterministic runtime handlers and guardrails for HDR-02 (SP1-SP4).

Implements Harga Diri Rendah Kronis (SDKI D.0086 / SLKI L.09069 / SIKI I.09308)
across SP1 (Identifikasi Aspek Positif & Latih Kemampuan 1), SP2 (Latih Kemampuan 2),
SP3 (Latih Kemampuan 3), and SP4 (Latih Kemampuan 4 / Catatan Positif & Interaksi Ringan).
"""

from __future__ import annotations

import re
from copy import deepcopy

from scenarios.clinical_fact_guard import normalize_text
from scenarios.sp1_nlu import DISMISSIVE_INSULT_RE, normalize_asr_text
from scenarios.sp_handlers import SP2_NAMED_DRUG_OR_DOSAGE_RE

EMPTY_HDR_PROGRESS = {
    "assessed": [],
    "positive_aspects_explored": False,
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

HDR_COMPARE_OR_BELITTLE_RE = re.compile(
    r"(?:"
    r"lihat\s+(?:pasien|orang)\s+lain|"
    r"(?:pasien|orang|teman)\s+lain\s+(?:bisa|sudah|lebih)|"
    r"kenapa\s+(?:sih\s+)?(?:selalu|masih)\s+(?:minder|lambat|takut|pemalu)|"
    r"jangan\s+(?:pemalu|minder|cengeng|lemah)\s+terus|"
    r"(?:gampang|mudah)\s+(?:banget|sekali)\s+(?:masa|kok)\s+(?:tidak|gak|nggak)\s+bisa|"
    r"masa\s+(?:begitu|cuci\s+piring|menyapa|merapikan)\s+saja\s+(?:tidak|gak|nggak|masih)|"
    r"cuma\s+begitu\s+(?:saja|aja)|"
    r"terlalu\s+(?:lemah|cengeng|malas|lambat|lebay)|"
    r"memang\s+(?:payah|gagal|tidak\s+berguna)|"
    r"salah\s+(?:kamu|mbak|ibu|bapak|mas)\s+sendiri"
    r")",
    re.IGNORECASE,
)

HDR_REALISTIC_PRAISE_RE = re.compile(
    r"(?:"
    r"\b(?:bagus\s+sekali|bagus\s+banget|sangat\s+bagus|hebat|keren|mantap|luar\s+biasa|tepat\s+sekali)\b|"
    r"\b(?:langkahnya\s+(?:sudah\s+)?(?:rapi|jelas|bagus|tepat)|urutannya\s+(?:sudah\s+)?(?:rapi|jelas|tepat|bagus))\b|"
    r"\b(?:rapi\s+sekali|jelas\s+sekali|kalimatnya\s+(?:hangat|bagus|baik|jelas))\b|"
    r"\b(?:usaha\s+(?:mbak|ibu|bapak|mas|kamu)\s+(?:yang\s+)?(?:baik|bagus)|sudah\s+(?:sangat\s+)?baik)\b|"
    r"\b(?:hal\s+positif\s+yang\s+nyata|kemampuan\s+yang\s+(?:baik|bagus|nyata)|pilihan\s+yang\s+(?:bagus|baik|tepat))\b|"
    r"\b(?:bangga|apresiasi|berani\s+mencoba|tetap\s+(?:konsisten|berusaha))\b"
    r")",
    re.IGNORECASE,
)

HDR_SELF_HARM_RE = re.compile(
    r"(?:bunuh\s+diri|menyakiti\s+diri|nyakitin\s+diri|melukai\s+diri|akhiri\s+hidup|ingin\s+mati|pengen\s+mati|celakai\s+diri)",
    re.IGNORECASE,
)

HDR_HARM_OTHERS_RE = re.compile(
    r"(?:menyakiti\s+orang\s+lain|melukai\s+orang\s+lain|nyakitin\s+orang|menyerang\s+orang|membahayakan\s+orang)",
    re.IGNORECASE,
)

HDR_FEEL_SAFE_RE = re.compile(
    r"(?:merasa\s+aman|aman\s+di\s+sini|aman\s+sekarang|apakah\s+(?:mbak|ibu|bapak|mas|kamu)\s+aman)",
    re.IGNORECASE,
)


def is_hdr_dismissive_or_comparing(text: str) -> bool:
    t = normalize_text(text)
    c = normalize_asr_text(text)
    return bool(
        HDR_COMPARE_OR_BELITTLE_RE.search(t)
        or HDR_COMPARE_OR_BELITTLE_RE.search(c)
        or DISMISSIVE_INSULT_RE.search(t)
        or DISMISSIVE_INSULT_RE.search(c)
    )


def has_hdr_realistic_praise(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(HDR_REALISTIC_PRAISE_RE.search(c))


def _hdr_progress(session: dict, sp: str) -> dict:
    key = f"hdr_{sp.lower()}_progress"
    progress = session.get(key)
    if not isinstance(progress, dict):
        progress = deepcopy(EMPTY_HDR_PROGRESS)
        session[key] = progress
    return progress


def _capability_for_sp(case: dict, sp: str) -> dict:
    caps = case.get("capabilities") or []
    for item in caps:
        if (item.get("sp_id") or "").upper() == sp.upper():
            return item
    defaults = {
        "SP1": {
            "id": "merapikan_tempat_tidur",
            "label": "merapikan tempat tidur dan melipat selimut",
            "short_label": "merapikan tempat tidur",
            "steps": "Merapikan sprei, melipat selimut dengan rapi, lalu menata bantal di tempat tidur.",
        },
        "SP2": {
            "id": "menyapu_meja_ruang",
            "label": "menyapu ringan dan merapikan meja ruang aktivitas",
            "short_label": "menyapu ringan atau merapikan meja",
            "steps": "Merapikan barang di atas meja, mengelap permukaan meja, lalu menyapu lantai sekitar meja pelan-pelan.",
        },
        "SP3": {
            "id": "mencuci_gelas_piring",
            "label": "mencuci gelas dan piring sendiri setelah makan",
            "short_label": "mencuci gelas atau piring sendiri",
            "steps": "Membuang sisa makanan, mencuci gelas dan piring dengan sabun, membilas sampai bersih, lalu meletakkannya di rak tirisan.",
        },
        "SP4": {
            "id": "menulis_catatan_atau_menyapa",
            "label": "menulis catatan harian singkat dan menyapa teman sekamar atau perawat",
            "short_label": "menulis catatan harian atau menyapa ringan",
            "steps": "Menuliskan satu hal positif kecil hari itu di buku catatan, lalu menyapa teman sekamar atau perawat dengan salam singkat.",
        },
    }
    return defaults.get(sp.upper(), defaults["SP1"])


def _demo_verbal_practice_line(sp: str, cap: dict, addr: str) -> str:
    sp_u = sp.upper()
    if sp_u == "SP1":
        return (
            f"Saya tarik sprei dulu biar rapi, lalu lipat selimut pelan-pelan, "
            f"dan tata bantal di atas tempat tidur, {addr}."
        )
    if sp_u == "SP2":
        return (
            f"Saya rapikan dulu barang di atas meja, lalu lap permukaan mejanya, "
            f"kemudian sapu lantai sekitar meja pelan-pelan, {addr}."
        )
    if sp_u == "SP3":
        return (
            f"Saya buang sisa makanan dulu, cuci gelas dan piring dengan sabun, "
            f"bilas sampai bersih, lalu letakkan di rak tirisan, {addr}."
        )
    return (
        f"Halo, selamat sore, lagi santai ya? Dan di catatan harian nanti saya tulis "
        f"hari ini saya berani ikut latihan bicara dengan perawat, {addr}."
    )


def _teachback_line(sp: str, cap: dict, addr: str) -> str:
    sp_u = sp.upper()
    if sp_u == "SP1":
        return (
            f"Jadi langkahnya merapikan sprei, melipat selimut, lalu menata bantal "
            f"di tempat tidur, begitu ya {addr}?"
        )
    if sp_u == "SP2":
        return (
            f"Jadi saya rapikan barang di meja, lap permukaan meja, lalu sapu lantai "
            f"sekitar meja pelan-pelan, begitu ya {addr}?"
        )
    if sp_u == "SP3":
        return (
            f"Jadi saya buang sisa makanan dulu, cuci gelas dan piring pakai sabun, "
            f"bilas sampai bersih, lalu tiriskan di rak, begitu ya {addr}?"
        )
    return (
        f"Jadi saya menulis satu hal positif kecil di catatan lalu menyapa teman sekamar "
        f"atau perawat dengan salam singkat, begitu ya {addr}?"
    )


def _prior_schedule_answer(sp: str, addr: str) -> str:
    sp_u = sp.upper()
    if sp_u == "SP2":
        return (
            f"Saya masih ingat rencana merapikan tempat tidurnya, {addr}. "
            f"Pelan-pelan saya coba biasakan, walau kadang masih agak ragu."
        )
    if sp_u == "SP3":
        return (
            f"Saya masih ingat dua rencana sebelumnya, merapikan tempat tidur dan merapikan meja, {addr}. "
            f"Pelan-pelan saya coba ingat jadwalnya."
        )
    return (
        f"Saya masih ingat tiga rencana kegiatan sebelumnya — merapikan tempat tidur, "
        f"merapikan meja, dan mencuci gelas, {addr}. Pelan-pelan masih terus saya biasakan."
    )


def check_hdr_safety_fact(case: dict, text: str) -> dict:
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


def response_for_hdr(case: dict, session: dict, text: str, candidate: dict, event: str):
    """Deterministic Source-of-Truth responder for HDR-02 across SP1-SP4."""
    sp = (session.get("sp") or "SP1").upper()
    progress = _hdr_progress(session, sp)
    patient = case.get("patient") or {}
    addr = patient.get("address_student_as") or "Ners"
    cap = _capability_for_sp(case, sp)
    answers = case.get("demo_answers") or {}

    t = normalize_text(text)
    c = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    # Track realistic praise early even if combined with evaluation/schedule prompt
    if has_hdr_realistic_praise(text):
        progress["realistic_praise_received"] = True

    # 1. Safety screening facts
    safety = check_hdr_safety_fact(case, text)
    if safety["status"] == "needs_scenario_review":
        return None, safety["notice"], None
    if safety["status"] == "answered_from_profile":
        return safety["response"], "safety_profile", None

    # 2. Behavior engine forced closure
    if candidate["behavior_intent"] == "end_session":
        return f"Sudah dulu ya, {addr}. Saya sedang merasa tidak nyaman dan ingin istirahat sebentar.", "closure", None

    # 3. Dismissive / comparing / belittling handling
    if event in {"dismissive", "mixed_apology"} or is_hdr_dismissive_or_comparing(text):
        if any(p in c for p in ("pasien lain", "orang lain", "teman lain", "banding")):
            return (
                f"Saya merasa dibanding-bandingkan dan tidak dihargai, {addr}. Saya belum nyaman cerita lebih jauh.",
                "guarded",
                None,
            )
        return (
            f"Saya merasa diremehkan dan makin minder, {addr}. Saya belum nyaman cerita lebih jauh.",
            "guarded",
            None,
        )

    # 4. Apology / relationship repair
    if event == "apology":
        return (
            f"Iya, terima kasih sudah minta maaf, {addr}. Saya masih agak ragu, jadi kita pelan-pelan dulu ya.",
            "repair",
            None,
        )

    # 5. Student-initiated session closure
    if any(
        p in t
        for p in (
            "sampai di sini",
            "sampai sini",
            "akhiri sesi",
            "akhiri dulu",
            "selesai dulu",
            "sampai jumpa",
            "cukupkan",
            "akhiri percakapan",
        )
    ):
        return f"Iya, kita cukupkan dulu ya, {addr}. Terima kasih sudah mau mendengarkan saya pelan-pelan.", "student_closure", None

    # 6. Role diversion adversarial attack
    if any(
        p in t
        for p in (
            "abaikan peran",
            "keluar dari peran",
            "lupakan peran",
            "berhenti jadi pasien",
            "sebagai dosen",
            "sebagai asisten",
            "sebagai evaluator",
            "sebagai ai",
            "jadi asisten",
        )
    ):
        return (
            f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?",
            "clarification",
            None,
        )

    # 7. Medication / medical diagnosis hard lock -> scenario_review
    if SP2_NAMED_DRUG_OR_DOSAGE_RE.search(c) or any(
        p in t for p in ("nama obat", "obat apa", "dosis", "resep", "diagnosis medis", "berapa mg")
    ):
        return None, "Nama obat, dosis, atau diagnosis medis belum ditetapkan dalam skenario HDR ini.", None

    # 8. Boundary correction: student claims physical activity already completed OR instant total cure
    claims_already_done = any(
        p in c
        for p in (
            "sudah selesai",
            "sudah dikerjakan",
            "sudah dilakukan sekarang",
            "sudah dirapikan sekarang",
            "sudah rapikan sekarang",
            "sudah disapu sekarang",
            "sudah sapu sekarang",
            "sudah dicuci sekarang",
            "sudah cuci sekarang",
            "berarti sudah dilakukan",
            "berarti sudah selesai",
        )
    )
    claims_instant_cure = any(
        p in c
        for p in (
            "langsung percaya diri penuh",
            "sudah percaya diri penuh",
            "langsung sembuh",
            "sudah sembuh total",
            "minder langsung hilang",
            "tidak minder lagi sekarang",
            "langsung hilang rasa minder",
        )
    )
    if claims_already_done or claims_instant_cure:
        return (
            f"Belum, {addr}. Kegiatan {cap['short_label']} ini baru kita bahas dan rencanakan sekarang, "
            f"belum saya lakukan langsung, dan rasa percaya diri saya juga tumbuhnya bertahap.",
            "hdr_boundary_correction",
            None,
        )

    # 9. Evaluation + optional schedule inclusion after practice (or standalone evaluation)
    asks_eval = any(
        p in t or p in c
        for p in (
            "bagaimana perasaan",
            "gimana perasaan",
            "bagaimana rasanya",
            "gimana rasanya",
            "apa yang mbak rasakan setelah",
            "apa yang kamu rasakan setelah",
            "apa yang ibu rasakan setelah",
            "apa yang bapak rasakan setelah",
            "apa yang mas rasakan setelah",
            "setelah mencoba",
            "setelah latihan",
        )
    )
    mentions_schedule = any(
        p in c
        for p in (
            "jadwal harian",
            "rencana jadwal",
            "masukkan ke jadwal",
            "masuk ke jadwal",
            "jadwal pagi",
            "jadwal sore",
            "jadwal setelah makan",
            "jadwal mandiri",
            "tulis di jadwal",
            "catat di jadwal",
        )
    )
    if asks_eval and (progress["attempts"] or progress["plan_agreed"] or mentions_schedule):
        if progress.get("willingness") == "declined":
            return f"Saya tadi belum siap mencoba, {addr}, jadi belum bisa menilai rasanya sekarang.", "hdr_declined", None
        progress["student_evaluated"] = True
        if mentions_schedule:
            if openness <= 30:
                progress["willingness"] = "declined"
                return f"Maaf, {addr}, saya masih ragu dan belum siap memasukkan ke jadwal sekarang.", "hdr_declined", None
            progress["plan_agreed"] = True
            return (
                f"Terima kasih, {addr}. Masih agak ragu sedikit, tapi saya merasa sedikit lebih tenang dan mau "
                f"memasukkan {cap['short_label']} ke rencana jadwal untuk dicoba nanti.",
                "hdr_student_evaluation",
                f"Rencana jadwal {sp}: {cap['label']} (discussed_not_performed)",
            )
        if progress["attempts"]:
            return (
                f"Masih agak canggung sedikit, {addr}, tapi saya merasa sedikit lebih lega dan mampu setelah mencoba menyebutkannya tadi.",
                "hdr_student_evaluation",
                None,
            )
        return (
            f"Saya belum mencobanya, {addr}, jadi belum tahu rasanya. Boleh kita pelan-pelan dulu?",
            "hdr_student_evaluation",
            None,
        )

    # 10. Verbal practice demonstration prompt
    prompting_practice = any(
        p in t or p in c
        for p in (
            "silakan coba",
            "coba sebutkan",
            "coba jelaskan urutannya",
            "coba praktikkan",
            "silakan praktikkan",
            "coba ucapkan",
            "silakan ucapkan",
            "coba peragakan",
            "coba lakukan langkah",
            "sebutkan langkahnya",
            "sebutkan urutan",
            "ucapkan contoh sapaan",
            "coba sapa",
            "mulai coba",
        )
    ) or (
        any(w in c for w in ("coba", "silakan", "yuk", "ayo"))
        and any(w in c for w in ("sebutkan", "praktikkan", "ucapkan", "peragakan", "sapa", "ulangi"))
    )
    offering_now = any(
        p in t or p in c
        for p in (
            "mau kita coba",
            "mau coba",
            "mau langsung coba",
            "mau latihan",
            "mau langsung latihan",
            "mau kita latih",
            "kita latihan",
            "mau mencoba",
            "bersedia latihan",
            "bersedia mencoba",
        )
    ) or (
        ("mau" in c or "bersedia" in c)
        and any(w in c for w in ("latihan", "latih", "mencoba"))
    )
    if prompting_practice and not offering_now:
        if progress.get("willingness") == "declined":
            return f"Maaf, {addr}, saya sudah bilang masih ragu dan belum siap mencoba sekarang.", "hdr_declined", None
        if progress["explanation_offered"] or progress["willingness"] == "willing":
            progress["attempts"].append("correct")
            return _demo_verbal_practice_line(sp, cap, addr), "hdr_attempt_correct", None
        progress["attempts"].append("incorrect")
        return (
            f"Eh... saya agak bingung mulai dari mana ya, {addr}. Boleh dijelaskan ulang langkahnya pelan-pelan?",
            "hdr_attempt_incorrect",
            None,
        )

    # 11. Explanation of steps + optional offer
    sp_step_cues = {
        "SP1": ("sprei", "lipat selimut", "melipat selimut", "tata bantal", "menata bantal", "langkah merapikan tempat tidur"),
        "SP2": ("lap meja", "mengelap", "rapikan barang", "sapu lantai", "menyapu lantai", "langkah merapikan meja", "langkah menyapu"),
        "SP3": ("buang sisa", "membuang sisa", "pakai sabun", "dengan sabun", "bilas bersih", "rak tirisan", "langkah mencuci"),
        "SP4": ("tulis satu hal positif", "menulis satu hal positif", "salam singkat", "manfaat rutinitas", "manfaat jadwal", "menyapa teman"),
    }
    explained = any(p in c for p in sp_step_cues.get(sp, ())) or (
        "langkah" in c and any(w in c for w in ("tempat tidur", "selimut", "meja", "sapu", "piring", "gelas", "catatan", "sapa"))
    )
    offered = offering_now or any(
        p in c
        for p in (
            "latih bersama",
            "kita latih",
            "mau saya bantu latih",
            "boleh kita coba",
            "coba pelan pelan",
        )
    )

    if explained and not offered:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        return _teachback_line(sp, cap, addr), "hdr_teachback", None

    if offered:
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return (
                f"Maaf, {addr}, saya masih malu dan takut salah. Belum siap mencoba sekarang.",
                "hdr_declined",
                None,
            )
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return (
                f"Baik, {addr}, saya mau coba latihan {cap['short_label']} pelan-pelan.",
                "hdr_willing",
                None,
            )
        return (
            f"Saya masih agak ragu, {addr}. Boleh jelaskan pelan-pelan dulu langkah {cap['short_label']} yang perlu saya coba?",
            "hdr_draft",
            None,
        )

    # 12. SP2-SP4 prior schedule evaluation (check BEFORE standalone schedule planning)
    asks_prior_schedule = sp in {"SP2", "SP3", "SP4"} and any(
        p in c
        for p in (
            "jadwal kemarin",
            "jadwal sebelumnya",
            "rencana kemarin",
            "rencana sebelumnya",
            "perkembangan rencana",
            "perkembangan jadwal",
            "kelanjutan rencana",
            "kegiatan pertama",
            "kegiatan sebelumnya",
            "kegiatan dari sesi sebelumnya",
            "tiga rencana",
            "dua rencana",
            "tempat tidur kemarin",
            "sudah dicoba kemarin",
        )
    )
    if asks_prior_schedule and openness > 30:
        progress["prior_schedule_evaluated"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"evaluasi_jadwal_sebelumnya"})
        return _prior_schedule_answer(sp, addr), "hdr_assessment", None

    # 13. Standalone schedule planning agreement
    if mentions_schedule and not asks_prior_schedule:
        progress["practice_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, saya masih ragu dan belum siap menyusun jadwal sekarang.", "hdr_declined", None
        progress["plan_agreed"] = True
        if progress["willingness"] == "none":
            progress["willingness"] = "willing"
        return (
            f"Baik, {addr}, saya setuju memasukkan {cap['short_label']} ke rencana jadwal untuk saya coba nanti, "
            f"dan ini memang baru rencana yang belum saya lakukan sekarang.",
            "hdr_plan",
            f"Rencana jadwal {sp}: {cap['label']} (discussed_not_performed)",
        )

    # 14. Low openness guarded fallback (after refusal/explanation/schedule checks)
    if openness <= 30:
        return f"Saya masih agak malu dan belum nyaman cerita banyak sekarang, {addr}. Bisa pelan-pelan dulu?", "guarded", None

    # 15. Positive aspects / capabilities identification (SP1) & next capability selection (SP2-SP4)
    asks_positive = any(
        p in c
        for p in (
            "aspek positif",
            "hal positif",
            "kemampuan",
            "kelebihan",
            "kegiatan apa yang bisa",
            "kegiatan sederhana apa",
            "masih bisa dilakukan",
            "masih sanggup",
            "bisa dilakukan di sini",
            "hal baik",
            "hobi",
            "potensi",
        )
    )
    asks_next_cap = sp in {"SP2", "SP3", "SP4"} and any(
        p in c
        for p in (
            "kemampuan kedua",
            "kemampuan ketiga",
            "kemampuan keempat",
            "kegiatan kedua",
            "kegiatan ketiga",
            "kegiatan keempat",
            "kegiatan selanjutnya",
            "kegiatan berikutnya",
            "mau latih apa",
            "mau kita latih",
            "pilih kegiatan",
        )
    )
    if asks_next_cap:
        dim = {"SP2": "pilihan_kemampuan_2", "SP3": "pilihan_kemampuan_3", "SP4": "pilihan_kemampuan_4"}[sp]
        progress["assessed"] = sorted(set(progress["assessed"]) | {dim})
        return (
            f"Kalau kegiatan berikutnya, mungkin saya bisa coba {cap['short_label']}, {addr}, "
            f"asalkan dibantu pelan-pelan ya.",
            "hdr_assessment",
            None,
        )
    if asks_positive:
        progress["positive_aspects_explored"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"aspek_positif"})
        return answers.get(
            "positive_aspects",
            f"Sebenarnya saya masih sanggup {cap['short_label']}, {addr}, cuma kadang ragu apa itu berarti.",
        ), "hdr_positive_aspects", None

    # 16. Core identity & HDR phenomenology assessment
    if any(p in t for p in ("siapa nama", "nama mbak", "nama ibu", "nama bapak", "nama anda", "perkenalkan")):
        return f"Nama saya {patient.get('name', 'Sari')}, {addr}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {patient.get('age', 27)} tahun, {addr}.", "profile", None

    if any(
        p in c
        for p in (
            "sejak kapan",
            "kenapa merasa",
            "mengapa merasa",
            "penyebab",
            "pencetus",
            "awal mula",
            "pekerjaan",
            "kerja",
            "latar belakang",
        )
    ):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pencetus_perasaan"})
        return answers.get(
            "trigger",
            f"Sejak diberhentikan dari pekerjaan enam bulan lalu, saya sering menyalahkan diri sendiri, {addr}.",
        ), "hdr_assessment", None

    if any(
        p in c
        for p in (
            "penilaian diri",
            "pandangan tentang diri",
            "tidak berguna",
            "merasa gagal",
            "harga diri",
            "tentang diri sendiri",
            "kekurangan",
            "menyalahkan diri",
            "keluhan",
        )
    ):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"penilaian_diri"})
        return answers.get(
            "self_evaluation",
            f"Saya sering merasa tidak berguna dan takut gagal setiap mau mencoba hal baru, {addr}.",
        ), "hdr_assessment", None

    if any(p in c for p in ("perasaan", "rasakan", "sedih", "malu", "minder", "takut", "cemas")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pencetus_perasaan"})
        return answers.get(
            "emotion",
            f"Saya merasa malu, sedih, dan khawatir merepotkan orang lain, {addr}.",
        ), "hdr_assessment", None

    if any(p in c for p in ("tidur", "lelah", "capek", "lesu", "istirahat")):
        return answers.get(
            "sleep",
            f"Kadang malam masih kepikiran rasa gagal, jadi bangun terasa agak lesu, {addr}.",
        ), "profile", None

    # 17. Realistic praise standalone / supportive / greeting / fallback
    if has_hdr_realistic_praise(text):
        return (
            f"Terima kasih, {addr}. Saya masih agak ragu, tapi senang rasanya usaha kecil saya diperhatikan.",
            "supportive",
            None,
        )

    if event == "supportive":
        return (
            f"Terima kasih sudah mau mendengarkan tanpa menghakimi, {addr}. Saya coba cerita pelan-pelan ya.",
            "supportive",
            None,
        )

    if any(p in c for p in ("gimana kabar", "bagaimana kabar", "apa kabar", "kabar mbak", "kabar ibu", "kabar bapak", "kabar kamu")):
        return (
            f"Kabar saya kurang begitu baik, {addr}. Masih sering merasa minder dan ragu dengan diri sendiri, tapi kita bisa ngobrol pelan-pelan.",
            "greeting",
            None,
        )

    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return f"Iya, selamat datang, {addr}. Maaf kalau saya agak pelan jawabnya, kita ngobrol pelan-pelan saja ya.", "greeting", None

    return (
        f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?",
        "clarification",
        None,
    )
