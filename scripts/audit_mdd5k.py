
import json
from collections import Counter
from pathlib import Path

ROOT = Path("data/external/mdd-5k")
OUTPUT = Path("reports/mdd5k_audit.json")


def describe_schema(data):
    """Tampilkan struktur tanpa membocorkan isi pasien."""
    if isinstance(data, dict):
        return {
            "type": "dict",
            "fields": {
                key: type(value).__name__
                for key, value in data.items()
            }
        }

    if isinstance(data, list):
        return {
            "type": "list",
            "length": len(data),
            "first_item": (
                describe_schema(data[0])
                if data else None
            )
        }

    return {"type": type(data).__name__}


def main():
    if not ROOT.exists():
        raise SystemExit("Repository MDD-5k belum di-clone.")

    print("=== PsychNurse AI: MDD-5k Audit ===")

    folders = ["MDD_5k", "Label", "raw_data"]
    counts = {}

    for folder in folders:
        path = ROOT / folder
        files = sorted(path.rglob("*.json")) if path.exists() else []

        counts[folder] = len(files)
        print(f"{folder}: {len(files)} JSON files")

    print("\n=== Dialogue Schema ===")

    dialogue_files = sorted(
        (ROOT / "MDD_5k").rglob("*.json")
    )

    readable = 0
    errors = Counter()
    example_schema = None

    for path in dialogue_files:
        try:
            with path.open(encoding="utf-8") as file:
                data = json.load(file)

            readable += 1

            if example_schema is None:
                example_schema = describe_schema(data)

        except (ValueError, UnicodeError, OSError) as exc:
            errors[type(exc).__name__] += 1

    print("Readable JSON:", readable)
    print("Errors:", dict(errors))
    print("\nExample schema:")
    print(json.dumps(
        example_schema,
        indent=2,
        ensure_ascii=False
    ))

    print("\nLICENSE exists:", (ROOT / "LICENSE").exists())

    report = {
        "source": "lemonsis/MDD-5k",
        "file_counts": counts,
        "readable_dialogue_files": readable,
        "errors": dict(errors),
        "example_schema": example_schema,
        "training_approved": False,
        "privacy_review": "pending",
        "license_review": "pending"
    }

    OUTPUT.parent.mkdir(exist_ok=True)

    OUTPUT.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nAudit saved:", OUTPUT)
    print("Training status: PENDING")


if __name__ == "__main__":
    main()
