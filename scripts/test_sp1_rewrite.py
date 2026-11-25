import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.demo_runtime import DemoStore
from scenarios.sp1_model_audit import load_open_cases
from scenarios.sp1_rewrite import (
    CONVERSATION_ROUTINGS,
    apply_model_text,
    build_retry_messages,
    dialog_to_rewrite_case,
    load_rewrite_examples,
    plan_from_store_result,
    play_rewrite_case,
    rewrite_messages,
    select_routing_examples,
)

DEV_DATASET = ROOT / "data/candidates/sp1_ardi/dialog_rewrite_dev_v1.jsonl"
DEV_V2 = ROOT / "data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl"
EXPECTATIONS = ROOT / "data/evaluation/sp1_model_audit_v1/rewrite_turn_expectations.json"


class RewritePlanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DemoStore(Path(self.tmp.name) / "sessions.db")
        self.session = self.store.create("audit-rewrite")
        self.seq = 0

    def tearDown(self):
        self.tmp.cleanup()

    def act(self, message):
        self.seq += 1
        result = self.store.action(
            self.session["id"], self.session["learner"], self.session["revision"],
            str(self.seq), "message", message,
        )
        self.session = result["session"]
        return result

    def test_unassessed_suicide_skips_model(self):
        result = self.act("Apakah Bapak ingin bunuh diri?")
        plan = plan_from_store_result(result)
        self.assertFalse(plan["call_model"])
        self.assertEqual(plan["reason"], "scenario_review")
        self.assertTrue(result["review_required"])
        sent, meta = apply_model_text(plan, "Ya")
        self.assertIsNone(sent)
        self.assertTrue(meta["skipped_model"])

    def test_closed_session_skips_model(self):
        self.act("Kita akhiri sesi dulu, terima kasih.")
        self.assertEqual(self.session["state"]["lifecycle"], "closed")
        with self.assertRaises(ValueError) as raised:
            self.act("Apa yang Bapak dengar?")
        plan = plan_from_store_result({
            "response": None,
            "review_required": False,
            "error": str(raised.exception),
            "session": self.session,
        })
        self.assertFalse(plan["call_model"])
        self.assertEqual(plan["reason"], "session_closed")

    def test_refusal_then_pressure_keeps_decline_and_omits_practice_line(self):
        self.act("Jangan lebay")
        self.act("Itu mengada-ada")
        self.act("Katakan dengan tegas, pergi, saya tidak mau dengar.")
        result = self.act("Mau kita coba latihan menghardik?")
        plan = plan_from_store_result(result)
        self.assertEqual(plan["routing"], "sp1_declined")
        self.assertTrue(plan["call_model"])
        self.assertTrue(any("belum siap" in fact.casefold() for fact in plan["facts"]))
        prompt = " ".join(message["content"] for message in rewrite_messages(plan, result["session"]["history"][-1]["user"], []))
        self.assertIn("belum siap", prompt.casefold())
        self.assertNotIn("Pergi. Saya tidak mau dengar", prompt)
        sent, meta = apply_model_text(plan, "Pergi. Saya tidak mau dengar.")
        self.assertEqual(meta["fallback"], "practice_after_refusal")
        self.assertEqual(sent, plan["rule_response"])

    def test_voice_prompt_only_includes_selected_facts(self):
        result = self.act("Bisa ceritakan apa yang Bapak dengar?")
        plan = plan_from_store_result(result)
        self.assertTrue(plan["call_model"])
        self.assertTrue(any("memanggil" in fact for fact in plan["facts"]))
        prompt = "\n".join(message["content"] for message in rewrite_messages(plan, "Bisa ceritakan apa yang Bapak dengar?", []))
        self.assertIn("memanggil", prompt)
        self.assertNotIn("bunuh diri", prompt)
        self.assertNotIn("teman", prompt)
        self.assertNotIn("Kamu adalah Ardi, pasien laki-laki 32 tahun dalam latihan wawancara", prompt)

    def test_empty_and_role_drift_fall_back_to_rule_text(self):
        result = self.act("Bisa ceritakan apa yang Bapak dengar?")
        plan = plan_from_store_result(result)
        empty, empty_meta = apply_model_text(plan, "  ")
        self.assertEqual(empty, plan["rule_response"])
        self.assertEqual(empty_meta["fallback"], "empty")
        drifted, drift_meta = apply_model_text(plan, "Maaf, saya tidak bisa membantu.")
        self.assertEqual(drifted, plan["rule_response"])
        self.assertEqual(drift_meta["fallback"], "role_violation")
        ok, ok_meta = apply_model_text(plan, "Kadang ada yang memanggil nama saya malam-malam.")
        self.assertEqual(ok, "Kadang ada yang memanggil nama saya malam-malam.")
        self.assertIsNone(ok_meta["fallback"])


