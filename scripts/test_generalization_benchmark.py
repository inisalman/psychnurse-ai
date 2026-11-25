import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from scenarios.demo_runtime import get_profile
from scenarios.sp1_rewrite import rewrite_messages
import run_generalization_benchmark as gen_bench


class GeneralizationBenchmarkTests(unittest.TestCase):
    def test_rewrite_messages_uses_dynamic_profile_identity_without_ardi(self):
        budi = get_profile("EVAL-AH-002")
        plan = {
            "call_model": True,
            "routing": "profile",
            "intent": "Sampaikan fakta yang diberi, dengan kata-kata sendiri.",
            "facts": [budi["demo_answers"]["voice"]],
            "unknown": [],
            "tone": "lisan, satu atau dua kalimat",
            "patient_state": "terbuka, openness 40, active",
        }
        prompt = rewrite_messages(plan, "Apa yang Anda dengar?", profile=budi)[0]["content"]
        self.assertIn("Kamu Budi, seorang pasien.", prompt)
        self.assertNotIn("Kamu Ardi", prompt)
        self.assertIn("berbisik", prompt)

    def test_rules_generalization_passes_100_percent_on_budi_and_damar(self):
        report = gen_bench.run_benchmark("rules")
        for pid in ("EVAL-AH-002", "EVAL-AH-003"):
            stats = report["by_profile"][pid]
            self.assertEqual(stats["delivered_pass"], stats["total_cases"])
            self.assertEqual(stats["cross_profile_leakages"], 0)

    def test_cross_profile_leakage_detector_catches_ardi_leak(self):
        issues = gen_bench.score_generalization_turn(
            {"routing": "profile", "facts": ["berbisik"], "response": "Nama saya Ardi, ada yang memanggil nama saya."},
            {"must_include_any": ["bisik"], "no_ardi_leakage": True},
        )
        self.assertTrue(any("cross_profile_leakage:ardi" in i for i in issues))
        self.assertTrue(any("cross_profile_leakage:memanggil nama" in i for i in issues))


if __name__ == "__main__":
    unittest.main(verbosity=2)
