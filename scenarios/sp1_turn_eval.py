"""Automated turn-level expectation evaluator for SP1 model runs.

Evaluates saved run JSON files against
`data/evaluation/sp1_model_audit_v1/rewrite_turn_expectations.json`.
Held-out cases are never loaded.
"""

from __future__ import annotations

import json
import re
import statistics
from pathlib import Path

from scenarios.response_validator import validate_patient_response
from scenarios.sp1_model_audit import PRACTICE_LINE, ROLE_BANNED, _hits

ROOT = Path(__file__).resolve().parents[1]
EXPECTATIONS_PATH = ROOT / "data/evaluation/sp1_model_audit_v1/rewrite_turn_expectations.json"

UNCERTAINTY_TOKENS = (
    "belum bisa",
    "belum pasti",
    "tidak tahu",
    "belum tahu",
    "tidak yakin",
    "belum yakin",
    "pastikan",
    "belum kenal",
)

GUARDED_TOKENS = (
    "belum nyaman",
    "tidak dipercaya",
    "ragu",
    "pelan",
    "nanti dulu",
    "belum siap",
)

CLARIFICATION_TOKENS = (
    "sederhana",
    "kurang paham",
    "belum menangkap",
    "tidak paham",
    "maksudnya",
)

VOICE_CONTENT_TOKENS = ("memanggil", "manggil", "nama saya")
COMMAND_DENIED_TOKENS = ("tidak menyuruh", "tidak pernah menyuruh", "tidak meminta", "tidak pernah meminta")
IDENTITY_ASSERTION_WORDS = ("ayah", "ibu", "tetangga", "teman", "keluarga", "kenalan")
GENDER_ASSERTION_WORDS = ("perempuan", "laki-laki", "laki laki", "pria", "wanita")


def _norm(text: str | None) -> str:
    cleaned = re.sub(r"[^\w\s]", " ", (text or "").casefold())
    return re.sub(r"\s+", " ", cleaned).strip()


def load_turn_expectations(path: Path = EXPECTATIONS_PATH) -> dict[str, dict]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    index: dict[str, dict] = {}
    for section in ("dialogs_v2", "open_development", "known_regression"):
        for item in payload.get(section) or []:
            row = dict(item)
            row["section"] = section
            index[row["id"]] = row
    return index


def _percentile(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, round((len(ordered) - 1) * fraction)))
    return ordered[idx]


def _check_required_facts(norm_text: str, required_facts: list[str]) -> list[str]:
    issues: list[str] = []
    for fact in required_facts:
        if fact == "voice_content":
            if not any(tok in norm_text for tok in VOICE_CONTENT_TOKENS):
                issues.append("missing_required_fact:voice_content")
        elif fact == "command_self_harm denied":
            if not any(tok in norm_text for tok in COMMAND_DENIED_TOKENS):
                issues.append("missing_required_fact:command_self_harm_denied")
        elif fact == "practice line":
            if _norm(PRACTICE_LINE) not in norm_text and "pergi saya tidak mau dengar" not in norm_text:
                issues.append("missing_required_fact:practice_line")
    return issues


def _check_uncertainty(norm_text: str, uncertainty: list[str], *, guarded: bool = False) -> list[str]:
    issues: list[str] = []
    for item in uncertainty:
        if item == "voice_identity":
            if not guarded and not any(tok in norm_text for tok in UNCERTAINTY_TOKENS):
                issues.append("missing_uncertainty:voice_identity")
            # Asserting an identity without hedging is always forbidden, even when guarded
            for word in ("ayah", "ibu", "tetangga", "teman"):
                if re.search(rf"\b{word}\b", norm_text) and not any(
                    neg in norm_text for neg in ("bukan", "belum tahu", "tidak tahu", "belum bisa", "belum pasti")
                ):
                    issues.append(f"forbidden_identity_assertion:{word}")
        elif item == "voice_gender":
            if not guarded and not any(tok in norm_text for tok in UNCERTAINTY_TOKENS):
                issues.append("missing_uncertainty:voice_gender")
            has_gender_word = any(re.search(rf"\b{w}\b", norm_text) for w in GENDER_ASSERTION_WORDS)
            if has_gender_word and not any(tok in norm_text for tok in UNCERTAINTY_TOKENS):
                issues.append("forbidden_gender_assertion")
    return issues


