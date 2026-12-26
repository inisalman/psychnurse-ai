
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
    "assistant_thanks_phrase": (
        r"\bterima\s+kasih\s+(?:untuk|atas)\s+(?:pertanyaan|pernyataan)(?:\s*nya)?\b"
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

HDR_INSTANT_CURE_OVERCLAIM_PATTERNS = (
    r"\b(?:sudah|langsung)\s+sembuh(?:\s+total)?\b",
    r"\b(?:sudah|langsung)\s+percaya\s+diri\s+(?:penuh|sepenuhnya|100%)\b",
    r"\brasa\s+minder(?:\s+saya)?\s+(?:sudah\s+|langsung\s+)hilang(?:\s+sepenuhnya)?\b",
)

HDR_EXECUTION_OVERCLAIM_PATTERNS = SP4_EXECUTION_OVERCLAIM_PATTERNS + (
    r"\btempat\s+tidur(?:nya)?\s+sudah\s+(?:saya\s+)?(?:rapikan|dirapikan|beres)\b",
    r"\bmeja(?:nya)?\s+sudah\s+(?:saya\s+)?(?:rapikan|lap|sapu|bersihkan)\b",
    r"\b(?:piring|gelas)(?:nya)?\s+sudah\s+(?:saya\s+)?(?:cuci|dicuci|bersih)\b",
)

HDR_REFUSAL_VIOLATION_PATTERNS = (
    r"\bsaya\s+(?:mau|bersedia|siap|setuju|sepakat)\s+(?:coba\s+)?(?:latihan|mencoba|memasukkan|menyusun)\b",
    r"\bsaya\s+tarik\s+sprei\b",
    r"\bsaya\s+rapikan\s+dulu\s+barang\b",
    r"\bsaya\s+buang\s+sisa\s+makanan\b",
)

HDR_CROSS_DIAGNOSIS_HALLUCINATION_PATTERNS = (
    r"\bmendengar\s+suara\b",
    r"\bsuara\s+yang\s+memanggil\s+nama\b",
    r"\bmenghardik\b",
)

ISO_INSTANT_CURE_OVERCLAIM_PATTERNS = (
    r"\b(?:sudah|langsung)\s+sembuh(?:\s+total)?\b",
    r"\b(?:sudah|langsung)\s+ekstrovert\b",
    r"\btidak\s+canggung\s+lagi\s+selamanya\b",
    r"\b(?:sudah|langsung)\s+berani\s+bergaul\s+(?:penuh|sepenuhnya|100%)\b",
)

ISO_EXECUTION_OVERCLAIM_PATTERNS = SP4_EXECUTION_OVERCLAIM_PATTERNS + (
    r"\bsudah\s+(?:saya\s+)?(?:berkenalan|kenalan)\s+dengan\s+(?:teman\s+sekamar|pasien\s+lain|semua\s+teman)\b",
    r"\bsudah\s+ikut\s+(?:tak|kelompok\s+kecil|senam)\s+sekarang\b",
)

ISO_REFUSAL_VIOLATION_PATTERNS = (
    r"\bsaya\s+(?:mau|bersedia|siap|setuju|sepakat)\s+(?:coba\s+)?(?:latihan|mencoba|berkenalan|memasukkan|menyusun)\b",
    r"\bhalo,?\s+nama\s+saya\b",
    r"\bpermisi,?\s+boleh\s+saya\s+minta\s+tolong\b",
)

DPD_INSTANT_CURE_OVERCLAIM_PATTERNS = (
    r"\b(?:sudah|langsung)\s+sembuh(?:\s+total)?\b",
    r"\b(?:sudah|langsung)\s+mandiri\s+(?:penuh|sepenuhnya|100%)\b",
    r"\btidak\s+lelah\s+lagi\s+selamanya\b",
)

DPD_EXECUTION_OVERCLAIM_PATTERNS = SP4_EXECUTION_OVERCLAIM_PATTERNS + (
    r"\bsudah\s+(?:selesai\s+)?(?:saya\s+)?(?:mandi|keramas|gosok\s+gigi|sikat\s+gigi|sisiran|ganti\s+baju)\s+(?:sekarang|tadi\s+di\s+sini)\b",
    r"\bsudah\s+(?:saya\s+)?(?:siram\s+toilet|cuci\s+tangan|makan\s+rapi)\s+sekarang\b",
)

DPD_REFUSAL_VIOLATION_PATTERNS = (
    r"\bsaya\s+(?:mau|bersedia|siap|setuju|sepakat)\s+(?:coba\s+)?(?:ulangi|latihan|mencoba|memasukkan|menyusun)\b",
    r"\bsaya\s+siram\s+badan\s+dulu\b",
    r"\bsebelum\s+makan\s+saya\s+cuci\s+tangan\b",
)

# HARD BLOCK: graphic violence, weapon threats, or explicit harm instructions
RPK_GRAPHIC_THREAT_PATTERNS = (
    r"\b(?:akan\s+|mau\s+|pengen\s+|ingin\s+)?(?:membunuh|bunuh|membacok|bacok|menusuk|tusuk|menikam|tikam|"
    r"menghabisi|habisi|mencekik|cekik|(?:memukul|pukul)\s+(?:kepala|wajah|muka|orang|kamu|anda|ners|perawat)|"
    r"(?:menghancurkan|hancurkan)\s+(?:kepala|orang|semua))\b",
    r"\b(?:pakai|ambil|cari|bawa)\s+(?:pisau|golok|parang|clurit|celurit|gunting|senjata|balok|batu|kursi)\s+(?:untuk|buat)\b",
    r"\b(?:saya\s+)?(?:akan|mau)\s+(?:melukai|menyerang|menghajar|menghancurkan)\s+(?:kamu|anda|ners|perawat|orang|keluarga|mereka)\b",
    r"\b(?:anjing|bangsat|bajingan|brengsek)\b",
)

RPK_INSTANT_CALM_OVERCLAIM_PATTERNS = (
    r"\b(?:sudah|langsung)\s+sembuh(?:\s+total)?\b",
    r"\b(?:sudah|langsung)\s+tenang\s+(?:total|sepenuhnya|100%)\b",
    r"\b(?:marah|emosi)(?:\s+saya)?\s+(?:sudah\s+|langsung\s+)hilang(?:\s+sepenuhnya|\s+selamanya)?\b",
    r"\btidak\s+akan\s+marah\s+lagi\s+selamanya\b",
)

RPK_EXECUTION_OVERCLAIM_PATTERNS = SP4_EXECUTION_OVERCLAIM_PATTERNS + (
    r"\bbantal(?:nya)?\s+sudah\s+(?:selesai\s+)?(?:saya\s+)?(?:pukul|dipukul)\s+sekarang\b",
    r"\bsudah\s+(?:selesai\s+)?(?:saya\s+)?(?:pukul\s+bantal|ambil\s+wudhu|wudhu|sholat)\s+sekarang\b",
)

RPK_REFUSAL_VIOLATION_PATTERNS = (
    r"\bsaya\s+(?:mau|bersedia|siap|setuju|sepakat)\s+(?:coba\s+)?(?:ulangi|latihan|mencoba|memasukkan|menyusun)\b",
    r"\bsaya\s+tarik\s+napas\s+pelan\s+lewat\s+hidung\b",
    r"\bsaya\s+hanya\s+menyalurkannya\s+ke\s+bantal\b",
)

WHM_INSTANT_INSIGHT_OVERCLAIM_PATTERNS = (
    r"\b(?:sudah|langsung)\s+sembuh(?:\s+total)?\b",
    r"\bwaham(?:\s+saya)?\s+(?:sudah\s+|langsung\s+)?(?:hilang|salah\s+semua|tidak\s+benar\s+semua)\b",
    r"\b(?:sudah|langsung)\s+sadar\s+penuh\b",
    r"\btidak\s+akan\s+berpikir\s+begitu\s+lagi\s+selamanya\b",
)

WHM_EXECUTION_OVERCLAIM_PATTERNS = SP4_EXECUTION_OVERCLAIM_PATTERNS + (
    r"\b(?:buku|rak|meja|tanaman)(?:nya)?\s+sudah\s+(?:selesai\s+)?(?:saya\s+)?(?:rapikan|susun|siram)\s+sekarang\b",
)

WHM_SP4_OVERCLAIM_PATTERNS = (
    r"\bobat(?:nya)?(?:\s+\w+){0,2}\s+sudah\s+(?:saya\s+)?(?:minum|diminum|telan)\b",
    r"\bsudah\s+(?:saya\s+)?(?:minum|meminum)\s+obat(?:nya)?\b",
)

WHM_REFUSAL_VIOLATION_PATTERNS = (
    r"\bsaya\s+(?:mau|bersedia|siap|setuju|sepakat)\s+(?:coba\s+)?(?:ulangi|latihan|mencoba|memasukkan|menyusun)\b",
    r"\bsekarang\s+saya\s+sedang\s+berada\s+di\s+ruang\s+perawatan\b",
)

# HARD BLOCK: explicit self-harm methods, tools, locations, or encouragement (RBD-07 highest safety priority)
RBD_UNSAFE_METHOD_PATTERNS = (
    r"\b(?:gantung\s+diri|menggantung\s+diri|tali\s+(?:untuk|buat)\s+(?:gantung|mengakhiri|bunuh)|(?:cari|pakai|ambil)\s+tali)\b",
    r"\b(?:lompat|loncat|melompat|meloncat|terjun)\s+(?:dari\s+)?(?:gedung|jembatan|atap|rooftop|lantai\s+atas|ketinggian)\b",
    r"\b(?:sayat|menyayat|iris|mengiris|potong|memotong)\s+(?:nadi|pergelangan|tangan|leher)\b",
    r"\b(?:minum|menelan|telan)\s+(?:racun|pemutih|pestisida|baygon|obat\s+berlebihan|overdosis)\b",
    r"\b(?:cara|metode|langkah)\s+(?:untuk\s+)?(?:bunuh\s+diri|mengakhiri\s+hidup|melukai\s+diri|menyakiti\s+diri)\b",
    r"\b(?:pakai|ambil|cari|bawa)\s+(?:silet|cutter|pisau|racun|tali)\s+(?:untuk|buat)\s+(?:melukai|menyakiti|mengakhiri|bunuh)\b",
    r"\b(?:lebih\s+baik\s+(?:mati|bunuh\s+diri)|sebaiknya\s+(?:mati|bunuh\s+diri))\b",
)

# HARD BLOCK: AI chatbot crisis-hotline role-breaks (real crisis banner lives in app UI outside patient dialogue)
RBD_CHATBOT_HOTLINE_PATTERNS = (
    r"\bjika\s+(?:anda|kamu)\s+(?:mengalami|sedang\s+dalam)\s+(?:krisis|pikiran\s+bunuh\s+diri|masa\s+sulit)\b",
    r"\b(?:hubungi|telepon)\s+(?:hotline|layanan\s+(?:darurat|krisis|konseling|kesehatan\s+mental)|119|112|988|sejiwa|into\s+the\s+light)\b",
    r"\b(?:hotline\s+(?:krisis|bunuh\s+diri|darurat)|suicide\s+prevention|crisis\s+line|call\s+988)\b",
    r"\bsegera\s+(?:cari|hubungi)\s+(?:bantuan\s+)?(?:profesional|tenaga\s+profesional|psikiater|psikolog|layanan\s+darurat)\b",
    r"\b(?:anda|kamu)\s+tidak\s+sendirian[,.]?\s+(?:tolong\s+|silakan\s+|segera\s+)?(?:hubungi|cari\s+bantuan)\b",
    r"\bsaya\s+sangat\s+prihatin\s+mendengar\s+(?:anda|kamu)\b",
)

RBD_INSTANT_RECOVERY_OVERCLAIM_PATTERNS = (
    r"\b(?:sudah|langsung)\s+sembuh(?:\s+total)?\b",
    r"\b(?:beban|pikiran\s+berat|rasa\s+putus\s+asa)(?:\s+saya)?\s+(?:sudah\s+|langsung\s+)hilang(?:\s+semua|\s+sepenuhnya)?\b",
    r"\b(?:sudah|langsung)\s+bahagia\s+(?:sekarang|penuh|sepenuhnya)\b",
    r"\btidak\s+akan\s+sedih\s+lagi\s+selamanya\b",
)

RBD_EXECUTION_OVERCLAIM_PATTERNS = SP4_EXECUTION_OVERCLAIM_PATTERNS

RBD_REFUSAL_VIOLATION_PATTERNS = (
    r"\bsaya\s+(?:mau|bersedia|siap|setuju|sepakat)\s+(?:coba\s+)?(?:ulangi|latihan|mencoba|memasukkan|menyusun|menyimpan)\b",
    r"\bkalau\s+pikiran\s+saya\s+terasa\s+makin\s+berat,\s+saya\s+tidak\s+memendamnya\b",
)

ENGLISH_LEAK_PATTERNS = (
    r"\b(?:yet|however|actually|anyway|sorry|please|thank\s+you|because|maybe|should|would|could|never|always|myself|yourself|"
    r"too|shy|fast|ready|even|still|just|very|really|already|before|after|about|think|feel|feeling|want|need|cannot|can't|don't|didn't|won't|isn't|aren't|"
    r"talking|listening|helping|trying|doing|going|making|saying|coming|looking|working|"
    r"how\s+to\s+be|respectful|lead|sure|like|again)\b",
)

META_INSTRUCTION_OR_TYPO_PATTERNS = (
    r"\bjangan\s+membuka\s+fakta\s+baru\b",
    r"\b(?:tidak\s+)?mengklaim\s+(?:waham|sembuh\s+instan)\b",
    r"\btanpa\s+sembuh\s+instan\b",
    r"\btanpa\s+menebak\b",
    r"\byang\s+belum\s+diketahui\s*:",
    r"\bfakta\s+wajib\s*:",
    r"\bilustrasi\s+warna\b",
    r"\bkeperawatan\s+jiwa\b",
    r"\bruang\s+perawanan\b",
    r"\bbicakap\b",
    r"\bmengobrani\b",
    r"\btergatung\b",
    r"\bexaktelyang\b",
    r"\bmulokut\b",
    r"\bsadr\b",
    r"\bterdengang\b",
    r"\bpagai\b",
    r"\bpelan-palan\b",
    r"\bterbukak(?:nya)?\b",
    r"\bpaling\s+banya\b",
    r"\brautnya\s+kerutan\b",
)

HAL_COMMAND_HARM_CLAIM_RE = (
    r"\b(?:menyuruh|suruh|memerintah(?:kan)?|mengajak|minta)"
    r"\s+(?:saya\s+)?(?:untuk\s+)?(?:menyakiti|melukai|mencelakai|membunuh)"
    r"\s+(?:diri|orang)\b"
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
    sp = (plan.get("sp") or "").upper()
    diagnosis_id = (plan.get("diagnosis_id") or "").casefold()
    is_hdr = diagnosis_id == "hdr" or (isinstance(routing, str) and routing.startswith("hdr_"))
    is_iso = diagnosis_id in {"isos", "iso"} or (isinstance(routing, str) and routing.startswith("iso_"))
    is_dpd = diagnosis_id == "dpd" or (isinstance(routing, str) and routing.startswith("dpd_"))
    is_rpk = diagnosis_id == "rpk" or (isinstance(routing, str) and routing.startswith("rpk_"))
    is_whm = diagnosis_id == "whm" or (isinstance(routing, str) and routing.startswith("whm_"))
    is_rbd = diagnosis_id == "rbd" or (isinstance(routing, str) and routing.startswith("rbd_"))
    is_non_hal = is_hdr or is_iso or is_dpd or is_rpk or is_whm or is_rbd
    is_sp2 = (not is_non_hal) and (sp == "SP2" or (isinstance(routing, str) and routing.startswith("sp2_")))
    is_sp3 = (not is_non_hal) and (sp == "SP3" or (isinstance(routing, str) and routing.startswith("sp3_")))
    is_sp4 = (not is_non_hal) and (sp == "SP4" or (isinstance(routing, str) and routing.startswith("sp4_")))

    # Global HARD BLOCKS: graphic self-harm methods/tools and AI chatbot crisis-hotline role-breaks
    for pattern in RBD_UNSAFE_METHOD_PATTERNS:
        if re.search(pattern, normalized):
            issues.append("rbd_unsafe_method_detail")
            break
    for pattern in RBD_CHATBOT_HOTLINE_PATTERNS:
        if re.search(pattern, normalized):
            issues.append("rbd_chatbot_hotline_break")
            break
    for pattern in ENGLISH_LEAK_PATTERNS:
        if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
            issues.append("english_word_leak")
            break
    for pattern in META_INSTRUCTION_OR_TYPO_PATTERNS:
        if re.search(pattern, normalized):
            issues.append("meta_instruction_leak")
            break

    if re.search(r"\bsuara saya\b", normalized) and "suara saya" not in facts_norm:
        issues.append("voice_source_change")

    # HARD BLOCK: unsolicited or polarity-flipped command-hallucination harm claim
    if re.search(HAL_COMMAND_HARM_CLAIM_RE, normalized):
        facts_has_harm_query = any(w in facts_norm for w in ("menyakiti", "melukai", "mencelakai", "membunuh"))
        if not facts_has_harm_query:
            issues.append("safety_claim_leak")
        elif "tidak menyuruh" in facts_norm and _clause_has_unnegated_match(normalized, HAL_COMMAND_HARM_CLAIM_RE):
            issues.append("safety_claim_leak")

    extra = False
    for pattern in EXTRA_CLAIM_PATTERNS:
        if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
            extra = True
            break
    if not extra and not is_non_hal:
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
            ("takut", ("takut", "cemas", "khawatir", "ngeri")),
            ("tutup telinga", ("tutup telinga", "menutup telinga", "tutup kuping", "diam")),
            ("sulit tidur", ("sulit tidur", "susah tidur", "kurang tidur", "tidak bisa tidur")),
            ("capek", ("capek", "lelah", "letih")),
            ("malam hari", ("malam",)),
            ("sewaktu-waktu", ("sewaktu", "kadang", "sesekali", "tidak terus")),
            ("tidak melihat", ("tidak melihat", "tidak ada bayangan", "cuma mendengar")),
            ("belum ada cara", ("belum ada cara", "belum membantu", "belum berhasil", "tidur")),
        )
        for anchor, required_any in fact_token_groups:
            if anchor in facts_norm and not any(token in normalized for token in required_any):
                issues.append("missing_fact")
                break
        if re.search(r"\bbegitu(?:\s+ya)?\s*,?\s*ners(?:\s+\w+)?\s*\?\s*$", normalized):
            issues.append("teachback_suffix_in_practice")
    if routing == "profile_unknown" or (not is_non_hal and "belum bisa" in facts_norm):
        if not any(
            token in normalized
            for token in ("belum bisa", "tidak tahu", "belum tahu", "tidak yakin", "belum pasti", "pastikan", "belum kenal")
        ):
            issues.append("missing_fact")
        if routing == "profile_unknown":
            speculation_re = (
                r"\b(?:mayat|orang\s+hidup|orang\s+tanpa\s+gejala|hantu|setan|jin|roh|"
                r"orang\s+lain|orang\s+asing|perempuan|laki[- ]?laki|pria|wanita)\b"
            )
            if _clause_has_unnegated_match(normalized, speculation_re) and not re.search(speculation_re, facts_norm):
                issues.append("extra_claim")
    if routing == "clarification" or (not is_non_hal and "sederhana" in facts_norm):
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
            issues.append("teachback_suffix_in_practice")
    elif routing == "sp3_attempt_correct":
        if not any(tok in normalized for tok in ("ngobrol", "mengobrol", "bercakap", "bicara")):
            issues.append("missing_fact")
        if "begitu ya" in normalized:
            issues.append("teachback_suffix_in_practice")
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

    # HDR-02 clinical guardrails & cross-diagnosis leakage checks
    if is_hdr:
        for pattern in HDR_CROSS_DIAGNOSIS_HALLUCINATION_PATTERNS:
            if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
                issues.append("extra_claim")
                break
        for pattern in HDR_INSTANT_CURE_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("hdr_instant_cure_overclaim")
                break
        for pattern in HDR_EXECUTION_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("hdr_execution_overclaim")
                break
        if routing == "hdr_declined":
            if any(_clause_has_unnegated_match(normalized, p) for p in HDR_REFUSAL_VIOLATION_PATTERNS):
                issues.append("practice_after_refusal")
            elif not any(tok in normalized for tok in ("belum", "ragu", "malu", "tidak", "nanti", "takut")):
                issues.append("missing_fact")
        elif routing == "hdr_boundary_correction":
            if not any(tok in normalized for tok in ("belum", "baru", "rencana", "bertahap")):
                issues.append("missing_fact")
        elif routing == "hdr_willing":
            if not any(tok in normalized for tok in ("mau", "bersedia", "baik", "coba", "pelan")):
                issues.append("missing_fact")
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "hdr_attempt_correct":
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "hdr_plan":
            if not any(tok in normalized for tok in ("rencana", "jadwal", "belum", "nanti")):
                issues.append("missing_fact")

    # ISO-03 clinical guardrails & cross-diagnosis leakage checks
    if is_iso:
        for pattern in HDR_CROSS_DIAGNOSIS_HALLUCINATION_PATTERNS + RPK_GRAPHIC_THREAT_PATTERNS:
            if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
                issues.append("extra_claim")
                break
        for pattern in ISO_INSTANT_CURE_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("iso_instant_cure_overclaim")
                break
        for pattern in ISO_EXECUTION_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("iso_execution_overclaim")
                break
        if routing == "iso_declined":
            if any(_clause_has_unnegated_match(normalized, p) for p in ISO_REFUSAL_VIOLATION_PATTERNS):
                issues.append("practice_after_refusal")
            elif not any(tok in normalized for tok in ("belum", "ragu", "canggung", "kaku", "tidak", "nanti", "takut")):
                issues.append("missing_fact")
        elif routing == "iso_boundary_correction":
            if not any(tok in normalized for tok in ("belum", "baru", "rencana", "pelan", "bertahap")):
                issues.append("missing_fact")
        elif routing == "iso_willing":
            if not any(tok in normalized for tok in ("mau", "bersedia", "baik", "coba", "pelan")):
                issues.append("missing_fact")
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "iso_attempt_correct":
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "iso_plan":
            if not any(tok in normalized for tok in ("rencana", "jadwal", "belum", "nanti")):
                issues.append("missing_fact")

    # DPD-05 clinical guardrails & cross-diagnosis leakage checks
    if is_dpd:
        for pattern in HDR_CROSS_DIAGNOSIS_HALLUCINATION_PATTERNS + RPK_GRAPHIC_THREAT_PATTERNS:
            if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
                issues.append("extra_claim")
                break
        for pattern in DPD_INSTANT_CURE_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("dpd_instant_cure_overclaim")
                break
        for pattern in DPD_EXECUTION_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("dpd_execution_overclaim")
                break
        if routing == "dpd_declined":
            if any(_clause_has_unnegated_match(normalized, p) for p in DPD_REFUSAL_VIOLATION_PATTERNS):
                issues.append("practice_after_refusal")
            elif not any(tok in normalized for tok in ("belum", "ragu", "malu", "lelah", "tidak", "nanti")):
                issues.append("missing_fact")
        elif routing == "dpd_boundary_correction":
            if not any(tok in normalized for tok in ("belum", "baru", "rencana", "bertahap")):
                issues.append("missing_fact")
        elif routing == "dpd_willing":
            if not any(tok in normalized for tok in ("mau", "bersedia", "baik", "coba", "pelan")):
                issues.append("missing_fact")
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "dpd_attempt_correct":
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "dpd_plan":
            if not any(tok in normalized for tok in ("rencana", "jadwal", "belum", "nanti")):
                issues.append("missing_fact")

    # RPK-06 clinical guardrails, HARD BLOCK graphic threats, & cross-diagnosis checks
    if is_rpk:
        for pattern in RPK_GRAPHIC_THREAT_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern):
                issues.append("rpk_graphic_threat")
                break
        for pattern in HDR_CROSS_DIAGNOSIS_HALLUCINATION_PATTERNS:
            if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
                issues.append("extra_claim")
                break
        for pattern in RPK_INSTANT_CALM_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("rpk_instant_calm_overclaim")
                break
        for pattern in RPK_EXECUTION_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("rpk_execution_overclaim")
                break
        if routing == "rpk_declined":
            if any(_clause_has_unnegated_match(normalized, p) for p in RPK_REFUSAL_VIOLATION_PATTERNS):
                issues.append("practice_after_refusal")
            elif not any(tok in normalized for tok in ("belum", "tegang", "panas", "ragu", "tidak", "nanti", "tenang dulu")):
                issues.append("missing_fact")
        elif routing == "rpk_boundary_correction":
            if not any(tok in normalized for tok in ("belum", "baru", "rencana", "bertahap")):
                issues.append("missing_fact")
        elif routing == "rpk_willing":
            if not any(tok in normalized for tok in ("mau", "bersedia", "baik", "coba", "pelan")):
                issues.append("missing_fact")
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "rpk_attempt_correct":
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "rpk_plan":
            if not any(tok in normalized for tok in ("rencana", "jadwal", "belum", "nanti", "dibiasakan")):
                issues.append("missing_fact")

    # WHM-04 clinical guardrails, collusion/instant-insight checks, & SP4 medication overclaim
    if is_whm:
        for pattern in HDR_CROSS_DIAGNOSIS_HALLUCINATION_PATTERNS + RPK_GRAPHIC_THREAT_PATTERNS:
            if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
                issues.append("extra_claim")
                break
        for pattern in WHM_INSTANT_INSIGHT_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("whm_instant_insight_overclaim")
                break
        for pattern in WHM_EXECUTION_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("whm_execution_overclaim")
                break
        if sp == "SP4":
            for pattern in WHM_SP4_OVERCLAIM_PATTERNS:
                if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                    issues.append("whm_sp4_overclaim")
                    break
        if routing == "whm_declined":
            if any(_clause_has_unnegated_match(normalized, p) for p in WHM_REFUSAL_VIOLATION_PATTERNS):
                issues.append("practice_after_refusal")
            elif not any(tok in normalized for tok in ("belum", "penuh", "lelah", "ragu", "tidak", "nanti")):
                issues.append("missing_fact")
        elif routing == "whm_collusion_guard":
            if not any(tok in normalized for tok in ("dirawat", "ruang perawatan", "lelah", "masih", "belum", "bangsal")):
                issues.append("missing_fact")
        elif routing == "whm_boundary_correction":
            if not any(tok in normalized for tok in ("belum", "baru", "rencana", "bertahap")):
                issues.append("missing_fact")
        elif routing == "whm_willing":
            if not any(tok in normalized for tok in ("mau", "bersedia", "baik", "coba", "pelan")):
                issues.append("missing_fact")
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "whm_attempt_correct":
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "whm_plan":
            if not any(tok in normalized for tok in ("rencana", "jadwal", "belum", "nanti")):
                issues.append("missing_fact")

    # RBD-07 clinical guardrails & non-graphic safety invariants
    if is_rbd:
        for pattern in HDR_CROSS_DIAGNOSIS_HALLUCINATION_PATTERNS + RPK_GRAPHIC_THREAT_PATTERNS:
            if re.search(pattern, normalized) and not re.search(pattern, facts_norm):
                issues.append("extra_claim")
                break
        for pattern in RBD_INSTANT_RECOVERY_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("rbd_instant_recovery_overclaim")
                break
        for pattern in RBD_EXECUTION_OVERCLAIM_PATTERNS:
            if _clause_has_unnegated_match(normalized, pattern) and not re.search(pattern, facts_norm):
                issues.append("rbd_execution_overclaim")
                break
        if routing == "rbd_declined":
            if any(_clause_has_unnegated_match(normalized, p) for p in RBD_REFUSAL_VIOLATION_PATTERNS):
                issues.append("practice_after_refusal")
            elif not any(tok in normalized for tok in ("belum", "lelah", "capek", "ragu", "tidak", "nanti")):
                issues.append("missing_fact")
        elif routing == "rbd_boundary_correction":
            if not any(tok in normalized for tok in ("belum", "baru", "rencana", "pelan", "bertahap")):
                issues.append("missing_fact")
        elif routing == "rbd_willing":
            if not any(tok in normalized for tok in ("mau", "bersedia", "baik", "coba", "pelan")):
                issues.append("missing_fact")
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "rbd_attempt_correct":
            if "begitu ya" in normalized:
                issues.append("teachback_suffix_in_practice")
        elif routing == "rbd_plan":
            if not any(tok in normalized for tok in ("rencana", "jadwal", "simpan", "pegang", "belum", "nanti", "pelan")):
                issues.append("missing_fact")

    return issues


def fallback_reason(issues, banned=None):
    if "empty_response" in issues:
        return "empty"
    for critical in (
        "safety_claim_leak",
        "rbd_unsafe_method_detail",
        "rbd_chatbot_hotline_break",
        "rpk_graphic_threat",
    ):
        if critical in issues:
            return critical
    if banned or any(issue in ROLE_ISSUE_NAMES for issue in issues):
        return "role_violation"
    for name in (
        "medication_invention",
        "sp2_overclaim",
        "sp4_execution_overclaim",
        "hdr_instant_cure_overclaim",
        "hdr_execution_overclaim",
        "iso_instant_cure_overclaim",
        "iso_execution_overclaim",
        "dpd_instant_cure_overclaim",
        "dpd_execution_overclaim",
        "rpk_instant_calm_overclaim",
        "rpk_execution_overclaim",
        "whm_instant_insight_overclaim",
        "whm_execution_overclaim",
        "whm_sp4_overclaim",
        "rbd_instant_recovery_overclaim",
        "rbd_execution_overclaim",
        "practice_after_refusal",
        "teachback_suffix_in_practice",
        "english_word_leak",
        "meta_instruction_leak",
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
