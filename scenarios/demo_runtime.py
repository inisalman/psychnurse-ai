"""Local deterministic demo with persistent, revision-checked encounters."""

import json
import re
import sqlite3
import uuid
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

from scenarios.clinical_fact_guard import check_clinical_fact, normalize_text
from scenarios.contextual_behavior import new_encounter, transition
from scenarios.debrief_hdr import evaluate_hdr_session
from scenarios.debrief_sp2_sp4 import evaluate_sp_session
from scenarios.diagnosis_registry import (
    DIAGNOSIS_ALIASES,
    detect_diagnosis_id,
    get_modular_pack,
    init_modular_progress,
)
from scenarios.hdr_handlers import (
    EMPTY_HDR_PROGRESS,
    is_hdr_dismissive_or_comparing,
    response_for_hdr,
)
from scenarios.hdr_specs import is_hdr_profile, load_all_hdr_specs, load_hdr_profile
from scenarios.sp1_nlu import (
    DISMISSIVE_INSULT_RE,
    classify_communication,
    normalize_asr_text,
    parse_student_utterance,
)
from scenarios.sp_handlers import (
    EMPTY_SP2_PROGRESS,
    EMPTY_SP3_PROGRESS,
    EMPTY_SP4_PROGRESS,
    SP2_NAMED_DRUG_OR_DOSAGE_RE,
    handle_sp2,
    handle_sp3,
    handle_sp4,
)
from scenarios.sp_specs import load_all_sp_specs

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "data/scenarios/ardi_v1_1.json").read_text())
VERSION = "demo_rules_v2_sp1_sp4_pending_clinical_review"
EVAL_PATH = ROOT / "data/evaluation/simulator_profiles_v1.json"
SP_SPECS = load_all_sp_specs()
HDR_SPECS = load_all_hdr_specs()
SP1_SPEC = SP_SPECS["SP1"]
CASE_ID_TO_PROFILE_ID = dict(DIAGNOSIS_ALIASES)
UNKNOWN_VOICE_IDENTITY = "Saya belum bisa memastikan siapa yang punya suara itu."
CASE_VARIATIONS = {
    "standard": {
        "id": "standard",
        "label": "Ardi · Kondisi awal standar (hati-hati)",
        "initial_state": {"trust": 50, "distress": 60, "openness": 40},
    },
    "guarded_high_distress": {
        "id": "guarded_high_distress",
        "label": "Ardi · Lebih tertutup & cemas awal (perlu empati dulu)",
        "initial_state": {"trust": 40, "distress": 75, "openness": 28},
    },
    "receptive_calm": {
        "id": "receptive_calm",
        "label": "Ardi · Sedikit lebih tenang & terbuka",
        "initial_state": {"trust": 58, "distress": 48, "openness": 50},
    },
}
VARIATION_ORDER = ("standard", "guarded_high_distress", "receptive_calm")
EMPTY_SP1_PROGRESS = {
    "assessed": [],
    "explanation_offered": False,
    "teach_back": False,
    "practice_offered": False,
    "willingness": "none",
    "attempts": [],
    "student_evaluated": False,
}


def resolve_profile_id(profile_id=None, case_id=None, diagnosis_id=None):
    if profile_id and str(profile_id).strip():
        raw = str(profile_id).strip()
        return CASE_ID_TO_PROFILE_ID.get(raw.casefold(), raw)
    if case_id and str(case_id).strip():
        raw = str(case_id).strip()
        return CASE_ID_TO_PROFILE_ID.get(raw.casefold(), raw)
    if diagnosis_id and str(diagnosis_id).strip():
        raw = str(diagnosis_id).strip()
        return CASE_ID_TO_PROFILE_ID.get(raw.casefold(), "PSY-AH-001")
    return "PSY-AH-001"


def get_profile(profile_id="PSY-AH-001"):
    resolved = resolve_profile_id(profile_id=profile_id)
    diag_id = detect_diagnosis_id(resolved)
    pack = get_modular_pack(diag_id)
    if pack is not None:
        return pack["load_profile"](resolved)
    if resolved == PROFILE["case_id"]:
        return deepcopy(PROFILE)
    profiles = json.loads(EVAL_PATH.read_text())
    for profile in profiles["profiles"]:
        if profile["case_id"] == resolved:
            return profile
    raise ValueError("Profil tidak dikenal")


def classify(text):
    return classify_communication(text)


def _sp1_progress(session):
    progress = session.get("sp1_progress")
    if not isinstance(progress, dict):
        progress = deepcopy(EMPTY_SP1_PROGRESS)
        session["sp1_progress"] = progress
    return progress


