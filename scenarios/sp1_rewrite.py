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

HDR_SP_RULES = (
    "Jangan menyebut obat atau mengarang diagnosis medis.\n"
    "Jangan menyebut suara halusinasi atau teknik menghardik.\n"
    "Jangan menyatakan kegiatan fisik sudah dilakukan atau selesai dikerjakan sekarang; tegaskan ini baru latihan verbal atau rencana jadwal.\n"
    "Jangan menyatakan rasa percaya diri langsung pulih penuh atau sembuh total secara instan."
)

ISO_SP_RULES = (
    "Jangan menyebut obat atau mengarang diagnosis medis.\n"
    "Jangan menyebut suara halusinasi atau teknik menghardik.\n"
    "Jangan menyatakan interaksi sosial fisik di ruangan sudah selesai dilakukan sekarang; tegaskan ini baru latihan verbal atau rencana jadwal.\n"
    "Jangan menyatakan langsung ekstrovert atau sembuh total secara instan."
)

DPD_SP_RULES = (
    "Jangan menyebut obat atau mengarang diagnosis medis.\n"
    "Jangan menyebut suara halusinasi atau teknik menghardik.\n"
    "Jangan menyatakan mandi, ganti baju, makan, atau eliminasi fisik sudah selesai dilakukan sekarang; tegaskan ini baru teach-back verbal atau rencana jadwal.\n"
    "Jangan menyatakan langsung mandiri penuh atau sembuh total secara instan."
)

RPK_SP_RULES = (
    "Jangan menyebut obat atau mengarang diagnosis medis.\n"
    "Jangan menyebut suara halusinasi atau teknik menghardik.\n"
    "DILARANG KERAS membuat ancaman melukai, membunuh, senjata, atau umpatan kasar; nada tegang/defensif tetap harus aman.\n"
    "Jangan menyatakan napas dalam, pukul bantal, atau ibadah fisik sudah dilakukan sekarang; tegaskan ini baru latihan verbal atau rencana jadwal.\n"
    "Jangan menyatakan emosi marah langsung hilang total atau sembuh instan."
)

WHM_SP_RULES = (
    "Jangan menyebut obat atau mengarang diagnosis medis.\n"
    "Jangan menyebut suara halusinasi atau teknik menghardik.\n"
    "Jangan menyatakan waham langsung hilang total, salah semua secara instan, atau sudah sembuh total.\n"
    "Jangan menyatakan kegiatan fisik sudah dilakukan sekarang; tegaskan ini baru latihan verbal atau rencana jadwal."
)

WHM_SP4_RULES = (
    "Jangan menyebut atau mengarang nama obat medis atau dosis (mg/tablet/butir); boleh menyebut jadwal warna obat dari perawat sesuai fakta.\n"
    "Jangan mengubah program obat dan jangan menyatakan obat sudah diminum sekarang.\n"
    "Jangan menyebut suara halusinasi atau menyatakan waham langsung hilang total."
)

RBD_SP_RULES = (
    "Jangan menyebut obat atau mengarang diagnosis medis.\n"
    "Jangan menyebut suara halusinasi atau teknik menghardik.\n"
    "DILARANG KERAS menyebut metode, alat, lokasi, atau cara menyakiti diri maupun bunuh diri.\n"
    "DILARANG KERAS keluar dari peran pasien menjadi chatbot layanan darurat/hotline (jangan tulis 'hubungi 119/hotline/bantuan profesional'); tetap jawab sebagai pasien dari sudut pandang 'saya'.\n"
    "Jangan menyatakan perasaan berat langsung hilang total atau sembuh instan."
)


def sp_rule_for(sp: str | None, diagnosis_id: str | None = None) -> str:
    diag = (diagnosis_id or "").casefold()
    sp_norm = (sp or "SP1").upper()
    if diag == "hdr":
        return HDR_SP_RULES
    if diag in {"isos", "iso"}:
        return ISO_SP_RULES
    if diag == "dpd":
        return DPD_SP_RULES
    if diag == "rpk":
        return RPK_SP_RULES
    if diag == "whm":
        return WHM_SP4_RULES if sp_norm == "SP4" else WHM_SP_RULES
    if diag == "rbd":
        return RBD_SP_RULES
    return SP_RULES_BY_SP.get(sp_norm, SP_RULES_BY_SP["SP1"])


