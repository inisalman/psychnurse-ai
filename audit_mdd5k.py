#!/usr/bin/env python3
"""Audit MDD-5K locally. Keyword matches are NOT verified hallucination cases."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

# Screening words, NOT a clinical classifier. Search patient utterances only.
PATTERN = re.compile(r"幻听|声音|听到|听见|耳边|有人说话|有人叫|叫我的名字")
FIELDNAMES = [
    "patient_id", "icd_code", "diagnosis", "dialogue_index",
    "turn_index", "matched_terms", "patient_response"
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True,
                        help="Path to local MDD-5k repository")
    parser.add_argument("--out", type=Path, default=Path("audit_output"))
    args = parser.parse_args()

    root = args.repo.expanduser().resolve()
    dialogue_dir = root / "MDD_5k"
    label_dir = root / "Label"
    if not dialogue_dir.is_dir() or not label_dir.is_dir():
        parser.error("Expected MDD_5k/ and Label/ inside --repo")

    args.out.mkdir(parents=True, exist_ok=True)
    files = sorted(dialogue_dir.glob("patient_*.json"))
    diagnosis_counts = Counter()
    icd_prefix_counts = Counter()
    matching_patients = set()
    matching_dialogues = set()
    dialogue_count, exchange_count, missing_labels = 0, 0, 0
    invalid_files = []

    with (args.out / "auditory_mentions_review.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as output:
        writer = csv.DictWriter(output, fieldnames=FIELDNAMES)
        writer.writeheader()

        for file in files:
            patient_id = file.stem
            label_file = label_dir / f"{patient_id}_label.json"
            if label_file.exists():
                try:
                    label = json.loads(label_file.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    label = {}
                    invalid_files.append(str(label_file))
            else:
                label = {}
                missing_labels += 1

            diagnosis = str(label.get("Diagnosis_Result", "UNKNOWN"))
            icd_code = str(label.get("ICD_Code", "UNKNOWN"))
            diagnosis_counts[diagnosis] += 1
            # Count every diagnosis code family when a patient has multiple ICD codes.
            for code in set(re.findall(r"F\d{2}", icd_code, flags=re.I)):
                icd_prefix_counts[code.upper()] += 1

            try:
                conversations = json.loads(file.read_text(encoding="utf-8"))
                if not isinstance(conversations, list):
                    raise ValueError("Expected list")
            except (OSError, ValueError):
                invalid_files.append(str(file))
                continue

            for dialogue_index, item in enumerate(conversations, start=1):
                if not isinstance(item, dict) or not isinstance(item.get("conversation"), list):
                    invalid_files.append(f"{file}: dialogue {dialogue_index}")
                    continue
                dialogue_count += 1
                for turn_index, exchange in enumerate(item["conversation"], start=1):
                    if not isinstance(exchange, dict):
                        continue
                    exchange_count += 1
                    response = exchange.get("patient", "")
                    if not isinstance(response, str):
                        continue
                    terms = sorted(set(PATTERN.findall(response)))
                    if not terms:
                        continue
                    matching_patients.add(patient_id)
                    matching_dialogues.add((patient_id, dialogue_index))
                    writer.writerow({
                        "patient_id": patient_id,
                        "icd_code": icd_code,
                        "diagnosis": diagnosis,
                        "dialogue_index": dialogue_index,
                        "turn_index": turn_index,
                        "matched_terms": "|".join(terms),
                        "patient_response": response,
                    })

    report = {
        "patient_files": len(files),
        "dialogues": dialogue_count,
        "doctor_patient_exchanges": exchange_count,
        "missing_label_files": missing_labels,
        "patients_with_keyword_mentions": len(matching_patients),
        "dialogues_with_keyword_mentions": len(matching_dialogues),
        "top_diagnoses": diagnosis_counts.most_common(20),
        "icd_prefix_counts": dict(sorted(icd_prefix_counts.items())),
        "invalid_files": invalid_files,
        "note": (
            "Mentions are only search candidates. A mention may deny hallucinations, "
            "describe ordinary sounds, or occur outside a psychotic symptom context. "
            "Requires manual clinical review. Not cleared for training or redistribution."
        ),
    }
    (args.out / "summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Patients: {len(files):,} | Dialogues: {dialogue_count:,} | Exchanges: {exchange_count:,}")
    print(f"Keyword-hit patients: {len(matching_patients):,} | "
          f"Keyword-hit dialogues: {len(matching_dialogues):,}")
    print(f"Missing labels: {missing_labels} | Invalid files: {len(invalid_files)}")
    print(f"Reports saved to: {args.out.resolve()}")
    print("WARNING: Keyword hits are NOT confirmed auditory hallucinations.")

if __name__ == "__main__":
    main()
