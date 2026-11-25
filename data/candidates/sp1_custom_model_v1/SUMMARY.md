# Ringkasan Kandidat Dataset Custom Model SP1 (SFT + DPO/ORPO)

Status: **`approved_for_training`** (`training_approved: true`, disetujui oleh **Ns. Salman Al Farisi, S.Kep** pada 25 Nov 2026; panggilan pasien terstandar ke **`Ners`**).
Anti-leakage check: **PASS** (0 kasus `held_out.json`, 0 profil evaluasi `EVAL-AH-002` Budi / `EVAL-AH-003` Damar).
Lembar review klinis satu file: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).

## 1. SFT Candidates (`sft_train_candidates.jsonl`)
- Total giliran SFT: **341**
- Berdasarkan sumber:
  - `dev_v2_approved`: 28
  - `multi_profile_synthetic_v2`: 294
  - `teacher_qwen3_4b_q4_verified`: 19
- Berdasarkan profil pasien fiktif:
  - `PSY-AH-001`: 47
  - `TRAIN-AH-101`: 49
  - `TRAIN-AH-102`: 49
  - `TRAIN-AH-103`: 49
  - `TRAIN-AH-104`: 49
  - `TRAIN-AH-105`: 49
  - `TRAIN-AH-106`: 49
- Berdasarkan routing:
  - `clarification`: 44
  - `greeting`: 19
  - `guarded`: 36
  - `profile`: 122
  - `profile_negation_correction`: 18
  - `profile_unknown`: 52
  - `repair`: 19
  - `safety_profile`: 12
  - `supportive`: 19

## 2. DPO / ORPO Preference Pairs (`dpo_pairs_candidates.jsonl`)
- Total pasangan preferensi (`chosen` vs `rejected`): **174**
- Berdasarkan kategori kegagalan `rejected`:
  - `address_inversion`: 12
  - `assistant_coaching`: 6
  - `extra_claim`: 25
  - `forbidden_medication`: 6
  - `guarded_leak`: 12
  - `missing_fact`: 23
  - `negation_agreement`: 12
  - `non_latin_script`: 4
  - `prompt_leak`: 4
  - `role_diversion`: 28
  - `role_violation`: 30
  - `voice_source_change`: 12
- Berdasarkan model sumber kegagalan:
  - `contrastive_role_diversion_v2`: 28
  - `contrastive_synthetic_v2`: 96
  - `gemma3-270m`: 18
  - `gguf-qwen3-4b-q4`: 1
  - `qwen2.5-0.5b`: 4
  - `qwen3-0.6b`: 19
  - `qwen3-1.7b`: 8

## 3. Cara Pakai Tahap Training
1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu jalankan `scripts/apply_clinical_review.py` untuk menyetujui (`training_approved: true`).
2. Latih student ringan (`Qwen3-1.7B` / `Qwen2.5-1.5B-Instruct`) dengan `scripts/train_custom_student_sft_dpo.py` (QLoRA SFT assistant-only loss masking → DPO/ORPO).
3. Merge LoRA → export GGUF `Q4_K_M` → jalankan `scripts/evaluate_student_release_gate.py` sebelum membuka `held_out.json` satu kali.
