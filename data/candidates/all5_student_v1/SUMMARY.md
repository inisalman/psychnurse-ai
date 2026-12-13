# Ringkasan Kandidat Dataset Unified 5 Diagnosis (`all5_student_v1`)

Status: **`draft_pending_clinical_review`** (`training_approved: false`).
Anti-leakage check: **PASS** (0 profil `EVAL-*`: EVAL-AH-002, EVAL-AH-003, EVAL-DPD-002, EVAL-DPD-003, EVAL-HDR-002, EVAL-HDR-003, EVAL-ISO-002, EVAL-ISO-003, EVAL-RPK-002, EVAL-RPK-003; 0 `held_out`).
Lembar review klinis: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).

## 1. SFT Candidates: **1909** baris
- `dpd`: 322
- `halusinasi`: 670
- `hdr`: 252
- `isos`: 322
- `rpk`: 343

## 2. DPO Preference Pairs: **734** pasang
- `dpd`: 105
- `halusinasi`: 335
- `hdr`: 63
- `isos`: 105
- `rpk`: 126

## 3. Alur Training Google Colab T4 (1 Unified GGUF ~1.03 GiB)
1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu ACC via:
   `python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/all5_student_v1 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed`
2. Kemas bundle Colab `all5`:
   `python3 scripts/pack_colab_training_bundle.py --dataset-dir data/candidates/all5_student_v1 --include-sp2-sp4-eval --output reports/colab_bundle/psychnurse_student_all5_v1_train_bundle.zip`
3. Buka `notebooks/train_student_all5_v1_colab.ipynb` di Google Colab (T4 GPU) → upload zip → Run All!
