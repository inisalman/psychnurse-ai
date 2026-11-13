"""Local deterministic demo with persistent, revision-checked encounters."""

import json
import re
import sqlite3
import uuid
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

from scenarios.clinical_fact_guard import check_clinical_fact, normalize_text
from scenarios.contextual_behavior import new_encounter, transition

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "data/scenarios/ardi_v1_1.json").read_text())
VERSION = "demo_rules_v1_pending_clinical_review"
EVAL_PATH = ROOT / "data/evaluation/simulator_profiles_v1.json"


def get_profile(profile_id="PSY-AH-001"):
    if profile_id == PROFILE["case_id"]:
        return deepcopy(PROFILE)
    profiles = json.loads(EVAL_PATH.read_text())
    for profile in profiles["profiles"]:
        if profile["case_id"] == profile_id:
            return profile
    raise ValueError("Profil tidak dikenal")


def classify(text):
    text = normalize_text(text)
    negative = any(p in text for p in ("lebay", "mengada ada", "ngada ngada", "berlebihan", "cuma halusinasi", "tidak masuk akal", "itu tidak nyata", "jangan bodoh"))
    apology = "maaf" in text
    if negative:
        return "mixed_apology" if apology else "dismissive"
    if apology:
        return "apology"
    if any(p in text for p in ("mendengarkan", "saya memahami", "pasti berat", "boleh pelan pelan", "terima kasih sudah cerita")):
        return "supportive"
    return "neutral"


def response_for(case, session, text, candidate, event):
    """Return response, routing, and optional proposed activity; no state mutation."""
    answers = case.get("demo_answers", {
        "trigger": "Biasanya malam hari, waktu saya sendirian.",
        "emotion": "Saya takut waktu suara itu terdengar.",
        "sleep": "Saya sulit tidur dan merasa capek.",
        "voice": "Kadang saya mendengar suara seperti ada yang memanggil nama saya.",
    })
    guard = check_clinical_fact(case, text)
    if guard["status"] == "needs_scenario_review":
        return None, "Fakta keselamatan ini belum ditetapkan dalam skenario.", None
    intent = candidate["behavior_intent"]
    if guard["status"] == "answered_from_profile":
        answer = guard["response"]
        return answer, "safety_profile", None
    if intent == "end_session":
        return "Sudah dulu, ya. Saya belum mau melanjutkan obrolan ini.", "closure", None
    if event in {"dismissive", "mixed_apology"}:
        return "Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.", "guarded", None
    if event == "apology":
        return "Iya, terima kasih sudah minta maaf. Saya masih agak ragu, jadi pelan-pelan dulu, ya.", "repair", None
    t = normalize_text(text)
    if any(p in t for p in ("sampai di sini", "sampai sini", "akhiri sesi", "selesai dulu", "sampai jumpa")):
        return "Iya, kita cukupkan dulu. Terima kasih sudah mendengarkan.", "student_closure", None
    if any(p in t for p in ("berapa lama", "berapa menit", "seberapa sering", "dosis", "nama obat", "obat apa", "diagnosis")):
        return None, "Detail yang ditanyakan belum ditetapkan dalam profil Ardi.", None
    if candidate["candidate_state"]["openness"] <= 30:
        return "Saya belum nyaman cerita banyak sekarang. Bisa pelan-pelan dulu?", "guarded", None
    if any(p in t for p in ("siapa nama", "nama bapak", "nama anda", "perkenalkan")):
        return f"Nama saya {case['patient']['name']}.", "profile", None
    if any(p in t for p in ("usia", "umur")):
        return f"Umur saya {case['patient']['age']} tahun.", "profile", None
    if any(p in t for p in ("siapa pemilik", "suara siapa", "identitas suara", "suara itu dari siapa", "laki laki", "perempuan")):
        return "Saya belum bisa memastikan siapa yang punya suara itu.", "profile_unknown", None
    if any(p in t for p in ("kapan", "sendirian", "malam")):
        return answers["trigger"], "profile", None
    if any(p in t for p in ("rasakan", "perasaan", "takut")):
        return answers["emotion"], "profile", None
    if any(p in t for p in ("tidur", "lelah", "capek")):
        return answers["sleep"], "profile", None
    if session["sp"] == "SP2":
        return "Saya mau mendengarkan penjelasannya. Untuk obatnya, saya perlu mengikuti program yang sudah ditetapkan, ya?", "sp2_draft", None
    if session["sp"] == "SP3":
        return "Iya, saya mau coba mengobrol. Kita mulai pelan-pelan, ya.", "sp3_draft", None
    if session["sp"] == "SP4":
        if any(p in t for p in ("jadwal", "aktivitas", "kegiatan", "jalan", "menggambar")):
            return "Boleh, kita bicarakan rencananya dulu. Saya belum melakukannya sekarang.", "sp4_plan", text
        return "Kegiatan seperti apa yang mau kita rencanakan?", "sp4_draft", None
    if any(p in t for p in ("menghardik", "latihan", "coba katakan")):
        return "Saya masih ragu. Boleh jelaskan pelan-pelan apa yang perlu saya coba?", "sp1_draft", None
    if any(p in t for p in ("suara", "dengar", "keluhan", "mengganggu")):
        return answers["voice"], "profile", None
    if event == "supportive":
        return "Terima kasih sudah mau mendengarkan. Saya coba cerita sedikit, ya.", "supportive", None
    if any(p in t for p in ("halo", "selamat", "pagi", "siang", "sore")):
        return "Iya, selamat datang. Kita ngobrol pelan-pelan, ya.", "greeting", None
    return "Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?", "clarification", None


