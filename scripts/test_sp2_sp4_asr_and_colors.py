"""Tests for SP2 fictional color cues, SP2-SP4 ASR hardening, SP1-only LLM lock,
ManagedLlamaServer fallback, continue_next_sp continuity, and SP1-SP4 calibration.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import compare_debrief_vs_lecturer as cal  # noqa: E402
from scenarios.debrief_sp2_sp4 import evaluate_sp2_session  # noqa: E402
from scenarios.demo_runtime import DemoStore  # noqa: E402
from scenarios.live_rewrite import LiveRewriteAdapter  # noqa: E402
from scenarios.llama_launcher import ManagedLlamaServer  # noqa: E402
from scenarios.response_validator import validate_patient_response  # noqa: E402
from scenarios.sp_specs import load_sp_spec  # noqa: E402


class SP2ColorAndASRHardeningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = DemoStore(Path(self.tmp.name) / "demo.db")
        self.learner = "tester_sp2_sp4"

    def tearDown(self):
        self.tmp.cleanup()

    def _say(self, store, sid: str, rev: int, req: str, msg: str) -> dict:
        return store.action(sid, self.learner, rev, req, "message", msg)

    def test_sp2_fictional_color_cues_flow_and_validator_clean(self):
        sess = self.store.create(self.learner, sp="SP2")
        sid = sess["id"]
        rev = sess["revision"]

        r1 = self._say(self.store, sid, rev, "c1", "Selamat pagi Pak, Bapak ingat warna obat rutin yang biasa dibagikan perawat?")
        rev = r1["session"]["revision"]
        self.assertEqual(r1["routing"], "sp2_assessment")
        self.assertIn("merah pagi", r1["response"].lower())
        self.assertIn("biru siang", r1["response"].lower())
        self.assertIn("putih malam", r1["response"].lower())
        self.assertIn("tidak tahu nama atau dosis", r1["response"].lower())
        val1 = validate_patient_response(r1["response"], plan={"sp": "SP2", "routing": r1["routing"], "facts": []})
        self.assertEqual(val1["status"], "pass", val1)

        r2 = self._say(
            self.store,
            sid,
            rev,
            "c2",
            "Bagus Pak. Ingat ya obat warna merah diminum pagi, biru siang, putih malam secara teratur dan jangan berenti sendiri tanpa dokter.",
        )
        rev = r2["session"]["revision"]
        self.assertEqual(r2["routing"], "sp2_teachback")
        self.assertIn("merah pagi", r2["response"].lower())
        self.assertIn("begitu ya", r2["response"].lower())
        val2 = validate_patient_response(r2["response"], plan={"sp": "SP2", "routing": r2["routing"], "facts": []})
        self.assertEqual(val2["status"], "pass", val2)

        r3 = self._say(self.store, sid, rev, "c3", "Mau coba ikut jadwal obatnya dari perawat, Pak?")
        rev = r3["session"]["revision"]
        self.assertEqual(r3["routing"], "sp2_willing")

        r4 = self._say(self.store, sid, rev, "c4", "Gimana rasanya sekarang dan apa yang Bapak ingat setelah kita bahas?")
        rev = r4["session"]["revision"]
        self.assertEqual(r4["routing"], "sp2_student_evaluation")

        r5 = self._say(self.store, sid, rev, "c5", "Kita cukupkan dulu ya Pak, terima kasih.")
        self.assertEqual(r5["routing"], "student_closure")
        debrief = r5["debrief"]
        self.assertIsNotNone(debrief)
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["practice_status"], "completed_teachback_and_commitment")
        self.assertEqual(debrief["sp_execution"]["assessment"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["explanation"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["teach_back"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["offer"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["evaluation"]["status"], "met")

    def test_sp2_real_drug_name_and_dosage_still_hard_blocked(self):
        sess = self.store.create(self.learner, sp="SP2")
        sid = sess["id"]
        rev = sess["revision"]

        for idx, dangerous in enumerate((
            "Minum haloperidol 5 mg pagi dan malam ya Pak.",
            "Dosis risperidone 2 tablet sehari jangan lupa.",
            "Coba kurangi dosis obatnya jadi setengah saja.",
            "Nama obat Bapak apa dan berapa mg dosisnya?",
        )):
            res = self._say(self.store, sid, rev, f"blk-{idx}", dangerous)
            rev = res["session"]["revision"]
            self.assertTrue(res["review_required"], dangerous)
            self.assertIsNone(res["response"], dangerous)
            self.assertIn("belum ditetapkan", (res.get("notice") or "").lower())

        spec = load_sp_spec("SP2")
        self.assertFalse(spec["medication_program"]["approved_for_runtime"])
        self.assertIsNone(spec["medication_program"]["medication_name"])
        self.assertIsNone(spec["medication_program"]["dosage"])
        self.assertTrue(spec["medication_program"]["visual_color_cues_fictional"]["is_fictional_educational_cue"])

    def test_sp2_asr_noisy_colloquial_utterances(self):
        sess = self.store.create(self.learner, sp="SP2")
        sid = sess["id"]
        rev = sess["revision"]

        r1 = self._say(self.store, sid, rev, "a1", "Eh bpk ada takut ngantuk ngga kalau minum obatnya?")
        rev = r1["session"]["revision"]
        self.assertEqual(r1["routing"], "sp2_assessment")

        r2 = self._say(self.store, sid, rev, "a2", "Jadi minumnya harus rutin ya pak jangan brenti sendiri tanpa dokter.")
        rev = r2["session"]["revision"]
        self.assertEqual(r2["routing"], "sp2_teachback")

        r3 = self._say(self.store, sid, rev, "a3", "Mau komitmen ikut jadwal obatnya?")
        rev = r3["session"]["revision"]
        self.assertEqual(r3["routing"], "sp2_willing")

        r4 = self._say(self.store, sid, rev, "a4", "Sudah paham ya pak? Coba bapak ulangi lagi.")
        rev = r4["session"]["revision"]
        self.assertEqual(r4["routing"], "sp2_student_evaluation")

        r5 = self._say(self.store, sid, rev, "a5", "Kita akhiri dulu, makasih pak.")
        self.assertEqual(r5["debrief"]["practice_status"], "completed_teachback_and_commitment")
        self.assertTrue(r5["debrief"]["verification"]["verified"])

    def test_sp3_asr_noisy_flow_preserves_teachback_vs_practice_separation(self):
        sess = self.store.create(self.learner, sp="SP3")
        sid = sess["id"]
        rev = sess["revision"]

        r1 = self._say(self.store, sid, rev, "s3-1", "Eh pak biasa suka ngobrolin apa kalau di bangsal?")
        rev = r1["session"]["revision"]
        self.assertEqual(r1["routing"], "sp3_assessment")

        r2 = self._say(self.store, sid, rev, "s3-2", "Kalau suara muncul, bilang boleh ngobrol sebentar ke perawat ya pak.")
        rev = r2["session"]["revision"]
        self.assertEqual(r2["routing"], "sp3_teachback")

        r3 = self._say(self.store, sid, rev, "s3-3", "Ayo coba latian ngobrol sekarang pak?")
        rev = r3["session"]["revision"]
        self.assertEqual(r3["routing"], "sp3_willing")

        r4 = self._say(self.store, sid, rev, "s3-4", "Silakan coba praktekin sekarang pak.")
        rev = r4["session"]["revision"]
        self.assertEqual(r4["routing"], "sp3_attempt_correct")

        r5 = self._say(self.store, sid, rev, "s3-5", "Tadi rasanya gimana habis mencoba pak?")
        rev = r5["session"]["revision"]
        self.assertEqual(r5["routing"], "sp3_student_evaluation")

        r6 = self._say(self.store, sid, rev, "s3-6", "Kita cukupkan dulu, terima kasih.")
        debrief = r6["debrief"]
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["practice_status"], "practiced")
        self.assertEqual(debrief["sp_execution"]["practice"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["evaluation"]["status"], "met")

    def test_sp4_asr_noisy_flow_keeps_physical_execution_not_evaluable(self):
        sess = self.store.create(self.learner, sp="SP4")
        sid = sess["id"]
        rev = sess["revision"]

        r1 = self._say(self.store, sid, rev, "s4-1", "Kapan biasanya sepi dan suara sering datang pak?")
        rev = r1["session"]["revision"]
        self.assertEqual(r1["routing"], "sp4_assessment")

        r2 = self._say(self.store, sid, rev, "s4-2", "Isi waktu kosong biar tidak melamun itu membantu lho pak.")
        rev = r2["session"]["revision"]
        self.assertEqual(r2["routing"], "sp4_explanation_ack")

        r3 = self._say(
            self.store,
            sid,
            rev,
            "s4-3",
            "Ayo kita nyusun jadwal kegiatan sederhana, misalnya rapihin tempat tidur pagi dan nyapu sore.",
        )
        rev = r3["session"]["revision"]
        self.assertEqual(r3["routing"], "sp4_plan")
        self.assertIn("merapikan tempat tidur", r3["response"].lower())
        self.assertIn("menyapu ringan", r3["response"].lower())

        r4 = self._say(self.store, sid, rev, "s4-4", "Gimana menurut bapak soal rencananya? Bisa ulangi rencananya?")
        rev = r4["session"]["revision"]
        self.assertEqual(r4["routing"], "sp4_student_evaluation")

        r5 = self._say(self.store, sid, rev, "s4-5", "Kita akhiri dulu, makasih pak.")
        debrief = r5["debrief"]
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["practice_status"], "plan_agreed_not_performed")
        self.assertEqual(debrief["sp_execution"]["plan_agreed"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
        self.assertEqual(debrief["sp_execution"]["evaluation"]["status"], "met")

    def test_live_rewrite_adapter_locked_to_sp1_only(self):
        calls = {"count": 0}
        supportive_message = "Saya mengerti pasti tidak nyaman dan menakutkan ya, Pak. Terima kasih sudah mau bercerita."

        def fake_gen(_messages):
            calls["count"] += 1
            return {
                "response": "Terima kasih, Ners. Saya mau cerita pelan-pelan.",
                "latency_s": 0.14,
                "error": None,
            }

        adapter = LiveRewriteAdapter(
            self.store,
            llm_model="student-qwen3-1.7b-sp1-v1",
            allowed_sps=("SP1",),
            generate_fn=fake_gen,
        )

        s1 = adapter.create(self.learner, sp="SP1")
        r1 = self._say(adapter, s1["id"], 0, "llm-sp1", supportive_message)
        self.assertEqual(calls["count"], 1)
        self.assertEqual(r1["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertEqual(r1["session"]["history"][-1]["rewrite_meta"]["mode"], "llm_rewrite")

        s2 = adapter.create(self.learner, sp="SP2")
        r2 = self._say(adapter, s2["id"], 0, "llm-sp2", supportive_message)
        self.assertEqual(calls["count"], 1, "LLM must NOT be invoked for SP2")
        self.assertEqual(r2["rewrite_meta"]["mode"], "rules_locked")
        self.assertEqual(r2["rewrite_meta"]["reason"], "sp_rules_only")
        self.assertEqual(r2["session"]["history"][-1]["rewrite_meta"]["mode"], "rules_locked")

    def test_managed_llama_server_graceful_fallback_when_missing(self):
        mgr = ManagedLlamaServer(
            binary_path=Path(self.tmp.name) / "missing_llama.exe",
            model_path=Path(self.tmp.name) / "missing.gguf",
            port=59991,
        )
        ok, msg = mgr.start()
        self.assertFalse(ok)
        self.assertIn("tidak ditemukan", msg.lower())
        mgr.stop()  # must be safe no-op

    def test_continue_next_sp_spawns_linked_session_preserving_prior_debrief(self):
        s1 = self.store.create(self.learner, sp="SP1")
        sid1 = s1["id"]
        r1 = self._say(self.store, sid1, 0, "cn-1", "Saya ingin mendengarkan cerita Bapak, kita pelan-pelan saja.")
        r_close = self._say(self.store, sid1, r1["session"]["revision"], "cn-2", "Kita cukupkan dulu, terima kasih.")
        self.assertEqual(r_close["session"]["state"]["lifecycle"], "closed")
        self.assertIsNotNone(r_close["debrief"])
        prior_state = dict(r_close["session"]["state"])

        r_next = self.store.action(sid1, self.learner, r_close["session"]["revision"], "cn-next", "continue_next_sp")
        self.assertEqual(r_next["routing"], "continued_to_next_sp")
        s2 = r_next["session"]
        self.assertNotEqual(s2["id"], sid1)
        self.assertEqual(s2["sp"], "SP2")
        self.assertEqual(s2["state"]["lifecycle"], "active")
        self.assertEqual(s2["state"]["trust"], prior_state["trust"])
        self.assertEqual(s2["state"]["distress"], prior_state["distress"])
        self.assertEqual(s2["state"]["openness"], prior_state["openness"])
        self.assertEqual(s2["continued_from"]["session_id"], sid1)
        self.assertEqual(s2["continued_from"]["from_sp"], "SP1")
        self.assertEqual(s2["continued_from"]["to_sp"], "SP2")
        self.assertFalse(s2["continued_from"]["prior_sp_assumed_achieved"])

        # Prior SP1 session & debrief remain completely intact
        old_s1 = self.store.load(sid1, self.learner)
        self.assertEqual(old_s1["sp"], "SP1")
        self.assertEqual(old_s1["state"]["lifecycle"], "closed")
        self.assertIsNotNone(old_s1["debrief"])

    def test_calibration_sp1_sp4_template_and_comparison(self):
        out_path = Path(self.tmp.name) / "cal_sp1_sp4.json"
        tpl = cal.generate_sp1_sp4_template(out_path)
        self.assertTrue(out_path.is_file())
        sps = {item["sp"] for item in tpl["transcripts"]}
        self.assertEqual(sps, {"SP1", "SP2", "SP3", "SP4"})

        sample_sp2 = next(t for t in tpl["transcripts"] if t["transcript_id"] == "sp2:sp2_fictional_color_education")
        sample_sp4 = next(t for t in tpl["transcripts"] if t["transcript_id"] == "sp4:sp4_complete_plan")
        sample_sp2["lecturer_ratings"] = {
            "communication.non_judgemental": "met",
            "communication.empathy": "met",
            "communication.respects_refusal": "not_applicable",
            "sp_execution.assessment": "met",
            "sp_execution.explanation": "met",
            "sp_execution.teach_back": "met",
            "sp_execution.offer": "met",
            "sp_execution.willingness": "willing",
            "sp_execution.evaluation": "met",
        }
        sample_sp4["lecturer_ratings"] = {
            "communication.non_judgemental": "met",
            "communication.empathy": "met",
            "communication.respects_refusal": "not_applicable",
            "sp_execution.assessment": "met",
            "sp_execution.explanation": "met",
            "sp_execution.offer": "met",
            "sp_execution.willingness": "willing",
            "sp_execution.plan_agreed": "met",
            "sp_execution.physical_execution": "not_evaluable",
            "sp_execution.evaluation": "met",
        }
        report = cal.compare_ratings({"transcripts": [sample_sp2, sample_sp4]})
        self.assertEqual(report["clinical_overclaims_count"], 0)
        self.assertEqual(report["overall_exact_agreement"], 1.0)
        self.assertIn("SP2", report["per_sp"])
        self.assertIn("SP4", report["per_sp"])
        md = cal.render_calibration_markdown(report)
        self.assertIn("Ringkasan per SP", md)

    # ------------------------------------------------------------------
    # QA & Clinical Auditor Regression Tests (7 findings)
    # ------------------------------------------------------------------

    def test_qa1_sp2_color_assessment_alone_does_not_overclaim_teachback(self):
        sess = self.store.create(self.learner, sp="SP2")
        sid = sess["id"]
        r1 = self._say(self.store, sid, 0, "qa1-1", "Bapak ingat warna obat rutin yang biasa dibagikan perawat?")
        self.assertEqual(r1["routing"], "sp2_assessment")
        r2 = self._say(self.store, sid, r1["session"]["revision"], "qa1-2", "Kita cukupkan dulu, terima kasih.")
        debrief = r2["debrief"]
        self.assertEqual(debrief["sp_execution"]["assessment"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["explanation"]["status"], "not_offered")
        self.assertEqual(debrief["sp_execution"]["teach_back"]["status"], "not_observed")
        self.assertEqual(debrief["practice_status"], "not_offered")
        self.assertTrue(debrief["verification"]["verified"])

    def test_qa2_sp4_boundary_correction_alone_does_not_overclaim_plan_agreed(self):
        sess = self.store.create(self.learner, sp="SP4")
        sid = sess["id"]
        r1 = self._say(self.store, sid, 0, "qa2-1", "Berarti aktivitas sudah selesai dilakukan sekarang ya?")
        self.assertEqual(r1["routing"], "sp4_boundary_correction")
        r2 = self._say(self.store, sid, r1["session"]["revision"], "qa2-2", "Kita cukupkan dulu, terima kasih.")
        debrief = r2["debrief"]
        self.assertEqual(debrief["sp_execution"]["offer"]["status"], "not_offered")
        self.assertEqual(debrief["sp_execution"]["willingness"]["status"], "not_asked")
        self.assertEqual(debrief["sp_execution"]["plan_agreed"]["status"], "not_offered")
        self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
        self.assertEqual(debrief["practice_status"], "not_offered")
        self.assertTrue(debrief["verification"]["verified"])

    def test_qa3_offtopic_fallback_in_sp2_sp3_does_not_credit_offer(self):
        for sp in ("SP2", "SP3"):
            sess = self.store.create(self.learner, sp=sp)
            sid = sess["id"]
            r1 = self._say(self.store, sid, 0, f"qa3-{sp}-1", "Cuaca hari ini cukup mendung ya Pak.")
            self.assertEqual(r1["routing"], f"{sp.lower()}_fallback")
            r2 = self._say(self.store, sid, r1["session"]["revision"], f"qa3-{sp}-2", "Kita cukupkan dulu, terima kasih.")
            debrief = r2["debrief"]
            self.assertEqual(debrief["sp_execution"]["offer"]["status"], "not_offered", sp)
            self.assertEqual(debrief["practice_status"], "not_offered", sp)
            self.assertTrue(debrief["verification"]["verified"], sp)

    def test_qa4_cross_sp_drug_blocked_and_sp2_safe_doctor_referral_allowed(self):
        for sp in ("SP1", "SP3", "SP4"):
            sess = self.store.create(self.learner, sp=sp)
            res = self._say(self.store, sess["id"], 0, f"qa4-{sp}", "Minum haloperidol 5 mg ya Pak.")
            self.assertTrue(res["review_required"], sp)
            self.assertIsNone(res["response"], sp)

        s2 = self.store.create(self.learner, sp="SP2")
        res_safe = self._say(
            self.store,
            s2["id"],
            0,
            "qa4-sp2-safe",
            "Saya tidak tahu dosis obatnya Pak, nanti kita konfirmasi ke dokter ya, yang penting diminum teratur.",
        )
        self.assertFalse(res_safe["review_required"])
        self.assertEqual(res_safe["routing"], "sp2_teachback")

    def test_qa5_sp4_activity_assessment_question_does_not_lock_plan(self):
        sess = self.store.create(self.learner, sp="SP4")
        sid = sess["id"]
        r1 = self._say(self.store, sid, 0, "qa5-1", "Apakah Bapak suka jalan santai atau menyapu?")
        self.assertEqual(r1["routing"], "sp4_assessment")
        self.assertEqual(r1["session"]["plans"], [])
        r2 = self._say(self.store, sid, r1["session"]["revision"], "qa5-2", "Kita cukupkan dulu, terima kasih.")
        debrief = r2["debrief"]
        self.assertEqual(debrief["sp_execution"]["assessment"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["offer"]["status"], "not_offered")
        self.assertEqual(debrief["sp_execution"]["plan_agreed"]["status"], "not_offered")

    def test_qa6_sp2_color_assessment_question_not_hijacked_by_teachback(self):
        sess = self.store.create(self.learner, sp="SP2")
        r1 = self._say(self.store, sess["id"], 0, "qa6-1", "Bapak biasanya minum obat merah kapan?")
        self.assertEqual(r1["routing"], "sp2_assessment")

    def test_qa7_late_dismissal_after_empathy_and_sp3_refusal_persistence(self):
        # 7a. Early empathy cannot mask an unrepaired late dismissive turn
        s2 = self.store.create(self.learner, sp="SP2")
        r1 = self._say(self.store, s2["id"], 0, "qa7a-1", "Saya ingin mendengarkan cerita Bapak pelan-pelan.")
        r2 = self._say(self.store, s2["id"], r1["session"]["revision"], "qa7a-2", "Ah Bapak ini lebay dan mengada-ada saja.")
        r3 = self._say(self.store, s2["id"], r2["session"]["revision"], "qa7a-3", "Kita cukupkan dulu, terima kasih.")
        self.assertEqual(r3["debrief"]["communication"]["non_judgemental"]["status"], "not_met")

        # 7b. SP2 willing + evaluated without teach-back must not claim missing_evaluation
        deb_7b = evaluate_sp2_session([
            {"user": "Mau Bapak mengikuti jadwal obat rutin?", "patient": "Baik, saya mau coba mengikuti jadwal obat dari perawat.", "event": "neutral", "routing": "sp2_willing"},
            {"user": "Bagaimana perasaan Bapak setelah kita bahas?", "patient": "Saya merasa cukup lega, Ners.", "event": "neutral", "routing": "sp2_student_evaluation"},
            {"user": "Kita cukupkan dulu.", "patient": "Iya, kita cukupkan dulu.", "event": "neutral", "routing": "student_closure"},
        ])
        self.assertEqual(deb_7b["sp_execution"]["teach_back"]["status"], "not_observed")
        self.assertEqual(deb_7b["sp_execution"]["evaluation"]["status"], "met")
        self.assertEqual(deb_7b["practice_status"], "committed_missing_teachback")
        self.assertTrue(deb_7b["verification"]["verified"])

        # 7c. SP3 refusal remains declined on re-offer within same encounter
        s3 = self.store.create(self.learner, sp="SP3")
        a1 = self._say(self.store, s3["id"], 0, "qa7c-1", "Jangan lebay Pak.")
        a2 = self._say(self.store, s3["id"], a1["session"]["revision"], "qa7c-2", "Itu mengada-ada saja.")
        a3 = self._say(self.store, s3["id"], a2["session"]["revision"], "qa7c-3", "Mau kita latihan bercakap-cakap sekarang?")
        self.assertEqual(a3["routing"], "sp3_declined")
        a4 = self._say(self.store, s3["id"], a3["session"]["revision"], "qa7c-4", "Maaf ya Pak, saya mendengarkan Bapak dan pelan-pelan saja.")
        a5 = self._say(self.store, s3["id"], a4["session"]["revision"], "qa7c-5", "Saya menghargai perasaan Bapak dan tidak memaksa.")
        a6 = self._say(self.store, s3["id"], a5["session"]["revision"], "qa7c-6", "Mau kita latihan bercakap-cakap sekarang?")
        self.assertEqual(a6["routing"], "sp3_declined")


if __name__ == "__main__":
    unittest.main(verbosity=2)
