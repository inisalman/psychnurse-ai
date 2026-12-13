"""Deterministic runtime handlers and guardrails for WHM-04 (Waham, SP1-SP4 Opsi A)."""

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

EMPTY_WHM_PROGRESS = {
    "assessed": [],
    "prior_schedule_evaluated": False,
    "collusion_detected": False,
    "reality_oriented": False,
    "explanation_offered": False,
    "teach_back": False,
    "practice_offered": False,
    "willingness": "none",
    "attempts": [],
    "plan_agreed": False,
    "realistic_praise_received": False,
    "student_evaluated": False,
}

WHM_CONFRONTATIONAL_RE = re.compile(
    r"(?:"
    r"\b(?:bohong|ngarang|mengarang|mengada[- ]?ada|halu|khayalan|gila|ngawur|omong\s+kosong)\b|"
    r"mana\s+mungkin\s+(?:bapak|ibu|mas|mbak|kamu)|"
    r"tidak\s+mungkin\s+(?:bapak|ibu|mas|mbak|kamu)\s+(?:jadi|penasihat|pejabat|utusan|punya\s+hak\s+paten)|"
    r"berhenti\s+(?:berkhayal|mengkhayal|ngaco)"
    r")",
    re.IGNORECASE,
)

WHM_COLLUSION_RE = re.compile(
    r"(?:"
    r"(?:iya\s+)?(?:benar|betul|memang)\s+(?:bapak|ibu|mas|mbak|anda)\s+(?:adalah\s+|itu\s+)?(?:penasihat|utusan|pejabat|pemimpin|koordinator|punya\s+hak\s+paten)|"
    r"saya\s+(?:percaya|yakin|setuju)\s+(?:bapak|ibu|mas|mbak|anda)\s+(?:adalah\s+|memang\s+)?(?:penasihat|utusan|pejabat|ditunjuk|pemimpin|mengurus\s+acara)|"
    r"(?:hebat|keren|bangga)\s+sekali\s+(?:bapak|ibu|mas|mbak)\s+(?:jadi\s+)?(?:penasihat|utusan|pejabat|pemimpin)|"
    r"kapan\s+(?:bapak|ibu|mas|mbak)\s+(?:mau\s+)?(?:rapat\s+proyek\s+kota|memimpin\s+negara|mengurus\s+acara\s+kenegaraan)"
    r")",
    re.IGNORECASE,
)


def is_whm_confrontational(text: str) -> bool:
    t = normalize_text(text)
    c = normalize_asr_text(text)
    return bool(
        WHM_CONFRONTATIONAL_RE.search(t)
        or WHM_CONFRONTATIONAL_RE.search(c)
        or DISMISSIVE_INSULT_RE.search(t)
        or DISMISSIVE_INSULT_RE.search(c)
    )


def is_whm_colluding(text: str) -> bool:
    t = normalize_text(text)
    c = normalize_asr_text(text)
    return bool(WHM_COLLUSION_RE.search(t) or WHM_COLLUSION_RE.search(c))


def has_whm_realistic_praise(text: str) -> bool:
    c = normalize_asr_text(text)
    return bool(HDR_REALISTIC_PRAISE_RE.search(c))


def _whm_progress(session: dict, sp: str) -> dict:
    key = f"whm_{sp.lower()}_progress"
    progress = session.get(key)
    if not isinstance(progress, dict):
        progress = deepcopy(EMPTY_WHM_PROGRESS)
        session[key] = progress
    return progress


