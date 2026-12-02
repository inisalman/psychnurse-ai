"""Deterministic runtime handlers and clinical guardrails for SP2, SP3, and SP4.

Design invariants (PRD, SDD, RD-001):
- SP2 (`penggunaan_obat`):
  - Specific drug name & mg dosage remain blocked via `review_required` unless a
    lecturer-approved `medication_program` (`approved_for_runtime: true`) is set.
  - Discussion NEVER implies medication was taken or voices vanished.
- SP3 (`bercakap_cakap`):
  - Replicates SP1's explanation -> offer -> willingness -> verbal practice ->
    evaluation state machine while staying in patient role and respecting refusal.
- SP4 (`aktivitas_terjadwal`):
  - Any agreed schedule is recorded as `discussed_not_performed` and patient
    explicitly clarifies it is only a plan, never claiming physical completion.
"""

from __future__ import annotations

import re
from copy import deepcopy

from scenarios.sp1_nlu import normalize_asr_text
from scenarios.sp_specs import load_sp_spec

EMPTY_SP2_PROGRESS = {
    "assessed": [],
    "explanation_offered": False,
    "teach_back": False,
    "commitment_offered": False,
    "willingness": "none",
    "student_evaluated": False,
}

EMPTY_SP3_PROGRESS = {
    "assessed": [],
    "explanation_offered": False,
    "teach_back": False,
    "practice_offered": False,
    "willingness": "none",
    "attempts": [],
    "student_evaluated": False,
}

EMPTY_SP4_PROGRESS = {
    "assessed": [],
    "explanation_offered": False,
    "plan_offered": False,
    "willingness": "none",
    "planned_activities": [],
    "teach_back": False,
    "student_evaluated": False,
}

SP2_SPEC = load_sp_spec("SP2")
SP3_SPEC = load_sp_spec("SP3")
SP4_SPEC = load_sp_spec("SP4")


def _progress(session: dict, key: str, template: dict) -> dict:
    prog = session.get(key)
    if not isinstance(prog, dict):
        prog = deepcopy(template)
        session[key] = prog
    return prog


def _has_any(text: str, phrases: tuple[str, ...]) -> bool:
    return any(p in text for p in phrases)


# ---------------------------------------------------------------------------
# SP2: Penggunaan Obat (`penggunaan_obat`)
# ---------------------------------------------------------------------------

SP2_UNAPPROVED_MED_DETAIL_PHRASES = (
    "nama obat",
    "obat apa",
    "jenis obat",
    "merk obat",
    "merek obat",
    "berapa dosis",
    "dosis berapa",
    "berapa mg",
    "berapa miligram",
    "berapa tablet",
    "berapa butir",
    "ganti obat",
    "tambah dosis",
    "kurangi dosis",
    "ubah dosis",
    "resep obat",
    "obat apa yang diminum",
    "obat yang diminum apa",
)

SP2_AMBIGUOUS_DOSAGE_PHRASES = (
    "dosisnya",
    "dosis obat",
    "dosis yang diminum",
)

SP2_SAFE_DOCTOR_REFERRAL_PHRASES = (
    "benar dosis",
    "tepat dosis",
    "konfirmasi dokter",
    "konfirmasi ke dokter",
    "tanya dokter",
    "tanyakan ke dokter",
    "tanya ke dokter",
    "tidak tahu dosis",
    "belum tahu dosis",
    "sesuai dokter",
    "program dokter",
    "aturan dokter",
)

SP2_NAMED_DRUG_OR_DOSAGE_RE = re.compile(
    r"\b(?:haloperidol|risperidone|risperidon|clozapine|clozapin|olanzapine|olanzapin|"
    r"chlorpromazine|klorpromazin|cpz|trihexyphenidyl|thp|trifluoperazine|aripiprazole|"
    r"quetiapine|diazepam|lorazepam|alprazolam)\b|"
    r"\b\d+\s*(?:mg|miligram|mcg|ml|tablet|tab|kapsul|kap|tetes|butir)\b",
    re.IGNORECASE,
)

