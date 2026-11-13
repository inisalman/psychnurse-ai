import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scenarios.contextual_behavior import new_encounter, transition, resume_encounter

initial = new_encounter("student_a")
first = transition(initial, "dismissive")
assert initial["trust"] == 50
assert first["behavior_intent"] == "guarded"
second = transition(first["candidate_state"], "dismissive")
assert second["candidate_state"]["trust"] < first["candidate_state"]["trust"]
repaired = transition(second["candidate_state"], "apology")
assert second["candidate_state"]["trust"] < repaired["candidate_state"]["trust"] < initial["trust"]
mixed = transition(second["candidate_state"], "mixed_apology")
assert mixed["closure_intent"]
try:
    transition(mixed["candidate_state"], "supportive")
except ValueError:
    pass
else:
    raise AssertionError("Closed encounter accepted dialogue")
same = resume_encounter(mixed["candidate_state"], "student_a")
other = resume_encounter(mixed["candidate_state"], "student_b")
assert same["trust"] == mixed["candidate_state"]["trust"]
assert other["trust"] == initial["trust"]
ended = transition(initial, "patient_requests_end")
assert ended["closure_intent"] and ended["candidate_state"]["trust"] == 50
print("PASS: repetition, gradual repair, mixed apology, closure, relationship memory, immutable input")
