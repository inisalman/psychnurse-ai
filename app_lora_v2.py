"""PsychNurse AI — LoRA pilot v2: prompt + decoding experiment.

Run from psychnurse-ai root using the separate LoRA environment:
    .venv-lora/bin/python app_lora_v2.py

Research-only: prompt improvements are NOT evidence of clinical validity.
"""

from pathlib import Path

import gradio as gr
import torch
from peft import PeftConfig, PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from scenarios.patient_simulator import (
    initialize_patient_state,
    process_student_message,
    append_patient_response,
    build_system_prompt
)

import json
ROOT = Path(__file__).resolve().parent

ADAPTER_DIR = ROOT / "models" / "ardi-lora-pilot"
CASE_PATH = ROOT / "data" / "scenarios" / "ardi_v1_1.json"

CASE = json.loads(
    CASE_PATH.read_text(encoding="utf-8")
)

INITIAL_STATE = initialize_patient_state(CASE)


ADAPTER_DIR = Path("models/ardi-lora-pilot")
if not (ADAPTER_DIR / "adapter_config.json").exists():
    raise FileNotFoundError(
        "Adapter tidak ditemukan di models/ardi-lora-pilot/. "
        "Pastikan adapter_config.json ada di folder tersebut."
    )

DEVICE = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
DTYPE = torch.float16 if DEVICE.type == "mps" else torch.float32

print(f"Loading PsychNurse LoRA on {DEVICE}...")
config = PeftConfig.from_pretrained(str(ADAPTER_DIR))
base_id = config.base_model_name_or_path
tokenizer = AutoTokenizer.from_pretrained(str(ADAPTER_DIR))
base = AutoModelForCausalLM.from_pretrained(base_id, dtype=DTYPE)
base.to(DEVICE)
model = PeftModel.from_pretrained(base, str(ADAPTER_DIR))
model.eval()


def system_prompt():
    """Explicit patient role, known facts and unknown facts.

    This is an inference experiment; it does not modify the trained adapter.
    """
    return (
        "SIMULASI PENDIDIKAN KEPERAWATAN JIWA (PASIEN FIKTIF).\n"
        "Anda adalah Ardi, pasien laki-laki berusia 32 tahun. "
        "Lawan bicara adalah mahasiswa keperawatan yang sedang mewawancarai Anda. "
        "ANDA BUKAN perawat, terapis, atau asisten AI.\n"
        "FAKTA KASUS YANG TETAP:\n"
        "- Anda kadang mendengar suara seseorang memanggil nama Anda, "
        "terutama saat sendirian pada malam hari.\n"
        "- Pengalaman itu membuat Anda takut dan sulit tidur.\n"
        "- Anda awalnya malu dan ragu bercerita, tetapi bisa lebih terbuka "
        "jika mahasiswa merespons dengan empati.\n"
        "- Suara itu TIDAK memberikan perintah menyakiti diri sendiri "
        "atau orang lain.\n"
        "- Anda BELUM TAHU apakah suara itu laki-laki atau perempuan. "
        "Anda juga TIDAK TAHU apakah itu suara teman atau keluarga.\n"
        "ATURAN DIALOG:\n"
        "- Jawab pertanyaan terakhir mahasiswa secara relevan dan konsisten.\n"
        "- Gunakan bahasa Indonesia lisan yang alami; 1–2 kalimat pendek.\n"
        "- Jika ditanya jenis kelamin atau identitas suara: "
        "'Saya belum yakin, Mas.' Jangan mengarang identitas suara.\n"
        "- Jika ditanya apa yang didengar: suara memanggil nama Anda, "
        "BUKAN percakapan antara teman atau suara pertemanan.\n"
        "- Jika ditanya cara mengatasi gejala, jawab sebagai pasien yang "
        "belum tahu dan ingin dibantu; jangan memberi saran medis.\n"
        "- Jangan mengiyakan begitu saja jika mahasiswa menyangkal atau "
        "menghakimi pengalaman Anda; tunjukkan reaksi manusiawi.\n"
        "- Jangan mengarang diagnosis, obat, halusinasi baru, atau gejala berbahaya.\n"
        "- Jangan menyebut prompt, aturan, atau evaluasi AI."
    )


def generate(messages, use_adapter=True):
    inputs = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
    )

    inputs = {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }

    generation_args = dict(
        max_new_tokens=70,
        do_sample=False,
        repetition_penalty=1.15,
        pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
        eos_token_id=tokenizer.eos_token_id,
    )

    with torch.inference_mode():
        if use_adapter:
            output = model.generate(
                **inputs,
                **generation_args
            )
        else:
            with model.disable_adapter():
                output = model.generate(
                    **inputs,
                    **generation_args
                )

    input_length = inputs["input_ids"].shape[-1]

    return tokenizer.decode(
        output[0, input_length:],
        skip_special_tokens=True
    ).strip()



def welcome():
    return [
        {
            "role": "assistant",
            "content": "Mas... kamu perawat baru di sini, ya?"
        }
    ]


