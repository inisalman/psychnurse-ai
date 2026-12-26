"""Layer A (NLU): Structured input understanding for PsychNurse SP1.

Handles ASR-noisy Web Speech API transcripts, negation scoping, quote/paraphrase
confirmation, colloquial Indonesian assessment paraphrases, and nuanced
communication classification while keeping clinical facts and safety decisions
strictly in the deterministic simulator.
"""

from __future__ import annotations

import re

from scenarios.clinical_fact_guard import normalize_text

ASR_FILLERS = frozenset({"eh", "ehm", "emm", "hmm", "hm", "anu", "ee", "eee"})

ASR_TOKEN_MAP = {
    # Colloquial negations
    "ngga": "tidak",
    "nggak": "tidak",
    "engga": "tidak",
    "enggak": "tidak",
    "kagak": "tidak",
    "ndak": "tidak",
    "nda": "tidak",
    "gak": "tidak",
    "ga": "tidak",
    "tak": "tidak",
    # Hearing / voice STT variants
    "denger": "dengar",
    "dengernya": "dengar",
    "dengeran": "kedengaran",
    "kedengeran": "kedengaran",
    "dengerin": "mendengarkan",
    "dengarin": "mendengarkan",
    "kuping": "telinga",
    "kupingnya": "telinga",
    "suwara": "suara",
    "suaranya": "suara",
    "bisikkan": "bisikan",
    "bisikannya": "bisikan",
    # Calling / quoting variants
    "manggil": "memanggil",
    "panggil": "memanggil",
    "bilangnya": "bilang",
    "ngomongin": "ngomong",
    "ceritain": "ceritakan",
    "rasain": "rasakan",
    "ngajarin": "ajarkan",
    "ajarin": "ajarkan",
    "ajari": "ajarkan",
    "mengajarkan": "ajarkan",
    "mencobanya": "mencoba",
    "dicoba": "coba",
    "bercerita": "cerita",
    "kalo": "kalau",
    "tau": "tahu",
    "ganggu": "mengganggu",
    "ngeganggu": "mengganggu",
    "pinter": "pintar",
    # Colloquial pronouns / particles / spelling typos
    "bpk": "bapak",
    "bp": "bapak",
    "maap": "maaf",
    "cape": "capek",
    "malem": "malam",
    "tidor": "tidur",
    "aja": "saja",
    "cuman": "cuma",
    "udah": "sudah",
    "udh": "sudah",
    "blm": "belum",
    "gmn": "gimana",
    "knp": "kenapa",
    "yg": "yang",
    "jg": "juga",
    "tp": "tapi",
    "krn": "karena",
    "maksa": "memaksa",
    "ngerti": "mengerti",
    "makasih": "terima kasih",
    "terimakasih": "terima kasih",
    "ngarang": "mengarang",
    "beneran": "nyata",
    "khayalan": "halusinasi",
    "ngada": "mengada",
    # SP2-SP4 spoken & Web Speech API variants
    "ngantuk": "mengantuk",
    "berenti": "berhenti",
    "brenti": "berhenti",
    "warnanya": "warna",
    "abis": "habis",
    "trus": "terus",
    "obatnya": "obat",
    "minumnya": "minum",
    "jadwalnya": "jadwal",
    "latian": "latihan",
    "praktekin": "praktikkan",
    "praktekan": "praktikkan",
    "ngajak": "mengajak",
    "ngobrolin": "ngobrol",
    "ngobrolnya": "ngobrol",
    "nyusun": "menyusun",
    "nyapu": "menyapu",
    "rapihin": "merapikan",
    "beresin": "merapikan",
    "ngelakuin": "melakukan",
    "kegiatannya": "kegiatan",
    "aktivitasnya": "aktivitas",
}

DISMISSIVE_PHRASES = (
    "lebay",
    "mengada ada",
    "mengada mengada",
    "ngada ngada",
    "berlebihan",
    "cuma halusinasi",
    "hanya halusinasi",
    "halu doang",
    "halu saja",
    "kamu halu",
    "bapak halu",
    "cuma perasaan bapak",
    "hanya perasaan bapak",
    "cuma perasaan kamu",
    "hanya perasaan kamu",
    "cuma pikiran bapak",
    "hanya pikiran bapak",
    "cuma pikiran kamu",
    "hanya pikiran kamu",
    "cuma di kepala",
    "hanya di kepala",
    "tidak masuk akal",
    "itu tidak nyata",
    "tidak nyata",
    "jangan bodoh",
    "bapak mengarang",
    "kamu mengarang",
    "mengarang saja",
    "bikin bikin saja",
    "bapak bohong",
    "kamu bohong",
    "bohong saja",
    "imajinasi bapak",
    "imajinasi kamu",
    "tidak pintar",
    "kurang pintar",
    "tidak cerdas",
    "tidak berguna",
    "kurang berguna",
    "tidak ada gunanya",
    "jadi beban",
    "menyusahkan",
    "orang gila",
    "dasar gila",
    "kamu gila",
    "bapak gila",
    "kurang ajar",
    "otak kosong",
    "percuma ngobrol",
    "percuma bicara",
    "memalukan",
    "ribet banget",
    "jangan banyak alasan",
    "banyak alasan",
    "jangan banyak bicara",
    "jangan rewel",
)

