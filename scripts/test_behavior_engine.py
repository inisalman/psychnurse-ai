
import json
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.behavior_engine import (
    initialize_patient_state,
    update_patient_state,
    get_state_changes
)


CASE_PATH = ROOT / "data/scenarios/ardi_v1_1.json"


def main():
    case = json.loads(
        CASE_PATH.read_text(encoding="utf-8")
    )

    print("=== PsychNurse AI Behavior Engine ===")

    state = initialize_patient_state(case)

    print("\nInitial State:")
    print(state)

    # Scenario 1: Mahasiswa meremehkan pasien
    previous = state.copy()

    state = update_patient_state(
        case,
        state,
        "dismissive_communication"
    )

    print("\nAfter Dismissive Communication:")
    print(state)
    print("Changes:", get_state_changes(previous, state))

    # Scenario 2: Mahasiswa meminta maaf
    previous = state.copy()

    state = update_patient_state(
        case,
        state,
        "empathetic_apology"
    )

    print("\nAfter Empathetic Apology:")
    print(state)
    print("Changes:", get_state_changes(previous, state))

    # Scenario 3: Mahasiswa mendengarkan
    previous = state.copy()

    state = update_patient_state(
        case,
        state,
        "supportive_listening"
    )

    print("\nAfter Supportive Listening:")
    print(state)
    print("Changes:", get_state_changes(previous, state))

    assert state == {
        "trust": 50,
        "distress": 60,
        "openness": 45
    }

    print("\nBehavior Engine Test: PASS")


if __name__ == "__main__":
    main()