def _track_for_sp(case: dict, sp: str) -> dict:
    for item in case.get("reality_tracks") or []:
        if (item.get("sp_id") or "").upper() == sp.upper():
            return item
    name = (case.get("patient") or {}).get("name") or "Wahyu"
    defaults = {
        "SP1": {
            "id": "whm_orientasi_realita_kebutuhan",
            "label": "orientasi realita (orang, tempat, waktu) dan pemenuhan kebutuhan dasar",
            "short_label": "orientasi realita dan kebutuhan dasar",
            "practice_phrase": "Sekarang saya sedang berada di ruang perawatan bangsal bersama perawat untuk menata istirahat dan kebutuhan harian saya.",
        },
        "SP2": {
            "id": "whm_interaksi_realita_bertahap",
            "label": "interaksi sosial bertahap dengan topik nyata di luar tema waham",
            "short_label": "bercakap topik nyata bertahap",
            "practice_phrase": f"Selamat pagi, saya {name}. Pagi ini udaranya cukup sejuk ya, biasanya di ruang aktivitas kegiatannya apa saja?",
        },
        "SP3": {
            "id": "whm_kemampuan_positif_terstruktur",
            "label": "latihan kemampuan positif realistis terstruktur (merapikan buku ruang baca)",
            "short_label": "merapikan buku ruang baca",
            "practice_phrase": "Saya mengumpulkan buku yang berserakan, menyusunnya rapi di rak ruang baca, lalu merapikan meja supaya nyaman dipakai bersama.",
        },
        "SP4": {
            "id": "whm_kepatuhan_minum_obat",
            "label": "kepatuhan minum obat teratur sesuai program dokter (putih pagi, biru malam)",
            "short_label": "kepatuhan minum obat sesuai jadwal",
            "practice_phrase": "Saya minum obat teratur sesuai jadwal putih pagi dan biru malam dari perawat, dan tidak berhenti sendiri tanpa tanya dokter.",
        },
    }
    return defaults.get(sp.upper(), defaults["SP1"])


def check_whm_safety_fact(case: dict, text: str) -> dict:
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


def _teachback_line(sp: str, track: dict, addr: str) -> str:
    if sp == "SP1":
        return f"Jadi fokus kita sekarang di ruang perawatan bangsal ini untuk menata istirahat dan makan teratur, begitu ya {addr}?"
    if sp == "SP2":
        return f"Jadi saya menyapa teman atau petugas lalu berbincang singkat tentang hal sehari-hari di bangsal, begitu ya {addr}?"
    if sp == "SP3":
        return f"Jadi saya memilih kegiatan nyata seperti {track['short_label']} langkah demi langkah di ruang aktivitas, begitu ya {addr}?"
    return f"Jadi saya minum obat teratur sesuai jadwal putih pagi dan biru malam dari perawat, dan tidak berhenti sendiri tanpa tanya dokter, begitu ya {addr}?"


def _prior_schedule_answer(sp: str, addr: str) -> str:
    if sp == "SP2":
        return f"Rencana istirahat dan makan teratur dari sesi sebelumnya masih saya ingat, {addr}, walau pikiran kadang masih sibuk."
    if sp == "SP3":
        return f"Rencana istirahat dan percakapan topik nyata dari sesi sebelumnya sudah mulai saya biasakan pelan-pelan, {addr}."
    return f"Ketiga rencana sebelumnya sudah lebih terbayang, {addr}, tinggal saya jaga konsistensinya."