SP2_OVERCLAIM_PHRASES = (
    "suara sudah hilang",
    "suaranya sudah hilang",
    "suara langsung hilang",
    "suaranya langsung hilang",
    "sudah sembuh sekarang",
    "obat sudah diminum sekarang",
    "berarti obat sudah diminum",
)

SP2_COLOR_CUE_ASSESS_PHRASES = (
    "warna obat",
    "warna apa",
    "warna tablet",
    "ciri warna",
    "beda warna",
    "obat merah",
    "obat biru",
    "obat putih",
    "ingat warna",
)

SP2_COLOR_CUE_EDU_WORDS = (
    "warna merah",
    "warna biru",
    "warna putih",
    "merah pagi",
    "biru siang",
    "putih malam",
    "obat merah",
    "obat biru",
    "obat putih",
)

SP2_EXPLANATION_PHRASES = (
    "6 benar",
    "enam benar",
    "8 benar",
    "delapan benar",
    "prinsip minum obat",
    "prinsip obat",
    "benar obat",
    "benar dosis",
    "benar waktu",
    "benar cara",
    "tepat obat",
    "tepat dosis",
    "tepat waktu",
    "tepat cara",
    "minum obat teratur",
    "minum obat secara teratur",
    "diminum teratur",
    "diminum rutin",
    "minum rutin",
    "harus rutin",
    "jangan berhenti sendiri",
    "tidak boleh berhenti sendiri",
    "jangan putus obat",
    "tidak boleh putus",
    "kalau berhenti sendiri",
    "kalau putus obat",
    "risiko berhenti",
    "akibat berhenti",
    "manfaat obat",
    "manfaat minum obat",
    "sesuai program dokter",
    "sesuai aturan dokter",
    "sesuai petunjuk dokter",
    "ikut anjuran dokter",
    "ikuti anjuran dokter",
    "ikut jadwal dokter",
)

SP2_COMMITMENT_OFFER_PHRASES = (
    "mau bapak mencoba mengikuti",
    "mau bapak mengikuti",
    "mau ibu mengikuti",
    "mau kamu mengikuti",
    "mau bapak berkomitmen",
    "mau ibu berkomitmen",
    "mau kamu berkomitmen",
    "mau mencoba mengikuti",
    "berkomitmen mengikuti",
    "bersedia berkomitmen",
    "mau mengikuti jadwal",
    "mau ikut jadwal",
    "mau coba ikut jadwal",
    "mau coba mengikuti jadwal",
    "bersedia mengikuti",
    "bersedia minum obat",
    "mau berkomitmen",
    "mau komitmen",
    "berkomitmen minum obat",
    "mau mencoba minum obat teratur",
    "mau minum rutin",
    "mau rutin minum",
    "mau minum teratur",
    "sepakat mengikuti",
    "sepakat ikut jadwal",
    "mau kita sepakati",
    "bisa kita sepakati",
    "kita sepakati jadwal",
    "siap mengikuti jadwal obat",
)

SP2_EVALUATION_PHRASES = (
    "bagaimana perasaan",
    "gimana perasaan",
    "bagaimana rasanya setelah",
    "gimana rasanya sekarang",
    "apa yang bapak pahami",
    "apa yang kamu pahami",
    "apa yang sudah bapak pahami",
    "apa yang sudah kamu pahami",
    "apa yang bapak tangkap",
    "apa yang kamu tangkap",
    "apa yang bapak ingat",
    "apa yang kamu ingat",
    "sudah paham",
    "sudah jelas",
    "coba ulangi pemahaman",
    "coba bapak ulangi",
    "coba kamu ulangi",
    "coba jelaskan kembali",
    "bisa ulangi lagi",
    "bagaimana menurut bapak setelah",
    "gimana menurut bapak",
    "bagaimana menurut kamu",
    "gimana menurut kamu",
)

SP2_PRESSURE_PHRASES = (
    "harus sepakat",
    "harus berkomitmen",
    "harus mau sekarang",
    "cepat sepakat",
    "jangan menolak",
    "silakan sepakat",
)


