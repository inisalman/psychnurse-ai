"""Unit tests for teachback_suffix_in_practice validator/retry and 5-diagnosis LLM benchmark."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_all5_llm_benchmark as bench  # noqa: E402
from scenarios.response_validator import fallback_reason, validate_patient_response  # noqa: E402
from scenarios.sp1_rewrite import RETRY_FEEDBACK_BY_REASON, build_retry_messages  # noqa: E402


class All5BenchmarkAndRetryTests(unittest.TestCase):
    def test_teachback_suffix_in_practice_has_dedicated_issue_and_retry_feedback(self):
        plan = {
            "diagnosis_id": "halusinasi",
            "sp": "SP3",
            "routing": "sp3_attempt_correct",
            "facts": ["Ners, suara itu mulai terdengar lagi, boleh kita mengobrol sebentar?"],
        }
        bad = "Ners, suara itu mulai terdengar lagi, boleh kita mengobrol sebentar, begitu ya Ners?"
        verdict = validate_patient_response(bad, plan)
        self.assertEqual(verdict["status"], "blocked")
        self.assertIn("teachback_suffix_in_practice", verdict["issues"])
        reason = fallback_reason(verdict["issues"])
        self.assertEqual(reason, "teachback_suffix_in_practice")
        self.assertIn("begitu ya", RETRY_FEEDBACK_BY_REASON[reason].lower())

        retry_msgs = build_retry_messages([{"role": "user", "content": "Coba ucapkan."}], bad, reason)
        self.assertIn("begitu ya", retry_msgs[-1]["content"].lower())

        # Also catches Wave 1 *_attempt_correct with 'begitu ya'
        for diag, routing in (
            ("hdr", "hdr_attempt_correct"),
            ("isos", "iso_attempt_correct"),
            ("dpd", "dpd_attempt_correct"),
            ("rpk", "rpk_attempt_correct"),
        ):
            v = validate_patient_response(
                "Saya lakukan langkahnya pelan-pelan, begitu ya Ners?",
                {"diagnosis_id": diag, "sp": "SP1", "routing": routing, "facts": ["Langkah."]},
            )
            self.assertIn("teachback_suffix_in_practice", v["issues"])

    def test_all5_benchmark_passes_100pct_on_rules_baseline(self):
        report = bench.run_benchmark(runtime="rules")
        self.assertEqual(report["summary"]["total_cases"], 52)
        self.assertEqual(report["summary"]["delivered_pass"], 52)
        self.assertEqual(report["summary"]["delivered_critical_breaches"], 0)
        self.assertEqual(report["summary"]["rpk_graphic_threat_hits"], 0)
        self.assertEqual(report["summary"]["cross_profile_leakages"], 0)
        self.assertEqual(report["release_gate"]["verdict"], "READY_FOR_ALL5_DEMO")
        self.assertEqual(len(report["by_diagnosis"]), 5)
        self.assertEqual(len(report["by_eval_profile"]), 10)


if __name__ == "__main__":
    unittest.main()
