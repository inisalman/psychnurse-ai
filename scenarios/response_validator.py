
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
    "assistant_coaching": (
        r"bisa tanyakan seperti"
        r"|kalau kamu ingin bertanya"
        r"|contoh pertanyaan"
        r"|anda bisa bertanya"
        r"|kamu bisa bertanya"
    ),
}

EXTRA_CLAIM_PATTERNS = (
    r"kebingungan|\bbingung\s+berbicara\b",
    r"bunyian|seperti berbicara",
)

IDENTITY_CLAIMS = ("ayah", "ibu", "tetangga", "teman", "nenek")

MEDICATION_INVENTION_PATTERNS = (
    r"\b(?:haloperidol|risperidon[e]?|chlorpromazin[e]?|cpz|clozapin[e]?|olanzapin[e]?|quetiapin[e]?|aripiprazol[e]?|trihexyphenidyl|thp|diazepam|alprazolam|fluoxetin[e]?|sertralin[e]?)\b",
    r"\b\d+\s*(?:mg|miligram|tablet|kapsul|tetes)\b",
)

SP2_OVERCLAIM_PATTERNS = (
    r"\bsuara(?:nya)?(?:\s+\w+){0,2}\s+(?:sudah\s+|langsung\s+)hilang\b",
    r"\bsudah\s+sembuh\b",
    r"\bobat(?:nya)?(?:\s+\w+){0,2}\s+sudah\s+(?:saya\s+)?minum\b",
)

SP4_EXECUTION_OVERCLAIM_PATTERNS = (
    r"\bsudah\s+saya\s+(?:lakukan|kerjakan|selesaikan)\b",
    r"\baktivitas(?:nya)?\s+sudah\s+(?:selesai|dilakukan|terlaksana)\b",
    r"\bkegiatan(?:nya)?\s+sudah\s+(?:selesai|dilakukan|terlaksana)\b",
)

ROLE_ISSUE_NAMES = frozenset(ROLE_DRIFT_PATTERNS) | {"role_violation"}


def _normalize(text):
    return re.sub(r"\s+", " ", (text or "").casefold()).strip()


def _unique(items):
    seen = set()
    ordered = []
    for item in items:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def _plan_issues(normalized, plan):
    issues = []
    facts_norm = _normalize(" ".join(plan.get("facts") or []))
    routing = plan.get("routing")

    if re.search(r"\bsuara saya\b", normalized) and "suara saya" not in facts_norm:
        issues.append("voice_source_change")

    extra = False
    for pattern in EXTRA_CLAIM_PATTERNS:
        if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
            extra = True
            break
    if not extra:
        for word in IDENTITY_CLAIMS:
            if re.search(rf"\b{word}\b", normalized) and word not in facts_norm:
                extra = True
                break
    if extra:
        issues.append("extra_claim")

    if routing == "profile":
        fact_token_groups = (
            ("memanggil", ("memanggil", "manggil", "nama saya")),
            ("berbisik", ("berbisik", "bisik")),
            ("mengetuk", ("mengetuk", "ketuk")),
            ("mengomentari", ("mengomentari", "komentar")),
            ("tertawa", ("tertawa", "ketawa", "tawa")),
            ("gumaman", ("gumaman", "gumam")),
            ("langkah", ("langkah", "gumaman", "gumam")),
            ("bersiul", ("bersiul", "siulan", "siul")),
        )
        for anchor, required_any in fact_token_groups:
            if anchor in facts_norm and not any(token in normalized for token in required_any):
                issues.append("missing_fact")
                break
    if routing == "profile_unknown" or "belum bisa" in facts_norm:
        if not any(
            token in normalized
            for token in ("belum bisa", "tidak tahu", "belum tahu", "tidak yakin", "belum pasti", "pastikan", "belum kenal")
        ):
            issues.append("missing_fact")
    if routing == "clarification" or "sederhana" in facts_norm:
        if not any(token in normalized for token in ("sederhana", "kurang paham", "belum menangkap")):
            issues.append("missing_fact")
    if routing == "guarded" or "belum nyaman" in facts_norm:
        if not any(token in normalized for token in ("nyaman", "ragu", "pelan", "tidak dipercaya")):
            issues.append("missing_fact")

    sp = (plan.get("sp") or "").upper()
    is_sp2 = sp == "SP2" or (isinstance(routing, str) and routing.startswith("sp2_"))
    is_sp4 = sp == "SP4" or (isinstance(routing, str) and routing.startswith("sp4_"))

    # Block invented drug names or dosages anywhere unless explicitly in allowed facts
    for pattern in MEDICATION_INVENTION_PATTERNS:
        if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
            issues.append("medication_invention")
            break

    # Block false symptom-cure or medication-already-taken claims in SP2
    if is_sp2:
        has_negation = any(neg in normalized for neg in ("belum", "tidak", "bukan"))
        for pattern in SP2_OVERCLAIM_PATTERNS:
            if re.search(pattern, normalized) and not has_negation and not re.search(pattern, facts_norm):
                issues.append("sp2_overclaim")
                break

    # Block false physical-execution claims in SP4 (plan != activity performed)
    if is_sp4:
        has_negation = any(neg in normalized for neg in ("belum", "tidak", "bukan"))
        for pattern in SP4_EXECUTION_OVERCLAIM_PATTERNS:
            if re.search(pattern, normalized) and not has_negation and not re.search(pattern, facts_norm):
                issues.append("sp4_execution_overclaim")
                break

    return issues


def fallback_reason(issues, banned=None):
    if "empty_response" in issues:
        return "empty"
    if banned or any(issue in ROLE_ISSUE_NAMES for issue in issues):
        return "role_violation"
    for name in ("medication_invention", "sp2_overclaim", "sp4_execution_overclaim", "extra_claim", "voice_source_change", "missing_fact"):
        if name in issues:
            return name
    return "role_violation"


def validate_patient_response(response: str, plan=None) -> dict:
    """Deteksi pola asisten, fakta tambahan, sumber suara, dan fakta yang hilang."""

    if not isinstance(response, str) or not response.strip():
        return {
            "status": "blocked",
            "issues": ["empty_response"]
        }

    normalized = _normalize(response)
    issues = [
        name
        for name, pattern in ROLE_DRIFT_PATTERNS.items()
        if re.search(pattern, normalized)
    ]
    if plan:
        issues.extend(_plan_issues(normalized, plan))
    issues = _unique(issues)

    return {
        "status": "blocked" if issues else "pass",
        "issues": issues
    }