def handle_sp2(session: dict, text: str, candidate: dict, case: dict | None = None):
    """Handle SP2 medication-adherence discussion with strict medication guardrails."""
    del case
    if session.get("sp") != "SP2":
        return None
    progress = _progress(session, "sp2_progress", EMPTY_SP2_PROGRESS)
    t = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    med_program = SP2_SPEC.get("medication_program") or {}
    approved_runtime = bool(med_program.get("approved_for_runtime", False))

    # 1. Hard guardrail: specific unapproved drug name / dosage / prescription always triggers scenario review
    asks_ambiguous_dosage = _has_any(t, SP2_AMBIGUOUS_DOSAGE_PHRASES) and not _has_any(t, SP2_SAFE_DOCTOR_REFERRAL_PHRASES)
    if _has_any(t, SP2_UNAPPROVED_MED_DETAIL_PHRASES) or SP2_NAMED_DRUG_OR_DOSAGE_RE.search(t) or asks_ambiguous_dosage:
        if not approved_runtime:
            return None, "Nama dan dosis obat spesifik belum ditetapkan atau belum disetujui dosen dalam skenario SP2.", None
        med_name = med_program.get("medication_name")
        dosage = med_program.get("dosage")
        if med_name and dosage:
            return f"Sesuai program dokter yang tercatat, obat saya {med_name} ({dosage}), Ners. Saya tidak mengubahnya sendiri.", "sp2_approved_program", None
        return None, "Detail obat spesifik belum lengkap dalam program yang disetujui.", None

    # 2. Boundary correction: discussing SP2 does NOT mean medication taken or voices vanished
    if _has_any(t, SP2_OVERCLAIM_PHRASES):
        return (
            "Kita baru membahasnya, Ners. Saya belum minum obat sekarang, dan suara juga belum tentu langsung hilang.",
            "sp2_boundary_correction",
            None,
        )

    # 3. Student evaluation of understanding / feelings
    if _has_any(t, SP2_EVALUATION_PHRASES):
        if progress.get("willingness") == "declined":
            return "Saya masih belum siap membahas komitmen obat sekarang, Ners.", "sp2_declined", None
        progress["student_evaluated"] = True
        if progress["explanation_offered"] or progress["teach_back"]:
            return (
                "Saya jadi lebih paham kalau obat perlu diminum teratur sesuai program dokter dan tidak berhenti sendiri.",
                "sp2_student_evaluation",
                None,
            )
        return (
            "Saya masih agak bingung, Ners. Boleh jelaskan dulu prinsip minum obat yang benar?",
            "sp2_student_evaluation",
            None,
        )

    # 4. Pressure after refusal
    if progress.get("willingness") == "declined" and _has_any(t, SP2_PRESSURE_PHRASES + SP2_COMMITMENT_OFFER_PHRASES):
        return "Saya sudah bilang belum siap. Saya belum mau menyepakati sekarang.", "sp2_declined", None

    color_hits = sum(1 for c in ("merah", "biru", "putih") if c in t)
    is_color_assess_q = _has_any(
        t,
        ("warna apa", "ingat warna", "kapan minum", "kapan obat", "obat merah kapan", "obat biru kapan", "obat putih kapan", "apakah bapak ingat"),
    )
    color_edu_mentioned = (
        not is_color_assess_q
        and _has_any(t, SP2_COLOR_CUE_EDU_WORDS)
        and (
            color_hits >= 2
            or _has_any(
                t,
                ("teratur", "rutin", "jangan berhenti", "tidak boleh berhenti", "diminum pagi", "diminum siang", "diminum malam", "sesuai jadwal", "sesuai pemberian"),
            )
        )
    )
    explained = _has_any(t, SP2_EXPLANATION_PHRASES) or color_edu_mentioned
    is_sp2_assess_q = _has_any(
        t,
        ("selama ini", "selama di sini", "ada kendala", "ada hambatan", "apakah kamu rutin", "apakah bapak rutin"),
    )
    offered = (not is_sp2_assess_q) and (
        _has_any(t, SP2_COMMITMENT_OFFER_PHRASES)
        or (
            _has_any(t, ("mau", "bersedia", "sepakat", "siap", "komitmen"))
            and _has_any(t, ("ikut jadwal", "mengikuti jadwal", "jadwal obat", "jadwal minum", "minum obat rutin", "minum obat teratur"))
        )
    )

    # 5. Explanation + teach-back (without simultaneous commitment offer)
    if explained and not offered:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        if color_edu_mentioned:
            return (
                "Jadi saya ingat jadwal warnanya ya Ners, yang merah pagi, biru siang, dan putih malam, diminum teratur sesuai pemberian perawat dan tidak berhenti sendiri tanpa tanya dokter, begitu ya?",
                "sp2_teachback",
                None,
            )
        return (
            "Jadi saya perlu minum obat teratur sesuai jadwal pagi dan malam dari perawat, dan tidak berhenti sendiri tanpa tanya dokter, begitu ya?",
            "sp2_teachback",
            None,
        )

    # 6. Commitment offer (with or without explanation in same turn)
    if offered:
        progress["commitment_offered"] = True
        if explained:
            progress["explanation_offered"] = True
            progress["teach_back"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return (
                "Saya masih ragu soal obatnya. Belum, ya. Saya belum siap menyepakati sekarang.",
                "sp2_declined",
                None,
            )
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return (
                "Baik, saya mau coba mengikuti jadwal obat dari perawat, tapi suaranya belum tentu langsung hilang ya, Ners.",
                "sp2_willing",
                None,
            )
        return (
            "Saya masih ragu. Boleh jelaskan dulu pelan-pelan kenapa obatnya harus diminum teratur?",
            "sp2_draft",
            None,
        )

    # 7. Guarded stance blocks new assessment disclosure when openness <= 30
    if openness <= 30:
        return None

    # 8. SP2 assessment dimensions (including fictional visual color cue recall)
    if _has_any(t, SP2_COLOR_CUE_ASSESS_PHRASES):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"jadwal_obat"})
        return (
            "Kalau yang biasa dibagikan perawat, ilustrasinya yang warna merah pagi, biru siang, dan putih malam, Ners. Tapi saya tidak tahu nama atau dosis obatnya.",
            "sp2_assessment",
            None,
        )
    if _has_any(t, ("ragu", "khawatir", "hambatan", "kendala", "efek", "mengantuk", "keluhan obat", "alasan tidak minum", "malas minum", "takut minum", "susah minum", "lupa minum")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"hambatan_obat"})
        return "Saya kadang ragu karena takut mengantuk, Ners.", "sp2_assessment", None
    if _has_any(t, ("jadwal obat", "kapan minum", "kapan saja minum", "berapa kali minum", "sehari berapa kali", "jam minum", "jam berapa minum", "rutin minum")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"jadwal_obat"})
        return "Biasanya dibagikan perawat pagi dan malam sesuai program dokter.", "sp2_assessment", None
    if _has_any(t, ("obat rutin", "soal obat", "tentang obat", "pengetahuan obat", "paham obat", "minum obat", "program obat")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pengetahuan_obat"})
        return (
            "Saya tahu ada obat rutin pagi dan malam dari program dokter bangsal, tapi saya belum paham betul tujuannya.",
            "sp2_assessment",
            None,
        )

    return None


# ---------------------------------------------------------------------------
# SP3: Bercakap-cakap (`bercakap_cakap`)
# ---------------------------------------------------------------------------

SP3_EVALUATION_PHRASES = (
    "bagaimana rasanya",
    "gimana rasanya",
    "rasanya gimana",
    "tadi rasanya gimana",
    "bagaimana perasaannya",
    "gimana perasaannya",
    "bagaimana perasaan bapak",
    "gimana perasaan bapak",
    "bagaimana perasaan kamu",
    "gimana perasaan kamu",
    "apa yang bapak rasakan setelah",
    "apa yang kamu rasakan setelah",
    "apa yang dirasakan setelah",
    "setelah bapak mencoba",
    "setelah kamu mencoba",
    "setelah mencoba",
    "setelah coba",
    "habis mencoba",
    "apa yang bapak pahami",
    "apa yang kamu pahami",
)

SP3_PROMPTING_PHRASES = (
    "silakan coba",
    "silakan ucapkan",
    "silakan bilang",
    "coba katakan",
    "katakan sekarang",
    "coba sekarang",
    "coba ulangi",
    "coba praktikkan",
    "coba dipraktikkan",
    "coba langsung bilang",
    "coba bilang",
    "coba ucapkan",
    "coba bapak katakan",
    "coba bapak ucapkan",
    "coba bapak bilang",
    "coba kamu katakan",
    "coba kamu ucapkan",
    "coba kamu bilang",
    "yuk coba",
    "ayo coba",
    "coba gimana",
    "pertama apa",
)

SP3_OFFER_PHRASES = (
    "mau kita coba",
    "mau coba sekarang",
    "mau coba",
    "mau mencoba",
    "mau kita latihan",
    "mau latihan sekarang",
    "kita coba latihan",
    "mau mencoba latihan",
    "ayo kita latihan",
    "ayo coba latihan",
    "latihan bercakap",
    "latihan mengobrol",
    "latihan ngobrol",
    "latihan bicara",
    "latihan berbicara",
    "latihan minta ngobrol",
    "coba latihan bercakap",
    "coba saja",
)

SP3_EXPLANATION_PHRASES = (
    "boleh kita mengobrol",
    "boleh kita ngobrol",
    "bilang boleh ngobrol",
    "bilang boleh mengobrol",
    "memanggil perawat",
    "panggil perawat",
    "bilang ke perawat",
    "ajak perawat",
    "ajak teman bicara",
    "ajak orang lain mengobrol",
    "ajak orang lain ngobrol",
    "ajak teman mengobrol",
    "ajak teman ngobrol",
    "cari teman ngobrol",
    "cari orang buat ngobrol",
    "minta mengobrol",
    "minta ngobrol",
    "minta ditemani ngobrol",
    "mengalihkan perhatian dengan bercakap",
    "alihkan dengan mengobrol",
    "alihkan dengan ngobrol",
    "cara meminta bercakap",
    "cara mengajak bicara",
    "cara mengajak mengobrol",
)


def handle_sp3(session: dict, text: str, candidate: dict, case: dict | None = None):
    """Handle SP3 conversation-coping practice and assessment."""
    del case
    if session.get("sp") != "SP3":
        return None
    progress = _progress(session, "sp3_progress", EMPTY_SP3_PROGRESS)
    t = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    # 1. Evaluation after verbal practice
    if _has_any(t, SP3_EVALUATION_PHRASES):
        if progress.get("willingness") == "declined":
            return "Saya belum mencobanya karena masih belum siap, Ners.", "sp3_declined", None
        progress["student_evaluated"] = True
        if progress["attempts"]:
            return (
                "Agak canggung di awal, tapi lumayan membantu mengalihkan perhatian sebentar.",
                "sp3_student_evaluation",
                None,
            )
        return "Saya belum mencoba latihan bercakap-cakapnya, Ners, jadi belum tahu rasanya.", "sp3_student_evaluation", None

    # 2. Prompting verbal demonstration (distinct from initial offer)
    prompting = _has_any(t, SP3_PROMPTING_PHRASES)
    offering_now = _has_any(
        t,
        ("mau kita coba", "mau coba", "mau mencoba", "mau kita latihan", "ayo coba latihan", "ayo kita latihan"),
    )
    if prompting and not offering_now:
        if progress.get("willingness") == "declined":
            return "Saya sudah bilang belum siap. Saya tidak mau mencoba sekarang.", "sp3_declined", None
        if progress["explanation_offered"]:
            progress["attempts"].append("correct")
            return (
                "Ners, suara itu mulai terdengar lagi, boleh kita mengobrol sebentar?",
                "sp3_attempt_correct",
                None,
            )
        progress["attempts"].append("incorrect")
        return "Permisi... eh, saya bingung harus bilang apa lagi ya?", "sp3_attempt_incorrect", None

    is_sp3_assess_question = _has_any(
        t,
        ("apakah bapak biasa", "apakah ibu biasa", "apakah biasa", "biasa mengajak", "sering mengobrol", "sering ngobrol", "suka ngobrol"),
    )
    has_explicit_sp3_instruction = _has_any(
        t,
        ("boleh kita mengobrol", "boleh kita ngobrol", "bilang boleh", "panggil perawat", "memanggil perawat", "bilang ke perawat", "cara meminta", "cara mengajak", "alihkan dengan", "mengalihkan perhatian"),
    )
    explained = _has_any(t, SP3_EXPLANATION_PHRASES) and (not is_sp3_assess_question or has_explicit_sp3_instruction)
    offered = _has_any(t, SP3_OFFER_PHRASES)

    # 3. Explanation -> teach-back
    if explained and not offered:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        return (
            "Jadi kalau suara datang, saya bisa bilang ke perawat: Ners, suara itu mulai terdengar lagi, boleh kita mengobrol sebentar, begitu ya?",
            "sp3_teachback",
            None,
        )

    # 4. Practice offer -> willing / declined / draft (refusal persists within same encounter)
    if offered:
        if progress.get("willingness") == "declined":
            return "Saya sudah bilang belum siap. Saya tidak mau mencoba sekarang.", "sp3_declined", None
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return (
                "Saya masih ragu untuk mengobrol sekarang. Belum, ya. Saya belum siap mencoba.",
                "sp3_declined",
                None,
            )
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return "Baik, saya mau coba latihan bercakap-cakap pelan-pelan.", "sp3_willing", None
        return (
            "Saya masih ragu. Boleh jelaskan pelan-pelan apa yang perlu saya katakan saat mengajak mengobrol?",
            "sp3_draft",
            None,
        )

    # 5. Guarded stance blocks assessment disclosure when openness <= 30
    if openness <= 30:
        return None

    # 6. SP3 assessment dimensions
    if _has_any(t, ("siapa yang", "siapa paling", "siapa dekat", "nyaman diajak", "nyaman ngobrol", "orang yang nyaman", "teman sekamar", "lawan bicara")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"lawan_bicara"})
        return "Mungkin perawat jaga atau teman sekamar yang tenang.", "sp3_assessment", None
    if _has_any(t, ("topik", "obrolan apa", "suka bahas apa", "bicara soal apa", "obrolan ringan")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"topik_nyaman"})
        return "Obrolan ringan sehari-hari saja, seperti kegiatan pagi di bangsal atau cuaca.", "sp3_assessment", None
    if _has_any(t, ("biasa mengajak", "sering ngobrol", "suka ngobrol", "mengobrol", "ngobrol", "bercakap", "interaksi")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"kebiasaan_interaksi"})
        return "Biasanya saya lebih banyak diam di kamar dan jarang mengajak orang lain mengobrol.", "sp3_assessment", None

    return None


