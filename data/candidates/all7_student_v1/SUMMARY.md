# Ringkasan Master Dataset Unified 7 Diagnosis (`all7_student_v1`)

Status: **`draft_pending_clinical_review`** (`training_approved: false`).
Profil training sintetis disjoin: **49 profil** (7 primer + 42 `TRAIN-*`, 28 stasiun SP1–SP4).
Anti-leakage check: **PASS** (0 dari 14 profil `EVAL-*`: EVAL-AH-002, EVAL-AH-003, EVAL-DPD-002, EVAL-DPD-003, EVAL-HDR-002, EVAL-HDR-003, EVAL-ISO-002, EVAL-ISO-003, EVAL-RBD-002, EVAL-RBD-003, EVAL-RPK-002, EVAL-RPK-003, EVAL-WHM-002, EVAL-WHM-003; 0 `held_out`).
Lembar review klinis: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).

## 1. SFT Candidates: **2693** baris
- `dpd`: 357
- `halusinasi`: 670
- `hdr`: 252
- `isos`: 357
- `rbd`: 364
- `rpk`: 343
- `whm`: 350

## 2. DPO Preference Pairs: **1066** pasang
- `dpd`: 109
- `halusinasi`: 341
- `hdr`: 67
- `isos`: 109
- `rbd`: 168
- `rpk`: 132
- `whm`: 140

## 3. Alur Training Final Google Colab T4 (1 Unified GGUF ~1.03 GiB untuk 7 Diagnosis)
1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu ACC via:
   `python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/all7_student_v1 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed`
2. Kemas bundle Colab `all7`:
   `python3 scripts/pack_colab_training_bundle.py --dataset-dir data/candidates/all7_student_v1 --include-sp2-sp4-eval --output reports/colab_bundle/psychnurse_student_all7_v1_train_bundle.zip`
3. Buka `notebooks/train_student_all7_v1_colab.ipynb` di Google Colab (T4 GPU) → upload zip → Run All!
