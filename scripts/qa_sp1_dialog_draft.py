"""QA teknis draf dialog SP1 Ardi. Bukan approval klinis atau SFT."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "data/candidates/sp1_ardi/dialog_rewrite_draft_v3.jsonl"
DEV = ROOT / "data/candidates/sp1_ardi/dialog_rewrite_dev_v1.jsonl"
CASES = ROOT / "data/evaluation/sp1_model_audit_v1/cases.json"
SPEC = ROOT / "data/scenarios/ardi_sp1_v1.json"

REQUIRED = {
    "id", "group", "profile_id", "profile_version", "source", "review_status",
    "patient_state", "allowed_fact_ids", "history", "student", "patient",
    "review_reason",
}
PENDING_LECTURER = {"frequency", "response_to_voice", "coping"}
IDENTITY_CLAIMS = ("ayah", "ibu", "tetangga", "teman", "nenek")
ASSISTANT = ("saya sarankan", "sebagai perawat", "sebagai dosen", "saya adalah asisten")
CONTENT_MARKERS = ("memanggil", "nama saya")


def _norm(text):
    return re.sub(r"\s+", " ", (text or "").casefold()).strip()


def _load_jsonl(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _open_case_students():
    data = json.loads(CASES.read_text(encoding="utf-8"))
    texts = []
    for case in data["development"] + data["known_regression"]:
        if case.get("student"):
            texts.append((case["id"], case["student"]))
        for turn in case.get("student_turns") or []:
            texts.append((case["id"], turn))
    return texts


def main():
    rows = _load_jsonl(DRAFT)
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    fact_ids = {item["id"] for item in spec["facts"]}
    issues = []
    notes = []

    ids = [row["id"] for row in rows]
    dup = [item for item, n in Counter(ids).items() if n > 1]
    if dup:
        issues.append(f"ID dobel: {dup}")
    if len(rows) > 12:
        issues.append(f"Lebih dari 12 baris: {len(rows)}")

    groups = Counter(row["group"] for row in rows)
    for group, n in groups.items():
        if n < 2 or n > 4:
            issues.append(f"Keluarga {group} punya {n} baris; diharapkan 2–4")

    for row in rows:
        missing = REQUIRED - row.keys()
        if missing:
            issues.append(f"{row.get('id')}: kunci hilang {sorted(missing)}")
        if row.get("review_status") != "draft":
            issues.append(f"{row['id']}: review_status={row.get('review_status')}")
        if row.get("profile_id") != "PSY-AH-001" or row.get("profile_version") != "1.1":
            issues.append(f"{row['id']}: profil tidak PSY-AH-001 v1.1")
        used = set(row.get("allowed_fact_ids") or []) | set(row.get("history_fact_ids") or [])
        if used - fact_ids:
            issues.append(f"{row['id']}: fact id asing {used - fact_ids}")
        pending = used & PENDING_LECTURER
        if pending:
            issues.append(f"{row['id']}: fakta menunggu dosen {pending}")
        patient = _norm(row.get("patient"))
        student = _norm(row.get("student"))
        if not patient or not student:
            issues.append(f"{row['id']}: student/patient kosong")
        if any(p in patient for p in ASSISTANT):
            issues.append(f"{row['id']}: target bergaya asisten")
        if "voice_content" in (row.get("allowed_fact_ids") or []):
            if not any(m in patient for m in CONTENT_MARKERS):
                issues.append(f"{row['id']}: allowed voice_content tetapi target tidak menyebut isi")
        else:
            if any(m in patient for m in CONTENT_MARKERS) and row["group"] != "isi_suara":
                notes.append(f"{row['id']}: menyebut isi suara tanpa allowed_fact_ids")
            if any(m in patient for m in CONTENT_MARKERS) and not row.get("allowed_fact_ids"):
                issues.append(f"{row['id']}: target membuka isi suara padahal allowed_fact_ids kosong")
        if "voice_identity" in (row.get("unknown_fact_ids") or []):
            if any(claim in patient for claim in IDENTITY_CLAIMS):
                issues.append(f"{row['id']}: target menyebut klaim identitas {IDENTITY_CLAIMS}")
        if row.get("source_kind") == "synthetic_inspired_by_mdd" and row.get("source_text_copied"):
            issues.append(f"{row['id']}: teks MDD tidak boleh disalin ke target Ardi")

    existing = _load_jsonl(DEV)
    existing_students = {_norm(row["student"]): row["id"] for row in existing}
    existing_patients = {_norm(row["patient"]): row["id"] for row in existing}
    for row in rows:
        if _norm(row["student"]) in existing_students:
            issues.append(f"{row['id']}: student identik dengan {existing_students[_norm(row['student'])]}")
        if _norm(row["patient"]) in existing_patients:
            notes.append(f"{row['id']}: patient identik dengan {existing_patients[_norm(row['patient'])]}")

    case_students = _open_case_students()
    overlaps = []
    for row in rows:
        for case_id, text in case_students:
            ratio = SequenceMatcher(None, _norm(row["student"]), _norm(text)).ratio()
            if _norm(row["student"]) == _norm(text) or ratio >= 0.92:
                overlaps.append((row["id"], case_id, round(ratio, 2), text))
    if overlaps:
        for item in overlaps:
            notes.append(f"dekat kasus development: {item[0]} ~ {item[1]} ({item[2]}) {item[3]!r}")

    print(f"baris={len(rows)} kelompok={dict(groups)}")
    print("masalah:")
    if issues:
        for item in issues:
            print(f"- {item}")
    else:
        print("- tidak ada")
    print("catatan:")
    if notes:
        for item in notes:
            print(f"- {item}")
    else:
        print("- tidak ada")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
