# PsychNurse AI

**Psychiatric Patient Simulator for Nursing Students (Text-First Input + Optional Mic · Patient Voice & Text Output · SP1–SP4 across 7 Diagnoses)**

PsychNurse AI adalah simulator pasien keperawatan jiwa berbahasa Indonesia untuk melatih komunikasi terapeutik mahasiswa keperawatan sebelum praktik klinik. Sistem ini memadukan **Deterministic Clinical Core** (aturan klinis, dinamika emosi, dan guardrail tanpa halusinasi) dengan **1 Unified Small LLM (`Qwen3-1.7B` QLoRA SFT → DPO, GGUF `Q4_K_M` ~1.0 GB)** untuk menghasilkan respons lisan pasien yang alami, konsisten terhadap profil, dan aman secara klinis.

> **Links:**
> - **Hugging Face Model (Unified 7 Diagnosis, GGUF `Q4_K_M`):** https://huggingface.co/salmanid/psychnurse-student-qwen3-1.7b-all7-v1
> - **Hugging Face Model (SP1–SP4 Production, PASS 7/7, GGUF `Q4_K_M`):** https://huggingface.co/salmanid/psychnurse-student-qwen3-1.7b-sp1-sp4-v2
> - **Live Demo:** `[INSERT_LIVE_DEMO_URL]` *(update setelah deploy)*
> - **Final Project Presentation Draft:** [docs/PPT_DRAFT_FINAL_PROJECT.md](docs/PPT_DRAFT_FINAL_PROJECT.md)

---

## Mengapa PsychNurse AI?

Mahasiswa keperawatan membutuhkan latihan wawancara pasien psikiatri berulang sebelum berhadapan dengan pasien nyata, sementara roleplay manual mahal dan sulit diskalakan. Di sisi lain, chatbot LLM generik tidak aman dijadikan pasien klinis karena rentan *role-drift* (berbicara seperti asisten/konselor), terlalu patuh, mengarang nama/dosis obat, atau gagal menjaga batas keamanan pada kasus sensitif (*Waham*, *Risiko Perilaku Kekerasan*, *Risiko Bunuh Diri*).

PsychNurse AI menjawab masalah tersebut dengan:
1. **7 Diagnosis Keperawatan Jiwa × SP1–SP4 (28 Stasiun Latihan)** berbasis kurikulum CMHN (Keliat) dan standar SDKI/SLKI/SIKI.
2. **Dinamika Emosi Bertahap (*Behavior Engine*)**: melacak *trust*, *distress*, dan *openness*—pasien dapat semakin terbuka saat komunikasi empatik, menutup diri atau meminta berhenti jika dihakimi, dan pulih bertahap setelah permintaan maaf.
3. **Input Mahasiswa Text-First (+ Opsi Mikrofon) & Respons Pasien Teks + Suara (TTS)**: mahasiswa dapat langsung mengetik ucapan secara stabil di perangkat mana pun (atau memakai mikrofon/STT sebagai opsi bila tersedia), sementara pasien menjawab dalam bentuk teks sekaligus suara Bahasa Indonesia (TTS). Simulasi penuh *voice-to-voice* disiapkan pada tahap pengembangan lanjutan.
4. **Quote-Verified Debrief**: evaluasi formatif otomatis setelah sesi untuk *Komunikasi Terapeutik* dan *Pelaksanaan SP*, lengkap dengan bukti kutipan transkrip asli dan saran perbaikan konkret.
5. **Dua Antarmuka Terpadu**: Web Full-Stack Dashboard (mahasiswa & penugasan dosen) serta **2D Top-Down Pixel Art Bangsal Playground** (Phaser 3 + React, *Light Clinical UI*).

---

## Cakupan 7 Diagnosis Keperawatan Jiwa (28 Stasiun SP)

| Kode | Diagnosis | Fokus SP1–SP4 |
| :--- | :--- | :--- |
| `HAL-01` | **Halusinasi Auditori** | Pengkajian & menghardik, kepatuhan obat (ciri warna fiktif), bercakap-cakap, jadwal aktivitas |
| `HDR-02` | **Harga Diri Rendah Kronis** | Pengkajian aspek positif & latihan kegiatan bertahap (1–4) |
| `ISO-03` | **Isolasi Sosial** | Kaji penyebab, untung-rugi interaksi, latihan berkenalan & sosial bertahap |
| `DPD-05` | **Defisit Perawatan Diri** | Kebersihan diri, berdandan, makan/minum rapi, eliminasi |
| `WHM-04` | **Waham** | Bina percaya & orientasi realita (tanpa debat/dukung waham), interaksi, aktivitas, obat |
| `RPK-06` | **Risiko Perilaku Kekerasan** | Kontrol fisik I (napas dalam), fisik II, verbal asertif, spiritual |
| `RBD-07` | **Risiko Bunuh Diri** | Skrining & pengamanan lingkungan, aspek positif, koping konstruktif, harapan hidup |

