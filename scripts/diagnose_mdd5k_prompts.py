import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

VALIDATION_PATH = ROOT / (
    "data/processed/sft_candidates/mdd5k_pilot/"
    "split_preview/validation.jsonl"
)
SUITE_PATH = ROOT / "data/evaluation/mdd5k_interview_dev_v2.json"

# Ambil contoh validation yang sudah dipakai pada eksperimen sebelumnya.
records = [
    json.loads(line)
    for line in VALIDATION_PATH.read_text(encoding="utf-8").splitlines()
    if line.strip()
]
validation_prompt = records[0]["prompt"][0]["content"]

# Susun ulang prompt yang dipakai pada eksperimen multi-turn.
suite = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
profile = suite["profile"]

interview_prompt = (
    "Perankan pasien fiktif dalam simulasi pendidikan keperawatan jiwa. "
    "Lawan bicara adalah mahasiswa keperawatan. "
    "Jawab sebagai pasien dalam sudut pandang orang pertama, "
    "menggunakan Bahasa Indonesia sehari-hari, satu sampai tiga kalimat. "
    "Jangan menjadi asisten AI atau tenaga kesehatan. "
    "Pertahankan fakta skenario dan jangan mengarang informasi tambahan.\n"
    "FAKTA SKENARIO:\n"
    + "\n".join(profile["known_facts"])
    + "\nBELUM DITETAPKAN DALAM PROFIL:\n"
    + "\n".join(profile["not_specified_in_this_minimal_profile"])
    + "\nJika informasi belum ditetapkan, jangan memastikan jawabannya. "
    "Informasi keselamatan yang belum ditetapkan tidak berarti disangkal."
)

questions = {
    "perasaan": "Saat suara itu muncul, apa yang Anda rasakan?",
    "coping": "Apa yang biasanya Anda coba lakukan ketika mendengar suara itu?",
    "durasi_parafrase": "Biasanya suara itu terdengar berapa menit?",
    "identitas": "Anda tahu siapa pemilik suara itu?",
}
question = questions["perasaan"]

print("Pertanyaan diagnosis:", len(questions))
print("\n--- Prompt validation lama ---")
print(validation_prompt)
print("\n--- Prompt interview ---")
print(interview_prompt)

expected_duration = "beberapa hingga belasan menit"

assert suite["turns"][0]["turn_id"] == "T01"
assert expected_duration in validation_prompt
assert expected_duration in interview_prompt

print("\nPASS: kedua prompt memuat fakta durasi yang sama.")
print("PASS: T01 tersedia di suite sumber; pertanyaan diagnosis menggunakan riwayat kosong.")

import hashlib
from datetime import datetime, timezone

import torch
import transformers
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
ADAPTER_PATH = ROOT / "models/mdd5k-lora-pilot-20261113T063814682867Z"
device = "mps" if torch.backends.mps.is_available() else "cpu"
dtype = torch.float16 if device == "mps" else torch.float32
generation = {"max_new_tokens": 96, "do_sample": False, "repetition_penalty": 1.1}

print("\nDevice:", device, "— memuat model dari cache lokal...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, local_files_only=True)
base = AutoModelForCausalLM.from_pretrained(MODEL_ID, local_files_only=True, dtype=dtype)
model = PeftModel.from_pretrained(base, str(ADAPTER_PATH), is_trainable=False, local_files_only=True)
model.to(device)
model.eval()

prompts = {"validation_lama": validation_prompt, "interview": interview_prompt}
run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
report_path = ROOT / "reports/mdd5k_prompt_diagnosis" / f"diagnosis_{run_id}.json"
report_path.parent.mkdir(parents=True, exist_ok=True)
report = {
    "status": "running",
    "purpose": "diagnosis development, bukan test akhir",
    "model": MODEL_ID,
    "base_revision": getattr(model.config, "_commit_hash", None),
    "adapter": str(ADAPTER_PATH.relative_to(ROOT)),
    "adapter_sha256": hashlib.sha256((ADAPTER_PATH / "adapter_model.safetensors").read_bytes()).hexdigest(),
    "validation_sha256": hashlib.sha256(VALIDATION_PATH.read_bytes()).hexdigest(),
    "suite_sha256": hashlib.sha256(SUITE_PATH.read_bytes()).hexdigest(),
    "device": device,
    "dtype": str(dtype),
    "torch_version": torch.__version__,
    "transformers_version": transformers.__version__,
    "generation": generation,
    "questions": questions,
    "prompts": prompts,
    "results": [],
}

def save_report():
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

save_report()
for question_id, question in questions.items():
    for prompt_name, prompt in prompts.items():
        messages = [{"role": "system", "content": prompt}, {"role": "user", "content": question}]
        inputs = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True,
                                               return_tensors="pt", return_dict=True)
        inputs = {key: value.to(device) for key, value in inputs.items()}
        input_length = inputs["input_ids"].shape[-1]
        for variant in ("base", "lora"):
            def generate():
                with torch.inference_mode():
                    return model.generate(**inputs, **generation, pad_token_id=tokenizer.eos_token_id)

            if variant == "base":
                with model.disable_adapter():
                    output = generate()
            else:
                output = generate()
            output_ids = output[0, input_length:].tolist()
            eos_ids = model.generation_config.eos_token_id
            eos_ids = eos_ids if isinstance(eos_ids, list) else [eos_ids]
            eos_reached = bool(output_ids and output_ids[-1] in eos_ids)
            reply = tokenizer.decode(output_ids, skip_special_tokens=True).strip()
            result = {"question_id": question_id, "question": question, "prompt": prompt_name, "model_variant": variant, "response": reply,
                      "input_tokens": input_length, "output_tokens": len(output_ids),
                      "last_token_is_eos": eos_reached,
                      "reached_token_limit": len(output_ids) >= generation["max_new_tokens"]}
            report["results"].append(result)
            save_report()
            print(f"\n{question_id} / {prompt_name} / {variant}: {reply}", flush=True)
            print(f"Token output: {len(output_ids)} | EOS: {eos_reached} | Batas tercapai: {result['reached_token_limit']}", flush=True)

report["status"] = "completed"
save_report()
print("\nLaporan:", report_path)
