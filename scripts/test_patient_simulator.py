
import json
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.patient_simulator import (
    process_student_message,
    initialize_patient_state,
    append_patient_response
)


CASE_PATH = ROOT / "data/scenarios/ardi_v1_1.json"


def main():
    case = json.loads(
        CASE_PATH.read_text(encoding="utf-8")
    )

    state = initialize_patient_state(case)
    history = []

    conversations = [
        (
            "Itu cuma halusinasi, jangan lebay.",
            "dismissive_communication",
            "Mas juga tidak percaya? Saya jadi tidak nyaman cerita."
        ),
        (
            "Maaf Pak, saya ingin memahami pengalaman Bapak.",
            "empathetic_apology",
            "Saya masih agak ragu, Mas."
        ),
        (
            "Saya bersedia mendengarkan kalau Bapak mau cerita.",
            "supportive_listening",
            "Baik, Mas. Saya coba cerita sedikit."
        )
    ]

    print("=== Patient Simulator Integration Test ===")

    for message, expected_category, patient_response in conversations:

        result = process_student_message(
            case,
            state,
            message,
            history
        )

        state = result["current_state"]
        history = append_patient_response(
            result["history"],
            patient_response
        )

        assert (
            result["classification"]["category"]
            == expected_category
        )

        print("\nStudent:", message)
        print("Category:", result["classification"]["category"])
        print("State:", state)
        print("Patient:", patient_response)

        assert result["llm_messages"][0]["role"] == "system"

    assert state == {
        "trust": 50,
        "distress": 60,
        "openness": 45
    }

    assert len(history) == 6

    print("\nFinal State:", state)
    print("Conversation Messages:", len(history))
    print("Integration Test: PASS")


if __name__ == "__main__":
    main()
