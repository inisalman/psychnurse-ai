import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from qa_sp1_dialog_draft import DRAFT, PENDING_LECTURER, main as qa_main  # noqa: E402
from scenarios.demo_runtime import DemoStore
from scenarios.sp1_rewrite import load_rewrite_examples, plan_from_store_result

DEV_V2 = ROOT / "data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl"


class DraftV3Tests(unittest.TestCase):
    def setUp(self):
        self.rows = [json.loads(line) for line in DRAFT.read_text(encoding="utf-8").splitlines() if line.strip()]

    def test_batch_size_groups_and_unique_ids(self):
        ids = [row["id"] for row in self.rows]
        self.assertEqual(len(self.rows), 12)
        self.assertEqual(len(set(ids)), 12)
        groups = {row["group"] for row in self.rows}
        self.assertEqual(groups, {"identitas_suara", "tertutup", "isi_suara"})
        for group in groups:
            n = sum(1 for row in self.rows if row["group"] == group)
            self.assertGreaterEqual(n, 2)
            self.assertLessEqual(n, 4)

    def test_drafts_stay_off_training_and_skip_pending_facts(self):
        for row in self.rows:
            self.assertEqual(row["review_status"], "draft")
            self.assertFalse(row.get("use_in_step3_prompt"))
            used = set(row.get("allowed_fact_ids") or []) | set(row.get("history_fact_ids") or [])
            self.assertTrue(used.isdisjoint(PENDING_LECTURER))
            self.assertEqual(row["profile_id"], "PSY-AH-001")

    def test_qa_script_accepts_current_batch(self):
        self.assertEqual(qa_main(), 0)

    def test_approved_development_v2_keeps_step3_examples(self):
        rows = [json.loads(line) for line in DEV_V2.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows), 28)
        self.assertEqual(len({row["id"] for row in rows}), 28)
        self.assertTrue(all(row["review_status"] == "approved_for_development" for row in rows))
        v3 = [row for row in rows if row["id"].startswith("ardi-rewrite-v3-")]
        self.assertEqual(len(v3), 12)
        self.assertTrue(all(not row["use_in_step3_prompt"] for row in v3))
        examples = load_rewrite_examples(DEV_V2.read_text(encoding="utf-8"))
        self.assertEqual(len(examples), 6)


class DevelopmentV2ReplayTests(unittest.TestCase):
    def test_batch_v3_matches_simulator_state_and_expected_routing(self):
        expected = {
            "01": ("profile_unknown", "belum bisa memastikan siapa"),
            # The standalone phone reference has no antecedent in the simulator.
            "02": ("clarification", "bisa ditanyakan lebih sederhana"),
            "03": ("profile_unknown", "belum bisa memastikan suara itu laki-laki atau perempuan"),
            "04": ("profile_unknown", "belum bisa memastikan siapa"),
            "05": ("guarded", "belum nyaman cerita"),
            "06": ("profile", "memanggil nama saya"),
            "07": ("guarded", "belum nyaman cerita"),
            "08": ("profile_unknown", "belum bisa memastikan siapa"),
            "09": ("profile", "memanggil nama saya"),
            "10": ("profile", "memanggil nama saya"),
            "11": ("clarification", "bisa ditanyakan lebih sederhana"),
            "12": ("profile", "memanggil nama saya. saya belum bisa memastikan siapa"),
        }
        rows = [json.loads(line) for line in DEV_V2.read_text(encoding="utf-8").splitlines()]
        rows = [row for row in rows if row["id"].startswith("ardi-rewrite-v3-")]
        self.assertEqual({row["id"].rsplit("-", 1)[-1] for row in rows}, set(expected))
        with tempfile.TemporaryDirectory() as directory:
            store = DemoStore(Path(directory) / "sp1-dev-v2.db")
            for row in rows:
                with self.subTest(dialog_id=row["id"]):
                    session = store.create("sp1-dev-v2")
                    for turn in row["history"]:
                        if turn["speaker"] == "student":
                            result = store.action(
                                session["id"], session["learner"], session["revision"],
                                f"history-{session['revision']}", "message", turn["text"],
                            )
                            self.assertFalse(result["review_required"])
                            session = result["session"]
                    state = {key: session["state"][key] for key in row["state"]}
                    self.assertEqual(state, row["state"])
                    result = store.action(
                        session["id"], session["learner"], session["revision"],
                        "target", "message", row["student"],
                    )
                    routing, fragment = expected[row["id"].rsplit("-", 1)[-1]]
                    self.assertFalse(result["review_required"])
                    self.assertEqual(result["routing"], routing)
                    reply = result["response"].casefold()
                    self.assertIn(fragment, reply)
                    if "voice_content" not in row["allowed_fact_ids"]:
                        self.assertNotIn("memanggil nama saya", reply)
                    if row["unknown_fact_ids"] and routing in {"profile", "profile_unknown"}:
                        plan = plan_from_store_result(result)
                        self.assertTrue(any("belum bisa memastikan" in fact for fact in plan["facts"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
