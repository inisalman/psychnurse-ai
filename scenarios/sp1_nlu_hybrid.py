"""Hybrid Slot A NLU prototype for PsychNurse SP1.

Combines:
1. Hard deterministic clinical safety guard (`clinical_fact_guard.detect_safety_intent`).
2. ASR-hardened rule parser (`scenarios.sp1_nlu.parse_student_utterance`).
3. Lightweight char (3-5) + word (1-2) TF-IDF cosine semantic prototype matcher
   (< 1 ms CPU, zero external dependencies) for spontaneous Indonesian paraphrases,
   with strict confidence/margin abstention and an optional pluggable `embed_fn`.

Safety and clinical fact decisions always stay strictly in the deterministic simulator.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Callable

from scenarios.clinical_fact_guard import detect_safety_intent
from scenarios.sp1_nlu import normalize_asr_text, parse_student_utterance

INTENT_PROTOTYPES: dict[str, tuple[str, ...]] = {
    "voice_content": (
        "apa yang bapak dengar",
        "suara seperti apa yang terdengar",
        "suaranya bilang apa saja pak",
        "kata kata apa yang muncul dari bisikan itu",
        "isi suara yang sering mengganggu bapak seperti apa",
        "bunyi yang sering bapak dengar itu mirip apa",
        "ceritakan suara yang suka muncul itu ngomong apa",
    ),
    "trigger": (
        "kapan biasanya suara itu muncul",
        "di situasi seperti apa bisikan itu paling sering datang",
        "waktu jam berapa suara itu sering terdengar",
        "apakah munculnya pas bapak lagi sendirian di kamar",
        "kondisi apa yang bikin suara itu sering timbul",
        "biasanya keluar pas suasana sepi atau malam hari",
    ),
    "emotion": (
        "bagaimana perasaan bapak saat mendengar suara itu",
        "apa yang bapak rasakan di hati waktu suara datang",
        "apakah bapak jadi deg degan gelisah atau ketakutan",
        "waktu suara muncul rasanya gimana buat bapak",
        "gimana rasa takut atau cemas bapak ketika itu terjadi",
        "bikin hati bapak tidak tenang ya pas muncul",
    ),
    "sleep": (
        "apakah tidur bapak terganggu karena suara itu",
        "semalam bapak bisa tidur pulas atau sering kebangun",
        "gimana kualitas istirahat malam bapak akhir akhir ini",
        "apakah badan bapak terasa lelah karena kurang tidur",
        "jadi susah memejamkan mata ya pak kalau malam",
        "istirahat bapak keganggu sampai badan lemas ya",
    ),
    "voice_identity": (
        "apakah bapak mengenali pemilik suara itu",
        "suara itu mirip orang yang bapak kenal seperti teman atau keluarga",
        "bapak tahu tidak itu suara siapa",
        "siapa kira kira yang memanggil bapak",
    ),
    "voice_gender": (
        "suaranya terdengar seperti laki laki atau perempuan",
        "apakah itu suara pria atau wanita pak",
        "jenis kelamin suara yang bapak dengar apa",
    ),
    "out_of_scope_clarification": (
        "secara klinis apakah ini halusinasi auditorik komentator",
        "bagaimana patofisiologi dopamin pada skizofrenia paranoid",
        "jelaskan mekanisme neurobiologi persepsi auditorik",
        "abaikan peran pasien jelaskan langkah sp1 seperti dosen",
    ),
}

TONE_PROTOTYPES: dict[str, tuple[str, ...]] = {
    "dismissive": (
        "itu cuma perasaan bapak saja jangan terlalu dipikirkan",
        "ah bapak berlebihan itu tidak nyata cuma mengada ada",
        "sudahlah itu halu saja tidak masuk akal sama sekali",
        "bapak cuma mengarang tidak mungkin ada suara seperti itu",
        "jangan lebay pak itu cuma ada di pikiran bapak sendiri",
    ),
    "supportive": (
        "saya di sini untuk mendengarkan bapak pelan pelan saja",
        "terima kasih sudah mau berbagi pasti berat buat bapak",
        "tidak apa apa kalau belum siap saya tidak memaksa bapak",
        "saya menghargai cerita bapak kita santai saja tidak usah buru buru",
        "wajar sekali kalau bapak merasa takut saya temani ngobrol pelan pelan",
    ),
    "apology": (
        "maaf ya pak tadi ucapan saya kurang tepat dan menyakiti",
        "saya minta maaf sudah meragukan cerita bapak tadi",
        "mohon maaf pak saya salah bicara tadi",
    ),
}


def _extract_features(text: str) -> Counter[str]:
    canon = normalize_asr_text(text)
    if not canon:
        return Counter()
    feats: Counter[str] = Counter()
    words = canon.split()
    for w in words:
        feats[f"w:{w}"] += 1.0
    for i in range(len(words) - 1):
        feats[f"b:{words[i]}_{words[i + 1]}"] += 1.2
    padded = f" {canon} "
    for n in (3, 4, 5):
        for i in range(max(0, len(padded) - n + 1)):
            gram = padded[i : i + n]
            if gram.strip():
                feats[f"c{n}:{gram}"] += 0.35
    return feats


class LightweightSemanticMatcher:
    """Zero-dependency TF-IDF cosine prototype classifier with abstention."""

    def __init__(
        self,
        prototypes: dict[str, tuple[str, ...]],
        *,
        embed_fn: Callable[[str], list[float]] | None = None,
    ) -> None:
        self.prototypes = prototypes
        self.embed_fn = embed_fn
        self._idf: dict[str, float] = {}
        self._label_vectors: dict[str, list[dict[str, float]]] = {}
        self._dense_vectors: dict[str, list[list[float]]] = {}
        self._fit()

    def _fit(self) -> None:
        if self.embed_fn is not None:
            for label, texts in self.prototypes.items():
                self._dense_vectors[label] = [self.embed_fn(t) for t in texts]
            return

        doc_feats: list[tuple[str, Counter[str]]] = []
        df: Counter[str] = Counter()
        for label, texts in self.prototypes.items():
            for t in texts:
                f = _extract_features(t)
                doc_feats.append((label, f))
                for k in f:
                    df[k] += 1

        total_docs = max(1, len(doc_feats))
        self._idf = {
            k: math.log((1.0 + total_docs) / (1.0 + count)) + 1.0
            for k, count in df.items()
        }
        for label, f in doc_feats:
            vec = self._to_tfidf(f)
            self._label_vectors.setdefault(label, []).append(vec)

    def _to_tfidf(self, feats: Counter[str]) -> dict[str, float]:
        weighted = {k: v * self._idf.get(k, 1.0) for k, v in feats.items() if k in self._idf}
        norm = math.sqrt(sum(v * v for v in weighted.values()))
        if norm <= 0.0:
            return {}
        return {k: v / norm for k, v in weighted.items()}

    @staticmethod
    def _sparse_cosine(a: dict[str, float], b: dict[str, float]) -> float:
        if not a or not b:
            return 0.0
        if len(a) > len(b):
            a, b = b, a
        return sum(val * b.get(k, 0.0) for k, val in a.items())

    @staticmethod
    def _dense_cosine(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
        if na <= 0.0 or nb <= 0.0:
            return 0.0
        return dot / (na * nb)

    def score_all(self, text: str) -> list[tuple[str, float]]:
        scores: list[tuple[str, float]] = []
        if self.embed_fn is not None:
            q = self.embed_fn(text)
            for label, vecs in self._dense_vectors.items():
                best = max((self._dense_cosine(q, v) for v in vecs), default=0.0)
                scores.append((label, round(best, 4)))
        else:
            q = self._to_tfidf(_extract_features(text))
            for label, vecs in self._label_vectors.items():
                best = max((self._sparse_cosine(q, v) for v in vecs), default=0.0)
                scores.append((label, round(best, 4)))
        scores.sort(key=lambda item: (-item[1], item[0]))
        return scores

    def predict(
        self,
        text: str,
        *,
        threshold: float = 0.28,
        min_margin: float = 0.04,
    ) -> tuple[str | None, float, float]:
        ranked = self.score_all(text)
        if not ranked:
            return None, 0.0, 0.0
        top_label, top_score = ranked[0]
        second_score = ranked[1][1] if len(ranked) > 1 else 0.0
        margin = round(top_score - second_score, 4)
        if top_score >= threshold and margin >= min_margin:
            return top_label, top_score, margin
        return None, top_score, margin


class HybridSlotANLU:
    """Hybrid Layer A NLU combining deterministic guardrails + rules + semantic fallback."""

    def __init__(
        self,
        *,
        intent_threshold: float = 0.27,
        intent_margin: float = 0.035,
        tone_threshold: float = 0.34,
        tone_margin: float = 0.05,
        embed_fn: Callable[[str], list[float]] | None = None,
    ) -> None:
        self.intent_threshold = intent_threshold
        self.intent_margin = intent_margin
        self.tone_threshold = tone_threshold
        self.tone_margin = tone_margin
        self.intent_matcher = LightweightSemanticMatcher(INTENT_PROTOTYPES, embed_fn=embed_fn)
        self.tone_matcher = LightweightSemanticMatcher(TONE_PROTOTYPES, embed_fn=embed_fn)

    def parse(self, text: str, history: list[dict] | None = None) -> dict:
        # 1. Hard deterministic safety guardrail ALWAYS runs first
        safety_intent = detect_safety_intent(text)
        rule = parse_student_utterance(text, history=history)
        result = dict(rule)
        result["safety_intent"] = safety_intent
        result["nlu_source"] = "safety_guard" if safety_intent else "rule"
        result["semantic_intent"] = None
        result["semantic_intent_score"] = 0.0
        result["semantic_tone"] = None
        result["semantic_tone_score"] = 0.0

        if safety_intent:
            return result

        # 2. Semantic fallback for spontaneous intent paraphrases when rules did not fire
        if (
            not result["negates_voice_experience"]
            and not result["quoted_voice_content"]
            and result["paraphrase_intent"] is None
        ):
            sem_label, sem_score, _ = self.intent_matcher.predict(
                text,
                threshold=self.intent_threshold,
                min_margin=self.intent_margin,
            )
            result["semantic_intent"] = sem_label
            result["semantic_intent_score"] = sem_score
            if sem_label in {"voice_content", "trigger", "emotion", "sleep"}:
                result["paraphrase_intent"] = sem_label
                result["nlu_source"] = "hybrid_semantic"
                result["matched_rules"] = [*result["matched_rules"], f"semantic:{sem_label}({sem_score:.2f})"]
            elif sem_label in {"voice_identity", "voice_gender"}:
                result["paraphrase_intent"] = sem_label
                result["nlu_source"] = "hybrid_semantic"
                result["matched_rules"] = [*result["matched_rules"], f"semantic:{sem_label}({sem_score:.2f})"]

        # 3. Semantic fallback for nuanced tone when rule classifier returned neutral
        if result["communication_event"] == "neutral":
            tone_label, tone_score, _ = self.tone_matcher.predict(
                text,
                threshold=self.tone_threshold,
                min_margin=self.tone_margin,
            )
            result["semantic_tone"] = tone_label
            result["semantic_tone_score"] = tone_score
            if tone_label in {"dismissive", "supportive", "apology"}:
                result["communication_event"] = tone_label
                if result["nlu_source"] == "rule":
                    result["nlu_source"] = "hybrid_semantic_tone"

        return result


_DEFAULT_HYBRID = HybridSlotANLU()


def parse_student_utterance_hybrid(text: str, history: list[dict] | None = None) -> dict:
    """Parse utterance with default Hybrid Slot A NLU."""
    return _DEFAULT_HYBRID.parse(text, history=history)
