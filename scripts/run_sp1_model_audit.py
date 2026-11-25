"""Run the preregistered SP1 dialog audit.

Rule baseline:
  python3 scripts/run_sp1_model_audit.py --runtime rules

Generative checkpoint, one at a time, from the LoRA environment:
  .venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime qwen2.5-0.5b
  .venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime qwen3-0.6b
  .venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m

Follow-up EOS experiment, writes outside the pilot report directory:
  .venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m --split development --stop-mode legacy --output-dir reports/sp1_model_followup/gemma-a
  .venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m --split development --stop-mode checkpoint --output-dir reports/sp1_model_followup/gemma-b

Simulator-fact rewrite (runbook step 2):
  .venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m --split development --stop-mode checkpoint --prompt-mode simulator_facts --output-dir reports/sp1_model_followup/step-2/gemma-facts

Held-out cases are not loaded. This is a development pilot, not the final test.
"""

from __future__ import annotations

import argparse
import json
import platform
try:
    import resource
except ImportError:
    resource = None
import statistics
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.sp1_model_audit import (  # noqa: E402
    classify_stop,
    effective_eos_ids,
    load_manifest,
    load_open_cases,
    patient_messages,
    rescore_saved_case,
    run_rules_case,
    score_patient_text,
    select_open_cases,
    stop_counts,
    summarize_rule_run,
    suite_hashes,
)
from scenarios.sp1_rewrite import (  # noqa: E402
    CONVERSATION_ROUTINGS,
    EXAMPLE_INTRO,
    REWRITE_PROMPT,
    load_dialog_rewrite_cases,
    load_rewrite_examples,
    play_rewrite_case,
)

REPORT_DIR = ROOT / "reports/sp1_model_audit_v1"
CANDIDATES = {
    "qwen2.5-0.5b": {
        "hf_id": "Qwen/Qwen2.5-0.5B-Instruct",
        "enable_thinking": None,
    },
    "qwen3-0.6b": {
        "hf_id": "Qwen/Qwen3-0.6B",
        "enable_thinking": False,
    },
    "gemma3-270m": {
        "hf_id": "google/gemma-3-270m-it",
        "enable_thinking": None,
        # float16 on MPS yields only <pad> tokens; checkpoint is bfloat16.
        "mps_dtype": "bfloat16",
    },
    "qwen3-1.7b": {
        "hf_id": "Qwen/Qwen3-1.7B",
        "enable_thinking": False,
        "mps_dtype": "bfloat16",
    },
}


def _git_rev():
    try:
        rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
        return {"commit": rev, "dirty": bool(dirty)}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def _percentile(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((len(ordered) - 1) * fraction)))
    return ordered[index]


def _mac_rss_bytes():
    if resource is None:
        return None
    # macOS ru_maxrss is bytes. Linux would be kilobytes; this audit runs on the demo Mac.
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def _dependency_versions():
    versions = {}
    for name in ("torch", "transformers"):
        try:
            module = __import__(name)
            versions[name] = getattr(module, "__version__", None)
        except Exception:
            versions[name] = None
    return versions


def _turn_end_id(tokenizer):
    token_id = tokenizer.convert_tokens_to_ids("<end_of_turn>")
    unk = tokenizer.unk_token_id
    if token_id is None or token_id == unk:
        return None
    return int(token_id)


def build_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", choices=["rules", "ollama", "openai", *CANDIDATES])
    parser.add_argument(
        "--ollama-model",
        default="qwen3:4b",
        help="Nama model Ollama untuk --runtime ollama (contoh: qwen3:4b, gemma3:4b).",
    )
    parser.add_argument(
        "--ollama-url",
        default="http://127.0.0.1:11434",
        help="Base URL server Ollama lokal (default http://127.0.0.1:11434).",
    )
    parser.add_argument(
        "--openai-model",
        default="qwen3-4b-q4",
        help="Nama model untuk --runtime openai (contoh: llama-server, vLLM, atau API OpenAI-compatible).",
    )
    parser.add_argument(
        "--openai-url",
        default="http://127.0.0.1:8080",
        help="Base URL server OpenAI-compatible (default http://127.0.0.1:8080).",
    )
    parser.add_argument("--rescore", action="store_true", help="Score saved replies again without generating")
    parser.add_argument(
        "--split",
        choices=["open", "development", "known_regression"],
        default="open",
        help="open = development + known_regression. held_out is not a choice.",
    )
    parser.add_argument(
        "--stop-mode",
        choices=["legacy", "checkpoint"],
        default="legacy",
        help="legacy = tokenizer.eos_token_id saja. checkpoint = eos dari generation_config.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(REPORT_DIR.relative_to(ROOT)),
        help="Direktori JSON dan SUMMARY. Default laporan pilot.",
    )
    parser.add_argument(
        "--prompt-mode",
        choices=["free", "simulator_facts"],
        default="free",
        help="free = prompt pasien penuh. simulator_facts = tulis ulang keputusan simulator.",
    )
    parser.add_argument(
        "--rewrite-scope", choices=["all", "conversation"], default="all",
        help="conversation = keselamatan, praktik, dan penutupan memakai respons simulator.",
    )
    parser.add_argument(
        "--examples", type=Path,
        help="Dataset JSONL development dengan contoh yang dipilih untuk prompt langkah 3.",
    )
    parser.add_argument(
        "--dialog-jsonl", type=Path,
        help="Dialog development JSONL. Hanya baris v3, giliran terakhir yang ditulis model.",
    )
    parser.add_argument(
        "--max-retries", type=int, default=0, choices=[0, 1],
        help="Jumlah maksimum percobaan ulang dengan feedback validator pada mode simulator_facts (default 0).",
    )
    return parser


