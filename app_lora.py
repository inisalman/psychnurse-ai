"""PsychNurse AI — local LoRA pilot demo (not clinically validated).

Run from psychnurse-ai project root after extracting adapter to
models/ardi-lora-pilot:
    uv add 'torch>=2.6,<3' 'transformers>=4.56,<5' 'peft>=0.17,<1'
    uv run python app_lora.py
"""

from pathlib import Path

import gradio as gr
import torch
from peft import PeftConfig, PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from scenarios.auditory_hallucination import patient_case

ADAPTER_DIR = Path("models/ardi-lora-pilot")
if not (ADAPTER_DIR / "adapter_config.json").exists():
    raise FileNotFoundError(
        "Adapter tidak ditemukan. Ekstrak ZIP ke models/ardi-lora-pilot/ "
        "hingga adapter_config.json ada di dalam folder tersebut."
    )

DEVICE = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
DTYPE = torch.float16 if DEVICE.type == "mps" else torch.float32

print(f"Loading patient simulator on {DEVICE}...")
config = PeftConfig.from_pretrained(str(ADAPTER_DIR))
base_id = config.base_model_name_or_path
tokenizer = AutoTokenizer.from_pretrained(str(ADAPTER_DIR))
base = AutoModelForCausalLM.from_pretrained(base_id, dtype=DTYPE)
base.to(DEVICE)
model = PeftModel.from_pretrained(base, str(ADAPTER_DIR))
model.eval()


def system_prompt():
    profile = patient_case["hidden_profile"]
    # Match the style and role instructions in the 18-example SFT pilot.
    return (
        "Anda sedang memerankan pasien fiktif dalam simulasi pendidikan "
        "keperawatan jiwa.\n"
        f"Nama pasien: {patient_case['name']}.\n"
        f"Usia: {patient_case['age']} tahun.\n"
        "Keluhan: mendengar suara seseorang memanggil nama ketika sendirian, "
        "terutama pada malam hari.\n"
        f"Pencetus: {profile['trigger']}.\n"
        f"Emosi utama: {profile['emotion']}.\n"
        "Pasien awalnya berhati-hati ketika berbicara.\n"
        "Dalam skenario ini suara tidak memerintahkan pasien menyakiti "
        "diri sendiri atau orang lain.\n"
        "Jawab sebagai pasien dengan bahasa Indonesia alami, singkat, "
        "dan sesuai konteks.\n"
        "Jangan menjadi perawat atau memberikan nasihat medis.\n"
        "Jangan mengarang diagnosis, obat, atau gejala baru."
    )


def generate(messages, use_adapter=True):
    inputs = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
    ).to(DEVICE)
    generation_args = dict(
        input_ids=inputs,
        max_new_tokens=90,
        do_sample=False,  # deterministic for easy side-by-side comparisons
        pad_token_id=tokenizer.eos_token_id,
        eos_token_id=tokenizer.eos_token_id,
    )
    with torch.inference_mode():
        if use_adapter:
            tokens = model.generate(**generation_args)
        else:
            with model.disable_adapter():
                tokens = model.generate(**generation_args)
    return tokenizer.decode(tokens[0, inputs.shape[-1]:], skip_special_tokens=True).strip()


def welcome():
    return [{"role": "assistant", "content": "Mas... kamu perawat baru di sini, ya?"}]


def respond(message, conversation):
    conversation = conversation or welcome()
    if not message or not message.strip():
        return "", conversation
    messages = [{"role": "system", "content": system_prompt()}]
    messages.extend(conversation)
    messages.append({"role": "user", "content": message.strip()})
    try:
        reply = generate(messages, use_adapter=True)
    except Exception as exc:
        raise gr.Error(f"Gagal menjalankan model: {type(exc).__name__}: {exc}") from exc
    updated = conversation + [
        {"role": "user", "content": message.strip()},
        {"role": "assistant", "content": reply or "(Tidak ada respons)"},
    ]
    return "", updated


def compare(question):
    if not question or not question.strip():
        raise gr.Error("Isi pertanyaan terlebih dahulu.")
    messages = [
        {"role": "system", "content": system_prompt()},
        *welcome(),
        {"role": "user", "content": question.strip()},
    ]
    try:
        before = generate(messages, use_adapter=False)
        after = generate(messages, use_adapter=True)
    except Exception as exc:
        raise gr.Error(f"Perbandingan gagal: {type(exc).__name__}: {exc}") from exc
    return before, after


with gr.Blocks(title="PsychNurse AI — LoRA Pilot") as demo:
    gr.Markdown("# PsychNurse AI — Ardi LoRA Pilot")
    gr.Markdown(
        "**Research prototype.** Model menggunakan LoRA hasil training 18 contoh "
        "sintetis. Respons belum tervalidasi secara klinis, bukan untuk pasien nyata."
    )
    with gr.Tab("Chat dengan pasien (LoRA)"):
        chatbot = gr.Chatbot(
    value=welcome(),
    height=450,
    show_label=False,
    type="messages"
)
        student_input = gr.Textbox(label="Pesan mahasiswa", lines=2)
        with gr.Row():
            send = gr.Button("Kirim", variant="primary")
            restart = gr.Button("Mulai ulang")
        send.click(respond, [student_input, chatbot], [student_input, chatbot])
        student_input.submit(respond, [student_input, chatbot], [student_input, chatbot])
        restart.click(lambda: (welcome(), ""), outputs=[chatbot, student_input])

    with gr.Tab("Bandingkan Base vs LoRA"):
        test_input = gr.Textbox(
            label="Pertanyaan mahasiswa",
            value="Bapak mendengar suara seperti apa?",
        )
        compare_button = gr.Button("Bandingkan", variant="primary")
        original = gr.Textbox(label="Qwen base model", lines=4)
        trained = gr.Textbox(label="PsychNurse LoRA", lines=4)
        compare_button.click(compare, [test_input], [original, trained])

if __name__ == "__main__":
    demo.launch(inbrowser=True, share=False)
