import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "reports/mdd5k_pilot_preview/preview.jsonl"

records = []

with DATA_PATH.open(encoding="utf-8") as file:
    for line in file:
        if line.strip():
            records.append(json.loads(line))

print(f"Jumlah contoh: {len(records)}")

first = records[0]

print("ID:", first["preview_id"])
print("Pertanyaan:", first["prompt"][1]["content"])
print("Target pasien:", first["completion"][0]["content"])
print("Profil:", first["profile_summary_id_draft"])

for record in records:
    question = record["prompt"][1]["content"]
    answer = record["completion"][0]["content"]
    profile = record["profile_summary_id_draft"]

    complete = all(
        text.strip()
        for text in [question, answer, profile]
    )

    print(record["preview_id"], "Lengkap:", complete)

ids = [record["preview_id"] for record in records]
unique_ids = set(ids)

print("Jumlah ID:", len(ids))
print("Jumlah ID unik:", len(unique_ids))
print("Ada ID duplikat:", len(ids) != len(unique_ids))

for record in records:
    prompt_roles = [
        message["role"]
        for message in record["prompt"]
    ]
    completion_roles = [
        message["role"]
        for message in record["completion"]
    ]

    roles_valid = (
        prompt_roles == ["system", "user"]
        and completion_roles == ["assistant"]
    )

    print(record["preview_id"], "Role Valid:", roles_valid)

report = {
    "total_examples": len(records),
    "unique_ids": len(unique_ids),
    "has_duplicate_ids": len(ids) != len(unique_ids),
    "all_fields_complete": all(
        record["prompt"][1]["content"].strip()
        and record["completion"][0]["content"].strip()
        and record["profile_summary_id_draft"].strip()
        for record in records
    ),
    "all_roles_valid": all(
        [message["role"] for message in record["prompt"]]
        == ["system", "user"]
        and [message["role"] for message in record["completion"]]
        == ["assistant"]
        for record in records
    ),
}

REPORT_PATH = ROOT / "reports/mdd5k_pilot_preview/inspection.json"

REPORT_PATH.write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("Laporan tersimpan:", REPORT_PATH)