"""Reproducible Cloud-GPU Training Pipeline for PsychNurse Custom Student Model.

Pipeline:
  1. Validate clinical approval (`training_approved: true`), zero evaluation leakage
     (0 EVAL-AH-002 Budi, 0 EVAL-AH-003 Damar, 0 held_out), and checkpoint safety
     (hard refusal to overwrite `models/ardi-lora-pilot`).
  2. Stage 1 — QLoRA SFT with assistant-only loss masking on lightweight student base
     (`Qwen/Qwen3-1.7B` or `Qwen/Qwen2.5-1.5B-Instruct`).
  3. Stage 2 — Preference alignment (`DPO` or `ORPO`) using contrastive failure pairs.
  4. Stage 3 — Merge LoRA adapter into fp16 weights + GGUF `Q4_K_M` export recipe.
  5. Write full `experiment_manifest.json` (dataset SHA-256, hyperparameters, seed, git hash).

Designed for Colab T4 / Kaggle / RunPod (16 GB VRAM), with `--dry-run` local verification.

Usage:
  # Local offline pipeline & manifest smoke test:
  python scripts/train_custom_student_sft_dpo.py --output-dir models/student-qwen3-1.7b-v1 --dry-run --allow-unapproved-dry-run

  # Cloud GPU training (after clinical approval via scripts/apply_clinical_review.py):
  python scripts/train_custom_student_sft_dpo.py --base-model Qwen/Qwen3-1.7B --pref-method dpo --output-dir models/student-qwen3-1.7b-v1
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_sp1_sft_dpo_dataset as builder  # noqa: E402

PROTECTED_PILOT_DIR = (ROOT / "models/ardi-lora-pilot").resolve()
PROTECTED_V1_DIR = (ROOT / "models/student-qwen3-1.7b-sp1-v1").resolve()
PROTECTED_V2_DIR = (ROOT / "models/student-qwen3-1.7b-sp1-sp4-v2").resolve()
PROTECTED_ALL5_DIR = (ROOT / "models/student-qwen3-1.7b-all5-v1").resolve()
PROTECTED_ALL7_V1_DIR = (ROOT / "models/student-qwen3-1.7b-all7-v1").resolve()
PROTECTED_CHECKPOINT_DIRS = (
    PROTECTED_PILOT_DIR,
    PROTECTED_V1_DIR,
    PROTECTED_V2_DIR,
    PROTECTED_ALL5_DIR,
    PROTECTED_ALL7_V1_DIR,
)
DEFAULT_DATASET_DIR = ROOT / "data/candidates/sp1_custom_model_v1"
DEFAULT_BASE_MODEL = "Qwen/Qwen3-1.7B"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_head_hash() -> str:
    try:
        out = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL)
        return out.decode("utf-8").strip()
    except Exception:
        return "unknown"


def assert_safe_output_dir(output_dir: Path) -> Path:
    resolved = output_dir.resolve()
    for protected in PROTECTED_CHECKPOINT_DIRS:
        if resolved == protected or protected in resolved.parents:
            raise ValueError(
                f"SAFETY BLOCK: Checkpoint terverifikasi di {protected} tidak boleh ditimpa."
            )
    return resolved


def load_verified_datasets(
    dataset_dir: Path,
    *,
    allow_unapproved: bool = False,
) -> tuple[list[dict], list[dict], dict]:
    sft_path = dataset_dir / "sft_train_candidates.jsonl"
    dpo_path = dataset_dir / "dpo_pairs_candidates.jsonl"
    if not sft_path.exists() or not dpo_path.exists():
        raise FileNotFoundError(f"Dataset files missing in {dataset_dir}. Run build_sp1_sft_dpo_dataset.py first.")

    all_sft = [json.loads(line) for line in sft_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    all_dpo = [json.loads(line) for line in dpo_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    builder.assert_no_evaluation_leakage(all_sft, all_dpo)

    if allow_unapproved:
        sft_rows = all_sft
        dpo_rows = all_dpo
    else:
        sft_rows = [r for r in all_sft if r.get("training_approved") is True]
        dpo_rows = [r for r in all_dpo if r.get("training_approved") is True]
        all_sps_present = {r.get("sp", "SP1") for r in all_sft}
        approved_sps_present = {r.get("sp", "SP1") for r in sft_rows}
        missing_approved_sps = sorted(all_sps_present - approved_sps_present)
        if not sft_rows or not dpo_rows or missing_approved_sps:
            detail = f" (SP belum disetujui: {', '.join(missing_approved_sps)})" if missing_approved_sps else ""
            raise ValueError(
                f"TRAINING BLOCKED: Dataset belum disetujui klinis (`training_approved: true`){detail}. "
                "Review CLINICAL_REVIEW_SHEET.md lalu jalankan scripts/apply_clinical_review.py terlebih dahulu."
            )

    meta = {
        "sft_path": str(sft_path),
        "dpo_path": str(dpo_path),
        "sft_sha256": _sha256_file(sft_path),
        "dpo_sha256": _sha256_file(dpo_path),
        "sft_total_rows": len(all_sft),
        "sft_selected_rows": len(sft_rows),
        "dpo_total_rows": len(all_dpo),
        "dpo_selected_rows": len(dpo_rows),
        "sft_by_sp": dict(sorted(Counter(r.get("sp", "SP1") for r in sft_rows).items())),
        "dpo_by_sp": dict(sorted(Counter(r.get("sp", "SP1") for r in dpo_rows).items())),
        "sft_profiles": dict(sorted(Counter(r.get("profile_id", "unknown") for r in sft_rows).items())),
        "dpo_categories": dict(sorted(Counter(r.get("failure_category", "unknown") for r in dpo_rows).items())),
        "allow_unapproved_override": allow_unapproved,
        "anti_leakage_verified": True,
        "held_out_sealed": True,
    }
    return sft_rows, dpo_rows, meta


def mask_non_assistant_labels(input_ids: list[int], assistant_marker_ids: list[int]) -> list[int]:
    """Mask all tokens up to and including the final assistant header with -100.

    Guarantees assistant-only loss masking so the student model learns spoken patient
    realization rather than memorizing system prompts or student questions.
    """
    if not assistant_marker_ids or len(assistant_marker_ids) > len(input_ids):
        return [-100] * len(input_ids)

    marker_len = len(assistant_marker_ids)
    last_match_end = -1
    for i in range(len(input_ids) - marker_len + 1):
        if input_ids[i : i + marker_len] == assistant_marker_ids:
            last_match_end = i + marker_len

    if last_match_end == -1:
        return [-100] * len(input_ids)

    return [-100] * last_match_end + list(input_ids[last_match_end:])


def build_experiment_manifest(args: argparse.Namespace, dataset_meta: dict, output_dir: Path) -> dict:
    merged_dir = output_dir / "merged_fp16"
    gguf_f16 = output_dir / f"{output_dir.name}-f16.gguf"
    gguf_q4 = output_dir / f"{output_dir.name}-Q4_K_M.gguf"

    return {
        "schema_version": "1.0",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": _git_head_hash(),
        "dry_run": bool(args.dry_run),
        "base_model": args.base_model,
        "preference_method": args.pref_method,
        "seed": args.seed,
        "output_dir": str(output_dir),
        "hyperparameters": {
            "qlora_4bit_nf4": True,
            "lora_r": args.lora_r,
            "lora_alpha": args.lora_alpha,
            "lora_dropout": args.lora_dropout,
            "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            "sft_epochs": args.sft_epochs,
            "sft_lr": args.sft_lr,
            "sft_batch_size": args.batch_size,
            "grad_accum": args.grad_accum,
            "max_seq_len": args.max_seq_len,
            "assistant_only_loss_masking": True,
            "pref_epochs": args.pref_epochs,
            "pref_lr": args.pref_lr,
            "pref_beta": args.pref_beta,
        },
        "dataset": dataset_meta,
        "gguf_export_plan": {
            "merged_fp16_dir": str(merged_dir),
            "gguf_f16_path": str(gguf_f16),
            "gguf_q4_k_m_path": str(gguf_q4),
            "convert_cmd": f"python convert_hf_to_gguf.py {merged_dir} --outfile {gguf_f16} --outtype f16",
            "quantize_cmd": f"llama-quantize {gguf_f16} {gguf_q4} Q4_K_M",
        },
        "release_gate_command": (
            f"python scripts/evaluate_student_release_gate.py --student-name {output_dir.name} "
            f"--v2-run <path_to_v2.json> --open-dev-run <path_to_open_dev.json> --gen-run <path_to_gen.json>"
        ),
    }


def _filter_init_kwargs(cls, kwargs: dict) -> dict:
    """Keep only kwargs accepted by `cls.__init__` across transformers/trl versions."""
    import inspect

    sig = inspect.signature(cls.__init__)
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
        return kwargs
    allowed = set(sig.parameters.keys())
    return {k: v for k, v in kwargs.items() if k in allowed}


def _safe_apply_chat_template(tokenizer, messages: list[dict], *, add_generation_prompt: bool) -> str:
    try:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=add_generation_prompt,
            enable_thinking=False,
        )
    except TypeError:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=add_generation_prompt,
        )


def _run_cloud_gpu_training(
    args: argparse.Namespace,
    sft_rows: list[dict],
    dpo_rows: list[dict],
    output_dir: Path,
) -> dict:
    """Execute QLoRA SFT (assistant-only loss) -> DPO/ORPO -> Merge LoRA on GPU (T4/L4/A100)."""
    import gc
    import time

    def _log(msg: str) -> None:
        ts = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
        print(f"[{ts}] {msg}", flush=True)

    def _fmt_dur(seconds: float) -> str:
        s = max(0, int(round(seconds)))
        m, sec = divmod(s, 60)
        h, m = divmod(m, 60)
        return f"{h}j {m:02d}m {sec:02d}d" if h else f"{m}m {sec:02d}d"

    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            BitsAndBytesConfig,
            Trainer,
            TrainerCallback,
            TrainingArguments,
        )
        from trl import DPOConfig, DPOTrainer
    except ImportError as exc:
        raise RuntimeError(
            f"Dependency training cloud GPU belum terpasang ({exc}). "
            "Jalankan di Colab T4 / Kaggle / RunPod dengan: "
            "pip install torch transformers datasets peft trl bitsandbytes accelerate"
        ) from exc

    class _StageProgressCallback(TrainerCallback):
        def __init__(self, stage_name: str):
            self.stage_name = stage_name
            self.t0 = time.monotonic()

        def on_train_begin(self, args, state, control, **kwargs):
            self.t0 = time.monotonic()
            _log(f"[{self.stage_name}] Mulai training: total {state.max_steps} optimizer steps ({args.num_train_epochs} epoch).")

        def on_log(self, args, state, control, logs=None, **kwargs):
            if not logs or state.max_steps <= 0:
                return
            step = state.global_step
            pct = min(100.0, 100.0 * step / state.max_steps)
            elapsed = time.monotonic() - self.t0
            eta = (elapsed / step) * (state.max_steps - step) if step > 0 else 0.0
            parts = [f"step {step}/{state.max_steps} ({pct:5.1f}%)"]
            if "epoch" in logs:
                parts.append(f"ep={logs['epoch']:.2f}")
            if "loss" in logs:
                parts.append(f"loss={logs['loss']:.4f}")
            if "rewards/margins" in logs:
                parts.append(f"margin={logs['rewards/margins']:.3f}")
            if "rewards/accuracies" in logs:
                parts.append(f"acc={logs['rewards/accuracies']*100:.1f}%")
            parts.append(f"elapsed={_fmt_dur(elapsed)}")
            if step < state.max_steps:
                parts.append(f"ETA~{_fmt_dur(eta)}")
            _log(f"[{self.stage_name}] " + " | ".join(parts))

        def on_train_end(self, args, state, control, **kwargs):
            _log(f"[{self.stage_name}] Selesai dalam {_fmt_dur(time.monotonic() - self.t0)}.")

    t_all = time.monotonic()
    torch.manual_seed(args.seed)
    major_cc = torch.cuda.get_device_capability(0)[0] if torch.cuda.is_available() else 0
    gpu_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
    # Require native Ampere+ (sm_80+) BF16; T4 (sm_75) emulates BF16 slowly and fails cuBLAS bf16->fp32 addmm in TRL DPO.
    use_bf16 = bool(torch.cuda.is_available() and major_cc >= 8 and torch.cuda.is_bf16_supported())
    use_fp16 = bool(torch.cuda.is_available() and not use_bf16)
    compute_dtype = torch.bfloat16 if use_bf16 else torch.float16
    _log(f"[Stage 0/3] Device: {gpu_name} (CC={major_cc}) | compute_dtype={compute_dtype} | SFT={len(sft_rows)} | DPO={len(dpo_rows)}")
    _log(f"[Stage 0/3] Mengunduh & memuat tokenizer + base model 4-bit NF4: {args.base_model} ...")

    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=compute_dtype,
        bnb_4bit_use_double_quant=True,
    )

    try:
        model = AutoModelForCausalLM.from_pretrained(
            args.base_model,
            quantization_config=bnb_config,
            dtype=compute_dtype,
            device_map="auto",
            trust_remote_code=True,
        )
    except TypeError:
        model = AutoModelForCausalLM.from_pretrained(
            args.base_model,
            quantization_config=bnb_config,
            torch_dtype=compute_dtype,
            device_map="auto",
            trust_remote_code=True,
        )
    model.config.use_cache = False
    if not use_bf16:
        if getattr(model.config, "torch_dtype", None) == torch.bfloat16:
            model.config.torch_dtype = torch.float16
        if getattr(model.config, "dtype", None) == torch.bfloat16:
            model.config.dtype = torch.float16
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

    sft_out = output_dir / "sft_adapter"
    resume_sft = getattr(args, "resume_sft_adapter", None)
    trainer = None

    if resume_sft:
        resume_path = Path(resume_sft)
        if not resume_path.is_absolute():
            resume_path = ROOT / resume_path
        if not resume_path.exists():
            raise FileNotFoundError(f"SFT adapter untuk resume tidak ditemukan: {resume_path}")
        model = PeftModel.from_pretrained(model, str(resume_path), is_trainable=True)
        sft_out = resume_path
        sft_metrics = {"resumed_from": str(resume_path)}
    else:
        lora_cfg = LoraConfig(
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=args.lora_dropout,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        )
        model = get_peft_model(model, lora_cfg)

        assistant_marker = "<|im_start|>assistant\n"
        marker_ids = tokenizer.encode(assistant_marker, add_special_tokens=False)

        def _tokenize_sft(row: dict) -> dict:
            text = _safe_apply_chat_template(tokenizer, row["messages"], add_generation_prompt=False)
            enc = tokenizer(text, truncation=True, max_length=args.max_seq_len, padding=False)
            enc["labels"] = mask_non_assistant_labels(enc["input_ids"], marker_ids)
            return enc

        _log(f"[Stage 1/3 · SFT] Menokenisasi {len(sft_rows)} sampel SFT (assistant-only loss masking)...")
        sft_ds = Dataset.from_list([_tokenize_sft(r) for r in sft_rows])
        _log(f"[Stage 1/3 · SFT] Tokenisasi selesai. Menyiapkan QLoRA Trainer...")

        def _collate(features: list[dict]) -> dict:
            max_len = max(len(f["input_ids"]) for f in features)
            pad_id = tokenizer.pad_token_id
            batch_ids, batch_mask, batch_labels = [], [], []
            for f in features:
                pad_n = max_len - len(f["input_ids"])
                batch_ids.append(f["input_ids"] + [pad_id] * pad_n)
                batch_mask.append([1] * len(f["input_ids"]) + [0] * pad_n)
                batch_labels.append(f["labels"] + [-100] * pad_n)
            return {
                "input_ids": torch.tensor(batch_ids, dtype=torch.long),
                "attention_mask": torch.tensor(batch_mask, dtype=torch.long),
                "labels": torch.tensor(batch_labels, dtype=torch.long),
            }

        sft_args = TrainingArguments(**_filter_init_kwargs(TrainingArguments, {
            "output_dir": str(sft_out),
            "num_train_epochs": args.sft_epochs,
            "per_device_train_batch_size": args.batch_size,
            "gradient_accumulation_steps": args.grad_accum,
            "learning_rate": args.sft_lr,
            "warmup_steps": 5,
            "logging_steps": 10,
            "save_strategy": "epoch",
            "gradient_checkpointing": True,
            "bf16": use_bf16,
            "fp16": use_fp16,
            "seed": args.seed,
            "report_to": "none",
        }))
        trainer = Trainer(
            model=model,
            args=sft_args,
            train_dataset=sft_ds,
            data_collator=_collate,
            callbacks=[_StageProgressCallback("Stage 1/3 · SFT")],
        )
        sft_metrics = trainer.train().metrics
        _log(f"[Stage 1/3 · SFT] Menyimpan SFT LoRA adapter ke {sft_out} ...")
        model.save_pretrained(sft_out)
        tokenizer.save_pretrained(sft_out)

    # Guarantee fp32 trainable LoRA params (for fp16 GradScaler) and zero stray bf16 tensors on T4 (CC < 8.0)
    for param in model.parameters():
        if param.requires_grad and param.dtype != torch.float32:
            param.data = param.data.to(torch.float32)
        elif (not use_bf16) and param.dtype == torch.bfloat16:
            param.data = param.data.to(torch.float16)
    for buf in model.buffers():
        if (not use_bf16) and buf.dtype == torch.bfloat16:
            buf.data = buf.data.to(torch.float16)

    # Stage 2: Preference Tuning (DPO / ORPO) — ref_model=None reuses base weights with adapter disabled (T4 friendly)
    _log(f"[Stage 2/3 · {args.pref_method.upper()}] Menyiapkan {len(dpo_rows)} pasang preference alignment...")
    pref_records = []
    for row in dpo_rows:
        prompt_text = _safe_apply_chat_template(tokenizer, row["prompt"], add_generation_prompt=True)
        pref_records.append({
            "prompt": prompt_text,
            "chosen": row["chosen"],
            "rejected": row["rejected"],
        })
    pref_ds = Dataset.from_list(pref_records)

    pref_out = output_dir / f"{args.pref_method}_adapter"
    # On pre-Ampere GPUs (e.g. T4 sm_75), disable AMP GradScaler in DPO/ORPO (`fp16=False, bf16=False`)
    # while keeping 4-bit NF4 `bnb_4bit_compute_dtype=torch.float16` and fp32 LoRA weights.
    # This avoids both cuBLAS bf16->fp32 addmm failures and GradScaler `_amp_foreach_non_finite_check_and_unscale_cuda`.
    common_pref = {
        "output_dir": str(pref_out),
        "num_train_epochs": args.pref_epochs,
        "per_device_train_batch_size": args.batch_size,
        "gradient_accumulation_steps": args.grad_accum,
        "learning_rate": args.pref_lr,
        "beta": args.pref_beta,
        "max_length": args.max_seq_len,
        "max_prompt_length": args.max_seq_len - 128,
        "gradient_checkpointing": True,
        "bf16": use_bf16,
        "fp16": False,
        "logging_steps": 10,
        "seed": args.seed,
        "report_to": "none",
    }
    if args.pref_method == "orpo":
        from trl import ORPOConfig, ORPOTrainer

        pref_cfg = ORPOConfig(**_filter_init_kwargs(ORPOConfig, common_pref))
        pref_trainer = ORPOTrainer(
            model=model,
            args=pref_cfg,
            train_dataset=pref_ds,
            processing_class=tokenizer,
            callbacks=[_StageProgressCallback("Stage 2/3 · ORPO")],
        )
    else:
        pref_cfg = DPOConfig(**_filter_init_kwargs(DPOConfig, common_pref))
        pref_trainer = DPOTrainer(
            model=model,
            ref_model=None,
            args=pref_cfg,
            train_dataset=pref_ds,
            processing_class=tokenizer,
            callbacks=[_StageProgressCallback("Stage 2/3 · DPO")],
        )

    pref_metrics = pref_trainer.train().metrics
    _log(f"[Stage 2/3 · {args.pref_method.upper()}] Menyimpan adapter akhir ke {pref_out} ...")
    pref_trainer.model.save_pretrained(pref_out)
    tokenizer.save_pretrained(pref_out)

    # Free GPU/RAM cleanly before loading FP16 base for merge (keeps Colab 12 GB RAM safe)
    _log("[Stage 3/3 · Merge FP16] Membersihkan VRAM/RAM lalu memuat base model FP16 di CPU untuk merge LoRA...")
    del trainer, pref_trainer, model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    # Stage 3: Merge LoRA into FP16 for GGUF conversion
    # Guard against Colab's preinstalled incompatible `torchao` triggering PEFT version check on merge
    try:
        import peft.import_utils as _piu
        _piu.is_torchao_available = lambda: False
        import peft.tuners.lora.model as _plm
        if hasattr(_plm, "is_torchao_available"):
            _plm.is_torchao_available = lambda: False
    except Exception:
        pass
    merged_dir = output_dir / "merged_fp16"
    try:
        base_fp16 = AutoModelForCausalLM.from_pretrained(
            args.base_model,
            dtype=torch.float16,
            device_map="cpu",
            trust_remote_code=True,
        )
    except TypeError:
        base_fp16 = AutoModelForCausalLM.from_pretrained(
            args.base_model,
            torch_dtype=torch.float16,
            device_map="cpu",
            trust_remote_code=True,
        )
    _log(f"[Stage 3/3 · Merge FP16] Menggabungkan LoRA adapter ({pref_out}) ke bobot FP16...")
    merged = PeftModel.from_pretrained(base_fp16, str(pref_out)).merge_and_unload()
    _log(f"[Stage 3/3 · Merge FP16] Menyimpan model FP16 tergabung ke {merged_dir} ...")
    merged.save_pretrained(merged_dir, safe_serialization=True)
    tokenizer.save_pretrained(merged_dir)
    _log(f"[Selesai] Seluruh pipeline SFT -> {args.pref_method.upper()} -> Merge FP16 tuntas dalam {_fmt_dur(time.monotonic() - t_all)}.")

    return {
        "sft_metrics": sft_metrics,
        "pref_metrics": pref_metrics,
        "sft_adapter_dir": str(sft_out),
        "pref_adapter_dir": str(pref_out),
        "merged_fp16_dir": str(merged_dir),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PsychNurse Custom Student QLoRA SFT -> DPO/ORPO Trainer")
    parser.add_argument("--base-model", default=DEFAULT_BASE_MODEL)
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DATASET_DIR)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--pref-method", choices=["dpo", "orpo"], default="dpo")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--lora-dropout", type=float, default=0.05)
    parser.add_argument("--sft-epochs", type=float, default=3.0)
    parser.add_argument("--sft-lr", type=float, default=2e-4)
    parser.add_argument("--pref-epochs", type=float, default=1.5)
    parser.add_argument("--pref-lr", type=float, default=5e-5)
    parser.add_argument("--pref-beta", type=float, default=0.1)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--max-seq-len", type=int, default=768)
    parser.add_argument(
        "--resume-sft-adapter",
        type=Path,
        default=None,
        help="Opsional: lanjutkan langsung ke Stage 2 DPO + Merge dari folder sft_adapter yang sudah tersimpan.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate data, guards, and write manifest without GPU training")
    parser.add_argument(
        "--allow-unapproved-dry-run",
        action="store_true",
        help="Only valid with --dry-run to smoke-test unapproved candidate datasets",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.allow_unapproved_dry_run and not args.dry_run:
        raise ValueError("--allow-unapproved-dry-run hanya boleh digunakan bersama --dry-run.")

    output_dir = assert_safe_output_dir(args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir)
    dataset_dir = args.dataset_dir if args.dataset_dir.is_absolute() else ROOT / args.dataset_dir
    sft_rows, dpo_rows, dataset_meta = load_verified_datasets(
        dataset_dir,
        allow_unapproved=bool(args.dry_run and args.allow_unapproved_dry_run),
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = build_experiment_manifest(args, dataset_meta, output_dir)

    if not args.dry_run:
        manifest["training_result"] = _run_cloud_gpu_training(args, sft_rows, dpo_rows, output_dir)

    manifest_path = output_dir / "experiment_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
