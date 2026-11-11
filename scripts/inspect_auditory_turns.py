
import csv
import json
from collections import Counter
from pathlib import Path
import re

import pandas as pd


ROOT = Path("data/external/hallucination-study")
METADATA = ROOT / "analysis/conversations_metadata.csv"
DIALOGUE_DIR = ROOT / "conversations"
OUTPUT = Path("reports/auditory_turns_audit.json")



def parse_dialogue(path):
    """
    Membaca dialog berdasarkan label pembicara.
    Lebih toleran terhadap koma dan tanda kutip.
    """
    turns = []
    invalid_rows = 0

    lines = path.read_text(
        encoding="utf-8-sig"
    ).splitlines()

    for line in lines:
        if not line.strip():
            continue

        # Pisahkan hanya koma pertama setelah speaker
        match = re.match(
            r"^\s*(Patient|Psychiatrist)\s*,\s*(.*)$",
            line,
            flags=re.IGNORECASE
        )

        if not match:
            invalid_rows += 1
            continue

        speaker = match.group(1).lower()
        content = match.group(2).strip()

        # Bersihkan pembungkus kutip jika ada
        if content.startswith(('\"', '“')):
            content = content[1:]

            if content.endswith(('\"', '”')):
                content = content[:-1]

        content = content.strip()

        if not content:
            invalid_rows += 1
            continue

        turns.append({
            "role": speaker,
            "content": content
        })

    return turns, invalid_rows



def main():
    metadata = pd.read_csv(METADATA)

    auditory = metadata[
        (
            pd.to_numeric(
                metadata["has_hallucinations"],
                errors="coerce"
            ) == 1
        )
        & (
            metadata["hallucination_type"]
            .astype(str).str.strip().str.lower()
            == "auditory"
        )
    ]

    stats = Counter()
    previews = []

    for case_id in auditory["conversation_id"]:
        case_id = int(case_id)
        path = DIALOGUE_DIR / f"conversation_{case_id}.txt"

        if not path.exists():
            stats["missing_files"] += 1
            continue

        turns, invalid_rows = parse_dialogue(path)

        stats["dialogues"] += 1
        stats["invalid_rows"] += invalid_rows
        stats["patient_turns"] += sum(
            turn["role"] == "patient" for turn in turns
        )
        stats["psychiatrist_turns"] += sum(
            turn["role"] == "psychiatrist" for turn in turns
        )

        # Ambil pasangan ketika psikiater berbicara
        # dan pasien langsung menjawab sesudahnya.
        pairs = []

        for i in range(1, len(turns)):
            if (
                turns[i - 1]["role"] == "psychiatrist"
                and turns[i]["role"] == "patient"
            ):
                pairs.append({
                    "psychiatrist": turns[i - 1]["content"],
                    "patient": turns[i]["content"]
                })

        stats["response_pairs"] += len(pairs)

        if pairs and len(previews) < 3:
            previews.append({
                "case_id": case_id,
                "pair": pairs[0]
            })

    print("=== PsychNurse AI: Auditory Dialogue Audit ===")

    for name, value in stats.items():
        print(f"{name}: {value}")

    print("\n=== Sample Patient Responses ===")

    for item in previews:
        print(f"\nCase: {item['case_id']}")
        print("Psychiatrist:",
              item["pair"]["psychiatrist"][:300])
        print("Patient:",
              item["pair"]["patient"][:300])

    OUTPUT.parent.mkdir(exist_ok=True)

    report = {
        "source": "hallucination-study",
        "candidate_type": "auditory_metadata",
        "statistics": dict(stats),
        "clinical_validation": "not_verified",
        "license_status": "permission_required",
        "training_approved": False
    }

    OUTPUT.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nAudit saved:", OUTPUT)
    print("Status: Research inspection only")


if __name__ == "__main__":
    main()