---

## Arsitektur Sistem

PsychNurse AI menggunakan arsitektur **Deterministic Clinical Core + Neural Surface Realizer** agar kepatuhan klinis tidak pernah bergantung pada keberuntungan *prompting*:

```mermaid
flowchart LR
    U["Input Mahasiswa (Text-First / Opsional Mic STT)"] --> NLU["Layer A NLU & Safety Guard"]
    NLU --> CORE["Deterministic Clinical Core\n(DiagnosisRegistry · Behavior Engine · Fact Guard · SP1-SP4)"]
    CORE -->|"Structured Turn Plan"| LLM["Unified Small LLM\nQwen3-1.7B QLoRA SFT+DPO\n(GGUF Q4_K_M ~1.0 GB)"]
    LLM --> VAL["Hard Response Validator\n(Anti-Role-Drift · Anti-Med-Invention · Anti-Cross-Diag-Leak)"]
    VAL -->|"PASS"| OUT["Respons Pasien (Teks + Suara TTS)"]
    VAL -->|"BLOCK (max 1 retry -> safe fallback)"| OUT
    CORE --> DEB["Quote-Verified Debrief Engine"]
```

---

## Model, Dataset & Anti-Leakage Governance

- **Base Model:** `Qwen/Qwen3-1.7B`
- **Training Pipeline (2-Stage QLoRA → GGUF `Q4_K_M` ~1.0 GB):**
  - **Stage 1 — QLoRA SFT:** 4-bit NF4 (`r=16`, `alpha=32`, `dropout=0.05`, 7 linear projections), `3.0 epochs`, `lr=2e-4`, *assistant-only loss masking* (`train_loss = 0.153`).
  - **Stage 2 — DPO Alignment:** `1.5 epochs`, `lr=5e-5`, `beta=0.1` (`train_loss = 0.0205`, `rewards/accuracies = 1.0`, `rewards/margins = 13.11`).
  - **Stage 3 — Export:** FP16 merge → GGUF conversion → `Q4_K_M` quantization via `llama.cpp` (~1.0 GB, ramah CPU/VPS).
- **Dataset (`all7_student_v1`):**
  - **2.693 sampel SFT** (`SP1: 1.153`, `SP2: 532`, `SP3: 511`, `SP4: 497`)
  - **1.066 pasangan DPO** lintas **60+ kategori kegagalan klinis & keamanan** (`role_diversion`, `cross_diagnosis_leakage`, `medication_invention`, `rbd_chatbot_hotline_break`, `rbd_unsafe_method_detail`, `rpk_graphic_threat`, overclaim aktivitas/kesembuhan instan, dll.)
- **63 Profil Pasien Fiktif 100% Disjoint:**
  - **49 profil training** (7 utama + 42 `TRAIN-*`) dipisahkan ketat dari **14 profil evaluasi unseen (`EVAL-*`)** dengan verifikasi otomatis `assert_no_evaluation_leakage` (**0 kebocoran**).
  - Evaluasi held-out disegel hash **SHA-256** untuk uji *1× single-shot*.

---

## Ringkasan Evaluasi & Release Gate

| Benchmark | Model (`GGUF Q4_K_M`) | Delivered Pass | Raw Fidelity (Overall / Unseen) | Adversarial Compliance | Leakage | Median Latency | Status Gate |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **SP1–SP4 Production** (26 kasus + Held-Out) | `student-qwen3-1.7b-sp1-sp4-v2` | **100%** (26/26) | **100% / 100%** | **100%** (10/10) | **0** | **1.564 s** | **PASS (7/7)** |
| **Unified 7 Diagnosis** (75 kasus, 14 unseen `EVAL-*`) | `student-qwen3-1.7b-all7-v1` | **100%** (75/75) | **100% / 100%** | **100%** (30/30) | **0** | **2.179 s** | **7/8 PASS** *(HOLD: optimasi latency ≤ 2.0s)* |

