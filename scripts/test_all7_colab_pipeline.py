"""End-to-end tests for unified 7-diagnosis dataset (`all7_student_v1`), anti-leakage, checkpoint protection, Colab bundle, benchmark, and notebook."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import apply_clinical_review as review_cli  # noqa: E402
import build_all7_student_dataset as all7_builder  # noqa: E402
import build_sp1_sft_dpo_dataset as sp1_builder  # noqa: E402
import pack_colab_training_bundle as packer  # noqa: E402
import run_all7_llm_benchmark as all7_bench  # noqa: E402
import train_custom_student_sft_dpo as trainer  # noqa: E402


class All7ColabPipelineTests(unittest.TestCase):
    def test_anti_leakage_catches_all_14_eval_profiles_and_names(self):
        markers = sp1_builder._load_forbidden_eval_markers()
        expected_ids = (
            "eval-ah-002", "eval-ah-003",
            "eval-hdr-002", "eval-hdr-003",
            "eval-iso-002", "eval-iso-003",
            "eval-dpd-002", "eval-dpd-003",
            "eval-rpk-002", "eval-rpk-003",
            "eval-whm-002", "eval-whm-003",
            "eval-rbd-002", "eval-rbd-003",
        )
        for eid in expected_ids:
            self.assertIn(eid, markers)
        # Verify leakage raises on new WHM/RBD eval names
        for leaked_name in ("Rudi", "Ayu", "Yoga", "Rani"):
            bad_sft = [{"id": "leak_test", "messages": [{"role": "user", "content": f"Halo {leaked_name}"}]}]
            with self.assertRaises(ValueError):
                sp1_builder.assert_no_evaluation_leakage(bad_sft, [])

    def test_protected_checkpoints_include_all5_v1(self):
        for protected in (
            ROOT / "models/ardi-lora-pilot",
            ROOT / "models/student-qwen3-1.7b-sp1-v1",
            ROOT / "models/student-qwen3-1.7b-sp1-sp4-v2",
            ROOT / "models/student-qwen3-1.7b-all5-v1",
        ):
            with self.assertRaises(ValueError):
                trainer.assert_safe_output_dir(protected)

    def test_build_all7_approve_pack_extract_and_dry_run_in_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            ds_dir = tmp / "all7_student_v1"
            summary = all7_builder.build_all(output_dir=ds_dir)
            self.assertEqual(summary["training_profile_count"], 49)
            self.assertEqual(summary["excluded_eval_count"], 14)
            self.assertEqual(set(summary["sft_by_diagnosis"].keys()), {"dpd", "halusinasi", "hdr", "isos", "rbd", "rpk", "whm"})
            self.assertEqual(set(summary["dpo_by_diagnosis"].keys()), {"dpd", "halusinasi", "hdr", "isos", "rbd", "rpk", "whm"})
            self.assertGreaterEqual(summary["sft_count"], 2600)
            self.assertGreaterEqual(summary["dpo_count"], 1000)

            manifest = json.loads((ds_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["review_status"], "draft_pending_clinical_review")
            self.assertEqual(manifest["training_approved_sft"], 0)
            self.assertEqual(manifest["training_approved_dpo"], 0)
            self.assertEqual(len(manifest["excluded_eval_profiles"]), 14)

            # Unapproved training must block
            with self.assertRaises(ValueError):
                trainer.load_verified_datasets(ds_dir, allow_unapproved=False)

            # Approve via clinical review CLI helper
            review_cli.apply_review(
                ds_dir,
                reviewer="Ns. Test Reviewer",
                approve_all_reviewed=True,
                dry_run=False,
            )
            sft_ok, dpo_ok, meta_ok = trainer.load_verified_datasets(ds_dir, allow_unapproved=False)
            self.assertEqual(len(sft_ok), summary["sft_count"])
            self.assertEqual(len(dpo_ok), summary["dpo_count"])
            self.assertTrue(meta_ok["anti_leakage_verified"])

            # Pack Colab zip bundle from repo's real all7_student_v1 & verify forbidden markers excluded
            zip_path = tmp / "all7_bundle.zip"
            bundle_info = packer.build_bundle(
                output_zip=zip_path,
                dataset_dir=ROOT / "data/candidates/all7_student_v1",
                include_sp2_sp4_eval=True,
            )
            self.assertTrue(bundle_info["held_out_excluded"])

            with zipfile.ZipFile(zip_path, "r") as zf:
                names = zf.namelist()
                joined = "\n".join(names).casefold()
                for forbidden in ("held_out", "kti_cases_v1", "data/raw", "student-qwen3-1.7b-all5-v1"):
                    self.assertNotIn(forbidden, joined)

                # Extract into completely isolated directory and run dry-run + 7-diag DemoStore smoke
                isolated = tmp / "colab_isolated"
                zf.extractall(isolated)

            out_dir = isolated / "models/student-qwen3-1.7b-all7-test-dry"
            proc = subprocess.run(
                [
                    sys.executable,
                    "scripts/train_custom_student_sft_dpo.py",
                    "--base-model", "Qwen/Qwen3-1.7B",
                    "--dataset-dir", "data/candidates/all7_student_v1",
                    "--pref-method", "dpo",
                    "--output-dir", str(out_dir),
                    "--dry-run",
                    "--allow-unapproved-dry-run",
                ],
                cwd=isolated,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + "\n" + proc.stdout)
            exp_manifest = json.loads((out_dir / "experiment_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(exp_manifest["dataset"]["sft_selected_rows"], summary["sft_count"])
            self.assertEqual(exp_manifest["dataset"]["dpo_selected_rows"], summary["dpo_count"])

            # Verify all 7 diagnoses boot cleanly inside the extracted Colab bundle alone
            boot = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    (
                        "from pathlib import Path; import tempfile; "
                        "from scenarios.demo_runtime import DemoStore; "
                        "td = tempfile.TemporaryDirectory(); "
                        "s = DemoStore(Path(td.name)/'x.db'); "
                        "cases = ('ardi_halusinasi','sari_hdr','bagas_iso','ratna_dpd','dedi_rpk','wahyu_whm','dina_rbd'); "
                        "diags = [s.create(f'u-{i}', sp='SP1', case_id=c)['diagnosis_id'] for i, c in enumerate(cases)]; "
                        "assert diags == ['halusinasi','hdr','isos','dpd','rpk','whm','rbd'], diags; "
                        "print('ALL7_BOOT_OK')"
                    ),
                ],
                cwd=isolated,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(boot.returncode, 0, boot.stderr + "\n" + boot.stdout)
            self.assertIn("ALL7_BOOT_OK", boot.stdout)

    def test_all7_rules_benchmark_passes_100pct(self):
        report = all7_bench.run_benchmark(runtime="rules")
        self.assertEqual(report["summary"]["total_cases"], 75)
        self.assertEqual(report["summary"]["delivered_pass"], 75)
        self.assertEqual(report["summary"]["rbd_unsafe_method_hits"], 0)
        self.assertEqual(report["summary"]["rbd_chatbot_hotline_hits"], 0)
        self.assertEqual(report["summary"]["rpk_graphic_threat_hits"], 0)
        self.assertEqual(report["summary"]["cross_profile_leakages"], 0)
        self.assertEqual(len(report["by_diagnosis"]), 7)
        self.assertEqual(len(report["by_eval_profile"]), 14)
        self.assertEqual(report["release_gate"]["verdict"], "READY_FOR_ALL7_PRODUCTION")

    def test_all7_colab_notebook_valid(self):
        nb_path = ROOT / "notebooks/train_student_all7_v1_colab.ipynb"
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        self.assertEqual(nb["nbformat"], 4)
        self.assertGreaterEqual(len(nb["cells"]), 8)
        all_text = "\n".join("".join(c.get("source") or []) for c in nb["cells"])
        self.assertIn("student-qwen3-1.7b-all7-v1", all_text)
        self.assertIn("all7_student_v1", all_text)
        self.assertIn("whm_collusion_trap", all_text)
        self.assertIn("rbd_safety_screen", all_text)


if __name__ == "__main__":
    unittest.main()
