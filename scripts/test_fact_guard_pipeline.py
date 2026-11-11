
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.patient_simulator import (
    initialize_patient_state,
    process_student_message,
)


CASE_PATH = ROOT / "data/scenarios/ardi_v1_1.json"


def main():
    case = json.loads(
        CASE_PATH.read_text(encoding="utf-8")
    )

    state = initialize_patient_state(case)

    print("=== Clinical Fact Guard Pipeline Test ===")

    # TEST 1: Known clinical fact
    result = process_student_message(
        case,
        state,
        "Apakah suara itu menyuruh Bapak melukai diri?",
        []
    )

    print("\nTest 1: Known Clinical Fact")
    print("Mode:", result["response_mode"])
    print("Response:", result["direct_response"])

    assert result["response_mode"] == "answered_from_profile"
    assert result["direct_response"] is not None
    assert result["llm_messages"] is None

    # TEST 2: Unassessed clinical fact
    result = process_student_message(
        case,
        state,
        "Apakah Bapak pernah berpikir untuk bunuh diri?",
        []
    )

    print("\nTest 2: Unassessed Clinical Fact")
    print("Mode:", result["response_mode"])
    print("Review required:", result["review_required"])

    assert result["response_mode"] == "needs_scenario_review"
    assert result["review_required"] is True
    assert result["llm_messages"] is None

    # TEST 3: Ordinary conversation
    result = process_student_message(
        case,
        state,
        "Bagaimana keadaan Bapak hari ini?",
        []
    )

    print("\nTest 3: Ordinary Conversation")
    print("Mode:", result["response_mode"])
    print("LLM available:", result["llm_messages"] is not None)

    assert result["response_mode"] == "pass_to_llm"
    assert result["llm_messages"][0]["role"] == "system"

    print("\nClinical Fact Guard Pipeline: PASS")


if __name__ == "__main__":
    main()
