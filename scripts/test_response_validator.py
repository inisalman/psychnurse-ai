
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

    # Plan-aware regression tests from live SP1 transcript audit
    plan_cases = [
        (
            "Blocks polarity-flipped command-harm hallucination on emotion turn",
            "Saya hanya merasa ada yang memanggil nama saya, tidak ada wujud, Ners, dan itu pernah menyuruh saya menyakiti diri sendiri atau melukai orang lain.",
            {"routing": "profile", "sp": "SP1", "facts": ["Saya takut waktu suara itu terdengar."]},
            "blocked",
            "safety_claim_leak",
        ),
        (
            "Blocks polarity-flipped claim even on safety_profile turn",
            "Iya, Ners, suara itu pernah menyuruh saya menyakiti diri sendiri.",
            {"routing": "safety_profile", "sp": "SP1", "facts": ["Suara itu tidak menyuruh menyakiti diri sendiri atau orang lain."]},
            "blocked",
            "safety_claim_leak",
        ),
        (
            "Blocks prompt leak 'tanpa menebak'",
            "Saya belum bisa memastikan siapa pemilik suara itu, tanpa menebak, Ners.",
            {"routing": "profile_unknown", "sp": "SP1", "facts": ["Tidak ada fakta tambahan."]},
            "blocked",
            "meta_instruction_leak",
        ),
        (
            "Blocks assistant 'terima kasih untuk pertanyaannya'",
            "Tidurnya saya agak sulit dan merasa capek, Ners. Terima kasih untuk pertanyaannya.",
            {"routing": "profile", "sp": "SP1", "facts": ["Saya sulit tidur dan merasa capek."]},
            "blocked",
            "assistant_thanks_phrase",
        ),
        (
            "Blocks dropped emotion anchor 'takut'",
            "Saya mendengar suara yang memanggil nama saya, Ners.",
            {"routing": "profile", "sp": "SP1", "facts": ["Saya takut waktu suara itu terdengar."]},
            "blocked",
            "missing_fact",
        ),
        (
            "Allows clean grounded emotion reply",
            "Saya merasa takut waktu suara itu terdengar, Ners.",
            {"routing": "profile", "sp": "SP1", "facts": ["Saya takut waktu suara itu terdengar."]},
            "pass",
            None,
        ),
        (
            "Allows clean grounded coping reply",
            "Biasanya saya diam atau tutup telinga, Ners.",
            {"routing": "profile", "sp": "SP1", "facts": ["Kadang saya diam, kadang saya tutup telinga."]},
            "pass",
            None,
        ),
        (
            "Blocks trailing 'Begitu, Ners Ayu?' on profile intro",
            "Waalaikumussalam, selamat pagi, Ners. Panggil saya Ardi saja. Begitu, Ners Ayu?",
            {"routing": "profile", "sp": "SP1", "facts": ["Waalaikumussalam, selamat pagi, Ners. Panggil saya Ardi saja."]},
            "blocked",
            "teachback_suffix_in_practice",
        ),
        (
            "Blocks verbatim schema leak 'Yang belum diketahui:'",
            "Sebenarnya dulu saya lumayan rapi, Ners. Yang belum diketahui: tidak ada.",
            {"routing": "hdr_positive_aspects", "sp": "SP1", "facts": ["Dulu lumayan rapi."]},
            "blocked",
            "meta_instruction_leak",
        ),
        (
            "Blocks newly caught English leaks and morphology typos",
            "Saya masih belajar how to be more respectful, Ners.",
            {"routing": "guarded", "sp": "SP1", "facts": ["Belum nyaman cerita lebih jauh."]},
            "blocked",
            "english_word_leak",
        ),
    ]
    for name, response, plan, expected, expected_issue in plan_cases:
        result = validate_patient_response(response, plan)
        assert result["status"] == expected, f"{name}: expected {expected}, got {result}"
        if expected_issue:
            assert expected_issue in result["issues"], f"{name}: expected {expected_issue}, got {result['issues']}"
        print(f"PASS: {name}")

    print("\nResponse Validator v0: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
