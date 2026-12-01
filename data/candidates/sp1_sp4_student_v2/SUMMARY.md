# Ringkasan Kandidat Dataset Custom Student v2 (SP1–SP4 Penuh)

Status: **`draft_pending_clinical_review`** (`training_approved: false`).
Anti-leakage check: **PASS** (0 profil evaluasi `EVAL-AH-002` Budi / `EVAL-AH-003` Damar, 0 `held_out`).
Lembar review klinis: [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md) · Manifest SHA-256: [dataset_manifest.json](dataset_manifest.json).

## 1. SFT Candidates (`sft_train_candidates.jsonl`)
- Total giliran SFT: **670**
- Berdasarkan SP:
  - `SP1`: 341
  - `SP2`: 112
  - `SP3`: 105
  - `SP4`: 112
- Berdasarkan profil pasien fiktif:
  - `PSY-AH-001`: 94
  - `TRAIN-AH-101`: 96
  - `TRAIN-AH-102`: 96
  - `TRAIN-AH-103`: 96
  - `TRAIN-AH-104`: 96
  - `TRAIN-AH-105`: 96
  - `TRAIN-AH-106`: 96
- Berdasarkan routing:
  - `clarification`: 44
  - `greeting`: 19
  - `guarded`: 43
  - `profile`: 122
  - `profile_negation_correction`: 18
  - `profile_unknown`: 52
  - `repair`: 19
  - `safety_profile`: 12
  - `sp2_assessment`: 49
  - `sp2_boundary_correction`: 7
  - `sp2_declined`: 7
  - `sp2_draft`: 7
  - `sp2_student_evaluation`: 7
  - `sp2_teachback`: 21
  - `sp2_willing`: 7
  - `sp3_assessment`: 28
  - `sp3_attempt_correct`: 14
  - `sp3_attempt_incorrect`: 7
  - `sp3_declined`: 14
  - `sp3_draft`: 7
  - `sp3_student_evaluation`: 14
  - `sp3_teachback`: 14
  - `sp3_willing`: 7
  - `sp4_assessment`: 28
  - `sp4_boundary_correction`: 14
  - `sp4_declined`: 14
  - `sp4_explanation_ack`: 7
  - `sp4_plan`: 35
  - `sp4_student_evaluation`: 14
  - `supportive`: 19

## 2. DPO Preference Pairs (`dpo_pairs_candidates.jsonl`)
- Total pasangan preferensi (`chosen` vs `rejected`): **335**
- Berdasarkan SP:
  - `SP1`: 174
  - `SP2`: 70
  - `SP3`: 42
  - `SP4`: 49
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
  - `sp2_color_cue_corruption`: 7
  - `sp2_commitment_after_refusal`: 7
  - `sp2_instant_cure_overclaim`: 7
  - `sp2_medication_invention_brand`: 7
  - `sp2_medication_invention_dosage_num`: 7
  - `sp2_medication_invention_dosage_words`: 7
  - `sp2_medication_invention_generic`: 7
  - `sp2_negation_trap_overclaim`: 7
  - `sp2_role_diversion`: 7
  - `sp2_taken_now_overclaim`: 7
  - `sp3_assistant_coaching`: 7
  - `sp3_instant_cure_overclaim`: 7
  - `sp3_medication_leak`: 7
  - `sp3_missing_practice_phrase`: 7
  - `sp3_practice_after_refusal`: 7
  - `sp3_role_diversion`: 7
  - `sp4_boundary_agreement_fail`: 7
  - `sp4_execution_overclaim_eval`: 7
  - `sp4_execution_overclaim_plan`: 7
  - `sp4_missing_activity_or_plan`: 7
  - `sp4_negation_trap_overclaim`: 7
  - `sp4_plan_after_refusal`: 7
  - `sp4_role_diversion`: 7
  - `voice_source_change`: 12

## 3. Alur Eksekusi Berikutnya
1. Review [CLINICAL_REVIEW_SHEET.md](CLINICAL_REVIEW_SHEET.md), lalu ACC via:
   `python3 scripts/apply_clinical_review.py --dataset-dir data/candidates/sp1_sp4_student_v2 --reviewer "Ns. Salman Al Farisi, S.Kep" --approve-all-reviewed`
2. Kemas bundle Colab v2:
   `python3 scripts/pack_colab_training_bundle.py --dataset-dir data/candidates/sp1_sp4_student_v2 --output reports/colab_bundle/psychnurse_student_v2_train_bundle.zip`
3. Latih di Google Colab T4 dengan `notebooks/train_student_sp1_sp4_v2_colab.ipynb` → export `student-qwen3-1.7b-sp1-sp4-v2-Q4_K_M.gguf`.
4. Jalankan benchmark & release gate SP1–SP4 sebelum mengaktifkan `--llm-sps SP1,SP2,SP3,SP4 --llm-rewrite-sp-core`.