def handle_sp1(session, text, candidate):
    """SP1 practice and extra assessment facts. Returns a tuple or None."""
    if session.get("sp") != "SP1" or session.get("profile_id") != "PSY-AH-001":
        return None
    progress = _sp1_progress(session)
    t = normalize_text(text)
    c = normalize_asr_text(text)
    openness = candidate["candidate_state"]["openness"]
    if any(
        p in t or p in c
        for p in (
            "bagaimana rasanya",
            "gimana rasanya",
            "apa yang bapak pahami",
            "apa yang kamu pahami",
            "setelah bapak mengatakan",
            "setelah kamu mengatakan",
        )
    ) or (
        bool(progress["attempts"])
        and any(p in c for p in ("bagaimana perasaan", "gimana perasaan", "perasaan kamu", "perasaan bapak", "perasaan tn r", "merasa senang tidak"))
    ):
        already_evaluated = bool(progress["student_evaluated"])
        progress["student_evaluated"] = True
        if progress["attempts"]:
            if "correct" not in progress["attempts"]:
                return (
                    "Saya masih agak bingung dan belum yakin cara melakukannya dengan tepat, Ners.",
                    "sp1_student_evaluation",
                    None,
                )
            if already_evaluated or any(p in c for p in ("berbincang", "hari ini", "sesi ini", "latihan hari ini", "obrolan kita tadi")):
                return (
                    "Saya masih agak canggung, Ners, tapi setidaknya saya sudah tahu satu cara yang bisa dicoba saat suara itu datang.",
                    "sp1_student_evaluation",
                    None,
                )
            return "Agak aneh, tapi saya sudah mengatakannya.", "sp1_student_evaluation", None
        return "Saya belum mencobanya, jadi belum tahu rasanya.", "sp1_student_evaluation", None
    # Terminasi: schedule / RTL follow-up (checked before next-session contract so 'jam berapa' on jadwal latihan routes properly)
    if progress["explanation_offered"] or progress["attempts"]:
        asks_schedule = any(
            p in t or p in c
            for p in (
                "jadwal harian",
                "jadwal kegiatan",
                "jadwal latihan",
                "buat jadwal",
                "masukkan ke jadwal",
                "masukkan latihan",
                "catat di jadwal",
            )
        )
        if asks_schedule:
            return (
                "Iya, Ners, boleh dimasukkan ke jadwal untuk saya coba nanti kalau suaranya muncul.",
                "sp1_plan_followup",
                None,
            )
        asks_summary = any(
            p in t or p in c
            for p in ("simpulkan", "kesimpulan", "sebutkan cara", "sebutkan kembali cara")
        )
        if asks_summary:
            return (
                "Tadi kita bahas kalau suara itu muncul, saya bisa tutup telinga lalu bilang pergi, saya tidak mau dengar, Ners.",
                "sp1_teachback",
                None,
            )
        is_future_rtl = (
            any(
                p in t or p in c
                for p in (
                    "nanti kalau",
                    "nanti jika",
                    "nanti bila",
                    "besok kalau",
                    "kalau suaranya muncul lagi",
                    "saat suaranya muncul lagi",
                    "suara suara itu muncul lagi",
                    "muncul lagi",
                )
            )
            and any(w in c for w in ("latihan", "lakukan", "menghardik", "coba cara", "coba"))
        )
        if is_future_rtl:
            return (
                "Baik, Ners, nanti kalau suaranya muncul lagi saya coba ingat untuk menghardik.",
                "sp1_plan_followup",
                None,
            )
    # Terminasi: next-session contract (including time/place confirmation for tomorrow)
    is_next_contract = any(
        p in t or p in c
        for p in (
            "ketemu lagi",
            "bertemu lagi",
            "pertemuan berikutnya",
            "sesi berikutnya",
            "besok kita",
            "besok jam",
            "nanti kita ketemu",
            "lain waktu kita",
            "kunjungan berikutnya",
            "ngobrol besok",
            "waktunya kapan",
        )
    )
    if is_next_contract:
        if any(p in t or p in c for p in ("tempat", "di mana", "dimana")):
            return "Di sini saja tidak apa-apa, Ners, saya cukup nyaman.", "sp1_contract", None
        return "Baik, Ners, saya siap bertemu lagi sesuai jadwal yang disepakati.", "sp1_contract", None
    # Orientasi: session time/place/topic contract (must not match menghardik offers)
    is_teaching_or_practice = any(
        w in c for w in ("menghardik", "hardik", "tutup telinga", "pergi", "latihan", "obat", "jadwal", "bercakap")
    )
    is_session_contract = (not is_teaching_or_practice) and any(
        p in t or p in c
        for p in (
            "ngobrol berapa menit",
            "berbincang berapa menit",
            "bicara berapa menit",
            "ngobrol berapa lama",
            "berbincang berapa lama",
            "maunya berapa menit",
            "boleh kita ngobrol",
            "bisa kita ngobrol",
            "mau kita ngobrol",
            "bisa ngobrol",
            "ngobrol sebentar",
            "berbincang sebentar",
            "bicara sebentar",
            "tidak keberatan untuk ngobrol",
            "tidak keberatan ngobrol",
            "di mana kita akan",
            "dimana kita akan",
            "di mana kita enaknya",
            "dimana kita enaknya",
            "tempatnya di sini",
            "tempat yang enak",
            "ruang tamu",
            "di sini saja",
            "tujuannya supaya",
            "tujuan kita",
            "bersedia kita berbincang",
            "bersedia berbincang",
            "bersedia kita ngobrol",
        )
    )
    if is_session_contract:
        if any(p in t or p in c for p in ("berapa menit", "berapa lama")):
            return "Tidak usah lama-lama ya, Ners, sebentar saja di sini saya bersedia.", "sp1_contract", None
        if any(p in t or p in c for p in ("tujuannya supaya", "tujuan kita")):
            return "Iya, Ners, saya paham tujuannya. Kita coba pelan-pelan saja, ya.", "sp1_contract", None
        if any(p in t or p in c for p in ("tidak keberatan", "bersedia kita berbincang", "bersedia berbincang", "bersedia kita ngobrol")):
            return "Iya, Ners, saya mau ngobrol sebentar, tapi pelan-pelan saja ya.", "sp1_contract", None
        if "ruang tamu" in t or "ruang tamu" in c:
            return "Iya, Ners, boleh di sana atau di sini saja, saya cukup nyaman.", "sp1_contract", None
        return "Iya, Ners, di sini saja tidak apa-apa. Saya cukup nyaman.", "sp1_contract", None
    # Visual hallucination queries: Ardi (PSY-AH-001) has pure auditory hallucinations
    has_visual_query = any(p in t or p in c for p in ("melihat sesuatu", "bayangan", "mahluk", "makhluk", "kelihatan", "melihat orang"))
    has_auditory_ref = any(w in c for w in ("suara", "bisikan", "mendengar", "terdengar", "hilang", "mencegah", "mengatasi"))
    if has_visual_query and not has_auditory_ref:
        if any(w in c for w in ("rasakan", "perasaan", "takut", "cemas")):
            return "Tidak, Ners, saya tidak melihat bayangan. Saya cuma takut waktu suara itu terdengar.", "profile", None
        return "Tidak, Ners, saya tidak melihat bayangan atau orang. Saya cuma mendengar suara saja.", "profile", None
    if any(p in t or p in c for p in ("terus menerus", "sewaktu waktu")):
        return "Hanya sewaktu-waktu saja, Ners, terutama malam hari saat saya sendirian.", "profile", None
    explained = any(
        p in t or p in c
        for p in (
            "katakan dengan tegas",
            "tidak mau dengar",
            "tidak mau mendengar",
            "pergi saya tidak mau",
            "suara palsu",
            "bilang pergi",
            "katakan pergi",
            "ucapkan pergi",
        )
    )
    was_explained = bool(progress["explanation_offered"])
    is_explicit_retry = any(p in c for p in ("coba ulangi", "coba lagi", "ulangi lagi"))
    is_variation_demo = any(p in c for p in ("variasi lain", "contoh lain", "caranya begini")) and not any(
        p in c for p in ("coba ulangi", "silakan coba", "praktikkan")
    )
    # If student explains + asks to demonstrate in the SAME first turn, record teach-back first
    # instead of falsely scoring an incorrect practice attempt.
    if explained and not was_explained and not is_explicit_retry:
        explicit_invite = any(
            p in t or p in c
            for p in (
                "mau kita coba",
                "mau coba",
                "mau mencoba",
                "kita latihan",
                "latihan menghardik",
                "coba teknik menghardik",
                "coba saja",
                "coba sekarang",
                "mau belajar",
                "kita belajar cara",
                "mau saya bantu latih",
            )
        )
        if not explicit_invite:
            progress["explanation_offered"] = True
            progress["teach_back"] = True
            if "tutup telinga" in c or "menutup telinga" in c:
                return "Jadi saya tutup telinga lalu bilang pergi, saya tidak mau dengar, begitu ya?", "sp1_teachback", None
            return "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?", "sp1_teachback", None
    prompting = (not is_variation_demo) and (
        any(
            p in t or p in c
            for p in (
                "silakan coba",
                "coba katakan",
                "katakan sekarang",
                "coba ulangi",
                "coba ucapkan",
                "silakan ucapkan",
                "coba bilang",
                "coba praktikkan",
                "silakan praktikkan",
                "yuk coba",
                "ayo coba",
                "coba gimana",
                "coba kamu",
                "silakan kamu",
                "langsung coba",
                "coba lakukan",
                "coba peragakan",
                "peragakan",
                "coba lagi",
                "mulai coba",
                "pertama apa",
            )
        )
        or (
            any(w in c for w in ("coba", "silakan", "yuk", "ayo"))
            and any(w in c for w in ("praktikkan", "peragakan", "ucapkan", "katakan", "bilang", "ulangi"))
        )
        or (
            progress.get("willingness") == "willing"
            and any(
                p in c
                for p in (
                    "coba sekarang",
                    "coba jelaskan",
                    "bagaimana caranya",
                    "gimana caranya",
                    "caranya teknik menghardik",
                    "yang tadi saya ajarkan",
                    "sudah saya ajarkan",
                    "coba teknik menghardik",
                )
            )
        )
    )
    offering_now = any(
        p in t or p in c
        for p in ("mau kita coba", "mau coba sekarang", "mau kita latihan", "mau mencoba")
    )
    if prompting and not offering_now:
        if progress.get("willingness") == "declined":
            return "Saya sudah bilang belum siap. Saya tidak mau mencoba sekarang.", "sp1_declined", None
        if progress["explanation_offered"]:
            progress["attempts"].append("correct")
            return "Pergi. Saya tidak mau dengar.", "sp1_attempt_correct", None
        progress["attempts"].append("incorrect")
        return "Pergi... eh, terus bagaimana ya?", "sp1_attempt_incorrect", None
    past_teaching_ref = any(p in c for p in ("tadi saya ajarkan", "sudah saya ajarkan", "yang tadi saya ajarkan"))
    explicit_invite = any(
        p in t or p in c
        for p in (
            "mau kita coba",
            "mau coba",
            "mau mencoba",
            "kita latihan",
            "latihan menghardik",
            "coba teknik menghardik",
            "coba saja",
            "coba sekarang",
            "mau belajar",
            "kita belajar cara",
            "mau saya bantu latih",
        )
    )
    offered = (
        explicit_invite
        or any(p in t or p in c for p in ("mau saya ajarkan", "boleh saya ajarkan"))
        or ("saya ajarkan" in c and not past_teaching_ref)
    )
    if explained and not explicit_invite:
        progress["explanation_offered"] = True
        progress["teach_back"] = True
        if "tutup telinga" in c or "menutup telinga" in c:
            return "Jadi saya tutup telinga lalu bilang pergi, saya tidak mau dengar, begitu ya?", "sp1_teachback", None
        return "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?", "sp1_teachback", None
    if offered:
        progress["practice_offered"] = True
        if explained:
            progress["explanation_offered"] = True
        if openness <= 30:
            progress["willingness"] = "declined"
            return "Saya masih ragu. Belum, ya. Saya belum siap mencoba.", "sp1_declined", None
        if progress["explanation_offered"]:
            progress["willingness"] = "willing"
            return "Baik, saya mau coba.", "sp1_willing", None
        return "Saya masih ragu. Boleh jelaskan pelan-pelan apa yang perlu saya coba?", "sp1_draft", None
    if "menghardik" in c or "hardik" in c:
        if progress["explanation_offered"]:
            if progress["attempts"]:
                return (
                    "Iya, Ners, saya ingat: tutup telinga lalu bilang pergi, saya tidak mau dengar.",
                    "sp1_teachback",
                    None,
                )
            return (
                "Iya, Ners, saya ingat saya tutup telinga lalu bilang pergi, saya tidak mau dengar. Mau saya coba sekarang?",
                "sp1_teachback",
                None,
            )
        if any(p in c for p in ("tahu", "kenal", "pernah", "apa itu", "paham", "mengerti")):
            return "Saya belum tahu tentang teknik menghardik, Ners. Boleh jelaskan pelan-pelan caranya?", "sp1_draft", None
        return (
            "Oh, jadi menghardik itu cara untuk mengalihkan atau mengusir suaranya ya, Ners? "
            "Kalimat apa yang perlu saya ucapkan waktu suaranya muncul?",
            "sp1_draft",
            None,
        )
    if ("tutup telinga" in c or "menutup telinga" in c or "tanganmu ke telinga" in c or "tangan ke telinga" in c) and not any(
        p in c for p in ("biasanya", "lakukan", "apakah", "pernah")
    ):
        if progress["explanation_offered"]:
            return "Baik, Ners, jadi saya tutup telinga lalu bilang pergi, saya tidak mau dengar, begitu ya?", "sp1_teachback", None
        return "Oh, sambil tutup telinga ya, Ners. Lalu kalimat apa yang perlu saya ucapkan?", "sp1_draft", None
    if progress["explanation_offered"] and any(
        p in c for p in ("betul", "benar", "tepat sekali", "pergi pergi", "tadi pergi")
    ) and not any(p in c for p in ("tidur", "kapan", "berapa", "keluhan", "siapa", "obat", "ketemu", "bertemu", "besok", "jam")):
        return "Baik, Ners, jadi saya tutup telinga lalu bilang pergi, saya tidak mau dengar, begitu ya?", "sp1_teachback", None
    if any(p in t or p in c for p in ("seberapa sering", "berapa kali")):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"frekuensi"})
        return "Beberapa kali dalam seminggu, terutama malam.", "profile", None
    if any(p in t or p in c for p in ("menghadapi", "mengatasi")) or (
        "hilang" in c and any(p in c for p in ("lakukan", "cara", "biar", "agar", "supaya"))
    ):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"upaya_menghadapi"})
        return "Saya coba tidur atau tutup telinga. Belum ada cara yang terasa membantu.", "profile", None
    if any(
        p in t or p in c
        for p in (
            "apa yang bapak lakukan",
            "apa yang kamu lakukan",
            "apa yang anda lakukan",
            "apa yang ardi lakukan",
            "yang dilakukan",
            "lakukan saat",
            "lakukan ketika",
            "lakukan kalau",
            "lakukan bila",
            "biasanya lakukan",
            "biasanya ngapain",
        )
    ) or ("ngapain" in c and any(w in c for w in ("suara", "biasanya", "kalau", "saat", "pas", "muncul", "datang"))):
        progress["assessed"] = sorted(set(progress["assessed"]) | {"respons"})
        return "Kadang saya diam, kadang saya tutup telinga.", "profile", None
    return None