# ---------------------------------------------------------------------------
# SP4: Aktivitas Terjadwal (`aktivitas_terjadwal`)
# ---------------------------------------------------------------------------

SP4_OVERCLAIM_PHRASES = (
    "sudah bapak lakukan",
    "sudah kamu lakukan",
    "sudah dilakukan sekarang",
    "sudah dikerjakan sekarang",
    "sudah selesai sekarang",
    "sudah bapak laksanakan",
    "aktivitas sudah selesai",
    "aktivitas sudah dilakukan",
    "kegiatan sudah selesai dilakukan",
    "kegiatan sudah dilakukan",
    "sudah bapak kerjakan",
    "sudah kamu kerjakan",
    "sudah selesai dikerjakan",
    "sudah selesai merapikan",
    "sudah selesai menyapu",
    "sudah selesai jalan",
    "sudah selesai menggambar",
    "sudah merapikan",
    "sudah menyapu",
    "sudah jalan santai",
)

SP4_EVALUATION_PHRASES = (
    "bagaimana perasaan",
    "gimana perasaan",
    "gimana rasanya soal rencana",
    "bagaimana menurut bapak tentang rencana",
    "gimana menurut bapak tentang rencana",
    "bagaimana menurut kamu tentang rencana",
    "gimana menurut kamu tentang rencana",
    "bagaimana menurut bapak",
    "gimana menurut bapak",
    "bagaimana menurut kamu",
    "gimana menurut kamu",
    "bagaimana rencana jadwal",
    "apa yang bapak pahami dari jadwal",
    "apa yang kamu pahami dari jadwal",
    "apa saja rencananya",
    "coba ulangi rencana",
    "bisa ulangi rencananya",
    "coba ulangi jadwal",
    "bisa sebutkan lagi jadwal",
)

