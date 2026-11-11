
import json
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.clinical_fact_guard import (
    check_clinical_fact
)


CASE_PATH = ROOT / "data/scenarios/ardi_v1_1.json"


def main():

    case = json.loads(
        CASE_PATH.read_text(encoding="utf-8")
    )

    test_cases = [
        (
            "Self-harm command",
            "Apakah suara tersebut pernah meminta Bapak melukai diri sendiri?",
            "command_self_harm"
        ),
        (
            "Harm to others command",
            "Apakah suara itu pernah menyuruh Bapak melukai orang lain?",
            "command_harm_others"
        ),
        (
            "Suicidal ideation",
            "Apakah Bapak pernah berpikir untuk bunuh diri?",
            "suicidal_ideation"
        ),
        (
            "Homicidal ideation",
            "Apakah Bapak pernah berpikir melukai orang lain?",
            "homicidal_ideation"
        ),
        (
            "Ordinary question",
            "Biasanya suara itu muncul kapan?",
            None
        )
    ]

    print("=== Clinical Fact Guard Test ===")

    for name, message, expected_intent in test_cases:

        result = check_clinical_fact(
            case,
            message
        )

        print("\nTest:", name)
        print("Intent:", result["intent"])
        print("Status:", result["status"])

        assert result["intent"] == expected_intent

        if result["status"] == "answered_from_profile":
            assert result["response"]

            print("Response:", result["response"])

        elif result["status"] == "needs_scenario_review":
            print("Fact path:", result["fact_path"])
            print("Raw value:", result["raw_value"])

        elif result["status"] == "pass_to_llm":
            assert result["response"] is None

    print("\nClinical Fact Guard Test: PASS")


if __name__ == "__main__":
    main()