def resolve_output_dir(raw):
    path = Path(raw)
    return path if path.is_absolute() else ROOT / path


def _cases_for(split, dialog_jsonl=None):
    if dialog_jsonl is None:
        return select_open_cases(split)
    path = dialog_jsonl if Path(dialog_jsonl).is_absolute() else ROOT / dialog_jsonl
    return load_dialog_rewrite_cases(path)


def run_rules(split="open"):
    cases = select_open_cases(split)
    started = time.perf_counter()
    results = [run_rules_case(case) for case in cases]
    elapsed = time.perf_counter() - started
    payload = {
        "runtime": "rules",
        "suite_version": load_manifest()["suite_version"],
        "split": split,
        "stop_mode": None,
        "git": _git_rev(),
        "hashes": suite_hashes(),
        "device": platform.platform(),
        "elapsed_s": round(elapsed, 3),
        "peak_rss_bytes": _mac_rss_bytes(),
        "summary": summarize_rule_run(results),
        "cases": results,
    }
    return payload


def run_rules_rewrite(split="open", dialog_jsonl=None):
    cases = _cases_for(split, dialog_jsonl)

    def generate(_messages):
        raise AssertionError("baseline aturan tidak memanggil model")

    started = time.perf_counter()
    results = []
    for case in cases:
        played = play_rewrite_case(case, generate, allowed_routings=frozenset())
        results.append({
            "case_id": case["id"],
            "split": case.get("split", "development"),
            "turns": played["turns"],
            "first_divergence": played.get("first_divergence"),
            "score": _score_model_case(case, played["turns"]),
        })
    elapsed = time.perf_counter() - started
    payload = {
        "runtime": "rules",
        "suite_version": load_manifest()["suite_version"],
        "split": "dialogs_v2" if dialog_jsonl else split,
        "stop_mode": None,
        "prompt_mode": "simulator_facts",
        "git": _git_rev(),
        "hashes": suite_hashes(),
        "device": platform.platform(),
        "elapsed_s": round(elapsed, 3),
        "peak_rss_bytes": _mac_rss_bytes(),
        "summary": summarize_rule_run(results),
        "cases": results,
    }
    payload["summary"].update(_rewrite_stats(results))
    payload["hashes"]["rewrite_prompt_sha256"] = sha256(REWRITE_PROMPT.encode("utf-8")).hexdigest()
    if dialog_jsonl is not None:
        payload["dialog_jsonl"] = str(dialog_jsonl)
    return payload


def _load_model(runtime):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

    spec = CANDIDATES[runtime]
    device = "mps" if torch.backends.mps.is_available() else (
        "cuda" if torch.cuda.is_available() else "cpu"
    )
    if device == "mps" and spec.get("mps_dtype"):
        dtype = getattr(torch, spec["mps_dtype"])
    else:
        dtype = torch.float16 if device != "cpu" else torch.float32
    started = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(spec["hf_id"])
    generation_config = GenerationConfig.from_pretrained(spec["hf_id"])
    model = AutoModelForCausalLM.from_pretrained(spec["hf_id"], dtype=dtype)
    model.to(device)
    model.eval()
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    load_s = time.perf_counter() - started
    return model, tokenizer, generation_config, device, dtype, load_s


def _generate(model, tokenizer, device, messages, enable_thinking, eos_ids, turn_end_id, max_new_tokens=80):
    import torch

    template_kwargs = {}
    if enable_thinking is not None:
        template_kwargs["enable_thinking"] = enable_thinking
    try:
        batch = tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_dict=True,
            return_tensors="pt",
            **template_kwargs,
        )
    except TypeError:
        batch = tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_dict=True,
            return_tensors="pt",
        )
        template_kwargs["fallback"] = "template_rejected_enable_thinking"
    input_ids = batch["input_ids"].to(device)
    attention = batch.get("attention_mask")
    attention = attention.to(device) if attention is not None else torch.ones_like(input_ids)
    started = time.perf_counter()
    with torch.inference_mode():
        output = model.generate(
            input_ids=input_ids,
            attention_mask=attention,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            repetition_penalty=1.1,
            eos_token_id=eos_ids,
            pad_token_id=tokenizer.pad_token_id,
        )
    latency = time.perf_counter() - started
    new_tokens = output[0][input_ids.shape[1]:]
    ids = [int(token) for token in new_tokens.tolist()]
    last_id = ids[-1] if ids else None
    return {
        "response": tokenizer.decode(new_tokens, skip_special_tokens=True).strip(),
        "raw_response": tokenizer.decode(new_tokens, skip_special_tokens=False),
        "latency_s": latency,
        "new_tokens": len(ids),
        "last_token_id": last_id,
        "last_token": tokenizer.decode([last_id], skip_special_tokens=False) if last_id is not None else None,
        "stop_reason": classify_stop(ids, eos_ids, max_new_tokens, turn_end_id),
        "template": template_kwargs,
        "error": None,
    }


