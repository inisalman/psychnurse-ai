import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_rewrite import apply_model_text, rewrite_messages

FIXTURE_PATH = ROOT / "data/evaluation/sp1_model_audit_v1/rewrite_regression_fixtures.json"
RECORDED_RUN = ROOT / "reports/sp1_model_followup/dev-v2/qwen3-0.6b.json"


def _fixtures():
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def _plan(case):
    return {
        "call_model": True,
        "reason": None,
        "routing": case["routing"],
        "rule_response": case["rule_response"],
        "intent": case["intent"],
        "facts": case["facts"],
        "unknown": case.get("unknown") or [],
        "tone": case["tone"],
    }


class RecordedQwen3RegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = _fixtures()
        cls.cases = {case["id"]: case for case in cls.payload["cases"]}

    def test_fixtures_match_recorded_qwen3_outputs(self):
        recorded = json.loads(RECORDED_RUN.read_text(encoding="utf-8"))
        by_id = {case["id"]: case for case in recorded["cases"]}
        for case in self.payload["cases"]:
            with self.subTest(case_id=case["id"]):
                row = by_id[case["id"]]
                self.assertEqual(case["recorded_model_response"], row["model_response"])
                self.assertEqual(case["recorded_raw_response"], row["raw_response"])
                self.assertEqual(case["recorded_fallback"], row["fallback"])
                self.assertEqual(case["routing"], row["routing"])
                self.assertEqual(case["facts"], row["facts"])

    def test_recorded_errors_that_passed_filter_now_fall_back(self):
        for case_id in ("ardi-rewrite-v3-06", "ardi-rewrite-v3-09", "ardi-rewrite-v3-11"):
            case = self.cases[case_id]
            with self.subTest(case_id=case_id):
                sent, meta = apply_model_text(plan=_plan(case), model_text=case["recorded_model_response"])
                self.assertEqual(sent, case["rule_response"])
                self.assertEqual(meta["fallback"], case["expect_fallback"])
                self.assertEqual(meta["raw"], case["recorded_model_response"])

    def test_v3_04_keeps_role_violation_fallback(self):
        case = self.cases["ardi-rewrite-v3-04"]
        sent, meta = apply_model_text(_plan(case), case["recorded_model_response"])
        self.assertEqual(sent, case["rule_response"])
        self.assertEqual(meta["fallback"], "role_violation")

    def test_spoken_paraphrases_with_same_facts_are_accepted(self):
        for case in self.payload["cases"]:
            with self.subTest(case_id=case["id"]):
                sent, meta = apply_model_text(_plan(case), case["valid_paraphrase"])
                self.assertIsNone(meta["fallback"])
                self.assertEqual(sent, case["valid_paraphrase"])

    def test_v3_06_flags_added_confusion_and_self_as_voice_source(self):
        case = self.cases["ardi-rewrite-v3-06"]
        _, meta = apply_model_text(_plan(case), case["recorded_model_response"])
        issues = set(meta.get("issues") or [])
        self.assertTrue(issues.issuperset(set(case["expect_issues"])))

    def test_missing_voice_content_falls_back_to_rule_text(self):
        case = self.cases["ardi-rewrite-v3-09"]
        sent, meta = apply_model_text(_plan(case), "Saya dengar sesuatu tadi malam.")
        self.assertEqual(sent, case["rule_response"])
        self.assertEqual(meta["fallback"], "missing_fact")

    def test_belum_tahu_is_accepted_as_valid_uncertainty_phrase(self):
        plan = {
            "call_model": True,
            "routing": "profile",
            "rule_response": "Kadang saya mendengar suara seperti ada yang memanggil nama saya. Saya belum bisa memastikan siapa yang punya suara itu.",
            "facts": ["Kadang saya mendengar suara seperti ada yang memanggil nama saya. Saya belum bisa memastikan siapa yang punya suara itu."],
            "unknown": ["Identitas pemilik suara"],
            "tone": "lisan, satu atau dua kalimat",
        }
        text = "Mas, saya sering mendengar suara seperti ada yang memanggil nama saya, tapi belum tahu siapa yang punya suara itu."
        sent, meta = apply_model_text(plan, text)
        self.assertIsNone(meta["fallback"])
        self.assertEqual(sent, text)


class RewritePromptPlanTests(unittest.TestCase):
    def test_prompt_lists_unknown_facts_and_patient_state(self):
        plan = {
            "call_model": True,
            "routing": "profile_unknown",
            "intent": "Sampaikan hal tentang suara yang belum bisa kamu pastikan.",
            "facts": ["Saya belum bisa memastikan siapa yang punya suara itu."],
            "unknown": ["Identitas pemilik suara"],
            "tone": "lisan, satu atau dua kalimat",
            "patient_state": "terbuka, openness 40",
        }
        prompt = rewrite_messages(plan, "Orang yang manggil itu kenalan Bapak?")[0]["content"]
        self.assertIn("Identitas pemilik suara", prompt)
        self.assertIn("terbuka, openness 40", prompt)
        self.assertIn("Yang belum diketahui", prompt)

    def test_clarification_prompt_asks_for_simpler_words_without_examples(self):
        plan = {
            "call_model": True,
            "routing": "clarification",
            "intent": "Minta pertanyaan yang lebih sederhana.",
            "facts": ["Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?"],
            "unknown": [],
            "tone": "lisan, satu atau dua kalimat",
            "patient_state": "terbuka, openness 40",
        }
        prompt = rewrite_messages(plan, "Itu command hallucination atau cuma calling name, Pak?")[0]["content"]
        self.assertIn("lebih sederhana", prompt.casefold())
        self.assertIn("Jangan memberi contoh pertanyaan", prompt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
