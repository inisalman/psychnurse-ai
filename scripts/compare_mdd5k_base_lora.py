import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from peft import PeftModel

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
DATA_PATH = ROOT / (
    "data/processed/sft_candidates/mdd5k_pilot/"
    "split_preview/validation.jsonl"
)

device = "mps" if torch.backends.mps.is_available() else "cpu"
dtype = torch.float16 if device == "mps" else torch.float32

print("Device:", device)
print("Memuat Qwen base dari cache lokal...")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_ID,
    local_files_only=True,
)

model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    local_files_only=True,
    dtype=dtype,
)
ADAPTER_PATH = (
    ROOT / "models/mdd5k-lora-pilot-20261113T063814682867Z"
)

model = PeftModel.from_pretrained(
    model,
    str(ADAPTER_PATH),
    is_trainable=False,
    local_files_only=True,
)

model.to(device)
model.eval()

records = [
    json.loads(line)
    for line in DATA_PATH.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

results = []

for index, record in enumerate(records, start=1):
    inputs = tokenizer.apply_chat_template(
        record["prompt"],
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
    )
    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    def generate_reply():
        with torch.inference_mode():
            output = model.generate(
                **inputs,
                max_new_tokens=96,
                do_sample=False,
                repetition_penalty=1.1,
                pad_token_id=tokenizer.eos_token_id,
            )

        input_length = inputs["input_ids"].shape[-1]

        return tokenizer.decode(
            output[0, input_length:],
            skip_special_tokens=True,
        ).strip()

    with model.disable_adapter():
        base_reply = generate_reply()

    lora_reply = generate_reply()

    result = {
        "record_index": index - 1,
        "question": record["prompt"][-1]["content"],
        "base_response": base_reply,
        "lora_response": lora_reply,
        "reference_response": record["completion"][0]["content"],
    }
    results.append(result)

    print("\nPertanyaan:", result["question"])
    print("BASE:", base_reply)
    print("LoRA:", lora_reply)
    print("Referensi:", result["reference_response"])

run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
output_dir = ROOT / "reports/mdd5k_comparison"
output_dir.mkdir(parents=True, exist_ok=True)

report = {
    "model": MODEL_ID,
    "adapter": str(ADAPTER_PATH.relative_to(ROOT)),
    "device": device,
    "dtype": str(dtype),
    "torch_version": torch.__version__,
    "split": "validation",
    "dataset_sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
    "generation": {
        "max_new_tokens": 96,
        "do_sample": False,
        "repetition_penalty": 1.1,
    },
    "results": results,
}

report_path = output_dir / f"comparison_{run_id}.json"
report_path.write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("\nLaporan:", report_path)