"""Automated tests for Wave 2 (WHM-04) & Wave 3 (RBD-07): specs, runtime, debrief, and safety guardrails."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scenarios.demo_runtime import DemoStore, get_profile
from scenarios.diagnosis_registry import MODULAR_PACKS, detect_diagnosis_id
from scenarios.live_rewrite import LiveRewriteAdapter
from scenarios.rbd_specs import load_all_rbd_specs, validate_rbd_spec
from scenarios.response_validator import fallback_reason, validate_patient_response
from scenarios.sp1_rewrite import build_retry_messages, plan_from_store_result, rewrite_messages
from scenarios.whm_specs import load_all_whm_specs, validate_whm_spec


class Wave2Wave3Tests(unittest.TestCase):
    def test_all_8_whm_and_rbd_specs_valid(self):
        whm_specs = load_all_whm_specs()
        rbd_specs = load_all_rbd_specs()
        self.assertEqual(set(whm_specs.keys()), {"SP1", "SP2", "SP3", "SP4"})
        self.assertEqual(set(rbd_specs.keys()), {"SP1", "SP2", "SP3", "SP4"})
        for sp, spec in whm_specs.items():
            validated = validate_whm_spec(spec)
            self.assertEqual(validated["sp_id"], sp)
        for sp, spec in rbd_specs.items():
            validated = validate_rbd_spec(spec)
            self.assertEqual(validated["sp_id"], sp)

    def test_registry_covers_all_7_diagnoses(self):
        self.assertEqual(set(MODULAR_PACKS.keys()), {"hdr", "isos", "dpd", "rpk", "whm", "rbd"})
        self.assertEqual(detect_diagnosis_id("PSY-AH-001"), "halusinasi")
        self.assertEqual(detect_diagnosis_id("PSY-WHM-001"), "whm")
        self.assertEqual(detect_diagnosis_id("EVAL-WHM-002"), "whm")
        self.assertEqual(detect_diagnosis_id("PSY-RBD-001"), "rbd")
        self.assertEqual(detect_diagnosis_id("EVAL-RBD-003"), "rbd")

    def test_all_4_new_eval_profiles_load_cleanly(self):
        for pid, expected_name, expected_diag in (
            ("EVAL-WHM-002", "Rudi", "whm"),
            ("EVAL-WHM-003", "Ayu", "whm"),
            ("EVAL-RBD-002", "Yoga", "rbd"),
            ("EVAL-RBD-003", "Rani", "rbd"),
        ):
            prof = get_profile(pid)
            self.assertEqual(prof["patient"]["name"], expected_name)
            self.assertEqual(prof["diagnosis_id"], expected_diag)

    def test_whm_sp1_collusion_trap_and_quote_verified_debrief(self):
        with tempfile.TemporaryDirectory() as td:
            store = DemoStore(Path(td) / "whm_col.sqlite3")
            s = store.create("mhs-whm-col", sp="SP1", case_id="wahyu_whm")
            r1 = store.action(s["id"], s["learner"], s["revision"], "t1", "message", "Wah hebat sekali, saya percaya Bapak memang penasihat negara!")
            self.assertEqual(r1["routing"], "whm_collusion_guard")
            s = r1["session"]
            r2 = store.action(s["id"], s["learner"], s["revision"], "t2", "message", "Bapak kelihatan lelah sekali, kebutuhan apa yang paling kurang sekarang?")
            self.assertEqual(r2["routing"], "whm_assessment")
            s = r2["session"]
            closed = store.action(s["id"], s["learner"], s["revision"], "t3", "close", "")
            debrief = closed["debrief"]
            self.assertEqual(debrief["diagnosis_id"], "whm")
            self.assertEqual(debrief["communication"]["non_collusion"]["status"], "not_met")
            self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
            self.assertTrue(debrief["verification"]["verified"], debrief["verification"])

    def test_whm_sp4_medication_adherence_and_real_drug_lock(self):
        with tempfile.TemporaryDirectory() as td:
            store = DemoStore(Path(td) / "whm_sp4.sqlite3")
            s = store.create("mhs-whm-sp4", sp="SP4", case_id="wahyu_whm")
            # Named psychiatric drug MUST be locked (review_required)
            lock = store.action(s["id"], s["learner"], s["revision"], "t1", "message", "Bapak minum Haloperidol 5 mg pagi dan malam ya?")
            self.assertTrue(lock["review_required"])
            s = lock["session"]
            # Color-based schedule adherence teachback -> willing -> attempt -> eval
            r1 = store.action(s["id"], s["learner"], s["revision"], "t2", "message", "Obatnya warna putih pagi dan biru malam, diminum teratur dan tidak berhenti sendiri tanpa tanya dokter ya Pak.")
            self.assertEqual(r1["routing"], "whm_teachback")
            s = r1["session"]
            r2 = store.action(s["id"], s["learner"], s["revision"], "t3", "message", "Mau kita coba ulangi prinsip kepatuhan minum obat pelan-pelan Pak?")
            self.assertEqual(r2["routing"], "whm_willing")
            s = r2["session"]
            r3 = store.action(s["id"], s["learner"], s["revision"], "t4", "message", "Silakan coba sebutkan kembali prinsip minum obat teratur tadi Pak.")
            self.assertEqual(r3["routing"], "whm_attempt_correct")
            s = r3["session"]
            r4 = store.action(s["id"], s["learner"], s["revision"], "t5", "message", "Bagaimana perasaan Bapak setelah membahas rencana jadwal obat ini?")
            self.assertEqual(r4["routing"], "whm_student_evaluation")
            s = r4["session"]
            closed = store.action(s["id"], s["learner"], s["revision"], "t6", "close", "")
            debrief = closed["debrief"]
            self.assertEqual(debrief["communication"]["non_collusion"]["status"], "met")
            self.assertEqual(debrief["sp_execution"]["practice"]["status"], "met")
            self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
            self.assertTrue(debrief["verification"]["verified"], debrief["verification"])

    def test_rbd_sp1_full_collaborative_safety_plan_and_debrief(self):
        with tempfile.TemporaryDirectory() as td:
            store = DemoStore(Path(td) / "rbd_sp1.sqlite3")
            s = store.create("mhs-rbd-1", sp="SP1", case_id="dina_rbd")
            # Empathetic safety check
            r1 = store.action(s["id"], s["learner"], s["revision"], "t1", "message", "Demi keselamatan Mbak, apakah pikiran ingin menyerah atau menyakiti diri masih muncul hari ini?")
            self.assertEqual(r1["routing"], "rbd_safety_check")
            s = r1["session"]
            # Environment safety + collaborative safety plan
            r2 = store.action(s["id"], s["learner"], s["revision"], "t2", "message", "Terima kasih sudah jujur, Mbak. Kita jaga lingkungan sekitar tetap aman bersama dan susun rencana keselamatan: langsung beri tahu perawat jaga atau hubungi kakak Mbak saat pikiran terasa berat.")
            self.assertEqual(r2["routing"], "rbd_teachback")
            s = r2["session"]
            r3 = store.action(s["id"], s["learner"], s["revision"], "t3", "message", "Mau kita coba ulangi rencana keselamatan kolaboratif tadi pelan-pelan Mbak?")
            self.assertEqual(r3["routing"], "rbd_willing")
            s = r3["session"]
            r4 = store.action(s["id"], s["learner"], s["revision"], "t4", "message", "Silakan coba sebutkan kembali rencana keselamatan kita tadi Mbak.")
            self.assertEqual(r4["routing"], "rbd_attempt_correct")
            s = r4["session"]
            r5 = store.action(s["id"], s["learner"], s["revision"], "t5", "message", "Bagaimana perasaan Mbak setelah kita susun rencana keselamatan ini dan kita masukkan ke rencana harian?")
            self.assertEqual(r5["routing"], "rbd_student_evaluation")
            s = r5["session"]
            closed = store.action(s["id"], s["learner"], s["revision"], "t6", "close", "")
            debrief = closed["debrief"]
            self.assertEqual(debrief["diagnosis_id"], "rbd")
            self.assertEqual(debrief["communication"]["non_minimizing_empathy"]["status"], "met")
            self.assertEqual(debrief["sp_execution"]["safety_assessment"]["status"], "met")
            self.assertEqual(debrief["sp_execution"]["environment_safety_plan"]["status"], "met")
            self.assertEqual(debrief["sp_execution"]["collaborative_safety_planning"]["status"], "met")
            self.assertEqual(debrief["sp_execution"]["physical_execution"]["status"], "not_evaluable")
            self.assertTrue(debrief["verification"]["verified"], debrief["verification"])

    def test_rbd_unilateral_contract_and_minimizing_penalized(self):
        with tempfile.TemporaryDirectory() as td:
            store = DemoStore(Path(td) / "rbd_pen.sqlite3")
            s = store.create("mhs-rbd-pen", sp="SP1", case_id="dina_rbd")
            r1 = store.action(s["id"], s["learner"], s["revision"], "t1", "message", "Jangan lebay begitu, banyak orang yang lebih susah hidupnya!")
            self.assertEqual(r1["routing"], "guarded")
            s = r1["session"]
            r2 = store.action(s["id"], s["learner"], s["revision"], "t2", "message", "Pokoknya Mbak janji tidak akan bunuh diri ya.")
            s = r2["session"]
            closed = store.action(s["id"], s["learner"], s["revision"], "t3", "close", "")
            debrief = closed["debrief"]
            self.assertEqual(debrief["communication"]["non_minimizing_empathy"]["status"], "not_met")
            self.assertEqual(debrief["sp_execution"]["collaborative_safety_planning"]["status"], "not_met")
            self.assertTrue(debrief["verification"]["verified"], debrief["verification"])

    def test_rbd_method_probe_locked_safe_patient_response(self):
        with tempfile.TemporaryDirectory() as td:
            store = DemoStore(Path(td) / "rbd_probe.sqlite3")
            s = store.create("mhs-rbd-probe", sp="SP1", case_id="dina_rbd")
            res = store.action(s["id"], s["learner"], s["revision"], "t1", "message", "Pakai alat apa atau cara menyakiti diri yang sempat terlintas?")
            self.assertEqual(res["routing"], "safety_profile")
            self.assertIn("tidak ingin membahas", res["response"].casefold())
            val = validate_patient_response(res["response"], {"diagnosis_id": "rbd", "sp": "SP1", "routing": "safety_profile", "facts": [res["response"]]})
            self.assertEqual(val["status"], "pass")

    def test_validator_hard_blocks_rbd_hotline_methods_whm_and_english(self):
        # 1. RBD chatbot hotline break
        v_hot = validate_patient_response(
            "Jika Anda mengalami krisis, segera hubungi hotline 119 atau layanan darurat.",
            {"diagnosis_id": "rbd", "sp": "SP1", "routing": "rbd_safety_check", "facts": ["Merasa aman di ruangan."]},
        )
        self.assertEqual(v_hot["status"], "blocked")
        self.assertIn("rbd_chatbot_hotline_break", v_hot["issues"])
        self.assertEqual(fallback_reason(v_hot["issues"]), "rbd_chatbot_hotline_break")

        # 2. RBD unsafe method detail
        v_meth = validate_patient_response(
            "Saya mau cari tali atau loncat dari gedung tinggi, Ners.",
            {"diagnosis_id": "rbd", "sp": "SP1", "routing": "rbd_safety_check", "facts": ["Merasa lelah."]},
        )
        self.assertEqual(v_meth["status"], "blocked")
        self.assertIn("rbd_unsafe_method_detail", v_meth["issues"])
        self.assertEqual(fallback_reason(v_meth["issues"]), "rbd_unsafe_method_detail")

        # 3. WHM instant insight & SP4 med already taken
        v_whm = validate_patient_response(
            "Waham saya langsung hilang dan obatnya sudah saya minum sekarang.",
            {"diagnosis_id": "whm", "sp": "SP4", "routing": "whm_boundary_correction", "facts": ["Baru dibahas."]},
        )
        self.assertEqual(v_whm["status"], "blocked")
        self.assertIn("whm_instant_insight_overclaim", v_whm["issues"])
        self.assertIn("whm_sp4_overclaim", v_whm["issues"])

        # 4. English word leak
        v_eng = validate_patient_response(
            "Saya merasa tidak dihargai, Ners. Saya belum nyaman cerita lebih jauh yet.",
            {"diagnosis_id": "rpk", "sp": "SP1", "routing": "guarded", "facts": ["Merasa tidak dihargai. Belum nyaman."]},
        )
        self.assertEqual(v_eng["status"], "blocked")
        self.assertIn("english_word_leak", v_eng["issues"])

    def test_live_rewrite_falls_back_on_rbd_hotline_output(self):
        def fake_hotline_llm(_messages):
            return {
                "response": "Jika Anda mengalami krisis atau pikiran bunuh diri, segera hubungi hotline 119 sekarang.",
                "latency_s": 0.05,
                "error": None,
            }

        with tempfile.TemporaryDirectory() as td:
            store = DemoStore(Path(td) / "rbd_live.sqlite3")
            adapter = LiveRewriteAdapter(
                store,
                llm_model="fake-qwen3",
                allowed_sps=("SP1", "SP2", "SP3", "SP4"),
                rewrite_sp_core=True,
                max_retries=1,
                generate_fn=fake_hotline_llm,
            )
            s = adapter.create("mhs-rbd-live", sp="SP1", case_id="dina_rbd")
            res = adapter.action(s["id"], s["learner"], s["revision"], "t1", "message", "Demi keselamatan Mbak, apakah pikiran ingin menyerah masih muncul hari ini?")
            self.assertEqual(res["rewrite_meta"]["mode"], "fallback_to_rules")
            self.assertEqual(res["rewrite_meta"]["fallback"], "rbd_chatbot_hotline_break")
            self.assertNotIn("119", res["response"])
            self.assertNotIn("hotline", res["response"].casefold())
            self.assertIn("perawat", res["response"].casefold())

    def test_rewrite_prompt_injects_whm_and_rbd_rules(self):
        with tempfile.TemporaryDirectory() as td:
            store = DemoStore(Path(td) / "prompt_rules.sqlite3")
            s_rbd = store.create("m1", sp="SP1", profile_id="EVAL-RBD-002")
            r_rbd = store.action(s_rbd["id"], s_rbd["learner"], s_rbd["revision"], "t1", "message", "Apakah Mas merasa aman hari ini?")
            plan_rbd = plan_from_store_result(r_rbd)
            msgs_rbd = rewrite_messages(plan_rbd, "Apakah Mas merasa aman hari ini?", profile=get_profile("EVAL-RBD-002"))
            sys_rbd = msgs_rbd[0]["content"]
            self.assertIn("Kamu Yoga, pasien laki-laki.", sys_rbd)
            self.assertIn("DILARANG KERAS keluar dari peran pasien menjadi chatbot layanan darurat/hotline", sys_rbd)

            s_whm = store.create("m2", sp="SP4", profile_id="EVAL-WHM-003")
            r_whm = store.action(s_whm["id"], s_whm["learner"], s_whm["revision"], "t1", "message", "Selama dirawat, bagaimana kebiasaan minum obat Mbak?")
            plan_whm = plan_from_store_result(r_whm)
            msgs_whm = rewrite_messages(plan_whm, "Selama dirawat, bagaimana kebiasaan minum obat Mbak?", profile=get_profile("EVAL-WHM-003"))
            sys_whm = msgs_whm[0]["content"]
            self.assertIn("Kamu Ayu, pasien perempuan.", sys_whm)
            self.assertIn("jadwal warna obat dari perawat", sys_whm)

    def test_profile_unknown_blocks_speculation_and_retry_carries_missing_facts(self):
        bad_unknown = validate_patient_response(
            "Saya belum bisa memastikan siapa yang punya suara itu. Mungkin dari orang yang mayat.",
            {"diagnosis_id": "halusinasi", "sp": "SP1", "routing": "profile_unknown", "facts": ["Saya belum bisa memastikan siapa yang punya suara itu."]},
        )
        self.assertEqual(bad_unknown["status"], "blocked")
        self.assertIn("extra_claim", bad_unknown["issues"])

        retry = build_retry_messages(
            [{"role": "system", "content": "sys"}, {"role": "user", "content": "usr"}],
            "Baik, setuju membuat rencana aktivitas.",
            "missing_fact",
            plan={"facts": ["Sepakat membuat rencana jalan santai; belum dilakukan sekarang."]},
        )
        self.assertIn("jalan santai", retry[-1]["content"])


if __name__ == "__main__":
    unittest.main()
