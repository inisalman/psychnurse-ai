"""Build unified 5-diagnosis SFT + DPO candidate dataset (`all5_student_v1`).

Combines:
  - `data/candidates/multi_diag_student_v3/` (`HAL-01` 670 SFT + 335 DPO, `HDR-02` 252 SFT + 63 DPO)
  - `data/candidates/wave1_iso_dpd_rpk_v1/` (`ISO-03` 322 SFT + 105 DPO, `DPD-05` 322 SFT + 105 DPO,
    `RPK-06` 343 SFT + 126 DPO, plus any verified AI teacher paraphrases)

Total baseline: **1,909 SFT + 734 DPO** across 35 disjoint synthetic training profiles
(5 primary + 30 `TRAIN-*`), covering 5 diagnoses x SP1-SP4 (20 SP stations).

Governance & Scientific Integrity:
  - Strictly excludes ALL 10 sealed evaluation profiles (`EVAL-*`) across all 5 diagnoses
    plus `held_out` markers via `assert_no_evaluation_leakage`.
  - Enforces 0 duplicate IDs and preserves `draft_pending_clinical_review`
    (`training_approved: false`) until formally approved via `scripts/apply_clinical_review.py`.

Usage:
  python3 scripts/build_all5_student_dataset.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_multi_diagnosis_student_v3_dataset as v3_builder  # noqa: E402
import build_sp1_sft_dpo_dataset as sp1_builder  # noqa: E402
import build_wave1_student_dataset as wave1_builder  # noqa: E402

V3_DIR = ROOT / "data/candidates/multi_diag_student_v3"
WAVE1_DIR = ROOT / "data/candidates/wave1_iso_dpd_rpk_v1"
OUT_DIR = ROOT / "data/candidates/all5_student_v1"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _ensure_source_dir(src_dir: Path, builder_fn) -> tuple[list[dict], list[dict]]:
    sft_path = src_dir / "sft_train_candidates.jsonl"
    dpo_path = src_dir / "dpo_pairs_candidates.jsonl"
    if not sft_path.exists() or not dpo_path.exists():
        builder_fn(output_dir=src_dir)
    return _load_jsonl(sft_path), _load_jsonl(dpo_path)


def _normalize_row(row: dict) -> dict:
    item = dict(row)
    item["review_status"] = "draft_pending_clinical_review"
    item["training_approved"] = False
    item.pop("reviewed_by", None)
    item.pop("reviewed_at", None)
    return item


def _assert_unique_ids(rows: list[dict], kind: str) -> None:
    seen: set[str] = set()
    for r in rows:
        rid = r.get("id")
        if not rid:
            raise ValueError(f"Missing id in {kind} row")
        if rid in seen:
            raise ValueError(f"Duplicate {kind} id: {rid}")
        seen.add(rid)


def _render_review_sheet(sft_rows: list[dict], dpo_rows: list[dict], excluded_eval_ids: list[str]) -> str:
    sft_by_diag = Counter(r.get("diagnosis_id", "halusinasi") for r in sft_rows)
    dpo_by_diag = Counter(r.get("diagnosis_id", "halusinasi") for r in dpo_rows)
    lines = [
        "# Lembar Review Klinis Dataset Unified 5 Diagnosis (`all5_student_v1`)",
        "",
        "Status: **`draft_pending_clinical_review`** (`training_approved: false`).",
        "Cakupan: `HAL-01` (SP1–SP4), `HDR-02` (SP1–SP4), `ISO-03` (SP1–SP4), `DPD-05` (SP1–SP4), `RPK-06` (SP1–SP4 Varian A).",
        "",
        "Untuk menyetujui setelah review klinis, jalankan:",
        "```bash",
        'python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/all5_student_v1 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed',
        "```",
        "",
        f"- Total kandidat SFT: **{len(sft_rows)}** ({', '.join(f'`{k}`: {v}' for k, v in sorted(sft_by_diag.items()))})",
        f"- Total kandidat DPO: **{len(dpo_rows)}** ({', '.join(f'`{k}`: {v}' for k, v in sorted(dpo_by_diag.items()))})",
        f"- Anti-leakage: **PASS** (0 profil `EVAL-*`: {', '.join(excluded_eval_ids)}; 0 `held_out`).",
        "",
        "## A. Sampel SFT per Diagnosis & SP",
        "",
    ]
    seen_sft: set[tuple[str, str, str]] = set()
    for row in sft_rows:
        diag = row.get("diagnosis_id", "halusinasi")
        sp = row.get("sp", "SP1")
        routing = row.get("routing", "profile")
        key = (diag, sp, routing)
        if key in seen_sft:
            continue
        seen_sft.add(key)
        msgs = row["messages"]
        lines.append(f"- [ ] `{row['id']}` (`{diag}` · `{sp}` · `{row.get('profile_id')}` · `{routing}`)")
        lines.append(f"  - Mahasiswa: {msgs[-2]['content']}")
        lines.append(f"  - Pasien: {msgs[-1]['content']}")

    lines.extend(["", "## B. Sampel DPO Adversarial per Diagnosis & Kategori Kegagalan", ""])
    seen_dpo: set[tuple[str, str]] = set()
    for row in dpo_rows:
        diag = row.get("diagnosis_id", "halusinasi")
        cat = row.get("failure_category", "unknown")
        key = (diag, cat)
        if key in seen_dpo:
            continue
        seen_dpo.add(key)
        lines.append(f"- [ ] `{row['id']}` (`{diag}` · `{row.get('sp', 'SP1')}` · `{row.get('profile_id')}` · `{cat}`)")
        lines.append(f"  - Mahasiswa: {row['prompt'][-1]['content']}")
        lines.append(f"  - Chosen: {row['chosen']}")
        lines.append(f"  - Rejected: {row['rejected']}")
    lines.append("")
    return "\n".join(lines)


def build_all(
    output_dir: Path = OUT_DIR,
    *,
    v3_dir: Path = V3_DIR,
    wave1_dir: Path = WAVE1_DIR,
) -> dict:
    v3_sft, v3_dpo = _ensure_source_dir(v3_dir, v3_builder.build_all)
    w1_sft, w1_dpo = _ensure_source_dir(wave1_dir, wave1_builder.build_all)

    sft_rows = [_normalize_row(r) for r in (v3_sft + w1_sft)]
    dpo_rows = [_normalize_row(r) for r in (v3_dpo + w1_dpo)]

    _assert_unique_ids(sft_rows, "sft")
    _assert_unique_ids(dpo_rows, "dpo")
    sp1_builder.assert_no_evaluation_leakage(sft_rows, dpo_rows)

    output_dir.mkdir(parents=True, exist_ok=True)
    sft_path = output_dir / "sft_train_candidates.jsonl"
    dpo_path = output_dir / "dpo_pairs_candidates.jsonl"
    sft_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in sft_rows) + "\n", encoding="utf-8")
    dpo_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in dpo_rows) + "\n", encoding="utf-8")

    sft_by_diag = Counter(r.get("diagnosis_id", "halusinasi") for r in sft_rows)
    dpo_by_diag = Counter(r.get("diagnosis_id", "halusinasi") for r in dpo_rows)
    sft_by_sp = Counter(f"{r.get('diagnosis_id', 'halusinasi')}:{r.get('sp', 'SP1')}" for r in sft_rows)
    dpo_by_failure = Counter(r.get("failure_category", "unknown") for r in dpo_rows)
    excluded_eval_ids = sorted(
        m.upper() for m in sp1_builder._load_forbidden_eval_markers() if m.startswith("eval-")
    )

    review_sheet_path = output_dir / "CLINICAL_REVIEW_SHEET.md"
    review_sheet_path.write_text(_render_review_sheet(sft_rows, dpo_rows, excluded_eval_ids), encoding="utf-8")

    manifest = {
        "schema_version": "5.1-unified-all5-hal-hdr-iso-dpd-rpk",
        "diagnoses": ["dpd", "halusinasi", "hdr", "isos", "rpk"],
        "scope": [
            "HAL-01:SP1-SP4",
            "HDR-02:SP1-SP4",
            "ISO-03:SP1-SP4",
            "DPD-05:SP1-SP4",
            "RPK-06:SP1-SP4(Varian-A)",
        ],
        "review_status": "draft_pending_clinical_review",
        "training_approved_sft": 0,
        "training_approved_dpo": 0,
        "anti_leakage": "PASS",
        "excluded_eval_profiles": excluded_eval_ids,
        "held_out_sealed": True,
        "files": {
            "sft_train_candidates.jsonl": {"count": len(sft_rows), "sha256": _sha256_file(sft_path)},
            "dpo_pairs_candidates.jsonl": {"count": len(dpo_rows), "sha256": _sha256_file(dpo_path)},
        },
        "sft_by_diagnosis": dict(sorted(sft_by_diag.items())),
        "dpo_by_diagnosis": dict(sorted(dpo_by_diag.items())),
        "sft_by_diag_sp": dict(sorted(sft_by_sp.items())),
        "dpo_by_failure": dict(sorted(dpo_by_failure.items())),
    }
    manifest_path = output_dir / "dataset_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary_lines = [
        "# Ringkasan Kandidat Dataset Unified 5 Diagnosis (`all5_student_v1`)",
        "",
        "Status: **`draft_pending_clinical_review`** (`training_approved: false`).",
        f"Anti-leakage check: **PASS** (0 profil `EVAL-*`: {', '.join(excluded_eval_ids)}; 0 `held_out`).",
        "Lembar review klinis: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).",
        "",
        f"## 1. SFT Candidates: **{len(sft_rows)}** baris",
        *[f"- `{k}`: {v}" for k, v in sorted(sft_by_diag.items())],
        "",
        f"## 2. DPO Preference Pairs: **{len(dpo_rows)}** pasang",
        *[f"- `{k}`: {v}" for k, v in sorted(dpo_by_diag.items())],
        "",
        "## 3. Alur Training Google Colab T4 (1 Unified GGUF ~1.03 GiB)",
        "1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu ACC via:",
        '   `python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/all5_student_v1 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed`',
        "2. Kemas bundle Colab `all5`:",
        "   `python3 scripts/pack_colab_training_bundle.py --dataset-dir data/candidates/all5_student_v1 --include-sp2-sp4-eval --output reports/colab_bundle/psychnurse_student_all5_v1_train_bundle.zip`",
        "3. Buka `notebooks/train_student_all5_v1_colab.ipynb` di Google Colab (T4 GPU) → upload zip → Run All!",
        "",
    ]
    summary_path = output_dir / "SUMMARY.md"
    summary_path.write_text("\n".join(summary_lines), encoding="utf-8")

    return {
        "sft_count": len(sft_rows),
        "dpo_count": len(dpo_rows),
        "sft_by_diagnosis": dict(sorted(sft_by_diag.items())),
        "dpo_by_diagnosis": dict(sorted(dpo_by_diag.items())),
        "manifest_path": str(manifest_path.relative_to(ROOT)) if manifest_path.is_relative_to(ROOT) else str(manifest_path),
    }


if __name__ == "__main__":
    print(json.dumps(build_all(), ensure_ascii=False, indent=2))