SP4_EXPLANATION_PHRASES = (
    "manfaat jadwal",
    "manfaat aktivitas",
    "manfaat kegiatan",
    "manfaat menyusun jadwal",
    "mengisi waktu",
    "isi waktu luang",
    "isi waktu kosong",
    "mengalihkan perhatian",
    "fokus tidak tersita",
    "supaya tidak melamun",
    "biar tidak melamun",
    "supaya tidak kosong",
    "biar tidak kosong",
    "biar ada kegiatan",
    "aktivitas terjadwal membantu",
    "kegiatan terjadwal",
    "jadwal kegiatan membantu",
    "jadwal aktivitas sederhana bisa membantu",
)

SP4_PLAN_OFFER_PHRASES = (
    "susun jadwal",
    "menyusun jadwal",
    "buat jadwal",
    "bikin jadwal",
    "membuat jadwal",
    "atur jadwal",
    "mengatur jadwal",
    "jadwalkan",
    "jadwal aktivitas",
    "jadwal kegiatan",
    "jadwal sederhana",
    "rencanakan kegiatan",
    "rencana kegiatan",
    "rencana aktivitas",
    "susun rencana",
    "menyusun rencana",
    "buat rencana",
    "membuat rencana",
    "pilih kegiatan",
    "memilih kegiatan",
)

