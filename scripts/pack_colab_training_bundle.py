"""Pack minimal self-contained bundle for Google Colab / Kaggle GPU training.

Includes ONLY approved training datasets, scripts, scenarios, and anti-leakage
reference markers — NEVER includes `held_out.json`, `.venv`, `.git`, or
`models/ardi-lora-pilot`.

Usage:
  python scripts/pack_colab_training_bundle.py
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ZIP = ROOT / "reports/colab_bundle/psychnurse_student_train_bundle.zip"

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


def build_bundle(output_zip: Path = DEFAULT_ZIP) -> dict:
    files_to_pack: list[Path] = []
    for rel in INCLUDE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"Required bundle file missing: {rel}")
        files_to_pack.append(p)

    for p in sorted((ROOT / "scenarios").glob("*.py")):
        files_to_pack.append(p)

    # Hard safety check: NEVER pack held_out or pilot checkpoint
    for p in files_to_pack:
        norm = str(p).casefold()
        if "held_out" in norm or "ardi-lora-pilot" in norm:
            raise ValueError(f"SAFETY BLOCK: Forbidden file in Colab bundle: {p}")

    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files_to_pack:
            arcname = p.relative_to(ROOT).as_posix()
            zf.write(p, arcname)

    return {
        "bundle_path": str(output_zip),
        "file_count": len(files_to_pack),
        "size_kb": round(output_zip.stat().st_size / 1024.0, 1),
        "held_out_excluded": True,
    }


if __name__ == "__main__":
    print(json.dumps(build_bundle(), indent=2))
