"""Pack minimal self-contained bundle for Google Colab / Kaggle GPU training.

Includes ONLY training datasets, scripts, scenarios, and open evaluation suites —
NEVER includes `held_out*`, `.venv`, `.git`, `models/ardi-lora-pilot`, or
`models/student-qwen3-1.7b-sp1-v1`.

Usage:
  # SP1 v1 bundle (default):
  python3 scripts/pack_colab_training_bundle.py

  # SP1-SP4 Student v2 bundle (training + in-Colab open benchmark & release gate):
  python3 scripts/pack_colab_training_bundle.py \
    --dataset-dir data/candidates/sp1_sp4_student_v2 \
    --include-sp2-sp4-eval \
    --output reports/colab_bundle/psychnurse_student_v2_train_bundle.zip
"""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ZIP = ROOT / "reports/colab_bundle/psychnurse_student_train_bundle.zip"
DEFAULT_V2_ZIP = ROOT / "reports/colab_bundle/psychnurse_student_v2_train_bundle.zip"
DEFAULT_V1_DATASET_DIR = ROOT / "data/candidates/sp1_custom_model_v1"
DEFAULT_V2_DATASET_DIR = ROOT / "data/candidates/sp1_sp4_student_v2"

INCLUDE_FILES = (
    "scripts/train_custom_student_sft_dpo.py",
    "scripts/build_sp1_sft_dpo_dataset.py",
    "data/candidates/sp1_custom_model_v1/sft_train_candidates.jsonl",
    "data/candidates/sp1_custom_model_v1/dpo_pairs_candidates.jsonl",
    "data/candidates/sp1_custom_model_v1/dataset_manifest.json",
    "data/candidates/training_profiles_v1.json",
    "data/evaluation/simulator_profiles_v1.json",
    "data/scenarios/ardi_v1_1.json",
    "data/scenarios/ardi_sp1_v1.json",
)

V2_EXTRA_FILES = (
    "scripts/build_sp1_sp4_sft_dpo_dataset.py",
    "scripts/apply_clinical_review.py",
    "scripts/run_sp2_sp4_llm_benchmark.py",
    "scripts/evaluate_sp2_sp4_release_gate.py",
    "scripts/run_sp1_model_audit.py",
    "scripts/run_generalization_benchmark.py",
    "scripts/evaluate_student_release_gate.py",
    "data/scenarios/ardi_sp2_v1.json",
    "data/scenarios/ardi_sp3_v1.json",
    "data/scenarios/ardi_sp4_v1.json",
    "data/evaluation/sp2_sp4_eval_v1/llm_eval_cases.json",
    "data/evaluation/sp2_sp4_eval_v1/turn_expectations.json",
    "data/evaluation/sp1_model_audit_v1/cases.json",
    "data/evaluation/sp1_model_audit_v1/rewrite_turn_expectations.json",
    "data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl",
)

FORBIDDEN_MARKERS = (
    "held_out",
    "ardi-lora-pilot",
    "student-qwen3-1.7b-sp1-v1",
    "student-qwen3-1.7b-sp1-sp4-v2",
    "student-qwen3-1.7b-all5-v1",
    "student-qwen3-1.7b-all7-v1",
    "kti_cases_v1",
    "data/raw",
)


def build_bundle(
    output_zip: Path = DEFAULT_ZIP,
    *,
    dataset_dir: Path | None = None,
    include_sp2_sp4_eval: bool = False,
) -> dict:
    ds_dir = (
        DEFAULT_V1_DATASET_DIR
        if dataset_dir is None
        else (dataset_dir if dataset_dir.is_absolute() else ROOT / dataset_dir)
    )
    rel_list: list[str] = [
        "scripts/train_custom_student_sft_dpo.py",
        "scripts/build_sp1_sft_dpo_dataset.py",
        "data/candidates/training_profiles_v1.json",
        "data/evaluation/simulator_profiles_v1.json",
        "data/scenarios/ardi_v1_1.json",
        "data/scenarios/ardi_sp1_v1.json",
    ]
    if include_sp2_sp4_eval or ds_dir.resolve() != DEFAULT_V1_DATASET_DIR.resolve():
        rel_list.extend(V2_EXTRA_FILES)

    files_to_pack: list[Path] = []
    seen: set[Path] = set()

    def _add(p: Path) -> None:
        resolved = p.resolve()
        if resolved in seen:
            return
        if not resolved.exists():
            raise FileNotFoundError(f"Required bundle file missing: {p}")
        seen.add(resolved)
        files_to_pack.append(resolved)

    for rel in rel_list:
        _add(ROOT / rel)

    # Always include all synthetic scenario contracts & eval profile registries required by
    # scenarios/diagnosis_registry.py and assert_no_evaluation_leakage (never held_out*).
    for p in sorted((ROOT / "data/scenarios").glob("*.json")):
        _add(p)
    for p in sorted((ROOT / "data/evaluation").glob("*_profiles_v1.json")):
        _add(p)
    for p in sorted((ROOT / "data/candidates").glob("*training_profiles_v1.json")):
        _add(p)

    for extra_script in (
        "scripts/build_multi_diagnosis_student_v3_dataset.py",
        "scripts/build_wave1_student_dataset.py",
        "scripts/build_all5_student_dataset.py",
        "scripts/build_all7_student_dataset.py",
        "scripts/build_all7_v2_student_dataset.py",
        "scripts/generate_teacher_wave1_dataset.py",
        "scripts/run_all5_llm_benchmark.py",
        "scripts/run_all7_llm_benchmark.py",
        "data/evaluation/all5_eval_v1/llm_eval_cases.json",
        "data/evaluation/all7_eval_v1/llm_eval_cases.json",
    ):
        ep = ROOT / extra_script
        if ep.exists():
            _add(ep)

    for fname in ("sft_train_candidates.jsonl", "dpo_pairs_candidates.jsonl", "dataset_manifest.json"):
        _add(ds_dir / fname)

    for p in sorted((ROOT / "scenarios").glob("*.py")):
        _add(p)

    # Hard safety check: NEVER pack held_out or protected checkpoints
    for p in files_to_pack:
        norm = str(p).casefold()
        for bad in FORBIDDEN_MARKERS:
            if bad in norm:
                raise ValueError(f"SAFETY BLOCK: Forbidden file in Colab bundle ({bad}): {p}")

    out_path = output_zip if output_zip.is_absolute() else ROOT / output_zip
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files_to_pack:
            arcname = p.relative_to(ROOT).as_posix()
            zf.write(p, arcname)

    return {
        "bundle_path": str(out_path),
        "dataset_dir": str(ds_dir.relative_to(ROOT)) if ds_dir.is_relative_to(ROOT) else str(ds_dir),
        "file_count": len(files_to_pack),
        "size_kb": round(out_path.stat().st_size / 1024.0, 1),
        "held_out_excluded": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Pack Colab/Kaggle training bundle for PsychNurse Student Model")
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_V1_DATASET_DIR)
    parser.add_argument("--include-sp2-sp4-eval", action="store_true")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    out = args.output
    if out is None:
        out = DEFAULT_V2_ZIP if args.include_sp2_sp4_eval or args.dataset_dir != DEFAULT_V1_DATASET_DIR else DEFAULT_ZIP

    print(
        json.dumps(
            build_bundle(output_zip=out, dataset_dir=args.dataset_dir, include_sp2_sp4_eval=args.include_sp2_sp4_eval),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
