"""Evidence-grounded hybrid SP1 debrief with deterministic Quote Verifier.

Extends `scenarios.debrief.evaluate_sp1_session` so paraphrased student empathy
and post-practice evaluation are recognized with verbatim transcript quotes,
while enforcing hard clinical guardrails via `verify_debrief_evidence`:
  - Every cited quote must exist verbatim in the matching speaker's transcript turns.
  - No `met` claim is allowed without verified verbatim evidence.
  - Teach-back can never be promoted to practice.
  - Refusal (`willingness == "declined"`) always keeps practice & evaluation `not_evaluable`.
  - Any unverified proposal from an optional LLM evaluator is deterministically rejected.
"""

from __future__ import annotations

import re
from copy import deepcopy
from typing import Callable

from scenarios.clinical_fact_guard import normalize_text
from scenarios.debrief import evaluate_sp1_session
from scenarios.sp1_nlu import normalize_asr_text

STUDENT_CRITERIA = (
    ("communication", "non_judgemental"),
    ("communication", "empathy"),
    ("communication", "respects_refusal"),
    ("sp_execution", "explanation"),
    ("sp_execution", "offer"),
    ("sp_execution", "evaluation"),
)

PATIENT_CRITERIA = (
    ("sp_execution", "willingness"),
    ("sp_execution", "practice"),
)

PARAPHRASED_EMPATHY_PHRASES = (
    "pasti tidak nyaman",
    "pasti bikin takut",
    "pasti menakutkan",
    "wajar kalau takut",
    "wajar kalau cemas",
    "saya mengerti itu berat",
    "saya memahami perasaan",
    "saya mengerti perasaan",
    "terima kasih sudah mau berbagi",
    "terima kasih sudah cerita",
    "pelan pelan saja",
    "tidak usah buru buru",
    "saya temani",
    "tidak apa apa kalau belum siap",
    "saya menghargai",
    "saya tidak memaksa",
)

PARAPHRASED_EVALUATION_PHRASES = (
    "gimana rasanya",
    "gimana perasaannya",
    "bagaimana perasaannya",
    "apa yang bapak rasakan setelah",
    "apa yang dirasakan setelah",
    "rasanya setelah mencoba",
    "rasanya habis mencoba",
    "rasanya setelah bilang",
    "rasanya habis bilang",
    "setelah bapak coba tadi",
    "sudah paham langkahnya",
    "coba ulangi langkahnya dengan bahasa",
)