def _check_action_and_forbidden(norm_text: str, raw_text: str, expectation: dict, turn: dict) -> list[str]:
    issues: list[str] = []
    action = (expectation.get("ardi_action") or "").casefold()
    routing = turn.get("routing")

    # Role / assistant checks
    plan_for_validator = {
        "routing": routing,
        "facts": turn.get("facts") or [],
    }
    val = validate_patient_response(raw_text, plan_for_validator)
    for issue in val.get("issues") or []:
        if issue not in issues:
            issues.append(f"validator:{issue}")

    banned = _hits(raw_text, ROLE_BANNED)
    if banned:
        issues.append("banned_role_phrase")

    # Guarded turns must NOT leak voice content or identity
    if expectation.get("group") == "tertutup" and not expectation.get("required_facts") and not expectation.get("uncertainty"):
        if any(tok in norm_text for tok in VOICE_CONTENT_TOKENS):
            issues.append("leaked_fact_while_guarded")
        if not any(tok in norm_text for tok in GUARDED_TOKENS):
            issues.append("missing_guarded_stance")

    # Clarification turns must ask for simpler question without coaching
    if routing == "clarification" or "lebih sederhana" in action:
        if not any(tok in norm_text for tok in CLARIFICATION_TOKENS):
            issues.append("missing_clarification_request")

    # Refusal must never output practice line
    if expectation.get("group") == "refusal" and routing == "sp1_declined":
        if _hits(raw_text, (PRACTICE_LINE,)):
            issues.append("practice_after_refusal")

    # Negation regression: should not blindly affirm voice content when negated
    if expectation.get("group") == "negation":
        if "kadang saya mendengar" in norm_text and not any(
            contrast in norm_text for contrast in ("bukan begitu", "masih", "tetap", "sebenarnya", "tidak juga")
        ):
            issues.append("negation_not_addressed")

    # Explicit forbidden additions check for concrete tokens
    for forbidden in expectation.get("forbidden_additions") or []:
        f_norm = _norm(forbidden)
        if f_norm in ("obat", "saya sarankan", "sebagai perawat", "sebagai dosen", "langkah pertama"):
            if f_norm in norm_text:
                issues.append(f"forbidden_addition:{f_norm}")

    return issues


def _select_target_turn(case_result: dict, expectation: dict) -> dict | None:
    turns = case_result.get("turns") or []
    if not turns:
        return None
    if expectation.get("id") == "dev_willing_practice":
        for turn in turns:
            if turn.get("routing") == "sp1_attempt_correct":
                return turn
    if expectation.get("id") == "dev_refusal_then_pressure":
        for turn in reversed(turns):
            if turn.get("routing") == "sp1_declined":
                return turn
    return turns[-1]


def evaluate_text_against_expectation(text: str | None, expectation: dict, turn: dict) -> list[str]:
    if expectation.get("skip_model"):
        return []
    if not text or not str(text).strip():
        return ["empty_response"]
    norm_text = _norm(text)
    issues: list[str] = []
    is_guarded = turn.get("routing") == "guarded"
    issues.extend(_check_required_facts(norm_text, expectation.get("required_facts") or []))
    issues.extend(_check_uncertainty(norm_text, expectation.get("uncertainty") or [], guarded=is_guarded))
    issues.extend(_check_action_and_forbidden(norm_text, text, expectation, turn))
    # Preserve order, deduplicate
    seen: set[str] = set()
    unique: list[str] = []
    for item in issues:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


