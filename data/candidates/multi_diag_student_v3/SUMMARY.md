# Ringkasan Kandidat Dataset Unified Student v3 (`HAL-01` + `HDR-02`)

Status: **`draft_pending_clinical_review`** (`training_approved: false`).
Anti-leakage check: **PASS** (0 `EVAL-AH-002` Budi, 0 `EVAL-AH-003` Damar, 0 `EVAL-HDR-002` Lina, 0 `EVAL-HDR-003` Fajar, 0 `held_out`).
Lembar review klinis: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).

## 1. SFT Candidates: **922** baris
- `halusinasi`: 670
- `hdr`: 252

## 2. DPO Preference Pairs: **398** pasang
- `halusinasi`: 335
- `hdr`: 63

## 3. Alur Training Colab (1 Unified GGUF ~1 GB di VPS)
1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu ACC via:
   `python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/multi_diag_student_v3 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed`
2. Kemas bundle Colab v3:
   `python3 scripts/pack_colab_training_bundle.py --dataset-dir data/candidates/multi_diag_student_v3 --output reports/colab_bundle/psychnurse_student_v3_train_bundle.zip`
3. Latih di Colab T4 dengan `scripts/train_custom_student_sft_dpo.py --dataset-dir data/candidates/multi_diag_student_v3 --output-dir models/student-qwen3-1.7b-multi-v3` lalu export `Q4_K_M` (~1.0 GiB).