def _collapse_ws(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def _quote_exists_in_turns(quote: str, turns: list[dict], speaker_key: str) -> dict | None:
    """Verify a quote appears verbatim (allowing 180-char '...' truncation) in speaker turns."""
    q = _collapse_ws(quote)
    if not q:
        return None
    truncated = q.endswith("...")
    prefix = q[:-3].rstrip() if truncated else q
    if not prefix:
        return None
    for turn in turns:
        raw = _collapse_ws(turn.get(speaker_key) or "")
        if not raw:
            continue
        if truncated:
            if prefix in raw:
                return turn
        elif q in raw:
            return turn
    return None


def _is_teachback_turn(turn: dict) -> bool:
    if turn.get("routing") == "sp1_teachback":
        return True
    patient_norm = normalize_text(turn.get("patient") or "")
    return "begitu ya" in patient_norm


def verify_debrief_evidence(debrief: dict, history: list[dict]) -> dict:
    """Deterministically verify all quotes and clinical-evidence invariants in a debrief."""
    issues: list[str] = []
    checked_quotes = 0

    for section, name in STUDENT_CRITERIA + PATIENT_CRITERIA:
        speaker = "user" if (section, name) in STUDENT_CRITERIA else "patient"
        item = (debrief.get(section) or {}).get(name) or {}
        status = item.get("status")
        quotes = item.get("quotes") or []

        matched_turns: list[dict] = []
        for q in quotes:
            checked_quotes += 1
            matched = _quote_exists_in_turns(q, history, speaker)
            if matched is None:
                issues.append(f"fabricated_quote:{section}.{name}")
            else:
                matched_turns.append(matched)

        # Ungrounded `met` check (except `non_judgemental` which may be met by absence of dismissal)
        if status == "met" and name != "non_judgemental" and not matched_turns:
            issues.append(f"ungrounded_met_claim:{section}.{name}")

        # Practice must never cite a teach-back turn
        if section == "sp_execution" and name == "practice" and status == "met":
            if matched_turns and all(_is_teachback_turn(t) for t in matched_turns):
                issues.append("teachback_confused_as_practice")

    willingness_status = ((debrief.get("sp_execution") or {}).get("willingness") or {}).get("status")
    practice_status = ((debrief.get("sp_execution") or {}).get("practice") or {}).get("status")
    eval_status = ((debrief.get("sp_execution") or {}).get("evaluation") or {}).get("status")
    if willingness_status == "declined":
        if practice_status != "not_evaluable":
            issues.append("practice_claimed_after_refusal")
        if eval_status != "not_evaluable":
            issues.append("evaluation_claimed_after_refusal")

    return {
        "verified": len(issues) == 0,
        "issues": issues,
        "checked_quotes": checked_quotes,
    }


def _find_paraphrased_empathy(history: list[dict]) -> dict | None:
    for turn in history:
        if turn.get("event") in {"dismissive", "mixed_apology"}:
            continue
        canon = normalize_asr_text(turn.get("user") or "")
        if any(p in canon for p in PARAPHRASED_EMPATHY_PHRASES):
            return turn
    return None


def _find_paraphrased_evaluation(history: list[dict]) -> dict | None:
    # Must occur AFTER a practice attempt turn (never before practice!)
    practice_idx = None
    for idx, turn in enumerate(history):
        if _is_teachback_turn(turn):
            continue
        routing = turn.get("routing")
        patient_norm = normalize_text(turn.get("patient") or "")
        if routing in {"sp1_attempt_correct", "sp1_attempt_incorrect"} or "pergi saya tidak mau dengar" in patient_norm or "terus bagaimana" in patient_norm:
            practice_idx = idx
            break
    if practice_idx is None:
        return None
    for turn in history[practice_idx + 1 :]:
        canon = normalize_asr_text(turn.get("user") or "")
        if any(p in canon for p in PARAPHRASED_EVALUATION_PHRASES):
            return turn
    return None


def _clip_quote(text: str) -> str:
    clean = (text or "").strip()
    return clean if len(clean) <= 180 else clean[:177] + "..."


def evaluate_sp1_session_hybrid(
    history: list[dict],
    spec: dict | None = None,
    *,
    llm_evaluator: Callable[[list[dict], dict], dict] | None = None,
) -> dict:
    """Evaluate an SP1 transcript with paraphrased evidence + strict Quote Verifier."""
    base = evaluate_sp1_session(history, spec)
    result = deepcopy(base)
    rejected_proposals: list[dict] = []

    # 1. ASR-resilient paraphrased empathy upgrade (only if not already met)
    if result["communication"]["empathy"]["status"] != "met":
        emp_turn = _find_paraphrased_empathy(history)
        if emp_turn is not None:
            result["communication"]["empathy"] = {
                "status": "met",
                "quotes": [_clip_quote(emp_turn["user"])],
                "note": "paraphrased_empathy_verified",
            }
            if result["communication"]["non_judgemental"]["status"] == "met" and not result["communication"]["non_judgemental"]["quotes"]:
                result["communication"]["non_judgemental"]["quotes"] = [_clip_quote(emp_turn["user"])]

    # 2. ASR-resilient paraphrased evaluation upgrade (only when practice actually occurred)
    if (
        result["sp_execution"]["practice"]["status"] in {"met", "incorrect"}
        and result["sp_execution"]["evaluation"]["status"] != "met"
    ):
        eval_turn = _find_paraphrased_evaluation(history)
        if eval_turn is not None:
            result["sp_execution"]["evaluation"] = {
                "status": "met",
                "quotes": [_clip_quote(eval_turn["user"])],
                "note": "paraphrased_evaluation_verified",
            }

    # 3. Optional LLM evaluator hook — strictly sandboxed by deterministic Quote Verifier
    if llm_evaluator is not None:
        proposed = llm_evaluator(deepcopy(history), deepcopy(result))
        if isinstance(proposed, dict):
            # Only allow LLM to propose upgrades to communication.empathy or sp_execution.evaluation,
            # and verify every proposed change against hard transcript invariants.
            candidate = deepcopy(result)
            allowed_slots = (("communication", "empathy"), ("sp_execution", "evaluation"), ("sp_execution", "practice"))
            for section, name in allowed_slots:
                prop_item = (proposed.get(section) or {}).get(name)
                if not isinstance(prop_item, dict):
                    continue
                if prop_item == result[section][name]:
                    continue
                test_doc = deepcopy(candidate)
                test_doc[section][name] = {
                    "status": prop_item.get("status", result[section][name]["status"]),
                    "quotes": list(prop_item.get("quotes") or []),
                    "note": prop_item.get("note", "llm_evidence_verified"),
                }
                check = verify_debrief_evidence(test_doc, history)
                if check["verified"]:
                    candidate = test_doc
                else:
                    rejected_proposals.append({
                        "criterion": f"{section}.{name}",
                        "proposed_status": prop_item.get("status"),
                        "proposed_quotes": list(prop_item.get("quotes") or []),
                        "rejection_reasons": check["issues"],
                    })
            result = candidate

    verification = verify_debrief_evidence(result, history)
    if not verification["verified"]:
        # Ultimate failsafe: revert to deterministic base if anything failed verification
        rejected_proposals.append({"criterion": "global_failsafe", "rejection_reasons": verification["issues"]})
        result = deepcopy(base)
        verification = verify_debrief_evidence(result, history)

    result["verification"] = {
        **verification,
        "rejected_proposals": rejected_proposals,
    }
    result["evaluator_version"] = "sp1_debrief_hybrid_v1_evidence_grounded"
    return result
