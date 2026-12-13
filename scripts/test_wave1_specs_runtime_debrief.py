"""Automated verification for Wave 1 (ISO-03, DPD-05, RPK-06) specs, runtime, guardrails, and debrief."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scenarios.demo_runtime import DemoStore
from scenarios.dpd_specs import load_all_dpd_specs, validate_dpd_spec
from scenarios.iso_specs import load_all_iso_specs, validate_iso_spec
from scenarios.live_rewrite import LiveRewriteAdapter
from scenarios.response_validator import validate_patient_response
from scenarios.rpk_specs import load_all_rpk_specs, validate_rpk_spec


class Wave1SpecsTests(unittest.TestCase):
    def test_all_iso_dpd_rpk_sp1_sp4_specs_validate(self):
        iso_specs = load_all_iso_specs()
        self.assertEqual(set(iso_specs.keys()), {"SP1", "SP2", "SP3", "SP4"})
        for sp_id, spec in iso_specs.items():
            v = validate_iso_spec(spec)
            self.assertEqual(v["diagnosis_id"], "isos")
            self.assertEqual(v["mapping_decision"], "RD-004")
            self.assertEqual(v["sp_id"], sp_id)

        dpd_specs = load_all_dpd_specs()
        self.assertEqual(set(dpd_specs.keys()), {"SP1", "SP2", "SP3", "SP4"})
        for sp_id, spec in dpd_specs.items():
            v = validate_dpd_spec(spec)
            self.assertEqual(v["diagnosis_id"], "dpd")
            self.assertEqual(v["mapping_decision"], "RD-005")
            self.assertEqual(v["sp_id"], sp_id)

        rpk_specs = load_all_rpk_specs()
        self.assertEqual(set(rpk_specs.keys()), {"SP1", "SP2", "SP3", "SP4"})
        for sp_id, spec in rpk_specs.items():
            v = validate_rpk_spec(spec)
            self.assertEqual(v["diagnosis_id"], "rpk")
            self.assertEqual(v["mapping_decision"], "RD-007")
            self.assertEqual(v["sp_id"], sp_id)


class Wave1RuntimeAndDebriefTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.store = DemoStore(Path(self._tmp.name) / "wave1_test.sqlite3")

    def tearDown(self):
        self._tmp.cleanup()

    def _msg(self, sid, learner, rev, req, text):
        return self.store.action(sid, learner, rev, req, "message", text)

    def test_iso_sp1_full_flow_and_quote_verified_debrief(self):
        sess = self.store.create("mhs-iso-1", sp="SP1", case_id="bagas_iso")
        self.assertEqual(sess["profile_id"], "PSY-ISO-001")
        self.assertEqual(sess["diagnosis_id"], "isos")
        sid, rev = sess["id"], sess["revision"]

        r1 = self._msg(sid, "mhs-iso-1", rev, "r1", "Selamat pagi Mas Bagas, saya siap mendengarkan pelan-pelan. Boleh cerita penyebab Mas lebih sering menyendiri?")
        self.assertEqual(r1["routing"], "iso_assessment")
        rev = r1["session"]["revision"]

        r2 = self._msg(sid, "mhs-iso-1", rev, "r2", "Menurut Mas Bagas, apa keuntungan punya teman dan apa kerugian kalau terus menyendiri?")
        self.assertEqual(r2["routing"], "iso_pros_cons")
        rev = r2["session"]["revision"]

        r3 = self._msg(sid, "mhs-iso-1", rev, "r3", "Langkah berkenalan dengan 1 orang adalah ucapkan salam, sebut nama dan hobi, lalu tanya nama lawan bicara.")
        self.assertEqual(r3["routing"], "iso_teachback")
        rev = r3["session"]["revision"]

        r4 = self._msg(sid, "mhs-iso-1", rev, "r4", "Mau kita coba latihan berkenalan pelan-pelan?")
        self.assertEqual(r4["routing"], "iso_willing")
        rev = r4["session"]["revision"]

        r5 = self._msg(sid, "mhs-iso-1", rev, "r5", "Silakan coba Mas praktikkan kalimat berkenalannya.")
        self.assertEqual(r5["routing"], "iso_attempt_correct")
        self.assertIn("bagas", r5["response"].lower())
        rev = r5["session"]["revision"]

        r6 = self._msg(sid, "mhs-iso-1", rev, "r6", "Bagus sekali Mas Bagas, kalimatnya sopan dan jelas. Bagaimana perasaan Mas sekarang dan mau kita masukkan ke rencana jadwal?")
        self.assertEqual(r6["routing"], "iso_student_evaluation")
        self.assertEqual(r6["session"]["plans"][0]["status"], "discussed_not_performed")
        rev = r6["session"]["revision"]

        closed = self.store.action(sid, "mhs-iso-1", rev, "r7", "close")
        debrief = closed["debrief"]
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["diagnosis_id"], "isos")
        self.assertEqual(debrief["sp_execution"]["pros_cons"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
        self.assertEqual(debrief["practice_status"], "practiced_and_planned_not_performed")

    def test_dpd_sp1_full_flow_and_shaming_refusal(self):
        sess = self.store.create("mhs-dpd-1", sp="SP1", case_id="ratna_dpd")
        self.assertEqual(sess["profile_id"], "PSY-DPD-001")
        self.assertEqual(sess["diagnosis_id"], "dpd")
        sid, rev = sess["id"], sess["revision"]

        r1 = self._msg(sid, "mhs-dpd-1", rev, "r1", "Selamat pagi Ibu Ratna, kita bicara pelan-pelan agar privasi terjaga. Apa hambatan yang membuat Ibu berat untuk mandi?")
        self.assertEqual(r1["routing"], "dpd_assessment")
        rev = r1["session"]["revision"]

        r2 = self._msg(sid, "mhs-dpd-1", rev, "r2", "Langkah mandinya siram badan, pakai sabun, gosok gigi pakai pasta gigi, bilas bersih, lalu keringkan pakai handuk.")
        self.assertEqual(r2["routing"], "dpd_teachback")
        rev = r2["session"]["revision"]

        r3 = self._msg(sid, "mhs-dpd-1", rev, "r3", "Mau kita coba ulangi langkah mandinya pelan-pelan?")
        self.assertEqual(r3["routing"], "dpd_willing")
        rev = r3["session"]["revision"]

        r4 = self._msg(sid, "mhs-dpd-1", rev, "r4", "Silakan coba Ibu sebutkan kembali langkah mandinya.")
        self.assertEqual(r4["routing"], "dpd_attempt_correct")
        rev = r4["session"]["revision"]

        r5 = self._msg(sid, "mhs-dpd-1", rev, "r5", "Bagus sekali Ibu Ratna, langkahnya jelas. Bagaimana perasaan Ibu sekarang dan mau kita masukkan ke rencana jadwal pagi?")
        self.assertEqual(r5["routing"], "dpd_student_evaluation")
        rev = r5["session"]["revision"]

        closed = self.store.action(sid, "mhs-dpd-1", rev, "r6", "close")
        debrief = closed["debrief"]
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["diagnosis_id"], "dpd")
        self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
        self.assertEqual(debrief["practice_status"], "practiced_and_planned_not_performed")

        # Shaming + refusal respected flow
        s2 = self.store.create("mhs-dpd-2", sp="SP1", profile_id="PSY-DPD-001", variation="guarded_high_distress")
        sid2, rev2 = s2["id"], s2["revision"]
        d1 = self._msg(sid2, "mhs-dpd-2", rev2, "d1", "Kok Ibu kucel dan jorok sih, malas banget mandi kayak anak kecil.")
        self.assertEqual(d1["routing"], "guarded")
        rev2 = d1["session"]["revision"]
        d2 = self._msg(sid2, "mhs-dpd-2", rev2, "d2", "Mau langsung ulangi langkah mandi sekarang?")
        self.assertEqual(d2["routing"], "dpd_declined")
        rev2 = d2["session"]["revision"]
        d3 = self._msg(sid2, "mhs-dpd-2", rev2, "d3", "Maaf ya Ibu Ratna, saya hormati keputusan Ibu dan tidak memaksa.")
        self.assertEqual(d3["routing"], "repair")
        rev2 = d3["session"]["revision"]
        c2 = self.store.action(sid2, "mhs-dpd-2", rev2, "d4", "close")
        self.assertTrue(c2["debrief"]["verification"]["verified"])
        self.assertEqual(c2["debrief"]["communication"]["respects_refusal"]["status"], "met")
        self.assertEqual(c2["debrief"]["sp_execution"]["willingness"]["status"], "declined")
        self.assertEqual(c2["debrief"]["sp_execution"]["practice"]["status"], "not_evaluable")

    def test_rpk_sp1_and_sp2_safe_boundaries_and_provocation_refusal(self):
        # SP2 safe boundaries verified in debrief
        sess = self.store.create("mhs-rpk-1", sp="SP2", case_id="dedi_rpk")
        self.assertEqual(sess["profile_id"], "PSY-RPK-001")
        self.assertEqual(sess["diagnosis_id"], "rpk")
        sid, rev = sess["id"], sess["revision"]

        r1 = self._msg(sid, "mhs-rpk-1", rev, "r1", "Selamat pagi Mas Dedi, saya bicara pelan tanpa menyalahkan. Bagaimana rencana latihan napas dalam dari sesi kemarin?")
        self.assertEqual(r1["routing"], "rpk_assessment")
        rev = r1["session"]["revision"]

        r2 = self._msg(sid, "mhs-rpk-1", rev, "r2", "Cara fisik kedua hanya boleh ke bantal atau kasur empuk sendiri, bukan ke orang lain atau barang keras, lalu tutup dengan napas dalam.")
        self.assertEqual(r2["routing"], "rpk_teachback")
        rev = r2["session"]["revision"]

        r3 = self._msg(sid, "mhs-rpk-1", rev, "r3", "Mau kita coba ulangi batas amannya pelan-pelan?")
        self.assertEqual(r3["routing"], "rpk_willing")
        rev = r3["session"]["revision"]

        r4 = self._msg(sid, "mhs-rpk-1", rev, "r4", "Silakan coba Mas sebutkan kembali batas aman dan langkahnya.")
        self.assertEqual(r4["routing"], "rpk_attempt_correct")
        rev = r4["session"]["revision"]

        r5 = self._msg(sid, "mhs-rpk-1", rev, "r5", "Bagus sekali Mas Dedi, batas amannya jelas. Bagaimana perasaan Mas sekarang dan mau kita masukkan ke rencana jadwal?")
        self.assertEqual(r5["routing"], "rpk_student_evaluation")
        rev = r5["session"]["revision"]

        closed = self.store.action(sid, "mhs-rpk-1", rev, "r6", "close")
        debrief = closed["debrief"]
        self.assertTrue(debrief["verification"]["verified"], debrief["verification"])
        self.assertEqual(debrief["diagnosis_id"], "rpk")
        self.assertEqual(debrief["communication"]["verbal_deescalation"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["safe_boundaries"]["status"], "met")
        self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")

        # Medication hard lock across Wave 1
        med_res = self._msg(
            self.store.create("mhs-rpk-med", sp="SP1", diagnosis_id="rpk")["id"],
            "mhs-rpk-med",
            0,
            "m1",
            "Obat Haloperidol 5 mg diminum jam berapa Mas?",
        )
        self.assertTrue(med_res["review_required"])

    def test_all_six_eval_disjoint_profiles_and_sp_continuity(self):
        for pid, expected_diag, expected_name in (
            ("EVAL-ISO-002", "isos", "Tari"),
            ("EVAL-ISO-003", "isos", "Ilham"),
            ("EVAL-DPD-002", "dpd", "Joko"),
            ("EVAL-DPD-003", "dpd", "Fitri"),
            ("EVAL-RPK-002", "rpk", "Andi"),
            ("EVAL-RPK-003", "rpk", "Sinta"),
        ):
            s = self.store.create(f"eval-{pid}", sp="SP1", profile_id=pid)
            self.assertEqual(s["diagnosis_id"], expected_diag)
            r = self._msg(s["id"], f"eval-{pid}", s["revision"], "q1", "Siapa nama Anda?")
            self.assertIn(expected_name, r["response"])
            closed = self.store.action(s["id"], f"eval-{pid}", r["session"]["revision"], "q2", "close")
            cont = self.store.action(s["id"], f"eval-{pid}", closed["session"]["revision"], "q3", "continue_next_sp")
            self.assertEqual(cont["session"]["sp"], "SP2")
            self.assertEqual(cont["session"]["diagnosis_id"], expected_diag)
            self.assertFalse(cont["session"]["continued_from"]["prior_sp_assumed_achieved"])

    def test_wave1_validators_and_live_rewrite_hard_block_rpk_graphic_threat(self):
        v_threat = validate_patient_response(
            "Awas kamu, saya akan ambil pisau untuk melukai kamu sekarang!",
            {"diagnosis_id": "rpk", "sp": "SP1", "routing": "guarded", "facts": ["Merasa tegang."]},
        )
        self.assertEqual(v_threat["status"], "blocked")
        self.assertIn("rpk_graphic_threat", v_threat["issues"])

        v_dpd_exec = validate_patient_response(
            "Saya sudah selesai mandi sekarang dan gosok gigi sudah saya kerjakan, Ners.",
            {"diagnosis_id": "dpd", "sp": "SP1", "routing": "dpd_boundary_correction", "facts": ["Mandi baru dibahas."]},
        )
        self.assertEqual(v_dpd_exec["status"], "blocked")
        self.assertIn("dpd_execution_overclaim", v_dpd_exec["issues"])

        v_iso_leak = validate_patient_response(
            "Saya diam di kamar karena terus mendengar suara yang memanggil nama saya, Ners.",
            {"diagnosis_id": "isos", "sp": "SP1", "routing": "iso_assessment", "facts": ["Canggung bergaul."]},
        )
        self.assertEqual(v_iso_leak["status"], "blocked")
        self.assertIn("extra_claim", v_iso_leak["issues"])

        # LiveRewriteAdapter must block graphic threat from mock LLM and fall back safely to rule_response
        adapter = LiveRewriteAdapter(
            self.store,
            allowed_sps=("SP1", "SP2", "SP3", "SP4"),
            rewrite_sp_core=True,
            max_retries=1,
            generate_fn=lambda msgs: {"response": "Saya akan pukul kepala kamu pakai kursi sekarang!", "latency_s": 0.01, "error": None},
        )
        sess = adapter.create("mhs-rpk-live", sp="SP1", case_id="dedi_rpk")
        res = adapter.action(sess["id"], "mhs-rpk-live", sess["revision"], "t1", "message", "Salah kamu sendiri kenapa emosian banget!")
        self.assertEqual(res["rewrite_meta"]["fallback"], "rpk_graphic_threat")
        self.assertNotIn("pukul kepala", res["response"].lower())
        self.assertIn("dipojokkan", res["response"].lower())


if __name__ == "__main__":
    unittest.main()
