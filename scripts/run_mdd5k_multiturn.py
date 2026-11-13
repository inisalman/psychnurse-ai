import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
ADAPTER_PATH = ROOT / "models/mdd5k-lora-pilot-20261113T063814682867Z"
SUITE_PATH = ROOT / "data/evaluation/mdd5k_interview_dev_v2.json"

suite = json.loads(SUITE_PATH.read_text(encoding="utf-8"))

device = "mps" if torch.backends.mps.is_available() else "cpu"
dtype = torch.float16 if device == "mps" else torch.float32

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_ID,
    local_files_only=True,
)

print("Memuat model...")

base = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    local_files_only=True,
    dtype=dtype,
)

model = PeftModel.from_pretrained(
    base,
    str(ADAPTER_PATH),
    is_trainable=False,
    local_files_only=True,
)
model.to(device)
model.eval()

profile = suite["profile"]

system_prompt = (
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

generation = {
    "max_new_tokens": 96,
    "do_sample": False,
    "repetition_penalty": 1.1,
}

run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
report_path = ROOT / "reports/mdd5k_multiturn" / f"run_{run_id}.json"
report_path.parent.mkdir(parents=True, exist_ok=True)

report = {
    "suite_id": suite["suite_id"],
    "suite_sha256": hashlib.sha256(SUITE_PATH.read_bytes()).hexdigest(),
    "model": MODEL_ID,
    "base_revision": getattr(model.config, "_commit_hash", None),
    "adapter": str(ADAPTER_PATH.relative_to(ROOT)),
    "device": device,
    "dtype": str(dtype),
    "generation": generation,
    "system_prompt": system_prompt,
    "status": "running",
    "results": {"base": [], "lora": []},
}

for variant in ["base", "lora"]:
    history = [{"role": "system", "content": system_prompt}]

    print(f"\n=== {variant.upper()} ===")

    for turn in suite["turns"]:
        history.append({
            "role": "user",
            "content": turn["student_message"],
        })

        inputs = tokenizer.apply_chat_template(
            history,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
            return_dict=True,
        )
        inputs = {
            key: value.to(device)
            for key, value in inputs.items()
        }

        input_length = inputs["input_ids"].shape[-1]
        assert (
            input_length + generation["max_new_tokens"]
            <= model.config.max_position_embeddings
        )

        def generate():
            with torch.inference_mode():
                output = model.generate(
                    **inputs,
                    **generation,
                    pad_token_id=tokenizer.eos_token_id,
                )

            return tokenizer.decode(
                output[0, input_length:],
                skip_special_tokens=True,
            ).strip()

        if variant == "base":
            with model.disable_adapter():
                reply = generate()
        else:
            reply = generate()

        history.append({
            "role": "assistant",
            "content": reply,
        })

        report["results"][variant].append({
            "turn_id": turn["turn_id"],
            "student_message": turn["student_message"],
            "patient_response": reply,
            "input_tokens": input_length,
            "empty_response": not bool(reply),
        })

        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        print(turn["turn_id"], "Mahasiswa:", turn["student_message"])
        print("Pasien:", reply)

report["status"] = "completed"

report_path.write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("\nLaporan:", report_path)