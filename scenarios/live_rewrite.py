"""Optional live LLM surface-realizer wrapper for app_demo.py.

Keeps DemoStore (behavior engine, fact guard, safety, refusal, practice, closure,
and debrief) as the deterministic Source of Truth. Only rewrites turns whose
routing is in CONVERSATION_ROUTINGS, validates every output, supports at most
one corrective retry, and falls back transparently to the rule response on any
validator block or transport error.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

from scenarios.demo_runtime import get_profile
from scenarios.sp1_rewrite import (
    CONVERSATION_ROUTINGS,
    HDR_REWRITE_ROUTINGS,
    REWRITE_ROUTINGS_BY_DIAGNOSIS,
    SP2_SP4_REWRITE_ROUTINGS,
    apply_model_text,
    build_retry_messages,
    plan_from_store_result,
    rewrite_messages,
)


def call_openai_compatible(
    base_url: str,
    model_name: str,
    messages: list[dict],
    *,
    max_tokens: int = 112,
    timeout: float = 30.0,
    temperature: float = 0.0,
    top_p: float | None = None,
    presence_penalty: float | None = None,
    seed: int | None = None,
) -> dict:
    url = f"{base_url.rstrip('/')}/v1/chat/completions"
    send_messages = [dict(m) for m in messages]
    if "qwen3" in (model_name or "").casefold():
        if send_messages and send_messages[0].get("role") == "system":
            if "/no_think" not in send_messages[0]["content"]:
                send_messages[0]["content"] = send_messages[0]["content"].rstrip() + "\n/no_think"
        else:
            send_messages.insert(0, {"role": "system", "content": "/no_think"})
    body = {
        "model": model_name,
        "messages": send_messages,
        "temperature": float(temperature),
        "max_tokens": max_tokens,
    }
    if top_p is not None:
        body["top_p"] = float(top_p)
    if presence_penalty is not None:
        body["presence_penalty"] = float(presence_penalty)
    if seed is not None:
        body["seed"] = int(seed)
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"response": "", "latency_s": time.perf_counter() - started, "error": str(exc)}
    latency = time.perf_counter() - started
    choice = (data.get("choices") or [{}])[0]
    content = ((choice.get("message") or {}).get("content") or "").strip()
    if "</think>" in content:
        content = content.split("</think>", 1)[-1].strip()
    return {"response": content, "latency_s": latency, "error": None}


class LiveRewriteAdapter:
    """Wraps DemoStore to optionally rewrite conversation turns via a local LLM."""

    def __init__(
        self,
        store,
        *,
        llm_url: str | None = None,
        llm_model: str = "qwen3-4b-q4",
        max_retries: int = 1,
        allowed_sps: tuple[str, ...] | set[str] | frozenset[str] = ("SP1",),
        rewrite_sp_core: bool = False,
        temperature: float = 0.0,
        top_p: float | None = None,
        presence_penalty: float | None = None,
        seed: int | None = None,
        generate_fn=None,
    ):
        self.store = store
        self.llm_url = llm_url
        self.llm_model = llm_model
        self.max_retries = max(0, min(1, int(max_retries)))
        self.allowed_sps = frozenset(sp.upper() for sp in allowed_sps)
        self.rewrite_sp_core = bool(rewrite_sp_core)
        self.temperature = float(temperature)
        self.top_p = top_p
        self.presence_penalty = presence_penalty
        self.seed = seed
        self._generate_fn = generate_fn

    def create(self, learner, sp="SP1", profile_id="PSY-AH-001", variation="standard", case_id=None, diagnosis_id=None):
        return self.store.create(
            learner,
            sp=sp,
            profile_id=profile_id,
            variation=variation,
            case_id=case_id,
            diagnosis_id=diagnosis_id,
        )

    def load(self, sid, learner):
        return self.store.load(sid, learner)

    def _generate(self, messages: list[dict]) -> dict:
        if self._generate_fn is not None:
            return self._generate_fn(messages)
        return call_openai_compatible(
            self.llm_url,
            self.llm_model,
            messages,
            temperature=self.temperature,
            top_p=self.top_p,
            presence_penalty=self.presence_penalty,
            seed=self.seed,
        )

    def _history_for_prompt(self, session: dict) -> list[dict]:
        history = session.get("history") or []
        # Exclude the just-committed turn so prompt history reflects prior turns only
        prior = history[:-1] if history else []
        msgs: list[dict] = []
        for turn in prior[-6:]:
            if turn.get("user"):
                msgs.append({"role": "user", "content": turn["user"]})
            if turn.get("patient"):
                msgs.append({"role": "assistant", "content": turn["patient"]})
        return msgs

    def action(self, sid, learner, revision, request_id, kind, message="", sp=None):
        result = self.store.action(sid, learner, revision, request_id, kind, message, sp)
        if not self.llm_url and self._generate_fn is None:
            return result
        if kind != "message" or result.get("review_required") or not result.get("response"):
            return result

        active_sp = (result["session"].get("sp") or "SP1").upper()
        if active_sp not in self.allowed_sps:
            meta_locked = {
                "mode": "rules_locked",
                "reason": "sp_rules_only",
                "sp": active_sp,
                "routing": result.get("routing"),
                "fallback": None,
                "retries": 0,
            }
            history = result["session"].get("history") or []
            if history:
                history[-1]["rewrite_meta"] = meta_locked
            result["rewrite_meta"] = meta_locked
            return result

        plan = plan_from_store_result(result)
        diag_id = (plan.get("diagnosis_id") or "").casefold()
        if diag_id in REWRITE_ROUTINGS_BY_DIAGNOSIS:
            eligible_routings = REWRITE_ROUTINGS_BY_DIAGNOSIS[diag_id] if self.rewrite_sp_core else CONVERSATION_ROUTINGS
        else:
            eligible_routings = (
                SP2_SP4_REWRITE_ROUTINGS
                if (self.rewrite_sp_core and active_sp in {"SP2", "SP3", "SP4"})
                else CONVERSATION_ROUTINGS
            )
        routing = plan.get("routing")
        if not plan.get("call_model") or routing not in eligible_routings:
            meta_locked = {
                "mode": "rules_locked",
                "reason": "guardrail_or_sp_state",
                "sp": active_sp,
                "routing": routing,
                "fallback": None,
                "retries": 0,
            }
            history = result["session"].get("history") or []
            if history:
                history[-1]["rewrite_meta"] = meta_locked
            result["rewrite_meta"] = meta_locked
            return result

        active_pid = result["session"].get("profile_id") or "PSY-AH-001"
        active_profile = None if active_pid == "PSY-AH-001" else get_profile(active_pid)
        base_messages = rewrite_messages(
            plan, message.strip(), self._history_for_prompt(result["session"]), profile=active_profile
        )
        gen = self._generate(base_messages)
        retries = 0
        if gen.get("error"):
            displayed = plan["rule_response"]
            meta = {"fallback": "inference_error", "error": gen["error"]}
        else:
            displayed, meta = apply_model_text(plan, gen.get("response"))
            if meta.get("fallback") and self.max_retries > 0:
                retries = 1
                retry_msgs = build_retry_messages(base_messages, gen.get("response"), meta["fallback"], plan=plan)
                retry_gen = self._generate(retry_msgs)
                gen = retry_gen
                if retry_gen.get("error"):
                    displayed = plan["rule_response"]
                    meta = {"fallback": "inference_error", "error": retry_gen["error"]}
                else:
                    displayed, meta = apply_model_text(plan, retry_gen.get("response"))

        rewrite_meta = {
            "mode": "llm_rewrite" if not meta.get("fallback") else "fallback_to_rules",
            "model": self.llm_model,
            "sp": active_sp,
            "routing": plan.get("routing"),
            "fallback": meta.get("fallback"),
            "retries": retries,
            "latency_s": round(gen.get("latency_s") or 0.0, 3),
        }

        # Update displayed response and last history item text (simulator state/debrief routing stays untouched)
        history = result["session"].get("history") or []
        if displayed and displayed != result["response"]:
            result["response"] = displayed
            if history:
                history[-1]["patient"] = displayed
                history[-1]["rule_response"] = plan["rule_response"]
        if history:
            history[-1]["rewrite_meta"] = rewrite_meta

        result["rewrite_meta"] = rewrite_meta
        return result
