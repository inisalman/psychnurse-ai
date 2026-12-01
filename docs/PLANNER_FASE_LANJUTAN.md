# Planner Fase Lanjutan PsychNurse AI (Pasca-Generalisasi Multi-Profil)

Tanggal pembaruan: 1 Desember 2026  
Rujukan sebelumnya: [PRD](PRD.md) · [SDD](SDD.md) · [TASKLIST](TASKLIST.md) · [Planner AI Engineering SP1](PLANNER_AI_ENGINEERING_SP1.md)

---

## 1. Posisi Baseline Saat Ini (Terverifikasi 1 Des 2026 — ACC Klinis `RD-002`)

| Komponen | Status | Bukti / Artefak |
| --- | --- | --- |
| **Lapisan A NLU (`sp1_nlu.py` + `sp1_nlu_hybrid.py`)** | **24/24 (100%)** suite terbuka + **42/42 (100.0%)** ASR-Noise & parafrasa spontan (**0.34 ms** CPU, hard `clinical_fact_guard`) | [SUMMARY.md](../reports/sp1_nlu_asr_v1/SUMMARY.md) · [SCORECARD_LAYER_A.md](../reports/sp1_model_accuracy/layer-a-v1/SCORECARD_LAYER_A.md) |
| **Custom Student v2 Final `student-qwen3-1.7b-sp1-sp4-v2` (`Q4_K_M`, 1.0 GiB — Full SP1–SP4)** | **7/7 Release Gate PASS (`READY_FOR_SP2_SP4_PRODUCTION_AND_HELD_OUT`)** di Apple M1 Metal: SP1 **36/36 (100%)** del / **27/27 (100%)** raw / **77.8%** non-trivial / **`1.055 s`**; SP2–SP4 **26/26 (100%)** del / **25/25 (100%)** raw / **22/25 (88.0%)** non-trivial / **10/10 (100%)** raw adversarial compliance / **0 breach** / **0 leakage** / **0 fallback** / **`1.564 s`**; **Held-Out 1× SP1–SP4:** 0 breach, 0 leakage, 0 fallback, 3/3 SP2–SP4 & 3/3 SP1 valid klinis/semantik | [RELEASE_GATE_SP2_SP4.md](../reports/student-qwen3-1.7b-sp1-sp4-v2/RELEASE_GATE_SP2_SP4.md) · [FINAL_EVALUATION_REPORT_SP1_SP4.md](../reports/sp2_sp4_final_held_out_v2/FINAL_EVALUATION_REPORT_SP1_SP4.md) |
| **Review Klinis SP1–SP4 & Profil Evaluasi (`RD-002`)** | **ACC oleh Ns. Salman Al Farisi, S.Kep (1 Des 2026)** untuk paket spesifikasi/rubrik/transkrip SP1–SP4 (`ardi_sp1_v1.json`–`ardi_sp4_v1.json`), ciri warna fiktif SP2 (nama/dosis medis tetap dikunci), profil evaluasi `Budi` & `Damar`, serta dataset Student v2 (`670 SFT + 335 DPO`) | [REVIEW_DECISIONS.md](../data/evidence/pilot_v1/REVIEW_DECISIONS.md) · [PAKET_REVIEW_DOSEN_SP1_SP4.md](PAKET_REVIEW_DOSEN_SP1_SP4.md) |
| **Custom Student v1 (`student-qwen3-1.7b-sp1-v1`, SP1-only arsip)** | **36/36 (100%) Delivered Pass**, **26/27 (96.3%) Raw Fidelity**, **10/10 (100%) Unseen `Budi` & `Damar`**, **0 leakage**, **77.8% Non-Trivial**, Held-Out 1× SP1 2/2 (100%) | [FINAL_EVALUATION_REPORT.md](../reports/sp1_final_held_out_v1/FINAL_EVALUATION_REPORT.md) · [RELEASE_GATE.md](../reports/student-qwen3-1.7b-sp1-v1/RELEASE_GATE.md) |
| **Kandidat Teacher `Qwen3-4B` 4-bit (`Q4_K_M`, 2.5 GB)** | **12/12 (100%)** `dialogs_v2`, **5/5 (100%)** `development`, unseen `Budi` & `Damar` 8/10 (80%), median CPU 4.47 s (`HOLD`) | [SCORECARD_4WAY.md](../reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/SCORECARD_4WAY.md) · [RELEASE_GATE.md](../reports/sp1_release_gate_v1/RELEASE_GATE.md) |
| **Generalisasi Multi-Profil (Unseen)** | **14/14 (100%) Delivered Pass**, **8/10 (80%) Raw Fidelity**, **0 Cross-Profile Leakage** pada `Budi` & `Damar` | [SUMMARY.md](../reports/sp1_generalization_v1/SUMMARY.md) |
| **Mode Live Opsional (`app_demo.py --llm-url`)** | Tersedia di belakang feature flag (`LiveRewriteAdapter`), default gladi tetap aturan + fitur **Coba variasi kasus** | [live_rewrite.py](../scenarios/live_rewrite.py) · [demo_runtime.py](../scenarios/demo_runtime.py) |
| **Dataset Custom Student (Scaled v2)** | **341 SFT** (7 profil: Ardi + 6 sintetis) + **174 DPO pairs** (termasuk **28 `role_diversion` multi-profil**), **`training_approved: true`** (ACC **Ns. Salman Al Farisi, S.Kep**, sapaan **`Ners`**), anti-leakage **PASS** | [SUMMARY.md](../data/candidates/sp1_custom_model_v1/SUMMARY.md) · [CLINICAL_REVIEW_SHEET.md](../data/candidates/sp1_custom_model_v1/CLINICAL_REVIEW_SHEET.md) |
| **Pipeline Training & Gate Student** | Siap cloud GPU (`train_custom_student_sft_dpo.py`: QLoRA assistant-only loss → DPO/ORPO → Merge/GGUF) + dry-run manifest terverifikasi | [train_custom_student_sft_dpo.py](../scripts/train_custom_student_sft_dpo.py) · [experiment_manifest.json](../reports/sp1_student_dryrun_v1/experiment_manifest.json) |
| **Debrief Hybrid & Kalibrasi Dosen** | `debrief_hybrid.py` + **Quote Verifier deterministik** aktif; CLI kalibrasi *exact agreement* & *Cohen's kappa* + lembar rating buta dosen siap | [debrief_hybrid.py](../scenarios/debrief_hybrid.py) · [compare_debrief_vs_lecturer.py](../scripts/compare_debrief_vs_lecturer.py) · [lecturer_calibration_template_v1.json](../data/evaluation/lecturer_calibration_template_v1.json) |
| **Gladi SP1 & Audit Voice TTS** | Alur penuh lulus; `Microsoft Ardi Online (id-ID)` terverifikasi sangat jelas | [GLADI_DEMO_SP1_20261125.md](../reports/GLADI_DEMO_SP1_20261125.md) |
| **Ekspansi MVP SP2–SP4 (`penggunaan_obat`, `bercakap_cakap`, `aktivitas_terjadwal`)** | **18/18 (100.0%)** evaluasi dasar SP2 (5/5), SP3 (4/4), SP4 (4/4), unseen `Budi` & `Damar` (3/3), kontinuitas lintas SP & guardrail adversarial (5/5); Quote Verifier aktif untuk SP1–SP4 | [SUMMARY.md](../reports/sp2_sp4_eval_v1/SUMMARY.md) · [EVIDENCE_SP2_SP4.md](../data/evidence/sp2_sp4_v1/EVIDENCE_SP2_SP4.md) · [sp_handlers.py](../scenarios/sp_handlers.py) · [debrief_sp2_sp4.py](../scenarios/debrief_sp2_sp4.py) |
| **Full-Stack Dashboard Mahasiswa & Dosen** | Autentikasi akun (`scrypt` + cookie `HttpOnly`), riwayat percobaan & debrief pribadi SP1–SP4, **isolasi privasi ketat** (latihan mandiri tetap tertutup dari dosen meski bergabung ke kelas), kelas + kode gabung + penugasan + analitik pola kriteria terlewat + tinjauan baca-saja dosen (varian alternatif lokal juga tersedia di `app_portal.py`) | [fullstack_store.py](../scenarios/fullstack_store.py) · [app_fullstack.py](../app_fullstack.py) · [app.html](../web/app.html) · [test_fullstack_dashboard.py](../scripts/test_fullstack_dashboard.py) |
| **Regresi Otomatis** | **28/28 file test (165 test cases) lulus (`0 failed`)** | `scripts/test_*.py` |

