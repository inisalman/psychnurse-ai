"""Unit and HTTP integration tests for the full-stack student/lecturer portal."""

import io
import json
import sys
import tempfile
import unittest
from email.parser import BytesParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app_portal import make_portal_handler
from scenarios.portal_store import (
    AuthError,
    ForbiddenError,
    NotFoundError,
    PortalStore,
    ValidationError,
)


class PortalStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = PortalStore(Path(self.tmp.name) / "portal.sqlite3")
        self.student_a = self.store.register_user("a@kampus.ac.id", "sandi1234", "Mahasiswa A", "student")
        self.student_b = self.store.register_user("b@kampus.ac.id", "sandi1234", "Mahasiswa B", "student")
        self.lecturer_1 = self.store.register_user("dosen1@kampus.ac.id", "sandi1234", "Ns. Dosen Satu", "lecturer")
        self.lecturer_2 = self.store.register_user("dosen2@kampus.ac.id", "sandi1234", "Ns. Dosen Dua", "lecturer")

    def tearDown(self):
        self.tmp.cleanup()

    def _run_short_sp1_and_close(self, user, session_id, revision=0, include_practice=False):
        seq = 0
        rev = revision
        messages = [
            "Selamat pagi Pak, apa yang Bapak dengar?",
            "Kalau suara itu datang, katakan dengan tegas: pergi, saya tidak mau dengar.",
            "Mau kita coba sekarang?",
        ]
        if include_practice:
            messages.extend([
                "Silakan coba katakan sekarang.",
                "Bagaimana rasanya setelah Bapak mengatakannya?",
            ])
        messages.append("Kita akhiri sesi dulu, terima kasih.")

        res = None
        for msg in messages:
            seq += 1
            res = self.store.act_on_attempt(user, session_id, rev, f"req-{seq}", "message", msg)
            rev = res["session"]["revision"]
        return res

    def test_auth_register_login_logout_and_validation(self):
        with self.assertRaises(ValidationError):
            self.store.register_user("bukan-email", "sandi1234", "Nama", "student")
        with self.assertRaises(ValidationError):
            self.store.register_user("baru@kampus.ac.id", "pendek", "Nama", "student")
        with self.assertRaises(ValidationError):
            self.store.register_user("a@kampus.ac.id", "sandi1234", "Duplikat", "student")
        with self.assertRaises(AuthError):
            self.store.login_user("a@kampus.ac.id", "salah-sandi")

        user, token = self.store.login_user("A@KAMPUS.AC.ID", "sandi1234")
        self.assertEqual(user["id"], self.student_a["id"])
        self.assertEqual(self.store.authenticate(token)["email"], "a@kampus.ac.id")
        self.store.logout(token)
        self.assertIsNone(self.store.authenticate(token))

    def test_student_private_history_isolation_and_retry(self):
        started = self.store.start_attempt(self.student_a, sp="SP1", variation="standard")
        sid = started["session"]["id"]
        self.assertEqual(started["meta"]["context_type"], "independent")

        closed = self._run_short_sp1_and_close(self.student_a, sid, include_practice=True)
        self.assertEqual(closed["session"]["state"]["lifecycle"], "closed")
        self.assertIn("debrief", closed)

        # Student A can list & inspect own attempt
        mine = self.store.list_my_attempts(self.student_a)
        self.assertEqual(len(mine), 1)
        self.assertEqual(mine[0]["session_id"], sid)
        self.assertTrue(mine[0]["has_debrief"])

        # Student B cannot read or act on Student A's attempt
        with self.assertRaises(ForbiddenError):
            self.store.get_attempt(self.student_b, sid)
        with self.assertRaises(ForbiddenError):
            self.store.act_on_attempt(self.student_b, sid, closed["session"]["revision"], "hack-1", "retry_same")
        self.assertEqual(self.store.list_my_attempts(self.student_b), [])

        # Retry preserves private independent scope on new session
        retried = self.store.act_on_attempt(self.student_a, sid, closed["session"]["revision"], "retry-1", "retry_same")
        new_sid = retried["session"]["id"]
        self.assertNotEqual(new_sid, sid)
        self.assertEqual(retried["meta"]["context_type"], "independent")
        self.assertIsNone(retried["meta"]["class_id"])
        self.assertEqual(len(self.store.list_my_attempts(self.student_a)), 2)

    def test_joining_class_never_exposes_independent_attempts_to_lecturer(self):
        # 1. Student A does private independent practice BEFORE joining class
        ind_before = self.store.start_attempt(self.student_a, sp="SP1")
        self._run_short_sp1_and_close(self.student_a, ind_before["session"]["id"], include_practice=False)

        # 2. Lecturer 1 creates class and SP1 assignment
        cls = self.store.create_class(self.lecturer_1, "Keperawatan Jiwa A", "Ganjil 2026/2027")
        asg = self.store.create_assignment(self.lecturer_1, cls["id"], "Tugas SP1 Ardi", sp="SP1")

        # 3. Student A joins class
        joined = self.store.join_class(self.student_a, cls["join_code"])
        self.assertEqual(joined["class_info"]["id"], cls["id"])
        self.assertIn("pribadi", joined["privacy_notice"].lower())

        # 4. Student A does ANOTHER private independent practice AFTER joining class
        ind_after = self.store.start_attempt(self.student_a, sp="SP1")
        self._run_short_sp1_and_close(self.student_a, ind_after["session"]["id"], include_practice=True)

        # 5. Lecturer 1 CANNOT access either independent attempt directly
        for private_sid in (ind_before["session"]["id"], ind_after["session"]["id"]):
            with self.assertRaises(ForbiddenError):
                self.store.get_attempt(self.lecturer_1, private_sid)

        # 6. Assignment report MUST show 0 attempts and 0 started students despite 2 private SP1 runs
        report_empty = self.store.get_assignment_report(self.lecturer_1, asg["id"])
        self.assertEqual(report_empty["summary"]["enrolled_students_count"], 1)
        self.assertEqual(report_empty["summary"]["students_started_count"], 0)
        self.assertEqual(report_empty["summary"]["students_closed_count"], 0)
        self.assertEqual(report_empty["summary"]["total_attempts_count"], 0)
        self.assertEqual(report_empty["attempts"], [])
        self.assertEqual(report_empty["missed_criteria_patterns"], [])

        # 7. Now Student A completes an attempt under the assignment (skipping practice)
        asg_start = self.store.start_attempt(self.student_a, assignment_id=asg["id"])
        asg_sid = asg_start["session"]["id"]
        self.assertEqual(asg_start["meta"]["context_type"], "assignment")
        self.assertEqual(asg_start["meta"]["class_id"], cls["id"])
        self.assertEqual(asg_start["meta"]["assignment_id"], asg["id"])
        asg_closed = self._run_short_sp1_and_close(self.student_a, asg_sid, include_practice=False)

        # 8. Lecturer 1 CAN inspect the assignment attempt and sees real missed criteria
        detail = self.store.get_attempt(self.lecturer_1, asg_sid)
        self.assertEqual(detail["session"]["id"], asg_sid)
        self.assertEqual(detail["student"]["full_name"], "Mahasiswa A")

        report = self.store.get_assignment_report(self.lecturer_1, asg["id"])
        self.assertEqual(report["summary"]["students_started_count"], 1)
        self.assertEqual(report["summary"]["students_closed_count"], 1)
        self.assertEqual(report["summary"]["total_attempts_count"], 1)
        missed_keys = {p["key"] for p in report["missed_criteria_patterns"]}
        self.assertIn("sp_execution.practice", missed_keys)

        # 9. Retry on assignment attempt stays linked to the same assignment
        asg_retry = self.store.act_on_attempt(
            self.student_a, asg_sid, asg_closed["session"]["revision"], "asg-retry-1", "retry_same"
        )
        self.assertEqual(asg_retry["meta"]["context_type"], "assignment")
        self.assertEqual(asg_retry["meta"]["assignment_id"], asg["id"])

        # 10. Lecturer 2 (different lecturer) is strictly blocked from Lecturer 1's class/report/attempt
        with self.assertRaises(ForbiddenError):
            self.store.create_assignment(self.lecturer_2, cls["id"], "Ilegal", sp="SP1")
        with self.assertRaises(ForbiddenError):
            self.store.get_assignment_report(self.lecturer_2, asg["id"])
        with self.assertRaises(ForbiddenError):
            self.store.get_attempt(self.lecturer_2, asg_sid)

        # 11. Unenrolled Student B cannot start an attempt on Lecturer 1's assignment
        with self.assertRaises(ForbiddenError):
            self.store.start_attempt(self.student_b, assignment_id=asg["id"])


