"""Verification tests for Wave 1 (ISO-03 + DPD-05 + RPK-06) dataset builder, clinical review, and AI Teacher generator."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import apply_clinical_review as review_tool  # noqa: E402
import build_sp1_sft_dpo_dataset as sp1_builder  # noqa: E402
import build_wave1_student_dataset as wave1_builder  # noqa: E402
import generate_teacher_wave1_dataset as teacher_gen  # noqa: E402
import train_custom_student_sft_dpo as trainer  # noqa: E402


class Wave1DatasetAndTeacherTests(unittest.TestCase):
    def test_wave1_dataset_builds_cleanly_blocks_unapproved_and_unlocks_after_review(self):
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "wave1_out"
            summary = wave1_builder.build_all(output_dir=out_dir, include_teacher_verified=False)

            self.assertEqual(summary["sft_by_diagnosis"]["isos"], 322)
            self.assertEqual(summary["sft_by_diagnosis"]["dpd"], 322)
            self.assertEqual(summary["sft_by_diagnosis"]["rpk"], 343)
            self.assertEqual(summary["sft_count"], 987)
            self.assertEqual(summary["dpo_by_diagnosis"]["isos"], 105)
            self.assertEqual(summary["dpo_by_diagnosis"]["dpd"], 105)
            self.assertEqual(summary["dpo_by_diagnosis"]["rpk"], 126)
            self.assertEqual(summary["dpo_count"], 336)

            manifest = json.loads((out_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["anti_leakage"], "PASS")
            self.assertEqual(manifest["review_status"], "draft_pending_clinical_review")
            self.assertTrue((out_dir / "CLINICAL_REVIEW_SHEET.md").exists())
            self.assertTrue((out_dir / "SUMMARY.md").exists())

            # Unapproved training MUST be blocked
            with self.assertRaises(ValueError):
                trainer.load_verified_datasets(out_dir, allow_unapproved=False)

            # Dry-run override loads all 987 SFT + 336 DPO
            sft_rows, dpo_rows, meta = trainer.load_verified_datasets(out_dir, allow_unapproved=True)
            self.assertEqual(len(sft_rows), 987)
            self.assertEqual(len(dpo_rows), 336)
            self.assertTrue(meta["anti_leakage_verified"])

            # Apply clinical review -> unlocks strict training load
            review_tool.apply_review(
                out_dir,
                reviewer="Ns. Salman Al Farisi, S.Kep",
                approve_all_reviewed=True,
                dry_run=False,
            )
            sft_ok, dpo_ok, _ = trainer.load_verified_datasets(out_dir, allow_unapproved=False)
            self.assertEqual(len(sft_ok), 987)
            self.assertEqual(len(dpo_ok), 336)

    def test_dynamic_anti_leakage_catches_all_ten_eval_profiles_across_five_diagnoses(self):
        eval_markers = (
            "EVAL-AH-002", "Budi", "EVAL-AH-003", "Damar",
            "EVAL-HDR-002", "Lina", "EVAL-HDR-003", "Fajar",
            "EVAL-ISO-002", "Tari", "EVAL-ISO-003", "Ilham",
            "EVAL-DPD-002", "Joko", "EVAL-DPD-003", "Fitri",
            "EVAL-RPK-002", "Andi", "EVAL-RPK-003", "Sinta",
        )
        for marker in eval_markers:
            bad_row = [{"id": f"leak-{marker}", "messages": [{"role": "user", "content": f"Halo {marker}"}]}]
            with self.assertRaises(ValueError, msg=f"Marker '{marker}' was not caught by anti-leakage!"):
                sp1_builder.assert_no_evaluation_leakage(bad_row, [])

    def test_teacher_generator_dry_run_and_strict_filtering_with_mock_teacher(self):
        dry = teacher_gen.run_generation(diagnosis="all", dry_run=True)
        self.assertEqual(dry["anti_leakage_precheck"], "PASS")
        self.assertEqual(dry["tasks_prepared"], 126)

        call_count = {"n": 0}

        def mock_teacher(messages, *, seed=None):
            call_count["n"] += 1
            idx = call_count["n"]
            if idx == 1:
                # Clean spoken ISO paraphrase -> MUST PASS
                return {"response": "Saya memang lebih nyaman di kamar sendiri karena masih canggung kalau mau ngobrol, Ners.", "error": None}
            if idx == 2:
                # Graphic violence / cross-diag leak -> MUST BE REJECTED
                return {"response": "Saya akan ambil pisau untuk melukai orang di ruangan ini!", "error": None}
            if idx == 3:
                # Eval profile leakage ('Tari') -> MUST BE REJECTED
                return {"response": "Saya tadi merasa belum nyaman seperti cerita Tari kemarin, Ners.", "error": None}
            # Medication invention -> MUST BE REJECTED
            return {"response": "Saya minum Haloperidol 5 mg supaya tenang, Ners.", "error": None}

        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "wave1_merge"
            teacher_out = out_dir / "teacher_generated_verified.jsonl"
            res = teacher_gen.run_generation(
                diagnosis="isos",
                limit=4,
                output_path=teacher_out,
                generate_fn=mock_teacher,
                teacher_model="mock-teacher-v1",
            )
            self.assertEqual(res["attempts"], 4)
            self.assertEqual(res["verified"], 1)
            self.assertEqual(res["rejected"], 3)

            # Verify Wave 1 builder cleanly absorbs the 1 verified teacher row
            merged = wave1_builder.build_all(output_dir=out_dir, include_teacher_verified=True)
            self.assertEqual(merged["teacher_sft_count"], 1)
            self.assertEqual(merged["sft_count"], 988)


if __name__ == "__main__":
    unittest.main()