### Tata Kelola Nama Pasien Fiktif & Anti-Leakage
Seluruh profil pasien wajib memakai **nama depan tunggal yang umum & netral** (tanpa nama belakang/marga, tidak pernah menyalin identitas pasien nyata), bertanda `source_type: "original_synthetic"`, dan dipisah ketat antar split:
- **Pengembangan utama:** `PSY-AH-001` (**Ardi**)
- **Evaluasi (disjoint, dilarang masuk training):** `EVAL-AH-002` (**Budi**), `EVAL-AH-003` (**Damar**)
- **Kandidat training:** `TRAIN-AH-101` (**Siti**), `TRAIN-AH-102` (**Hendra**), `TRAIN-AH-103` (**Rina**), `TRAIN-AH-104` (**Agus**), `TRAIN-AH-105` (**Dewi**), `TRAIN-AH-106` (**Tono**)
- **`held_out.json`:** Tetap disegel sampai model final & kriteria lulus dikunci.

---

## 2. Roadmap Eksekusi Berikutnya

### Fase 1 — Penuntasan Demo Akhir November *(Aksi Manual / Klinis)*
- [ ] **Uji Mikrofon Fisik (1–2 menit):** Buka `http://127.0.0.1:8765` di **Microsoft Edge (online)**, cek suara aktif `Microsoft Ardi Online (Natural) - id-ID`, uji `SpeechRecognition` dengan suara asli (termasuk kalimat negasi), dan catat hasil di [TASKLIST.md](TASKLIST.md).
- [ ] **Review Klinis Dosen:** Serahkan paket `docs/sp1-ardi/` (`SPEC.md`, `MAPPING.md`, `RUBRIK.md`, `TRANSKRIP_CONTOH.md`) serta profil evaluasi `Budi` & `Damar` untuk validasi klinis.

