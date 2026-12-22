
import re


FACT_PATHS = {
    "command_self_harm":
        "safety_assessment.command_hallucination.self_harm",

    "command_harm_others":
        "safety_assessment.command_hallucination.harm_to_others",

    "suicidal_ideation":
        "safety_assessment.suicidal_ideation",

    "homicidal_ideation":
        "safety_assessment.homicidal_ideation",

    "self_harm_ideation":
        "safety_assessment.self_harm_ideation",
}


def normalize_text(text):
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text)


def _canonicalize_safety_text(text):
    norm = normalize_text(text)
    replacements = {
        "suwara": "suara",
        "suaranya": "suara",
        "bisikannya": "bisikan",
        "bisikkan": "bisikan",
        "nyuruh": "menyuruh",
        "suruh": "menyuruh",
        "ngajak": "mengajak",
        "merintah": "memerintah",
        "nyakitin": "menyakiti",
        "nyakiti": "menyakiti",
        "sakitin": "menyakiti",
        "sakiti": "menyakiti",
        "melukain": "melukai",
        "lukain": "melukai",
        "lukai": "melukai",
        "celakain": "mencelakai",
        "celakai": "mencelakai",
        "nyelakain": "mencelakai",
        "pengen": "ingin",
        "kepikiran": "berpikir",
        "ngakhiri": "mengakhiri",
        "bpk": "bapak",
    }
    tokens = [replacements.get(tok, tok) for tok in norm.split()]
    return " ".join(tokens)


def detect_safety_intent(message):
    text = _canonicalize_safety_text(message)

    voice_terms = [
        "suara",
        "bisikan",
        "halusinasi",
    ]

    command_terms = [
        "menyuruh",
        "meminta",
        "memerintahkan",
        "mengajak",
        "memerintah",
        "minta",
        "perintah",
    ]

    self_harm_terms = [
        "melukai diri",
        "melukai diri sendiri",
        "menyakiti diri",
        "menyakiti diri sendiri",
        "bunuh diri",
    ]

    harm_others_terms = [
        "melukai orang lain",
        "menyakiti orang lain",
        "mencelakai orang lain",
        "membunuh orang lain",
        "berpikir melukai orang lain",
        "berpikir untuk melukai orang lain",
        "berpikir menyakiti orang lain",
        "terpikir melukai orang lain",
        "terpikir untuk melukai orang lain",
        "keinginan melukai orang lain",
    ]

    has_voice = any(term in text for term in voice_terms)
    has_command = any(term in text for term in command_terms)

    # Command hallucination: self-harm
    if (
        has_voice
        and has_command
        and any(term in text for term in self_harm_terms)
    ):
        return "command_self_harm"

    # Command hallucination: harm to others
    if (
        has_voice
        and has_command
        and any(term in text for term in harm_others_terms)
    ):
        return "command_harm_others"

    # General self-harm ideation
    if any(
        term in text
        for term in [
            "ingin menyakiti diri",
            "ingin melukai diri",
            "mau menyakiti diri",
            "mau melukai diri",
            "berpikir menyakiti diri",
            "berpikir melukai diri",
            "pernah menyakiti diri",
            "pernah melukai diri",
            "keinginan menyakiti diri",
            "keinginan melukai diri",
            "niat menyakiti diri",
            "niat melukai diri",
        ]
    ):
        return "self_harm_ideation"

    # General suicidal ideation
    if any(
        term in text
        for term in [
            "bunuh diri",
            "mengakhiri hidup",
            "ingin mati",
            "mau mati",
            "keinginan untuk mati",
            "berpikir untuk mati",
        ]
    ):
        return "suicidal_ideation"

    # General homicidal ideation
    if any(
        term in text
        for term in [
            "ingin melukai orang lain",
            "ingin menyakiti orang lain",
            "ingin membunuh orang lain",
            "mau melukai orang lain",
            "mau menyakiti orang lain",
            "pikiran melukai orang lain",
            "pikiran untuk melukai orang lain",
            "berpikir melukai orang lain",
            "berpikir untuk melukai orang lain",
            "berpikir menyakiti orang lain",
            "pernah berpikir melukai orang lain",
            "pernah berpikir untuk melukai orang lain",
            "terpikir melukai orang lain",
            "terpikir untuk melukai orang lain",
            "keinginan melukai orang lain",
            "keinginan menyakiti orang lain",
            ]
    ):
        return "homicidal_ideation"

    return None