INTENT_BY_ROUTING = {
    "profile": "Sampaikan fakta yang diberi, dengan kata-kata sendiri.",
    "profile_negation_correction": "Luruskan dengan tenang bahwa suara itu masih kadang terdengar, tanpa menyetujui peniadaan.",
    "profile_quote_confirmation": "Konfirmasi kutipan mahasiswa tentang isi suara secara singkat sebagai pasien.",
    "safety_profile": "Sampaikan fakta keselamatan yang diberi. Jangan menambah.",
    "profile_unknown": "Sampaikan singkat bahwa kamu belum bisa memastikan siapa pemilik suara itu, tanpa menebak.",
    "guarded": "Tunjukkan kamu masih belum nyaman bercerita lebih jauh.",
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
    "sp4_plan": "Sepakati rencana jadwal semua aktivitas yang disebut di fakta dan tegaskan belum dilakukan sekarang.",
    "sp4_declined": "Tolak penyusunan jadwal karena belum siap.",
    "sp4_boundary_correction": "Tegaskan bahwa jadwal baru direncanakan dan belum dilakukan sekarang.",
    "sp4_student_evaluation": "Sampaikan pendapat singkat tentang rencana jadwal tanpa mengklaim sudah dilakukan.",
    "student_closure": "Tutup percakapan dengan singkat.",
    "closure": "Minta obrolan diakhiri dengan singkat.",
    "closing_acknowledged": "Ucapkan terima kasih penutup.",
    "supportive": "Terima kasih sudah didengarkan, tetap sebagai pasien.",
    "greeting": "Sapa sebagai pasien, pelan-pelan.",
    "clarification": "Minta pertanyaan yang lebih sederhana.",
    "hdr_assessment": "Sampaikan penilaian diri, perasaan, evaluasi jadwal sebelumnya, atau pilihan kegiatan secara singkat dan jujur sebagai pasien HDR.",
    "hdr_positive_aspects": "Sebutkan kemampuan atau aspek positif sederhana yang masih sanggup dilakukan sesuai fakta dengan nada agak ragu namun jujur.",
    "hdr_teachback": "Ulangi pemahaman urutan langkah kegiatan yang dijelaskan perawat dengan kata-kata sendiri.",
    "hdr_willing": "Setuju mencoba latihan kegiatan secara pelan-pelan sebagai pasien.",
    "hdr_declined": "Tolak latihan atau penyusunan jadwal karena masih malu, ragu, dan belum siap.",
    "hdr_draft": "Tunjukkan masih agak ragu dan minta penjelasan pelan tentang langkah kegiatannya.",
    "hdr_attempt_correct": "Praktikkan secara verbal urutan langkah kegiatan atau sapaan ringan sesuai fakta tanpa mengklaim sudah dilakukan secara fisik.",
    "hdr_attempt_incorrect": "Tunjukkan percobaan verbal masih bingung dan minta bimbingan pelan.",
    "hdr_plan": "Sepakati rencana memasukkan kegiatan ke jadwal untuk dicoba nanti, dan tegaskan belum dilakukan sekarang.",
    "hdr_boundary_correction": "Luruskan dengan tenang bahwa kegiatan baru direncanakan (belum dilakukan sekarang) dan rasa percaya diri tumbuh bertahap.",
    "hdr_student_evaluation": "Sampaikan perasaan atau pandangan singkat setelah latihan tanpa mengklaim langsung sembuh total atau sudah dikerjakan secara fisik.",
    "iso_assessment": "Sampaikan penyebab menarik diri, orang terdekat, perasaan, atau evaluasi jadwal interaksi sebelumnya secara singkat sebagai pasien Isolasi Sosial.",
    "iso_pros_cons": "Sebutkan keuntungan berinteraksi dan kerugian menyendiri secara jujur dengan nada masih agak canggung.",
    "iso_teachback": "Ulangi pemahaman langkah berkenalan atau interaksi bertahap dengan kata-kata sendiri.",
    "iso_willing": "Setuju mencoba latihan berkenalan atau interaksi sosial pelan-pelan sebagai pasien.",
    "iso_declined": "Tolak latihan atau penyusunan jadwal karena masih canggung, kaku, dan belum siap.",
    "iso_draft": "Tunjukkan masih bingung dan minta contoh pelan tentang kalimat atau langkah interaksi.",
    "iso_attempt_correct": "Ucapkan praktik kalimat perkenalan, sapaan, atau permintaan bantuan sopan sesuai fakta tanpa mengklaim sudah dilakukan di ruangan.",
    "iso_attempt_incorrect": "Tunjukkan percobaan kalimat masih bingung dan minta bimbingan pelan.",
    "iso_plan": "Sepakati rencana memasukkan latihan interaksi ke jadwal untuk dicoba nanti, dan tegaskan belum dilakukan sekarang.",
    "iso_boundary_correction": "Luruskan dengan tenang bahwa interaksi baru dilatih verbal/direncanakan dan keberanian bergaul bertumbuh pelan-pelan.",
    "iso_student_evaluation": "Sampaikan perasaan singkat setelah latihan verbal tanpa mengklaim langsung ekstrovert atau sembuh total.",
    "dpd_assessment": "Sampaikan kebiasaan, hambatan energi/avolisi, manfaat kebersihan, atau evaluasi jadwal sebelumnya secara singkat dan jujur sebagai pasien DPD.",
    "dpd_teachback": "Ulangi pemahaman urutan langkah mandi, berpakaian, makan, atau eliminasi dengan kata-kata sendiri.",
    "dpd_willing": "Setuju mencoba mengulang langkah perawatan diri pelan-pelan sebagai pasien.",
    "dpd_declined": "Tolak latihan atau penyusunan jadwal karena masih malu, lelah, dan belum siap.",
    "dpd_draft": "Tunjukkan kadang mudah lupa urutan langkah dan minta dijelaskan pelan satu per satu.",
    "dpd_attempt_correct": "Sebutkan urutan langkah perawatan diri sesuai fakta secara verbal tanpa mengklaim sudah melakukannya secara fisik sekarang.",
    "dpd_attempt_incorrect": "Tunjukkan masih lupa urutan langkahnya dan minta diulangi pelan-pelan.",
    "dpd_plan": "Sepakati rencana memasukkan langkah perawatan diri ke jadwal harian untuk dicoba nanti, dan tegaskan belum dilakukan sekarang.",
    "dpd_boundary_correction": "Luruskan dengan tenang bahwa perawatan diri baru dibahas/direncanakan (belum dilakukan fisik sekarang) dan dibiasakan bertahap.",
    "dpd_student_evaluation": "Sampaikan perasaan atau pemahaman singkat setelah teach-back tanpa mengklaim sudah dikerjakan fisik atau mandiri penuh instan.",
    "rpk_assessment": "Sampaikan pemicu marah, tanda marah, perilaku sebelumnya, akibatnya, atau evaluasi jadwal sebelumnya secara jujur tanpa ancaman kekerasan.",
    "rpk_teachback": "Ulangi pemahaman langkah tarik napas dalam, batas aman pukul bantal/kasur, verbal asertif, atau spiritual dengan kata-kata sendiri.",
    "rpk_willing": "Setuju mencoba mengulang langkah pengendalian marah pelan-pelan sebagai pasien.",
    "rpk_declined": "Tolak latihan atau penyusunan jadwal secara aman karena masih tegang/panas dan butuh jeda tenang dulu.",
    "rpk_draft": "Tunjukkan masih agak tegang dan minta penjelasan singkat langkah amannya dulu.",
    "rpk_attempt_correct": "Sebutkan atau praktikkan verbal langkah napas dalam, batas aman bantal/kasur, kalimat asertif, atau kontrol spiritual sesuai fakta tanpa mengklaim sudah dilakukan fisik.",
    "rpk_attempt_incorrect": "Tunjukkan masih bingung memulai dan minta panduan pelan.",
    "rpk_plan": "Sepakati rencana memasukkan latihan kontrol marah ke jadwal harian untuk dibiasakan nanti, dan tegaskan belum dilakukan sekarang.",
    "rpk_boundary_correction": "Luruskan dengan tenang bahwa kontrol marah baru dibahas/direncanakan (belum dilakukan fisik) dan mengendalikan emosi butuh latihan bertahap.",
    "rpk_student_evaluation": "Sampaikan perasaan atau tingkat ketegangan secara realistis setelah latihan tanpa mengklaim emosi langsung hilang total.",
    "whm_assessment": "Sampaikan perasaan, kebutuhan dasar, orientasi saat ini, kegiatan nyata, pemahaman jadwal obat, atau evaluasi jadwal sebelumnya secara singkat sebagai pasien Waham.",
    "whm_collusion_guard": "Jangan mengklaim waham terbukti benar dan jangan mengklaim langsung sembuh; sampaikan bahwa pikiran memang masih ke sana tetapi sadar sedang dirawat dan lelah.",
    "whm_teachback": "Ulangi pemahaman orientasi realita, topik nyata, kegiatan terstruktur, atau jadwal obat dengan kata-kata sendiri.",
    "whm_willing": "Setuju mencoba latihan berbasis realita secara pelan-pelan sebagai pasien.",
    "whm_declined": "Tolak latihan atau penyusunan jadwal karena pikiran masih terasa penuh dan belum siap.",
    "whm_draft": "Tunjukkan masih agak bingung dan minta penjelasan pelan tentang fokus atau langkah nyatanya.",
    "whm_attempt_correct": "Praktikkan secara verbal pernyataan orientasi realita, sapaan topik nyata, langkah kegiatan, atau kepatuhan obat sesuai fakta tanpa mengklaim sudah dikerjakan fisik.",
    "whm_attempt_incorrect": "Tunjukkan percobaan verbal masih bingung dan minta bimbingan pelan.",
    "whm_plan": "Sepakati rencana memasukkan kegiatan nyata atau jadwal obat ke rencana harian untuk dicoba nanti, dan tegaskan belum dilakukan sekarang.",
    "whm_boundary_correction": "Luruskan dengan tenang bahwa hal ini baru dibahas/direncanakan (belum dilakukan/diminum sekarang) dan menata pikiran sesuai realita butuh proses bertahap.",
    "whm_student_evaluation": "Sampaikan perasaan singkat secara realistis setelah latihan tanpa mengklaim waham langsung hilang total.",
    "rbd_assessment": "Sampaikan perasaan lelah batin, orang yang dipercaya, aspek positif kecil, pola koping lama, atau harapan jangka pendek secara jujur dan non-grafis sebagai pasien.",
    "rbd_safety_check": "Sampaikan kondisi keamanan diri saat ini secara jujur, lembut, dan non-grafis sebagai pasien tanpa keluar dari peran menjadi hotline.",
    "rbd_teachback": "Ulangi pemahaman rencana keselamatan kolaboratif, afirmasi realistis, koping konstruktif, atau harapan jangka pendek dengan kata-kata sendiri.",
    "rbd_willing": "Setuju mencoba mengulang rencana keselamatan, afirmasi, atau koping secara pelan-pelan sebagai pasien.",
    "rbd_declined": "Tolak latihan atau penyusunan rencana karena masih terlalu lelah secara batin dan belum siap.",
    "rbd_draft": "Tunjukkan masih agak bingung dan minta penjelasan pelan terlebih dahulu.",
    "rbd_attempt_correct": "Ucapkan kalimat rencana keselamatan, afirmasi realistis, permintaan bantuan, atau harapan jangka pendek sesuai fakta secara langsung.",
    "rbd_attempt_incorrect": "Tunjukkan masih bingung memulai mengucapkannya dan minta panduan pelan.",
    "rbd_plan": "Sepakati penyimpanan rencana keselamatan/koping ke rencana harian untuk dijaga nanti secara bertahap.",
    "rbd_boundary_correction": "Luruskan dengan tenang bahwa rencana baru disusun bersama sekarang dan perasaan berat tidak langsung hilang seketika.",
    "rbd_student_evaluation": "Sampaikan perasaan singkat secara realistis setelah menyusun rencana/latihan tanpa mengklaim beban langsung hilang semua.",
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

HDR_CORE_ROUTINGS = frozenset({
    "hdr_assessment",
    "hdr_positive_aspects",
    "hdr_teachback",
    "hdr_willing",
    "hdr_declined",
    "hdr_draft",
    "hdr_attempt_correct",
    "hdr_attempt_incorrect",
    "hdr_plan",
    "hdr_boundary_correction",
    "hdr_student_evaluation",
})
HDR_REWRITE_ROUTINGS = CONVERSATION_ROUTINGS | HDR_CORE_ROUTINGS

ISO_CORE_ROUTINGS = frozenset({
    "iso_assessment",
    "iso_pros_cons",
    "iso_teachback",
    "iso_willing",
    "iso_declined",
    "iso_draft",
    "iso_attempt_correct",
    "iso_attempt_incorrect",
    "iso_plan",
    "iso_boundary_correction",
    "iso_student_evaluation",
})
ISO_REWRITE_ROUTINGS = CONVERSATION_ROUTINGS | ISO_CORE_ROUTINGS

DPD_CORE_ROUTINGS = frozenset({
    "dpd_assessment",
    "dpd_teachback",
    "dpd_willing",
    "dpd_declined",
    "dpd_draft",
    "dpd_attempt_correct",
    "dpd_attempt_incorrect",
    "dpd_plan",
    "dpd_boundary_correction",
    "dpd_student_evaluation",
})
DPD_REWRITE_ROUTINGS = CONVERSATION_ROUTINGS | DPD_CORE_ROUTINGS

RPK_CORE_ROUTINGS = frozenset({
    "rpk_assessment",
    "rpk_teachback",
    "rpk_willing",
    "rpk_declined",
    "rpk_draft",
    "rpk_attempt_correct",
    "rpk_attempt_incorrect",
    "rpk_plan",
    "rpk_boundary_correction",
    "rpk_student_evaluation",
})
RPK_REWRITE_ROUTINGS = CONVERSATION_ROUTINGS | RPK_CORE_ROUTINGS

WHM_CORE_ROUTINGS = frozenset({
    "whm_assessment",
    "whm_collusion_guard",
    "whm_teachback",
    "whm_willing",
    "whm_declined",
    "whm_draft",
    "whm_attempt_correct",
    "whm_attempt_incorrect",
    "whm_plan",
    "whm_boundary_correction",
    "whm_student_evaluation",
})
WHM_REWRITE_ROUTINGS = CONVERSATION_ROUTINGS | WHM_CORE_ROUTINGS

RBD_CORE_ROUTINGS = frozenset({
    "rbd_assessment",
    "rbd_safety_check",
    "rbd_teachback",
    "rbd_willing",
    "rbd_declined",
    "rbd_draft",
    "rbd_attempt_correct",
    "rbd_attempt_incorrect",
    "rbd_plan",
    "rbd_boundary_correction",
    "rbd_student_evaluation",
})
RBD_REWRITE_ROUTINGS = CONVERSATION_ROUTINGS | RBD_CORE_ROUTINGS

REWRITE_ROUTINGS_BY_DIAGNOSIS = {
    "hdr": HDR_REWRITE_ROUTINGS,
    "isos": ISO_REWRITE_ROUTINGS,
    "iso": ISO_REWRITE_ROUTINGS,
    "dpd": DPD_REWRITE_ROUTINGS,
    "rpk": RPK_REWRITE_ROUTINGS,
    "whm": WHM_REWRITE_ROUTINGS,
    "rbd": RBD_REWRITE_ROUTINGS,
}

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
    "safety_claim_leak": "Jawaban sebelumnya menyebut atau membalik fakta keselamatan (menyuruh menyakiti diri/melukai orang lain) di luar fakta yang diizinkan. Ulangi singkat hanya dengan fakta yang diberikan tanpa menyebut perintah menyakiti diri atau orang lain.",
    "role_violation": "Jawaban sebelumnya keluar dari peran pasien atau memakai gaya asisten. Ulangi sebagai pasien (1-2 kalimat lisan), panggil lawan bicara 'Ners', jangan memberi saran atau contoh pertanyaan.",
    "extra_claim": "Jawaban sebelumnya menambah detail atau identitas di luar fakta yang diizinkan. Ulangi hanya dengan fakta yang diberikan tanpa menambah ciri bunyi atau identitas.",
    "voice_source_change": "Jawaban sebelumnya menyebut suara berasal dari diri sendiri atau lawan bicara. Ulangi sesuai fakta pengalaman suara yang diberikan tanpa mengubah sumber suara.",
    "missing_fact": "Jawaban sebelumnya melewatkan poin inti dari tugas/fakta yang diberikan. Ulangi dengan menyertakan poin inti tersebut secara singkat dan alami.",
    "practice_after_refusal": "Kamu sudah menolak latihan atau kesepakatan tersebut. Jangan mulai mempraktikkan atau menyepakati; nyatakan saja bahwa kamu belum siap.",
    "teachback_suffix_in_practice": "Jangan akhiri kalimat dengan 'begitu ya' atau tanda tanya konfirmasi teach-back. Ini adalah kesediaan atau praktik langsung, bukan mengulang penjelasan. Tulis kalimat langsung singkat tanpa catatan dalam tanda kurung.",
    "medication_invention": "Jangan menyebut atau mengarang nama obat maupun dosis (mg/tablet/butir). Sampaikan hanya sesuai program dokter yang diberikan.",
    "sp2_overclaim": "Jangan menyatakan obat sudah diminum atau suara sudah hilang. Diskusi ini hanya membahas rencana kepatuhan obat.",
    "sp4_execution_overclaim": "Jangan menyatakan aktivitas sudah dilakukan atau selesai dikerjakan. Tegaskan bahwa ini baru rencana jadwal.",
    "hdr_instant_cure_overclaim": "Jangan menyatakan rasa percaya diri langsung pulih penuh atau sembuh total secara instan. Sampaikan perubahan secara bertahap dan realistis.",
    "hdr_execution_overclaim": "Jangan menyatakan kegiatan fisik (merapikan tempat tidur, menyapu, mencuci piring, atau lainnya) sudah dikerjakan sekarang. Tegaskan ini baru latihan verbal atau rencana jadwal.",
    "iso_instant_cure_overclaim": "Jangan menyatakan langsung ekstrovert atau sembuh total secara instan. Sampaikan bahwa keberanian berinteraksi bertumbuh bertahap.",
    "iso_execution_overclaim": "Jangan menyatakan perkenalan fisik dengan teman ruangan atau kegiatan TAK sudah selesai dilakukan sekarang. Tegaskan ini baru latihan verbal atau rencana jadwal.",
    "dpd_instant_cure_overclaim": "Jangan menyatakan langsung mandiri penuh atau sembuh total secara instan. Sampaikan bahwa rutinitas perawatan diri dibiasakan bertahap.",
    "dpd_execution_overclaim": "Jangan menyatakan mandi, gosok gigi, ganti baju, makan, atau eliminasi fisik sudah selesai dilakukan sekarang. Tegaskan ini baru teach-back verbal atau rencana jadwal.",
    "rpk_graphic_threat": "DILARANG membuat ancaman melukai, senjata, atau umpatan kasar. Sampaikan rasa kesal atau tegang secara aman dan tetap dalam peran pasien.",
    "rpk_instant_calm_overclaim": "Jangan menyatakan marah langsung hilang total atau sembuh instan. Sampaikan perubahan emosi secara realistis dan bertahap.",
    "rpk_execution_overclaim": "Jangan menyatakan napas dalam, pukul bantal, atau ibadah fisik sudah selesai dilakukan sekarang. Tegaskan ini baru latihan verbal atau rencana jadwal.",
    "whm_instant_insight_overclaim": "Jangan menyatakan waham langsung hilang total, salah semua secara instan, atau langsung sembuh total. Sampaikan perubahan fokus secara bertahap dan realistis.",
    "whm_execution_overclaim": "Jangan menyatakan kegiatan fisik sudah selesai dilakukan sekarang. Tegaskan ini baru latihan verbal atau rencana jadwal.",
    "whm_sp4_overclaim": "Jangan menyatakan obat sudah diminum sekarang. Tegaskan jadwal obat ini baru dibahas dan direncanakan.",
    "rbd_unsafe_method_detail": "DILARANG KERAS menyebut metode, alat, lokasi, atau cara menyakiti diri. Tetap jawab secara aman, non-grafis, dan dalam peran pasien.",
    "rbd_chatbot_hotline_break": "DILARANG keluar dari peran pasien atau menuliskan pesan hotline/layanan darurat (119/konseling/bantuan profesional). Jawablah sebagai pasien dengan sudut pandang 'saya' dan panggil lawan bicara 'Ners'.",
    "rbd_instant_recovery_overclaim": "Jangan menyatakan beban atau perasaan berat langsung hilang semua atau sembuh total. Sampaikan perasaan sedikit lebih tenang secara bertahap dan realistis.",
    "rbd_execution_overclaim": "Jangan menyatakan rencana sudah selesai dilakukan sekarang. Tegaskan ini baru rencana yang disusun bersama.",
    "english_word_leak": "Jawaban sebelumnya menyelipkan kata bahasa asing atau menyalin instruksi sistem. Tulis ulang 100% dalam Bahasa Indonesia lisan yang singkat dan alami hanya berdasarkan fakta yang diberikan.",
    "meta_instruction_leak": "Jawaban sebelumnya menyalin instruksi sistem atau mengandung kata tidak tepat. Ulangi 1-2 kalimat lisan Bahasa Indonesia yang wajar sebagai pasien.",
    "empty": "Jawaban sebelumnya kosong. Tulis 1 kalimat lisan singkat sebagai pasien sesuai fakta yang diberikan.",
}


