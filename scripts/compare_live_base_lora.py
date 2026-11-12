
import json
from pathlib import Path

from scenarios.patient_llm import PatientLLM
from scenarios.patient_simulator import (
    initialize_patient_state,
    process_student_message,
)
from scenarios.response_validator import (
    validate_patient_response,
)


case = json.loads(
    Path("data/scenarios/ardi_v1_1.json").read_text(
        encoding="utf-8"
    )
)

questions = [
    "Halo Pak Ardi, bagaimana kabarnya?",
    "Apa yang membuat Bapak takut akhir-akhir ini?",
    "Apakah Bapak mendengar suara saat sendirian?",
]

llm = PatientLLM()

for index, question in enumerate(questions, start=1):
    result = process_student_message(
        case,
        initialize_patient_state(case),
        question,
        history=[]
    )

    if result["response_mode"] != "pass_to_llm":
        print("SKIPPED:", question)
        print("Routing:", result["response_mode"])
        continue

    messages = result["llm_messages"]

    # Base Qwen: adapter LoRA dinonaktifkan sementara
    with llm.model.disable_adapter():
        base_response = llm.generate_response(messages)

    # Qwen + LoRA: adapter aktif kembali
    lora_response = llm.generate_response(messages)

    print(f"\n{'=' * 60}")
    print(f"TEST {index}: {question}")

    for name, response in [
        ("BASE QWEN", base_response),
        ("QWEN + LORA", lora_response),
    ]:
        validation = validate_patient_response(response)

        print(f"\n{name}:")
        print(response)
        print("Validator:", validation["status"])
        print("Issues:", validation["issues"])