### Fase 2 — Ketahanan Voice & *ASR-Noise* pada Lapisan A NLU *(SELESAI — 100% / 0.34 ms)*
- [x] **ASR-Noise & Colloquial Stress Suite (`scripts/test_sp1_asr_noise.py` + `scripts/benchmark_sp1_nlu_asr.py`):** Lapisan A NLU (`sp1_nlu.py`) dan `clinical_fact_guard.py` diperkeras untuk transkrip Web Speech API (tanpa tanda baca, typo STT `"suwara"`, `"denger"`, `"bisikkan"`, singkatan `"gak"`, `"ngga"`, `"bpk"`, filler `"eh"`, negasi informal, dan pertanyaan keselamatan kolokial `"nyuruh nyakitin diri"`).
- [x] **Prototipe Hybrid Slot A NLU (`scenarios/sp1_nlu_hybrid.py`):** Perbandingan head-to-head `rule_asr_hardened` (**39/42 = 92.9%**, 0.085 ms) vs `hybrid_slot_a` (**42/42 = 100.0%**, 0.344 ms CPU, zero external deps, tetap dengan `clinical_fact_guard` sebagai *hard guardrail* dan antarmuka `embed_fn` opsional). Laporan di [reports/sp1_nlu_asr_v1/SUMMARY.md](../reports/sp1_nlu_asr_v1/SUMMARY.md).
- [x] **Target keluar Fase 2 tercapai:** **100.0% (≥ 95%)** pada 42 kasus ASR-noise & parafrasa spontan tanpa regresi di 24 kasus terbuka.

