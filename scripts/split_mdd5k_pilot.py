import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data/processed/sft_candidates/mdd5k_pilot"

samples = [
    json.loads(line)
    for line in (DATA_DIR / "candidates_unsplit.jsonl")
    .read_text(encoding="utf-8")
    .splitlines()
    if line.strip()
]

lineage = json.loads(
    (DATA_DIR / "lineage.json").read_text(encoding="utf-8")
)

patient_split = {
    "patient_328": "train",
    "patient_215": "train",
    "patient_422": "train",
    "patient_830": "validation",
    "patient_865": "test",
}

splits = {
    "train": [],
    "validation": [],
    "test": [],
}

manifest = []

assert len(samples) == len(lineage)

for index, (sample, origin) in enumerate(zip(samples, lineage)):
    assert origin["record_index"] == index

    patient_id = origin["source_patient_id"]
    split_name = patient_split[patient_id]

    splits[split_name].append(sample)
    manifest.append({
        **origin,
        "split": split_name,
    })

output_dir = DATA_DIR / "split_preview"
output_dir.mkdir(parents=True, exist_ok=True)

for name, records in splits.items():
    output_path = output_dir / f"{name}.jsonl"

    output_path.write_text(
        "".join(
            json.dumps(record, ensure_ascii=False) + "\n"
            for record in records
        ),
        encoding="utf-8",
    )

    print(f"{name}: {len(records)} contoh")

(output_dir / "manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("Status: split kandidat untuk uji alur, belum training.")

patient_groups = {
    name: {
        item["source_patient_id"]
        for item in manifest
        if item["split"] == name
    }
    for name in splits
}

assert patient_groups["train"].isdisjoint(
    patient_groups["validation"]
)
assert patient_groups["train"].isdisjoint(
    patient_groups["test"]
)
assert patient_groups["validation"].isdisjoint(
    patient_groups["test"]
)

assert sum(len(items) for items in splits.values()) == len(samples)

print("Pemeriksaan kebocoran profil: PASS")
print("Seluruh contoh masuk tepat satu bagian: PASS")