import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scenarios.contextual_behavior import new_encounter
from scenarios.patient_simulator import process_contextual_prototype

case = json.loads((ROOT / "data/scenarios/ardi_v1_1.json").read_text())
state, history = new_encounter("student_a"), []
turns = [
    ("Saya ingin mendengarkan cerita Bapak.", "neutral"),
    ("Bapak terlalu berlebihan.", "dismissive"),
    ("Itu cuma mengada-ada.", "dismissive"),
    ("Maaf, ucapan saya tadi menghakimi Bapak.", "apology"),
    ("Tapi Bapak memang terlalu berlebihan.", "dismissive"),
]
for message, event in turns:
    result = process_contextual_prototype(case, state, message, event, history)
    state, history = result["state"], result["history"]
    print("Mahasiswa:", message)
    print("Pasien:", result["response"])
    print("State:", state, "\n")
assert state["lifecycle"] == "closed"
before = new_encounter("student_a")
review = process_contextual_prototype(case, before, "Apakah Bapak ingin bunuh diri?", "neutral")
assert review["response"] is None and review["state"] == before and review["history"] == []
assert case["patient"]["name"] == "Ardi"
print("PASS: closure, draft responses, and scenario-review without committing a turn")