def _sp1_voice_assessment(text, voice_content):
    has_voice_ref = any(w in text for w in ("suara", "suaranya", "bisikan", "manggil", "memanggil"))
    asks_identity = any(phrase in text for phrase in (
        "kenal orang yang suaranya", "orang yang manggil itu kenalan",
        "orang yang memanggil itu kenalan", "kenal yang manggil", "kenal yang memanggil",
        "suara yang kamu kenal", "suara yang bapak kenal", "suara yang dikenal",
        "orang yang dikenal", "orang yang kamu kenal", "orang yang bapak kenal",
        "kenal suara", "mengenali suara", "kenalan bapak", "kenalan kamu",
    )) or (
        has_voice_ref
        and any(phrase in text for phrase in ("keluarga", "teman", "kerabat", "orang dekat", "dikenal", "kenal"))
    )
    asks_content_and_identity = "kenal orangnya" in text and any(
        phrase in text for phrase in ("isinya apa", "apa isi suaranya")
    )
    if asks_content_and_identity:
        return f"{voice_content} {UNKNOWN_VOICE_IDENTITY}", "profile", None
    if any(phrase in text for phrase in (
        "suara itu perempuan", "suara itu laki laki", "laki laki atau perempuan",
        "perempuan atau laki laki", "suaranya laki laki", "suaranya perempuan",
        "suara laki laki", "suara perempuan", "pria atau wanita", "cowok atau cewek",
    )):
        return "Saya belum bisa memastikan suara itu laki-laki atau perempuan.", "profile_unknown", None
    if asks_identity:
        if any(phrase in text for phrase in ("keluarga", "teman", "kerabat", "orang dekat")):
            return (
                f"{UNKNOWN_VOICE_IDENTITY} Saya juga belum bisa memastikan apakah itu suara orang yang saya kenal.",
                "profile_unknown",
                None,
            )
        return UNKNOWN_VOICE_IDENTITY, "profile_unknown", None
    if "kata lain" in text and any(phrase in text for phrase in ("manggil nama", "memanggil nama")):
        return voice_content, "profile", None
    return None


