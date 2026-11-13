import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports/mdd5k_pilot_preview/preview.jsonl"
OUTPUT_DIR = ROOT / "data/processed/sft_candidates/mdd5k_pilot"

records = [
    json.loads(line)
    for line in SOURCE.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

sft_records = []
lineage = []

for index, record in enumerate(records):
    sft_records.append({
        "prompt": record["prompt"],
        "completion": record["completion"],
    })

    lineage.append({
        "record_index": index,
        "preview_id": record["preview_id"],
        "source_patient_id": record["source_patient_id"],
        "source_dialogue": record["source_dialogue_1based"],
        "source_turn": record["source_turn_1based"],
    })

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sft_path = OUTPUT_DIR / "candidates_unsplit.jsonl"
lineage_path = OUTPUT_DIR / "lineage.json"

sft_path.write_text(
    "".join(
        json.dumps(record, ensure_ascii=False) + "\n"
        for record in sft_records
    ),
    encoding="utf-8",
)

lineage_path.write_text(
    json.dumps(lineage, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("Jumlah kandidat:", len(sft_records))
print("Data SFT:", sft_path)
print("Lineage:", lineage_path)
print("Status: kandidat, belum dibagi untuk training/evaluasi.")

exported = [
    json.loads(line)
    for line in sft_path.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

saved_lineage = json.loads(
    lineage_path.read_text(encoding="utf-8")
)

assert len(exported) == len(records) == len(saved_lineage)

for index, (sample, origin) in enumerate(
    zip(exported, saved_lineage)
):
    assert sample["prompt"] == records[index]["prompt"]
    assert sample["completion"] == records[index]["completion"]
    assert origin["record_index"] == index
    assert origin["preview_id"] == records[index]["preview_id"]

print("Verifikasi ekspor: PASS")
print(json.dumps(exported[0], ensure_ascii=False, indent=2))