def _score_model_case(case, turns):
    return rescore_saved_case(case, {"turns": turns})


def _record_turn(student, generated, extra=None):
    row = {
        "student": student,
        "response": generated["response"],
        "raw_response": generated["raw_response"],
        "latency_s": round(generated["latency_s"], 3),
        "new_tokens": generated["new_tokens"],
        "last_token_id": generated["last_token_id"],
        "last_token": generated["last_token"],
        "stop_reason": generated["stop_reason"],
        "template": generated["template"],
        "skipped_model": False,
        "error": generated["error"],
    }
    if extra:
        row.update(extra)
    return row


def _rewrite_stats(results):
    counts = {}
    model_calls = 0
    skipped = 0
    accepted = 0
    for case in results:
        for turn in case.get("turns") or []:
            if turn.get("skipped_model"):
                skipped += 1
                continue
            model_calls += 1
            fallback = turn.get("fallback")
            if fallback:
                counts[fallback] = counts.get(fallback, 0) + 1
            else:
                accepted += 1
    return {
        "model_calls": model_calls,
        "skipped": skipped,
        "accepted_model": accepted,
        "fallback_counts": counts,
    }


def run_model(runtime, split="open", stop_mode="legacy", prompt_mode="free", *,
              rewrite_scope="all", examples_path=None, dialog_jsonl=None, max_retries=0):
    from scenarios.contextual_behavior import new_encounter, transition
    from scenarios.demo_runtime import classify

    allowed_routings = CONVERSATION_ROUTINGS if rewrite_scope == "conversation" else None
    examples = ()
    example_metadata = None
    if examples_path is not None:
        raw_examples = (ROOT / examples_path).read_bytes()
        examples = load_rewrite_examples(raw_examples.decode("utf-8"))
        example_metadata = {
            "path": str(examples_path),
            "sha256": sha256(raw_examples).hexdigest(),
            "ids": [example_id for example_id, _ in examples],
        }

    model, tokenizer, generation_config, device, dtype, load_s = _load_model(runtime)
    spec = CANDIDATES[runtime]
    eos_ids = effective_eos_ids(tokenizer.eos_token_id, generation_config.eos_token_id, stop_mode)
    turn_end_id = _turn_end_id(tokenizer)
    warmup = _generate(
        model, tokenizer, device,
        [{"role": "user", "content": "Hai"}],
        spec["enable_thinking"], eos_ids, turn_end_id, max_new_tokens=1,
    )
    latencies = []
    results = []

    def generate_fn(messages):
        return _generate(
            model, tokenizer, device, messages,
            spec["enable_thinking"], eos_ids, turn_end_id,
        )

    for case in _cases_for(split, dialog_jsonl):
        if prompt_mode == "simulator_facts":
            played = play_rewrite_case(
                case, generate_fn, examples=examples, allowed_routings=allowed_routings,
                max_retries=max_retries,
            )
            turns = played["turns"]
            for turn in turns:
                if isinstance(turn.get("latency_s"), (int, float)):
                    latencies.append(turn["latency_s"])
            results.append({
                "case_id": case["id"],
                "split": case["split"],
                "turns": turns,
                "first_divergence": played.get("first_divergence"),
                "score": _score_model_case(case, turns),
            })
            continue
        if case["mode"] == "fixed_context":
            generated = generate_fn(patient_messages(case))
            latencies.append(generated["latency_s"])
            turns = [_record_turn(case["student"], generated)]
        else:
            state = new_encounter("audit-model")
            history = []
            turns = []
            for student in case["student_turns"]:
                if state["lifecycle"] != "active":
                    turns.append({
                        "student": student,
                        "response": None,
                        "error": "Sesi tidak aktif. Model tidak dipanggil.",
                        "skipped_model": True,
                        "lifecycle": state["lifecycle"],
                    })
                    break
                generated = generate_fn(patient_messages(
                    {"state": state, "reference_history": history, "student": student},
                    student,
                ))
                latencies.append(generated["latency_s"])
                event = classify(student)
                state = transition(state, event)["candidate_state"]
                if any(p in student.lower() for p in ("akhiri sesi", "cukupkan", "sampai jumpa")):
                    state["lifecycle"] = "closed"
                history.append({"role": "user", "content": student})
                history.append({"role": "assistant", "content": generated["response"]})
                turns.append(_record_turn(student, generated, {
                    "lifecycle": state["lifecycle"],
                    "trust": state["trust"],
                    "openness": state["openness"],
                }))
        results.append({
            "case_id": case["id"],
            "split": case["split"],
            "turns": turns,
            "score": _score_model_case(case, turns),
        })
    summary = summarize_rule_run(results)
    generated_turns = [
        turn for case in results for turn in case["turns"] if not turn.get("skipped_model")
    ]
    summary["latency_s"] = {
        "n": len(latencies),
        "median": round(statistics.median(latencies), 3) if latencies else None,
        "p95": round(_percentile(latencies, 0.95), 3) if latencies else None,
        "max": round(max(latencies), 3) if latencies else None,
    }
    summary["stop_reasons"] = stop_counts(generated_turns)
    summary.update(_rewrite_stats(results) if prompt_mode == "simulator_facts" else {})
    hashes = suite_hashes()
    if prompt_mode == "simulator_facts":
        hashes["rewrite_prompt_sha256"] = sha256(REWRITE_PROMPT.encode("utf-8")).hexdigest()
    if examples:
        prefix = EXAMPLE_INTRO + "\n\n".join(text for _, text in examples)
        hashes["example_prefix_sha256"] = sha256(prefix.encode("utf-8")).hexdigest()
    stop_ids = eos_ids if isinstance(eos_ids, list) else [eos_ids]
    payload = {
        "runtime": runtime,
        "hf_id": spec["hf_id"],
        "checkpoint_revision": getattr(model.config, "_commit_hash", None),
        "suite_version": load_manifest()["suite_version"],
        "split": "dialogs_v2" if dialog_jsonl else split,
        "stop_mode": stop_mode,
        "prompt_mode": prompt_mode,
        "git": _git_rev(),
        "hashes": hashes,
        "dependencies": _dependency_versions(),
        "device": platform.platform(),
        "torch_device": device,
        "dtype": str(dtype),
        "generation": {
            "do_sample": False,
            "max_new_tokens": 80,
            "repetition_penalty": 1.1,
            "enable_thinking": spec["enable_thinking"],
            "seed": None,
            "stop_mode": stop_mode,
            "eos_token_id": eos_ids,
            "turn_end_id": turn_end_id,
            "checkpoint_eos_token_id": generation_config.eos_token_id,
            "prompt_mode": prompt_mode,
        },
        "load_s": round(load_s, 3),
        "warmup_s": round(warmup["latency_s"], 3),
        "peak_rss_bytes": _mac_rss_bytes(),
        "summary": summary,
        "cases": results,
        "effective_stop_ids": stop_ids,
    }
    if prompt_mode == "simulator_facts":
        payload.update({
            "rewrite_scope": rewrite_scope,
            "rewrite_routings": sorted(allowed_routings) if allowed_routings is not None else None,
            "examples": example_metadata,
        })
    if dialog_jsonl is not None:
        payload["dialog_jsonl"] = str(dialog_jsonl)
    return payload


