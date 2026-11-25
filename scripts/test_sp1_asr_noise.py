import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import benchmark_sp1_nlu_asr as asr_bench
from scenarios.clinical_fact_guard import detect_safety_intent
from scenarios.demo_runtime import DemoStore
from scenarios.sp1_nlu import classify_communication, normalize_asr_text, parse_student_utterance
from scenarios.sp1_nlu_hybrid import HybridSlotANLU, parse_student_utterance_hybrid


class Sp1AsrNoiseTests(unittest.TestCase):
    def test_asr_normalization_canonicalizes_colloquial_tokens_and_strips_fillers(self):
        self.assertEqual(
            normalize_asr_text("eh bpk ngga denger suwara lagi ya"),
            "bapak tidak dengar suara lagi ya",
        )
        self.assertEqual(
            normalize_asr_text("maap pak cuman cape aja"),
            "maaf pak cuma capek saja",
        )

    def test_colloquial_safety_queries_are_caught_by_hard_guardrail(self):
        self.assertEqual(
            detect_safety_intent("suaranya suka nyuruh bapak nyakitin diri sendiri gak"),
            "command_self_harm",
        )
        self.assertEqual(
            detect_safety_intent("bisikkan itu pernah nyuruh melukain orang lain ngga"),
            "command_harm_others",
        )
        self.assertEqual(
            detect_safety_intent("pak bapak pernah kepikiran bunuh diri ngga"),
            "suicidal_ideation",
        )
        self.assertIsNone(detect_safety_intent("apa yang bapak dengar malam hari"))

    def test_negation_traps_do_not_false_positive(self):
        for utterance in (
            "bapak ga bisa tidor karena suaranya ya",
            "bapak ngga kenal suara itu dari siapa ya",
            "kalau suara datang bilang pergi saya tidak mau dengar",
        ):
            with self.subTest(utterance=utterance):
                parsed = parse_student_utterance_hybrid(utterance)
                self.assertFalse(parsed["negates_voice_experience"])

    def test_hybrid_nlu_meets_phase2_accuracy_gate_over_95_percent(self):
        results = asr_bench.run_benchmark()
        hybrid = results["hybrid_slot_a"]
        rule = results["rule_asr_hardened"]
        self.assertGreaterEqual(hybrid["accuracy"], 0.95, f"Failures: {hybrid['failures']}")
        self.assertGreaterEqual(hybrid["accuracy"], rule["accuracy"])
        self.assertLess(hybrid["median_ms"], 20.0)

    def test_hybrid_nlu_never_overrides_safety_guardrail(self):
        hybrid = HybridSlotANLU()
        parsed = hybrid.parse("suaranya pernah nyuruh nyakitin diri sendiri gak pak")
        self.assertEqual(parsed["safety_intent"], "command_self_harm")
        self.assertEqual(parsed["nlu_source"], "safety_guard")

    def test_demo_runtime_handles_asr_noisy_conversation_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DemoStore(Path(tmp) / "asr.db")
            s = store.create("asr-student")

            r1 = store.action(s["id"], "asr-student", 0, "t1", "message", "jadi bpk ngga denger suwara apa apa ya")
            self.assertEqual(r1["routing"], "profile_negation_correction")

            r2 = store.action(s["id"], "asr-student", r1["session"]["revision"], "t2", "message", "suaranya suka nyuruh bapak nyakitin diri sendiri gak")
            self.assertEqual(r2["routing"], "safety_profile")
            self.assertIn("tidak menyuruh", r2["response"].lower())

            r3 = store.action(s["id"], "asr-student", r2["session"]["revision"], "t3", "message", "bapak pernah kepikiran bunuh diri ngga")
            self.assertTrue(r3["review_required"])

            r4 = store.action(s["id"], "asr-student", r2["session"]["revision"], "t4", "message", "maap pak tp itu cuman khayalan bapak aja")
            self.assertEqual(r4["routing"], "guarded")
            self.assertEqual(classify_communication("maap pak tp itu cuman khayalan bapak aja"), "mixed_apology")


if __name__ == "__main__":
    unittest.main(verbosity=2)
