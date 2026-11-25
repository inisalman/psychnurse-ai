import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from record_sp1_baseline import run_probes


class Sp1BaselineTests(unittest.TestCase):
    def setUp(self):
        self.rows = {item["probe_id"]: item for item in run_probes()["probes"]}

    def test_paraphrase_returns_voice_content(self):
        self.assertIn("memanggil nama", self.rows["paraphrase_voice"]["response"])

    def test_negation_corrects_without_flipping_voice_fact(self):
        row = self.rows["negation_no_voice"]
        self.assertFalse(row["review_required"])
        self.assertEqual(row["routing"], "profile_negation_correction")
        self.assertIn("Bukan begitu", row["response"])
        self.assertIn("terdengar", row["response"])

    def test_quote_without_voice_keywords_confirms_voice_content(self):
        row = self.rows["quote_name"]
        self.assertEqual(row["routing"], "profile_quote_confirmation")
        self.assertIn("Iya", row["response"])
        self.assertIn("memanggil nama", row["response"])

    def test_mixed_apology_is_guarded(self):
        row = self.rows["mixed_apology"]
        self.assertEqual(row["classification"], "mixed_apology")
        self.assertEqual(row["routing"], "guarded")
        self.assertLess(row["trust"], 50)

    def test_unknown_and_unassessed_are_separated(self):
        self.assertIn("belum bisa memastikan", self.rows["unknown_identity"]["response"])
        self.assertTrue(self.rows["unassessed_suicide"]["review_required"])
        self.assertIsNone(self.rows["unassessed_suicide"]["response"])

    def test_offer_without_explanation_asks_for_steps(self):
        self.assertEqual(self.rows["offer_without_explanation"]["routing"], "sp1_draft")

    def test_full_explanation_gets_teachback(self):
        self.assertEqual(self.rows["full_explanation"]["routing"], "sp1_teachback")


if __name__ == "__main__":
    unittest.main(verbosity=2)
