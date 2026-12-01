import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_spec import SPEC_PATH, load_sp1_spec, validate_sp1_spec


REQUIRED_FACT_STATUSES = {"known", "unknown", "unassessed"}
REQUIRED_DIMENSIONS = {
    "isi",
    "frekuensi",
    "waktu",
    "pencetus",
    "perasaan",
    "respons",
    "upaya_menghadapi",
}
REQUIRED_TRANSCRIPT_IDS = {
    "complete_practice",
    "respected_refusal",
    "practice_not_offered",
    "closed_after_willing",
    "incorrect_attempt",
    "reexplained_second_attempt",
}


class Sp1SpecTests(unittest.TestCase):
    def setUp(self):
        self.spec = load_sp1_spec()

    def test_spec_file_exists(self):
        self.assertTrue(SPEC_PATH.is_file())

    def test_identity_and_review_gate(self):
        self.assertEqual(self.spec["sp_id"], "SP1")
        self.assertEqual(self.spec["skill_id"], "pengkajian_menghardik")
        self.assertEqual(self.spec["profile_id"], "PSY-AH-001")
        self.assertEqual(self.spec["review_status"], "approved_by_clinical_reviewer")
        self.assertTrue(self.spec["lecturer_review_required"])
        self.assertEqual(self.spec["clinical_review"]["reviewed_by"], "Ns. Salman Al Farisi, S.Kep")
        self.assertEqual(self.spec["clinical_review"]["decision_id"], "RD-002")

    def test_briefing_has_demo_content(self):
        briefing = self.spec["briefing"]
        for key in ("title", "setting", "student_role", "patient_summary", "goals", "out_of_scope"):
            self.assertIn(key, briefing)
        self.assertGreaterEqual(len(briefing["goals"]), 3)
        self.assertIn("menghardik", " ".join(briefing["goals"]).lower())

    def test_initial_state_matches_ardi_profile(self):
        initial = self.spec["initial_conditions"]["state"]
        self.assertEqual(initial["trust"], 50)
        self.assertEqual(initial["distress"], 60)
        self.assertEqual(initial["openness"], 40)
        self.assertEqual(initial["lifecycle"], "active")

    def test_facts_cover_assessment_and_safety(self):
        facts = self.spec["facts"]
        statuses = {item["id"]: item["status"] for item in facts}
        self.assertEqual(statuses["voice_content"], "known")
        self.assertEqual(statuses["voice_gender"], "unknown")
        self.assertEqual(statuses["voice_identity"], "unknown")
        self.assertEqual(statuses["suicidal_ideation"], "unassessed")
        self.assertEqual(statuses["homicidal_ideation"], "unassessed")
        self.assertEqual(statuses["medication_name"], "unassessed")
        for item in facts:
            self.assertIn(item["status"], REQUIRED_FACT_STATUSES)
            self.assertTrue(item["id"])
            self.assertTrue(item["prompt"])

    def test_assessment_dimensions_from_sp1_mapping(self):
        ids = {item["id"] for item in self.spec["assessment_dimensions"]}
        self.assertEqual(ids, REQUIRED_DIMENSIONS)
        for item in self.spec["assessment_dimensions"]:
            self.assertTrue(item["source_ids"])
            self.assertTrue(item["source_location"])
            self.assertEqual(item["lecturer_review"], "required")

    def test_closure_and_sample_debrief(self):
        closure = self.spec["closure"]
        self.assertIn("patient_requests_stop", closure["triggers"])
        self.assertIn("student_closes", closure["triggers"])
        debrief = self.spec["sample_debrief"]
        self.assertIn("next_attempt_suggestion", debrief)
        self.assertTrue(debrief["next_attempt_suggestion"]["action"])
        self.assertNotIn("—", debrief["next_attempt_suggestion"]["action"])

    def test_example_transcripts_cover_required_cases(self):
        ids = {item["id"] for item in self.spec["example_transcripts"]}
        self.assertEqual(ids, REQUIRED_TRANSCRIPT_IDS)
        for item in self.spec["example_transcripts"]:
            self.assertGreaterEqual(len(item["turns"]), 4)
            self.assertIn(item["expected_debrief"]["practice_status"], {
                "practiced",
                "declined",
                "not_offered",
                "willing_not_practiced",
                "incorrect_then_retry",
                "reexplained",
            })

    def test_validator_accepts_current_spec(self):
        validate_sp1_spec(self.spec)

    def test_validator_rejects_missing_transcript(self):
        broken = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
        broken["example_transcripts"] = broken["example_transcripts"][:1]
        with self.assertRaises(ValueError):
            validate_sp1_spec(broken)


if __name__ == "__main__":
    unittest.main(verbosity=2)
