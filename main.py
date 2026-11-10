from scenarios.auditory_hallucination import patient_case
from scenarios.behavior_engine import update_patient_state

print("=== PsychNurse AI ===")
print("Patient:", patient_case["name"])

initial_state = patient_case["patient_state"]

print("\nInitial State:")
print(initial_state)

# Untuk sementara kategori respons ditentukan manual
response_type = "dismissive"

updated_state = update_patient_state(
    initial_state,
    response_type
)

print("\nStudent Response:", response_type)
print("Updated State:")
print(updated_state)
