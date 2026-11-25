import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.demo_runtime import DemoStore
from scenarios.sp1_nlu import classify_communication, parse_student_utterance


class Sp1NluTests(unittest.TestCase):
    def test_negation_of_voice_experience_is_detected(self):
        for utterance in (
            "Jadi Bapak tidak mendengar suara apa pun?",
            "Berarti Bapak nggak dengar suara lagi, ya?",
            "Bapak tidak pernah mendengar bisikan?",
        ):
            with self.subTest(utterance=utterance):
                parsed = parse_student_utterance(utterance)
                self.assertTrue(parsed["negates_voice_experience"])
                self.assertFalse(parsed["quoted_voice_content"])

    def test_sp1_menghardik_phrase_is_not_misclassified_as_voice_negation(self):
        parsed = parse_student_utterance(
            "Kalau suara itu datang, katakan dengan tegas: pergi, saya tidak mau dengar."
        )
        self.assertFalse(parsed["negates_voice_experience"])

    def test_quote_confirmation_without_suara_keyword_is_detected(self):
        for utterance in (
            'Bapak bilang "ada yang memanggil nama saya", begitu?',
            "Bapak bilang ada yang memanggil nama saya, begitu?",
            "Tadi Bapak sebut ada yang manggil nama Bapak, ya?",
        ):
            with self.subTest(utterance=utterance):
                parsed = parse_student_utterance(utterance)
                self.assertTrue(parsed["quoted_voice_content"])
                self.assertFalse(parsed["negates_voice_experience"])

    def test_colloquial_paraphrases_map_to_assessment_intents(self):
        self.assertEqual(parse_student_utterance("Bisikannya ngomong apa, Pak?")["paraphrase_intent"], "voice_content")
        self.assertEqual(parse_student_utterance("Datangnya kapan biasanya?")["paraphrase_intent"], "trigger")
        self.assertEqual(parse_student_utterance("Pas muncul, bikin Bapak cemas nggak?")["paraphrase_intent"], "emotion")
        self.assertEqual(parse_student_utterance("Istirahatnya terganggu nggak, Pak?")["paraphrase_intent"], "sleep")

    def test_communication_classifier_handles_subtle_dismissive_and_supportive(self):
        self.assertEqual(classify_communication("Itu cuma perasaan Bapak saja"), "dismissive")
        self.assertEqual(classify_communication("Maaf, tapi itu cuma halusinasi"), "mixed_apology")
        self.assertEqual(classify_communication("Maaf, saya tidak bermaksud meremehkan."), "apology")
        self.assertEqual(classify_communication("Saya tidak memaksa, kita pelan-pelan saja."), "supportive")

    def test_demo_runtime_corrects_negation_and_confirms_quote(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DemoStore(Path(tmp) / "nlu.db")
            s1 = store.create("nlu-neg")
            res1 = store.action(s1["id"], "nlu-neg", 0, "r1", "message", "Jadi Bapak tidak mendengar suara apa pun?")
            self.assertEqual(res1["routing"], "profile_negation_correction")
            self.assertIn("Bukan begitu", res1["response"])
            self.assertIn("terdengar", res1["response"])

            s2 = store.create("nlu-quote")
            res2 = store.action(s2["id"], "nlu-quote", 0, "r2", "message", "Bapak bilang ada yang memanggil nama saya, begitu?")
            self.assertEqual(res2["routing"], "profile_quote_confirmation")
            self.assertIn("Iya", res2["response"])
            self.assertIn("memanggil nama", res2["response"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