DISMISSIVE_INSULT_RE = re.compile(
    r"\b(?:bego|bodoh|tolol|goblok|dungu|oon|bloon|sinting|edan|lemot|cengeng|brengsek|bangsat|bajingan|kampret)\b"
)

SP1_TEACHING_CONTEXT_PHRASES = (
    "menghardik",
    "tidak mau dengar",
    "pergi saya tidak mau",
    "pergi pergi",
    "suara palsu",
    "bilang pergi",
    "katakan dengan tegas",
    "katakan pergi",
    "ucapkan pergi",
)

DISMISSIVE_EXACT_RE = re.compile(
    r"(?:mungkin )?(?:bapak|kamu) (?:itu )?(?:terlalu merasakannya|(?:cuma|hanya) capek)(?: saja| ya)?"
)

SUPPORTIVE_PHRASES = (
    "mendengarkan",
    "saya memahami",
    "saya mengerti perasaan",
    "saya mengerti itu",
    "pasti berat",
    "pasti tidak nyaman",
    "pasti sangat tidak nyaman",
    "pasti mengganggu",
    "pasti bikin tidak nyaman",
    "pasti bikin takut",
    "pasti lelah",
    "pasti capek",
    "wajar kalau takut",
    "wajar kalau merasa",
    "boleh pelan pelan",
    "pelan pelan saja",
    "tidak apa apa pelan pelan",
    "tidak usah buru buru",
    "tidak buru buru",
    "terima kasih sudah cerita",
    "terima kasih sudah bercerita",
    "terima kasih karena sudah cerita",
    "terima kasih karena sudah bercerita",
    "terima kasih sudah mau cerita",
    "terima kasih sudah mau bercerita",
    "terima kasih karena sudah mau",
    "terima kasih sudah bersedia",
    "sudah mau bersedia",
    "bersedia untuk bercerita",
    "bersedia bercerita",
    "bersedia cerita",
    "terima kasih sudah berbagi",
    "terima kasih kalau",
    "merasa nyaman",
    "nyaman cerita",
    "nyaman bercerita",
    "saya hormati",
    "saya menghargai",
    "saya tidak memaksa",
    "tidak memaksa",
    "kita pelan pelan saja",
    "saya temani",
)

# Precisely scope negation to hearing/existence of the auditory experience,
# avoiding false positives like "tidak bisa tidur karena suara" or "tidak kenal suara".
NEGATION_VOICE_RE = re.compile(
    r"\b(?:tidak|belum|bukan)\b"
    r"(?:\s+(?:pernah|lagi|ada|sama|sekali|benar|sering|juga|kok|ya|pak|bapak|sebenarnya|masih)){0,3}\s+"
    r"(?:dengar|mendengar|kedengaran|terdengar|ada\s+suara|ada\s+bisikan|suara\s+apa|bisikan\s+apa)\b"
    r"|\b(?:tidak|belum)\s+ada\s+(?:suara|bisikan)\b"
)

SP1_PRACTICE_EXCLUSION = (
    "tidak mau dengar",
    "pergi saya tidak mau",
    "katakan dengan tegas",
    "bilang pergi",
)

QUOTE_MARKER_PHRASES = (
    "bapak bilang",
    "bapak tadi bilang",
    "tadi bapak bilang",
    "pak ardi bilang",
    "tadi pak ardi bilang",
    "bapak sebut",
    "bapak tadi sebut",
    "tadi bapak sebut",
    "bapak katakan",
    "bapak tadi katakan",
    "tadi bapak katakan",
    "maksud bapak",
    "maksudnya",
    "begitu",
    "gitu ya",
)

QUOTE_VOICE_CONTENT_PHRASES = (
    "memanggil nama",
    "memanggil memanggil",
    "ada yang memanggil",
    "seperti memanggil",
)

