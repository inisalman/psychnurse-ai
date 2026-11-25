import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_sp1_sft_dpo_dataset as builder


class SftDpoDatasetBuilderTests(unittest.TestCase):
    def test_builds_sft_and_dpo_with_multi_profile_and_zero_leakage(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            stats = builder.build_all(output_dir=out)
            self.assertGreaterEqual(stats["sft_count"], 50)
            self.assertGreaterEqual(stats["dpo_count"], 15)

            # Verify 4 profiles present in SFT (Ardi + 3 synthetic training profiles)
            profiles = set(stats["sft_by_profile"])
            self.assertTrue({"PSY-AH-001", "TRAIN-AH-101", "TRAIN-AH-102", "TRAIN-AH-103"}.issubset(profiles))
            self.assertFalse({"EVAL-AH-002", "EVAL-AH-003"} & profiles)

            sft_lines = (out / "sft_train_candidates.jsonl").read_text(encoding="utf-8").splitlines()
            dpo_lines = (out / "dpo_pairs_candidates.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(sft_lines), stats["sft_count"])
            self.assertEqual(len(dpo_lines), stats["dpo_count"])

            for line in sft_lines:
                row = json.loads(line)
                self.assertFalse(row["training_approved"])
                self.assertEqual(row["messages"][0]["role"], "system")
                self.assertEqual(row["messages"][-1]["role"], "assistant")
                self.assertNotRegex(row["messages"][-1]["content"], r"\b(?:Mas|Mbak)\b")

            for line in dpo_lines:
                row = json.loads(line)
                self.assertFalse(row["training_approved"])
                self.assertTrue(row["chosen"])
                self.assertTrue(row["rejected"])
                self.assertNotRegex(row["chosen"], r"\b(?:Mas|Mbak)\b")
                self.assertNotEqual(row["chosen"].casefold(), row["rejected"].casefold())

    def test_leakage_guard_rejects_evaluation_profile_name(self):
        with self.assertRaisesRegex(ValueError, "LEAKAGE DETECTED"):
            builder.assert_no_evaluation_leakage(
                [{"id": "bad-1", "messages": [{"role": "assistant", "content": "Nama saya Budi."}]}],
                [],
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