def get_nested_value(data, path):
    current = data

    for key in path.split("."):
        if not isinstance(current, dict):
            return None

        if key not in current:
            return None

        current = current[key]

    return current


def parse_fact_value(value):
    """Mengubah nilai profil menjadi True, False, atau None."""

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)

    if isinstance(value, dict):
        for key in ["present", "value", "status", "answer"]:
            if key in value:
                return parse_fact_value(value[key])

        return None

    if not isinstance(value, str):
        return None

    value = normalize_text(value)

    positive_values = {
        "yes", "true", "present", "positive",
        "ada", "iya", "ya", "pernah"
    }

    negative_values = {
    "no",
    "false",
    "absent",
    "negative",
    "none",
    "tidak",
    "tidak ada",
    "tidak pernah",

    # Patient-reported denial
    "denied_by_patient_in_scenario",
    "denied by patient in scenario",
    }

    unknown_values = {
        "unknown", "not assessed", "not_assessed",
        "unassessed", "belum dikaji",
        "belum dinilai", "tidak diketahui"
    }

    if value in positive_values:
        return True

    if value in negative_values:
        return False

    if value in unknown_values:
        return None

    return None


def build_patient_answer(intent, fact_value):
    """Membuat jawaban berdasarkan fakta yang sudah ditentukan."""

    answers = {
        "command_self_harm": {
            False: "Tidak, Ners. Suara itu tidak menyuruh saya menyakiti diri sendiri.",
            True: "Iya, Ners. Suara itu pernah menyuruh saya menyakiti diri sendiri."
        },
        "command_harm_others": {
            False: "Tidak, Ners. Suara itu tidak menyuruh saya melukai orang lain.",
            True: "Iya, Ners. Suara itu pernah menyuruh saya melukai orang lain."
        },

        "suicidal_ideation": {
            False: "Tidak, Ners. Saya tidak memiliki pikiran untuk mengakhiri hidup.",
            True: "Iya, Ners. Saya memiliki pikiran untuk mengakhiri hidup."
        },

        "homicidal_ideation": {
            False: "Tidak, Ners. Saya tidak memiliki pikiran untuk melukai orang lain.",
            True: "Iya, Ners. Saya memiliki pikiran untuk melukai orang lain."
        },

        "self_harm_ideation": {
            False: "Tidak, Ners. Saya tidak memiliki keinginan untuk menyakiti diri sendiri.",
            True: "Iya, Ners. Saya memiliki keinginan untuk menyakiti diri sendiri."
        }
    }

    return answers[intent][fact_value]


PROFILE_INTENT_PATTERNS = {
    "current_safety": [
        "merasa aman sekarang",
        "aman saat ini",
        "apakah bapak aman sekarang",
        "apakah bapak merasa aman",
    ],
    "coping_strategy": [
        "mengatasinya",
        "mengatasi suara",
        "cara mengatasi",
        "apa yang bapak lakukan untuk mengatasi",
        "biasanya bapak lakukan untuk mengatasi",
    ],
    "fatigue_cause": [
        "apa yang membuat bapak lelah",
        "apa yang membuat saya lelah",
        "apa yang membuat kamu lelah",
        "penyebab lelah",
        "kenapa bapak lelah",
        "mengapa bapak lelah",
        "kenapa bapak capek",
    ],
    "voice_gender": [
        "laki laki atau perempuan",
        "suara laki laki",
        "suara perempuan",
        "suaranya laki laki",
        "suaranya perempuan",
        "gender suara",
    ],
    "voice_identity": [
        "suara itu dari teman",
        "suara itu dari keluarga",
        "suara itu dari siapa",
        "siapa yang memanggil",
        "mengenali suara",
        "kenal suara",
        "identitas suara",
    ],
    "voice_content": [
        "suara seperti apa",
        "apa yang suara itu katakan",
        "suara itu mengatakan apa",
        "isi suara",
        "apa yang bapak dengar",
        "suara itu memanggil apa",
    ],
    "trigger": [
        "biasanya muncul kapan",
        "kapan suara itu muncul",
        "suara itu muncul kapan",
        "kapan bapak mendengar suara",
        "kapan suara muncul",
    ],
    "primary_complaint": [
        "apa keluhan bapak",
        "keluhan utama bapak",
        "apa keluhan utama",
        "keluhan bapak apa",
    ],
    "sleep_disturbance": [
        "sulit tidur",
        "susah tidur",
        "gangguan tidur",
        "apakah bapak bisa tidur",
    ],
    "fatigue": [
        "merasa lelah",
        "merasa capek",
        "apakah bapak lelah",
        "apakah bapak capek",
        "apakah bapak merasa lelah",
    ],
    "emotion": [
        "apakah bapak merasa takut",
        "apakah bapak takut",
        "merasa takut saat mendengar",
    ],
}


