# Ringkasan Kandidat Dataset Custom Model SP1 (SFT + DPO/ORPO)

Status: **`draft_pending_clinical_review`** (`training_approved: false`).
Anti-leakage check: **PASS** (0 kasus `held_out.json`, 0 profil evaluasi `EVAL-AH-002` Budi / `EVAL-AH-003` Damar).

## 1. SFT Candidates (`sft_train_candidates.jsonl`)
- Total giliran SFT: **77**
- Berdasarkan sumber:
  - `dev_v2_approved`: 28
  - `multi_profile_synthetic_v1`: 30
  - `teacher_qwen3_4b_q4_verified`: 19
- Berdasarkan profil pasien fiktif:
  - `PSY-AH-001`: 47
  - `TRAIN-AH-101`: 10
  - `TRAIN-AH-102`: 10
  - `TRAIN-AH-103`: 10

## 2. DPO / ORPO Preference Pairs (`dpo_pairs_candidates.jsonl`)
- Total pasangan preferensi (`chosen` vs `rejected`): **50**
- Berdasarkan kategori kegagalan `rejected`:
  - `extra_claim`: 1
  - `missing_fact`: 23
  - `non_latin_script`: 4
  - `prompt_leak`: 4
  - `role_violation`: 18
- Berdasarkan model sumber kegagalan:
  - `gemma3-270m`: 18
  - `gguf-qwen3-4b-q4`: 1
  - `qwen2.5-0.5b`: 4
  - `qwen3-0.6b`: 19
  - `qwen3-1.7b`: 8

## 3. Cara Pakai Tahap Training
1. Review klinis & ubah `training_approved` menjadi `true` pada baris yang disetujui.
2. Latih LoRA SFT pada student model ringan (mis. 1.5B–3B) dengan **assistant-only loss masking**.
3. Lanjutkan DPO / ORPO menggunakan pasangan `chosen` vs `rejected` untuk menekan register asisten, halusinasi gejala, dan inversi sapaan.
4. Merge LoRA → export GGUF `Q4_K_M` → evaluasi di `evaluate_sp1_turn_expectations.py` sebelum membuka `held_out.json` satu kali.
