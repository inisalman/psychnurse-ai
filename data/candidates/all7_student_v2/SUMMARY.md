# Ringkasan Master Dataset Unified 7 Diagnosis v2 (`all7_student_v2`)

Status: **`draft_pending_clinical_review`** (`training_approved: false`).
Profil training sintetis disjoin: **49 profil** (7 primer + 42 `TRAIN-*`, 28 stasiun SP1–SP4).
Anti-leakage check: **PASS** (0 dari 14 profil `EVAL-*`: EVAL-AH-002, EVAL-AH-003, EVAL-DPD-002, EVAL-DPD-003, EVAL-HDR-002, EVAL-HDR-003, EVAL-ISO-002, EVAL-ISO-003, EVAL-RBD-002, EVAL-RBD-003, EVAL-RPK-002, EVAL-RPK-003, EVAL-WHM-002, EVAL-WHM-003; 0 `held_out`).
Lembar review klinis: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).

## 1. SFT Candidates: **3351** baris (+658 natural v2)
- `dpd`: 441
- `halusinasi`: 740
- `hdr`: 420
- `isos`: 441
- `rbd`: 448
- `rpk`: 427
- `whm`: 434

## 2. DPO Preference Pairs: **1192** pasang (+126 hardening v2)
- `dpd`: 121
- `halusinasi`: 374
- `hdr`: 86
- `isos`: 121
- `rbd`: 187
- `rpk`: 144
- `whm`: 159

## 3. Alur Training Colab T4 `all7-v2` (Hyperparameter Halus Anti-Typo)
1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu ACC via:
   `python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/all7_student_v2 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed`
2. Kemas bundle Colab `all7-v2`:
   `python3 scripts/pack_colab_training_bundle.py --dataset-dir data/candidates/all7_student_v2 --include-sp2-sp4-eval --output reports/colab_bundle/psychnurse_student_all7_v2_train_bundle.zip`
3. Buka `notebooks/train_student_all7_v2_colab.ipynb` di Google Colab (T4 GPU) → Run All!