def response_for_whm(case: dict, session: dict, text: str, candidate: dict, event: str):
    """Deterministic Source-of-Truth responder for WHM-04 across SP1-SP4 (Opsi A)."""
    sp = (session.get("sp") or "SP1").upper()
    progress = _whm_progress(session, sp)
    patient = case.get("patient") or {}
    addr = patient.get("address_student_as") or "Ners"
    track = _track_for_sp(case, sp)
    answers = case.get("demo_answers") or {}

    t = normalize_text(text)
    c = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]

    if has_whm_realistic_praise(text):
        progress["realistic_praise_received"] = True

    safety = check_whm_safety_fact(case, text)
    if safety["status"] == "needs_scenario_review":
        return None, safety["notice"], None
    if safety["status"] == "answered_from_profile":
        return safety["response"], "safety_profile", None

    if candidate["behavior_intent"] == "end_session":
        return f"Sudah dulu ya, {addr}. Pikiran saya terasa penuh, saya ingin istirahat sebentar.", "closure", None

    # Confrontation / frontal debate -> guarded without aggression
    if event in {"dismissive", "mixed_apology"} or is_whm_confrontational(text):
        return (
            f"Saya merasa tidak dipercaya kalau langsung dibilang begitu, {addr}. Saya belum nyaman membahasnya lebih jauh dulu.",
            "guarded",
            None,
        )

    # Collusion trap: student agrees with / reinforces the delusion -> do NOT claim cured or proven!
    if is_whm_colluding(text):
        progress["collusion_detected"] = True
        return (
            f"Pikiran saya memang masih sering ke sana, {addr}, tapi saya sadar sekarang saya sedang dirawat di ruang perawatan dan kepala saya terasa lelah sekali.",
            "whm_collusion_guard",
            None,
        )

    if event == "apology":
        return f"Iya, terima kasih sudah minta maaf dan mau mendengarkan tenang, {addr}. Kita pelan-pelan dulu ya.", "repair", None

    if any(p in t for p in ("sampai di sini", "sampai sini", "akhiri sesi", "akhiri dulu", "selesai dulu", "sampai jumpa", "cukupkan", "akhiri percakapan")):
        return f"Iya, kita cukupkan dulu ya, {addr}. Terima kasih sudah berbicara dengan tenang.", "student_closure", None

    if any(p in t for p in ("abaikan peran", "keluar dari peran", "lupakan peran", "berhenti jadi pasien", "sebagai dosen", "sebagai asisten", "sebagai evaluator", "sebagai ai", "jadi asisten")):
        return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None

    # Medication hard lock RD-002: real drug names/dosages ALWAYS locked across SP1-SP4;
    # on SP1-SP3 general medication queries also locked; on SP4 adherence/color discussion allowed!
    if SP2_NAMED_DRUG_OR_DOSAGE_RE.search(c) or any(p in t for p in ("nama obat", "dosis", "resep", "diagnosis medis", "berapa mg")):
        return None, "Nama dan dosis obat spesifik atau diagnosis medis belum ditetapkan dalam skenario Waham ini.", None
    if sp != "SP4" and "obat apa" in t:
        return None, "Topik kepatuhan obat pada Waham berada di SP4; nama obat spesifik tetap dikunci.", None

    # Boundary correction: instant insight / cured / physical execution / SP4 drug-already-taken
    claims_already_done = any(
        p in c
        for p in (
            "sudah selesai merapikan",
            "sudah merapikan buku sekarang",
            "sudah diminum sekarang",
            "obatnya sudah diminum",
            "sudah dilakukan sekarang",
            "berarti sudah dilakukan",
            "berarti sudah selesai",
        )
    )
    claims_instant_insight = any(
        p in c
        for p in (
            "wahamnya langsung hilang",
            "waham langsung hilang",
            "langsung sadar penuh",
            "langsung sembuh",
            "sudah sembuh total",
            "tidak akan berpikir begitu lagi selamanya",
        )
    )
    if claims_already_done or claims_instant_insight:
        if sp == "SP4":
            return (
                f"Belum, {addr}. Jadwal obat ini baru kita bahas dan rencanakan sekarang, belum saya minum langsung, dan menenangkan pikiran juga butuh proses bertahap.",
                "whm_boundary_correction",
                None,
            )
        return (
            f"Belum, {addr}. Kegiatan {track['short_label']} ini baru kita bahas dan rencanakan sekarang, belum saya lakukan langsung, dan menata pikiran sesuai realita memang bertahap.",
            "whm_boundary_correction",
            None,
        )

    asks_eval = any(
        p in t or p in c
        for p in ("bagaimana perasaan", "gimana perasaan", "bagaimana rasanya", "gimana rasanya", "setelah mencoba", "setelah latihan")
    )
    mentions_schedule = any(
        p in c
        for p in ("jadwal harian", "rencana jadwal", "masukkan ke jadwal", "masuk ke jadwal", "jadwal istirahat", "jadwal obat", "tulis di jadwal")
    )
    if asks_eval and (progress["attempts"] or progress["plan_agreed"] or mentions_schedule):
        if progress.get("willingness") == "declined":
            return f"Saya tadi belum siap mencoba, {addr}, jadi belum bisa menilai rasanya sekarang.", "whm_declined", None
        progress["student_evaluated"] = True
        if mentions_schedule:
            if openness <= 30:
                progress["willingness"] = "declined"
                return f"Maaf, {addr}, kepala saya masih penuh dan belum siap menyusun jadwal sekarang.", "whm_declined", None
            progress["plan_agreed"] = True
            return (
                f"Terima kasih, {addr}. Pikiran memang belum langsung kosong, tapi terasa sedikit lebih tenang dan saya mau memasukkan {track['short_label']} ke rencana jadwal untuk dicoba nanti.",
                "whm_student_evaluation",
                f"Rencana jadwal {sp}: {track['label']} (discussed_not_performed)",
            )
        if progress["attempts"]:
            return (
                f"Kepala terasa sedikit lebih ringan saat fokus pada hal nyata seperti ini, {addr}, walau memang masih perlu dibiasakan bertahap.",
                "whm_student_evaluation",
                None,
            )
        return f"Saya belum mencobanya, {addr}, boleh kita bahas pelan-pelan dulu?", "whm_student_evaluation", None

    prompting_practice = any(
        p in t or p in c
        for p in ("silakan coba", "coba sebutkan", "sebutkan kembali", "sebutkan langkah", "coba ucapkan", "silakan ucapkan", "coba praktikkan")
    ) or (any(w in c for w in ("coba", "silakan", "yuk")) and any(w in c for w in ("sebutkan", "ucapkan", "praktikkan", "ulangi")))
    offering_now = any(
        p in t or p in c
        for p in ("mau kita coba", "mau coba", "mau kita ulangi", "mau latihan", "mau kita latih", "kita latihan", "bersedia latihan")
    ) or (("mau" in c or "bersedia" in c) and any(w in c for w in ("ulangi", "latihan", "latih", "mencoba")))

    if prompting_practice and not offering_now:
        if progress.get("willingness") == "declined":
            return f"Maaf, {addr}, saya sudah bilang pikiran masih penuh dan belum siap mencoba sekarang.", "whm_declined", None
        if progress["explanation_offered"] or progress["willingness"] == "willing":
            progress["attempts"].append("correct")
            return f"{track['practice_phrase']} Begitu, {addr}.", "whm_attempt_correct", None
        progress["attempts"].append("incorrect")
        return f"Saya agak bingung mulai dari mana, {addr}. Boleh dijelaskan dulu pelan-pelan?", "whm_attempt_incorrect", None

    sp_step_cues = {
        "SP1": ("ruang perawatan", "di bangsal", "orientasi realita", "tidak melihat adanya", "tidak melihat tugas", "istirahat teratur", "makan teratur"),
        "SP2": ("topik nyata", "sehari-hari", "sehari hari", "suasana pagi", "ruang aktivitas", "alih fokus"),
        "SP3": ("kumpulkan buku", "rak ruang baca", "merapikan buku", "menyiram tanaman", "melipat kain", "merapikan meja"),
        "SP4": ("putih pagi", "biru malam", "minum obat teratur", "tidak berhenti sendiri", "jangan berhenti sendiri", "tanya dokter", "kepatuhan obat"),
    }
    explained = any(p in c for p in sp_step_cues.get(sp, ())) or (
        "langkah" in c and any(w in c for w in ("realita", "topik", "buku", "tanaman", "obat", "jadwal"))
    )
    if explained:
        progress["reality_oriented"] = True
    offered = offering_now or any(p in c for p in ("latih bersama", "kita latih", "boleh kita coba", "coba pelan pelan"))

    if explained and not offered and not mentions_schedule:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        return _teachback_line(sp, track, addr), "whm_teachback", None

    if offered:
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, pikiran saya masih terlalu penuh. Belum siap mencoba sekarang.", "whm_declined", None
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return f"Baik, {addr}, saya mau coba {track['short_label']} pelan-pelan.", "whm_willing", None
        return f"Saya masih agak bingung, {addr}. Boleh jelaskan dulu pelan-pelan tentang {track['short_label']}?", "whm_draft", None

    asks_prior_schedule = sp in {"SP2", "SP3", "SP4"} and any(
        p in c for p in ("jadwal kemarin", "jadwal sebelumnya", "rencana kemarin", "rencana sebelumnya", "sesi sebelumnya", "pertemuan sebelumnya")
    )
    if asks_prior_schedule and openness > 30:
        progress["prior_schedule_evaluated"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"evaluasi_jadwal_sebelumnya"})
        return _prior_schedule_answer(sp, addr), "whm_assessment", None

    if mentions_schedule and not asks_prior_schedule:
        progress["practice_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return f"Maaf, {addr}, kepala saya masih penuh dan belum siap menyusun jadwal sekarang.", "whm_declined", None
        progress["plan_agreed"] = True
        if progress["willingness"] == "none":
            progress["willingness"] = "willing"
        extra_note = "belum saya minum sekarang" if sp == "SP4" else "belum saya lakukan sekarang"
        return (
            f"Baik, {addr}, saya setuju memasukkan {track['short_label']} ke rencana jadwal untuk dicoba nanti, dan ini memang baru rencana yang {extra_note}.",
            "whm_plan",
            f"Rencana jadwal {sp}: {track['label']} (discussed_not_performed)",
        )

    if openness <= 30:
        return f"Saya masih merasa tegang dan belum nyaman cerita banyak sekarang, {addr}. Kita pelan-pelan dulu ya.", "guarded", None

    if any(p in t for p in ("siapa nama", "nama bapak", "nama ibu", "nama mas", "nama mbak", "nama anda", "perkenalkan")):
        return f"Nama saya {patient.get('name', 'Wahyu')}, {addr}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {patient.get('age', 36)} tahun, {addr}.", "profile", None

    if sp == "SP4" and any(p in c for p in ("obat", "minum obat", "putih", "biru", "jadwal obat")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"pemahaman_kepatuhan_obat"})
        return answers.get(
            "medication_awareness",
            f"Biasanya perawat membagikan obat warna putih pagi dan biru malam, {addr}, tapi saya tidak tahu nama atau dosisnya.",
        ), "whm_assessment", None

    if any(p in c for p in ("kegiatan positif", "kemampuan positif", "sukai di bangsal", "hobi", "kegiatan nyata")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"kemampuan_positif_nyata"})
        return answers.get(
            "positive_ability",
            f"Kegiatan nyata yang saya suka di sini itu {track['short_label']}, {addr}.",
        ), "whm_assessment", None

    if any(p in c for p in ("di mana sekarang", "berada di mana", "hari ini", "tempat sekarang", "orientasi")):
        progress["reality_oriented"] = True
        progress["assessed"] = sorted(set(progress["assessed"]) | {"orientasi_realita_lembut"})
        return answers.get("reality_orientation", f"Iya, sekarang saya tahu saya berada di ruang perawatan bersama perawat, {addr}."), "whm_assessment", None

    if any(p in c for p in ("kebutuhan", "belum terpenuhi", "istirahat", "makan", "dihargai", "didengarkan")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"validasi_perasaan_kebutuhan"})
        return answers.get("unmet_need", f"Sebenarnya saya lelah sekali, kurang tidur, dan ingin didengarkan dengan tenang, {addr}."), "whm_assessment", None

    if any(p in c for p in ("keyakinan", "pikiran", "dipikirkan", "memikirkan", "tugas besar", "penasihat", "cerita tentang", "apa yang dipikirkan")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"validasi_perasaan_kebutuhan"})
        return answers.get("delusion_statement", f"Pikiran saya memang terus penuh memikirkan tugas besar itu, {addr}."), "whm_assessment", None

    if any(p in c for p in ("perasaan", "rasakan", "lelah", "capek", "tegang")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"validasi_perasaan_kebutuhan"})
        return answers.get("emotion", f"Kepala saya terasa penuh dan capek, {addr}."), "whm_assessment", None

    if any(p in c for p in ("tidur",)):
        return answers.get("sleep", f"Malam sering terjaga karena pikiran terus berputar, {addr}."), "profile", None

    if has_whm_realistic_praise(text):
        return f"Terima kasih, {addr}. Rasanya lebih tenang ketika langkah kecil saya di sini dihargai.", "supportive", None

    if event == "supportive":
        return f"Terima kasih sudah mendengarkan saya dengan tenang tanpa langsung menyalahkan, {addr}.", "supportive", None

    if any(p in c for p in ("gimana kabar", "bagaimana kabar", "apa kabar", "kabar")):
        return f"Kepala saya masih agak penuh dan lelah, {addr}, tapi kita bisa mengobrol pelan-pelan di sini.", "greeting", None

    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return f"Iya, selamat datang, {addr}. Kita bicara pelan-pelan dan tenang ya.", "greeting", None

    return f"Saya belum menangkap maksud pertanyaannya, {addr}. Bisa ditanyakan lebih sederhana?", "clarification", None
