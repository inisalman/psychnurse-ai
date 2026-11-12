#!/usr/bin/env python3
"""PsychNurse AI — MDD-5K -> human-reviewed Indonesian SFT candidates.

Usage:
 python scripts/prepare_mdd5k_sft_v1.py prepare \
   --source data/processed/mdd5k-audit/v3/curated_209.csv \
   --queue data/processed/mdd5k-audit/v3/sft_review_queue.csv
 python scripts/prepare_mdd5k_sft_v1.py build \
   --queue data/processed/mdd5k-audit/v3/sft_review_queue.csv \
   --out data/processed/sft/mdd5k_sft_v1_approved_unsplit.jsonl \
   --license-reviewed

The 'build' action MUST NOT be run until license/privacy terms, Chinese source,
translation, nursing adaptation, case consistency, and safety have been reviewed.
The --license-reviewed flag records user attestation, not automatic verification.
"""

import argparse
import collections
import csv
import json
import re
from pathlib import Path

CJK = re.compile(r"[\u3400-\u9fff]")
TRUE = {"yes", "true", "approved", "1", "ya"}

QUEUE_FIELDS = [
    "source_patient_id", "source_dialogue", "source_turn",
    "icd_code", "diagnosis_zh", "clinical_label",
    "evidence_strength", "temporal_status", "safety_flag",
    "source_question_zh", "source_answer_zh",
    "nurse_question_id", "patient_response_id",
    "patient_profile_summary_id", "translation_reviewed",
    "clinical_adaptation_reviewed", "sft_approved", "reviewer_notes",
]

SOURCE_REQUIRED = {
    "patient_id", "dialogue", "turn", "icd_code", "diagnosis",
    "doctor_question", "patient_response", "label_rekomendasi",
    "kekuatan_bukti", "status_waktu", "flag_keselamatan",
}


def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames or [], list(reader)


def prepare(source: Path, queue: Path):
    if queue.exists():
        raise SystemExit(
            f"Review queue sudah ada: {queue}\n"
            "Tidak ditimpa untuk melindungi hasil kerja manual."
        )
    headers, source_rows = read_csv(source)
    missing = SOURCE_REQUIRED - set(headers)
    if missing:
        raise SystemExit(f"Kolom CSV sumber tidak lengkap: {sorted(missing)}")

    prepared = []
    seen = set()
    for r in source_rows:
        key = (r["patient_id"], r["dialogue"], r["turn"])
        if key in seen:
            raise ValueError(f"Duplikat source turn: {key}")
        seen.add(key)
        prepared.append({
            "source_patient_id": r["patient_id"],
            "source_dialogue": r["dialogue"],
            "source_turn": r["turn"],
            "icd_code": r["icd_code"],
            "diagnosis_zh": r["diagnosis"],
            "clinical_label": r["label_rekomendasi"],
            "evidence_strength": r["kekuatan_bukti"],
            "temporal_status": r["status_waktu"],
            "safety_flag": r["flag_keselamatan"],
            "source_question_zh": r["doctor_question"],
            "source_answer_zh": r["patient_response"],
            "nurse_question_id": "",
            "patient_response_id": "",
            "patient_profile_summary_id": "",
            "translation_reviewed": "",
            "clinical_adaptation_reviewed": "",
            "sft_approved": "",
            "reviewer_notes": "",
        })

    queue.parent.mkdir(parents=True, exist_ok=True)
    with queue.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=QUEUE_FIELDS)
        w.writeheader()
        w.writerows(prepared)

    labels = dict(collections.Counter(x["clinical_label"] for x in prepared))
    prelim = sum(
        x["clinical_label"] == "present"
        and x["safety_flag"] == "not_flagged"
        and x["temporal_status"] == "current_or_unspecified"
        for x in prepared
    )
    summary = {
        "stage": "human_adaptation_queue",
        "source": str(source),
        "total_rows": len(prepared),
        "unique_source_patients": len({x["source_patient_id"] for x in prepared}),
        "labels": labels,
        "preliminary_present_nonflagged_current_or_unspecified": prelim,
        "approved_for_sft": 0,
        "note": "Kandidat belum diterjemahkan, diadaptasi, atau disetujui untuk SFT.",
    }
    report = queue.with_suffix(".summary.json")
    report.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Created review queue: {queue}")
    print(f"Rows: {len(prepared)} | source patients: {summary['unique_source_patients']}")
    print(f"Labels: {labels}")
    print(f"Preliminary candidates (NOT approved): {prelim}")
    print(f"Summary: {report}")


def yes(value):
    return (value or "").strip().casefold() in TRUE


