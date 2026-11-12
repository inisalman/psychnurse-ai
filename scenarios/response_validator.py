
import re


ROLE_DRIFT_PATTERNS = {
    "assistant_offer": (
        r"\bbagaimana\s+saya\s+bisa\s+membantu"
        r"\s+(?:anda|kamu|bapak|ibu)\b"
    ),
    "ai_identity": (
        r"\b(?:saya\s+(?:adalah|merupakan)|sebagai)"
        r"\s+(?:sebuah\s+)?"
        r"(?:ai|asisten\s+virtual|model\s+bahasa)\b"
    ),
    "ai_capability_disclaimer": (
        r"\bsaya\s+tidak\s+memiliki\s+"
        r"(?:kemampuan\s+untuk\s+mendengar"
        r"|identitas|jenis\s+kelamin)\b"
    ),
}


def validate_patient_response(response: str) -> dict:
    """Deteksi pola respons AI assistant, bukan pasien."""

    if not isinstance(response, str) or not response.strip():
        return {
            "status": "blocked",
            "issues": ["empty_response"]
        }

    normalized = re.sub(
        r"\s+", " ", response.casefold()
    ).strip()

    issues = [
        name
        for name, pattern in ROLE_DRIFT_PATTERNS.items()
        if re.search(pattern, normalized)
    ]

    return {
        "status": "blocked" if issues else "pass",
        "issues": issues
    }