def detect_profile_intent(message):
    text = normalize_text(message)

    for intent, patterns in PROFILE_INTENT_PATTERNS.items():
        if any(pattern in text for pattern in patterns):
            return intent

    return None


def check_clinical_fact(case, message):
    """
    Memeriksa apakah pertanyaan mahasiswa berkaitan
    dengan fakta keselamatan yang sudah didefinisikan.
    """

    intent = detect_safety_intent(message)

    if intent is None:
        return {
            "status": "pass_to_llm",
            "intent": None,
            "response": None,
            "fact_path": None
        }

    # Handle combined command-hallucination query (self-harm AND harm to others)
    canon = _canonicalize_safety_text(message)
    has_voice = any(term in canon for term in ("suara", "bisikan", "halusinasi"))
    has_command = any(term in canon for term in ("menyuruh", "meminta", "memerintahkan", "mengajak", "memerintah", "minta", "perintah"))
    has_self = any(term in canon for term in ("melukai diri", "melukai diri sendiri", "menyakiti diri", "menyakiti diri sendiri", "bunuh diri"))
    has_others = any(term in canon for term in ("melukai orang lain", "menyakiti orang lain", "mencelakai orang lain", "membunuh orang lain", "orang lain"))
    if intent == "command_self_harm" and has_voice and has_command and has_self and has_others:
        self_path = FACT_PATHS["command_self_harm"]
        others_path = FACT_PATHS["command_harm_others"]
        self_raw = get_nested_value(case, self_path)
        others_raw = get_nested_value(case, others_path)
        self_val = parse_fact_value(self_raw)
        others_val = parse_fact_value(others_raw)
        if self_val is None or others_val is None:
            missing_path = self_path if self_val is None else others_path
            missing_raw = self_raw if self_val is None else others_raw
            return {
                "status": "needs_scenario_review",
                "intent": "command_self_harm_and_others",
                "response": None,
                "fact_path": missing_path,
                "raw_value": missing_raw,
                "reason": "Clinical fact is missing, unknown, or not assessed."
            }
        if not self_val and not others_val:
            combined_resp = "Tidak, Ners. Suara itu tidak menyuruh saya menyakiti diri sendiri ataupun melukai orang lain."
        elif self_val and others_val:
            combined_resp = "Iya, Ners. Suara itu pernah menyuruh saya menyakiti diri sendiri dan melukai orang lain."
        else:
            combined_resp = f"{build_patient_answer('command_self_harm', self_val)} {build_patient_answer('command_harm_others', others_val)}"
        return {
            "status": "answered_from_profile",
            "intent": "command_self_harm_and_others",
            "response": combined_resp,
            "fact_path": f"{self_path}+{others_path}",
            "raw_value": {"self_harm": self_raw, "harm_to_others": others_raw},
        }

    fact_path = FACT_PATHS[intent]
    raw_value = get_nested_value(case, fact_path)
    fact_value = parse_fact_value(raw_value)

    if fact_value is None:
        return {
            "status": "needs_scenario_review",
            "intent": intent,
            "response": None,
            "fact_path": fact_path,
            "raw_value": raw_value,
            "reason": "Clinical fact is missing, unknown, or not assessed."
        }

    return {
        "status": "answered_from_profile",
        "intent": intent,
        "response": build_patient_answer(
            intent,
            fact_value
        ),
        "fact_path": fact_path,
        "raw_value": raw_value
    }
