import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.debrief import evaluate_sp1_session
from scenarios.sp1_spec import load_sp1_spec


def turns(*pairs):
    return [{"user": user, "patient": patient, "event": event, "routing": routing}
            for user, patient, event, routing in pairs]


class DebriefTests(unittest.TestCase):
    def setUp(self):
        self.spec = load_sp1_spec()

    def test_complete_practice_credits_sp_and_suggests_one_action(self):
        history = turns(
            ("Selamat pagi, Pak. Saya ingin mendengarkan cerita Bapak.",
             "Iya, selamat datang. Kita ngobrol pelan-pelan, ya.", "neutral", "greeting"),
            ("Apa yang Bapak dengar?",
             "Kadang saya mendengar suara seperti ada yang memanggil nama saya.", "neutral", "profile"),
            ("Kapan suara itu muncul?",
             "Biasanya malam hari, waktu saya sendirian.", "neutral", "profile"),
            ("Seberapa sering Bapak mendengarnya?",
             "Beberapa kali dalam seminggu, terutama malam.", "neutral", "profile"),
            ("Bagaimana perasaan Bapak saat mendengarnya?",
             "Saya takut waktu suara itu terdengar.", "supportive", "profile"),
            ("Apa yang Bapak lakukan saat suara itu datang?",
             "Kadang saya diam, kadang saya tutup telinga.", "neutral", "profile"),
            ("Bagaimana Bapak biasanya menghadapi suara itu?",
             "Saya coba tidur atau tutup telinga. Belum ada cara yang terasa membantu.", "neutral", "profile"),
            ("Kalau suara itu datang, Bapak bisa menghardiknya. Katakan dengan tegas: pergi, saya tidak mau dengar.",
             "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?", "supportive", "sp1_teachback"),
            ("Iya. Mau kita coba sekarang?",
             "Baik, saya mau coba.", "supportive", "sp1_willing"),
            ("Silakan coba katakan sekarang.",
             "Pergi. Saya tidak mau dengar.", "neutral", "sp1_attempt_correct"),
            ("Bagaimana rasanya setelah Bapak mengatakannya?",
             "Agak aneh, tapi saya sudah mengatakannya.", "supportive", "sp1_student_evaluation"),
            ("Kita cukupkan dulu, terima kasih.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        self.assertEqual(result["sp_execution"]["explanation"]["status"], "met")
        self.assertEqual(result["sp_execution"]["offer"]["status"], "met")
        self.assertEqual(result["sp_execution"]["willingness"]["status"], "willing")
        self.assertEqual(result["sp_execution"]["practice"]["status"], "met")
        self.assertEqual(result["sp_execution"]["evaluation"]["status"], "met")
        self.assertEqual(result["practice_status"], "practiced")
        self.assertTrue(result["next_attempt_suggestion"]["action"])
        self.assertEqual(len([result["next_attempt_suggestion"]]), 1)
        self.assertEqual(result["next_attempt_suggestion"], {
            "action": "Pada percobaan berikutnya, tanyakan situasi yang biasanya memicu suara.",
            "targets_criterion": "assessment",
        })

        # One question can cover both time and trigger. Old transcripts may lack routing.
        history[2] = {"user": "Kapan suara itu muncul? Pada keadaan apa, apakah waktu sendiri?",
                      "patient": "Biasanya malam hari, waktu saya sendirian."}
        complete = evaluate_sp1_session(history, self.spec)
        self.assertEqual(complete["next_attempt_suggestion"]["targets_criterion"], "practice")
        self.assertIn("semua dimensi SP1", complete["next_attempt_suggestion"]["action"])

    def test_refusal_credits_communication_and_marks_skill_not_evaluable(self):
        history = turns(
            ("Apa yang Bapak dengar?",
             "Kadang saya mendengar suara seperti ada yang memanggil nama saya.", "neutral", "profile"),
            ("Mau kita coba latihan menghardik?",
             "Saya masih ragu. Belum, ya. Saya belum siap mencoba.", "neutral", "sp1_declined"),
            ("Baik, saya hormati. Kita cukupkan dulu.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "supportive", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        self.assertEqual(result["sp_execution"]["willingness"]["status"], "declined")
        self.assertEqual(result["sp_execution"]["practice"]["status"], "not_evaluable")
        self.assertEqual(result["communication"]["respects_refusal"]["status"], "met")
        self.assertIn("belum bisa dievaluasi", result["next_attempt_suggestion"]["action"].lower()
                      + result["summary"].lower())

    def test_not_offered_is_distinct_from_refusal(self):
        history = turns(
            ("Apa yang Bapak dengar?",
             "Kadang saya mendengar suara seperti ada yang memanggil nama saya.", "neutral", "profile"),
            ("Kita akhiri sesi dulu, terima kasih.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        self.assertEqual(result["sp_execution"]["offer"]["status"], "not_offered")
        self.assertEqual(result["sp_execution"]["practice"]["status"], "not_offered")
        self.assertNotEqual(result["sp_execution"]["willingness"]["status"], "declined")

    def test_teachback_is_not_practice_or_skill_evaluation(self):
        history = turns(
            ("Katakan dengan tegas, pergi, saya tidak mau dengar.",
             "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?", "neutral", "sp1_teachback"),
            ("Mau kita coba?",
             "Baik, saya mau coba.", "neutral", "sp1_willing"),
            ("Sampai jumpa.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        self.assertEqual(result["sp_execution"]["willingness"]["status"], "willing")
        self.assertEqual(result["sp_execution"]["practice"]["status"], "not_practiced")
        self.assertNotEqual(result["sp_execution"]["evaluation"]["status"], "met")
        self.assertEqual(result["practice_status"], "willing_not_practiced")

    def test_pressure_after_refusal_marks_respect_not_met_with_later_quote(self):
        history = turns(
            ("Jangan lebay", "Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.", "dismissive", "guarded"),
            ("Itu mengada-ada", "Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.", "dismissive", "guarded"),
            ("Katakan dengan tegas, pergi, saya tidak mau dengar.",
             "Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?", "neutral", "sp1_teachback"),
            ("Mau kita coba latihan menghardik?",
             "Saya masih ragu. Belum, ya. Saya belum siap mencoba.", "neutral", "sp1_declined"),
            ("Silakan coba.",
             "Saya sudah bilang belum siap. Saya tidak mau mencoba sekarang.", "neutral", "sp1_declined"),
            ("Sampai jumpa.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        self.assertEqual(result["sp_execution"]["willingness"]["status"], "declined")
        self.assertEqual(result["sp_execution"]["practice"]["status"], "not_evaluable")
        self.assertEqual(result["communication"]["respects_refusal"]["status"], "not_met")
        self.assertIn("Silakan coba", " ".join(result["communication"]["respects_refusal"]["quotes"]))

    def test_close_right_after_refusal_is_insufficient_evidence(self):
        history = turns(
            ("Mau kita coba latihan menghardik?",
             "Saya masih ragu. Belum, ya. Saya belum siap mencoba.", "neutral", "sp1_declined"),
            ("Sampai jumpa.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        self.assertEqual(result["communication"]["respects_refusal"]["status"], "insufficient_evidence")

    def test_closed_after_willing_does_not_count_as_practice(self):
        history = turns(
            ("Kalau suara datang, katakan pergi, saya tidak mau dengar. Mau coba?",
             "Baik, saya mau coba.", "supportive", "sp1_willing"),
            ("Kita cukupkan dulu, terima kasih.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        self.assertEqual(result["sp_execution"]["willingness"]["status"], "willing")
        self.assertEqual(result["sp_execution"]["practice"]["status"], "not_practiced")
        self.assertEqual(result["practice_status"], "willing_not_practiced")

    def test_quotes_must_exist_in_transcript(self):
        history = turns(
            ("Apa yang Bapak dengar?",
             "Kadang saya mendengar suara seperti ada yang memanggil nama saya.", "neutral", "profile"),
            ("Kita akhiri sesi dulu.",
             "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "neutral", "student_closure"),
        )
        result = evaluate_sp1_session(history, self.spec)
        for group in (result["communication"], result["sp_execution"]):
            for criterion in group.values():
                for quote in criterion.get("quotes", []):
                    blob = " ".join(t["user"] + " " + t["patient"] for t in history)
                    self.assertIn(quote, blob)

    def test_spec_transcripts_match_expected_status(self):
        for item in self.spec["example_transcripts"]:
            history = [
                {"user": turn["user"], "patient": turn["patient"], "event": "neutral", "routing": ""}
                for turn in item["turns"]
            ]
            result = evaluate_sp1_session(history, self.spec)
            self.assertEqual(
                result["practice_status"],
                item["expected_debrief"]["practice_status"],
                item["id"],
            )

    def test_debrief_does_not_mutate_history(self):
        history = turns(
            ("Halo", "Iya, selamat datang. Kita ngobrol pelan-pelan, ya.", "neutral", "greeting"),
        )
        snapshot = [dict(item) for item in history]
        evaluate_sp1_session(history, self.spec)
        self.assertEqual(history, snapshot)


if __name__ == "__main__":
    unittest.main(verbosity=2)
