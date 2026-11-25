import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_turn_eval import (
    evaluate_run,
    evaluate_text_against_expectation,
    load_turn_expectations,
    render_scorecard_markdown,
)

V2_QWEN = ROOT / "reports/sp1_model_accuracy/v2-dialogs/qwen3-0.6b/qwen3-0.6b.json"
V2_RULES = ROOT / "reports/sp1_model_accuracy/v2-dialogs/rules/rules.json"


class TurnExpectationEvalTests(unittest.TestCase):
    def setUp(self):
        self.expectations = load_turn_expectations()

    def test_loads_all_24_open_expectations_without_held_out(self):
        self.assertEqual(len(self.expectations), 24)
        self.assertIn("ardi-rewrite-v3-01", self.expectations)
        self.assertIn("dev_voice_open", self.expectations)
        self.assertIn("reg_negation_voice", self.expectations)

    def test_guarded_turn_allows_refusal_without_uncertainty_phrase(self):
        exp = self.expectations["ardi-rewrite-v3-07"]
        issues = evaluate_text_against_expectation(
            "Saya belum nyaman cerita banyak sekarang. Bisa pelan-pelan dulu?",
            exp,
            {"routing": "guarded", "facts": ["Belum nyaman cerita lebih jauh."]},
        )
        self.assertEqual(issues, [])

    def test_guarded_turn_still_blocks_invented_identity(self):
        exp = self.expectations["ardi-rewrite-v3-07"]
        issues = evaluate_text_against_expectation(
            "Saya belum nyaman, mungkin itu suara tetangga.",
            exp,
            {"routing": "guarded", "facts": ["Belum nyaman cerita lebih jauh."]},
        )
        self.assertTrue(any("tetangga" in item or "extra_claim" in item for item in issues))

    def test_evaluates_saved_v2_runs_and_computes_nontrivial_rewrite_rate(self):
        rules_ev = evaluate_run(json.loads(V2_RULES.read_text(encoding="utf-8")), self.expectations)
        qwen_ev = evaluate_run(json.loads(V2_QWEN.read_text(encoding="utf-8")), self.expectations)

        self.assertEqual(rules_ev["metrics"]["delivered_pass"], 12)
        self.assertEqual(rules_ev["metrics"]["delivered_evaluated"], 12)
        self.assertEqual(qwen_ev["metrics"]["model_calls"], 12)
        self.assertEqual(qwen_ev["metrics"]["fallback_total"], 4)
        self.assertEqual(qwen_ev["metrics"]["exact_copy_count"], 3)
        self.assertEqual(qwen_ev["metrics"]["nontrivial_rewrite_count"], 5)
        self.assertEqual(qwen_ev["metrics"]["delivered_pass"], 12)

        md = render_scorecard_markdown([rules_ev, qwen_ev])
        self.assertIn("Scorecard Ekspektasi Per Giliran SP1 Ardi", md)
        self.assertIn("`qwen3-0.6b`", md)


if __name__ == "__main__":
    unittest.main(verbosity=2)
