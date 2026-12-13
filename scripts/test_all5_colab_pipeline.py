"""End-to-end verification for Unified 5-Diagnosis (`all5_student_v1`) dataset, Colab bundle, and notebook."""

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

import apply_clinical_review as review_tool  # noqa: E402
import build_all5_student_dataset as all5_builder  # noqa: E402
import pack_colab_training_bundle as bundler  # noqa: E402
import train_custom_student_sft_dpo as trainer  # noqa: E402


class All5ColabPipelineTests(unittest.TestCase):
    def test_all5_dataset_review_and_training_gate(self):
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "all5_out"
            summary = all5_builder.build_all(output_dir=out_dir)

            self.assertEqual(summary["sft_count"], 1909)
            self.assertEqual(summary["dpo_count"], 734)
            self.assertEqual(
                summary["sft_by_diagnosis"],
                {"dpd": 322, "halusinasi": 670, "hdr": 252, "isos": 322, "rpk": 343},
            )
            self.assertEqual(
                summary["dpo_by_diagnosis"],
                {"dpd": 105, "halusinasi": 335, "hdr": 63, "isos": 105, "rpk": 126},
            )

            with self.assertRaises(ValueError):
                trainer.load_verified_datasets(out_dir, allow_unapproved=False)

            review_tool.apply_review(
                out_dir,
                reviewer="Ns. Salman Al Farisi, S.Kep",
                approve_all_reviewed=True,
                dry_run=False,
            )
            sft_rows, dpo_rows, meta = trainer.load_verified_datasets(out_dir, allow_unapproved=False)
            self.assertEqual(len(sft_rows), 1909)
            self.assertEqual(len(dpo_rows), 734)
            self.assertTrue(meta["anti_leakage_verified"])

    def test_colab_bundle_is_self_contained_in_isolated_directory_and_excludes_secrets(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            zip_path = td_path / "all5_bundle.zip"
            info = bundler.build_bundle(
                output_zip=zip_path,
                dataset_dir=ROOT / "data/candidates/all5_student_v1",
                include_sp2_sp4_eval=True,
            )
            self.assertTrue(zip_path.exists())
            self.assertTrue(info["held_out_excluded"])

            with zipfile.ZipFile(zip_path, "r") as zf:
                names = zf.namelist()
                for bad in ("held_out", "kti_cases_v1", "data/raw", "ardi-lora-pilot", "student-qwen3-1.7b-sp1-v1"):
                    self.assertFalse(any(bad in n.casefold() for n in names), f"Forbidden entry '{bad}' in bundle")

                isolated = td_path / "colab_sim"
                zf.extractall(isolated)

            # Simulate Colab execution inside isolated extracted directory
            dry = subprocess.run(
                [
                    sys.executable,
                    "scripts/train_custom_student_sft_dpo.py",
                    "--dataset-dir",
                    "data/candidates/all5_student_v1",
                    "--output-dir",
                    "models/student-qwen3-1.7b-all5-test-dry",
                    "--dry-run",
                    "--allow-unapproved-dry-run",
                ],
                cwd=isolated,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(dry.returncode, 0, f"Isolated dry-run failed:\n{dry.stdout}\n{dry.stderr}")

            # Verify DemoStore + all 5 diagnoses boot cleanly from the extracted bundle alone
            boot = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    (
                        "from pathlib import Path; import tempfile; "
                        "from scenarios.demo_runtime import DemoStore; "
                        "td = tempfile.TemporaryDirectory(); "
                        "s = DemoStore(Path(td.name)/'x.db'); "
                        "cases = ('ardi_halusinasi','sari_hdr','bagas_iso','ratna_dpd','dedi_rpk'); "
                        "diags = [s.create(f'u-{i}', sp='SP1', case_id=c)['diagnosis_id'] for i, c in enumerate(cases)]; "
                        "assert diags == ['halusinasi','hdr','isos','dpd','rpk'], diags; "
                        "print('ALL5_BOOT_OK')"
                    ),
                ],
                cwd=isolated,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(boot.returncode, 0, f"Isolated 5-diag boot failed:\n{boot.stdout}\n{boot.stderr}")
            self.assertIn("ALL5_BOOT_OK", boot.stdout)

    def test_colab_notebook_json_structure_is_valid(self):
        nb_path = ROOT / "notebooks/train_student_all5_v1_colab.ipynb"
        self.assertTrue(nb_path.exists())
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        self.assertEqual(nb.get("nbformat"), 4)
        self.assertGreaterEqual(len(nb.get("cells") or []), 8)
        full_src = "\n".join("".join(c.get("source") or []) for c in nb["cells"])
        self.assertIn("student-qwen3-1.7b-all5-v1", full_src)
        self.assertIn("data/candidates/all5_student_v1", full_src)
        self.assertIn("Q4_K_M", full_src)


if __name__ == "__main__":
    unittest.main()
