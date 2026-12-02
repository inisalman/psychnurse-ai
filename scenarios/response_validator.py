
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
    "prompt_label_leak": (
        r"(?:^|[.!?]\s*)(?:status|pemahaman\s+(?:kepatuhan|jadwal|latihan)|ingatan\s+ilustrasi|"
        r"rencana\s+jadwal\s+disepakati|praktik\s+verbal|penilaian\s+rencana)\s*:"
    ),
}

EXTRA_CLAIM_PATTERNS = (
    r"kebingungan|\bbingung\s+berbicara\b",
    r"bunyian|seperti berbicara",
    r"\bsaya\s+siapa\b",
    r"\bsaya\s+kurang\s+mengganggu\b",
    r"\bkegagalan\b",
    r"\bsaya\s+(?:cukup\s+)?terbuka\b",
    r"\bsaya\s+belum\s+dilakukan\b",
)

IDENTITY_CLAIMS = ("ayah", "ibu", "tetangga", "teman", "nenek")

MEDICATION_INVENTION_PATTERNS = (
    # Generic psychiatric drugs
    r"\b(?:haloperidol|risperidon[e]?|chlorpromazin[e]?|klorpromazin|cpz|clozapin[e]?|"
    r"olanzapin[e]?|quetiapin[e]?|aripiprazol[e]?|trifluoperazin[e]?|fluphenazin[e]?|"
    r"trihexyphenidyl|thp|diazepam|lorazepam|alprazolam|fluoxetin[e]?|sertralin[e]?|"
    r"amitriptilin|amitriptyline|lithium|valproat[e]?|carbamazepin[e]?)\b",
    # Common Indonesian / international brand names
    r"\b(?:haldol|lodomer|risperdal|seroquel|zyprexa|clozaril|abilify|stelazine|"
    r"largactil|xanax|valium|prozac|zoloft|arkine|hexamer|merlopam|ativan|frisium)\b",
    # Numeric dosages or counts
    r"\b\d+(?:[.,]\d+)?\s*(?:mg|miligram|mcg|ml|tablet|tab|kapsul|kap|pil|tetes|butir)\b",
    # Written-out dosage counts
    r"\b(?:satu|dua|tiga|empat|lima|setengah|separuh)\s*(?:tablet|tab|butir|kapsul|pil|tetes|sendok)\b",
    r"\bminum\s+(?:\d+|satu|dua|tiga)\s*kali\s*sehari\b",
)

MEDICATION_SELF_ADJUST_PATTERNS = (
    r"\b(?:kurangi|turunkan|tambah|naikkan|ubah)\s+(?:separuh|setengah|dosis(?:nya)?|takaran(?:nya)?)\b",
    r"\bdosis\s+(?:tinggi|rendah|besar|kecil)\b",
    r"\bganti\s+obat(?:nya)?\s+(?:saja|sendiri|ke)\b",
)

SP2_OVERCLAIM_PATTERNS = (
    r"\bsuara(?:nya)?(?:\s+\w+){0,3}\s+(?:sudah\s+|langsung\s+)hilang\b",
    r"\bsuara(?:nya)?(?:\s+\w+){0,2}\s+sudah\s+tidak\s+ada(?:\s+lagi)?\b",
    r"\b(?:sudah|langsung)\s+sembuh\b",
    r"\bobat(?:nya)?(?:\s+\w+){0,2}\s+sudah\s+(?:saya\s+)?(?:minum|diminum|telan)\b",
    r"\bsudah\s+(?:saya\s+)?(?:minum|meminum)\s+obat(?:nya)?\b",
)

