import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

suite = json.loads(
    (ROOT / "data/evaluation/mdd5k_interview_dev_v2.json")
    .read_text(encoding="utf-8")
)

manifest = json.loads(
    (
        ROOT
        / "data/processed/sft_candidates/mdd5k_pilot"
        / "split_preview/manifest.json"
    ).read_text(encoding="utf-8")
)

train_patients = {
    item["source_patient_id"]
    for item in manifest
    if item["split"] == "train"
}

assert suite["source_patient_id"] not in train_patients

print("Suite:", suite["suite_id"])
print("Status:", suite["status"])
print("Jumlah giliran:", len(suite["turns"]))

for turn in suite["turns"]:
    print(f"\n{turn['turn_id']}: {turn['student_message']}")

print("\nPASS: profil evaluasi tidak masuk training pilot.")