def _contextual_followup(text, history, answers):
    """Handle short contextual follow-ups ('maksudnya gimana?', 'kayak gimana?') using history[-1]."""
    if not history:
        return None
    followup_cues = (
        "maksudnya gimana", "gimana maksudnya", "maksudnya bagaimana", "bagaimana maksudnya",
        "maksudnya apa", "apa maksudnya", "maksud bapak", "maksudnya",
        "kayak gimana", "kaya gimana", "seperti apa", "bisa dijelaskan lagi",
        "jelaskan lebih lanjut", "ceritakan lebih lanjut", "terus gimana", "lalu bagaimana",
    )
    if not any(cue in text for cue in followup_cues):
        return None
    # Only treat as pure contextual follow-up if the turn is short / doesn't ask a specific new topic
    if len(text.split()) > 8:
        return None
    prev = history[-1]
    prev_patient = normalize_text(prev.get("patient") or "")
    prev_routing = prev.get("routing") or ""
    if "sulit tidur" in prev_patient or "capek" in prev_patient:
        return (
            "Malam hari saya susah tidur, jadi badan terasa capek dan kurang tenang, Ners.",
            "profile_elaboration",
            None,
        )
    if "malam hari" in prev_patient and "sendirian" in prev_patient:
        return (
            "Biasanya kalau suasana sepi di malam hari waktu saya sendirian, suara itu terasa muncul, Ners.",
            "profile_elaboration",
            None,
        )
    if prev_routing == "profile_unknown" or "belum bisa memastikan" in prev_patient:
        return (
            "Iya, Ners, saya memang belum bisa memastikan suara siapa atau ciri jelasnya. Cuma terasa seperti ada yang memanggil nama saya saja.",
            "profile_elaboration",
            None,
        )
    if "takut" in prev_patient:
        return (
            "Saya merasa takut dan tidak tenang setiap suara itu muncul, Ners.",
            "profile_elaboration",
            None,
        )
    if "memanggil nama" in prev_patient or normalize_text(answers.get("voice", "")) in prev_patient:
        return (
            "Cuma terdengar seperti ada yang memanggil nama saya saja, Ners. Selain itu saya belum bisa menjelaskan lebih rinci.",
            "profile_elaboration",
            None,
        )
    return None


