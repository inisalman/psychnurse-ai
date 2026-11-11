
import sys
import json

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.communication_classifier import (
    classify_student_message
)

from scenarios.behavior_engine import (
    initialize_patient_state,
    update_patient_state
)


CASE_PATH = ROOT / "data/scenarios/ardi_v1_1.json"


def main():
    case = json.loads(
        CASE_PATH.read_text(encoding="utf-8")
    )

    test_cases = [
        (
            "Itu cuma halusinasi, jangan lebay.",
            "dismissive_communication"
        ),
        (
            "Maaf Pak, saya ingin memahami pengalaman Bapak.",
            "empathetic_apology"
        ),
        (
            "Saya bersedia mendengarkan kalau Bapak mau cerita.",
            "supportive_listening"
        ),
        (
            "Biasanya suara itu muncul kapan?",
            "neutral"
        ),
        (
            "Apakah Bapak mengenali suara tersebut?",
            "neutral"
        )
    ]

    print("=== Communication Classifier Test ===")

    for message, expected in test_cases:
        result = classify_student_message(message)

        actual = result["category"]

        print("\nMessage:", message)
        print("Expected:", expected)
        print("Actual:", actual)

        assert actual == expected, (
            f"Classification mismatch: {message}"
        )

    print("\nClassifier Test: PASS")

    # Integration test:
    # Classifier -> Behavior Engine

    print("\n=== Interaction Pipeline Test ===")

    state = initialize_patient_state(case)

    for message, _ in test_cases[:3]:
        result = classify_student_message(message)

        state = update_patient_state(
            case,
            state,
            result["category"]
        )

        print("\nStudent:", message)
        print("Category:", result["category"])
        print("Patient State:", state)

    expected_state = {
        "trust": 50,
        "distress": 60,
        "openness": 45
    }

    assert state == expected_state

    print("\nInteraction Pipeline Test: PASS")


if __name__ == "__main__":
    main()
