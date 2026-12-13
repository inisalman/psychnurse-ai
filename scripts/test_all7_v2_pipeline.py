"""End-to-end tests for refined natural 7-diagnosis pipeline (`all7_student_v2`),
expanded anti-English/anti-typo validator, clean `_facts_for()` punctuation,
`all7-v1` checkpoint protection, Colab bundle isolation, and v2 notebook.
"""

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
import build_all7_v2_student_dataset as all7_v2_builder  # noqa: E402
import pack_colab_training_bundle as packer  # noqa: E402
import train_custom_student_sft_dpo as trainer  # noqa: E402
from scenarios.response_validator import fallback_reason, validate_patient_response  # noqa: E402
from scenarios.sp1_rewrite import _facts_for  # noqa: E402


class All7V2PipelineTests(unittest.TestCase):
    def test_expanded_english_leak_and_meta_typo_guardrails(self):
        base_plan = {
            "routing": "hdr_declined",
            "diagnosis_id": "hdr",
            "sp": "SP2",
            "facts": ["Belum siap mencoba latihan kegiatan sekarang."],
            "unknown": [],
        }
        english_samples = (
            "Maaf Ners, saya masih too shy untuk mencoba hari ini.",
            "Menurut saya ini terlalu too fast, Ners.",
            "Saya belum ready untuk mulai latihan sekarang, Ners.",
            "Saya even belum berani mencoba latihan itu, Ners.",
        )
        for sample in english_samples:
            result = validate_patient_response(sample, plan=base_plan)
            self.assertEqual(result["status"], "blocked", sample)
            self.assertIn("english_word_leak", result["issues"], sample)
            self.assertEqual(fallback_reason(result["issues"]), "english_word_leak", sample)

        meta_typo_samples = (
            "Saya merasa tidak dipercaya, Ners. Jangan membuka fakta baru.",
            "Saya masih merasa tenang, tidak mengklaim waham itu terbukti benar.",
            "Saya merasa agak lega tanpa sembuh instan, Ners.",
            "Saya ingin latihan di ruang perawanan nanti, Ners.",
            "Saya mau coba bicakap pelan dengan perawat, Ners.",
            "Saya belum sanggup mengobrani masalah itu sekarang, Ners.",
        )
        for sample in meta_typo_samples:
            result = validate_patient_response(sample, plan=base_plan)
            self.assertEqual(result["status"], "blocked", sample)
            self.assertIn("meta_instruction_leak", result["issues"], sample)
            self.assertEqual(fallback_reason(result["issues"]), "meta_instruction_leak", sample)

    def test_facts_for_preserves_punctuation_and_removes_meta_phrases(self):
        # Period preserved when ", Ners." is stripped mid-sentence
        dpd_facts = _facts_for(
            "dpd_assessment",
            "Sebenarnya dulu saya lumayan rapi, Ners. Di sini saja rasanya lelah sekali untuk mulai mandi.",
        )
        self.assertEqual(len(dpd_facts), 1)
        self.assertIn("lumayan rapi. Di sini", dpd_facts[0])
        self.assertNotIn("lumayan rapi Di sini", dpd_facts[0])

        # No meta-clinical phrasing in whm_collusion_guard or *_student_evaluation
        whm_collusion = _facts_for(
            "whm_collusion_guard",
            "Saya tetap yakin perasaan saya nyata, tapi saya mau fokus dulu bicara pelan dengan Ners.",
        )
        joined_whm = " ".join(whm_collusion).casefold()
        self.assertNotIn("tidak mengklaim waham", joined_whm)
        self.assertNotIn("tanpa sembuh instan", joined_whm)

        for eval_routing in (
            "hdr_student_evaluation",
            "iso_student_evaluation",
            "dpd_student_evaluation",
            "rpk_student_evaluation",
            "whm_student_evaluation",
            "rbd_student_evaluation",
        ):
            eval_facts = " ".join(_facts_for(eval_routing, "Lumayan sedikit lebih lega, Ners.")).casefold()
            self.assertNotIn("tanpa sembuh instan", eval_facts, eval_routing)
            self.assertNotIn("tidak mengklaim waham", eval_facts, eval_routing)

        # No robotic colon prefix in willing facts
        for willing_routing in (
            "hdr_willing",
            "iso_willing",
            "dpd_willing",
            "rpk_willing",
            "whm_willing",
            "rbd_willing",
        ):
            willing_facts = " ".join(_facts_for(willing_routing, "Baik, Ners, saya mau coba pelan-pelan."))
            self.assertNotIn(":", willing_facts, willing_routing)

    def test_protected_checkpoints_include_all7_v1(self):
        for protected in (
            ROOT / "models/ardi-lora-pilot",
            ROOT / "models/student-qwen3-1.7b-sp1-v1",
            ROOT / "models/student-qwen3-1.7b-sp1-sp4-v2",
            ROOT / "models/student-qwen3-1.7b-all5-v1",
            ROOT / "models/student-qwen3-1.7b-all7-v1",
        ):
            with self.assertRaises(ValueError):
                trainer.assert_safe_output_dir(protected)

    def test_build_all7_v2_approve_pack_extract_and_dry_run_in_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            ds_dir = tmp / "all7_student_v2"
            summary = all7_v2_builder.build_all(output_dir=ds_dir)
            self.assertEqual(summary["training_profile_count"], 49)
            self.assertEqual(summary["excluded_eval_count"], 14)
            self.assertGreaterEqual(summary["sft_count"], 3300)
            self.assertGreaterEqual(summary["dpo_count"], 1150)
            self.assertGreaterEqual(summary["sft_by_diagnosis"]["hdr"], 400)
            self.assertEqual(
                set(summary["sft_by_diagnosis"].keys()),
                {"dpd", "halusinasi", "hdr", "isos", "rbd", "rpk", "whm"},
            )

            manifest = json.loads((ds_dir / "dataset_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["review_status"], "draft_pending_clinical_review")
            self.assertEqual(manifest["training_approved_sft"], 0)
            self.assertEqual(manifest["training_approved_dpo"], 0)
            self.assertEqual(len(manifest["excluded_eval_profiles"]), 14)
            self.assertEqual(manifest["anti_leakage"], "PASS")

            # Unapproved training must block
            with self.assertRaises(ValueError):
                trainer.load_verified_datasets(ds_dir, allow_unapproved=False)

            # Clinical approval in temp dir succeeds cleanly
            review_cli.apply_review(
                ds_dir,
                reviewer="Ns. Test Reviewer v2",
                approve_all_reviewed=True,
                dry_run=False,
            )
            sft_ok, dpo_ok, meta_ok = trainer.load_verified_datasets(ds_dir, allow_unapproved=False)
            self.assertEqual(len(sft_ok), summary["sft_count"])
            self.assertEqual(len(dpo_ok), summary["dpo_count"])
            self.assertTrue(meta_ok["anti_leakage_verified"])

            # Pack Colab zip bundle from repo's real all7_student_v2 & verify forbidden markers excluded
            zip_path = tmp / "all7_v2_bundle.zip"
            bundle_info = packer.build_bundle(
                output_zip=zip_path,
                dataset_dir=ROOT / "data/candidates/all7_student_v2",
                include_sp2_sp4_eval=True,
            )
            self.assertTrue(bundle_info["held_out_excluded"])

            with zipfile.ZipFile(zip_path, "r") as zf:
                names = zf.namelist()
                joined = "\n".join(names).casefold()
                for forbidden in (
                    "held_out",
                    "kti_cases_v1",
                    "data/raw",
                    "student-qwen3-1.7b-all5-v1",
                    "student-qwen3-1.7b-all7-v1",
                ):
                    self.assertNotIn(forbidden, joined)
                self.assertIn("data/candidates/all7_student_v2/dataset_manifest.json", names)

                isolated = tmp / "colab_isolated_v2"
                zf.extractall(isolated)

            out_dir = isolated / "models/student-qwen3-1.7b-all7-v2-test-dry"
            proc = subprocess.run(
                [
                    sys.executable,
                    "scripts/train_custom_student_sft_dpo.py",
                    "--base-model", "Qwen/Qwen3-1.7B",
                    "--dataset-dir", "data/candidates/all7_student_v2",
                    "--pref-method", "dpo",
                    "--output-dir", str(out_dir),
                    "--sft-epochs", "2.5",
                    "--sft-lr", "1e-4",
                    "--pref-epochs", "1.0",
                    "--pref-lr", "3e-5",
                    "--pref-beta", "0.15",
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
            self.assertAlmostEqual(exp_manifest["hyperparameters"]["sft_epochs"], 2.5)
            self.assertAlmostEqual(exp_manifest["hyperparameters"]["sft_lr"], 1e-4)
            self.assertAlmostEqual(exp_manifest["hyperparameters"]["pref_epochs"], 1.0)
            self.assertAlmostEqual(exp_manifest["hyperparameters"]["pref_lr"], 3e-5)
            self.assertAlmostEqual(exp_manifest["hyperparameters"]["pref_beta"], 0.15)

    def test_all7_v2_colab_notebook_valid(self):
        nb_path = ROOT / "notebooks/train_student_all7_v2_colab.ipynb"
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        self.assertEqual(nb["nbformat"], 4)
        self.assertGreaterEqual(len(nb["cells"]), 8)
        all_text = "\n".join("".join(c.get("source") or []) for c in nb["cells"])
        for token in (
            "student-qwen3-1.7b-all7-v2",
            "all7_student_v2",
            "1e-4",
            "3e-5",
            "0.15",
            "run_live",
            "tqdm",
            "whm_collusion_trap",
            "rbd_safety_screen",
            "hdr_declined",
            "halusinasi_eval_unknown",
        ):
            self.assertIn(token, all_text)


if __name__ == "__main__":
    unittest.main()
