#!/usr/bin/env python3
"""MDD-5K v2: shortlist auditory-hallucination mentions for HUMAN review only."""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

# Chinese phrases: candidates, not proof of hallucinations.
# Intentionally excludes generic 声音 ("sound") standing alone.
PATTERNS = [
    re.compile(r"幻听"),
    re.compile(r"(?:听到|听见|听着|听得见).{0,22}?(?:声音|有人|说话|喊|叫|耳语|议论|命令)"),
    re.compile(r"(?:耳边|耳朵里|脑子里|脑海里).{0,20}?(?:声音|说话|喊|叫|响起|有人)"),
    re.compile(r"(?:声音).{0,12}?(?:和我说话|叫我|喊我|命令我|议论我|不存在)"),
    re.compile(r"(?:别人|其他人).{0,8}?(?:听不到|听不见).{0,12}?(?:声音|说话)"),
]
DENIAL_CUES = re.compile(r"没有|没听|没出现|从没|从未|否认|不曾|未曾|未出现")
PSYCHOSIS_DX = re.compile(r"F2[0-9]", re.I)  # Screening group, not symptom diagnosis.
FIELDS = ["patient_id", "icd_code", "diagnosis", "dialogue_index", "turn_index",
          "matches", "denial_cue_nearby", "patient_text"]

def match_mentions(text):
    found = []
    for pattern in PATTERNS:
        found.extend((m.start(), m.end(), m.group(0)) for m in pattern.finditer(text))
    # Preserve one phrase per distinct start + text.
    return sorted(set(found))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    root, out = args.repo.expanduser(), args.out.expanduser()
    data_dir, label_dir = root / "MDD_5k", root / "Label"
    if not data_dir.is_dir() or not label_dir.is_dir():
        ap.error("Repo must contain MDD_5k/ and Label/")
    out.mkdir(parents=True, exist_ok=True)

    stats = Counter()
    psychosis_patients = []
    seen_ids = set()

    with (out / "psychosis_candidates.csv").open("w", newline="", encoding="utf-8-sig") as fa, \
         (out / "other_candidates.csv").open("w", newline="", encoding="utf-8-sig") as fb:
        writers = [csv.DictWriter(f, fieldnames=FIELDS) for f in [fa, fb]]
        for writer in writers:
            writer.writeheader()

        for f in sorted(data_dir.glob("patient_*.json")):
            patient_id = f.stem
            label_path = label_dir / f"{patient_id}_label.json"
            label = json.loads(label_path.read_text(encoding="utf-8")) if label_path.exists() else {}
            icd = str(label.get("ICD_Code", "UNKNOWN"))
            diagnosis = str(label.get("Diagnosis_Result", "UNKNOWN"))
            is_psychosis_dx = bool(PSYCHOSIS_DX.search(icd))
            if is_psychosis_dx:
                psychosis_patients.append({"patient_id": patient_id, "icd_code": icd,
                                          "diagnosis": diagnosis})
            dialogs = json.loads(f.read_text(encoding="utf-8"))
            stats["patient_files"] += 1
            for j, dialog in enumerate(dialogs, 1):
                stats["dialogues_total"] += 1
                hit_dialogue = False
                for k, turn in enumerate(dialog.get("conversation", []), 1):
                    patient_text = turn.get("patient", "") if isinstance(turn, dict) else ""
                    if not isinstance(patient_text, str):
                        continue
                    hits = match_mentions(patient_text)
                    if not hits:
                        continue
                    hit_dialogue = True
                    stats["candidate_turns_psychosis" if is_psychosis_dx
                          else "candidate_turns_other"] += 1
                    # An indicator ONLY: nearby cue can be a denial, hypothetical,
                    # or negation of the sound's external source.
                    nearby = any(DENIAL_CUES.search(
                        patient_text[max(0, start-25): min(len(patient_text), end+25)]
                    ) for start, end, _ in hits)
                    writers[0 if is_psychosis_dx else 1].writerow({
                        "patient_id": patient_id, "icd_code": icd,
                        "diagnosis": diagnosis, "dialogue_index": j,
                        "turn_index": k,
                        "matches": " | ".join(dict.fromkeys(h[2] for h in hits)),
                        "denial_cue_nearby": str(bool(nearby)).lower(),
                        "patient_text": patient_text,
                    })
                if hit_dialogue:
                    stats["candidate_dialogues_psychosis" if is_psychosis_dx
                          else "candidate_dialogues_other"] += 1
            seen_ids.add(patient_id)

    with (out / "psychosis_patients.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=["patient_id", "icd_code", "diagnosis"])
        writer.writeheader()
        writer.writerows(psychosis_patients)

    report = {
        **dict(stats),
        "psychosis_patient_count": len(psychosis_patients),
        "notes": [
            "F2x code selects a priority clinical-review group, not confirmed auditory hallucinations.",
            "CSV rows are candidate mentions. They include denial, ordinary sounds, and ambiguous statements.",
            "Review each patient response together with the doctor question and source clinical profile.",
            "Do not use for training or release until licensing, privacy and clinical review are complete.",
        ],
    }
    (out / "summary_v2.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