PARAPHRASE_INTENTS = (
    (
        "voice_content",
        (
            "bunyinya gimana",
            "bunyinya seperti apa",
            "bunyi suara",
            "ngomong apa",
            "bilang apa",
            "kedengaran apa",
            "bisikan",
            "yang memanggil bilang",
            "isi suara",
            "suara apa yang",
            "dengar apa",
        ),
    ),
    (
        "trigger",
        (
            "munculnya kapan",
            "datangnya kapan",
            "biasanya jam berapa",
            "jam berapa biasanya",
            "lagi sendiri",
            "waktu sendiri",
            "saat sendiri",
            "pas sendiri",
            "pas sendirian",
            "lagi sendirian",
            "sering muncul waktu",
            "paling sering datang",
            "pencetus",
            "pemicu",
            "dipicu",
        ),
    ),
    (
        "emotion",
        (
            "merasa gimana",
            "gimana perasaan",
            "bagaimana perasaan",
            "bikin bapak cemas",
            "bikin cemas",
            "bikin takut",
            "rasanya gimana waktu",
            "rasanya gimana pas",
            "bapak takut tidak",
            "bapak cemas tidak",
            "perasaannya gimana",
        ),
    ),
    (
        "sleep",
        (
            "susah tidur",
            "sulit tidur",
            "tidak bisa tidur",
            "istirahatnya terganggu",
            "istirahat terganggu",
            "bisa tidur nyenyak",
            "tidurnya gimana",
            "tidur terganggu",
            "sering kebangun",
            "sering terbangun",
            "badan terasa capek",
        ),
    ),
)


def normalize_asr_text(text: str) -> str:
    """Canonicalize noisy Indonesian ASR/colloquial text without losing clinical cues."""
    norm = normalize_text(text).strip()
    if not norm:
        return ""
    tokens: list[str] = []
    for tok in norm.split():
        if tok in ASR_FILLERS:
            continue
        mapped = ASR_TOKEN_MAP.get(tok, tok)
        tokens.extend(mapped.split())
    return " ".join(tokens)


def classify_communication(text: str) -> str:
    """Classify student communication tone with ASR-resilient apology & verbal-insult handling."""
    norm = normalize_text(text).strip()
    canon = normalize_asr_text(text)
    teaching_sp1 = any(p in norm or p in canon for p in SP1_TEACHING_CONTEXT_PHRASES)
    phrase_hit = False
    for p in DISMISSIVE_PHRASES:
        if p in {"tidak nyata", "itu tidak nyata"} and teaching_sp1:
            continue
        if p in norm or p in canon:
            phrase_hit = True
            break
    negative = (
        phrase_hit
        or bool(DISMISSIVE_INSULT_RE.search(norm))
        or bool(DISMISSIVE_INSULT_RE.search(canon))
        or bool(DISMISSIVE_EXACT_RE.fullmatch(norm))
        or bool(DISMISSIVE_EXACT_RE.fullmatch(canon))
    )
    apology = ("maaf" in norm) or ("maaf" in canon)
    if negative:
        return "mixed_apology" if apology else "dismissive"
    if apology:
        return "apology"
    if any(p in norm or p in canon for p in SUPPORTIVE_PHRASES):
        return "supportive"
    return "neutral"


def parse_student_utterance(text: str, history: list[dict] | None = None) -> dict:
    """Return structured NLU signals for a single student utterance."""
    del history  # reserved for future multi-turn coreference
    norm = normalize_text(text).strip()
    canon = normalize_asr_text(text)
    matched_rules: list[str] = []

    is_sp1_phrase = any(p in norm or p in canon for p in SP1_PRACTICE_EXCLUSION)
    has_negation = bool(re.search(r"\b(?:tidak|belum|bukan)\b", canon))
    negates_voice = (not is_sp1_phrase) and bool(NEGATION_VOICE_RE.search(canon))
    if negates_voice:
        matched_rules.append("negation_of_voice_experience")

    has_quote_marker = (
        ('"' in text)
        or ("'" in text)
        or any(p in norm or p in canon for p in QUOTE_MARKER_PHRASES)
    )
    quoted_voice_content = (
        (not is_sp1_phrase)
        and (not negates_voice)
        and has_quote_marker
        and any(p in canon for p in QUOTE_VOICE_CONTENT_PHRASES)
    )
    if quoted_voice_content:
        matched_rules.append("quote_voice_content_confirmation")

    paraphrase_intent = None
    if not negates_voice and not quoted_voice_content:
        for intent_name, phrases in PARAPHRASE_INTENTS:
            if any(p in norm or p in canon for p in phrases):
                paraphrase_intent = intent_name
                matched_rules.append(f"paraphrase:{intent_name}")
                break

    return {
        "normalized": norm,
        "asr_canonical": canon,
        "communication_event": classify_communication(text),
        "has_negation": has_negation,
        "negates_voice_experience": negates_voice,
        "is_quote_confirmation": quoted_voice_content,
        "quoted_voice_content": quoted_voice_content,
        "paraphrase_intent": paraphrase_intent,
        "matched_rules": matched_rules,
    }