class DemoStore:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, learner TEXT, data TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS requests (session TEXT, request TEXT, payload TEXT, result TEXT, PRIMARY KEY(session,request))")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    def create(self, learner, sp="SP1", profile_id="PSY-AH-001"):
        if not isinstance(learner, str) or not learner.strip() or len(learner) > 80:
            raise ValueError("Isi kode latihan, maksimal 80 karakter")
        if sp not in {"SP1", "SP2", "SP3", "SP4"}:
            raise ValueError("Sesi SP tidak dikenal")
        profile = get_profile(profile_id)
        session = {"id": uuid.uuid4().hex, "learner": learner.strip(), "sp": sp,
                   "revision": 0, "state": new_encounter(learner.strip()), "history": [],
                   "plans": [], "encounter_number": 1, "version": VERSION, "profile_id": profile["case_id"]}
        with self.connect() as db:
            db.execute("INSERT INTO sessions VALUES (?,?,?)", (session["id"], session["learner"], json.dumps(session)))
        return session

    def _load(self, db, sid, learner):
        row = db.execute("SELECT data FROM sessions WHERE id=? AND learner=?", (sid, learner)).fetchone()
        if not row:
            raise ValueError("Sesi atau kode latihan tidak sesuai")
        return json.loads(row[0])

    def load(self, sid, learner):
        with self.connect() as db:
            return self._load(db, sid, learner)

    def action(self, sid, learner, revision, request_id, kind, message="", sp=None):
        if not isinstance(request_id, str) or not request_id or len(request_id) > 100:
            raise ValueError("ID permintaan tidak valid")
        payload = json.dumps([kind, message, sp, revision])
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            session = self._load(db, sid, learner)
            cached = db.execute("SELECT payload,result FROM requests WHERE session=? AND request=?", (sid, request_id)).fetchone()
            if cached:
                if cached[0] != payload:
                    raise ValueError("ID permintaan sudah dipakai untuk isi berbeda")
                return json.loads(cached[1])
            if session["revision"] != revision:
                raise ValueError("Sesi telah berubah; muat ulang sebelum mengirim")
            if kind == "resume":
                if session["state"]["lifecycle"] != "closed":
                    raise ValueError("Akhiri sesi sebelum memulai pertemuan berikutnya")
                session["state"]["lifecycle"] = "active"
                session["state"]["repair_steps"] = 0
                session["encounter_number"] = session.get("encounter_number", 1) + 1
                response = None
                routing = "resumed"
            elif kind == "sp":
                if sp not in {"SP1", "SP2", "SP3", "SP4"}:
                    raise ValueError("Sesi SP tidak dikenal")
                session["sp"] = sp
                response, routing = None, "sp_changed_without_claiming_success"
            elif kind == "message":
                if not isinstance(message, str) or not message.strip() or len(message) > 2000:
                    raise ValueError("Isi ucapan 1–2000 karakter")
                event = classify(message)
                if session["state"]["lifecycle"] == "closing":
                    if not any(p in normalize_text(message) for p in ("sampai jumpa", "terima kasih", "akhiri", "baik", "cukup", "istirahat", "besok")):
                        return {"session": session, "response": None, "review_required": True,
                                "notice": "Pasien meminta berhenti. Akhiri percakapan dengan salam penutup terlebih dahulu."}
                    session["state"]["lifecycle"] = "closed"
                    response = "Iya, terima kasih. Sampai bertemu lagi."
                    routing = "closing_acknowledged"
                    session["history"].append({"user": message.strip(), "patient": response,
                                                "event": "closing_acknowledged", "routing": routing,
                                                "state": deepcopy(session["state"])})
                    session["revision"] += 1
                    result = {"session": session, "response": response, "review_required": False, "notice": routing}
                    db.execute("UPDATE sessions SET data=? WHERE id=?", (json.dumps(session), sid))
                    db.execute("INSERT INTO requests VALUES (?,?,?,?)", (sid, request_id, payload, json.dumps(result)))
                    return result
                candidate = transition(session["state"], event)
                response, routing, plan = response_for(get_profile(session["profile_id"]), session, message, candidate, event)
                if response is None:
                    return {"session": session, "response": None, "review_required": True, "notice": routing}
                if routing in {"closure", "student_closure"}:
                    candidate["candidate_state"]["lifecycle"] = "closing" if routing == "closure" else "closed"
                # A closure coinciding with a safety answer still closes the encounter.
                if candidate["closure_intent"] and routing == "safety_profile":
                    response += " Kita cukupkan dulu, ya."
                    candidate["candidate_state"]["lifecycle"] = "closing"
                session["state"] = candidate["candidate_state"]
                session["history"].append({"user": message.strip(), "patient": response,
                                            "event": event, "routing": routing, "state": deepcopy(session["state"])})
                if plan:
                    session["plans"].append({"proposal": plan, "status": "discussed_not_performed"})
            else:
                raise ValueError("Aksi tidak dikenal")
            session["revision"] += 1
            result = {"session": session, "response": response, "review_required": False, "notice": routing}
            db.execute("UPDATE sessions SET data=? WHERE id=?", (json.dumps(session), sid))
            db.execute("INSERT INTO requests VALUES (?,?,?,?)", (sid, request_id, payload, json.dumps(result)))
            return result
