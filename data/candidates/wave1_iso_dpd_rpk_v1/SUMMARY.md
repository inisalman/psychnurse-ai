# Ringkasan Kandidat Dataset Gelombang 1 (`ISO-03` + `DPD-05` + `RPK-06`)

Status: **`draft_pending_clinical_review`** (`training_approved: false`).
Anti-leakage check: **PASS** (0 profil `EVAL-*`: EVAL-AH-002, EVAL-AH-003, EVAL-DPD-002, EVAL-DPD-003, EVAL-HDR-002, EVAL-HDR-003, EVAL-ISO-002, EVAL-ISO-003, EVAL-RPK-002, EVAL-RPK-003; 0 `held_out`).
Referensi grounding klinis: `data/evidence/{iso,dpd,rpk}_v1/` + `data/evidence/kti_cases_v1/` (0 salinan identitas pasien nyata).
Lembar review klinis: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).

## 1. SFT Candidates: **987** baris (termasuk 0 baris AI Teacher terverifikasi)
- `dpd`: 322
- `isos`: 322
- `rpk`: 343

## 2. DPO Preference Pairs: **336** pasang
- `dpd`: 105
- `isos`: 105
- `rpk`: 126

## 3. Memperkaya Variasi Bahasa dengan AI Teacher Generator (Opsional)
```bash
# Dry-run verifikasi prompt & anti-leakage tanpa memanggil model:
python3 scripts/generate_teacher_wave1_dataset.py --dry-run

# Jalankan AI Teacher (lokal llama-server / Ollama / OpenAI-compatible) lalu gabungkan:
python3 scripts/generate_teacher_wave1_dataset.py --teacher-url http://127.0.0.1:8081 --teacher-model qwen3-4b-q4
python3 scripts/build_wave1_student_dataset.py
```

## 4. Alur Review Klinis & Training
1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu ACC via:
   `python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/wave1_iso_dpd_rpk_v1 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed`
2. Latih atau gabungkan ke master 7-diagnosis sebelum training Colab T4.
