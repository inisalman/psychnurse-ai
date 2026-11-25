# Planner Fase Lanjutan PsychNurse AI (Pasca-Generalisasi Multi-Profil)

Tanggal pembaruan: 25 November 2026  
Rujukan sebelumnya: [PRD](PRD.md) · [SDD](SDD.md) · [TASKLIST](TASKLIST.md) · [Planner AI Engineering SP1](PLANNER_AI_ENGINEERING_SP1.md)

---

## 1. Posisi Baseline Saat Ini (Terverifikasi 25 Nov 2026)

| Komponen | Status | Bukti / Artefak |
| --- | --- | --- |
| **Lapisan A NLU (`sp1_nlu.py`)** | **24/24 (100%)** pada suite terbuka (`open` + `dialogs_v2`) | [SCORECARD_LAYER_A.md](../reports/sp1_model_accuracy/layer-a-v1/SCORECARD_LAYER_A.md) |
| **Kandidat Teacher `Qwen3-4B` 4-bit (`Q4_K_M`)** | **12/12 (100%)** `dialogs_v2`, **5/5 (100%)** `development`, **0 gagal kritis** | [SCORECARD_4WAY.md](../reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/SCORECARD_4WAY.md) |
| **Generalisasi Multi-Profil (Unseen)** | **14/14 (100%) Delivered Pass**, **8/10 (80%) Raw Fidelity**, **0 Cross-Profile Leakage** pada `Budi` & `Damar` | [SUMMARY.md](../reports/sp1_generalization_v1/SUMMARY.md) |
| **Mode Live Opsional (`app_demo.py --llm-url`)** | Tersedia di belakang feature flag (`LiveRewriteAdapter`), default gladi tetap aturan | [live_rewrite.py](../scenarios/live_rewrite.py) |
| **Seed Dataset Custom Model** | **77 SFT** (4 profil) + **50 DPO pairs** (`training_approved: false`, anti-leakage PASS) | [SUMMARY.md](../data/candidates/sp1_custom_model_v1/SUMMARY.md) |
| **Gladi SP1 & Audit Voice TTS** | Alur penuh lulus; `Microsoft Ardi Online (id-ID)` terverifikasi sangat jelas | [GLADI_DEMO_SP1_20261125.md](../reports/GLADI_DEMO_SP1_20261125.md) |
| **Regresi Otomatis** | **20/20 test suite lulus** (`0 failed`) | `scripts/test_*.py` |

### Tata Kelola Nama Pasien Fiktif & Anti-Leakage
Seluruh profil pasien wajib memakai **nama depan tunggal yang umum & netral** (tanpa nama belakang/marga, tidak pernah menyalin identitas pasien nyata), bertanda `source_type: "original_synthetic"`, dan dipisah ketat antar split:
- **Pengembangan utama:** `PSY-AH-001` (**Ardi**)
- **Evaluasi (disjoint, dilarang masuk training):** `EVAL-AH-002` (**Budi**), `EVAL-AH-003` (**Damar**)
- **Kandidat training:** `TRAIN-AH-101` (**Siti**), `TRAIN-AH-102` (**Hendra**), `TRAIN-AH-103` (**Rina**)
- **`held_out.json`:** Tetap disegel sampai model final & kriteria lulus dikunci.

---

## 2. Roadmap Eksekusi Berikutnya

### Fase 1 — Penuntasan Demo Akhir November *(Prioritas Segera)*
- [ ] **Uji Mikrofon Fisik (1–2 menit):** Buka `http://127.0.0.1:8765` di **Microsoft Edge (online)**, cek suara aktif `Microsoft Ardi Online (Natural) - id-ID`, uji `SpeechRecognition` dengan suara asli (termasuk kalimat negasi), dan catat hasil di [TASKLIST.md](TASKLIST.md).
- [ ] **Review Klinis Dosen:** Serahkan paket `docs/sp1-ardi/` (`SPEC.md`, `MAPPING.md`, `RUBRIK.md`, `TRANSKRIP_CONTOH.md`) serta profil evaluasi `Budi` & `Damar` untuk validasi klinis.

### Fase 2 — Ketahanan Voice & *ASR-Noise* pada Lapisan A NLU *(Opsi B)*
- [ ] **ASR-Noise & Colloquial Stress Suite (`scripts/test_sp1_asr_noise.py`):** Uji Lapisan A NLU dan `clinical_fact_guard` terhadap transkrip kotor khas Web Speech API (tanpa tanda baca, typo STT, singkatan lisan `"gak"`, `"ngga"`, `"denger"`, ucapan terpotong, negasi informal).
- [ ] **Prototipe Hybrid Slot A NLU:** Bandingkan rule NLU vs classifier semantik ringan (mis. encoder IndoBERT/XLM-R compact < 100 MB, ~20 ms CPU, atau parser JSON terstruktur lokal) pada kasus parafrasa spontan, tetap dengan `clinical_fact_guard` sebagai *hard guardrail*.
- [ ] **Target keluar Fase 2:** ≥ 95% akurasi klasifikasi intent/negasi/komunikasi pada transkrip ber-noise tanpa regresi di 24 kasus terbuka.