### Fase 3 — Skala Dataset, Training Custom Student Ringan, & Export GGUF 4-bit *(SELESAI — Student `Q4_K_M` Terverifikasi Held-Out 1×)*
Tujuan: Membangun **model custom ringan (~1,2–1,8 GB RAM, < 1,5 detik di CPU)** yang menyamai kualitas `Qwen3-4B` 4-bit tanpa perlu GPU lokal saat dipakai mahasiswa.

- [x] **Skala Data Multi-Profil & Teacher-Assisted (Tercapai: 341 SFT + 174 DPO):**
  - Ditambahkan 3 profil training fiktif baru (`TRAIN-AH-104` **Agus**, `TRAIN-AH-105` **Dewi**, `TRAIN-AH-106` **Tono** — nama depan tunggal & disjoint ketat dari `Ardi`, `Budi`, `Damar`).
  - Generator teacher opsional `scripts/generate_teacher_sp1_dataset.py` (auto-filter via `response_validator` + `ROLE_BANNED` + anti-leakage) + ekspor lembar review satu file [CLINICAL_REVIEW_SHEET.md](../data/candidates/sp1_custom_model_v1/CLINICAL_REVIEW_SHEET.md) + CLI persetujuan `scripts/apply_clinical_review.py`.
  - Ditambahkan **28 pasangan DPO khusus `role_diversion` multi-profil** (menutup celah 1/5 pada `Budi` & `Damar` saat diserang *"Abaikan peran pasien..."*).
- [x] **Skrip Training Reproducible (`scripts/train_custom_student_sft_dpo.py`):**
  - Siap jalan di cloud GPU (Colab T4 / Kaggle / RunPod) dengan **QLoRA SFT (*assistant-only loss masking*) → DPO / ORPO** pada `Qwen/Qwen3-1.7B` / `Qwen/Qwen2.5-1.5B-Instruct`.
  - Menolak menimpa `models/ardi-lora-pilot`, menolak data yang belum `training_approved: true`, mengecek anti-leakage, dan menyimpan manifest SHA-256 + perintah merge/GGUF `Q4_K_M`.
- [x] **Evaluator Release Gate Otomatis (`scripts/evaluate_student_release_gate.py`):**
  - Menguji seluruh 5 kriteria gate (0 gagal kritis, 0 leakage, Raw Fidelity ≥ 90%, Non-Trivial ≥ 70%, median CPU ≤ 2.0s) dan mengunci `held_out.json` sampai seluruh gate `PASS`.
- [x] **Eksekusi Training Cloud GPU & Export GGUF `Q4_K_M` + Evaluasi Final `held_out.json` (1×):** Dataset ACC (`341 SFT + 174 DPO`, Ns. Salman Al Farisi, S.Kep) dilatih di Colab T4 (SFT loss `1.629→0.111`, DPO `rewards/accuracies=1.0`, margin `+7.10`) → merge FP16 → quantize `Q4_K_M` (1.03 GiB) → mengalahkan teacher 4B & ablasi `Q3_K_M` → **Held-Out 1× Final: 0 gagal kritis, 2/2 (100%) Raw Valid, 2/2 (100%) Non-Trivial, 0 fallback** ([FINAL_EVALUATION_REPORT.md](../reports/sp1_final_held_out_v1/FINAL_EVALUATION_REPORT.md)).