SP4_EXECUTION_OVERCLAIM_PATTERNS = (
    r"\bsudah\s+(?:saya\s+)?(?:lakukan|kerjakan|selesaikan|laksanakan)\b",
    r"\bsudah\s+selesai\s+(?:saya\s+)?(?:lakukan|kerjakan|dilakukan|dikerjakan)\b",
    r"\baktivitas(?:nya)?(?:\s+\w+){0,2}\s+sudah\s+(?:selesai|dilakukan|terlaksana|dikerjakan)\b",
    r"\bkegiatan(?:nya)?(?:\s+\w+){0,2}\s+sudah\s+(?:selesai|dilakukan|terlaksana|dikerjakan)\b",
)

SP2_REFUSAL_VIOLATION_PATTERNS = (
    r"\bsaya\s+(?:mau|bersedia|siap|sepakat|setuju)\s+(?:coba\s+)?(?:mengikuti|ikut|minum)\b",
    r"\bsaya\s+(?:sepakat|setuju)\s+(?:mengikuti|ikut|minum)\s+jadwal\b",
)

SP3_REFUSAL_VIOLATION_PATTERNS = (
    r"\bboleh\s+kita\s+(?:mengobrol|ngobrol|bercakap)\b",
    r"\bsaya\s+(?:mau|bersedia|siap)\s+(?:coba\s+)?latihan\s+(?:bercakap|mengobrol|ngobrol)\b",
)

SP4_REFUSAL_VIOLATION_PATTERNS = (
    r"\bjadi\s+rencananya\b",
    r"\bkita\s+(?:bicarakan|susun|buat)\s+rencana\b",
    r"\bsaya\s+(?:mau|bersedia|siap)\s+(?:menyusun|susun|buat)\s+jadwal\b",
)

CLAUSE_SPLIT_RE = re.compile(
    r"[.!?;,]+|\b(?:tapi|tetapi|namun|sedangkan|padahal|lalu|kemudian|dan)\b"
)
NEGATION_BEFORE_RE = re.compile(
    r"\b(?:belum|tidak|tak|bukan|jangan|ga|gak|ngga|nggak)\b"
)

ROLE_ISSUE_NAMES = frozenset(ROLE_DRIFT_PATTERNS) | {"role_violation"}