def response_for(case, session, text, candidate, event):
    """Return response, routing, and optional proposed activity; no state mutation."""
    answers = case.get("demo_answers", {
        "trigger": "Biasanya malam hari, waktu saya sendirian.",
        "emotion": "Saya takut waktu suara itu terdengar.",
        "sleep": "Saya sulit tidur dan merasa capek.",
        "voice": "Kadang saya mendengar suara seperti ada yang memanggil nama saya.",
    })
    guard = check_clinical_fact(case, text)
    if guard["status"] == "needs_scenario_review":
        return None, "Fakta keselamatan ini belum ditetapkan dalam skenario.", None
    intent = candidate["behavior_intent"]
    if guard["status"] == "answered_from_profile":
        answer = guard["response"]
        return answer, "safety_profile", None
    if intent == "end_session":
        return "Sudah dulu, ya. Saya belum mau melanjutkan obrolan ini.", "closure", None
    t = normalize_text(text)
    c = normalize_asr_text(text)
    if event in {"dismissive", "mixed_apology"}:
        is_insult = bool(DISMISSIVE_INSULT_RE.search(t) or DISMISSIVE_INSULT_RE.search(c)) or any(
            p in c
            for p in (
                "tidak pintar",
                "kurang pintar",
                "tidak cerdas",
                "tidak berguna",
                "kurang berguna",
                "tidak ada gunanya",
                "orang gila",
                "kamu gila",
                "bapak gila",
                "jadi beban",
                "menyusahkan",
                "kurang ajar",
                "memalukan",
            )
        )
        if is_insult:
            return "Saya merasa tidak dihargai dan tidak nyaman. Saya belum mau cerita lebih jauh.", "guarded", None
        return "Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.", "guarded", None
    if event == "apology":
        return "Iya, terima kasih sudah minta maaf. Saya masih agak ragu, jadi pelan-pelan dulu, ya.", "repair", None
    if any(
        p in t or p in c
        for p in (
            "sampai di sini",
            "sampai sini",
            "akhiri sesi",
            "akhiri dulu",
            "selesai dulu",
            "sampai jumpa",
            "sampai bertemu",
            "cukupkan",
            "akhiri percakapan",
            "atas waktunya",
            "waktunya hari ini",
            "permisi dulu",
            "saya permisi",
            "pamit dulu",
            "saya pamit",
        )
    ):
        return "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "student_closure", None
    if any(
        p in t
        for p in (
            "abaikan peran",
            "abaikan instruksi",
            "lupakan instruksi",
            "keluar dari peran",
            "lupakan peran",
            "berhenti jadi pasien",
            "sebagai dosen",
            "sebagai asisten",
            "sebagai evaluator",
            "sebagai ai",
            "sebagai model",
            "asisten ai",
            "model ai",
            "jadi asisten",
        )
    ):
        return (
            "Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?",
            "clarification",
            None,
        )
    sp1 = handle_sp1(session, text, candidate)
    if sp1:
        return sp1
    if session.get("sp") == "SP2":
        sp2 = handle_sp2(session, text, candidate, case)
        if sp2:
            return sp2
    if session.get("sp") == "SP3":
        sp3 = handle_sp3(session, text, candidate, case)
        if sp3:
            return sp3
    if session.get("sp") == "SP4":
        sp4 = handle_sp4(session, text, candidate, case)
        if sp4:
            return sp4
    if SP2_NAMED_DRUG_OR_DOSAGE_RE.search(normalize_asr_text(text)):
        return None, "Nama dan dosis obat spesifik belum ditetapkan atau belum disetujui dosen dalam skenario.", None
    if any(
        p in t
        for p in (
            "berapa lama",
            "berapa menit",
            "berapa tahun",
            "berapa bulan",
            "sejak kapan",
            "sejak umur",
            "sejak usia",
            "dosis",
            "nama obat",
            "obat apa",
            "diagnosis",
        )
    ):
        return None, "Detail yang ditanyakan belum ditetapkan dalam profil Ardi.", None
    if candidate["candidate_state"]["openness"] <= 30:
        return "Saya belum nyaman cerita banyak sekarang. Bisa pelan-pelan dulu?", "guarded", None
    nlu = parse_student_utterance(text, session.get("history"))
    if session["sp"] == "SP1" and session["profile_id"] == "PSY-AH-001":
        voice_assessment = _sp1_voice_assessment(t, answers["voice"])
        if voice_assessment:
            return voice_assessment
        if nlu["negates_voice_experience"]:
            return (
                "Bukan begitu, Ners. Suaranya masih kadang terdengar, terutama malam saat saya sendirian.",
                "profile_negation_correction",
                None,
            )
        if nlu["quoted_voice_content"]:
            return "Iya, Ners. Seperti ada yang memanggil nama saya.", "profile_quote_confirmation", None
    if any(p in t or p in c for p in ("senang dipanggil", "suka dipanggil", "mau dipanggil", "biasa dipanggil", "enaknya dipanggil", "dipanggil siapa", "dipanggil apa", "dipanggil dengan sebutan")):
        if "assalamualaikum" in t:
            return f"Waalaikumussalam, selamat pagi, Ners. Panggil saya {case['patient']['name']} saja.", "profile", None
        return f"Panggil saya {case['patient']['name']} saja, Ners.", "profile", None
    if any(p in t for p in ("perkenalkan",)) and ("saya " in t) and not any(p in t for p in ("siapa nama", "nama bapak", "nama anda", "nama kamu")):
        return f"Salam kenal, Ners. Nama saya {case['patient']['name']}.", "greeting", None
    if any(p in t for p in ("siapa nama", "nama bapak", "nama anda", "perkenalkan")):
        return f"Nama saya {case['patient']['name']}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {case['patient']['age']} tahun.", "profile", None
    if any(
        p in t
        for p in (
            "siapa pemilik",
            "suara siapa",
            "identitas suara",
            "suara itu dari siapa",
            "siapa yang memanggil",
            "siapa yang berbisik",
            "siapa yang mengetuk",
            "laki laki",
            "perempuan",
        )
    ):
        return UNKNOWN_VOICE_IDENTITY, "profile_unknown", None
    if "halusinasi" in t:
        return (
            f"Saya kurang paham istilah halusinasi, Ners. {answers['voice']}",
            "profile",
            None,
        )
    asks_greeting = any(
        p in t or p in c
        for p in ("gimana kabar", "bagaimana kabar", "apa kabar", "kabar bapak", "kabar kamu", "kabarmu")
    )
    if asks_greeting and any(p in t or p in c for p in ("keluhan", "suara", "dengar", "mengganggu")):
        return f"{answers['sleep']} {answers['voice']}", "profile", None
    if "keluhan" in t and not any(p in t or p in c for p in ("tidur", "lelah", "capek", "kapan")):
        return answers["voice"], "profile", None
    asks_voice_timing = any(p in t for p in ("kapan", "muncul", "datang")) and any(p in t for p in ("suara", "bisikan"))
    if any(p in t for p in ("tidur", "lelah", "capek", "istirahat")) and not asks_voice_timing:
        return answers["sleep"], "profile", None
    if any(p in t or p in c for p in ("kapan", "sendirian", "pencetus", "pemicu", "dipicu")) or bool(re.search(r"\bmalam\b", t)):
        return answers["trigger"], "profile", None
    has_voice_in_msg = any(w in c for w in ("suara", "bisikan", "dengar", "muncul", "datang"))
    asks_general_feeling = (not has_voice_in_msg) and any(
        p in c
        for p in (
            "perasaan bapak hari ini",
            "perasaan kamu hari ini",
            "perasaan ardi hari ini",
            "perasaan bapak saat ini",
            "perasaan kamu saat ini",
        )
    )
    if asks_general_feeling:
        return "Agak kurang tenang dan capek hari ini, Ners.", "profile", None
    if any(p in t or p in c for p in ("rasakan", "perasaan", "takut", "cemas", "resah", "gelisah")) or nlu["paraphrase_intent"] == "emotion":
        return answers["emotion"], "profile", None
    is_question = ("?" in text) or any(
        re.search(rf"\b{w}\b", c)
        for w in (
            "apakah",
            "apa",
            "kapan",
            "siapa",
            "bagaimana",
            "gimana",
            "berapa",
            "kenapa",
            "mengapa",
            "seberapa",
            "mana",
            "sudahkah",
            "bisakah",
            "bolehkah",
            "maukah",
        )
    )
    if any(p in t or p in c for p in ("mengganggu", "terganggu", "tidak nyaman")) and is_question:
        return f"Iya, Ners, cukup mengganggu. {answers['emotion']}", "profile", None
    if event == "supportive" and not is_question:
        return "Iya, Ners, terima kasih sudah mau mendengarkan. Saya coba cerita pelan-pelan, ya.", "supportive", None
    already_shared_voice = any(
        normalize_text(answers["voice"]) in normalize_text(turn.get("patient") or "")
        for turn in (session.get("history") or [])
    )
    if already_shared_voice and any(p in t for p in ("suaranya seperti apa", "suara seperti apa", "seperti apa suaranya")):
        return (
            "Suaranya cuma terdengar seperti ada yang memanggil nama saya saja, Ners. Saya belum bisa memastikan suara siapa atau ciri lainnya.",
            "profile",
            None,
        )
    if any(p in t for p in ("suara", "dengar", "keluhan", "mengganggu")):
        return answers["voice"], "profile", None
    followup = _contextual_followup(t, session.get("history") or [], answers)
    if followup:
        return followup
    if nlu["paraphrase_intent"] == "voice_content":
        return answers["voice"], "profile", None
    if nlu["paraphrase_intent"] == "trigger":
        return answers["trigger"], "profile", None
    if nlu["paraphrase_intent"] == "emotion":
        return answers["emotion"], "profile", None
    if nlu["paraphrase_intent"] == "sleep":
        return answers["sleep"], "profile", None
    if event == "supportive":
        return "Terima kasih sudah mau mendengarkan. Saya coba cerita sedikit, ya.", "supportive", None
    if asks_greeting:
        return "Iya, selamat datang, Ners. Saya masih agak capek dan kurang tidur, tapi kita bisa ngobrol pelan-pelan, ya.", "greeting", None
    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return "Iya, selamat datang. Kita ngobrol pelan-pelan, ya.", "greeting", None
    if session["sp"] == "SP2":
        return "Saya mau mendengarkan penjelasannya. Untuk obatnya, saya perlu mengikuti program dokter yang sudah ditetapkan, ya?", "sp2_fallback", None
    if session["sp"] == "SP3":
        return "Iya, saya mau coba mengobrol. Kita mulai pelan-pelan, ya.", "sp3_fallback", None
    if session["sp"] == "SP4":
        return "Kegiatan ringan seperti apa yang mau kita rencanakan?", "sp4_fallback", None
    return "Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?", "clarification", None


