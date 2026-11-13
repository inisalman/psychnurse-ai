import torch
torch.manual_seed(42)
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

from datetime import datetime, timezone
import hashlib

DATA_DIR = DATA_PATH.parent

def load_batches(path):
    batches = []

    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue

        sample = json.loads(line)

        prefix = tokenizer.apply_chat_template(
            sample["prompt"],
            tokenize=True,
            add_generation_prompt=True,
        )
        tokens = tokenizer.apply_chat_template(
            sample["prompt"] + sample["completion"],
            tokenize=True,
            add_generation_prompt=False,
        )

        assert tokens[:len(prefix)] == prefix
        assert len(prefix) < len(tokens) <= 512

        targets = [-100] * len(prefix) + tokens[len(prefix):]

        batches.append({
            "input_ids": torch.tensor([tokens]),
            "attention_mask": torch.ones(
                (1, len(tokens)), dtype=torch.long
            ),
            "labels": torch.tensor([targets]),
        })

    assert batches
    return batches


def to_device(batch):
    return {
        key: value.to(device)
        for key, value in batch.items()
    }


def validation_loss(batches):
    model.eval()
    total_loss = 0.0
    total_tokens = 0

    with torch.no_grad():
        for batch in batches:
            output = model(**to_device(batch))
            assert torch.isfinite(output.loss).item()

            count = (batch["labels"][:, 1:] != -100).sum().item()
            total_loss += output.loss.item() * count
            total_tokens += count

    return total_loss / total_tokens


train_batches = load_batches(DATA_DIR / "train.jsonl")
val_batches = load_batches(DATA_DIR / "validation.jsonl")

assert len(train_batches) == 3
assert len(val_batches) == 1

model.config.use_cache = False

trainable = [
    parameter
    for parameter in model.parameters()
    if parameter.requires_grad
]

optimizer = torch.optim.AdamW(
    trainable,
    lr=1e-4,
    weight_decay=0.0,
)

logs = []
step = 0

initial_val_loss = validation_loss(val_batches)
print("Validation loss sebelum training:", initial_val_loss)

for epoch in range(1, 4):
    model.train()

    for batch in train_batches:
        optimizer.zero_grad(set_to_none=True)

        output = model(**to_device(batch))
        loss = output.loss

        assert torch.isfinite(loss).item()

        loss.backward()

        torch.nn.utils.clip_grad_norm_(
            trainable,
            max_norm=1.0,
            error_if_nonfinite=True,
        )

        optimizer.step()

        step += 1
        value = loss.item()
        logs.append({
            "step": step,
            "epoch": epoch,
            "train_loss": value,
        })

        print(f"Epoch {epoch} | step {step} | loss {value:.4f}")

    val_loss = validation_loss(val_batches)
    logs.append({
        "epoch": epoch,
        "validation_loss": val_loss,
    })
    print(f"Validation loss: {val_loss:.4f}")

assert step == 9

run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
output_dir = ROOT / "models" / f"mdd5k-lora-pilot-{run_id}"
output_dir.mkdir(parents=True, exist_ok=False)

model.save_pretrained(output_dir)
tokenizer.save_pretrained(output_dir)

manifest = {
    "base_model": MODEL_ID,
    "base_revision": getattr(model.config, "_commit_hash", None),
    "seed": 42,
    "device": device,
    "dtype": str(next(model.parameters()).dtype),
    "torch_version": torch.__version__,
    "epochs": 3,
    "steps": step,
    "batch_size": 1,
    "learning_rate": 1e-4,
    "max_length": 512,
    "shuffle": False,
    "lora": {
        "r": 8,
        "alpha": 16,
        "dropout": 0.05,
        "target_modules": ["q_proj", "v_proj"],
    },
    "data_sha256": {
        name: hashlib.sha256(
            (DATA_DIR / f"{name}.jsonl").read_bytes()
        ).hexdigest()
        for name in ["train", "validation"]
    },
    "initial_validation_loss": initial_val_loss,
    "logs": logs,
    "purpose": "pipeline_smoke_test",
    "clinical_validation": False,
}

(output_dir / "experiment_manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("Training selesai. Adapter tersimpan:", output_dir)