def build(queue: Path, out: Path, license_reviewed: bool):
    if not license_reviewed:
        raise SystemExit(
            "Berhenti: verifikasi dulu lisensi, asal data, privasi, dan ketentuan penggunaan. "
            "Lalu jalankan kembali dengan --license-reviewed."
        )
    columns, rows = read_csv(queue)
    missing = set(QUEUE_FIELDS) - set(columns)
    if missing:
        raise SystemExit(f"Review queue tidak lengkap: {sorted(missing)}")

    items = []
    lineage = []
    reasons = collections.Counter()
    seen = set()
    for r in rows:
        source_id = (r["source_patient_id"], r["source_dialogue"], r["source_turn"])
        if source_id in seen:
            raise ValueError(f"Duplikat source turn: {source_id}")
        seen.add(source_id)
        if r["clinical_label"] != "present":
            reasons["not_present"] += 1
            continue
        if r["safety_flag"] != "not_flagged":
            reasons["safety_review_required"] += 1
            continue
        if r["temporal_status"] != "current_or_unspecified":
            reasons["noncurrent_or_unclear_time"] += 1
            continue
        if not all(yes(r[k]) for k in (
            "translation_reviewed", "clinical_adaptation_reviewed", "sft_approved"
        )):
            reasons["not_human_approved"] += 1
            continue
        question = r["nurse_question_id"].strip()
        answer = r["patient_response_id"].strip()
        profile = r["patient_profile_summary_id"].strip()
        if not all((question, answer, profile)):
            raise ValueError(f"Missing Indonesian fields for approved source {source_id}")
        if any(CJK.search(s) for s in (question, answer, profile)):
            raise ValueError(f"Chinese characters remain in approved ID fields: {source_id}")
        if re.search(r"\b(bagaimana saya bisa membantu anda|sebagai ai|saya adalah ai)\b", answer, re.I):
            raise ValueError(f"Potential assistant role drift in approved response: {source_id}")
        system = (
            "Kamu memerankan seorang PASIEN fiktif dalam simulasi pendidikan "
            "keperawatan jiwa. Mahasiswa adalah perawat yang berbicara denganmu. "
            f"Fakta profil pasien untuk skenario ini: {profile}\n"
            "Jawab hanya sebagai pasien, dalam bahasa Indonesia alami dan singkat. "
            "Jangan bertindak sebagai AI assistant atau tenaga kesehatan, "
            "dan jangan mengarang gejala maupun fakta keselamatan."
        )
        items.append({
            "prompt": [
                {"role": "system", "content": system},
                {"role": "user", "content": question},
            ],
            "completion": [{"role": "assistant", "content": answer}],
        })
        lineage.append({
            "record_index": len(items) - 1,
            "source_patient_id": source_id[0],
            "source_dialogue": source_id[1],
            "source_turn": source_id[2],
            "clinical_label": r["clinical_label"],
        })

    if not items:
        raise SystemExit(
            "Belum ada contoh yang lolos seluruh review. "
            "Lengkapi kolom adaptasi bahasa Indonesia dan tiga kolom approval."
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    lineage_path = out.with_suffix(".lineage.json")
    lineage_path.write_text(json.dumps(lineage, ensure_ascii=False, indent=2), encoding="utf-8")
    report = {
        "stage": "approved_unsplit_sft_candidates",
        "examples": len(items),
        "unique_source_patients": len({x["source_patient_id"] for x in lineage}),
        "skipped_counts": dict(reasons),
        "train_validation_test_split": "not_done_must_split_by_source_patient",
        "license_privacy_review": "user_attested_via_flag",
        "note": "Bukan gold standard. Harus dievaluasi lagi sebelum LoRA.",
    }
    report_path = out.with_suffix(".report.json")
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(items)} human-approved examples: {out}")
    print(f"Distinct source patients: {report['unique_source_patients']}")
    print(f"Lineage: {lineage_path} | report: {report_path}")
    print("NEXT: split by source patient, check duplicates/leakage, then train.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    prep = modes.add_parser("prepare", help="Generate human annotation queue")
    prep.add_argument("--source", required=True, type=Path)
    prep.add_argument("--queue", required=True, type=Path)
    bld = modes.add_parser("build", help="Create SFT candidate JSONL from approved Indonesian adaptations")
    bld.add_argument("--queue", required=True, type=Path)
    bld.add_argument("--out", required=True, type=Path)
    bld.add_argument("--license-reviewed", action="store_true")
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args.source, args.queue)
    else:
        build(args.queue, args.out, args.license_reviewed)


if __name__ == "__main__":
    main()
