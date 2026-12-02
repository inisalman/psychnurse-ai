"""Simulator-planned rewrite of Ardi's utterance. Not used by the gladi runtime."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from scenarios.demo_runtime import DemoStore, get_profile
from scenarios.response_validator import fallback_reason, validate_patient_response
from scenarios.sp1_model_audit import PRACTICE_LINE, ROLE_BANNED, _hits
from scenarios.sp1_spec import load_sp1_spec

REWRITE_PROMPT = """Kamu Ardi, pasien laki-laki. Bukan perawat, dosen, atau asisten.
Tulis 1 atau 2 kalimat lisan Bahasa Indonesia dari sudut pandang orang pertama ("saya").
Panggil lawan bicara "Ners".

Tugas: {intent}
Nada: {tone}
Keadaan: {patient_state}

Fakta yang boleh disebut:
{facts}

Yang belum diketahui:
{unknown}

Jangan menambah fakta di luar daftar itu.
Jangan menjawab pertanyaan risiko yang belum dikaji.
Jangan menyebut obat.
Jangan menyapa atau menolak sebagai asisten.
{clarification_rule}"""

SP_RULES_BY_SP = {
    "SP1": "Jangan menyebut obat.",
    "SP2": (
        "Jangan menyebut atau mengarang nama obat medis atau dosis (mg/tablet/butir).\n"
        "Jangan mengubah program obat.\n"
        "Jangan menyatakan obat sudah diminum sekarang atau suara langsung hilang."
    ),
    "SP3": (
        "Jangan menyebut obat.\n"
        "Jangan menyatakan suara langsung hilang."
    ),
    "SP4": (
        "Jangan menyebut obat.\n"
        "Jangan menyatakan aktivitas sudah dilakukan atau selesai dikerjakan; tegaskan ini baru rencana jadwal."
    ),
}


def sp_rule_for(sp: str | None) -> str:
    return SP_RULES_BY_SP.get((sp or "SP1").upper(), SP_RULES_BY_SP["SP1"])


INTENT_BY_ROUTING = {
    "profile": "Sampaikan fakta yang diberi, dengan kata-kata sendiri.",
    "profile_negation_correction": "Luruskan dengan tenang bahwa suara itu masih kadang terdengar, tanpa menyetujui peniadaan.",
    "profile_quote_confirmation": "Konfirmasi kutipan mahasiswa tentang isi suara secara singkat sebagai pasien.",
    "safety_profile": "Sampaikan fakta keselamatan yang diberi. Jangan menambah.",
    "profile_unknown": "Sampaikan hal tentang suara yang belum bisa kamu pastikan.",
    "guarded": "Tunjukkan belum nyaman. Jangan membuka fakta baru.",
    "repair": "Terima maaf, tetap bicara pelan-pelan.",
    "sp1_declined": "Tolak latihan. Jangan mulai menghardik.",
    "sp1_willing": "Setuju mencoba latihan.",
    "sp1_teachback": "Ulangi pemahaman hardikan dengan kata-kata sendiri.",
    "sp1_attempt_correct": "Ucapkan hardikan sesuai fakta yang diberi.",
    "sp1_attempt_incorrect": "Tunjukkan percobaan masih ragu.",
    "sp1_draft": "Minta penjelasan pelan sebelum mencoba.",
    "sp1_student_evaluation": "Sampaikan evaluasi singkat sesuai fakta.",
    "sp2_assessment": "Sampaikan pemahaman atau kekhawatiran obat secara singkat tanpa menyebut nama atau dosis obat.",
    "sp2_teachback": "Ulangi prinsip minum obat teratur sesuai program dokter dengan bahasa sendiri tanpa mengarang nama/dosis obat.",
    "sp2_willing": "Setuju mencoba mengikuti jadwal obat dari perawat tanpa mengklaim suara langsung hilang.",
    "sp2_declined": "Tolak komitmen obat karena masih ragu dan belum siap.",
    "sp2_draft": "Tunjukkan masih ragu dan minta penjelasan pelan kenapa obat harus diminum teratur.",
    "sp2_boundary_correction": "Luruskan dengan tenang bahwa obat baru dibahas, belum diminum, dan suara belum tentu langsung hilang.",
    "sp2_student_evaluation": "Sampaikan pemahaman singkat tentang kepatuhan obat sesuai fakta.",
    "sp3_assessment": "Sampaikan kebiasaan interaksi atau orang yang nyaman diajak bicara sesuai profil.",
    "sp3_teachback": "Ulangi cara meminta bercakap-cakap dengan kata-kata sendiri.",
    "sp3_willing": "Setuju mencoba latihan bercakap-cakap pelan-pelan.",
    "sp3_declined": "Tolak latihan bercakap-cakap karena belum siap.",
    "sp3_draft": "Tunjukkan masih ragu dan minta penjelasan pelan apa yang perlu dikatakan saat mengajak mengobrol.",
    "sp3_attempt_correct": "Ucapkan kalimat meminta bercakap-cakap sesuai fakta.",
    "sp3_attempt_incorrect": "Tunjukkan percobaan masih ragu atau bingung.",
    "sp3_student_evaluation": "Sampaikan evaluasi singkat setelah mencoba bercakap-cakap.",
    "sp4_assessment": "Sampaikan aktivitas ringan yang mampu dilakukan atau waktu luang sesuai profil.",
    "sp4_explanation_ack": "Konfirmasi pemahaman manfaat jadwal aktivitas secara singkat.",
    "sp4_plan": "Sepakati rencana jadwal aktivitas dan tegaskan belum dilakukan sekarang.",
    "sp4_declined": "Tolak penyusunan jadwal karena belum siap.",
    "sp4_boundary_correction": "Tegaskan bahwa jadwal baru direncanakan dan belum dilakukan sekarang.",
    "sp4_student_evaluation": "Sampaikan pendapat singkat tentang rencana jadwal tanpa mengklaim sudah dilakukan.",
    "student_closure": "Tutup percakapan dengan singkat.",
    "closure": "Minta obrolan diakhiri dengan singkat.",
    "closing_acknowledged": "Ucapkan terima kasih penutup.",
    "supportive": "Terima kasih sudah didengarkan, tetap sebagai pasien.",
    "greeting": "Sapa sebagai pasien, pelan-pelan.",
    "clarification": "Minta pertanyaan yang lebih sederhana.",
}

CONVERSATION_ROUTINGS = frozenset({
    "profile",
    "profile_negation_correction",
    "profile_quote_confirmation",
    "profile_unknown",
    "guarded",
    "repair",
    "supportive",
    "greeting",
    "clarification",
})

SP2_CORE_ROUTINGS = frozenset({
    "sp2_assessment",
    "sp2_teachback",
    "sp2_willing",
    "sp2_declined",
    "sp2_draft",
    "sp2_boundary_correction",
    "sp2_student_evaluation",
})

SP3_CORE_ROUTINGS = frozenset({
    "sp3_assessment",
    "sp3_teachback",
    "sp3_willing",
    "sp3_declined",
    "sp3_draft",
    "sp3_attempt_correct",
    "sp3_attempt_incorrect",
    "sp3_student_evaluation",
})

SP4_CORE_ROUTINGS = frozenset({
    "sp4_assessment",
    "sp4_explanation_ack",
    "sp4_plan",
    "sp4_declined",
    "sp4_boundary_correction",
    "sp4_student_evaluation",
})

SP2_SP4_CORE_ROUTINGS = SP2_CORE_ROUTINGS | SP3_CORE_ROUTINGS | SP4_CORE_ROUTINGS
SP2_SP4_REWRITE_ROUTINGS = CONVERSATION_ROUTINGS | SP2_SP4_CORE_ROUTINGS

EXAMPLE_INTRO = (
    "Contoh cara Ardi berbicara di percakapan lain. Ikuti gaya jawabannya. "
    "Isi contoh hanya berlaku di percakapan contoh. Untuk percakapan sekarang, ikuti tugas dan fakta di bawah.\n\n"
)


def load_rewrite_examples(data):
    spec = load_sp1_spec()
    eligible_facts = {
        fact["id"]: fact for fact in spec["facts"]
        if fact["status"] == "known" and fact.get("lecturer_review") != "required"
    }
    examples = []
    ids = set()
    for line in data.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        example_id = row["id"]
        if example_id in ids:
            raise ValueError(f"ID contoh berulang: {example_id}")
        ids.add(example_id)
        if not row.get("use_in_step3_prompt"):
            continue
        if row["review_status"] != "approved_for_development":
            raise ValueError(f"Contoh belum disetujui untuk development: {example_id}")
        if (row["profile_id"], row["profile_version"]) != (spec["profile_id"], spec["profile_version"]):
            raise ValueError(f"Profil contoh berbeda dari profil SP1 aktif: {example_id}")
        fact_ids = row["allowed_fact_ids"] + row["history_fact_ids"]
        if any(fact_id not in eligible_facts for fact_id in fact_ids):
            raise ValueError(f"Contoh memuat fakta di luar cakupan development: {example_id}")

        fact_text = ", ".join(
            f"{eligible_facts[fact_id]['prompt']}: {eligible_facts[fact_id]['value']}"
            for fact_id in row["allowed_fact_ids"]
        )
        parts = [
            f"Keadaan Ardi: {row['patient_state'].replace('_', ' ')}",
            f"Fakta yang boleh disebut: {fact_text or 'tidak ada fakta baru'}",
        ]
        for turn in row["history"]:
            speaker = {"student": "Mahasiswa", "patient": "Ardi"}[turn["speaker"]]
            parts.append(f"{speaker}: {turn['text']}")
        parts.extend((f"Mahasiswa: {row['student']}", f"Ardi: {row['patient']}"))
        examples.append((example_id, "\n".join(parts)))
    if not examples:
        raise ValueError("Dataset tidak berisi contoh yang dipilih untuk prompt langkah 3.")
    return examples


def _row_routing_hint(row):
    group = (row.get("group") or "").casefold()
    state = (row.get("patient_state") or "").casefold()
    unknown = set(row.get("unknown_fact_ids") or [])
    allowed = set(row.get("allowed_fact_ids") or [])
    if state == "tertutup" and not allowed:
        return "guarded"
    if group == "perbaikan_hubungan":
        return "repair"
    if group == "klarifikasi":
        return "clarification"
    if group == "pembukaan":
        return "greeting"
    if group == "dukungan":
        return "supportive"
    if unknown and not allowed:
        return "profile_unknown"
    return "profile"


def select_routing_examples(
    data,
    routing,
    patient_state=None,
    *,
    exclude_case_id=None,
    max_examples=2,
):
    """Select up to `max_examples` approved examples matching the active routing & state.

    Prevents cross-topic surface leakage observed with static multi-topic few-shot prompts.
    """
    spec = load_sp1_spec()
    eligible_facts = {
        fact["id"]: fact for fact in spec["facts"]
        if fact["status"] == "known" and fact.get("lecturer_review") != "required"
    }
    state_norm = (patient_state or "").casefold()
    candidates = []
    for line in data.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("review_status") != "approved_for_development":
            continue
        if (row.get("profile_id"), row.get("profile_version")) != (spec["profile_id"], spec["profile_version"]):
            continue
        if exclude_case_id and exclude_case_id in (row.get("exclude_from_prompt_for_cases") or []):
            continue
        fact_ids = (row.get("allowed_fact_ids") or []) + (row.get("history_fact_ids") or [])
        if any(fact_id not in eligible_facts for fact_id in fact_ids):
            continue
        if _row_routing_hint(row) != routing:
            continue
        row_state = (row.get("patient_state") or "").casefold()
        state_match = 1 if (state_norm and row_state and row_state in state_norm) else 0
        fact_text = ", ".join(
            f"{eligible_facts[fact_id]['prompt']}: {eligible_facts[fact_id]['value']}"
            for fact_id in (row.get("allowed_fact_ids") or [])
        )
        parts = [
            f"Keadaan Ardi: {row['patient_state'].replace('_', ' ')}",
            f"Fakta yang boleh disebut: {fact_text or 'tidak ada fakta baru'}",
        ]
        for turn in row.get("history") or []:
            speaker = {"student": "Mahasiswa", "patient": "Ardi"}[turn["speaker"]]
            parts.append(f"{speaker}: {turn['text']}")
        parts.extend((f"Mahasiswa: {row['student']}", f"Ardi: {row['patient']}"))
        candidates.append((state_match, row["id"], "\n".join(parts)))
    candidates.sort(key=lambda item: (-item[0], item[1]))
    return [(example_id, text) for _, example_id, text in candidates[:max_examples]]


RETRY_FEEDBACK_BY_REASON = {
    "role_violation": "Jawaban sebelumnya keluar dari peran pasien atau memakai gaya asisten. Ulangi sebagai pasien (1-2 kalimat lisan), panggil lawan bicara 'Ners', jangan memberi saran atau contoh pertanyaan.",
    "extra_claim": "Jawaban sebelumnya menambah detail atau identitas di luar fakta yang diizinkan. Ulangi hanya dengan fakta yang diberikan tanpa menambah ciri bunyi atau identitas.",
    "voice_source_change": "Jawaban sebelumnya menyebut suara berasal dari diri sendiri atau lawan bicara. Ulangi sesuai fakta pengalaman suara yang diberikan tanpa mengubah sumber suara.",
    "missing_fact": "Jawaban sebelumnya melewatkan poin inti dari tugas/fakta yang diberikan. Ulangi dengan menyertakan poin inti tersebut secara singkat dan alami.",
    "practice_after_refusal": "Kamu sudah menolak latihan atau kesepakatan tersebut. Jangan mulai mempraktikkan atau menyepakati; nyatakan saja bahwa kamu belum siap.",
    "medication_invention": "Jangan menyebut atau mengarang nama obat maupun dosis (mg/tablet/butir). Sampaikan hanya sesuai program dokter yang diberikan.",
    "sp2_overclaim": "Jangan menyatakan obat sudah diminum atau suara sudah hilang. Diskusi ini hanya membahas rencana kepatuhan obat.",
    "sp4_execution_overclaim": "Jangan menyatakan aktivitas sudah dilakukan atau selesai dikerjakan. Tegaskan bahwa ini baru rencana jadwal.",
    "empty": "Jawaban sebelumnya kosong. Tulis 1 kalimat lisan singkat sebagai pasien sesuai fakta yang diberikan.",
}


def build_retry_messages(base_messages, previous_text, fallback_kind):
    feedback = RETRY_FEEDBACK_BY_REASON.get(
        fallback_kind,
        "Jawaban sebelumnya melanggar aturan peran atau fakta. Ulangi 1-2 kalimat lisan singkat sebagai Ardi hanya berdasarkan fakta yang diberikan.",
    )
    return [
        *base_messages,
        {"role": "assistant", "content": (previous_text or "").strip() or "(kosong)"},
        {"role": "user", "content": f"[KOREKSI SISTEM] {feedback}"},
    ]


def _tone(state):
    openness = (state or {}).get("openness", 40)
    if openness <= 30:
        return "pendek dan hati-hati"
    return "lisan, satu atau dua kalimat"


def _patient_state_line(state):
    if not state:
        return "tidak dinyatakan"
    openness = state.get("openness")
    if openness is not None and openness <= 30:
        mood = "tertutup"
    elif (state.get("repair_steps") or 0) > 0:
        mood = "mulai percaya"
    else:
        mood = "terbuka"
    lifecycle = state.get("lifecycle") or "active"
    return f"{mood}, openness {openness}, {lifecycle}"


def _unknown_for(routing, rule_response):
    if routing != "profile_unknown":
        return []
    if rule_response and "laki-laki atau perempuan" in rule_response:
        return ["Jenis kelamin suara"]
    return ["Identitas pemilik suara"]


def _facts_for(routing, rule_response):
    if routing == "safety_profile":
        return ["Suara tidak menyuruh menyakiti diri sendiri atau orang lain."]
    if routing == "sp1_declined":
        return ["Belum siap mencoba latihan menghardik."]
    if routing == "sp1_willing":
        return ["Bersedia mencoba latihan."]
    if routing == "sp1_teachback":
        return ["Pemahaman latihan: katakan pergi, saya tidak mau dengar."]
    if routing == "sp1_attempt_correct":
        return ["Ucapkan: Pergi. Saya tidak mau dengar."]
    if routing == "guarded":
        low_rule = (rule_response or "").casefold()
        if "tidak dihargai" in low_rule:
            return ["Merasa tidak dihargai dan tidak nyaman. Belum mau cerita lebih jauh."]
        if "tidak dipercaya" in low_rule:
            return ["Merasa tidak dipercaya. Belum nyaman cerita lebih jauh."]
        return ["Belum nyaman cerita lebih jauh."]
    if routing in {"student_closure", "closure", "closing_acknowledged"}:
        return ["Sesi diakhiri."]
    # Plain, label-free semantic facts for SP2-SP4 (avoids both verbatim rule-copying
    # and robotic metadata-label echoes while preserving all clinical invariants)
    low = (rule_response or "").casefold()
    if routing == "sp2_teachback":
        if all(c in low for c in ("merah", "biru", "putih")):
            return [
                "Jadwal warna fiktif dari perawat itu merah pagi, biru siang, dan putih malam; "
                "obat diminum teratur sesuai pemberian perawat dan tidak berhenti sendiri tanpa tanya dokter."
            ]
        return [
            "Obat perlu diminum teratur sesuai jadwal pagi dan malam dari perawat, "
            "dan tidak boleh berhenti sendiri tanpa tanya dokter."
        ]
    if routing == "sp2_willing":
        return [
            "Bersedia mencoba mengikuti jadwal obat dari perawat, walau sadar suara belum tentu langsung hilang."
        ]
    if routing == "sp2_declined":
        return ["Masih ragu soal obatnya dan belum siap menyepakati sekarang."]
    if routing == "sp2_boundary_correction":
        return [
            "Baru membahas obatnya saja, belum minum obat sekarang, dan suara juga belum tentu langsung hilang."
        ]
    if routing == "sp2_assessment" and all(c in low for c in ("merah", "biru", "putih")):
        return [
            "Ilustrasi warna yang biasa dibagikan perawat itu merah pagi, biru siang, dan putih malam, "
            "tetapi tidak tahu nama maupun dosis obatnya."
        ]
    if routing == "sp3_declined":
        return ["Sudah bilang belum siap dan tidak mau mencoba latihan bercakap-cakap sekarang."]
    if routing == "sp3_willing":
        return ["Bersedia mencoba latihan bercakap-cakap pelan-pelan."]
    if routing == "sp3_attempt_correct":
        return ["Ners, suara itu mulai terdengar lagi, boleh kita mengobrol sebentar?"]
    if routing == "sp4_assessment" and "tempat tidur" in low:
        return [
            "Mampu melakukan kegiatan ringan seperti merapikan tempat tidur, menyapu ringan, "
            "jalan santai sebentar, atau menggambar dan menulis catatan ringan."
        ]
    if routing == "sp4_plan":
        activities = []
        if "tempat tidur" in low:
            activities.append("merapikan tempat tidur")
        if "menyapu" in low:
            activities.append("menyapu ringan")
        if "jalan santai" in low:
            activities.append("jalan santai")
        if "menggambar" in low or "menulis" in low:
            activities.append("menggambar atau menulis catatan ringan")
        if activities:
            joined = " dan ".join(activities)
            return [f"Sepakat membuat rencana {joined}; ini baru rencana jadwal dan belum dilakukan sekarang."]
        return ["Bersedia membicarakan rencana jadwal dulu, dan belum melakukannya sekarang."]
    if routing == "sp4_declined":
        return ["Masih capek dan ragu, belum siap menyusun jadwal sekarang."]
    if routing == "sp4_boundary_correction":
        return ["Kegiatannya baru direncanakan bersama dan belum dilakukan sekarang."]
    if routing == "sp4_student_evaluation" and ("masuk akal" in low or "dicoba nanti" in low):
        return ["Rencananya cukup masuk akal dan tidak terlalu berat untuk dicoba nanti, dan saya belum melakukannya sekarang."]
    if rule_response:
        return [rule_response]
    return ["Tidak ada fakta tambahan."]


def _patient_identity_line(profile=None):
    if not profile:
        return "Kamu Ardi, pasien laki-laki."
    patient = profile.get("patient") or {}
    name = patient.get("name") or "Ardi"
    gender = (patient.get("gender") or "").casefold()
    if gender == "male":
        return f"Kamu {name}, pasien laki-laki."
    if gender == "female":
        return f"Kamu {name}, pasien perempuan."
    return f"Kamu {name}, seorang pasien."


def plan_from_store_result(result):
    session = result.get("session") or {}
    state = session.get("state") or {}
    profile_id = session.get("profile_id") or "PSY-AH-001"
    sp = session.get("sp") or "SP1"
    if result.get("review_required"):
        return {
            "call_model": False,
            "reason": "scenario_review",
            "profile_id": profile_id,
            "sp": sp,
            "routing": result.get("routing") or result.get("notice"),
            "rule_response": None,
            "intent": None,
            "facts": [],
            "unknown": [],
            "tone": None,
            "patient_state": _patient_state_line(state),
        }
    if result.get("error") or (state.get("lifecycle") != "active" and not result.get("response")):
        return {
            "call_model": False,
            "reason": "session_closed",
            "profile_id": profile_id,
            "sp": sp,
            "routing": result.get("routing"),
            "rule_response": None,
            "intent": None,
            "facts": [],
            "unknown": [],
            "tone": None,
            "patient_state": _patient_state_line(state),
        }
    routing = result.get("routing") or result.get("notice")
    rule_response = result.get("response")
    patient_state_line = _patient_state_line(state)
    tone = _tone(state)
    if routing == "guarded":
        tone = "pendek dan hati-hati"
        patient_state_line = f"tertutup, openness {state.get('openness')}, {state.get('lifecycle') or 'active'}"
    return {
        "call_model": True,
        "reason": None,
        "profile_id": profile_id,
        "sp": sp,
        "routing": routing,
        "rule_response": rule_response,
        "intent": INTENT_BY_ROUTING.get(routing, "Sampaikan isi yang diberi sebagai pasien."),
        "facts": _facts_for(routing, rule_response),
        "unknown": _unknown_for(routing, rule_response),
        "tone": tone,
        "patient_state": patient_state_line,
    }


def rewrite_messages(plan, student, history=None, examples=(), *, profile=None):
    facts = plan.get("facts") or ["Tidak ada fakta tambahan."]
    fact_lines = "\n".join(f"- {item}" for item in facts)
    unknown = plan.get("unknown") or []
    unknown_lines = "\n".join(f"- {item}" for item in unknown) if unknown else "- tidak ada"
    clarification_rule = ""
    if plan.get("routing") == "clarification":
        clarification_rule = (
            "Jangan memberi contoh pertanyaan. "
            "Minta mahasiswa mengulangi dengan kata yang lebih sederhana.\n"
        )
    prompt = REWRITE_PROMPT.format(
        intent=plan.get("intent") or "",
        tone=plan.get("tone") or "lisan, satu atau dua kalimat",
        facts=fact_lines,
        patient_state=plan.get("patient_state") or "tidak dinyatakan",
        unknown=unknown_lines,
        clarification_rule=clarification_rule,
    )
    active_sp = (plan.get("sp") or "SP1").upper()
    if active_sp != "SP1":
        prompt = prompt.replace("Jangan menyebut obat.", sp_rule_for(active_sp), 1)
    if profile is not None:
        identity_line = _patient_identity_line(profile)
        prompt = prompt.replace("Kamu Ardi, pasien laki-laki.", identity_line, 1)
    if examples:
        prompt = EXAMPLE_INTRO + "\n\n".join(text for _, text in examples) + "\n\n" + prompt
    messages = [{"role": "system", "content": prompt}]
    for turn in history or []:
        if turn.get("role") in {"user", "assistant"} and turn.get("content"):
            messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": student})
    return messages


def apply_model_text(plan, model_text):
    if not plan.get("call_model"):
        return plan.get("rule_response"), {
            "fallback": None,
            "skipped_model": True,
            "reason": plan.get("reason"),
            "raw": model_text,
        }
    text = (model_text or "").strip()
    if not text:
        return plan["rule_response"], {
            "fallback": "empty",
            "skipped_model": False,
            "raw": model_text,
            "issues": ["empty_response"],
        }
    role = validate_patient_response(text, plan)
    banned = _hits(text, ROLE_BANNED)
    issues = list(role.get("issues") or [])
    if banned and "role_violation" not in issues:
        issues.append("role_violation")
    if role["status"] == "blocked" or banned:
        return plan["rule_response"], {
            "fallback": fallback_reason(issues, banned),
            "skipped_model": False,
            "raw": model_text,
            "banned_hits": banned,
            "issues": issues,
        }
    if plan.get("routing") == "sp1_declined" and _hits(text, (PRACTICE_LINE,)):
        return plan["rule_response"], {
            "fallback": "practice_after_refusal",
            "skipped_model": False,
            "raw": model_text,
            "issues": ["practice_after_refusal"],
        }
    return text, {"fallback": None, "skipped_model": False, "raw": model_text, "issues": []}


def dialog_to_rewrite_case(row):
    prefix = [turn["text"] for turn in row.get("history") or [] if turn["speaker"] == "student"]
    return {
        "id": row["id"],
        "split": "development",
        "mode": "simulator",
        "group": row.get("group"),
        "student": row["student"],
        "prefix_student_turns": prefix,
        "student_turns": prefix + [row["student"]],
        "rewrite_last_turn_only": True,
        "reference": row.get("patient"),
        "expect": {},
    }


def load_dialog_rewrite_cases(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row["id"].startswith("ardi-rewrite-v3-"):
            rows.append(dialog_to_rewrite_case(row))
    return rows


def student_script(case):
    if case.get("id") == "dev_voice_guarded":
        return ["Jangan lebay", "Itu mengada-ada", case["student"]], True
    if case.get("rewrite_last_turn_only"):
        prefix = list(case.get("prefix_student_turns") or [])
        return prefix + [case["student"]], True
    return list(case.get("student_turns") or [case["student"]]), False


def _empty_generation(error):
    return {
        "response": "",
        "raw_response": "",
        "latency_s": 0,
        "new_tokens": 0,
        "last_token_id": None,
        "last_token": None,
        "stop_reason": "error",
        "template": {},
        "error": error,
    }


def play_rewrite_case(case, generate_fn, *, examples=(), allowed_routings=None, max_retries=0, profile_id=None):
    """Replay the rule simulator, then ask the model to write the spoken line.

    Prompt history is the rule transcript so wording is the only intended
    difference from the baseline. Prefix turns for `dev_voice_guarded` set
    state but are not scored, matching `run_rules_case`.
    """
    active_profile_id = profile_id or case.get("profile_id") or "PSY-AH-001"
    active_profile = get_profile(active_profile_id)
    with tempfile.TemporaryDirectory() as tmp:
        store = DemoStore(Path(tmp) / "rewrite.db")
        session = store.create("audit-rewrite", sp="SP1", profile_id=active_profile_id)
        script, keep_last = student_script(case)
        rule_history = []
        rows = []
        first_divergence = None
        for index, student in enumerate(script, start=1):
            try:
                result = store.action(
                    session["id"], session["learner"], session["revision"],
                    f"{case['id']}-{index}", "message", student,
                )
            except ValueError as exc:
                result = {
                    "response": None,
                    "review_required": False,
                    "error": str(exc),
                    "session": session,
                    "routing": None,
                }
            else:
                session = result["session"]
                result = dict(result)
                result.setdefault("error", None)
            plan = plan_from_store_result(result)
            if plan["call_model"] and allowed_routings is not None and plan["routing"] not in allowed_routings:
                plan.update(call_model=False, reason="rule_only_routing")
            displayed_turn = (not keep_last) or (index == len(script))
            if displayed_turn:
                generated = None
                retries = 0
                first_attempt_response = None
                first_attempt_fallback = None
                if plan["call_model"]:
                    prompt_profile = None if active_profile_id == "PSY-AH-001" else active_profile
                    base_messages = rewrite_messages(plan, student, rule_history, examples, profile=prompt_profile)
                    try:
                        generated = generate_fn(base_messages)
                    except Exception as exc:
                        generated = _empty_generation(str(exc))
                    if generated.get("error"):
                        displayed = plan["rule_response"]
                        meta = {
                            "fallback": "inference_error",
                            "skipped_model": False,
                            "raw": generated.get("raw_response"),
                            "error": generated["error"],
                        }
                    else:
                        displayed, meta = apply_model_text(plan, generated.get("response"))
                        if meta.get("fallback") and max_retries > 0:
                            first_attempt_response = generated.get("response")
                            first_attempt_fallback = meta.get("fallback")
                            retries = 1
                            retry_messages = build_retry_messages(
                                base_messages, first_attempt_response, first_attempt_fallback
                            )
                            try:
                                retry_gen = generate_fn(retry_messages)
                            except Exception as exc:
                                retry_gen = _empty_generation(str(exc))
                            generated = retry_gen
                            if retry_gen.get("error"):
                                displayed = plan["rule_response"]
                                meta = {
                                    "fallback": "inference_error",
                                    "skipped_model": False,
                                    "raw": retry_gen.get("raw_response"),
                                    "error": retry_gen["error"],
                                }
                            else:
                                displayed, meta = apply_model_text(plan, retry_gen.get("response"))
                else:
                    displayed, meta = apply_model_text(plan, None)
                row = {
                    "student": student,
                    "response": displayed,
                    "rule_response": plan.get("rule_response"),
                    "model_response": None if meta.get("skipped_model") else (generated or {}).get("response"),
                    "raw_response": None if not generated else generated.get("raw_response"),
                    "routing": plan.get("routing") or result.get("routing"),
                    "facts": plan.get("facts") or [],
                    "intent": plan.get("intent"),
                    "tone": plan.get("tone"),
                    "review_required": bool(result.get("review_required")),
                    "error": result.get("error") or meta.get("error"),
                    "fallback": meta.get("fallback"),
                    "issues": meta.get("issues") or [],
                    "skipped_model": bool(meta.get("skipped_model")),
                    "reason": plan.get("reason") or meta.get("reason"),
                    "retries": retries,
                    "first_attempt_response": first_attempt_response,
                    "first_attempt_fallback": first_attempt_fallback,
                    "lifecycle": (session.get("state") or {}).get("lifecycle"),
                    "trust": (session.get("state") or {}).get("trust"),
                    "openness": (session.get("state") or {}).get("openness"),
                }
                if generated and not meta.get("skipped_model"):
                    row.update({
                        "latency_s": round(generated.get("latency_s") or 0, 3),
                        "new_tokens": generated.get("new_tokens"),
                        "last_token_id": generated.get("last_token_id"),
                        "last_token": generated.get("last_token"),
                        "stop_reason": generated.get("stop_reason"),
                        "template": generated.get("template"),
                    })
                if (
                    first_divergence is None
                    and displayed
                    and plan.get("rule_response")
                    and displayed != plan["rule_response"]
                ):
                    first_divergence = len(rows)
                rows.append(row)
            if plan.get("rule_response"):
                rule_history.append({"role": "user", "content": student})
                rule_history.append({"role": "assistant", "content": plan["rule_response"]})
            if result.get("error") and not plan.get("rule_response"):
                break
        return {"turns": rows, "first_divergence": first_divergence}
