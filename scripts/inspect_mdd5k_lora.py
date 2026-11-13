import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM
from transformers import AutoTokenizer
import json
from pathlib import Path


MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"

print("Memuat model base...")

model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    local_files_only=True,
    dtype=torch.float32,
)

config = LoraConfig(
    task_type="CAUSAL_LM",
    r=8,
    lora_alpha=16,
    lora_dropout=0.05,
    target_modules=["q_proj", "v_proj"],
    bias="none",
)

model = get_peft_model(model, config)

model.print_trainable_parameters()

trainable_names = [
    name
    for name, parameter in model.named_parameters()
    if parameter.requires_grad
]

assert trainable_names
assert all("lora_" in name for name in trainable_names)

print("\nContoh parameter yang akan dilatih:")
for name in trainable_names[:4]:
    print(name)

print("\nPASS: hanya parameter LoRA yang trainable.")
print("Belum ada training atau penyimpanan adapter.")

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / (
    "data/processed/sft_candidates/mdd5k_pilot/"
    "split_preview/train.jsonl"
)

record = json.loads(
    DATA_PATH.read_text(encoding="utf-8").splitlines()[0]
)

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_ID,
    local_files_only=True,
)

prompt_ids = tokenizer.apply_chat_template(
    record["prompt"],
    tokenize=True,
    add_generation_prompt=True,
)

full_ids = tokenizer.apply_chat_template(
    record["prompt"] + record["completion"],
    tokenize=True,
    add_generation_prompt=False,
)

assert full_ids[:len(prompt_ids)] == prompt_ids
assert len(prompt_ids) < len(full_ids) <= 512

labels = [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]

device = "mps" if torch.backends.mps.is_available() else "cpu"
model.to(device)
model.eval()

input_ids = torch.tensor([full_ids], device=device)
label_tensor = torch.tensor([labels], device=device)

with torch.inference_mode():
    output = model(
        input_ids=input_ids,
        attention_mask=torch.ones_like(input_ids),
        labels=label_tensor,
    )

assert torch.isfinite(output.loss).item()

print("Device:", device)
print("Loss awal:", output.loss.item())
print("PASS: forward dan loss masking berjalan.")
print("Parameter belum diperbarui.")