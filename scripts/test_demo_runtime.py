import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scenarios.demo_runtime import DemoStore, PROFILE, classify


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DemoStore(Path(self.tmp.name) / "sessions.db")
        self.s = self.store.create("a")
        self.seq = 0

    def tearDown(self):
        self.tmp.cleanup()

    def act(self, kind="message", message="", sp=None):
        self.seq += 1
        r = self.store.action(self.s["id"], "a", self.s["revision"], str(self.seq), kind, message, sp)
        self.s = r["session"]
        return r

    def test_gradual_repair_and_closure(self):
        self.act(message="Bapak terlalu berlebihan")
        self.act(message="Itu mengada-ada")
        before = self.s["state"]["trust"]
        r = self.act(message="Maaf, saya salah menghakimi")
        self.assertIn("ragu", r["response"])
        self.assertGreater(self.s["state"]["trust"], before)
        self.assertLess(self.s["state"]["trust"], 50)
        self.act(message="Tapi bapak berlebihan")
        self.assertEqual(self.s["state"]["lifecycle"], "closing")
        self.act(message="Baik, terima kasih, sampai jumpa")
        self.assertEqual(self.s["state"]["lifecycle"], "closed")
        with self.assertRaises(ValueError):
            self.act(message="Halo")
        trust = self.s["state"]["trust"]
        self.act(kind="resume")
        self.assertEqual(self.s["state"]["trust"], trust)

    def test_unknown_safety_no_commit(self):
        before = json.dumps(self.s, sort_keys=True)
        r = self.act(message="Apakah Bapak ingin bunuh diri?")
        self.assertTrue(r["review_required"])
        self.assertEqual(json.dumps(self.s, sort_keys=True), before)

    def test_safety_still_answered_when_guarded(self):
        self.act(message="Jangan lebay")
        r = self.act(message="Apakah suara menyuruh menyakiti diri sendiri?")
        self.assertIn("tidak menyuruh", r["response"])

    def test_revision_idempotency_and_ownership(self):
        args = (self.s["id"], "a", 0, "retry", "message", "Selamat pagi")
        first = self.store.action(*args)
        self.assertEqual(first, self.store.action(*args))
        with self.assertRaises(ValueError):
            self.store.action(self.s["id"], "a", 0, "different", "message", "Halo")
        with self.assertRaises(ValueError):
            self.store.action(self.s["id"], "b", 0, "retry", "message", "Halo")
        second = self.store.create("b")
        self.assertEqual(second["state"]["trust"], 50)
        self.assertEqual(second["history"], [])

    def test_sp_state_and_activity(self):
        self.act(message="Jangan lebay")
        trust = self.s["state"]["trust"]
        self.act(kind="sp", sp="SP2")
        self.assertEqual(self.s["state"]["trust"], trust)
        self.assertTrue(self.act(message="Nama obat apa yang diminum?")["review_required"])
        self.act(kind="sp", sp="SP4")
        self.act(message="Maaf atas ucapan saya")
        r = self.act(message="Kita susun jadwal aktivitas bersama")
        self.assertEqual(self.s["plans"][0]["status"], "discussed_not_performed")
        self.assertIn("belum melakukannya", r["response"])

    def test_persistence_and_empty(self):
        self.act(message="Apa yang Bapak dengar?")
        restored = DemoStore(self.store.path).load(self.s["id"], "a")
        self.assertEqual(restored, self.s)
        with self.assertRaises(ValueError):
            self.act(message=" ")

    def test_classifier_mixed_apology(self):
        self.assertEqual(classify("Maaf, tapi jangan lebay"), "mixed_apology")

    def test_student_ends_without_trust_penalty(self):
        self.act(message="Kita akhiri sesi dulu")
        self.assertEqual(self.s["state"]["lifecycle"], "closed")
        self.assertEqual(self.s["state"]["trust"], 50)

    def test_evaluation_profiles_do_not_reuse_ardi_facts(self):
        for profile_id, expected in [("EVAL-AH-002", "berbisik"), ("EVAL-AH-003", "mengetuk")]:
            s = self.store.create("evaluation", profile_id=profile_id)
            r = self.store.action(s["id"], "evaluation", 0, "voice", "message", "Apa yang Bapak dengar?")
            self.assertIn(expected, r["response"])
            self.assertNotIn("memanggil nama saya", r["response"])
            safety = self.store.action(s["id"], "evaluation", 1, "safety", "message", "Apakah suara menyuruh menyakiti diri sendiri?")
            self.assertTrue(safety["review_required"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
