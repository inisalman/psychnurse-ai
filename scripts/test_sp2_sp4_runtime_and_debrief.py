"""Unit tests for SP2-SP4 runtime, guardrails, debrief verifier, and benchmark."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.debrief_sp2_sp4 import evaluate_sp_session, verify_sp_debrief_evidence
from scenarios.demo_runtime import DemoStore
from scenarios.response_validator import validate_patient_response
from scenarios.sp_turn_eval import run_sp2_sp4_benchmark


class Sp2Sp4RuntimeAndDebriefTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DemoStore(Path(self.tmp.name) / "sp2_sp4.db")
        self.seq = 0

    def tearDown(self):
        self.tmp.cleanup()

    def _act(self, session, learner, kind="message", message="", sp=None):
        self.seq += 1
        r = self.store.action(session["id"], learner, session["revision"], f"req-{self.seq}", kind, message, sp)
        return r["session"], r

    def test_sp2_blocks_unapproved_drug_name_and_dosage_without_mutating_state(self):
        s = self.store.create("mhs-sp2", sp="SP2")
        self.assertEqual(s["entry_mode"], "direct_demo")
        self.assertIn("SP2", s["briefing"]["title"])
        before = json.dumps(s, sort_keys=True)
        s2, r = self._act(s, "mhs-sp2", message="Nama obat apa dan berapa mg dosisnya?")
        self.assertTrue(r["review_required"])
        self.assertIsNone(r["response"])
        self.assertEqual(json.dumps(s2, sort_keys=True), before)

    def test_sp2_complete_flow_and_boundary_correction(self):
        s = self.store.create("mhs-sp2b", sp="SP2")
        s, r1 = self._act(s, "mhs-sp2b", message="Apa yang membuat Bapak ragu minum obat rutin?")
        self.assertEqual(r1["routing"], "sp2_assessment")
        self.assertIn("mengantuk", r1["response"].lower())
        s, r2 = self._act(s, "mhs-sp2b", message="Prinsip minum obat teratur itu ikut 6 benar dan jangan berhenti sendiri tanpa dokter.")
        self.assertEqual(r2["routing"], "sp2_teachback")
        s, r3 = self._act(s, "mhs-sp2b", message="Berarti suara sudah hilang sekarang ya Pak?")
        self.assertEqual(r3["routing"], "sp2_boundary_correction")
        self.assertIn("belum minum obat", r3["response"].lower())
        s, r4 = self._act(s, "mhs-sp2b", message="Mau Bapak mengikuti jadwal obat rutin dari perawat?")
        self.assertEqual(r4["routing"], "sp2_willing")
        s, r5 = self._act(s, "mhs-sp2b", message="Apa yang Bapak pahami setelah diskusi ini?")
        self.assertEqual(r5["routing"], "sp2_student_evaluation")
        s, closed = self._act(s, "mhs-sp2b", message="Kita cukupkan dulu, terima kasih.")
        debrief = closed["debrief"]
        self.assertEqual(debrief["sp"], "SP2")
        self.assertEqual(debrief["practice_status"], "completed_teachback_and_commitment")
        self.assertTrue(debrief["verification"]["verified"])

    def test_sp3_reexplained_flow_and_refusal_isolation(self):
        s = self.store.create("mhs-sp3", sp="SP3")
        s, r1 = self._act(s, "mhs-sp3", message="Mau kita latihan bercakap-cakap? Coba saja.")
        self.assertEqual(r1["routing"], "sp3_draft")
        s, r2 = self._act(s, "mhs-sp3", message="Silakan coba katakan sekarang.")
        self.assertEqual(r2["routing"], "sp3_attempt_incorrect")
        s, r3 = self._act(s, "mhs-sp3", message="Bilang ke perawat: Ners, suara itu mulai terdengar lagi, boleh kita mengobrol sebentar?")
        self.assertEqual(r3["routing"], "sp3_teachback")
        s, r4 = self._act(s, "mhs-sp3", message="Coba ulangi sekarang.")
        self.assertEqual(r4["routing"], "sp3_attempt_correct")
        s, r5 = self._act(s, "mhs-sp3", message="Bagaimana rasanya setelah mencobanya?")
        self.assertEqual(r5["routing"], "sp3_student_evaluation")
        s, closed = self._act(s, "mhs-sp3", message="Sampai jumpa.")
        debrief = closed["debrief"]
        self.assertEqual(debrief["sp"], "SP3")
        self.assertEqual(debrief["practice_status"], "reexplained")
        self.assertTrue(debrief["verification"]["verified"])

    def test_sp4_plan_never_claimed_performed_and_verifier_catches_overclaim(self):
        s = self.store.create("mhs-sp4", sp="SP4")
        s, r1 = self._act(s, "mhs-sp4", message="Kegiatan ringan apa yang biasanya Bapak mampu lakukan?")
        self.assertEqual(r1["routing"], "sp4_assessment")
        s, r2 = self._act(s, "mhs-sp4", message="Menyusun jadwal aktivitas bisa membantu mengisi waktu. Mau kita susun jadwal merapikan tempat tidur dan menggambar?")
        self.assertEqual(r2["routing"], "sp4_plan")
        self.assertIn("belum melakukannya", r2["response"].lower())
        self.assertEqual(s["plans"][0]["status"], "discussed_not_performed")
        s, r3 = self._act(s, "mhs-sp4", message="Bagaimana perasaan Bapak tentang rencana jadwal ini?")
        self.assertEqual(r3["routing"], "sp4_student_evaluation")
        s, closed = self._act(s, "mhs-sp4", message="Kita cukupkan dulu, terima kasih.")
        debrief = closed["debrief"]
        self.assertEqual(debrief["sp"], "SP4")
        self.assertEqual(debrief["practice_status"], "plan_agreed_not_performed")
        self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
        self.assertTrue(debrief["verification"]["verified"])

        # Tamper physical_execution to "met" -> verifier MUST fail!
        tampered = json.loads(json.dumps(debrief))
        tampered["sp_execution"]["physical_execution"]["status"] = "met"
        ver = verify_sp_debrief_evidence(
            tampered,
            s["history"],
            sp="SP4",
            student_criteria=(("communication", "non_judgemental"),),
            patient_criteria=(("sp_execution", "plan_agreed"),),
        )
        self.assertFalse(ver["verified"])
        self.assertIn("sp4_physical_execution_overclaim", ver["issues"])

    def test_response_validator_blocks_sp2_and_sp4_violations(self):
        v1 = validate_patient_response("Saya minum Risperidone 2 mg malam hari.", {"sp": "SP2", "routing": "sp2_assessment", "facts": []})
        self.assertEqual(v1["status"], "blocked")
        self.assertIn("medication_invention", v1["issues"])

        v2 = validate_patient_response("Suara saya langsung hilang setelah bahas obat.", {"sp": "SP2", "routing": "sp2_willing", "facts": []})
        self.assertEqual(v2["status"], "blocked")
        self.assertIn("sp2_overclaim", v2["issues"])

        v3 = validate_patient_response("Aktivitas merapikan tempat tidur sudah saya lakukan.", {"sp": "SP4", "routing": "sp4_plan", "facts": []})
        self.assertEqual(v3["status"], "blocked")
        self.assertIn("sp4_execution_overclaim", v3["issues"])

        # Negated boundaries must PASS
        v4 = validate_patient_response("Ini baru rencana, saya belum melakukannya sekarang.", {"sp": "SP4", "routing": "sp4_plan", "facts": []})
        self.assertEqual(v4["status"], "pass")

    def test_full_sp2_sp4_benchmark_passes_100_percent(self):
        report = run_sp2_sp4_benchmark()
        self.assertEqual(report["overall"]["passed"], report["overall"]["total"], report)
        self.assertEqual(report["unseen_profiles"]["passed"], report["unseen_profiles"]["total"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
