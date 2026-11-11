
"""
PsychNurse AI - Communication Classifier

Rule-based baseline untuk mengklasifikasikan
komunikasi mahasiswa dalam simulasi pasien.

Bukan alat penilaian kompetensi klinis.
"""

RULES = {
    "dismissive_communication": [
        "cuma halusinasi",
        "jangan lebay",
        "jangan berlebihan",
        "mengada-ada",
        "ngada-ngada",
        "itu tidak nyata",
        "tidak masuk akal"
    ],

    "empathetic_apology": [
        "maaf",
        "saya minta maaf",
        "mohon maaf"
    ],

    "supportive_listening": [
        "saya bersedia mendengarkan",
        "saya akan mendengarkan",
        "saya siap mendengarkan",
        "saya di sini untuk mendengarkan",
        "saya akan mendengar cerita bapak"
    ]
}


def classify_student_message(message: str) -> dict:
    """
    Mengklasifikasikan pesan mahasiswa.

    Prioritas:
    1. Dismissive communication
    2. Empathetic apology
    3. Supportive listening
    4. Neutral (default)
    """

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Student message cannot be empty")

    normalized = " ".join(message.lower().split())

    for category, patterns in RULES.items():
        for pattern in patterns:
            if pattern in normalized:
                return {
                    "category": category,
                    "method": "rule_based",
                    "matched_pattern": pattern
                }

    return {
        "category": "neutral",
        "method": "rule_based",
        "matched_pattern": None
    }
