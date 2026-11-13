import json
from pathlib import Path

from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / (
    "data/processed/sft_candidates/mdd5k_pilot/"
    "split_preview/train.jsonl"
)

tokenizer = AutoTokenizer.from_pretrained(
    ROOT / "models/ardi-lora-pilot",
    local_files_only=True,
)

records = [
    json.loads(line)
    for line in DATA_PATH.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

input_lengths = []

for index, record in enumerate(records, start=1):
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

    labels = [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]

    target_count = sum(label != -100 for label in labels)
    assert target_count > 0

    input_lengths.append(len(full_ids))

    print(
        f"Contoh {index}: "
        f"input={len(full_ids)}, "
        f"konteks={len(prompt_ids)}, "
        f"target={target_count}"
    )

print("Input terpanjang:", max(input_lengths))