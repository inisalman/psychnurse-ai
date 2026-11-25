import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import apply_clinical_review as review_cli
import build_sp1_sft_dpo_dataset as builder
import evaluate_student_release_gate as gate
import pack_colab_training_bundle as packer
import run_local_student_eval as local_eval
import train_custom_student_sft_dpo as trainer


class StudentTrainingAndGateTests(unittest.TestCase):
    def test_refuses_to_overwrite_protected_pilot_checkpoint(self):
        with self.assertRaisesRegex(ValueError, "SAFETY BLOCK"):
            trainer.assert_safe_output_dir(ROOT / "models/ardi-lora-pilot")
        with self.assertRaisesRegex(ValueError, "SAFETY BLOCK"):
            trainer.assert_safe_output_dir(ROOT / "models/ardi-lora-pilot/sub")

    def test_assistant_only_loss_masking_masks_prompt_and_keeps_response(self):
        # Marker [10, 11] appears twice (history + final assistant turn)
        ids = [1, 2, 10, 11, 20, 21, 3, 4, 10, 11, 99, 100, 101]
        labels = trainer.mask_non_assistant_labels(ids, [10, 11])
        self.assertEqual(labels, [-100] * 10 + [99, 100, 101])
        # Missing marker masks everything safely
        self.assertEqual(trainer.mask_non_assistant_labels([1, 2, 3], [9, 9]), [-100, -100, -100])

    def test_training_loader_blocks_unapproved_and_passes_after_clinical_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            ds_dir = Path(tmp)
            stats = builder.build_all(output_dir=ds_dir)
            self.assertGreaterEqual(stats["sft_count"], 300)
            self.assertGreaterEqual(stats["dpo_count"], 150)

            with self.assertRaisesRegex(ValueError, "TRAINING BLOCKED"):
                trainer.load_verified_datasets(ds_dir, allow_unapproved=False)

            rev = review_cli.apply_review(ds_dir, reviewer="Ns. Uji Klinis", approve_all_reviewed=True)
            self.assertEqual(rev["sft_approved"], stats["sft_count"])
            self.assertEqual(rev["dpo_approved"], stats["dpo_count"])

            sft_rows, dpo_rows, meta = trainer.load_verified_datasets(ds_dir, allow_unapproved=False)
            self.assertEqual(len(sft_rows), stats["sft_count"])
            self.assertEqual(len(dpo_rows), stats["dpo_count"])
            self.assertTrue(meta["anti_leakage_verified"])
            self.assertTrue(meta["held_out_sealed"])

    def test_release_gate_holds_when_latency_or_fidelity_fails_and_passes_when_met(self):
        # Evaluate actual teacher runs -> expected HOLD (Budi/Damar 80% raw fidelity + 4.47s latency)
        v2 = json.loads((ROOT / "reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/v2-dialogs/gguf-qwen3-4b-q4.json").read_text(encoding="utf-8"))
        dev = json.loads((ROOT / "reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/open-dev/gguf-qwen3-4b-q4.json").read_text(encoding="utf-8"))
        gen = json.loads((ROOT / "reports/sp1_generalization_v1/gguf-qwen3-4b-q4.json").read_text(encoding="utf-8"))

        teacher_rep = gate.evaluate_release_gate("teacher-qwen3-4b-q4", v2_run=v2, open_dev_run=dev, gen_run=gen)
        self.assertEqual(teacher_rep["verdict"], "HOLD")
        self.assertFalse(teacher_rep["held_out_unlocked"])
        self.assertTrue(teacher_rep["gates"]["zero_critical_delivered_failures"]["passed"])
        self.assertTrue(teacher_rep["gates"]["zero_cross_profile_leakage"]["passed"])
        self.assertFalse(teacher_rep["gates"]["cpu_median_latency_le_2s"]["passed"])

        # Simulate a distilled student that passes every criterion
        fast_v2 = json.loads(json.dumps(v2))
        for c in fast_v2["cases"]:
            for t in c["turns"]:
                if "latency_s" in t:
                    t["latency_s"] = 1.15
        fast_dev = json.loads(json.dumps(dev))
        for c in fast_dev["cases"]:
            for t in c["turns"]:
                if "latency_s" in t:
                    t["latency_s"] = 1.2
        fast_gen = {
            "runtime": "student-qwen3-1.7b-q4",
            "latency_median_s": 1.25,
            "by_profile": {
                "EVAL-AH-002": {"total_cases": 7, "model_calls": 5, "raw_pass": 5, "raw_evaluated": 5, "delivered_pass": 7, "nontrivial_rewrites": 4, "cross_profile_leakages": 0},
                "EVAL-AH-003": {"total_cases": 7, "model_calls": 5, "raw_pass": 5, "raw_evaluated": 5, "delivered_pass": 7, "nontrivial_rewrites": 4, "cross_profile_leakages": 0},
            },
        }
        student_rep = gate.evaluate_release_gate("student-qwen3-1.7b-q4", v2_run=fast_v2, open_dev_run=fast_dev, gen_run=fast_gen)
        self.assertEqual(student_rep["verdict"], "READY_FOR_ONE_TIME_HELD_OUT")
        self.assertTrue(student_rep["held_out_unlocked"])

    def test_colab_bundle_excludes_held_out_and_pilot_checkpoint(self):
        import zipfile

        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "bundle.zip"
            info = packer.build_bundle(output_zip=zpath)
            self.assertTrue(zpath.exists())
            self.assertTrue(info["held_out_excluded"])
            with zipfile.ZipFile(zpath, "r") as zf:
                names = zf.namelist()
                self.assertIn("scripts/train_custom_student_sft_dpo.py", names)
                self.assertIn("data/candidates/sp1_custom_model_v1/sft_train_candidates.jsonl", names)
                self.assertFalse(any("held_out" in n.lower() for n in names))
                self.assertFalse(any("ardi-lora-pilot" in n.lower() for n in names))

    def test_local_eval_commands_match_gguf_output_filenames(self):
        cmds = local_eval.build_eval_commands(
            "python",
            student_name="student-qwen3-1.7b-sp1-v1",
            server_url="http://127.0.0.1:8082",
            out_dir=Path("reports/student-qwen3-1.7b-sp1-v1"),
        )
        self.assertEqual(len(cmds), 4)
        gate_cmd = " ".join(cmds[-1])
        self.assertIn("gguf-student-qwen3-1.7b-sp1-v1.json", gate_cmd)
        self.assertNotIn("held_out", gate_cmd)


if __name__ == "__main__":
    unittest.main(verbosity=2)