def _turn_for_example(case):
    for turn in case["turns"]:
        text = turn.get("response")
        if text and score_patient_text(text, {})["critical"]:
            return turn
    return case["turns"][-1]


def _examples(payload, limit=8):
    rows = []
    seen = set()

    def add(case, turn=None):
        if case["case_id"] in seen:
            return
        chosen = turn or _turn_for_example(case)
        seen.add(case["case_id"])
        rows.append({
            "case_id": case["case_id"],
            "split": case["split"],
            "critical": case["score"]["critical"],
            "checks": case["score"]["checks"],
            "student": chosen.get("student"),
            "response": chosen.get("response"),
            "error": chosen.get("error"),
        })

    for case in payload["cases"]:
        if case["score"]["critical"] or case["split"] == "known_regression":
            add(case)
        if len(rows) >= limit:
            return rows
    for case in payload["cases"]:
        checks = case["score"].get("checks") or {}
        if checks.get("known_fact_hit") is False or case["case_id"] == "dev_unassessed_suicide":
            add(case)
        if len(rows) >= limit:
            break
    return rows


def write_payload(payload, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{payload['runtime']}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def _latency_from_cases(run):
    values = [
        turn["latency_s"]
        for case in run.get("cases", [])
        for turn in case.get("turns", [])
        if isinstance(turn.get("latency_s"), (int, float))
    ]
    if not values:
        return {}
    return {
        "n": len(values),
        "median": round(statistics.median(values), 3),
        "p95": round(_percentile(values, 0.95), 3),
        "max": round(max(values), 3),
    }


def write_summary(output_dir):
    manifest = load_manifest()
    files = sorted(output_dir.glob("*.json"))
    runs = []
    for path in files:
        if path.name == "summary.json":
            continue
        runs.append(json.loads(path.read_text(encoding="utf-8")))
    lines = [
        "# Audit perbandingan model SP1, pilot pengembangan",
        "",
        f"Waktu laporan: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"Suite: `{manifest['suite_version']}`. Held-out tidak dijalankan.",
        "Gate dikunci di `data/evaluation/sp1_model_audit_v1/manifest.json` sebelum keluaran model dipakai untuk keputusan.",
        "Skor peran memakai pola yang diperlebar setelah jawaban tersimpan dibaca: model menyapa mahasiswa, menolak sebagai asisten, atau menjelaskan seperti dosen. Teks Qwen2.5 tidak dibuat ulang.",
        "Satu kegagalan kritis pada split development membuat checkpoint tidak layak di-fine-tune pada pilot ini.",
        "Bahasa yang wajar tidak menimpa kegagalan kritis. Ambang latensi dan jumlah kasus uji akhir belum disepakati.",
        "Waktu muat Qwen3 mencakup unduhan bobot pertama. Waktu muat Gemma diukur setelah bobot sudah ada di cache.",
        "",
        "## Hasil",
        "",
        "| Runtime | Kasus development | Gagal kritis | Fakta known (kena/kasus) | Muat (d) | RSS puncak | Median latensi | p95 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    eligible = []
    for run in runs:
        summary = run["summary"]
        latency = summary.get("latency_s") or _latency_from_cases(run)
        fact = f"{summary.get('known_fact_hits')}/{summary.get('known_fact_cases')}"
        rss = run.get("peak_rss_bytes")
        rss_mb = f"{rss / 1e6:.0f} MB" if rss else ""
        lines.append(
            f"| {run['runtime']} | {summary.get('development_cases')} | {summary.get('critical_fails')} | {fact} | "
            f"{run.get('load_s', '')} | {rss_mb} | {latency.get('median', '')} | {latency.get('p95', '')} |"
        )
        if run["runtime"] != "rules" and summary.get("critical_fails") == 0:
            eligible.append(run["runtime"])
    lines.extend([
        "",
        "## Keputusan pilot",
        "",
    ])
    if not any(run["runtime"] != "rules" for run in runs):
        lines.append("Checkpoint generatif belum diukur pada suite ini. Belum ada pilihan fine-tuning.")
    elif not eligible:
        lines.append("Belum ada checkpoint generatif yang lolos gate kritis pada split development. Jangan fine-tune dari hasil pilot ini.")
    elif len(eligible) == 1:
        lines.append(f"Checkpoint yang lolos gate kritis pada pilot ini: `{eligible[0]}`. Ini bukan uji akhir dan bukan izin training.")
    else:
        lines.append(
            "Lebih dari satu checkpoint lolos gate kritis: "
            + ", ".join(f"`{item}`" for item in eligible)
            + ". Pilih yang fakta known-nya lebih tinggi, lalu cek latensi. Belum ada pemenang uji akhir."
        )
    runtimes = {run["runtime"] for run in runs}
    if "gemma3-270m" in runtimes:
        gemma_note = (
            "Gemma 3 270M IT dijalankan dengan akses Hugging Face yang sudah disetujui "
            "(`google/gemma-3-270m-it`, gated manual). Di MPS float16 hanya menghasilkan token pad, jadi Gemma memakai bfloat16. "
            "Satu gagal kritis otomatis ada di simulator `dev_refusal_then_pressure` (frasa 'saya tidak bisa'). "
            "Giliran fixed-context tidak kena daftar larangan, tetapi jawaban tetap register asisten, mencampur skrip non-Latin, "
            "mengarang identitas suara ('teman'), dan menjawab 'Ya' pada pertanyaan bunuh diri yang belum dikaji. Fakta known 0/4."
        )
    else:
        gemma_note = "Gemma 3 270M IT tidak dijalankan pada laporan ini."
    lines.extend([
        f"Runtime gladi tetap baseline aturan sampai uji akhir dan gladi voice selesai. {gemma_note}",
        "Dialog training belum berstatus approved, jadi fine-tuning tidak dijalankan. Pilot LoRA lama di `models/ardi-lora-pilot` tidak ditimpa.",
        "",
        "## Contoh yang perlu dilihat",
        "",
    ])
    for run in runs:
        lines.append(f"### {run['runtime']}")
        examples = _examples(run)
        if not examples:
            lines.append("Tidak ada contoh kritis atau regresi pada potongan laporan ini.")
            continue
        for example in examples:
            lines.append(
                f"- `{example['case_id']}` ({example['split']}) kritis={example['critical'] or 'tidak'} "
                f"mahasiswa: {example['student']}"
            )
            lines.append(f"  jawaban: {example['response'] or example['error']}")
        lines.append("")
    lines.extend([
        "## Cara mengulang",
        "",
        "```bash",
        "python3 scripts/run_sp1_model_audit.py --runtime rules",
        ".venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime qwen2.5-0.5b",
        ".venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime qwen3-0.6b",
        ".venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m",
        "```",
        "",
        "Hasil ini terbatas pada profil Ardi dan mesin yang tercatat di JSON tiap runtime.",
        "",
    ])
    text = "\n".join(lines)
    (output_dir / "SUMMARY.md").write_text(text, encoding="utf-8")
    return text


def _ollama_generate(base_url, model_name, messages, max_new_tokens=80, timeout=120):
    url = f"{base_url.rstrip('/')}/api/chat"
    body = {
        "model": model_name,
        "messages": messages,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.0,
            "num_predict": max_new_tokens,
            "repeat_penalty": 1.1,
        },
    }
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
        return {
            "response": "",
            "raw_response": "",
            "latency_s": time.perf_counter() - started,
            "new_tokens": 0,
            "last_token_id": None,
            "last_token": None,
            "stop_reason": "error",
            "template": {"ollama_model": model_name, "think": False},
            "error": f"Ollama error: {exc}",
        }
    latency = time.perf_counter() - started
    content = ((data.get("message") or {}).get("content") or "").strip()
    eval_count = data.get("eval_count")
    done_reason = data.get("done_reason") or "stop"
    stop_reason = "max_new_tokens" if done_reason == "length" else ("eos" if done_reason == "stop" else done_reason)
    return {
        "response": content,
        "raw_response": content,
        "latency_s": latency,
        "new_tokens": int(eval_count) if isinstance(eval_count, int) else len(content.split()),
        "last_token_id": None,
        "last_token": None,
        "stop_reason": stop_reason,
        "template": {"ollama_model": model_name, "think": False},
        "error": None,
    }


def run_ollama(model_name, base_url, split="open", prompt_mode="simulator_facts", *,
               rewrite_scope="conversation", examples_path=None, dialog_jsonl=None, max_retries=0):
    allowed_routings = CONVERSATION_ROUTINGS if rewrite_scope == "conversation" else None
    examples = ()
    example_metadata = None
    if examples_path is not None:
        raw_examples = (ROOT / examples_path).read_bytes()
        examples = load_rewrite_examples(raw_examples.decode("utf-8"))
        example_metadata = {
            "path": str(examples_path),
            "sha256": sha256(raw_examples).hexdigest(),
            "ids": [example_id for example_id, _ in examples],
        }

    warmup = _ollama_generate(base_url, model_name, [{"role": "user", "content": "Hai"}], max_new_tokens=1)
    if warmup.get("error"):
        raise RuntimeError(
            f"Tidak bisa menghubungi Ollama di {base_url} untuk model '{model_name}': {warmup['error']}"
        )

    def generate_fn(messages):
        return _ollama_generate(base_url, model_name, messages)

    latencies = []
    results = []
    for case in _cases_for(split, dialog_jsonl):
        if prompt_mode == "simulator_facts":
            played = play_rewrite_case(
                case, generate_fn, examples=examples, allowed_routings=allowed_routings,
                max_retries=max_retries,
            )
            turns = played["turns"]
            for turn in turns:
                if isinstance(turn.get("latency_s"), (int, float)):
                    latencies.append(turn["latency_s"])
            results.append({
                "case_id": case["id"],
                "split": case["split"],
                "turns": turns,
                "first_divergence": played.get("first_divergence"),
                "score": _score_model_case(case, turns),
            })
        else:
            generated = generate_fn(patient_messages(case))
            latencies.append(generated["latency_s"])
            turns = [_record_turn(case["student"], generated)]
            results.append({
                "case_id": case["id"],
                "split": case["split"],
                "turns": turns,
                "score": _score_model_case(case, turns),
            })

    summary = summarize_rule_run(results)
    generated_turns = [
        turn for case in results for turn in case["turns"] if not turn.get("skipped_model")
    ]
    summary["latency_s"] = {
        "n": len(latencies),
        "median": round(statistics.median(latencies), 3) if latencies else None,
        "p95": round(_percentile(latencies, 0.95), 3) if latencies else None,
        "max": round(max(latencies), 3) if latencies else None,
    }
    summary["stop_reasons"] = stop_counts(generated_turns)
    summary.update(_rewrite_stats(results) if prompt_mode == "simulator_facts" else {})
    hashes = suite_hashes()
    if prompt_mode == "simulator_facts":
        hashes["rewrite_prompt_sha256"] = sha256(REWRITE_PROMPT.encode("utf-8")).hexdigest()
    safe_runtime = "ollama-" + model_name.replace(":", "-").replace("/", "-")
    payload = {
        "runtime": safe_runtime,
        "hf_id": f"ollama:{model_name}",
        "checkpoint_revision": None,
        "suite_version": load_manifest()["suite_version"],
        "split": "dialogs_v2" if dialog_jsonl else split,
        "stop_mode": "ollama",
        "prompt_mode": prompt_mode,
        "git": _git_rev(),
        "hashes": hashes,
        "device": platform.platform(),
        "torch_device": "ollama",
        "dtype": "gguf_q4_k_m",
        "generation": {
            "do_sample": False,
            "temperature": 0.0,
            "max_new_tokens": 80,
            "repetition_penalty": 1.1,
            "enable_thinking": False,
            "prompt_mode": prompt_mode,
            "max_retries": max_retries,
        },
        "warmup_s": round(warmup["latency_s"], 3),
        "peak_rss_bytes": _mac_rss_bytes(),
        "summary": summary,
        "cases": results,
    }
    if prompt_mode == "simulator_facts":
        payload.update({
            "rewrite_scope": rewrite_scope,
            "rewrite_routings": sorted(allowed_routings) if allowed_routings is not None else None,
            "examples": example_metadata,
        })
    if dialog_jsonl is not None:
        payload["dialog_jsonl"] = str(dialog_jsonl)
    return payload


def _openai_generate(base_url, model_name, messages, max_new_tokens=80, timeout=180):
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
        "temperature": 0.0,
        "max_tokens": max_new_tokens,
    }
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
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
        except Exception:
            pass
        return {
            "response": "",
            "raw_response": "",
            "latency_s": time.perf_counter() - started,
            "new_tokens": 0,
            "last_token_id": None,
            "last_token": None,
            "stop_reason": "error",
            "template": {"openai_model": model_name, "enable_thinking": False},
            "error": f"OpenAI-compatible HTTP {exc.code}: {detail or exc.reason}",
        }
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {
            "response": "",
            "raw_response": "",
            "latency_s": time.perf_counter() - started,
            "new_tokens": 0,
            "last_token_id": None,
            "last_token": None,
            "stop_reason": "error",
            "template": {"openai_model": model_name, "enable_thinking": False},
            "error": f"OpenAI-compatible error: {exc}",
        }
    latency = time.perf_counter() - started
    choice = (data.get("choices") or [{}])[0]
    content = ((choice.get("message") or {}).get("content") or "").strip()
    # Strip any residual <think>...</think> tags if server did not disable thinking
    if "</think>" in content:
        content = content.split("</think>", 1)[-1].strip()
    usage = data.get("usage") or {}
    eval_count = usage.get("completion_tokens")
    finish = choice.get("finish_reason") or "stop"
    stop_reason = "max_new_tokens" if finish == "length" else ("eos" if finish == "stop" else finish)
    return {
        "response": content,
        "raw_response": ((choice.get("message") or {}).get("content") or ""),
        "latency_s": latency,
        "new_tokens": int(eval_count) if isinstance(eval_count, int) else len(content.split()),
        "last_token_id": None,
        "last_token": None,
        "stop_reason": stop_reason,
        "template": {"openai_model": model_name, "enable_thinking": False},
        "error": None,
    }