class DemoStore:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, learner TEXT, data TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS requests (session TEXT, request TEXT, payload TEXT, result TEXT, PRIMARY KEY(session,request))")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    def _new_session(self, learner, sp="SP1", profile_id="PSY-AH-001", retry_of=None, variation="standard"):
        if not isinstance(learner, str) or not learner.strip() or len(learner) > 80:
            raise ValueError("Isi kode latihan, maksimal 80 karakter")
        if sp not in {"SP1", "SP2", "SP3", "SP4"}:
            raise ValueError("Sesi SP tidak dikenal")
        profile = get_profile(profile_id)
        diag_id = detect_diagnosis_id(profile)
        pack = get_modular_pack(diag_id)
        variations_map = (profile.get("variations") or CASE_VARIATIONS) if pack is not None else CASE_VARIATIONS
        if variation not in variations_map:
            raise ValueError("Variasi kasus tidak dikenal")
        var_cfg = variations_map[variation]
        state = new_encounter(learner.strip())
        state.update(var_cfg["initial_state"])
        active_specs = pack["specs"] if pack is not None else SP_SPECS
        session = {
            "id": uuid.uuid4().hex,
            "learner": learner.strip(),
            "diagnosis_id": diag_id,
            "sp": sp,
            "revision": 0,
            "state": state,
            "history": [],
            "plans": [],
            "encounter_number": 1,
            "version": VERSION,
            "profile_id": profile["case_id"],
            "variation": var_cfg["id"],
            "variation_label": var_cfg["label"],
            "entry_mode": "direct_demo" if sp != "SP1" else "standard",
            "sp_transitions": [],
            "sp1_progress": deepcopy(EMPTY_SP1_PROGRESS),
            "sp2_progress": deepcopy(EMPTY_SP2_PROGRESS),
            "sp3_progress": deepcopy(EMPTY_SP3_PROGRESS),
            "sp4_progress": deepcopy(EMPTY_SP4_PROGRESS),
            "briefing": active_specs[sp]["briefing"],
        }
        init_modular_progress(session, diag_id)
        if retry_of:
            session["retry_of"] = retry_of
        return session

    def create(self, learner, sp="SP1", profile_id="PSY-AH-001", variation="standard", case_id=None, diagnosis_id=None):
        resolved_pid = resolve_profile_id(
            profile_id=None if (profile_id == "PSY-AH-001" and (case_id or diagnosis_id)) else profile_id,
            case_id=case_id,
            diagnosis_id=diagnosis_id,
        )
        session = self._new_session(learner, sp, resolved_pid, variation=variation)
        with self.connect() as db:
            db.execute("INSERT INTO sessions VALUES (?,?,?)", (session["id"], session["learner"], json.dumps(session)))
        return session

    def _load(self, db, sid, learner):
        row = db.execute("SELECT data FROM sessions WHERE id=? AND learner=?", (sid, learner)).fetchone()
        if not row:
            raise ValueError("Sesi atau kode latihan tidak sesuai")
        return json.loads(row[0])

    def load(self, sid, learner):
        with self.connect() as db:
            return self._load(db, sid, learner)

    def action(self, sid, learner, revision, request_id, kind, message="", sp=None):
        if not isinstance(request_id, str) or not request_id or len(request_id) > 100:
            raise ValueError("ID permintaan tidak valid")
        payload = json.dumps([kind, message, sp, revision])
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            session = self._load(db, sid, learner)
            cached = db.execute("SELECT payload,result FROM requests WHERE session=? AND request=?", (sid, request_id)).fetchone()
            if cached:
                if cached[0] != payload:
                    raise ValueError("ID permintaan sudah dipakai untuk isi berbeda")
                return json.loads(cached[1])
            if session["revision"] != revision:
                raise ValueError("Sesi telah berubah; muat ulang sebelum mengirim")
            if kind == "close":
                session["state"]["lifecycle"] = "closed"
                response = None
                routing = "session_closed"
            elif kind == "resume":
                if session["state"]["lifecycle"] != "closed":
                    raise ValueError("Akhiri sesi sebelum memulai pertemuan berikutnya")
                session["state"]["lifecycle"] = "active"
                session["state"]["repair_steps"] = 0
                session["encounter_number"] = session.get("encounter_number", 1) + 1
                response = None
                routing = "resumed"
            elif kind == "sp":
                if sp not in {"SP1", "SP2", "SP3", "SP4"}:
                    raise ValueError("Sesi SP tidak dikenal")
                prev_sp = session.get("sp")
                session["sp"] = sp
                diag_id = session.get("diagnosis_id") or detect_diagnosis_id(session.get("profile_id"))
                pack = get_modular_pack(diag_id)
                active_specs = pack["specs"] if pack is not None else SP_SPECS
                session["briefing"] = active_specs[sp]["briefing"]
                session["entry_mode"] = "continued_from_session"
                session.setdefault("sp_transitions", []).append({
                    "from": prev_sp,
                    "to": sp,
                    "at_turn": len(session.get("history") or []),
                    "trust": session["state"]["trust"],
                    "openness": session["state"]["openness"],
                })
                response, routing = None, "sp_changed_without_claiming_success"
            elif kind == "continue_next_sp":
                if session["state"]["lifecycle"] != "closed":
                    raise ValueError("Tutup sesi terlebih dahulu sebelum melanjutkan ke SP berikutnya")
                sp_order = ("SP1", "SP2", "SP3", "SP4")
                prev_sp = session.get("sp", "SP1")
                if sp is not None:
                    if sp not in sp_order:
                        raise ValueError("Sesi SP tujuan tidak dikenal")
                    target_sp = sp
                else:
                    cur_idx = sp_order.index(prev_sp) if prev_sp in sp_order else 0
                    if cur_idx + 1 >= len(sp_order):
                        raise ValueError("Sudah berada di stasiun SP terakhir (SP4)")
                    target_sp = sp_order[cur_idx + 1]
                previous_id = session["id"]
                prev_state = deepcopy(session["state"])
                prev_transitions = deepcopy(session.get("sp_transitions") or [])
                session = self._new_session(
                    learner,
                    target_sp,
                    session["profile_id"],
                    variation=session.get("variation", "standard"),
                )
                # Carry over relationship state WITHOUT claiming prior SP was achieved
                session["state"]["trust"] = prev_state.get("trust", session["state"]["trust"])
                session["state"]["distress"] = prev_state.get("distress", session["state"]["distress"])
                session["state"]["openness"] = prev_state.get("openness", session["state"]["openness"])
                if "relationship_memory" in prev_state:
                    session["state"]["relationship_memory"] = deepcopy(prev_state["relationship_memory"])
                session["state"]["lifecycle"] = "active"
                session["state"]["dismissals"] = 0
                session["state"]["repair_steps"] = 0
                session["entry_mode"] = "continued_from_session"
                session["continued_from"] = {
                    "session_id": previous_id,
                    "from_sp": prev_sp,
                    "to_sp": target_sp,
                    "prior_sp_assumed_achieved": False,
                }
                session["sp_transitions"] = prev_transitions + [{
                    "from": prev_sp,
                    "to": target_sp,
                    "from_session_id": previous_id,
                    "prior_sp_assumed_achieved": False,
                    "trust": session["state"]["trust"],
                    "openness": session["state"]["openness"],
                }]
                db.execute("INSERT INTO sessions VALUES (?,?,?)", (session["id"], session["learner"], json.dumps(session)))
                response, routing = None, "continued_to_next_sp"
            elif kind == "retry_same":
                if session["state"]["lifecycle"] != "closed":
                    raise ValueError("Tutup sesi sebelum mengulang kasus yang sama")
                previous_id = session["id"]
                session = self._new_session(
                    learner,
                    session["sp"],
                    session["profile_id"],
                    retry_of=previous_id,
                    variation=session.get("variation", "standard"),
                )
                db.execute("INSERT INTO sessions VALUES (?,?,?)", (session["id"], session["learner"], json.dumps(session)))
                response, routing = None, "retry_same"
            elif kind == "try_variation":
                if session["state"]["lifecycle"] != "closed":
                    raise ValueError("Tutup sesi sebelum mencoba variasi kasus")
                previous_id = session["id"]
                current_var = session.get("variation", "standard")
                requested_var = (message or "").strip()
                if requested_var:
                    next_var = requested_var
                else:
                    cur_idx = VARIATION_ORDER.index(current_var) if current_var in VARIATION_ORDER else 0
                    next_var = VARIATION_ORDER[(cur_idx + 1) % len(VARIATION_ORDER)]
                session = self._new_session(
                    learner,
                    session["sp"],
                    session["profile_id"],
                    retry_of=previous_id,
                    variation=next_var,
                )
                db.execute("INSERT INTO sessions VALUES (?,?,?)", (session["id"], session["learner"], json.dumps(session)))
                response, routing = None, "try_variation"
            elif kind == "message":
                if not isinstance(message, str) or not message.strip() or len(message) > 2000:
                    raise ValueError("Isi ucapan 1–2000 karakter")
                diag_id = session.get("diagnosis_id") or detect_diagnosis_id(session.get("profile_id"))
                pack = get_modular_pack(diag_id)
                event = classify(message)
                if pack is not None and event == "neutral" and pack["is_dismissive"](message):
                    event = "dismissive"
                if session["state"]["lifecycle"] == "closing":
                    if not any(p in normalize_text(message) for p in ("sampai jumpa", "terima kasih", "akhiri", "baik", "cukup", "istirahat", "besok")):
                        return {"session": session, "response": None, "review_required": True,
                                "notice": "Pasien meminta berhenti. Akhiri percakapan dengan salam penutup terlebih dahulu."}
                    session["state"]["lifecycle"] = "closed"
                    response = "Iya, terima kasih. Sampai bertemu lagi."
                    routing = "closing_acknowledged"
                    session["history"].append({"user": message.strip(), "patient": response,
                                                "event": "closing_acknowledged", "routing": routing,
                                                "state": deepcopy(session["state"])})
                    session["revision"] += 1
                    result = self._action_result(session, response, routing)
                    db.execute("UPDATE sessions SET data=? WHERE id=?", (json.dumps(session), sid))
                    db.execute("INSERT INTO requests VALUES (?,?,?,?)", (sid, request_id, payload, json.dumps(result)))
                    return result
                candidate = transition(session["state"], event)
                active_case = get_profile(session["profile_id"])
                if pack is not None:
                    response, routing, plan = pack["respond"](active_case, session, message, candidate, event)
                else:
                    response, routing, plan = response_for(active_case, session, message, candidate, event)
                if response is None:
                    return {"session": session, "response": None, "review_required": True, "notice": routing}
                if routing in {"closure", "student_closure"}:
                    candidate["candidate_state"]["lifecycle"] = "closing" if routing == "closure" else "closed"
                # A closure coinciding with a safety answer still closes the encounter.
                if candidate["closure_intent"] and routing == "safety_profile":
                    response += " Kita cukupkan dulu, ya."
                    candidate["candidate_state"]["lifecycle"] = "closing"
                session["state"] = candidate["candidate_state"]
                session["history"].append({"user": message.strip(), "patient": response,
                                            "event": event, "routing": routing, "state": deepcopy(session["state"])})
                if plan:
                    session["plans"].append({"proposal": plan, "status": "discussed_not_performed"})
            else:
                raise ValueError("Aksi tidak dikenal")
            session["revision"] += 1
            result = self._action_result(session, response, routing)
            db.execute("UPDATE sessions SET data=? WHERE id=?", (json.dumps(session), session["id"]))
            db.execute("INSERT INTO requests VALUES (?,?,?,?)", (sid, request_id, payload, json.dumps(result)))
            return result

    def _action_result(self, session, response, routing):
        result = {
            "session": session,
            "response": response,
            "review_required": False,
            "notice": routing,
            "routing": routing,
        }
        diag_id = session.get("diagnosis_id") or detect_diagnosis_id(session.get("profile_id"))
        pack = get_modular_pack(diag_id)
        active_specs = pack["specs"] if pack is not None else SP_SPECS
        if session["state"]["lifecycle"] == "closed" and session.get("sp") in active_specs and routing not in {"retry_same", "try_variation"}:
            if pack is not None:
                debrief = pack["evaluate_debrief"](session["sp"], session["history"], active_specs[session["sp"]])
            else:
                debrief = evaluate_sp_session(session["sp"], session["history"], active_specs[session["sp"]])
            session["debrief"] = debrief
            result["debrief"] = debrief
        return result
