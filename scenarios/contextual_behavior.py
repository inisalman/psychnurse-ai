"""Prototype rules for developer review; events must be classified externally."""

from copy import deepcopy


def new_encounter(learner_id, relationship=None):
    if not learner_id:
        raise ValueError("learner_id required")
    return {
        "learner_id": learner_id,
        "lifecycle": "active",
        "trust": relationship["trust"] if relationship else 50,
        "openness": relationship["openness"] if relationship else 40,
        "distress": relationship.get("distress", 60) if relationship else 60,
        "dismissals": relationship["dismissals"] if relationship else 0,
        "repair_steps": 0,
    }


def transition(encounter, event):
    if encounter["lifecycle"] != "active":
        raise ValueError("Start a new encounter before sending another event")
    if event not in {"neutral", "supportive", "apology", "dismissive", "mixed_apology", "patient_requests_end"}:
        raise ValueError("Unknown event")
    state = deepcopy(encounter)
    if event in {"dismissive", "mixed_apology"}:
        state["dismissals"] += 1
        state["repair_steps"] = 0
        penalty = 10 if state["dismissals"] == 1 else 15
        state["trust"] -= penalty
        state["openness"] -= penalty
        state["distress"] = min(100, state.get("distress", 60) + penalty)
    elif event in {"apology", "supportive"}:
        state["repair_steps"] += 1
        state["trust"] += 3
        state["openness"] += 2
        state["distress"] = max(0, state.get("distress", 60) - 2)
    state["trust"] = max(0, min(100, state["trust"]))
    state["openness"] = max(0, min(100, state["openness"]))
    close = event == "patient_requests_end" or (state["dismissals"] >= 3 and state["openness"] <= 10)
    if close:
        state["lifecycle"] = "closed"
    intent = "end_session" if close else "guarded" if state["openness"] <= 30 else "cautious" if state["openness"] < 60 else "open"
    return {"candidate_state": state, "behavior_intent": intent,
            "closure_intent": close, "rule_version": "prototype_v1_pending_review"}


def resume_encounter(previous, learner_id):
    if previous["lifecycle"] != "closed":
        raise ValueError("Previous encounter must be closed")
    # Same-learner memory persists; another learner starts a separate relationship.
    relationship = previous if previous["learner_id"] == learner_id else None
    return new_encounter(learner_id, relationship)