class _InMemorySocket:
    """Minimal socket adapter so BaseHTTPRequestHandler can be tested without binding TCP ports."""

    def __init__(self, request_bytes: bytes):
        self._rfile = io.BytesIO(request_bytes)
        self._wfile = io.BytesIO()

    def makefile(self, mode, *args, **kwargs):
        return self._rfile if "r" in mode else self._wfile

    def sendall(self, data: bytes):
        self._wfile.write(data)

    def close(self):
        pass

    @property
    def raw_response(self) -> bytes:
        return self._wfile.getvalue()


class PortalHttpIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.portal = PortalStore(Path(self.tmp.name) / "http_portal.sqlite3")
        self.handler_cls = make_portal_handler(self.portal)

    def tearDown(self):
        self.tmp.cleanup()

    def _req(self, method, path, body=None, cookie=None):
        headers = {"Host": "127.0.0.1:8766"}
        payload = b""
        if cookie:
            headers["Cookie"] = cookie
        if body is not None:
            payload = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(payload))
            headers["Origin"] = "http://127.0.0.1:8766"
        head = f"{method} {path} HTTP/1.1\r\n" + "".join(f"{k}: {v}\r\n" for k, v in headers.items()) + "\r\n"
        sock = _InMemorySocket(head.encode("utf-8") + payload)
        self.handler_cls(sock, ("127.0.0.1", 0), None)
        raw = sock.raw_response
        header_blob, _, body_blob = raw.partition(b"\r\n\r\n")
        status_line, _, header_lines = header_blob.partition(b"\r\n")
        status = int(status_line.decode("ascii").split(" ", 2)[1])
        parsed_headers = BytesParser().parsebytes(header_lines)
        set_cookie = parsed_headers.get("Set-Cookie")
        text = body_blob.decode("utf-8")
        ctype = parsed_headers.get("Content-Type", "")
        parsed = json.loads(text) if ctype.startswith("application/json") else text
        return status, parsed, set_cookie

    def _cookie_pair(self, set_cookie_header):
        return set_cookie_header.split(";", 1)[0]

    def test_http_end_to_end_auth_privacy_and_class_workflow(self):
        # Portal HTML loads cleanly
        status, html, _ = self._req("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("PsychNurse AI", html)

        # Unauthenticated GET /api/attempts rejected with 401
        status, _, _ = self._req("GET", "/api/attempts")
        self.assertEqual(status, 401)

        # Register lecturer & student via HTTP
        status, _, lect_sc = self._req(
            "POST",
            "/api/auth/register",
            {"email": "lect@kampus.ac.id", "password": "password123", "full_name": "Ns. Rina", "role": "lecturer"},
        )
        self.assertEqual(status, 201)
        lect_cookie = self._cookie_pair(lect_sc)

        status, _, stud_sc = self._req(
            "POST",
            "/api/auth/register",
            {"email": "stud@kampus.ac.id", "password": "password123", "full_name": "Budi Mahasiswa", "role": "student"},
        )
        self.assertEqual(status, 201)
        stud_cookie = self._cookie_pair(stud_sc)

        # Student creates independent attempt
        status, ind, _ = self._req("POST", "/api/attempts", {"sp": "SP1", "variation": "standard"}, cookie=stud_cookie)
        self.assertEqual(status, 201)
        ind_sid = ind["session"]["id"]

        # Lecturer creates class & assignment
        status, cls_res, _ = self._req("POST", "/api/lecturer/classes", {"name": "Jiwa B", "term": "2026"}, cookie=lect_cookie)
        self.assertEqual(status, 201)
        cls = cls_res["class_info"]

        status, asg_res, _ = self._req(
            "POST",
            f"/api/lecturer/classes/{cls['id']}/assignments",
            {"title": "Latihan SP1", "sp": "SP1", "variation": "standard"},
            cookie=lect_cookie,
        )
        self.assertEqual(status, 201)
        asg = asg_res["assignment"]

        # Student joins class
        status, join_res, _ = self._req("POST", "/api/student/classes/join", {"join_code": cls["join_code"]}, cookie=stud_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(join_res["class_info"]["id"], cls["id"])

        # Lecturer trying to inspect student's private independent attempt gets 403
        status, err, _ = self._req("GET", f"/api/attempts/{ind_sid}", cookie=lect_cookie)
        self.assertEqual(status, 403)
        self.assertIn("pribadi", err["error"].lower())

        # Student cannot hit lecturer class creation endpoint (403)
        status, _, _ = self._req("POST", "/api/lecturer/classes", {"name": "Tidak Boleh"}, cookie=stud_cookie)
        self.assertEqual(status, 403)

        # Student starts assignment attempt, sends 1 turn + closes
        status, asg_att, _ = self._req("POST", "/api/attempts", {"assignment_id": asg["id"]}, cookie=stud_cookie)
        self.assertEqual(status, 201)
        asg_sid = asg_att["session"]["id"]

        status, t1, _ = self._req(
            "POST",
            f"/api/attempts/{asg_sid}/action",
            {"revision": 0, "request_id": "r1", "kind": "message", "message": "Apa yang Bapak dengar?"},
            cookie=stud_cookie,
        )
        self.assertEqual(status, 200)
        self.assertIn("memanggil nama saya", t1["response"])

        status, t2, _ = self._req(
            "POST",
            f"/api/attempts/{asg_sid}/action",
            {"revision": 1, "request_id": "r2", "kind": "message", "message": "Kita akhiri sesi dulu, terima kasih."},
            cookie=stud_cookie,
        )
        self.assertEqual(status, 200)
        self.assertEqual(t2["session"]["state"]["lifecycle"], "closed")
        self.assertIn("debrief", t2)

        # Lecturer report reflects ONLY the 1 assignment attempt
        status, report, _ = self._req("GET", f"/api/lecturer/assignments/{asg['id']}/report", cookie=lect_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(report["summary"]["total_attempts_count"], 1)
        self.assertEqual(report["summary"]["students_closed_count"], 1)
        self.assertTrue(len(report["missed_criteria_patterns"]) >= 1)

        # Lecturer can open detail of that assignment attempt
        status, detail, _ = self._req("GET", f"/api/attempts/{asg_sid}", cookie=lect_cookie)
        self.assertEqual(status, 200)
        self.assertEqual(detail["student"]["full_name"], "Budi Mahasiswa")

        # Logout clears access
        status, _, _ = self._req("POST", "/api/auth/logout", {}, cookie=stud_cookie)
        self.assertEqual(status, 200)
        status, _, _ = self._req("GET", "/api/attempts", cookie=stud_cookie)
        self.assertEqual(status, 401)


if __name__ == "__main__":
    unittest.main(verbosity=2)
