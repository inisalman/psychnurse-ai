
import json
import random
from collections import Counter
from pathlib import Path

from datasets import load_dataset


DATASET_ID = "thu-coai/esconv"
SAMPLE_SIZE = 30

OUTPUT_DIR = Path("data/processed")
REPORT_DIR = Path("reports")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    print("=== PsychNurse AI: Patient Dialogue Audit ===")

    # Gunakan training split saja.
    # Validation dan test tetap tidak disentuh.
    dataset = load_dataset(DATASET_ID, split="train")

    patient_candidates = []
    problem_counts = Counter()
    total_seeker_turns = 0

    for conversation_id, row in enumerate(dataset):
        conversation = json.loads(row["text"])

        problem_type = conversation.get(
            "problem_type", "unknown"
        )

        problem_counts[problem_type] += 1

        history = []

        for turn_id, turn in enumerate(
            conversation.get("dialog", [])
        ):
            speaker = turn.get("speaker")
            content = turn.get("text", "").strip()

            if not content:
                continue

            if speaker in ("sys", "supporter"):
                role = "supporter"

            elif speaker in ("usr", "seeker"):
                role = "seeker"
                total_seeker_turns += 1

            else:
                continue

            # Hanya ambil respons seeker jika
            # giliran sebelumnya adalah supporter.
            if (
                role == "seeker"
                and history
                and history[-1]["role"] == "supporter"
            ):
                patient_candidates.append({
                    "source": DATASET_ID,
                    "conversation_id": conversation_id,
                    "turn_id": turn_id,
                    "problem_type": problem_type,
                    "context": history[-6:],
                    "supporter_message": history[-1]["content"],
                    "seeker_response": content,
                    "review_status": "pending"
                })

            history.append({
                "role": role,
                "content": content
            })

    print("\nDataset conversations:", len(dataset))
    print("Total seeker turns:", total_seeker_turns)
    print("Candidate response pairs:", len(patient_candidates))

    print("\n=== Problem Categories ===")
    for problem, count in problem_counts.most_common():
        print(f"{problem}: {count}")

    # Ambil sampel deterministik untuk audit manual
    rng = random.Random(42)
    sample_size = min(SAMPLE_SIZE, len(patient_candidates))

    samples = rng.sample(
        patient_candidates,
        sample_size
    )

    output_path = (
        OUTPUT_DIR / "esconv_patient_candidates.jsonl"
    )

    with output_path.open(
        "w", encoding="utf-8"
    ) as file:
        for sample in samples:
            file.write(
                json.dumps(sample, ensure_ascii=False)
                + "\n"
            )

    # Simpan statistik audit
    audit = {
        "dataset": DATASET_ID,
        "split": "train",
        "conversations": len(dataset),
        "seeker_turns": total_seeker_turns,
        "candidate_pairs": len(patient_candidates),
        "sample_saved": len(samples),
        "problem_distribution": dict(problem_counts),
        "clinical_validation": "not_validated",
        "training_approved": False
    }

    report_path = (
        REPORT_DIR / "patient_dataset_audit.json"
    )

    with report_path.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            audit,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\n=== Sample Responses ===")

    for sample in samples[:3]:
        print("\nProblem:", sample["problem_type"])
        print(
            "Supporter:",
            sample["supporter_message"][:200]
        )
        print(
            "Seeker:",
            sample["seeker_response"][:200]
        )

    print("\nSaved:", output_path)
    print("Report:", report_path)
    print("Status: Candidates only — not training-ready")


if __name__ == "__main__":
    main()
