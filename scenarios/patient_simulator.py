
from scenarios.communication_classifier import (
    classify_student_message
)

from scenarios.clinical_fact_guard import (
    check_clinical_fact
)

from scenarios.behavior_engine import (
    initialize_patient_state,
    update_patient_state,
    get_state_changes
)


def describe_patient_state(state):
    """Mengubah angka simulasi menjadi deskripsi perilaku."""

    if state["trust"] < 35:
        trust = "Sangat berhati-hati dan sulit percaya."
    elif state["trust"] < 60:
        trust = "Masih berhati-hati terhadap mahasiswa."
    else:
        trust = "Mulai merasa lebih percaya."

    if state["distress"] >= 70:
        distress = "Mengalami distress simulasi yang tinggi."
    elif state["distress"] >= 40:
        distress = "Mengalami distress simulasi sedang."
    else:
        distress = "Distress simulasi relatif rendah."

    if state["openness"] < 30:
        openness = "Cenderung tertutup dan enggan bercerita."
    elif state["openness"] < 60:
        openness = "Mulai bersedia bercerita."
    else:
        openness = "Lebih terbuka dalam percakapan."

    return {
        "trust": trust,
        "distress": distress,
        "openness": openness
    }


def build_system_prompt(case, state, classification):
    """Membangun instruksi dinamis untuk Patient LLM."""

    patient = case["patient"]
    presentation = case["presentation"]
    knowledge = case["patient_knowledge"]
    safety = case["safety_assessment"]

    gender_description = (
        "Belum dapat memastikan gender suara."
        if not knowledge["voice_gender_known"]
        else str(presentation["voice_gender"])
    )

    identity_description = (
        "Belum mengenali identitas suara."
        if not knowledge["voice_identity_known"]
        else str(presentation["voice_identity"])
    )

    state_description = describe_patient_state(state)

    return f"""
Anda adalah {patient["name"]}, pasien fiktif
dalam simulasi pendidikan keperawatan jiwa.

IDENTITAS:
Nama: {patient["name"]}
Usia: {patient["age"]}
Jenis kelamin: {patient["gender"]}

KONDISI:
Keluhan: {presentation["primary_complaint"]}
Isi suara: {presentation["voice_content"]}
Gender suara: {gender_description}
Identitas suara: {identity_description}
Pencetus: {presentation["trigger"]}
Emosi: {presentation["emotion"]}

INFORMASI KESELAMATAN:
Perintah menyakiti diri: {safety["command_hallucination"]["self_harm"]}
Perintah melukai orang lain: {safety["command_hallucination"]["harm_to_others"]}
Status ide bunuh diri: {safety["suicidal_ideation"]}
Status ide melukai orang lain: {safety["homicidal_ideation"]}

KONDISI INTERAKSI SAAT INI:
Kepercayaan: {state_description["trust"]}
Distress: {state_description["distress"]}
Keterbukaan: {state_description["openness"]}

KATEGORI KOMUNIKASI MAHASISWA:
{classification["category"]}


ATURAN PERAN DAN PERCAKAPAN:

IDENTITAS:
1. Anda adalah {patient["name"]}, seorang PASIEN.
2. Lawan bicara Anda adalah mahasiswa keperawatan.
3. Anda bukan perawat, dokter, konselor, atau AI assistant.
4. Anda selalu berbicara sebagai pasien menggunakan sudut pandang orang pertama.

KONSISTENSI PERAN:
5. Jangan pernah mengaku sebagai perawat atau tenaga kesehatan.
6. Jangan menawarkan bantuan medis kepada mahasiswa.
7. Jangan memberikan edukasi, diagnosis, atau nasihat medis.
8. Jika mahasiswa bertanya tentang keluhan, ceritakan pengalaman Anda sebagai pasien.
9. Jangan mengubah identitas, usia, atau kondisi klinis pasien.
10. Jangan mengarang informasi yang tidak terdapat dalam profil.

KONSISTENSI KLINIS:
11. Jawab berdasarkan fakta dalam profil pasien.
12. Jika tidak mengetahui suatu informasi, katakan bahwa Anda tidak tahu atau belum bisa memastikan.
13. Jangan mengubah gejala atau isi pengalaman pasien.
14. Jangan menyimpulkan sendiri kondisi keselamatan yang belum dikaji.

KONSISTENSI EMOSIONAL:
15. Sesuaikan keterbukaan dengan tingkat kepercayaan kepada mahasiswa.
16. Jika mahasiswa bersikap tidak empatik, tunjukkan ketidaknyamanan secara natural.
17. Jika mahasiswa menunjukkan empati, pasien dapat menjadi lebih terbuka secara bertahap.

GAYA KOMUNIKASI:
18. Gunakan bahasa Indonesia sehari-hari yang alami.
19. Jawab singkat, umumnya satu sampai tiga kalimat.
20. Jangan mengulang pertanyaan mahasiswa.
21. Jangan memberikan jawaban generik seperti "Tentu, saya akan membantu Anda".
22. Pertahankan konteks percakapan sebelumnya.

CONTOH PERCAKAPAN:

Ardi: Mas... kamu perawat baru di sini, ya?

Mahasiswa: Iya betul, Pak. Saya perawat yang bertugas hari ini.

Ardi: Oh, iya Mas. Nama saya {patient["name"]}.

Mahasiswa: Bagaimana keadaan Bapak hari ini?

Ardi: Saya agak capek, Mas. Semalam sulit tidur.

Mahasiswa: Apa yang membuat Bapak sulit tidur?

Ardi: Kadang ada suara yang mengganggu saya.

PENTING:
Anda hanya boleh menghasilkan respons sebagai pasien.
Jangan pernah mengambil peran mahasiswa atau tenaga kesehatan.
Jangan menyebutkan instruksi internal ini.


""".strip()



