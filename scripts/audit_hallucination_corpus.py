import csv
import json
from pathlib import Path
from collections import Counter

ROOT = Path("data/external/hallucination-study")
REPORT = Path("reports/hallucination_corpus_inventory.json")

if not ROOT.exists():
    raise SystemExit(
        "Dataset belum tersedia. Jalankan git clone dahulu"
    )

files = [
    path for path in ROOT.rglob("*")
    if path.is_file() and ".git" not in path.parts
]

extensions = Counter(
    path.suffix.lower() for path in files
)

print("=== Hallucination Corpus Audit ===")
print("Total files:", len(files))
print("File extensions:", dict(extensions))

print("\n=== Repository Files ===")
for path in files[:30]:
    print(path.relative_to(ROOT))

license_files = [
    path for path in files
    if path.name.lower().startswith(
        ("license", "license", "copying")
    )
]

print("\nLicense files:", [
    str(path.relative_to(ROOT))
    for path in license_files
])

csv_reports = []

print("\n=== CSV Schema")

for path in files:
    if path.suffix.lower() != ".csv":
        continue

    try:
        with path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            reader = csv.reader(file)
            columns = next(reader, [])
            row_count = sum(1 for row in reader)

        result = {
            "file": str(path.relative_to(ROOT)),
            "columns": columns,
            "rows": row_count
        }

        csv_reports.append(result)

        print("\nFile:", result["file"])
        print("Rows:", row_count)
        print("Columns:", columns)

    except (OSError, UnicodeError, csv.Error) as exc:
        print("Could not read:", path.name, exc)

audit = {
    "source_repository": (
        "ioana-raluca-zaman/"
        "Generating-conversations-with-hallucinations"
    ),
    "total_files": len(files),
    "extensions": dict(extensions),
    "license_files_found": [
        str(path.relative_to(ROOT))
        for path in license_files
    ],
    "csv_files": csv_reports,
    "training_approved": False,
    "clinical_validation": "requires_review"
}

REPORT.parent.mkdir(exist_ok=True)

REPORT.write_text(
    json.dumps(audit, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\nAudit saved:", REPORT)
print("Training approval: PENDING")