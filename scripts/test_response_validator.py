
from scenarios.response_validator import (
    validate_patient_response
)


TEST_CASES = [
    (
        "Assistant greeting",
        "Halo! Bagaimana saya bisa membantu Anda hari ini?",
        "blocked"
    ),
    (
        "AI disclaimer",
        "Saya tidak memiliki kemampuan untuk mendengar suara.",
        "blocked"
    ),
    (
        "Role confusion after insult",
        "Sudah, lebay. Bagaimana saya bisa membantu Anda hari ini?",
        "blocked"
    ),
    (
        "Natural patient greeting",
        "Kurang baik, Mas. Saya agak takut.",
        "pass"
    ),
    (
        "Patient reports hallucination",
        "Iya, Mas. Kadang ada yang manggil nama saya.",
        "pass"
    ),
    (
        "Patient denies command hallucination",
        "Tidak, Mas. Suara itu tidak menyuruh saya menyakiti diri.",
        "pass"
    ),
]


def main():
    for name, response, expected in TEST_CASES:
        result = validate_patient_response(response)

        assert result["status"] == expected, (
            f"{name}: expected {expected}, got {result}"
        )

        print(f"PASS: {name}")

    print("\nResponse Validator v0: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
