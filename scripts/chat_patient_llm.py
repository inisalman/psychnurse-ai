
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

from scenarios.patient_llm import PatientLLM


CASE_PATH = ROOT / "data/scenarios/ardi_v1_1.json"


def main():

    case = json.loads(
        CASE_PATH.read_text(encoding="utf-8")
    )

    # Initialize patient
    state = initialize_patient_state(case)
    history = []

    # Load actual Qwen + LoRA
    llm = PatientLLM()

    print("\n================================")
    print("     PsychNurse AI Simulator")
    print("================================")
    print("Patient:", case["patient"]["name"])
    print("Type 'exit' to end simulation.\n")

    while True:

        message = input("Mahasiswa: ").strip()

        if message.lower() in ("exit", "quit"):
            print("\nSimulation ended.")
            break

        if not message:
            continue

        # Process student message
        result = process_student_message(
            case,
            state,
            message,
            history
        )

        state = result["current_state"]

        # Generate actual patient response
        response = llm.generate_response(
            result["llm_messages"]
        )

        # Update conversation history
        history = append_patient_response(
            result["history"],
            response
        )

        print("\nArdi:", response)

        # Debug information
        print("\n[DEBUG]")
        print(
            "Communication:",
            result["classification"]["category"]
        )
        print("Patient state:", state)
        print("-" * 35)


if __name__ == "__main__":
    main()
