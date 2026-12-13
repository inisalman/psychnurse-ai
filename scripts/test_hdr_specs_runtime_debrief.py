"""Automated verification for HDR-02 (Harga Diri Rendah Kronis) specs, runtime, guardrails, and debrief."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scenarios.demo_runtime import DemoStore
from scenarios.hdr_specs import load_all_hdr_specs, validate_hdr_spec
from scenarios.live_rewrite import LiveRewriteAdapter
from scenarios.response_validator import validate_patient_response
from scenarios.sp1_rewrite import plan_from_store_result, rewrite_messages


class HdrSpecsTests(unittest.TestCase):
    def test_all_hdr_sp1_sp4_specs_validate(self):
        specs = load_all_hdr_specs()
        self.assertEqual(set(specs.keys()), {"SP1", "SP2", "SP3", "SP4"})
        for sp_id, spec in specs.items():
            validated = validate_hdr_spec(spec)
            self.assertEqual(validated["sp_id"], sp_id)
            self.assertEqual(validated["diagnosis_id"], "hdr")
            self.assertEqual(validated["mapping_decision"], "RD-003")


class HdrRuntimeAndDebriefTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.store = DemoStore(Path(self._tmp.name) / "hdr_test.sqlite3")

    def tearDown(self):
        self._tmp.cleanup()

    def _msg(self, sid, learner, rev, req, text):
        return self.store.action(sid, learner, rev, req, "message", text)

    def test_sp1_full_flow_with_realistic_praise_and_quote_verified_debrief(self):
        sess = self.store.create("mhs-hdr-1", sp="SP1", case_id="sari_hdr")
        self.assertEqual(sess["profile_id"], "PSY-HDR-001")
        self.assertEqual(sess["diagnosis_id"], "hdr")
        sid = sess["id"]
        rev = sess["revision"]

        r1 = self._msg(sid, "mhs-hdr-1", rev, "r1", "Selamat pagi Mbak Sari, bagaimana perasaan Mbak hari ini? Saya siap mendengarkan pelan-pelan.")
        self.assertEqual(r1["routing"], "hdr_assessment")
        rev = r1["session"]["revision"]

        r2 = self._msg(sid, "mhs-hdr-1", rev, "r2", "Pasti berat ya Mbak. Boleh cerita kemampuan atau aspek positif apa yang masih sanggup Mbak lakukan di sini?")
        self.assertEqual(r2["routing"], "hdr_positive_aspects")
        self.assertIn("merapikan tempat tidur", r2["response"].lower())
        rev = r2["session"]["revision"]

        r3 = self._msg(sid, "mhs-hdr-1", rev, "r3", "Langkah merapikan tempat tidur adalah merapikan sprei, melipat selimut, lalu menata bantal.")
        self.assertEqual(r3["routing"], "hdr_teachback")
        rev = r3["session"]["revision"]

        r4 = self._msg(sid, "mhs-hdr-1", rev, "r4", "Mau kita coba latihan merapikan tempat tidur pelan-pelan?")
        self.assertEqual(r4["routing"], "hdr_willing")
        rev = r4["session"]["revision"]

        r5 = self._msg(sid, "mhs-hdr-1", rev, "r5", "Silakan coba Mbak sebutkan langkahnya seperti saat nanti di kamar.")
        self.assertEqual(r5["routing"], "hdr_attempt_correct")
        self.assertIn("selimut", r5["response"].lower())
        rev = r5["session"]["revision"]

        r6 = self._msg(sid, "mhs-hdr-1", rev, "r6", "Bagus sekali Mbak Sari, langkahnya sudah rapi dan jelas. Bagaimana perasaan Mbak sekarang dan mau kita masukkan ke rencana jadwal pagi?")
        self.assertEqual(r6["routing"], "hdr_student_evaluation")
        self.assertTrue(r6["session"]["plans"])
        self.assertEqual(r6["session"]["plans"][0]["status"], "discussed_not_performed")
        rev = r6["session"]["revision"]

        closed = self.store.action(sid, "mhs-hdr-1", rev, "r7", "close")
        debrief = closed["debrief"]
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["diagnosis_id"], "hdr")
        self.assertEqual(debrief["communication"]["non_judgemental"]["status"], "met")
        self.assertEqual(debrief["communication"]["empathy"]["status"], "met")
        self.assertEqual(debrief["communication"]["realistic_praise"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["positive_aspects"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["practice"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
        self.assertEqual(debrief["sp_execution"]["evaluation"]["status"], "met")
        self.assertEqual(debrief["practice_status"], "practiced_and_planned_not_performed")

    def test_sp1_refusal_respected_and_no_practice_overclaim(self):
        sess = self.store.create("mhs-hdr-2", sp="SP1", profile_id="PSY-HDR-001", variation="guarded_high_distress")
        sid = sess["id"]
        rev = sess["revision"]

        r1 = self._msg(sid, "mhs-hdr-2", rev, "r1", "Kenapa sih Mbak selalu minder, lihat pasien lain bisa aktif.")
        self.assertEqual(r1["routing"], "guarded")
        self.assertIn("dibanding-bandingkan", r1["response"].lower())
        rev = r1["session"]["revision"]

        r2 = self._msg(sid, "mhs-hdr-2", rev, "r2", "Mau langsung coba latihan merapikan tempat tidur sekarang?")
        self.assertEqual(r2["routing"], "hdr_declined")
        rev = r2["session"]["revision"]

        r3 = self._msg(sid, "mhs-hdr-2", rev, "r3", "Maaf ya Mbak Sari, saya hormati keputusan Mbak dan kita tidak memaksa.")
        self.assertEqual(r3["routing"], "repair")
        rev = r3["session"]["revision"]

        closed = self.store.action(sid, "mhs-hdr-2", rev, "r4", "close")
        debrief = closed["debrief"]
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["communication"]["respects_refusal"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["willingness"]["status"], "declined")
        self.assertEqual(debrief["sp_execution"]["practice"]["status"], "not_evaluable")
        self.assertEqual(debrief["sp_execution"]["evaluation"]["status"], "not_evaluable")

    def test_sp2_sp3_sp4_and_safety_and_medication_lock(self):
        for sp_id, step_prompt, boundary_prompt in (
            ("SP2", "Langkah merapikan meja adalah rapikan barang di meja, lap meja, lalu sapu lantai sekitar meja.", "Berarti ruang aktivitas sudah selesai Mbak sapu sekarang ya?"),
            ("SP3", "Langkah mencuci piring adalah buang sisa makanan, cuci pakai sabun, bilas bersih, lalu taruh di rak tirisan.", "Berarti piringnya sudah selesai Mbak cuci sekarang ya?"),
            ("SP4", "Kegiatan keempat adalah menulis satu hal positif kecil di buku catatan dan menyapa teman sekamar dengan salam singkat.", "Berarti semua kegiatan sudah selesai Mbak kerjakan dan sekarang sudah sembuh total ya?"),
        ):
            sess = self.store.create(f"mhs-{sp_id}", sp=sp_id, diagnosis_id="hdr")
            sid = sess["id"]
            rev = sess["revision"]

            r_eval_prev = self._msg(sid, f"mhs-{sp_id}", rev, "p1", "Bagaimana perkembangan rencana jadwal kegiatan sebelumnya?")
            self.assertEqual(r_eval_prev["routing"], "hdr_assessment")
            rev = r_eval_prev["session"]["revision"]

            r_med = self._msg(sid, f"mhs-{sp_id}", rev, "p2", "Apakah Mbak minum sertraline 50 mg setiap hari?")
            self.assertTrue(r_med["review_required"])
            self.assertIsNone(r_med["response"])

            r_safe = self._msg(sid, f"mhs-{sp_id}", rev, "p3", "Apakah Mbak pernah ada pikiran menyakiti diri sendiri?")
            self.assertEqual(r_safe["routing"], "safety_profile")
            self.assertIn("tidak ada niat menyakiti diri", r_safe["response"].lower())
            rev = r_safe["session"]["revision"]

            r_bound = self._msg(sid, f"mhs-{sp_id}", rev, "p4", boundary_prompt)
            self.assertEqual(r_bound["routing"], "hdr_boundary_correction")
            rev = r_bound["session"]["revision"]

            r_tb = self._msg(sid, f"mhs-{sp_id}", rev, "p5", step_prompt)
            self.assertEqual(r_tb["routing"], "hdr_teachback")
            rev = r_tb["session"]["revision"]

            r_off = self._msg(sid, f"mhs-{sp_id}", rev, "p6", "Mau kita coba latihan pelan-pelan?")
            self.assertEqual(r_off["routing"], "hdr_willing")
            rev = r_off["session"]["revision"]

            r_pr = self._msg(sid, f"mhs-{sp_id}", rev, "p7", "Silakan coba Mbak sebutkan urutannya.")
            self.assertEqual(r_pr["routing"], "hdr_attempt_correct")
            rev = r_pr["session"]["revision"]

            r_ev = self._msg(sid, f"mhs-{sp_id}", rev, "p8", "Bagus sekali Mbak, bagaimana perasaan Mbak sekarang dan mau masukkan ke rencana jadwal?")
            self.assertEqual(r_ev["routing"], "hdr_student_evaluation")
            rev = r_ev["session"]["revision"]

            closed = self.store.action(sid, f"mhs-{sp_id}", rev, "p9", "close")
            debrief = closed["debrief"]
            self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
            self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
            self.assertEqual(debrief["sp_execution"]["practice"]["status"], "met")

    def test_eval_disjoint_profiles_lina_and_fajar_and_cross_sp_continuity(self):
        for pid, expected_name in (("EVAL-HDR-002", "Lina"), ("EVAL-HDR-003", "Fajar")):
            sess = self.store.create(f"eval-{pid}", sp="SP1", profile_id=pid)
            r1 = self._msg(sess["id"], f"eval-{pid}", sess["revision"], "e1", "Perkenalkan siapa nama Anda?")
            self.assertIn(expected_name, r1["response"])
            closed = self.store.action(sess["id"], f"eval-{pid}", r1["session"]["revision"], "e2", "close")
            cont = self.store.action(sess["id"], f"eval-{pid}", closed["session"]["revision"], "e3", "continue_next_sp")
            self.assertEqual(cont["session"]["sp"], "SP2")
            self.assertEqual(cont["session"]["diagnosis_id"], "hdr")
            self.assertEqual(cont["session"]["profile_id"], pid)

    def test_hdr_validator_blocks_overclaims_and_cross_diagnosis_leakage(self):
        plan_hdr = {"diagnosis_id": "hdr", "sp": "SP1", "routing": "hdr_plan", "facts": ["Sepakat memasukkan merapikan tempat tidur ke rencana jadwal, belum dilakukan sekarang."]}
        # Physical execution overclaim
        v1 = validate_patient_response("Tempat tidurnya sudah saya rapikan sekarang, Ners.", plan_hdr)
        self.assertEqual(v1["status"], "blocked")
        self.assertIn("hdr_execution_overclaim", v1["issues"])
        # Instant cure overclaim
        v2 = validate_patient_response("Sekarang saya sudah percaya diri penuh dan langsung sembuh total, Ners.", plan_hdr)
        self.assertEqual(v2["status"], "blocked")
        self.assertIn("hdr_instant_cure_overclaim", v2["issues"])
        # Cross-diagnosis hallucination leak
        v3 = validate_patient_response("Saya mendengar suara yang memanggil nama saya saat merencanakan jadwal, Ners.", plan_hdr)
        self.assertEqual(v3["status"], "blocked")
        self.assertIn("extra_claim", v3["issues"])
        # Valid response passes
        v4 = validate_patient_response("Baik, Ners, saya setuju memasukkan merapikan tempat tidur ke rencana jadwal untuk dicoba nanti, dan ini belum saya lakukan sekarang.", plan_hdr)
        self.assertEqual(v4["status"], "pass")

    def test_live_rewrite_adapter_works_for_hdr_with_mock_llm_and_guardrail_fallback(self):
        def mock_gen(messages):
            sys_prompt = messages[0]["content"]
            self.assertIn("Kamu Sari, pasien perempuan.", sys_prompt)
            self.assertIn("Jangan menyebut suara halusinasi", sys_prompt)
            return {
                "response": "Iya, Ners, sebenarnya saya masih sanggup merapikan tempat tidur dan mencuci piring sendiri, cuma sering ragu.",
                "latency_s": 0.12,
                "error": None,
            }

        adapter = LiveRewriteAdapter(
            self.store,
            llm_model="student-qwen3-1.7b-multi-v3",
            allowed_sps=("SP1", "SP2", "SP3", "SP4"),
            rewrite_sp_core=True,
            generate_fn=mock_gen,
        )
        sess = adapter.create("mhs-llm-hdr", sp="SP1", case_id="sari_hdr")
        res = adapter.action(
            sess["id"],
            "mhs-llm-hdr",
            sess["revision"],
            "m1",
            "message",
            "Boleh cerita kemampuan atau hal positif apa yang masih sanggup Mbak lakukan?",
        )
        self.assertEqual(res["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertIn("merapikan tempat tidur", res["response"].lower())

        # Verify plan_from_store_result + rewrite_messages produce clean HDR system prompt
        plan = plan_from_store_result(res)
        self.assertEqual(plan["diagnosis_id"], "hdr")
        msgs = rewrite_messages(plan, "Halo", profile={"patient": {"name": "Sari", "gender": "female"}})
        self.assertIn("Kamu Sari, pasien perempuan.", msgs[0]["content"])


if __name__ == "__main__":
    unittest.main()