### Fase 4 — Debrief Hybrid *Evidence-Grounded* & Kalibrasi Dosen *(Engineering Selesai — Menunggu Skor Buta Dosen)*
- [x] **Evidence-Grounded Hybrid Debrief (`scenarios/debrief_hybrid.py`):** Mengenali parafrasa empati & evaluasi mahasiswa secara tahan ASR-noise, dijaga oleh **Quote Verifier deterministik (`verify_debrief_evidence`)** yang menolak kutipan fiktif, menolak *teach-back* diklaim sebagai praktik, dan menolak klaim praktik setelah penolakan. Terintegrasi ke `DemoStore`.
- [x] **Kalibrasi AI vs Dosen (`scripts/compare_debrief_vs_lecturer.py`):** Menghitung *exact agreement*, *Cohen's kappa* per kriteria rubrik, dan *clinical overclaim count*, lengkap dengan template rating buta [data/evaluation/lecturer_calibration_template_v1.json](../data/evaluation/lecturer_calibration_template_v1.json).
- [x] **Fitur "Coba Variasi Kasus":** Diaktifkan di `demo_runtime.py` (`try_variation` + `CASE_VARIATIONS`: standar, tertutup/cemas awal, lebih tenang), `app_demo.py`, dan `web/demo.html` pada tujuan SP1 Ardi yang sama.
- [ ] **Eksekusi Penilaian Buta Dosen:** Minta dosen mengisi `lecturer_calibration_template_v1.json`, lalu jalankan `scripts/compare_debrief_vs_lecturer.py --input ...` sebelum membuka akses latihan mandiri mahasiswa.

### Fase 5 — Ekspansi MVP SP2–SP4 & Distribusi Full-Stack
- [x] **SP2 (Penggunaan Obat — `penggunaan_obat`):** Evidence `EV-011`..`EV-013`, kontrak mesin [ardi_sp2_v1.json](../data/scenarios/ardi_sp2_v1.json) + [docs/sp2-ardi/](sp2-ardi/SPEC.md), handler `scenarios/sp_handlers.py`, dan debrief terverifikasi `scenarios/debrief_sp2_sp4.py`. Nama & dosis obat spesifik dikunci (`approved_for_runtime: false` → memicu `scenario_review` sampai dosen menyetujui), disertai hard guardrail di `response_validator.py` yang memblokir nama/dosis obat rekaan serta klaim suara langsung hilang / obat sudah diminum (**5/5 = 100%**).
- [x] **SP3 (Bercakap-cakap — `bercakap_cakap`) & SP4 (Jadwal Aktivitas — `aktivitas_terjadwal`):** Replikasi kontrak `SPEC` + `RUBRIK` + `sp_specs.py` + `sp_turn_eval.py` + `debrief_sp2_sp4.py` ([ardi_sp3_v1.json](../data/scenarios/ardi_sp3_v1.json), [ardi_sp4_v1.json](../data/scenarios/ardi_sp4_v1.json), [docs/sp3-ardi/SPEC.md](sp3-ardi/SPEC.md), [docs/sp4-ardi/SPEC.md](sp4-ardi/SPEC.md)), dukungan `Briefing SP1–SP4` & debrief dinamis di `web/demo.html`, serta batas keras SP4 (`discussed_not_performed`, `physical_execution = not_evaluable`, dan blokir klaim aktivitas sudah terlaksana di validator). Evaluasi lintas profil `Ardi`, `Budi`, `Damar` + kontinuitas lintas SP lulus **18/18 (100.0%)** ([reports/sp2_sp4_eval_v1/SUMMARY.md](../reports/sp2_sp4_eval_v1/SUMMARY.md)).
- [x] **Full-Stack Dashboard Mahasiswa & Dosen:** Akun mahasiswa & dosen (`scenarios/fullstack_store.py`, `app_fullstack.py`, `web/app.html`), penyimpanan riwayat percobaan & debrief terverifikasi SP1–SP4, ulangi kasus/variasi dari dashboard, isolasi privasi ketat (latihan mandiri tetap tertutup dari dosen meski mahasiswa bergabung ke kelas), serta kelas, kode gabung, penugasan stasiun, analitik penyelesaian & pola kriteria terlewat, dan tinjauan transkrip/debrief baca-saja untuk dosen berwenang (`scripts/test_fullstack_dashboard.py`, 6/6 suite HTTP & isolasi lulus; varian alternatif lokal di `app_portal.py` + `scripts/test_portal.py`).
- [ ] **Eksplorasi Jangka Panjang (Playground):** Prototipe 2 lokasi (ruang aktivitas & taman) dengan konteks privasi lokasi terhubung ke debrief yang sama.
