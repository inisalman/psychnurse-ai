"""Verification tests for Unified Multi-Diagnosis Student v3 (HAL-01 + HDR-02) dataset & training gate."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_multi_diagnosis_student_v3_dataset as v3_builder  # noqa: E402
import build_sp1_sft_dpo_dataset as sp1_builder  # noqa: E402
import train_custom_student_sft_dpo as trainer  # noqa: E402


class UnifiedStudentV3PipelineTests(unittest.TestCase):
    def test_v3_dataset_builds_cleanly_with_zero_leakage_and_blocks_unapproved_training(self):
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "v3_out"
            summary = v3_builder.build_all(output_dir=out_dir)

            self.assertEqual(summary["sft_by_diagnosis"]["halusinasi"], 670)
            self.assertEqual(summary["sft_by_diagnosis"]["hdr"], 252)
            self.assertEqual(summary["sft_count"], 922)
            self.assertEqual(summary["dpo_by_diagnosis"]["halusinasi"], 335)
            self.assertEqual(summary["dpo_by_diagnosis"]["hdr"], 63)
            self.assertEqual(summary["dpo_count"], 398)

            manifest = json.loads((out_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["anti_leakage"], "PASS")
            self.assertEqual(manifest["review_status"], "draft_pending_clinical_review")
            self.assertEqual(manifest["training_approved_sft"], 0)
            self.assertEqual(manifest["training_approved_dpo"], 0)
            self.assertTrue((out_dir / "CLINICAL_REVIEW_SHEET.md").exists())
            self.assertTrue((out_dir / "SUMMARY.md").exists())

            # Training without clinical review approval MUST be blocked
            with self.assertRaises(ValueError):
                trainer.load_verified_datasets(out_dir, allow_unapproved=False)

            # Dry-run override loads all 922 SFT + 398 DPO cleanly
            sft_rows, dpo_rows, meta = trainer.load_verified_datasets(out_dir, allow_unapproved=True)
            self.assertEqual(len(sft_rows), 922)
            self.assertEqual(len(dpo_rows), 398)
            self.assertTrue(meta["anti_leakage_verified"])

    def test_anti_leakage_catches_hdr_eval_profiles_lina_and_fajar(self):
        for eval_marker in ("EVAL-HDR-002", "Lina", "EVAL-HDR-003", "Fajar", "EVAL-AH-002", "Budi"):
            bad_row = [{"id": "leak-test", "messages": [{"role": "user", "content": f"Halo {eval_marker}"}]}]
            with self.assertRaises(ValueError):
                sp1_builder.assert_no_evaluation_leakage(bad_row, [])

    def test_v2_checkpoint_is_protected_from_overwrite(self):
        with self.assertRaises(ValueError):
            trainer.assert_safe_output_dir(ROOT / "models/student-qwen3-1.7b-sp1-sp4-v2")


if __name__ == "__main__":
    unittest.main()
