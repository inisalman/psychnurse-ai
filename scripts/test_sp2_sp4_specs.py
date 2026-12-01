"""Unit tests for SP2-SP4 evidence registry, specs, and example transcript debriefs."""

from __future__ import annotations

import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.debrief_sp2_sp4 import evaluate_sp_session
from scenarios.sp_specs import load_all_sp_specs, load_sp_spec, validate_sp_spec


class Sp2Sp4SpecsTests(unittest.TestCase):
    def test_evidence_jsonl_covers_sp2_sp3_sp4_and_keeps_review_gate(self):
        path = ROOT / "data/evidence/sp2_sp4_v1/evidence.jsonl"
        self.assertTrue(path.is_file())
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertGreaterEqual(len(rows), 7)
        sps = {row["sp_id"] for row in rows}
        self.assertEqual(sps, {"SP2", "SP3", "SP4"})
        for row in rows:
            self.assertEqual(row["review_status"], "pending_human_review")
            self.assertFalse(row["approved_for_generation"])
            self.assertTrue(row["skill_id"])

    def test_all_sp1_to_sp4_specs_load_and_validate(self):
        specs = load_all_sp_specs()
        self.assertEqual(set(specs), {"SP1", "SP2", "SP3", "SP4"})
        for sp_id, spec in specs.items():
            validated = validate_sp_spec(spec)
            self.assertEqual(validated["sp_id"], sp_id)
            self.assertEqual(validated["review_status"], "approved_by_clinical_reviewer")
            self.assertTrue(validated["lecturer_review_required"])
            self.assertEqual(validated["clinical_review"]["reviewed_by"], "Ns. Salman Al Farisi, S.Kep")
            self.assertEqual(validated["clinical_review"]["decision_id"], "RD-002")

    def test_sp2_validator_rejects_unapproved_concrete_drug_name(self):
        broken = deepcopy(load_sp_spec("SP2"))
        broken["medication_program"]["medication_name"] = "Haloperidol"
        broken["medication_program"]["approved_for_runtime"] = False
        with self.assertRaises(ValueError):
            validate_sp_spec(broken)

    def test_sp4_validator_rejects_performed_activity_claim(self):
        broken = deepcopy(load_sp_spec("SP4"))
        broken["rubric"]["sp_execution"]["physical_execution"]["fixed_status"] = "met"
        with self.assertRaises(ValueError):
            validate_sp_spec(broken)

    def test_example_transcripts_match_expected_debrief_and_pass_quote_verifier(self):
        for sp_id in ("SP2", "SP3", "SP4"):
            spec = load_sp_spec(sp_id)
            for item in spec["example_transcripts"]:
                history = [
                    {"user": t["user"], "patient": t["patient"], "event": "neutral", "routing": ""}
                    for t in item["turns"]
                ]
                debrief = evaluate_sp_session(sp_id, history, spec)
                self.assertEqual(
                    debrief["practice_status"],
                    item["expected_debrief"]["practice_status"],
                    f"{sp_id}/{item['id']}",
                )
                self.assertTrue(
                    debrief["verification"]["verified"],
                    f"{sp_id}/{item['id']} verification failed: {debrief['verification']}",
                )
                if sp_id == "SP4":
                    self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")


if __name__ == "__main__":
    unittest.main(verbosity=2)
