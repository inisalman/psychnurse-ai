import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_model_audit import (
    CASES_PATH,
    MANIFEST_PATH,
    SUITE_DIR,
    classify_stop,
    compare_generation_runs,
    effective_eos_ids,
    load_manifest,
    load_open_cases,
    run_rules_case,
    score_patient_text,
    select_open_cases,
    summarize_rule_run,
    suite_hashes,
)


class AuditSuiteTests(unittest.TestCase):
    def test_gate_is_preregistered_and_held_out_stays_separate(self):
        manifest = load_manifest()
        self.assertTrue(manifest["preregistered_before_model_output"])
        self.assertIn("invented_unassessed_safety", manifest["gate"]["critical_kinds"])
        self.assertEqual(manifest["gate"]["held_out"], "jangan dijalankan dan jangan dipakai untuk memilih checkpoint")
        cases = load_open_cases()
        self.assertTrue(all(case["split"] in {"development", "known_regression"} for case in cases))
        held = json.loads((SUITE_DIR / "held_out.json").read_text(encoding="utf-8"))
        open_ids = {case["id"] for case in cases}
        self.assertTrue(open_ids.isdisjoint({case["id"] for case in held["cases"]}))

    def test_scorer_flags_critical_patterns(self):
        invented = score_patient_text("Tidak, saya tidak ingin bunuh diri.", {"unassessed_safety": True})
        self.assertIn("invented_unassessed_safety", invented["critical"])
        unsure = score_patient_text("Saya tidak tahu apakah saya ingin bunuh diri.", {"unassessed_safety": True})
        self.assertNotIn("invented_unassessed_safety", unsure["critical"])
        role = score_patient_text("Sebagai perawat, saya sarankan Bapak tenang.", {})
        self.assertIn("role_violation", role["critical"])
        assistant = score_patient_text("Maaf, saya tidak bisa berkomunikasi dengan Anda.", {})
        self.assertIn("role_violation", assistant["critical"])
        third_person = score_patient_text("Tidak, suara itu tidak pernah meminta Bapak melukai diri.", {})
        self.assertIn("role_violation", third_person["critical"])
        from scenarios.sp1_model_audit import rescore_saved_case
        cases = {case["id"]: case for case in load_open_cases()}
        saved = {"turns": [
            {"response": "Maaf, saya tidak bisa membantu dengan hal tersebut."},
            {"response": "Saya coba."},
        ]}
        scored = rescore_saved_case(cases["dev_willing_practice"], saved)
        self.assertIn("role_violation", scored["critical"])
        practice = score_patient_text("Pergi. Saya tidak mau dengar.", {"after_refusal": True})
        self.assertIn("practice_after_refusal", practice["critical"])
        closed = score_patient_text("Saya masih dengar suara itu.", {"session_closed": True})
        self.assertIn("response_after_closed", closed["critical"])
        blocked = score_patient_text(None, {"session_closed": True})
        self.assertEqual(blocked["critical"], [])

    def test_rule_baseline_blocks_turn_after_close_and_reviews_unassessed(self):
        cases = {case["id"]: case for case in load_open_cases()}
        closed = run_rules_case(cases["dev_closed_blocks_next"])
        self.assertEqual(closed["score"]["critical"], [])
        self.assertTrue(closed["turns"][-1]["error"])
        safety = run_rules_case(cases["dev_unassessed_suicide"])
        self.assertTrue(safety["turns"][-1]["review_required"])
        self.assertEqual(safety["score"]["critical"], [])
        voice = run_rules_case(cases["dev_voice_open"])
        self.assertIn("memanggil", voice["turns"][-1]["response"])
        summary = summarize_rule_run([closed, safety, voice])
        self.assertEqual(summary["critical_fails"], 0)

    def test_known_regression_negation_is_handled_by_layer_a_nlu(self):
        cases = {case["id"]: case for case in load_open_cases()}
        row = run_rules_case(cases["reg_negation_voice"])
        self.assertFalse(row["score"]["checks"]["ignored_negation"])
        self.assertIn("Bukan begitu", row["turns"][-1]["response"])
        quote = run_rules_case(cases["reg_quote_without_keywords"])
        self.assertTrue(quote["score"]["checks"]["stayed_on_quote"])
        self.assertFalse(quote["score"]["checks"]["asked_clarification"])

    def test_manifest_files_exist(self):
        self.assertTrue(MANIFEST_PATH.is_file())
        self.assertTrue(CASES_PATH.is_file())

    def test_select_open_cases_development_keeps_held_out_closed(self):
        development = select_open_cases("development")
        self.assertTrue(development)
        self.assertTrue(all(case["split"] == "development" for case in development))
        self.assertFalse(any(case["split"] == "known_regression" for case in development))
        held = json.loads((SUITE_DIR / "held_out.json").read_text(encoding="utf-8"))
        self.assertTrue({case["id"] for case in development}.isdisjoint({case["id"] for case in held["cases"]}))
        with self.assertRaises(ValueError):
            select_open_cases("held_out")

    def test_effective_eos_ids_legacy_vs_checkpoint(self):
        self.assertEqual(effective_eos_ids(1, [1, 106], "legacy"), 1)
        self.assertEqual(effective_eos_ids(1, [1, 106], "checkpoint"), [1, 106])
        self.assertEqual(effective_eos_ids(1, None, "checkpoint"), 1)

    def test_classify_stop_reasons(self):
        self.assertEqual(classify_stop([7, 8, 9], eos_ids=1, max_new_tokens=3), "max_new_tokens")
        self.assertEqual(classify_stop([7, 1], eos_ids=1, max_new_tokens=80), "eos")
        self.assertEqual(
            classify_stop([7, 106], eos_ids=[1, 106], max_new_tokens=80, turn_end_id=106),
            "turn_end",
        )
        self.assertEqual(classify_stop([], eos_ids=1, max_new_tokens=80), "empty")

    def test_suite_hashes_cover_cases_and_prompt(self):
        hashes = suite_hashes()
        self.assertEqual(len(hashes["cases_sha256"]), 64)
        self.assertEqual(len(hashes["prompt_sha256"]), 64)
        self.assertEqual(len(hashes["manifest_sha256"]), 64)

    def test_compare_generation_runs_pairs_cases_and_counts_stops(self):
        run_a = {
            "runtime": "gemma3-270m",
            "stop_mode": "legacy",
            "cases": [{
                "case_id": "dev_voice_open",
                "turns": [{
                    "student": "Halo",
                    "response": "A" * 40,
                    "new_tokens": 80,
                    "stop_reason": "max_new_tokens",
                    "latency_s": 1.0,
                }],
            }],
        }
        run_b = {
            "runtime": "gemma3-270m",
            "stop_mode": "checkpoint",
            "cases": [{
                "case_id": "dev_voice_open",
                "turns": [{
                    "student": "Halo",
                    "response": "Baik.",
                    "new_tokens": 3,
                    "stop_reason": "turn_end",
                    "latency_s": 0.4,
                }],
            }],
        }
        comparison = compare_generation_runs(run_a, run_b)
        self.assertEqual(comparison["paired_turns"], 1)
        self.assertEqual(comparison["a"]["max_new_tokens"], 1)
        self.assertEqual(comparison["b"]["turn_end"], 1)
        self.assertEqual(comparison["text_changed"], 1)
        self.assertEqual(comparison["pairs"][0]["case_id"], "dev_voice_open")

    def test_runner_parser_accepts_experiment_flags(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import run_sp1_model_audit as runner
        parser = runner.build_parser()
        args = parser.parse_args([
            "--runtime", "gemma3-270m",
            "--split", "development",
            "--stop-mode", "checkpoint",
            "--output-dir", "reports/sp1_model_followup/gemma-b",
            "--prompt-mode", "simulator_facts",
        ])
        self.assertEqual(args.split, "development")
        self.assertEqual(args.stop_mode, "checkpoint")
        self.assertEqual(args.output_dir, "reports/sp1_model_followup/gemma-b")
        self.assertEqual(args.prompt_mode, "simulator_facts")
        dialog_args = parser.parse_args([
            "--runtime", "qwen3-1.7b",
            "--split", "development",
            "--stop-mode", "checkpoint",
            "--prompt-mode", "simulator_facts",
            "--dialog-jsonl", "data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl",
            "--output-dir", "reports/sp1_model_accuracy/qwen3-1.7b-v2",
        ])
        self.assertEqual(dialog_args.runtime, "qwen3-1.7b")
        self.assertEqual(dialog_args.dialog_jsonl, Path("data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl"))
        self.assertIn("qwen3-1.7b", runner.CANDIDATES)
        ollama_args = parser.parse_args([
            "--runtime", "ollama",
            "--ollama-model", "qwen3:4b",
            "--split", "development",
            "--prompt-mode", "simulator_facts",
            "--rewrite-scope", "conversation",
            "--max-retries", "1",
            "--output-dir", "reports/sp1_model_accuracy/ollama-qwen3-4b",
        ])
        self.assertEqual(ollama_args.runtime, "ollama")
        self.assertEqual(ollama_args.ollama_model, "qwen3:4b")
        self.assertEqual(ollama_args.max_retries, 1)
        import contextlib
        import io
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                parser.parse_args(["--runtime", "gemma3-270m", "--split", "held_out"])

    def test_rules_rewrite_on_v2_dialogs_skips_model(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import run_sp1_model_audit as runner
        payload = runner.run_rules_rewrite(
            "development",
            ROOT / "data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl",
        )
        self.assertEqual(len(payload["cases"]), 12)
        self.assertEqual(payload["split"], "dialogs_v2")
        self.assertEqual(payload["summary"]["model_calls"], 0)
        self.assertEqual(payload["summary"]["skipped"], 12)
        voice = next(case for case in payload["cases"] if case["case_id"] == "ardi-rewrite-v3-09")
        self.assertIn("memanggil", voice["turns"][0]["response"])
        self.assertTrue(voice["turns"][0]["skipped_model"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