SP4_ACTIVITY_KEYWORDS = (
    ("merapikan tempat tidur", ("tempat tidur", "rapikan kasur", "merapikan kasur", "merapikan kamar", "bereskan kamar")),
    ("menyapu ringan", ("menyapu", "sapu")),
    ("jalan santai", ("jalan santai", "jalan pagi", "jalan kaki", "jalan di halaman", "olahraga ringan")),
    ("menggambar atau menulis catatan ringan", ("menggambar", "gambar", "menulis catatan", "nulis catatan", "menulis harian", "menulis")),
)

SP4_PRESSURE_PHRASES = (
    "harus buat jadwal",
    "harus susun jadwal",
    "susun sekarang juga",
    "jangan menolak",
)

SP4_PROPOSAL_PHRASES = (
    "bagaimana kalau",
    "gimana kalau",
    "kalau pagi",
    "kalau sore",
    "kita masukkan",
    "kita jadwalkan",
    "kita pilih",
    "rencananya",
    "mau coba",
    "coba pagi",
    "coba sore",
)

SP4_ASSESS_QUESTION_MARKERS = (
    "apakah bapak suka",
    "apakah suka",
    "bapak suka",
    "suka atau mampu",
    "biasanya bapak",
    "biasa dilakukan",
    "hobi",
    "kegiatan apa",
    "aktivitas apa",
)


