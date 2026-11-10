import json
from collections import Counter
from pathlib import Path

from datasets import load_dataset

DATASET_ID = "hllzmz/synthetic-mental-health-convos"
SAMPLE_SIZE = 100

REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)

def get_messages(row):
    """Ambil daftar pesan dari satu percakapan."""
    messages = row.get("conversations", [])

    if isinstance(messages, str):
        messages = json.loads(messages)

    if not isinstance(messages, list):
        return []

    return messages

def extract_message(message):
    """Baca role dan teks dengan aman."""
    if not isinstance(message, dict):
        return "uknown", str(message)

    role = (
        message.get("role")
        or message.get("from")
        or message.get("speaker")
        or "uknown"
    )

    content = (
        message.get("content")
        or message.get("value")
        or message.get("text")
        or ""
    )

    return str(role), str(content)

def main():
    print("=== PsychNurse AI: Dataset Exploration ===")

    # Download 100 percakapan pertama untuk audit awal
    dataset = load_dataset(
        DATASET_ID,
        split=f"train[:{SAMPLE_SIZE}]"
    )

    print(f"\nDataset: {DATASET_ID}")
    print(f"Rows loaded: {len(dataset)}")
    print(f"Columns: {dataset.column_names}")

    role_counts = Counter()
    message_lengths = []
    valid_conversations = 0

    for row in dataset:
        messages = get_messages(row)

        if not messages:
            continue

        valid_conversations += 1

        for message in messages:
            role, content = extract_message(message)
            role_counts[role] += 1
            message_lengths.append(len(content))

    print("\n=== Dataset Statistics ===")
    print("Conversations with messages:", valid_conversations)
    print("Role distribution:", dict(role_counts))

    if message_lengths:
        average = sum(message_lengths) / len(message_lengths)
        print(f"Average message length: {average:.1f} characters")

    print("\n=== Sample Conversations ===")

    first_messages = get_messages(dataset[0])

    for i, message in enumerate(first_messages[:6], start=1):
        role, content = extract_message(message)
        print(f"\n{i}. {role.upper()}")
        print(content[:400])

     # Simpan statistik, bukan isi percakapan mentah
    report = {
        "dataset": DATASET_ID,
        "sample_size": len(dataset),
        "columns": dataset.column_names,
        "valid_conversations": valid_conversations,
        "role_distribution": dict(role_counts),
        "average_message_length": (
            round(sum(message_lengths) / len(message_lengths), 2)
            if message_lengths else 0
        ),
    }

    output_path = REPORT_DIR / "dataset_audit.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print(f"\nAudit saved to: {output_path}")


if __name__ == "__main__":
    main()