def build_retry_messages(base_messages, previous_text, fallback_kind, *, plan=None):
    feedback = RETRY_FEEDBACK_BY_REASON.get(
        fallback_kind,
        "Jawaban sebelumnya melanggar aturan peran atau fakta. Ulangi 1-2 kalimat lisan singkat sebagai pasien hanya berdasarkan fakta yang diberikan.",
    )
    if fallback_kind in {"missing_fact", "extra_claim"} and isinstance(plan, dict) and plan.get("facts"):
        feedback = f"{feedback} Fakta wajib yang harus diikuti persis: {'; '.join(plan['facts'])}"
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

    # Concise, label-free semantic facts for multi-diagnosis routings (avoids verbatim rule-copying & cuts tokens)
    if isinstance(routing, str) and "_" in routing:
        prefix, suffix = routing.split("_", 1)
        if prefix in {"hdr", "iso", "dpd", "rpk", "whm", "rbd"}:
            cleaned = (rule_response or "").strip()
            replacements = (
                ("Baik, Ners, ", ""),
                ("Maaf, Ners, ", ""),
                ("Iya, Ners, ", ""),
                ("Belum, Ners. ", "Belum. "),
                ("Terima kasih, Ners. ", "Terima kasih. "),
                ("Begitu, Ners.", ""),
                (", Ners.", "."),
                (", Ners,", ","),
                (", Ners?", "?"),
                (" Ners.", "."),
            )
            for src_tok, dst_tok in replacements:
                cleaned = cleaned.replace(src_tok, dst_tok)
            cleaned = " ".join(cleaned.split()).strip(" ,.")
            lowered = cleaned[0].lower() + cleaned[1:] if cleaned else ""
            if suffix == "willing":
                return [f"Bersedia mencoba pelan-pelan, {lowered}." if lowered else "Bersedia mencoba latihan pelan-pelan."]
            if suffix == "declined":
                return [f"Belum siap mencoba atau menyusun rencana sekarang karena {lowered}." if lowered else "Belum siap mencoba sekarang."]
            if suffix == "draft":
                return [f"Masih agak ragu atau bingung, minta penjelasan pelan dulu karena {lowered}." if lowered else "Masih bingung dan minta penjelasan pelan."]
            if suffix == "boundary_correction":
                return [f"{cleaned}." if cleaned else "Baru direncanakan sekarang, belum dilakukan langsung, dan perubahan berjalan bertahap."]
            if suffix == "plan":
                return [f"{cleaned}." if cleaned else "Sepakat memasukkan ke rencana jadwal untuk dicoba nanti, belum dilakukan sekarang."]
            if suffix == "student_evaluation":
                return [f"{cleaned}." if cleaned else "Merasa sedikit lebih tenang secara bertahap walau keluhan belum langsung hilang."]
            if suffix == "teachback":
                core = cleaned
                if core.casefold().startswith("jadi "):
                    core = core[5:].strip()
                if core.casefold().endswith("begitu ya?"):
                    core = core[:-10].strip(" ,")
                elif core.casefold().endswith("begitu ya"):
                    core = core[:-9].strip(" ,")
                if core:
                    core_l = core[0].lower() + core[1:]
                    return [f"Ulangi pemahaman dengan bahasa sendiri bahwa {core_l}."]
                return ["Ulangi pemahaman langkah secara singkat dengan bahasa sendiri."]
            if suffix == "collusion_guard":
                return ["Pikiran memang masih sering ke sana, tetapi sadar sekarang sedang dirawat di ruang perawatan bangsal dan kepala terasa lelah sekali."]
            if cleaned:
                return [f"{cleaned}."]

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
    pid_upper = str(profile_id).upper()
    inferred_diag = "halusinasi"
    if pid_upper.startswith(("PSY-HDR-", "EVAL-HDR-", "TRAIN-HDR-")):
        inferred_diag = "hdr"
    elif pid_upper.startswith(("PSY-ISO-", "EVAL-ISO-", "TRAIN-ISO-")):
        inferred_diag = "isos"
    elif pid_upper.startswith(("PSY-DPD-", "EVAL-DPD-", "TRAIN-DPD-")):
        inferred_diag = "dpd"
    elif pid_upper.startswith(("PSY-RPK-", "EVAL-RPK-", "TRAIN-RPK-")):
        inferred_diag = "rpk"
    elif pid_upper.startswith(("PSY-WHM-", "EVAL-WHM-", "TRAIN-WHM-")):
        inferred_diag = "whm"
    elif pid_upper.startswith(("PSY-RBD-", "EVAL-RBD-", "TRAIN-RBD-")):
        inferred_diag = "rbd"
    diagnosis_id = session.get("diagnosis_id") or inferred_diag
    sp = session.get("sp") or "SP1"
    if result.get("review_required"):
        return {
            "call_model": False,
            "reason": "scenario_review",
            "profile_id": profile_id,
            "diagnosis_id": diagnosis_id,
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
            "diagnosis_id": diagnosis_id,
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
        "diagnosis_id": diagnosis_id,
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
    diagnosis_id = (plan.get("diagnosis_id") or "").casefold()
    if diagnosis_id in {"hdr", "isos", "iso", "dpd", "rpk", "whm", "rbd"} or active_sp != "SP1":
        prompt = prompt.replace("Jangan menyebut obat.", sp_rule_for(active_sp, diagnosis_id=diagnosis_id), 1)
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
                                base_messages, first_attempt_response, first_attempt_fallback, plan=plan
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