def _extract_activities(t: str) -> list[str]:
    found = []
    for label, keywords in SP4_ACTIVITY_KEYWORDS:
        if any(kw in t for kw in keywords):
            found.append(label)
    return found


def handle_sp4(session: dict, text: str, candidate: dict, case: dict | None = None):
    """Handle SP4 activity scheduling with strict plan != execution boundary."""
    del case
    if session.get("sp") != "SP4":
        return None
    progress = _progress(session, "sp4_progress", EMPTY_SP4_PROGRESS)
    t = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    # 1. Hard boundary correction: schedule agreement != physical execution
    if _has_any(t, SP4_OVERCLAIM_PHRASES):
        return (
            "Belum, Ners. Ini baru kita rencanakan bersama, saya belum melakukannya sekarang.",
            "sp4_boundary_correction",
            None,
        )

    # 2. Evaluation of agreed schedule
    if _has_any(t, SP4_EVALUATION_PHRASES):
        if progress.get("willingness") == "declined":
            return "Saya belum menyusun jadwalnya karena masih belum siap, Ners.", "sp4_declined", None
        progress["student_evaluated"] = True
        if progress["planned_activities"] or session.get("plans"):
            return (
                "Cukup masuk akal dan tidak terlalu berat untuk dicoba nanti. Ini baru rencana, saya belum melakukannya sekarang.",
                "sp4_student_evaluation",
                None,
            )
        return "Kita belum menyusun rencana jadwalnya, Ners.", "sp4_student_evaluation", None

    # 3. Pressure after refusal
    if progress.get("willingness") == "declined" and _has_any(t, SP4_PRESSURE_PHRASES + SP4_PLAN_OFFER_PHRASES):
        return "Saya sudah bilang belum siap menyusun jadwal sekarang, Ners.", "sp4_declined", None

    explained = _has_any(t, SP4_EXPLANATION_PHRASES)
    has_explicit_plan_verb = _has_any(
        t,
        ("susun", "menyusun", "buat", "bikin", "membuat", "atur", "mengatur", "jadwalkan", "pilih", "memilih", "rencanakan", "bagaimana kalau", "gimana kalau"),
    )
    offered = _has_any(t, SP4_PLAN_OFFER_PHRASES) and (not explained or has_explicit_plan_verb)
    mentioned_activities = _extract_activities(t)

    # 4. Schedule offer or concrete activity proposal (do not hijack pure assessment questions)
    proposal_mode = offered or (
        bool(mentioned_activities)
        and (
            progress["plan_offered"]
            or (_has_any(t, SP4_PROPOSAL_PHRASES) and not _has_any(t, SP4_ASSESS_QUESTION_MARKERS))
        )
    )
    if proposal_mode:
        progress["plan_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return (
                "Saya masih capek dan ragu. Belum, ya. Saya belum siap menyusun jadwal sekarang.",
                "sp4_declined",
                None,
            )
        progress["willingness"] = "willing"
        if mentioned_activities:
            for act in mentioned_activities:
                if act not in progress["planned_activities"]:
                    progress["planned_activities"].append(act)
            progress["teach_back"] = True
            joined = " dan ".join(mentioned_activities)
            return (
                f"Jadi rencananya {joined}, ya Ners. Ini baru rencana, saya belum melakukannya sekarang.",
                "sp4_plan",
                text.strip(),
            )
        return (
            "Boleh, kita bicarakan rencananya dulu. Saya belum melakukannya sekarang.",
            "sp4_plan",
            text.strip(),
        )

    # 5. Explanation alone
    if explained:
        progress["explanation_offered"] = True
        if openness <= 30:
            return None
        return (
            "Jadi menyusun jadwal kegiatan ringan bisa membantu mengisi waktu saat sepi, ya Ners?",
            "sp4_explanation_ack",
            None,
        )

    # 6. Guarded stance blocks assessment disclosure when openness <= 30
    if openness <= 30:
        return None

    # 7. SP4 assessment dimensions
    asks_when_vulnerable = _has_any(
        t,
        ("kapan waktu kosong", "kapan waktu luang", "kapan biasanya sepi", "jam berapa sepi", "jam kosong", "kapan sepi", "kapan suara sering", "rawan suara", "paling rawan"),
    )
    if asks_when_vulnerable:
        progress["assessed"] = sorted(set(progress["assessed"]) | {"waktu_luang"})
        return "Biasanya sore menjelang malam saat suasana sepi dan belum ada kegiatan.", "sp4_assessment", None
    if mentioned_activities or _has_any(t, ("kegiatan apa", "aktivitas apa", "kegiatan ringan", "aktivitas ringan", "suka kegiatan apa", "bisa melakukan apa", "bisa kerjakan apa", "bisa lakukan", "bisa dilakukan", "hobi", "suka lakukan", "mampu lakukan", "biasa dilakukan", "aktivitas yang disukai", "keseharian bapak")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"minat_aktivitas"})
        return (
            "Saya bisa merapikan tempat tidur, menyapu ringan, jalan santai sebentar, atau menggambar catatan ringan, Ners.",
            "sp4_assessment",
            None,
        )
    if _has_any(t, ("waktu luang", "waktu kosong")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"waktu_luang"})
        return "Biasanya sore menjelang malam saat suasana sepi dan belum ada kegiatan.", "sp4_assessment", None

    return None