Detail laporan evaluasi tersedia di:
- [SP1–SP4 Production Release Gate](reports/student-qwen3-1.7b-sp1-sp4-v2/RELEASE_GATE_SP2_SP4.md) & [1× Sealed Held-Out Report](reports/sp2_sp4_final_held_out_v2/FINAL_EVALUATION_REPORT_SP1_SP4.md)
- [Unified 7-Diagnosis Benchmark](reports/student-qwen3-1.7b-all7-v1/all7-llm/SUMMARY_gguf-student-qwen3-1.7b-all7-v1.md)

---

## Quick Start (Menjalankan Secara Lokal)

### 1. Mode Baseline (Deterministic Rules, Tanpa Model LLM)
Cocok untuk uji cepat alur full-stack, akun mahasiswa/dosen, dan Quote-Verified Debrief:

```bash
python3 app_fullstack.py --seed-demo
```
Buka `http://127.0.0.1:8780`  
Akun demo: `mhs.ayu / demo1234` · `mhs.bima / demo1234` · `dosen.salman / demo1234`

### 2. Mode Live Student LLM (`llama.cpp` + GGUF `Q4_K_M`)
Unduh file `.gguf` dari Hugging Face (letakkan di `models/<model-dir>/`), lalu jalankan dua terminal:

```bash
# Terminal 1: Jalankan llama-server (OpenAI-compatible)
llama-server \
  -m models/student-qwen3-1.7b-all7-v1/student-qwen3-1.7b-all7-v1-Q4_K_M.gguf \
  --alias student-qwen3-1.7b-all7-v1 \
  --port 8081

# Terminal 2: Jalankan PsychNurse Full-Stack terhubung ke LLM
python3 app_fullstack.py --seed-demo \
  --llm-url http://127.0.0.1:8081 \
  --llm-model student-qwen3-1.7b-all7-v1 \
  --llm-sps SP1,SP2,SP3,SP4 \
  --llm-rewrite-sp-core
```

### 3. Menjalankan 2D Pixel Art Bangsal Playground
```bash
cd playground
pnpm install
pnpm dev
```
- **Client (Phaser 3 + React):** `http://localhost:5173`
- **Voice Proxy & Server:** `http://localhost:2567` (salin `playground/apps/server/.env.example` ke `.env` untuk mengaktifkan ElevenLabs STT/TTS; browser fallback tetap berjalan tanpa API key).

### 4. Menjalankan Automated Tests
```bash
PYTHONPATH=. python3 scripts/test_fullstack_dashboard.py
PYTHONPATH=. python3 scripts/test_all7_colab_pipeline.py
```

---

## Struktur Repositori

```text
psychnurse-ai/
├── app_fullstack.py         # Full-stack server (Dashboard Mahasiswa & Dosen, API sesi + debrief)
├── app_demo.py              # Demo simulasi cepat
├── web/                     # UI HTML Light Clinical (app.html, demo.html, portal.html)
├── playground/              # 2D Top-Down Bangsal Jiwa (Phaser 3, React, ElevenLabs STT/TTS proxy)
├── scenarios/               # Deterministic Clinical Core (DiagnosisRegistry, Behavior Engine, SP1–SP4, Validator, Debrief)
├── data/
│   ├── scenarios/           # Profil pasien fiktif & skenario SP1–SP4 (7 diagnosis)
│   ├── candidates/          # Dataset kandidat SFT & DPO + manifest + clinical review sheet
│   ├── evaluation/          # Profil unseen EVAL-* & suite evaluasi tersegel
│   └── evidence/            # Registry rujukan klinis & catatan keputusan review
├── scripts/                 # Pipeline dataset, training QLoRA SFT/DPO, benchmark, & release gate
├── notebooks/               # Notebook training Colab T4 (all5, all7-v1, all7-v2)
├── reports/                 # Laporan hasil benchmark, release gate, & held-out evaluation
└── docs/                    # PRD, SDD, Master Plan 7 Diagnosis, & Draft Presentasi
```

---

## Batasan & Disclaimer Klinis

- **Tujuan Pendidikan:** PsychNurse AI dikembangkan **khusus untuk edukasi dan simulasi latihan komunikasi terapeutik mahasiswa keperawatan**, bukan alat diagnosis medis, terapi, atau layanan krisis bagi pasien nyata.
- **Status Validasi:** Seluruh profil pasien bersifat 100% fiktif; validasi klinis independen oleh panel dosen keperawatan jiwa direncanakan sebagai tahap lanjutan sebelum adopsi kurikulum penuh.
