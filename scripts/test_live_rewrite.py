import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.demo_runtime import DemoStore
from scenarios.live_rewrite import LiveRewriteAdapter


class LiveRewriteAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = DemoStore(Path(self.tmp.name) / "live.db")

    def tearDown(self):
        self.tmp.cleanup()

    def test_rewrites_conversation_turn_when_valid(self):
        def fake_gen(_msgs):
            return {"response": "Mas, kadang seperti ada yang memanggil nama saya.", "latency_s": 0.2, "error": None}

        adapter = LiveRewriteAdapter(self.base, llm_model="qwen3-4b-q4", generate_fn=fake_gen)
        s = adapter.create("live-1")
        res = adapter.action(s["id"], "live-1", 0, "r1", "message", "Bisa ceritakan apa yang Bapak dengar?")
        self.assertEqual(res["response"], "Mas, kadang seperti ada yang memanggil nama saya.")
        self.assertEqual(res["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertEqual(res["rewrite_meta"]["retries"], 0)
        self.assertEqual(res["session"]["history"][-1]["patient"], res["response"])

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
            {"response": "Mas, saya sering dengar suara seperti ada yang memanggil nama saya.", "latency_s": 0.2, "error": None},
        ])
        adapter = LiveRewriteAdapter(self.base, llm_model="qwen3-4b-q4", max_retries=1, generate_fn=lambda _m: next(outputs))
        s = adapter.create("live-3")
        res = adapter.action(s["id"], "live-3", 0, "r1", "message", "Apa yang Bapak dengar?")
        self.assertEqual(res["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertEqual(res["rewrite_meta"]["retries"], 1)
        self.assertIn("memanggil nama saya", res["response"])

    def test_falls_back_cleanly_on_transport_error(self):
        adapter = LiveRewriteAdapter(
            self.base, llm_model="qwen3-4b-q4",
            generate_fn=lambda _m: {"response": "", "latency_s": 0.05, "error": "connection refused"},
        )
        s = adapter.create("live-4")
        res = adapter.action(s["id"], "live-4", 0, "r1", "message", "Apa yang Bapak dengar?")
        self.assertEqual(res["rewrite_meta"]["mode"], "fallback_to_rules")
        self.assertEqual(res["rewrite_meta"]["fallback"], "inference_error")
        self.assertIn("memanggil nama saya", res["response"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
