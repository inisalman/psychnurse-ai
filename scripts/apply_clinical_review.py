"""Apply formal clinical review approval to candidate SFT/DPO datasets.

Updates `training_approved` and `review_status` in `sft_train_candidates.jsonl`
and `dpo_pairs_candidates.jsonl`, re-verifies zero evaluation leakage, and writes
an immutable approval audit record into `dataset_manifest.json`.

Usage:
  python scripts/apply_clinical_review.py --reviewer "Ns. Reviewer, M.Kep" --approve-all-reviewed --dry-run
  python scripts/apply_clinical_review.py --reviewer "Ns. Reviewer, M.Kep" --approve-ids sft-train-ah-101-voice_open_1
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_sp1_sft_dpo_dataset as builder  # noqa: E402

DEFAULT_DIR = ROOT / "data/candidates/sp1_custom_model_v1"


def apply_review(
    dataset_dir: Path,
    *,
    reviewer: str,
    approve_all_reviewed: bool = False,
    approve_ids: set[str] | None = None,
    reject_ids: set[str] | None = None,
    dry_run: bool = False,
) -> dict:
    if not reviewer or not reviewer.strip():
        raise ValueError("Nama reviewer klinis wajib diisi (--reviewer).")
    approve_ids = approve_ids or set()
    reject_ids = reject_ids or set()
    if not approve_all_reviewed and not approve_ids and not reject_ids:
        raise ValueError("Pilih --approve-all-reviewed, --approve-ids, atau --reject-ids.")

    sft_path = dataset_dir / "sft_train_candidates.jsonl"
    dpo_path = dataset_dir / "dpo_pairs_candidates.jsonl"
    sft_rows = [json.loads(line) for line in sft_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    dpo_rows = [json.loads(line) for line in dpo_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    timestamp = datetime.now(timezone.utc).isoformat()
    counts = {"sft_approved": 0, "dpo_approved": 0, "rejected": 0}

    for kind, rows in (("sft", sft_rows), ("dpo", dpo_rows)):
        for row in rows:
            rid = row["id"]
            if rid in reject_ids:
                row["training_approved"] = False
                row["review_status"] = "rejected_clinical_review"
                row["reviewed_by"] = reviewer.strip()
                row["reviewed_at"] = timestamp
                counts["rejected"] += 1
            elif approve_all_reviewed or rid in approve_ids:
                row["training_approved"] = True
                row["review_status"] = "approved_for_training"
                row["reviewed_by"] = reviewer.strip()
                row["reviewed_at"] = timestamp
                counts[f"{kind}_approved"] += 1

    builder.assert_no_evaluation_leakage(sft_rows, dpo_rows)

    if not dry_run:
        sft_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in sft_rows) + "\n", encoding="utf-8")
        dpo_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in dpo_rows) + "\n", encoding="utf-8")
        manifest_path = dataset_dir / "dataset_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
        manifest["training_approved_sft"] = sum(1 for r in sft_rows if r.get("training_approved"))
        manifest["training_approved_dpo"] = sum(1 for r in dpo_rows if r.get("training_approved"))
        if manifest["training_approved_sft"] == len(sft_rows) and manifest["training_approved_dpo"] == len(dpo_rows):
            manifest["review_status"] = "approved_for_training"
        elif manifest["training_approved_sft"] > 0 or manifest["training_approved_dpo"] > 0:
            manifest["review_status"] = "partially_approved_for_training"
        manifest["last_review"] = {
            "reviewer": reviewer.strip(),
            "reviewed_at": timestamp,
            "approve_all_reviewed": approve_all_reviewed,
        }
        manifest["files"] = {
            "sft_train_candidates.jsonl": {
                "count": len(sft_rows),
                "sha256": hashlib.sha256(sft_path.read_bytes()).hexdigest(),
            },
            "dpo_pairs_candidates.jsonl": {
                "count": len(dpo_rows),
                "sha256": hashlib.sha256(dpo_path.read_bytes()).hexdigest(),
            },
        }
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "dry_run": dry_run,
        "reviewer": reviewer.strip(),
        "total_sft": len(sft_rows),
        "total_dpo": len(dpo_rows),
        **counts,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply clinical review approval to SP1 training candidates")
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--reviewer", required=True)
    parser.add_argument("--approve-all-reviewed", action="store_true")
    parser.add_argument("--approve-ids", nargs="*", default=[])
    parser.add_argument("--reject-ids", nargs="*", default=[])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    result = apply_review(
        args.dataset_dir if args.dataset_dir.is_absolute() else ROOT / args.dataset_dir,
        reviewer=args.reviewer,
        approve_all_reviewed=args.approve_all_reviewed,
        approve_ids=set(args.approve_ids),
        reject_ids=set(args.reject_ids),
        dry_run=args.dry_run,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
