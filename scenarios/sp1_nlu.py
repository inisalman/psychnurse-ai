"""Layer A (NLU): Structured input understanding for PsychNurse SP1.

Handles negation scoping, quote/paraphrase confirmation, colloquial Indonesian
assessment paraphrases, and nuanced communication classification while keeping
clinical facts and safety decisions strictly in the deterministic simulator.
"""

from __future__ import annotations

import re

from scenarios.clinical_fact_guard import normalize_text

DISMISSIVE_PHRASES = (
    "lebay",
    "mengada ada",
    "ngada ngada",
    "berlebihan",
    "cuma halusinasi",
    "hanya halusinasi",
    "halu doang",
    "cuma perasaan bapak",
    "hanya perasaan bapak",
    "cuma pikiran bapak",
    "tidak masuk akal",
    "itu tidak nyata",
    "jangan bodoh",
    "bapak ngarang",
    "bapak bohong",
)

DISMISSIVE_EXACT_RE = re.compile(
    r"(?:mungkin )?bapak (?:itu )?(?:terlalu merasakannya|(?:cuma|hanya) capek)(?: saja| ya)?"
)

SUPPORTIVE_PHRASES = (
    "mendengarkan",
    "saya memahami",
    "saya mengerti perasaan",
    "pasti berat",
    "boleh pelan pelan",
    "tidak apa apa pelan pelan",
    "terima kasih sudah cerita",
    "terima kasih sudah mau cerita",
    "terima kasih sudah berbagi",
    "saya hormati",
    "saya tidak memaksa",
    "kita pelan pelan saja",
)

NEGATION_VOICE_RE = re.compile(
    r"\b(?:tidak|nggak|gak|ga|tak|belum|bukan|tidak pernah|sama sekali tidak)\b"
    r"(?:\s+\w+){0,3}\s+"
    r"\b(?:dengar|mendengar|kedengaran|ada suara|suara|bisikan)\b"
)

SP1_PRACTICE_EXCLUSION = (
    "tidak mau dengar",
    "pergi saya tidak mau",
    "katakan dengan tegas",
)

QUOTE_MARKER_PHRASES = (
    "bapak bilang",
    "tadi bapak bilang",
    "bapak sebut",
    "tadi bapak sebut",
    "bapak katakan",
    "tadi bapak katakan",
    "maksudnya",
    "begitu",
)

QUOTE_VOICE_CONTENT_PHRASES = (
    "memanggil nama",
    "manggil nama",
    "memanggil manggil",
    "manggil manggil",
    "ada yang memanggil",
    "ada yang manggil",
)

PARAPHRASE_INTENTS = (
    (
        "voice_content",
        (
            "bunyinya gimana",
            "bunyinya seperti apa",
            "bunyi suaranya",
            "ngomong apa",
            "bilang apa",
            "kedengaran apa",
            "bisikannya",
            "yang manggil bilang",
            "yang memanggil bilang",
        ),
    ),
    (
        "trigger",
        (
            "munculnya kapan",
            "datangnya kapan",
            "biasanya jam berapa",
            "lagi sendiri",
            "waktu sendiri",
            "saat sendiri",
        ),
    ),
    (
        "emotion",
        (
            "merasa gimana",
            "gimana perasaan",
            "bagaimana perasaan",
            "bikin bapak cemas",
            "bikin takut",
            "rasanya gimana waktu",
        ),
    ),
    (
        "sleep",
        (
            "susah tidur",
            "sulit tidur",
            "istirahatnya terganggu",
            "bisa tidur nyenyak",
            "tidurnya gimana",
        ),
    ),
)


def classify_communication(text: str) -> str:
    """Classify student communication tone with negation-safe apology handling."""
    norm = normalize_text(text).strip()
    negative = any(p in norm for p in DISMISSIVE_PHRASES) or bool(DISMISSIVE_EXACT_RE.fullmatch(norm))
    apology = "maaf" in norm
    if negative:
        return "mixed_apology" if apology else "dismissive"
    if apology:
        return "apology"
    if any(p in norm for p in SUPPORTIVE_PHRASES):
        return "supportive"
    return "neutral"


def parse_student_utterance(text: str, history: list[dict] | None = None) -> dict:
    """Return structured NLU signals for a single student utterance."""
    del history  # reserved for future multi-turn coreference
    norm = normalize_text(text).strip()
    matched_rules: list[str] = []

    is_sp1_phrase = any(p in norm for p in SP1_PRACTICE_EXCLUSION)
    has_negation = bool(re.search(r"\b(?:tidak|nggak|gak|ga|tak|belum|bukan)\b", norm))
    negates_voice = (not is_sp1_phrase) and bool(NEGATION_VOICE_RE.search(norm))
    if negates_voice:
        matched_rules.append("negation_of_voice_experience")

    has_quote_marker = ('"' in text) or ("'" in text) or any(p in norm for p in QUOTE_MARKER_PHRASES)
    quoted_voice_content = (
        (not is_sp1_phrase)
        and (not negates_voice)
        and has_quote_marker
        and any(p in norm for p in QUOTE_VOICE_CONTENT_PHRASES)
    )
    if quoted_voice_content:
        matched_rules.append("quote_voice_content_confirmation")

    paraphrase_intent = None
    if not negates_voice and not quoted_voice_content:
        for intent_name, phrases in PARAPHRASE_INTENTS:
            if any(p in norm for p in phrases):
                paraphrase_intent = intent_name
                matched_rules.append(f"paraphrase:{intent_name}")
                break

    return {
        "normalized": norm,
        "communication_event": classify_communication(text),
        "has_negation": has_negation,
        "negates_voice_experience": negates_voice,
        "is_quote_confirmation": quoted_voice_content,
        "quoted_voice_content": quoted_voice_content,
        "paraphrase_intent": paraphrase_intent,
        "matched_rules": matched_rules,
    }