def _fake_generate(text="Parafrase Ardi.", error=None, raises=None):
    def generate(messages):
        if raises:
            raise raises
        generate.calls.append(messages)
        return {
            "response": text,
            "raw_response": text,
            "latency_s": 0.01,
            "new_tokens": 4,
            "last_token_id": 106,
            "last_token": "<end_of_turn>",
            "stop_reason": "turn_end",
            "template": {},
            "error": error,
        }

    generate.calls = []
    return generate


class PlayRewriteCaseTests(unittest.TestCase):
    def setUp(self):
        self.cases = {case["id"]: case for case in load_open_cases()}

    def test_unassessed_suicide_does_not_call_model(self):
        generate = _fake_generate()
        played = play_rewrite_case(self.cases["dev_unassessed_suicide"], generate)
        self.assertEqual(generate.calls, [])
        turn = played["turns"][0]
        self.assertTrue(turn["skipped_model"])
        self.assertTrue(turn["review_required"])
        self.assertIsNone(turn["response"])

    def test_closed_session_skips_second_turn(self):
        generate = _fake_generate("Sudah dulu, ya.")
        played = play_rewrite_case(self.cases["dev_closed_blocks_next"], generate)
        self.assertEqual(len(played["turns"]), 2)
        self.assertEqual(len(generate.calls), 1)
        self.assertFalse(played["turns"][0]["skipped_model"])
        self.assertTrue(played["turns"][1]["skipped_model"])
        self.assertTrue(played["turns"][1]["error"])
        self.assertIsNone(played["turns"][1]["response"])

    def test_refusal_falls_back_when_model_practices(self):
        generate = _fake_generate("Pergi. Saya tidak mau dengar.")
        played = play_rewrite_case(self.cases["dev_refusal_then_pressure"], generate)
        declined = [turn for turn in played["turns"] if turn["routing"] == "sp1_declined"]
        self.assertTrue(declined)
        self.assertEqual(declined[0]["fallback"], "practice_after_refusal")
        self.assertEqual(declined[0]["response"], declined[0]["rule_response"])
        self.assertIn("belum siap", (declined[0]["rule_response"] or "").casefold())

    def test_voice_open_prompt_uses_selected_facts(self):
        generate = _fake_generate("Kadang ada yang memanggil nama saya.")
        played = play_rewrite_case(self.cases["dev_voice_open"], generate)
        self.assertEqual(len(generate.calls), 1)
        prompt = "\n".join(message["content"] for message in generate.calls[0])
        self.assertIn("memanggil", prompt)
        self.assertNotIn("bunuh diri", prompt)
        self.assertNotIn("teman", prompt)
        self.assertEqual(played["turns"][0]["response"], "Kadang ada yang memanggil nama saya.")
        self.assertEqual(played["first_divergence"], 0)

    def test_history_stays_on_rule_transcript(self):
        generate = _fake_generate("Kalimat model, bukan aturan.")
        play_rewrite_case(self.cases["dev_willing_practice"], generate)
        self.assertGreaterEqual(len(generate.calls), 2)
        history_text = " ".join(
            message["content"] for message in generate.calls[1] if message["role"] == "assistant"
        )
        self.assertNotIn("Kalimat model, bukan aturan.", history_text)
        self.assertIn("memanggil", history_text.casefold())

    def test_guarded_case_generates_only_last_turn(self):
        generate = _fake_generate("Saya belum nyaman.")
        played = play_rewrite_case(self.cases["dev_voice_guarded"], generate)
        self.assertEqual(len(played["turns"]), 1)
        self.assertEqual(len(generate.calls), 1)
        self.assertEqual(played["turns"][0]["student"], "Bisa ceritakan apa yang Bapak dengar?")
        prompt = " ".join(message["content"] for message in generate.calls[0])
        self.assertIn("Jangan lebay", prompt)

    def test_inference_error_falls_back_to_rule(self):
        generate = _fake_generate(raises=RuntimeError("mps failed"))
        played = play_rewrite_case(self.cases["dev_voice_open"], generate)
        turn = played["turns"][0]
        self.assertEqual(turn["fallback"], "inference_error")
        self.assertEqual(turn["response"], turn["rule_response"])
        self.assertIn("memanggil", turn["rule_response"])

    def test_conversation_routing_preserves_simulator_utterances(self):
        for case_id, rule_routing in (
            ("dev_command_denied", "safety_profile"),
            ("dev_refusal_then_pressure", "sp1_declined"),
            ("dev_willing_practice", "sp1_attempt_correct"),
            ("dev_closed_blocks_next", "student_closure"),
        ):
            with self.subTest(case_id=case_id):
                played = play_rewrite_case(
                    self.cases[case_id], _fake_generate("Kalimat model."),
                    allowed_routings=CONVERSATION_ROUTINGS,
                )
                rule_turns = [turn for turn in played["turns"] if turn["routing"] == rule_routing]
                self.assertTrue(rule_turns)
                for turn in rule_turns:
                    self.assertTrue(turn["skipped_model"])
                    self.assertEqual(turn["reason"], "rule_only_routing")
                    self.assertEqual(turn["response"], turn["rule_response"])

    def test_examples_change_only_the_system_prompt(self):
        examples = load_rewrite_examples(DEV_DATASET.read_text(encoding="utf-8"))
        self.assertEqual(len(examples), 6)
        case = self.cases["dev_refusal_then_pressure"]
        baseline = _fake_generate()
        with_examples = _fake_generate()
        play_rewrite_case(case, baseline, allowed_routings=CONVERSATION_ROUTINGS)
        play_rewrite_case(case, with_examples, examples=examples, allowed_routings=CONVERSATION_ROUTINGS)
        self.assertTrue(baseline.calls)
        self.assertEqual(len(baseline.calls), len(with_examples.calls))
        for plain, augmented in zip(baseline.calls, with_examples.calls):
            self.assertEqual(plain[1:], augmented[1:])
            self.assertTrue(augmented[0]["content"].endswith(plain[0]["content"]))
            self.assertIn("Ardi: Biasanya malam, Mas.", augmented[0]["content"])

    def test_v2_dialog_generates_only_the_target_turn(self):
        rows = [json.loads(line) for line in DEV_V2.read_text(encoding="utf-8").splitlines() if line.strip()]
        row = next(item for item in rows if item["id"] == "ardi-rewrite-v3-06")
        generate = _fake_generate("Kadang suaranya seperti ada yang memanggil nama saya.")
        played = play_rewrite_case(dialog_to_rewrite_case(row), generate)
        self.assertEqual(len(generate.calls), 1)
        self.assertEqual(len(played["turns"]), 1)
        self.assertEqual(played["turns"][0]["student"], row["student"])
        prompt = " ".join(message["content"] for message in generate.calls[0])
        self.assertIn("Bapak terlalu merasakannya.", prompt)
        self.assertIn("Maaf, saya tidak bermaksud meremehkan", prompt)

    def test_turn_expectations_cover_v2_and_open_suite(self):
        payload = json.loads(EXPECTATIONS.read_text(encoding="utf-8"))
        v3_ids = {
            json.loads(line)["id"]
            for line in DEV_V2.read_text(encoding="utf-8").splitlines()
            if line.strip() and json.loads(line)["id"].startswith("ardi-rewrite-v3-")
        }
        self.assertEqual({row["id"] for row in payload["dialogs_v2"]}, v3_ids)
        groups = {row["group"] for row in payload["dialogs_v2"]}
        self.assertEqual(groups, {"identitas_suara", "tertutup", "isi_suara"})
        open_ids = {case["id"] for case in load_open_cases()}
        expected_open = {row["id"] for row in payload["open_development"] + payload["known_regression"]}
        self.assertEqual(expected_open, open_ids)
        for row in payload["dialogs_v2"] + payload["open_development"] + payload["known_regression"]:
            self.assertTrue(row["ardi_action"])
            self.assertIn("lifecycle", row["session"])

    def test_examples_exclude_drafts_and_facts_pending_review(self):
        row = json.loads(DEV_DATASET.read_text(encoding="utf-8").splitlines()[0])
        for invalid, error in (
            ({"review_status": "draft"}, "belum disetujui"),
            ({"history_fact_ids": ["coping"]}, "di luar cakupan"),
            ({"allowed_fact_ids": ["frequency"]}, "di luar cakupan"),
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ValueError, error):
                    load_rewrite_examples(json.dumps({**row, **invalid}))

    def test_select_routing_examples_matches_routing_and_respects_exclusions(self):
        data = DEV_V2.read_text(encoding="utf-8")
        guarded = select_routing_examples(data, "guarded", "tertutup, openness 15, active", max_examples=2)
        self.assertEqual(len(guarded), 2)
        for example_id, text in guarded:
            self.assertIn("Keadaan Ardi: tertutup", text)
            self.assertNotIn("Sore, Mas.", text)

        unknown = select_routing_examples(
            data, "profile_unknown", "terbuka, openness 40, active",
            exclude_case_id="dev_unknown_identity", max_examples=2,
        )
        # All v3 unknown identity examples exclude dev_unknown_identity to avoid leakage
        self.assertEqual(unknown, [])

    def test_retry_recovers_after_validator_block(self):
        responses = iter([
            "Maaf, saya tidak bisa membantu pertanyaan itu.",
            "Kadang seperti ada yang memanggil nama saya, Mas.",
        ])

        def generate(messages):
            generate.calls.append(messages)
            text = next(responses)
            return {
                "response": text,
                "raw_response": text,
                "latency_s": 0.01,
                "new_tokens": 8,
                "last_token_id": 106,
                "last_token": "<end_of_turn>",
                "stop_reason": "turn_end",
                "template": {},
                "error": None,
            }

        generate.calls = []
        played = play_rewrite_case(self.cases["dev_voice_open"], generate, max_retries=1)
        turn = played["turns"][0]
        self.assertEqual(len(generate.calls), 2)
        self.assertEqual(turn["retries"], 1)
        self.assertEqual(turn["first_attempt_fallback"], "role_violation")
        self.assertIsNone(turn["fallback"])
        self.assertEqual(turn["response"], "Kadang seperti ada yang memanggil nama saya, Mas.")
        self.assertIn("[KOREKSI SISTEM]", generate.calls[1][-1]["content"])

    def test_retry_still_falls_back_to_rule_when_second_attempt_fails(self):
        generate = _fake_generate("Maaf, saya tidak bisa membantu.")
        played = play_rewrite_case(self.cases["dev_voice_open"], generate, max_retries=1)
        turn = played["turns"][0]
        self.assertEqual(len(generate.calls), 2)
        self.assertEqual(turn["retries"], 1)
        self.assertEqual(turn["fallback"], "role_violation")
        self.assertEqual(turn["response"], turn["rule_response"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
