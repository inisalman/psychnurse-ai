import gradio as gr

from scenarios.auditory_hallucination import patient_case
from scenarios.behavior_engine import update_patient_state

# Pesan pertama ketika simulasi dimulai
def first_message():
    return [
        {
            "role": "assistant",
            "content": "Kak... kamu perawat baru di sini, ya?"
        }
    ]

# Klasifikasi sederhana respons mahasiswa
# Ini sementara, nanti diganti dengan classifier berbasis LLM
def classify_response(message):
    text = message.lower()

    dismissive = [
        "cuma halusinasi",
        "jangan lebay",
        "jangan berlebihan",
        "bohong",
        "tidak nyata",
        "nggak nyata"
    ]

    empathetic = [
        "saya mengerti",
        "saya paham",
        "saya memahami",
        "boleh cerita",
        "pasti berat",
        "terima kasih sudah cerita"
    ]

    if any(word in text for word in dismissive):
        return "dismissive"

    if any(word in text for word in empathetic):
        return "empathetic"

    return "neutral"

# Menghasilkan respons pasien sementara
def patient_reply(message, response_type, state):
    text = message.lower()

    if response_type == "dismissive":
        return (
            "Mas nggak percaya saa saya? "
            "Ya sudah, saya jadi nggak nyaman cerita."
        )

    if state["trust"] <= 35:
        return "Saya belum nyaman cerita banyak, Mas."

    # Skenario awal tidak memiliki command hallucination
    if any(word in text for word in[
        "menyakiti", "bunuh diri", "menyuruh",
        "perintah", "melukai"
    ]):
        return (
            "Tidak, Mas. Suaranya biasanya "
            "cuma memanggil nama saya."
        )

    if any(word in text for word in[
        "kapan", "malam", "sering", "waktu"
    ]):
        return(
            "Paling sering malam, Mas, "
            "terutama kalau saya sendirian."
        )

    if any(word in text for word in [
        "suara", "dengar", "ganggu"
    ]):
        return (
            "Saya agak takut, mas. "
            "Saya malu cerita ke orang lain."
        )
    return (
        "Saya susah tidur semalam, Mas. "
        "Rasanya ada yang mengganggu."
    )

# Menjalankan satu giliran percakapan
def respond(message, history, state):
    if not message or not message.strip():
        return "", history, state

    # 1. Klasifikasi respons mahasiswa
    label = classify_response(message)

    # 2. Perbarui state pasien
    next_state = update_patient_state(state, label)

    # 3. Generate respons pasien
    reply = patient_reply(
        message,
        label,
        next_state
    )

    # 4. Simpan riwayat percakapan
    next_history = history + [
        {"role": "user", "content": message},
        {"role": "assistant", "content": reply}
    ]

    return "", next_history, next_state

# Memulai ulang simulasi
def reset_simulation():
    return (
        first_message(),
        patient_case["patient_state"].copy(),
        ""
    )

# Antarmuka aplikasi
with gr.Blocks(title="PsychNurse AI") as demo:
    gr.Markdown(
        "**Skenario PSY-AH-001** · "
        "Anda adalah mahasiswa keperawatan yang "
        "berinteraksi untuk pertama kalinya dengan "
        "pasien di ruang jiwa. "
        "Mulailah dengan membangun hubungan terapeutik."
    )

    chatbot = gr.Chatbot(
        value=first_message(),
        height=430,
        show_label=False
    )

    # State disimpan terpisah untuk setiap sesi
    session_state = gr.State(
        lambda: patient_case["patient_state"].copy()
    )

    student_input = gr.Textbox(
        label="Respons mahasiswa",
        placeholder="Ketik respons Anda di sini...",
        lines=2
    )

    with gr.Row():
        send_btn = gr.Button(
            "Kirim",
            variant="Primary"
        )

        reset_btn = gr.Button("Ulangi Simulasi")

    # Kirim lewat Enter
    student_input.submit(
        respond,
        inputs=[student_input, chatbot, session_state],
        outputs=[student_input, chatbot, session_state]
    )

    # Kirim lewat tombol
    send_btn.click(
        respond,
        inputs=[student_input, chatbot, session_state],
        outputs=[student_input, chatbot, session_state]
    )

    # Reset seluruh simulasi
    reset_btn.click(
        reset_simulation,
        outputs=[chatbot, session_state, student_input]
    )

    gr.Markdown(
        "*Prototype rule-based untuk pengembangan. "
        "Belum menggunakan LLM dan bukan alat "
        "penilaian klinis.*"
    )

if __name__ == "__main__":
    demo.launch(inbrowser=True)