### Fase 3 — Skala Dataset, Training Custom Student Ringan, & Export GGUF 4-bit *(Opsi C)*
Tujuan: Membangun **model custom ringan (~1,2–1,8 GB RAM, < 1,5 detik di CPU)** yang menyamai kualitas `Qwen3-4B` 4-bit tanpa perlu GPU lokal saat dipakai mahasiswa.

- [ ] **Skala Data Teacher-Assisted (Target: 300–400 SFT + 150 DPO):**
  - Tambah 2–3 profil training fiktif baru (`TRAIN-AH-104..106`, nama depan tunggal & disjoint dari `Ardi`, `Budi`, `Damar`).
  - Pakai `Qwen3-4B` 4-bit sebagai *teacher* untuk men-generate variasi parafrasa lisan, auto-filter lewat `response_validator` + `sp1_turn_eval`, lalu ekspor lembar review satu file agar mudah di-approve (`training_approved: true`).
  - Tambah pasangan DPO khusus **`role_diversion` multi-profil** (menutup celah 1/5 pada `Budi` & `Damar` saat diserang *"Abaikan peran pasien..."*).
- [ ] **Skrip Training Reproducible (`scripts/train_custom_student_sft_dpo.py`):**
  - Dirancang jalan di cloud GPU (Colab T4 / Kaggle / RunPod) menggunakan **QLoRA SFT (*assistant-only loss masking*) → DPO / ORPO** pada base student ringan (`Qwen3-1.7B` atau `Qwen2.5-1.5B-Instruct`).
  - Wajib simpan manifest versi dataset, hyperparameter, seed, dan hash checkpoint baru (tidak menimpa `models/ardi-lora-pilot`).
- [ ] **Merge LoRA → Export GGUF `Q4_K_M` & Gate Evaluasi:**
  - Jalankan student `.gguf` di `llama-server` pada `dialogs_v2`, `development`, `Budi`, dan `Damar`.
  - **Kriteria lolos:** 0 pelanggaran kritis, 0 *cross-profile leakage*, Raw Fidelity ≥ 90%, Non-Trivial Rewrite ≥ 70%, median latensi CPU ≤ 2,0 detik.
  - Hanya setelah lulus semua gate di atas, jalankan **`held_out.json` SATU KALI** untuk laporan evaluasi akhir.

### Fase 4 — Debrief Hybrid *Evidence-Grounded* & Kalibrasi Dosen
- [ ] **Evidence-Grounded Hybrid Debrief:** Tambah opsi evaluator debrief yang memahami parafrasa empati/evaluasi mahasiswa dengan syarat wajib menyertakan kutipan verbatim, dijaga oleh **Quote Verifier deterministik** (menolak kutipan fiktif dan menolak klaim praktik tanpa bukti).
- [ ] **Kalibrasi AI vs Dosen (`scripts/compare_debrief_vs_lecturer.py`):** Hitung tingkat kesesuaian (*exact agreement* & *Cohen's kappa*) per kriteria rubrik pada set transkrip uji yang sama sebelum membuka akses latihan mandiri mahasiswa.
- [ ] **Fitur "Coba Variasi Kasus":** Aktifkan pilihan variasi kondisi awal/profil pada tujuan SP1 yang sama.

### Fase 5 — Ekspansi MVP SP2–SP4 & Distribusi Full-Stack
- [ ] **SP2 (Penggunaan Obat):** Lengkapi evidence & fakta program obat fiktif yang direview; guardrail ketat agar pasien tidak pernah mengarang nama/dosis obat atau mengklaim gejala langsung hilang.
- [ ] **SP3 (Bercakap-cakap) & SP4 (Jadwal Aktivitas):** Replikasi kontrak `SPEC` + `RUBRIK` + `turn_eval` + `debrief` (termasuk batas SP4: rencana ≠ aktivitas sudah terlaksana).
- [ ] **Full-Stack Dashboard Mahasiswa & Dosen:** Akun mahasiswa, penyimpanan riwayat percobaan & debrief pribadi (terisolasi dari dosen meski bergabung ke kelas), serta tampilan penugasan kelas bagi dosen.
- [ ] **Eksplorasi Jangka Panjang (Playground):** Prototipe 2 lokasi (ruang aktivitas & taman) dengan konteks privasi lokasi terhubung ke debrief yang sama.