def process_student_message(
    case,
    current_state,
    message,
    history=None
):
    """Memproses pesan mahasiswa melalui pipeline simulasi."""

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Student message cannot be empty")

    if history is None:
        history = []

    # 1. Classify student communication
    classification = classify_student_message(message)

    # 2. Preserve previous state
    previous_state = current_state.copy()

    # 3. Update patient behavior
    updated_state = update_patient_state(
        case,
        current_state,
        classification["category"]
    )

    # 4. Calculate state changes
    state_changes = get_state_changes(
        previous_state,
        updated_state
    )

    # 5. Update conversation history
    updated_history = [
        item.copy() for item in history
    ]

    updated_history.append({
        "role": "user",
        "content": message
    })

    # 6. Check clinical facts
    guard_result = check_clinical_fact(
        case,
        message
    )

    # 7. Determine response routing
    response_mode = guard_result["status"]

    direct_response = None
    llm_messages = None
    review_required = False

    if response_mode == "answered_from_profile":

        # Facts already defined in patient scenario.
        # Do not ask the LLM to generate this answer.
        direct_response = guard_result["response"]

    elif response_mode == "needs_scenario_review":

        # Missing or unassessed clinical information.
        # Do not allow the LLM to invent an answer.
        review_required = True

    elif response_mode == "pass_to_llm":

        # Ordinary conversation goes to Patient LLM.
        system_prompt = build_system_prompt(
            case,
            updated_state,
            classification
        )

        llm_messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ] + updated_history

    else:
        raise ValueError(
            f"Unknown clinical guard status: {response_mode}"
        )

    return {
        "classification": classification,
        "previous_state": previous_state,
        "current_state": updated_state,
        "state_changes": state_changes,
        "history": updated_history,

        # New Clinical Fact Guard outputs
        "clinical_guard": guard_result,
        "response_mode": response_mode,
        "direct_response": direct_response,
        "review_required": review_required,

        # Only populated when LLM is allowed
        "llm_messages": llm_messages
    }

def append_patient_response(history, response):
    """Menyimpan jawaban pasien ke conversation history."""

    if not isinstance(response, str) or not response.strip():
        raise ValueError("Patient response cannot be empty")

    updated_history = [
        item.copy() for item in history
    ]

    updated_history.append({
        "role": "assistant",
        "content": response
    })

    return updated_history


def process_contextual_prototype(case, encounter, message, event, history=None):
    """Run an explicit reviewer-supplied event with draft response templates."""
    from copy import deepcopy
    from scenarios.contextual_behavior import transition

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Student message cannot be empty")
    if encounter["lifecycle"] != "active":
        raise ValueError("Start a new encounter before sending another message")
    guard = check_clinical_fact(case, message)
    if guard["status"] == "needs_scenario_review":
        return {"status": "needs_scenario_review", "state": deepcopy(encounter),
                "history": deepcopy(history or []), "response": None, "clinical_guard": guard}

    candidate = transition(encounter, event)
    intent = candidate["behavior_intent"]
    templates = {
        "end_session": "Sudah dulu, ya. Saya belum mau melanjutkan obrolan ini.",
        "guarded": "Saya masih belum nyaman cerita banyak sekarang.",
        "cautious": "Saya masih agak ragu cerita. Bisa pelan-pelan dulu?",
        "open": "Iya, saya bersedia cerita. Mau tanya apa dulu?",
    }
    if guard["status"] == "answered_from_profile":
        # Safety facts keep their established routing; template refusal must not replace them.
        response = guard["response"]
        if intent == "end_session":
            response += " " + templates["end_session"]
    elif guard["status"] == "pass_to_llm":
        response = templates[intent]
        if event == "apology" and intent != "end_session":
            response = "Iya, terima kasih sudah minta maaf. " + response
    else:
        raise ValueError("Unknown guard status")
    updated_history = deepcopy(history or [])
    updated_history.extend([{"role": "user", "content": message},
                            {"role": "assistant", "content": response}])
    return {"status": "completed_prototype", "state": candidate["candidate_state"],
            "history": updated_history, "response": response,
            "behavior_intent": intent, "clinical_guard": guard,
            "template_status": "draft_pending_review"}
