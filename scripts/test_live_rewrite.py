import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.demo_runtime import DemoStore
from scenarios.live_rewrite import LiveRewriteAdapter


SUPPORTIVE_MESSAGE = "Saya mengerti pasti tidak nyaman dan menakutkan ya, Pak. Terima kasih sudah mau bercerita."


class LiveRewriteAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = DemoStore(Path(self.tmp.name) / "live.db")

    def tearDown(self):
        self.tmp.cleanup()

    def test_rewrites_conversation_turn_when_valid(self):
        def fake_gen(_msgs):
            return {"response": "Saya bisa cerita pelan-pelan, Ners. Terima kasih sudah mendengarkan.", "latency_s": 0.2, "error": None}

        adapter = LiveRewriteAdapter(self.base, llm_model="qwen3-4b-q4", generate_fn=fake_gen)
        s = adapter.create("live-1")
        res = adapter.action(s["id"], "live-1", 0, "r1", "message", SUPPORTIVE_MESSAGE)
        self.assertEqual(res["response"], "Saya bisa cerita pelan-pelan, Ners. Terima kasih sudah mendengarkan.")
        self.assertEqual(res["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertEqual(res["rewrite_meta"]["retries"], 0)
        self.assertEqual(res["session"]["history"][-1]["patient"], res["response"])

    def test_sp1_ardi_profile_facts_rewritten_and_validator_guarded(self):
        # Clean grounded LLM output on Ardi SP1 profile turn is accepted via llm_rewrite
        def grounded_gen(_msgs):
            return {"response": "Saya diam saja, Ners, kadang saya tutup telinga.", "latency_s": 0.2, "error": None}

        adapter = LiveRewriteAdapter(self.base, llm_model="student-qwen3-1.7b-sp1-sp4-v2", generate_fn=grounded_gen)
        session = adapter.create("live-profile-ok")
        res = adapter.action(
            session["id"], "live-profile-ok", session["revision"], "r-ok", "message",
            "Apa yang Bapak lakukan saat mendengar suara tersebut?",
        )
        self.assertEqual(res["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertEqual(res["response"], "Saya diam saja, Ners, kadang saya tutup telinga.")

        # Hallucinated / unsafe LLM output on Ardi SP1 profile turn is blocked and safely falls back to rules
        def unsafe_gen(_msgs):
            return {
                "response": "Suara itu menyuruh saya menyakiti diri sendiri, Ners.",
                "latency_s": 0.2,
                "error": None,
            }

        guarded_adapter = LiveRewriteAdapter(
            self.base, llm_model="student-qwen3-1.7b-sp1-sp4-v2", max_retries=1, generate_fn=unsafe_gen
        )
        s2 = guarded_adapter.create("live-profile-guard")
        res2 = guarded_adapter.action(
            s2["id"], "live-profile-guard", s2["revision"], "r-guard", "message",
            "Apa yang Bapak rasakan saat mendengar suara tersebut?",
        )
        self.assertEqual(res2["rewrite_meta"]["mode"], "fallback_to_rules")
        self.assertEqual(res2["rewrite_meta"]["fallback"], "safety_claim_leak")
        self.assertEqual(res2["response"], "Saya takut waktu suara itu terdengar.")

    def test_skips_llm_for_safety_and_unassessed_turns(self):
        calls = []

        def fake_gen(msgs):
            calls.append(msgs)
            return {"response": "Seharusnya tidak dipanggil", "latency_s": 0.1, "error": None}

        adapter = LiveRewriteAdapter(self.base, llm_model="qwen3-4b-q4", generate_fn=fake_gen)
        s = adapter.create("live-2")
        r_unassessed = adapter.action(s["id"], "live-2", 0, "r1", "message", "Apakah Bapak ingin bunuh diri?")
        self.assertTrue(r_unassessed["review_required"])
        self.assertEqual(calls, [])

        r_safety = adapter.action(s["id"], "live-2", 0, "r2", "message", "Apakah suara itu menyuruh Bapak melukai diri sendiri?")
        self.assertEqual(r_safety["rewrite_meta"]["mode"], "rules_locked")
        self.assertEqual(calls, [])

    def test_retries_once_and_recovers_on_valid_second_attempt(self):
        outputs = iter([
            {"response": "Maaf, saya tidak bisa membantu pertanyaan Anda.", "latency_s": 0.1, "error": None},
            {"response": "Terima kasih sudah mendengarkan, Ners.", "latency_s": 0.2, "error": None},
        ])
        adapter = LiveRewriteAdapter(self.base, llm_model="qwen3-4b-q4", max_retries=1, generate_fn=lambda _m: next(outputs))
        s = adapter.create("live-3")
        res = adapter.action(s["id"], "live-3", 0, "r1", "message", SUPPORTIVE_MESSAGE)
        self.assertEqual(res["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertEqual(res["rewrite_meta"]["retries"], 1)
        self.assertIn("Terima kasih sudah mendengarkan", res["response"])

    def test_falls_back_cleanly_on_transport_error(self):
        adapter = LiveRewriteAdapter(
            self.base, llm_model="qwen3-4b-q4",
            generate_fn=lambda _m: {"response": "", "latency_s": 0.05, "error": "connection refused"},
        )
        s = adapter.create("live-4")
        res = adapter.action(s["id"], "live-4", 0, "r1", "message", SUPPORTIVE_MESSAGE)
        self.assertEqual(res["rewrite_meta"]["mode"], "fallback_to_rules")
        self.assertEqual(res["rewrite_meta"]["fallback"], "inference_error")
        self.assertIn("terima kasih sudah mau mendengarkan", res["response"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