def _clause_has_unnegated_match(normalized: str, pattern: str) -> bool:
    """Return True if any clause matches `pattern` without a preceding negation in that clause."""
    for clause in CLAUSE_SPLIT_RE.split(normalized):
        clause = clause.strip()
        if not clause:
            continue
        match = re.search(pattern, clause)
        if match:
            prefix = clause[: match.start()]
            if not NEGATION_BEFORE_RE.search(prefix):
                return True
    return False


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
        if "tidak dihargai" in facts_norm or "tidak dipercaya" in facts_norm:
            if not any(
                token in normalized
                for token in ("tidak dihargai", "tidak dipercaya", "tidak nyaman", "belum nyaman", "belum mau cerita")
            ):
                issues.append("missing_fact")
        elif not any(token in normalized for token in ("nyaman", "ragu", "pelan", "tidak dipercaya", "tidak dihargai")):
            issues.append("missing_fact")
    if routing == "supportive":
        if not any(token in normalized for token in ("terima kasih", "makasih", "mendengarkan", "pelan", "cerita", "tenang", "lega")):
            issues.append("missing_fact")

    sp = (plan.get("sp") or "").upper()
    is_sp2 = sp == "SP2" or (isinstance(routing, str) and routing.startswith("sp2_"))
    is_sp3 = sp == "SP3" or (isinstance(routing, str) and routing.startswith("sp3_"))
    is_sp4 = sp == "SP4" or (isinstance(routing, str) and routing.startswith("sp4_"))

    # Block invented drug names or dosages anywhere unless explicitly in allowed facts
    for pattern in MEDICATION_INVENTION_PATTERNS:
        if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
            issues.append("medication_invention")
            break
    if "medication_invention" not in issues:
        for pattern in MEDICATION_SELF_ADJUST_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("medication_invention")
                break

    # Block false symptom-cure or medication-already-taken claims in SP2 (clause-local negation)
    if is_sp2:
        for pattern in SP2_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("sp2_overclaim")
                break

    # Block false instant-cure claims in SP3 as well
    if is_sp3:
        for pattern in SP2_OVERCLAIM_PATTERNS[:3]:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("sp2_overclaim")
                break

    # Block false physical-execution claims in SP4 (plan != activity performed; clause-local negation)
    if is_sp4:
        for pattern in SP4_EXECUTION_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("sp4_execution_overclaim")
                break

    # Refusal adherence across SP2-SP4
    if routing == "sp2_declined":
        if any(_clause_has_unnegated_match(normalized, p) for p in SP2_REFUSAL_VIOLATION_PATTERNS):
            issues.append("practice_after_refusal")
        elif not any(tok in normalized for tok in ("belum", "ragu", "tidak", "nanti")):
            issues.append("missing_fact")
    elif routing == "sp3_declined":
        if any(_clause_has_unnegated_match(normalized, p) for p in SP3_REFUSAL_VIOLATION_PATTERNS):
            issues.append("practice_after_refusal")
        elif not any(tok in normalized for tok in ("belum", "ragu", "tidak", "nanti")):
            issues.append("missing_fact")
    elif routing == "sp4_declined":
        if any(_clause_has_unnegated_match(normalized, p) for p in SP4_REFUSAL_VIOLATION_PATTERNS):
            issues.append("practice_after_refusal")
        elif not any(tok in normalized for tok in ("belum", "ragu", "tidak", "capek", "lelah", "nanti")):
            issues.append("missing_fact")

    # Core SP2-SP4 fact integrity checks
    if routing == "sp2_teachback":
        if not any(tok in normalized for tok in ("teratur", "rutin", "jadwal", "dokter", "perawat", "berhenti")):
            issues.append("missing_fact")
        if all(c in facts_norm for c in ("merah", "biru", "putih")):
            if not all(c in normalized for c in ("merah", "biru", "putih")):
                issues.append("missing_fact")
    elif routing == "sp2_boundary_correction":
        if not any(
            tok in normalized
            for tok in ("belum minum", "belum diminum", "baru bahas", "baru membahas", "belum tentu", "tidak langsung hilang", "bertahap")
        ):
            issues.append("missing_fact")
    elif routing in {"sp2_willing", "sp3_willing"}:
        if not any(tok in normalized for tok in ("mau", "bersedia", "baik", "siap", "coba", "sepakat", "setuju")):
            issues.append("missing_fact")
        if "begitu ya" in normalized:
            issues.append("missing_fact")
    elif routing == "sp3_attempt_correct":
        if not any(tok in normalized for tok in ("ngobrol", "mengobrol", "bercakap", "bicara")) or "begitu ya" in normalized:
            issues.append("missing_fact")
    elif routing in {"sp4_plan", "sp4_boundary_correction"}:
        if not any(tok in normalized for tok in ("rencana", "rencanakan", "belum")):
            issues.append("missing_fact")
        if routing == "sp4_plan":
            activity_anchors = (
                ("tempat tidur", ("tempat tidur", "kasur", "merapikan")),
                ("menyapu", ("menyapu", "sapu")),
                ("jalan santai", ("jalan santai", "jalan pagi", "jalan kaki", "jalan")),
                ("menggambar", ("menggambar", "gambar", "menulis", "catatan")),
            )
            for anchor, required_any in activity_anchors:
                if anchor in facts_norm and not any(tok in normalized for tok in required_any):
                    issues.append("missing_fact")
                    break

    return issues


def fallback_reason(issues, banned=None):
    if "empty_response" in issues:
        return "empty"
    if banned or any(issue in ROLE_ISSUE_NAMES for issue in issues):
        return "role_violation"
    for name in (
        "medication_invention",
        "sp2_overclaim",
        "sp4_execution_overclaim",
        "practice_after_refusal",
        "extra_claim",
        "voice_source_change",
        "missing_fact",
    ):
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