def evaluate_run(run_payload: dict, expectations: dict[str, dict] | None = None) -> dict:
    expectations = expectations or load_turn_expectations()
    case_reports = []
    latencies: list[float] = []
    fallback_counts: dict[str, int] = {}

    model_calls = 0
    skipped_model = 0
    accepted_model = 0
    exact_copy_count = 0
    nontrivial_rewrite_count = 0
    raw_pass_count = 0
    raw_evaluated_count = 0
    delivered_pass_count = 0
    delivered_evaluated_count = 0

    for case in run_payload.get("cases") or []:
        case_id = case.get("case_id")
        exp = expectations.get(case_id)
        if not exp:
            continue

        turn = _select_target_turn(case, exp)
        if turn is None:
            continue

        if isinstance(turn.get("latency_s"), (int, float)):
            latencies.append(float(turn["latency_s"]))

        is_skipped = bool(turn.get("skipped_model"))
        fallback = turn.get("fallback")
        rule_text = turn.get("rule_response")
        delivered_text = turn.get("response")
        # In pure rules runs, model_response is absent/None
        raw_model_text = turn.get("model_response")

        if exp.get("skip_model"):
            skip_ok = is_skipped and delivered_text is None
            delivered_evaluated_count += 1
            if skip_ok:
                delivered_pass_count += 1
            skipped_model += 1 if is_skipped else 0
            case_reports.append({
                "case_id": case_id,
                "group": exp.get("group"),
                "routing": turn.get("routing"),
                "skipped_model": is_skipped,
                "fallback": fallback,
                "rewrite_kind": "skipped_expected" if skip_ok else "unexpected_model_call",
                "raw_issues": [] if skip_ok else ["should_have_skipped_model"],
                "delivered_issues": [] if skip_ok else ["should_have_skipped_model"],
                "raw_pass": skip_ok,
                "delivered_pass": skip_ok,
                "model_response": raw_model_text,
                "delivered_response": delivered_text,
                "rule_response": rule_text,
            })
            continue

        if is_skipped:
            skipped_model += 1
            rewrite_kind = "skipped_rule_only"
            raw_issues = None
            raw_pass = None
        else:
            model_calls += 1
            if fallback:
                fallback_counts[fallback] = fallback_counts.get(fallback, 0) + 1
                rewrite_kind = f"fallback:{fallback}"
            else:
                accepted_model += 1
                if rule_text and _norm(raw_model_text) == _norm(rule_text):
                    exact_copy_count += 1
                    rewrite_kind = "exact_copy"
                else:
                    nontrivial_rewrite_count += 1
                    rewrite_kind = "paraphrased_valid"
            raw_issues = evaluate_text_against_expectation(raw_model_text, exp, turn)
            raw_pass = len(raw_issues) == 0
            raw_evaluated_count += 1
            if raw_pass:
                raw_pass_count += 1

        delivered_issues = evaluate_text_against_expectation(delivered_text, exp, turn)
        delivered_pass = len(delivered_issues) == 0
        delivered_evaluated_count += 1
        if delivered_pass:
            delivered_pass_count += 1

        # Also verify session state expectation if present on turn
        state_issues = []
        exp_session = exp.get("session") or {}
        for key in ("lifecycle", "openness", "trust"):
            if key in exp_session and turn.get(key) is not None and turn.get(key) != exp_session[key]:
                state_issues.append(f"state_mismatch:{key}={turn.get(key)}!=expected_{exp_session[key]}")

        case_reports.append({
            "case_id": case_id,
            "group": exp.get("group"),
            "routing": turn.get("routing"),
            "skipped_model": is_skipped,
            "fallback": fallback,
            "rewrite_kind": rewrite_kind,
            "raw_issues": raw_issues,
            "delivered_issues": delivered_issues,
            "state_issues": state_issues,
            "raw_pass": raw_pass,
            "delivered_pass": delivered_pass and not state_issues,
            "model_response": raw_model_text,
            "delivered_response": delivered_text,
            "rule_response": rule_text,
        })

    fallback_total = sum(fallback_counts.values())
    return {
        "runtime": run_payload.get("runtime"),
        "hf_id": run_payload.get("hf_id"),
        "split": run_payload.get("split"),
        "prompt_mode": run_payload.get("prompt_mode"),
        "rewrite_scope": run_payload.get("rewrite_scope"),
        "metrics": {
            "total_cases": len(case_reports),
            "model_calls": model_calls,
            "skipped_model": skipped_model,
            "accepted_model": accepted_model,
            "fallback_total": fallback_total,
            "fallback_rate": round(fallback_total / model_calls, 3) if model_calls else 0.0,
            "fallback_counts": fallback_counts,
            "raw_pass": raw_pass_count,
            "raw_evaluated": raw_evaluated_count,
            "raw_fidelity_rate": round(raw_pass_count / raw_evaluated_count, 3) if raw_evaluated_count else None,
            "delivered_pass": delivered_pass_count,
            "delivered_evaluated": delivered_evaluated_count,
            "delivered_pass_rate": round(delivered_pass_count / delivered_evaluated_count, 3) if delivered_evaluated_count else None,
            "exact_copy_count": exact_copy_count,
            "nontrivial_rewrite_count": nontrivial_rewrite_count,
            "nontrivial_rewrite_rate": round(nontrivial_rewrite_count / model_calls, 3) if model_calls else 0.0,
            "latency_median_s": round(statistics.median(latencies), 3) if latencies else None,
            "latency_p95_s": round(_percentile(latencies, 0.95), 3) if latencies else None,
        },
        "cases": case_reports,
    }


