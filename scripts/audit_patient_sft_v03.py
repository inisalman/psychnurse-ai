
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATASET = ROOT / "data/processed/sft/ardi_sft_v03.jsonl"


def main():
    records = []
    errors = []
    warnings = []

    for line_number, line in enumerate(
        DATASET.read_text(encoding="utf-8").splitlines(),
        start=1
    ):
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"Line {line_number}: Invalid JSON")
            continue

        if set(record) != {"prompt", "completion"}:
            errors.append(f"Line {line_number}: Invalid schema")
            continue

        prompt = record["prompt"]
        completion = record["completion"]

        if not isinstance(prompt, list) or not prompt:
            errors.append(f"Line {line_number}: Invalid prompt")
            continue

        if len(completion) != 1:
            errors.append(f"Line {line_number}: Invalid completion")
            continue

        if prompt[0]["role"] != "system":
            errors.append(f"Line {line_number}: Missing system")

        if prompt[-1]["role"] != "user":
            errors.append(f"Line {line_number}: Prompt must end with user")

        if completion[0]["role"] != "assistant":
            errors.append(f"Line {line_number}: Completion must be assistant")

        for message in prompt + completion:
            if not message.get("content", "").strip():
                errors.append(f"Line {line_number}: Empty content")

            if message["role"] not in ("system", "user", "assistant"):
                errors.append(f"Line {line_number}: Invalid role")

        answer = completion[0]["content"].lower()

        suspicious_phrases = [
            "sebagai perawat",
            "saya sarankan",
            "anda bisa mencoba",
            "sebaiknya bapak melakukan"
        ]

        if any(phrase in answer for phrase in suspicious_phrases):
            warnings.append(
                f"Line {line_number}: Possible role drift"
            )

        records.append(record)

    answers = [
        record["completion"][0]["content"]
        for record in records
    ]

    prompt_lengths = [
        len(record["prompt"])
        for record in records
    ]

    print("=== SFT Dataset Quality Audit ===")
    print("Total records:", len(records))
    print("Unique responses:", len(set(answers)))
    print("Errors:", len(errors))
    print("Warnings:", len(warnings))

    print("\nRole distribution:")
    roles = Counter(
        message["role"]
        for record in records
        for message in record["prompt"] + record["completion"]
    )

    print(dict(roles))

    print("\nPrompt length:")
    print("Minimum:", min(prompt_lengths, default=0))
    print("Maximum:", max(prompt_lengths, default=0))

    if errors:
        print("\nErrors:")
        for error in errors:
            print("-", error)

    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print("-", warning)

    print("\nStatus:", "PASS" if not errors else "FAILED")
    print("Clinical approval: NOT YET REVIEWED")


if __name__ == "__main__":
    main()