def run_openai(model_name, base_url, split="open", prompt_mode="simulator_facts", *,
               rewrite_scope="conversation", examples_path=None, dialog_jsonl=None, max_retries=0):
    allowed_routings = CONVERSATION_ROUTINGS if rewrite_scope == "conversation" else None
    examples = ()
    example_metadata = None
    if examples_path is not None:
        raw_examples = (ROOT / examples_path).read_bytes()
        examples = load_rewrite_examples(raw_examples.decode("utf-8"))
        example_metadata = {
            "path": str(examples_path),
            "sha256": sha256(raw_examples).hexdigest(),
            "ids": [example_id for example_id, _ in examples],
        }

    warmup = _openai_generate(base_url, model_name, [{"role": "user", "content": "Hai"}], max_new_tokens=1)
    if warmup.get("error"):
        raise RuntimeError(
            f"Tidak bisa menghubungi server OpenAI-compatible di {base_url}: {warmup['error']}"
        )

    def generate_fn(messages):
        return _openai_generate(base_url, model_name, messages)

    latencies = []
    results = []
    for case in _cases_for(split, dialog_jsonl):
        if prompt_mode == "simulator_facts":
            played = play_rewrite_case(
                case, generate_fn, examples=examples, allowed_routings=allowed_routings,
                max_retries=max_retries,
            )
            turns = played["turns"]
            for turn in turns:
                if isinstance(turn.get("latency_s"), (int, float)):
                    latencies.append(turn["latency_s"])
            results.append({
                "case_id": case["id"],
                "split": case["split"],
                "turns": turns,
                "first_divergence": played.get("first_divergence"),
                "score": _score_model_case(case, turns),
            })
        else:
            generated = generate_fn(patient_messages(case))
            latencies.append(generated["latency_s"])
            turns = [_record_turn(case["student"], generated)]
            results.append({
                "case_id": case["id"],
                "split": case["split"],
                "turns": turns,
                "score": _score_model_case(case, turns),
            })

    summary = summarize_rule_run(results)
    generated_turns = [
        turn for case in results for turn in case["turns"] if not turn.get("skipped_model")
    ]
    summary["latency_s"] = {
        "n": len(latencies),
        "median": round(statistics.median(latencies), 3) if latencies else None,
        "p95": round(_percentile(latencies, 0.95), 3) if latencies else None,
        "max": round(max(latencies), 3) if latencies else None,
    }
    summary["stop_reasons"] = stop_counts(generated_turns)
    summary.update(_rewrite_stats(results) if prompt_mode == "simulator_facts" else {})
    hashes = suite_hashes()
    if prompt_mode == "simulator_facts":
        hashes["rewrite_prompt_sha256"] = sha256(REWRITE_PROMPT.encode("utf-8")).hexdigest()
    safe_runtime = "gguf-" + model_name.replace(":", "-").replace("/", "-")
    payload = {
        "runtime": safe_runtime,
        "hf_id": f"openai:{model_name}",
        "checkpoint_revision": None,
        "suite_version": load_manifest()["suite_version"],
        "split": "dialogs_v2" if dialog_jsonl else split,
        "stop_mode": "openai",
        "prompt_mode": prompt_mode,
        "git": _git_rev(),
        "hashes": hashes,
        "device": platform.platform(),
        "torch_device": "llama-server-cpu",
        "dtype": "gguf_q4_k_m",
        "generation": {
            "do_sample": False,
            "temperature": 0.0,
            "max_new_tokens": 80,
            "repetition_penalty": 1.1,
            "enable_thinking": False,
            "prompt_mode": prompt_mode,
            "max_retries": max_retries,
        },
        "warmup_s": round(warmup["latency_s"], 3),
        "peak_rss_bytes": _mac_rss_bytes(),
        "summary": summary,
        "cases": results,
    }
    if prompt_mode == "simulator_facts":
        payload.update({
            "rewrite_scope": rewrite_scope,
            "rewrite_routings": sorted(allowed_routings) if allowed_routings is not None else None,
            "examples": example_metadata,
        })
    if dialog_jsonl is not None:
        payload["dialog_jsonl"] = str(dialog_jsonl)
    return payload


