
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

from scenarios.response_validator import validate_patient_response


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


        # Route response through Clinical Fact Guard
        mode = result["response_mode"]

        if mode == "answered_from_profile":
            # Use verified scenario facts, not LLM guesses
            response = result["direct_response"]

        elif mode == "needs_scenario_review":
            print(
                "\n[SYSTEM] Simulasi dihentikan: "
                "fakta keselamatan belum ditetapkan."
            )
            print(
                "Periksa profil Ardi dan lakukan "
                "scenario review sebelum melanjutkan."
            )
            break

        
        elif mode == "pass_to_llm":
            # 1. Pastikan pesan LLM tersedia
            if not result["llm_messages"]:
                raise RuntimeError(
                    "LLM messages are missing"
                )

            # 2. Generate kandidat respons dari Qwen + LoRA
            candidate = llm.generate_response(
                result["llm_messages"]
            )

            # 3. Validasi respons sebelum ditampilkan
            validation = validate_patient_response(
                candidate
            )

            # 4. Tentukan respons akhir
            if validation["status"] == "blocked":
                print("\n[VALIDATOR] BLOCKED")
                print("Issues:", validation["issues"])
                print("Raw candidate:", repr(candidate))

                # Fallback untuk prototipe
                response = (
                    "Maaf, Mas. Saya masih bingung "
                    "mau cerita bagaimana."
                )

            else:
                response = candidate
                print("\n[VALIDATOR] PASSED")

        else:
            raise ValueError(
                f"Unknown response mode: {mode}"
            )

        # 5. Simpan hanya respons akhir ke history
        history = append_patient_response(
            result["history"],
            response
        )

        # 6. Tampilkan respons pasien
        print("\nArdi:", response)

        # 7. Debug information
        print("\n[DEBUG]")
        print(
            "Response mode:",
            mode
        )
        print(
            "Communication:",
            result["classification"]["category"]
        )
        print(
            "Patient state:",
            state
        )
        print("-" * 35)


if __name__ == "__main__":
    main()

