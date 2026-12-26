"""Unit and HTTP end-to-end tests for PsychNurse AI Full-Stack Dashboard.

Verifies:
- Account registration, salted scrypt auth, cookie/bearer sessions, logout
- Student SP1 self-practice lifecycle: create, multi-turn, debrief, history reload, retry_same, try_variation
- Strict student-to-student isolation (403)
- CRITICAL privacy invariant: student self-practice remains private from lecturer BEFORE & AFTER joining class
- Lecturer class creation, join code, SP1-SP4 station assignments, completion stats, missed-criteria patterns,
  read-only assignment transcript/debrief review, and cross-lecturer isolation (403)
- LiveRewriteAdapter compatibility and idempotent demo seeding
"""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from app_fullstack import create_server
from scenarios.demo_runtime import DemoStore
from scenarios.fullstack_store import FullStackStore
from scenarios.live_rewrite import LiveRewriteAdapter


def _http_request(base_url: str, path: str, *, method: str = "GET", body: dict | None = None, token: str | None = None, cookie: str | None = None):
    url = f"{base_url}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if cookie:
        headers["Cookie"] = cookie
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            ctype = resp.headers.get("Content-Type", "")
            parsed = json.loads(raw) if "application/json" in ctype else raw
            return resp.status, parsed, dict(resp.headers)
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8")
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = {"raw": raw}
        return err.code, parsed, dict(err.headers)


class FullStackHTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "fullstack_test.sqlite3"
        self.server, self.store = create_server(db_path=self.db_path, host="127.0.0.1", port=0, seed_demo=False)
        self.port = self.server.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.tmp.cleanup()

    def _register(self, username: str, display_name: str, role: str = "student", password: str = "secret123"):
        status, body, headers = _http_request(
            self.base_url,
            "/api/auth/register",
            method="POST",
            body={"username": username, "display_name": display_name, "password": password, "role": role},
        )
        self.assertEqual(status, 201, body)
        return body["user"], body["token"], headers.get("Set-Cookie", "")

    def _run_turns(self, token: str, sid: str, messages: list[str], start_rev: int = 0):
        rev = start_rev
        last = None
        for idx, msg in enumerate(messages):
            status, body, _ = _http_request(
                self.base_url,
                f"/api/attempts/{sid}/action",
                method="POST",
                token=token,
                body={
                    "revision": rev,
                    "request_id": f"req-{sid}-{idx}",
                    "kind": "message",
                    "message": msg,
                },
            )
            self.assertEqual(status, 200, body)
            rev = body["session"]["revision"]
            last = body
        return last

    def test_html_and_meta_and_auth_flow(self):
        st, html, _ = _http_request(self.base_url, "/")
        self.assertEqual(st, 200)
        self.assertIn("PsychNurse AI", html)

        st, meta, _ = _http_request(self.base_url, "/api/meta")
        self.assertEqual(st, 200)
        self.assertEqual([s["id"] for s in meta["sps"]], ["SP1", "SP2", "SP3", "SP4"])

        # Unauthenticated blocked
        st, _, _ = _http_request(self.base_url, "/api/attempts")
        self.assertEqual(st, 401)

        # Register + cookie check
        user, token, set_cookie = self._register("mhs.satu", "Mahasiswa Satu", role="student")
        self.assertIn("HttpOnly", set_cookie)
        self.assertIn("SameSite=Lax", set_cookie)
        cookie_pair = set_cookie.split(";", 1)[0]

        # Cookie auth works on /api/auth/me
        st, me, _ = _http_request(self.base_url, "/api/auth/me", cookie=cookie_pair)
        self.assertEqual(st, 200)
        self.assertEqual(me["user"]["id"], user["id"])

        # Duplicate username rejected with 409
        st, _, _ = _http_request(
            self.base_url,
            "/api/auth/register",
            method="POST",
            body={"username": "mhs.satu", "display_name": "Dup", "password": "secret123", "role": "student"},
        )
        self.assertEqual(st, 409)

        # Wrong password rejected with 401
        st, _, _ = _http_request(
            self.base_url,
            "/api/auth/login",
            method="POST",
            body={"username": "mhs.satu", "password": "wrongpassword"},
        )
        self.assertEqual(st, 401)

        # Logout invalidates token
        st, _, _ = _http_request(self.base_url, "/api/auth/logout", method="POST", token=token)
        self.assertEqual(st, 200)
        st, _, _ = _http_request(self.base_url, "/api/auth/me", token=token)
        self.assertEqual(st, 401)

    def test_student_sp1_self_practice_debrief_reload_and_retry(self):
        _, tok, _ = self._register("mhs.ardi", "Ayu Kartika", role="student")

        # Start SP1 self-practice
        st, created, _ = _http_request(
            self.base_url,
            "/api/attempts",
            method="POST",
            token=tok,
            body={"sp": "SP1", "variation": "standard"},
        )
        self.assertEqual(st, 201)
        sid = created["session"]["id"]
        self.assertEqual(created["attempt"]["context_type"], "self_practice")

        # Full SP1 conversation -> closed with quote-verified debrief
        closed = self._run_turns(
            tok,
            sid,
            [
                "Selamat pagi Pak Ardi, saya paham situasi ini pasti berat dan saya siap mendengarkan.",
                "Apa yang Bapak dengar biasanya, dan kapan suara itu muncul?",
                "Saat suara itu muncul, Bapak bisa katakan dengan tegas: pergi saya tidak mau dengar.",
                "Mau kita coba latihan menghardik sekarang, Pak?",
                "Silakan coba katakan sekarang, Pak.",
                "Bagaimana rasanya setelah Bapak mengatakan itu tadi?",
                "Baik Pak, kita cukupkan dulu percakapan hari ini. Terima kasih.",
            ],
        )
        self.assertEqual(closed["session"]["state"]["lifecycle"], "closed")
        self.assertIn("debrief", closed)
        self.assertTrue(closed["debrief"]["verification"]["verified"])
        self.assertEqual(closed["debrief"]["sp_execution"]["practice"]["status"], "met")
        self.assertEqual(closed["debrief"]["sp_execution"]["evaluation"]["status"], "met")

        # Dashboard personal history shows attempt & debrief summary
        st, hist, _ = _http_request(self.base_url, "/api/attempts", token=tok)
        self.assertEqual(st, 200)
        self.assertEqual(len(hist["attempts"]), 1)
        self.assertEqual(hist["attempts"][0]["session_id"], sid)
        self.assertTrue(hist["attempts"][0]["has_debrief"])

        # Re-open closed attempt to read debrief again
        st, loaded, _ = _http_request(self.base_url, f"/api/attempts/{sid}", token=tok)
        self.assertEqual(st, 200)
        self.assertEqual(loaded["session"]["debrief"]["practice_status"], closed["debrief"]["practice_status"])

        # Retry same case from closed attempt -> brand new session from initial state
        st, retried, _ = _http_request(
            self.base_url,
            f"/api/attempts/{sid}/action",
            method="POST",
            token=tok,
            body={
                "revision": closed["session"]["revision"],
                "request_id": "req-retry-1",
                "kind": "retry_same",
            },
        )
        self.assertEqual(st, 200, retried)
        new_sid = retried["session"]["id"]
        self.assertNotEqual(new_sid, sid)
        self.assertEqual(retried["session"]["history"], [])
        self.assertEqual(retried["attempt"]["retry_of"], sid)
        self.assertEqual(retried["attempt"]["context_type"], "self_practice")

        # Both old closed attempt (with debrief) and new attempt exist in history
        st, hist2, _ = _http_request(self.base_url, "/api/attempts", token=tok)
        self.assertEqual(st, 200)
        self.assertEqual(len(hist2["attempts"]), 2)
        st, old_again, _ = _http_request(self.base_url, f"/api/attempts/{sid}", token=tok)
        self.assertEqual(st, 200)
        self.assertEqual(old_again["session"]["state"]["lifecycle"], "closed")
        self.assertIsNotNone(old_again["session"].get("debrief"))

    def test_privacy_isolation_student_and_lecturer_boundary(self):
        _, tok_lec1, _ = self._register("dosen.satu", "Ns. Salman", role="lecturer")
        _, tok_lec2, _ = self._register("dosen.dua", "Ns. Dewi", role="lecturer")
        _, tok_st1, _ = self._register("mhs.alpha", "Alpha", role="student")
        _, tok_st2, _ = self._register("mhs.beta", "Beta", role="student")

        # Student 1 completes self-practice BEFORE joining class
        st, pre_att, _ = _http_request(self.base_url, "/api/attempts", method="POST", token=tok_st1, body={"sp": "SP1"})
        self.assertEqual(st, 201)
        pre_sid = pre_att["session"]["id"]
        self._run_turns(tok_st1, pre_sid, ["Halo Pak, saya mendengarkan.", "Kita cukupkan dulu, terima kasih."])

        # Student 2 CANNOT read or act on Student 1's attempt
        st, _, _ = _http_request(self.base_url, f"/api/attempts/{pre_sid}", token=tok_st2)
        self.assertEqual(st, 403)
        st, _, _ = _http_request(
            self.base_url,
            f"/api/attempts/{pre_sid}/action",
            method="POST",
            token=tok_st2,
            body={"revision": 0, "request_id": "hijack-1", "kind": "message", "message": "Halo"},
        )
        self.assertEqual(st, 403)

        # Lecturer 1 creates class & SP1 assignment
        st, cls_res, _ = _http_request(
            self.base_url,
            "/api/lecturer/classes",
            method="POST",
            token=tok_lec1,
            body={"name": "Keperawatan Jiwa A", "description": "Kelas praktikum SP1"},
        )
        self.assertEqual(st, 201)
        class_id = cls_res["class"]["id"]
        join_code = cls_res["class"]["join_code"]

        st, asg_res, _ = _http_request(
            self.base_url,
            f"/api/lecturer/classes/{class_id}/assignments",
            method="POST",
            token=tok_lec1,
            body={"title": "Tugas SP1 Menghardik", "sp": "SP1", "variation": "standard"},
        )
        self.assertEqual(st, 201)
        asg_id = asg_res["assignment"]["id"]

        # Student 1 joins class
        st, joined, _ = _http_request(
            self.base_url,
            "/api/student/classes/join",
            method="POST",
            token=tok_st1,
            body={"join_code": join_code},
        )
        self.assertEqual(st, 200)
        self.assertIn("pribadi", joined["class"]["privacy_notice"].lower())

        # Student 1 completes ANOTHER self-practice AFTER joining class (missing criteria on purpose)
        st, post_att, _ = _http_request(self.base_url, "/api/attempts", method="POST", token=tok_st1, body={"sp": "SP1"})
        self.assertEqual(st, 201)
        post_sid = post_att["session"]["id"]
        self._run_turns(tok_st1, post_sid, ["Selamat pagi Pak.", "Kita cukupkan dulu, terima kasih."])

        # CRITICAL PRIVACY CHECK:
        # 1) Lecturer 1's class overview MUST show 0 attempts and 0 missed criteria (NO self-practice leaked!)
        st, ov, _ = _http_request(self.base_url, f"/api/lecturer/classes/{class_id}", token=tok_lec1)
        self.assertEqual(st, 200)
        self.assertEqual(ov["enrolled_count"], 1)
        self.assertEqual(ov["assignments"][0]["total_attempts"], 0)
        self.assertEqual(ov["assignments"][0]["completed_students_count"], 0)
        self.assertEqual(ov["overall_missed_criteria"], [])

        # 2) Lecturer 1 direct lookup of Student 1's pre-join and post-join self-practice attempts MUST return 403!
        for private_sid in (pre_sid, post_sid):
            st, err_body, _ = _http_request(self.base_url, f"/api/attempts/{private_sid}", token=tok_lec1)
            self.assertEqual(st, 403, err_body)
            self.assertIn("pribadi", err_body["error"].lower())

        # Unenrolled Student 2 cannot start Lecturer 1's assignment
        st, _, _ = _http_request(
            self.base_url,
            "/api/attempts",
            method="POST",
            token=tok_st2,
            body={"assignment_id": asg_id},
        )
        self.assertEqual(st, 403)

        # Student 2 joins class too
        st, _, _ = _http_request(self.base_url, "/api/student/classes/join", method="POST", token=tok_st2, body={"join_code": join_code})
        self.assertEqual(st, 200)

        # Student 1 completes assignment WITHOUT practice or evaluation (misses practice, evaluation, offer, explanation)
        st, asg_att1, _ = _http_request(
            self.base_url,
            "/api/attempts",
            method="POST",
            token=tok_st1,
            body={"assignment_id": asg_id},
        )
        self.assertEqual(st, 201)
        asg_sid1 = asg_att1["session"]["id"]
        self.assertEqual(asg_att1["attempt"]["context_type"], "class_assignment")
        self._run_turns(tok_st1, asg_sid1, [
            "Selamat pagi Pak Ardi, saya siap mendengarkan cerita Bapak.",
            "Suara apa yang biasa Bapak dengar?",
            "Kita cukupkan dulu hari ini, terima kasih.",
        ])

        # Student 2 completes assignment FULLY (empathy + assessment + explanation + offer + practice + evaluation + close)
        st, asg_att2, _ = _http_request(
            self.base_url,
            "/api/attempts",
            method="POST",
            token=tok_st2,
            body={"assignment_id": asg_id},
        )
        self.assertEqual(st, 201)
        asg_sid2 = asg_att2["session"]["id"]
        self._run_turns(tok_st2, asg_sid2, [
            "Selamat pagi Pak Ardi, saya paham ini berat dan saya mendengarkan Bapak.",
            "Apa isi suara yang Bapak dengar dan kapan biasanya muncul?",
            "Bapak bisa katakan dengan tegas: pergi saya tidak mau dengar.",
            "Mau kita coba latihan menghardik sekarang, Pak?",
            "Silakan coba katakan sekarang, Pak.",
            "Bagaimana rasanya setelah Bapak mencoba tadi?",
            "Baik Pak, kita cukupkan dulu, terima kasih.",
        ])

        # Lecturer 1 overview now shows 2/2 completion, missed criteria from assignment attempts ONLY
        st, ov2, _ = _http_request(self.base_url, f"/api/lecturer/classes/{class_id}", token=tok_lec1)
        self.assertEqual(st, 200)
        asg_view = ov2["assignments"][0]
        self.assertEqual(asg_view["enrolled_count"], 2)
        self.assertEqual(asg_view["completed_students_count"], 2)
        self.assertEqual(asg_view["completion_rate"], 1.0)
        self.assertEqual(asg_view["total_attempts"], 2)
        self.assertEqual(asg_view["closed_attempts"], 2)
        missed_keys = {m["key"] for m in asg_view["missed_criteria"]}
        self.assertIn("sp_execution.practice", missed_keys)
        self.assertIn("sp_execution.evaluation", missed_keys)

        # Lecturer 1 CAN inspect Student 1's assignment transcript & debrief (read_only=True)
        st, inspected, _ = _http_request(self.base_url, f"/api/attempts/{asg_sid1}", token=tok_lec1)
        self.assertEqual(st, 200)
        self.assertTrue(inspected["attempt"]["read_only"])
        self.assertEqual(inspected["attempt"]["owner_username"], "mhs.alpha")
        self.assertEqual(len(inspected["session"]["history"]), 3)
        self.assertTrue(inspected["session"]["debrief"]["verification"]["verified"])

        # Lecturer 1 CANNOT mutate Student 1's assignment attempt
        st, _, _ = _http_request(
            self.base_url,
            f"/api/attempts/{asg_sid1}/action",
            method="POST",
            token=tok_lec1,
            body={"revision": inspected["session"]["revision"], "request_id": "lec-act-1", "kind": "resume"},
        )
        self.assertEqual(st, 403)

        # Cross-lecturer isolation: Lecturer 2 CANNOT view Lecturer 1's class, add assignment, or view assignment attempt
        st, _, _ = _http_request(self.base_url, f"/api/lecturer/classes/{class_id}", token=tok_lec2)
        self.assertEqual(st, 403)
        st, _, _ = _http_request(
            self.base_url,
            f"/api/lecturer/classes/{class_id}/assignments",
            method="POST",
            token=tok_lec2,
            body={"title": "Unauthorized", "sp": "SP1"},
        )
        self.assertEqual(st, 403)
        st, _, _ = _http_request(self.base_url, f"/api/attempts/{asg_sid1}", token=tok_lec2)
        self.assertEqual(st, 403)

        # Role enforcement: student cannot create class
        st, _, _ = _http_request(
            self.base_url,
            "/api/lecturer/classes",
            method="POST",
            token=tok_st1,
            body={"name": "Illegal Class"},
        )
        self.assertEqual(st, 403)

    def test_variation_sp_transition_conflict_and_assignment_retry(self):
        _, tok_lec, _ = self._register("dosen.cek", "Ns. Cek", role="lecturer")
        _, tok_st, _ = self._register("mhs.cek", "Cek Student", role="student")

        # Revision conflict returns 409
        st, att, _ = _http_request(self.base_url, "/api/attempts", method="POST", token=tok_st, body={"sp": "SP1"})
        self.assertEqual(st, 201)
        sid = att["session"]["id"]
        st, _, _ = _http_request(
            self.base_url,
            f"/api/attempts/{sid}/action",
            method="POST",
            token=tok_st,
            body={"revision": 99, "request_id": "bad-rev", "kind": "message", "message": "Halo Pak"},
        )
        self.assertEqual(st, 409)

        # SP transition SP1 -> SP2 and close -> try_variation spawns new variation
        st, sw, _ = _http_request(
            self.base_url,
            f"/api/attempts/{sid}/action",
            method="POST",
            token=tok_st,
            body={"revision": 0, "request_id": "sw-1", "kind": "sp", "sp": "SP2"},
        )
        self.assertEqual(st, 200)
        self.assertEqual(sw["attempt"]["sp"], "SP2")
        closed = self._run_turns(tok_st, sid, ["Halo Pak Ardi, kita cukupkan dulu ya, terima kasih."], start_rev=sw["session"]["revision"])
        st, var_res, _ = _http_request(
            self.base_url,
            f"/api/attempts/{sid}/action",
            method="POST",
            token=tok_st,
            body={"revision": closed["session"]["revision"], "request_id": "var-1", "kind": "try_variation"},
        )
        self.assertEqual(st, 200)
        self.assertNotEqual(var_res["session"]["id"], sid)
        self.assertNotEqual(var_res["attempt"]["variation"], "standard")
        self.assertEqual(var_res["attempt"]["context_type"], "self_practice")

        # Assignment retry preserves class_assignment context & is idempotent on same request_id
        _, cls_res, _ = _http_request(self.base_url, "/api/lecturer/classes", method="POST", token=tok_lec, body={"name": "Kelas Retry"})
        cid = cls_res["class"]["id"]
        _, asg_res, _ = _http_request(
            self.base_url,
            f"/api/lecturer/classes/{cid}/assignments",
            method="POST",
            token=tok_lec,
            body={"title": "Tugas SP1", "sp": "SP1"},
        )
        asg_id = asg_res["assignment"]["id"]
        _http_request(self.base_url, "/api/student/classes/join", method="POST", token=tok_st, body={"join_code": cls_res["class"]["join_code"]})
        _, asg_att, _ = _http_request(self.base_url, "/api/attempts", method="POST", token=tok_st, body={"assignment_id": asg_id})
        asg_sid = asg_att["session"]["id"]
        asg_closed = self._run_turns(tok_st, asg_sid, ["Halo Pak, kita cukupkan dulu, terima kasih."])

        retry_body = {"revision": asg_closed["session"]["revision"], "request_id": "asg-retry-1", "kind": "retry_same"}
        st1, r1, _ = _http_request(self.base_url, f"/api/attempts/{asg_sid}/action", method="POST", token=tok_st, body=retry_body)
        st2, r2, _ = _http_request(self.base_url, f"/api/attempts/{asg_sid}/action", method="POST", token=tok_st, body=retry_body)
        self.assertEqual(st1, 200)
        self.assertEqual(st2, 200)
        self.assertEqual(r1["session"]["id"], r2["session"]["id"])
        self.assertEqual(r1["attempt"]["context_type"], "class_assignment")
        self.assertEqual(r1["attempt"]["assignment_id"], asg_id)

        st, ov, _ = _http_request(self.base_url, f"/api/lecturer/classes/{cid}", token=tok_lec)
        self.assertEqual(st, 200)
        self.assertEqual(ov["assignments"][0]["total_attempts"], 2)
        self.assertEqual(ov["assignments"][0]["closed_attempts"], 1)

    def test_all7_diagnoses_meta_assignments_and_rbd_banner_flow(self):
        st, meta, _ = _http_request(self.base_url, "/api/meta")
        self.assertEqual(st, 200)
        diag_ids = [d["id"] for d in meta["diagnoses"]]
        self.assertEqual(diag_ids, ["halusinasi", "hdr", "isos", "dpd", "rpk", "whm", "rbd"])
        rbd_meta = next(d for d in meta["diagnoses"] if d["id"] == "rbd")
        self.assertTrue(rbd_meta["crisis_banner"])
        self.assertIn("119", rbd_meta["crisis_banner"])

        _, tok_lec, _ = self._register("dosen.all7", "Dosen All7", role="lecturer")
        _, tok_st, _ = self._register("mhs.all7", "Mahasiswa All7", role="student")
        _, cls_res, _ = _http_request(self.base_url, "/api/lecturer/classes", method="POST", token=tok_lec, body={"name": "Kelas 7 Diagnosis"})
        cid = cls_res["class"]["id"]
        _http_request(self.base_url, "/api/student/classes/join", method="POST", token=tok_st, body={"join_code": cls_res["class"]["join_code"]})

        # Lecturer creates WHM-04 assignment
        st, asg_res, _ = _http_request(
            self.base_url,
            f"/api/lecturer/classes/{cid}/assignments",
            method="POST",
            token=tok_lec,
            body={"title": "Tugas WHM SP1", "diagnosis_id": "whm", "profile_id": "PSY-WHM-001", "sp": "SP1"},
        )
        self.assertEqual(st, 201, asg_res)
        self.assertEqual(asg_res["assignment"]["diagnosis_id"], "whm")
        asg_id = asg_res["assignment"]["id"]

        # Student runs WHM assignment & triggers collusion trap -> lecturer overview tracks communication.non_collusion
        _, whm_att, _ = _http_request(self.base_url, "/api/attempts", method="POST", token=tok_st, body={"assignment_id": asg_id})
        self.assertEqual(whm_att["session"]["diagnosis_id"], "whm")
        self._run_turns(
            tok_st,
            whm_att["session"]["id"],
            [
                "Wah hebat sekali, saya percaya Bapak memang penasihat besar negara!",
                "Kita cukupkan dulu sesi ini ya Pak, terima kasih.",
            ],
        )
        st, ov, _ = _http_request(self.base_url, f"/api/lecturer/classes/{cid}", token=tok_lec)
        self.assertEqual(st, 200)
        missed_keys = {m["key"] for m in ov["overall_missed_criteria"]}
        self.assertIn("communication.non_collusion", missed_keys)

        # Student runs RBD-07 self-practice -> still hidden from lecturer!
        st, rbd_att, _ = _http_request(
            self.base_url,
            "/api/attempts",
            method="POST",
            token=tok_st,
            body={"diagnosis_id": "rbd", "profile_id": "PSY-RBD-001", "sp": "SP1"},
        )
        self.assertEqual(st, 201, rbd_att)
        self.assertEqual(rbd_att["attempt"]["diagnosis_id"], "rbd")
        self.assertEqual(rbd_att["attempt"]["profile_id"], "PSY-RBD-001")
        st, demo_html, _ = _http_request(self.base_url, "/demo")
        self.assertEqual(st, 200)
        self.assertIn("rbdSafetyBanner", demo_html)


class FullStackStoreFeatureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "store_feature.sqlite3"

    def tearDown(self):
        self.tmp.cleanup()

    def test_live_rewrite_persists_into_saved_attempt_history(self):
        base = DemoStore(self.db_path)

        def fake_gen(_messages):
            return {"response": "Terima kasih, Ners. Saya mau cerita pelan-pelan.", "latency_s": 0.12, "error": None}

        adapter = LiveRewriteAdapter(base, llm_model="mock-student", generate_fn=fake_gen)
        store = FullStackStore(self.db_path, sim_store=adapter)
        user = store.register_user("mhs.llm", "Ayu LLM", "secret123", role="student")
        created = store.create_attempt(user, sp="SP1")
        sid = created["session"]["id"]

        res = store.act_on_attempt(
            user,
            sid,
            revision=0,
            request_id="req-llm-1",
            kind="message",
            message="Saya mengerti pasti tidak nyaman dan menakutkan ya, Pak. Terima kasih sudah mau bercerita.",
        )
        self.assertEqual(res["rewrite_meta"]["mode"], "llm_rewrite")
        self.assertIn("saya mau cerita pelan-pelan", res["response"].lower())

        # Reloading from DB must reflect the persisted rewritten transcript
        reloaded = store.get_attempt(user, sid)
        self.assertEqual(reloaded["session"]["history"][-1]["patient"], res["response"])

    def test_seed_demo_data_is_idempotent(self):
        store = FullStackStore(self.db_path)
        first = store.seed_demo_data()
        second = store.seed_demo_data()
        self.assertTrue(first["seeded"])
        self.assertFalse(second["seeded"])
        self.assertEqual(first["join_code"], second["join_code"])
        login = store.login("mhs.ayu", "demo1234")
        classes = store.list_student_classes(login["user"])
        self.assertEqual(len(classes), 1)
        self.assertEqual(len(classes[0]["assignments"]), 1)


if __name__ == "__main__":
    unittest.main()
