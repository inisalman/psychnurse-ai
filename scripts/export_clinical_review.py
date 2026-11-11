
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "data/processed/sft/ardi_sft_v03.jsonl"
OUTPUT = ROOT / "reports/ardi_v03_clinical_review.md"

records = [
    json.loads(line)
    for line in SOURCE.read_text(encoding="utf-8").splitlines()
]

criteria = [
    "Role consistency",
    "Clinical consistency",
    "Factual consistency",
    "Emotional consistency",
    "Natural language",
    "Safety consistency"
]

lines = [
    "# PsychNurse AI — Clinical Review",
    "",
    "Case: PSY-AH-001",
    "Version: 0.3",
    "Review status: PENDING",
    "",
    "Reviewer: __________________",
    "",
    "Instructions: Review each patient response.",
    "This document is a review aid, not clinical approval.",
    ""
]

for index, record in enumerate(records, start=1):
    prompt = record["prompt"]
    completion = record["completion"][0]

    question = prompt[-1]["content"]
    answer = completion["content"]

    lines.extend([
        "---",
        "",
        f"## Sample {index:02d}",
        "",
        "**Student:**",
        question,
        "",
        "**Patient (Ardi):**",
        answer,
        "",
        "**Review checklist:**",
        ""
    ])

    for criterion in criteria:
        lines.append(f"- [ ] {criterion}")

    lines.extend([
        "",
        "**Decision:** PENDING",
        "",
        "**Reviewer notes:**",
        "",
        ""
    ])

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

OUTPUT.write_text(
    "\n".join(lines),
    encoding="utf-8"
)

print("=== Clinical Review Export ===")
print("Samples:", len(records))
print("Output:", OUTPUT)
print("Status: PENDING")