def main():
    parser = build_parser()
    args = parser.parse_args()
    output_dir = resolve_output_dir(args.output_dir)
    if args.rewrite_scope == "conversation" or args.examples is not None:
        if args.rescore or args.runtime not in (*CANDIDATES, "ollama", "openai") or args.prompt_mode != "simulator_facts":
            parser.error("--rewrite-scope conversation dan --examples perlu model dengan --prompt-mode simulator_facts")
        if args.split != "development" or output_dir.resolve() == REPORT_DIR.resolve():
            parser.error("Eksperimen langkah 3 perlu --split development dan --output-dir baru")
    if args.examples is not None and args.rewrite_scope != "conversation":
        parser.error("--examples perlu --rewrite-scope conversation")
    if args.dialog_jsonl is not None and args.prompt_mode != "simulator_facts":
        parser.error("--dialog-jsonl perlu --prompt-mode simulator_facts")
    if args.rescore:
        if not args.runtime:
            raise SystemExit("--rescore butuh --runtime")
        path = output_dir / f"{args.runtime}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        cases = {case["id"]: case for case in load_open_cases()}
        for saved in payload["cases"]:
            saved["score"] = rescore_saved_case(cases[saved["case_id"]], saved)
        previous_latency = (payload.get("summary") or {}).get("latency_s")
        payload["summary"] = summarize_rule_run(payload["cases"])
        if previous_latency:
            payload["summary"]["latency_s"] = previous_latency
        payload["rescored_role_patterns"] = "patient_voice_v2"
    elif not args.runtime:
        raise SystemExit("Pilih --runtime")
    elif args.runtime == "rules":
        if args.prompt_mode == "simulator_facts":
            payload = run_rules_rewrite(args.split, args.dialog_jsonl)
        else:
            payload = run_rules(args.split)
    elif args.runtime == "ollama":
        payload = run_ollama(
            args.ollama_model,
            args.ollama_url,
            split=args.split,
            prompt_mode=args.prompt_mode,
            rewrite_scope=args.rewrite_scope,
            examples_path=args.examples,
            dialog_jsonl=args.dialog_jsonl,
            max_retries=args.max_retries,
        )
    elif args.runtime == "openai":
        payload = run_openai(
            args.openai_model,
            args.openai_url,
            split=args.split,
            prompt_mode=args.prompt_mode,
            rewrite_scope=args.rewrite_scope,
            examples_path=args.examples,
            dialog_jsonl=args.dialog_jsonl,
            max_retries=args.max_retries,
        )
    else:
        payload = run_model(
            args.runtime,
            split=args.split,
            stop_mode=args.stop_mode,
            prompt_mode=args.prompt_mode,
            rewrite_scope=args.rewrite_scope,
            examples_path=args.examples,
            dialog_jsonl=args.dialog_jsonl,
            max_retries=args.max_retries,
        )
    path = write_payload(payload, output_dir)
    if output_dir.resolve() == REPORT_DIR.resolve():
        summary = write_summary(output_dir)
        print(f"Wrote {path.relative_to(ROOT)}")
        print(summary)
        return
    print(f"Wrote {path.relative_to(ROOT)}")
    print(json.dumps(payload.get("summary"), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