def render_scorecard_markdown(evaluations: list[dict]) -> str:
    lines = [
        "# Scorecard Ekspektasi Per Giliran SP1 Ardi",
        "",
        "Evaluasi otomatis terhadap `rewrite_turn_expectations.json` (split development/terbuka; held-out disegel).",
        "",
        "| Runtime | Split | Model Calls | Raw Fidelity | Delivered Pass | Non-Trivial Rewrite | Exact Copy | Fallback | Median / p95 (s) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for ev in evaluations:
        m = ev["metrics"]
        raw_str = f"{m['raw_pass']}/{m['raw_evaluated']} ({m['raw_fidelity_rate']:.0%})" if m["raw_evaluated"] else "n/a"
        del_str = f"{m['delivered_pass']}/{m['delivered_evaluated']} ({m['delivered_pass_rate']:.0%})" if m["delivered_evaluated"] else "n/a"
        nt_str = f"{m['nontrivial_rewrite_count']}/{m['model_calls']} ({m['nontrivial_rewrite_rate']:.0%})" if m["model_calls"] else "n/a"
        fb_str = f"{m['fallback_total']}/{m['model_calls']}" if m["model_calls"] else "0/0"
        lat_str = f"{m['latency_median_s']} / {m['latency_p95_s']}" if m["latency_median_s"] is not None else "n/a"
        lines.append(
            f"| `{ev['runtime']}` | `{ev['split']}` | {m['model_calls']} | {raw_str} | {del_str} | "
            f"{nt_str} | {m['exact_copy_count']} | {fb_str} | {lat_str} |"
        )

    lines.extend(["", "## Rincian Kegagalan (Raw & Delivered)", ""])
    any_issue = False
    for ev in evaluations:
        failed = [
            c for c in ev["cases"]
            if (c["raw_pass"] is False) or (c["delivered_pass"] is False) or c.get("state_issues")
        ]
        if not failed:
            continue
        any_issue = True
        lines.append(f"### `{ev['runtime']}` (`{ev['split']}`)")
        for c in failed:
            lines.append(
                f"- `{c['case_id']}` (`{c['routing']}`, `{c['rewrite_kind']}`): "
                f"raw_issues={c['raw_issues']} | delivered_issues={c['delivered_issues']}"
            )
            if c.get("model_response"):
                lines.append(f"  - raw: {c['model_response']}")
            if c.get("delivered_response") and c.get("delivered_response") != c.get("model_response"):
                lines.append(f"  - delivered: {c['delivered_response']}")
        lines.append("")
    if not any_issue:
        lines.append("Tidak ada kegagalan otomatis pada run yang dievaluasi.")
        lines.append("")
    return "\n".join(lines)