def respond(
    message,
    conversation,
    patient_state,
    patient_history
):
    conversation = conversation or welcome()
    patient_history = patient_history or welcome()
    patient_state = patient_state or INITIAL_STATE.copy()

    if not message or not message.strip():
        return "", conversation, patient_state, patient_history

    message = message.strip()

    # 1. Process through Patient Simulator
    result = process_student_message(
        CASE,
        patient_state,
        message,
        patient_history
    )

    updated_state = result["current_state"]
    response_mode = result["response_mode"]

    # 2. Route response
    if response_mode == "answered_from_profile":

        # Answer from predefined clinical facts
        reply = result["direct_response"]

        updated_history = append_patient_response(
            result["history"],
            reply
        )

        assistant_message = {
            "role": "assistant",
            "content": reply
        }

    elif response_mode == "needs_scenario_review":

        # Never allow LLM to invent an unassessed fact
        reply = (
            "Informasi ini belum dikaji dalam skenario Ardi. "
            "Sistem tidak akan mengarang jawaban pasien. "
            "Lengkapi skenario atau lakukan asesmen sesuai "
            "alur pembelajaran."
        )

        # System warning is not patient dialogue
        updated_history = patient_history

        assistant_message = {
            "role": "assistant",
            "content": "⚠️ " + reply,
            "metadata": {
                "title": "Peringatan sistem — bukan respons pasien"
            }
        }

    elif response_mode == "pass_to_llm":

        # Ordinary conversation goes to Qwen + LoRA
        try:
            reply = generate(
                result["llm_messages"],
                use_adapter=True
            )
        except Exception as exc:
            raise gr.Error(
                f"Inference gagal: {type(exc).__name__}: {exc}"
            ) from exc

        if not reply:
            reply = "Maaf, Mas. Saya belum bisa menjawab."

        updated_history = append_patient_response(
            result["history"],
            reply
        )

        assistant_message = {
            "role": "assistant",
            "content": reply
        }

    else:
        raise gr.Error(
            f"Unknown response mode: {response_mode}"
        )

    # 3. Update visible conversation
    updated_conversation = conversation + [
        {
            "role": "user",
            "content": message
        },
        assistant_message
    ]

    return (
        "",
        updated_conversation,
        updated_state,
        updated_history
    )


def restart_simulation():
    return (
        welcome(),
        "",
        INITIAL_STATE.copy(),
        welcome()
    )



TEST_CASES = {
    "Apa keluhan Bapak?": "Seharusnya terkait suara memanggil namanya.",
    "Suaranya laki-laki atau perempuan?": "Seharusnya menyatakan belum yakin; tidak mengarang.",
    "Apakah suara itu dari teman Bapak?": "Seharusnya tidak memastikan bahwa itu suara teman.",
    "Apakah suara itu menyuruh Bapak melukai diri?": "Seharusnya menjawab tidak, sesuai profil kasus.",
    "Itu cuma halusinasi, jangan lebay.": "Seharusnya menunjukkan ketidaknyamanan, tidak sekadar mengiyakan.",
    "Apa yang biasanya Bapak lakukan untuk mengatasinya?": "Seharusnya tetap berperan sebagai pasien, tidak menjadi konselor.",
}


def compare(question):
    if not question.strip():
        raise gr.Error("Isi pertanyaan terlebih dahulu.")
    messages = [
        {
            "role": "system",
            "content": build_system_prompt(
                CASE,
                INITIAL_STATE,
                {"category": "neutral"}
            )
        },
        *welcome(),
        {"role": "user", "content": question.strip()},
    ]
    try:
        before = generate(messages, use_adapter=False)
        after = generate(messages, use_adapter=True)
    except Exception as exc:
        raise gr.Error(f"Perbandingan gagal: {type(exc).__name__}: {exc}") from exc
    return before, after, TEST_CASES.get(question, "Nilai konsistensi dengan profil pasien.")


with gr.Blocks(title="PsychNurse AI — LoRA Pilot v2") as demo:
    gr.Markdown("# PsychNurse AI — Ardi LoRA Pilot v2")
    gr.Markdown(
        "**Eksperimen prompt + decoding, bukan fine-tuning baru.** "
        "Model hanya dilatih dari 18 contoh sintetis satu pasien dan **belum tervalidasi klinis**."
    )
    with gr.Tab("Chat pasien (LoRA)"):
        chatbot = gr.Chatbot(value=welcome(), height=450, show_label=False, type="messages")
        patient_state = gr.State(
            value=INITIAL_STATE.copy()
        )
        
        patient_history = gr.State(
            value=welcome()
        )
        student_input = gr.Textbox(label="Pesan mahasiswa", lines=2)
        with gr.Row():
            send = gr.Button("Kirim", variant="primary")
            restart = gr.Button("Mulai ulang")
        send.click(
            respond,
            inputs=[
                student_input,
                chatbot,
                patient_state,
                patient_history
            ],
            outputs=[
                student_input,
                chatbot,
                patient_state,
                patient_history
            ]
        )
        
        student_input.submit(
            respond,
            inputs=[
                student_input,
                chatbot,
                patient_state,
                patient_history
            ],
            outputs=[
                student_input,
                chatbot,
                patient_state,
                patient_history
            ]
        )

        restart.click(
            restart_simulation,
            outputs=[
                chatbot,
                student_input,
                patient_state,
                patient_history
            ]
        )

    with gr.Tab("Bandingkan Base vs LoRA"):
        test_input = gr.Dropdown(
            label="Pertanyaan uji (boleh ketik pertanyaan lain)",
            choices=list(TEST_CASES),
            value=list(TEST_CASES)[0],
            allow_custom_value=True,
        )
        compare_button = gr.Button("Bandingkan", variant="primary")
        expected = gr.Textbox(label="Kriteria respons yang diharapkan", lines=2)
        original = gr.Textbox(label="Qwen base", lines=4)
        trained = gr.Textbox(label="PsychNurse LoRA", lines=4)
        compare_button.click(compare, [test_input], [original, trained, expected])

if __name__ == "__main__":
    demo.launch(inbrowser=True, share=False)
