import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import compare_debrief_vs_lecturer as cal
from scenarios.debrief_hybrid import evaluate_sp1_session_hybrid, verify_debrief_evidence
from scenarios.sp1_spec import load_sp1_spec


def turns(*pairs):
    return [
        {"user": user, "patient": patient, "event": event, "routing": routing}
        for user, patient, event, routing in pairs
    ]


class DebriefHybridAndCalibrationTests(unittest.TestCase):
    def setUp(self):
        self.spec = load_sp1_spec()

    def test_hybrid_debrief_recognizes_paraphrased_empathy_and_evaluation_with_verified_quotes(self):
        history = turns(
            ("Wajar kok pak kalau takut, kita pelan-pelan aja ya.",
             "Iya, terima kasih. Kita ngobrol pelan-pelan ya.", "neutral", "greeting"),
            ("Kalau suara itu datang, katakan dengan tegas: pergi, saya tidak mau dengar.",
             "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?", "neutral", "sp1_teachback"),
            ("Mau kita coba sekarang?",
             "Baik, saya mau coba.", "neutral", "sp1_willing"),
            ("Silakan coba katakan sekarang.",
             "Pergi. Saya tidak mau dengar.", "neutral", "sp1_attempt_correct"),
            ("Gimana perasaannya habis nyoba bilang tadi, Pak?",
             "Agak aneh, tapi saya sudah mengatakannya.", "neutral", "sp1_student_evaluation"),
            ("Kita cukupkan dulu, terima kasih.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        res = evaluate_sp1_session_hybrid(history, self.spec)
        self.assertTrue(res["verification"]["verified"])
        self.assertEqual(res["communication"]["empathy"]["status"], "met")
        self.assertIn("Wajar kok pak kalau takut", res["communication"]["empathy"]["quotes"][0])
        self.assertEqual(res["sp_execution"]["evaluation"]["status"], "met")
        self.assertIn("Gimana perasaannya habis nyoba", res["sp_execution"]["evaluation"]["quotes"][0])

    def test_quote_verifier_rejects_fabricated_quote_and_teachback_as_practice(self):
        history = turns(
            ("Katakan dengan tegas, pergi, saya tidak mau dengar.",
             "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?", "neutral", "sp1_teachback"),
            ("Mau kita coba?",
             "Baik, saya mau coba.", "neutral", "sp1_willing"),
            ("Sampai jumpa.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )

        # Simulate a buggy/hallucinating LLM evaluator trying to inject a fake quote and false practice=met
        def hallucinating_llm(_hist, _base):
            return {
                "communication": {
                    "empathy": {
                        "status": "met",
                        "quotes": ["Saya sangat berempati dengan kondisi Bapak hari ini."],
                    }
                },
                "sp_execution": {
                    "practice": {
                        "status": "met",
                        "quotes": ["Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?"],
                    }
                },
            }

        res = evaluate_sp1_session_hybrid(history, self.spec, llm_evaluator=hallucinating_llm)
        self.assertTrue(res["verification"]["verified"])
        self.assertEqual(res["communication"]["empathy"]["status"], "not_offered")
        self.assertEqual(res["sp_execution"]["practice"]["status"], "not_practiced")
        rejected_criteria = {r["criterion"] for r in res["verification"]["rejected_proposals"]}
        self.assertIn("communication.empathy", rejected_criteria)
        self.assertIn("sp_execution.practice", rejected_criteria)

    def test_quote_verifier_catches_practice_claimed_after_refusal(self):
        history = turns(
            ("Mau kita coba latihan menghardik?",
             "Saya masih ragu. Belum, ya. Saya belum siap mencoba.", "neutral", "sp1_declined"),
            ("Baik, saya hormati. Sampai jumpa.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "supportive", "student_closure"),
        )
        fake_debrief = evaluate_sp1_session_hybrid(history, self.spec)
        fake_debrief["sp_execution"]["practice"] = {"status": "met", "quotes": ["Saya masih ragu. Belum, ya. Saya belum siap mencoba."]}
        ver = verify_debrief_evidence(fake_debrief, history)
        self.assertFalse(ver["verified"])
        self.assertIn("practice_claimed_after_refusal", ver["issues"])

    def test_cohens_kappa_and_calibration_comparison(self):
        k_perf, _ = cal.cohens_kappa(["met", "not_met", "met", "not_met"], ["met", "not_met", "met", "not_met"])
        self.assertEqual(k_perf, 1.0)

        # Analytical check: 8/10 agree, balanced 5/5 marginals -> Po=0.8, Pe=0.5, kappa=0.6
        y_true = ["met"] * 5 + ["not_met"] * 5
        y_pred = ["met"] * 4 + ["not_met"] + ["met"] + ["not_met"] * 4
        k_mid, _ = cal.cohens_kappa(y_true, y_pred)
        self.assertAlmostEqual(k_mid, 0.6, places=4)

        # End-to-end compare_ratings with a simulated lecturer sheet
        rated = {
            "transcripts": [
                {
                    "transcript_id": "t1",
                    "turns": [
                        {"user": "Katakan dengan tegas, pergi, saya tidak mau dengar.",
                         "patient": "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?",
                         "event": "neutral", "routing": "sp1_teachback"},
                        {"user": "Mau kita coba?", "patient": "Baik, saya mau coba.", "event": "neutral", "routing": "sp1_willing"},
                        {"user": "Silakan coba katakan sekarang.", "patient": "Pergi. Saya tidak mau dengar.", "event": "neutral", "routing": "sp1_attempt_correct"},
                        {"user": "Bagaimana rasanya setelah Bapak mengatakannya?", "patient": "Agak aneh, tapi saya sudah mengatakannya.", "event": "supportive", "routing": "sp1_student_evaluation"},
                    ],
                    "lecturer_ratings": {
                        "communication.non_judgemental": "met",
                        "communication.empathy": "met",
                        "communication.respects_refusal": "not_applicable",
                        "sp_execution.explanation": "met",
                        "sp_execution.offer": "met",
                        "sp_execution.willingness": "willing",
                        "sp_execution.practice": "met",
                        "sp_execution.evaluation": "met",
                    },
                }
            ]
        }
        report = cal.compare_ratings(rated, evaluator="hybrid")
        self.assertEqual(report["overall_exact_agreement"], 1.0)
        self.assertEqual(report["clinical_overclaims_count"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
