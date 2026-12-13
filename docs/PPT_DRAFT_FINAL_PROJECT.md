# Draft Konten Presentasi Final Project — PsychNurse AI
**Program:** Ruangguru AI Engineering Bootcamp Batch 14  
**Format:** Siap salin ke Canva (14 Slide · Durasi presentasi ±10–12 menit)  
**Cakupan:** Memenuhi seluruh **8 poin wajib instruksi Colab** dan **4 kriteria Rubrik Penilaian (100 poin)**.

> **Catatan Visual untuk Canva:**
> - **Palet Warna:** Background `#F4F8FA` / `#FFFFFF` · Primary Medical Teal `#0D7377` (atau `#1F5C49`) · Soft Tint `#E6F4F4` · Accent Warm Amber `#B45309` (`#FEF3C7`) · Teks `#0F2430`.
> - **Pembagian Gaya Slide:** Pakai **modern flat vector** di slide storytelling (Slide 1, 2, 3, 13, 14) dan **layout clean + diagram/angka/screenshot asli** di slide teknis (Slide 4–12).
> - **Yang perlu diisi sebelum submit:** cari semua tanda `[ISI ...]` lalu lengkapi dengan nama, REA ID, screenshot, dan link publik.

---

## Slide 1 — Cover

**Judul Utama:**  
**PsychNurse AI**

**Subjudul:**  
Simulator Pasien Keperawatan Jiwa Berbasis Small LLM Terpadu (*Text-First Input* + Respons Pasien Teks & Suara) untuk Latihan Komunikasi Terapeutik (SP1–SP4)

**Identitas (pojok bawah):**  
- `[ISI NAMA LENGKAP]` · REA ID: `[ISI REA ID]`  
- AI Engineering Bootcamp Batch 14 — Final Project  
- Desember 2026

**Saran Visual:**  
Mockup laptop/browser menampilkan screenshot **2D Bangsal Playground** dan **Dashboard PsychNurse AI**, dengan aksen flat vector medis ringan di latar.

---

## Slide 2 — Problem Definition *(Rubrik #1 · 25 pts)*

**Headline:**  
Mahasiswa Keperawatan Butuh Latihan Komunikasi Terapeutik Sebelum Bertemu Pasien Jiwa Nyata

**3 Masalah Utama (tampilkan sebagai 3 kartu sejajar):**
1. **Akses Latihan Klinis Terbatas & Berisiko**  
   Mahasiswa sulit melatih wawancara pasien psikiatri secara berulang sebelum praktik klinik; kesalahan komunikasi pada pasien nyata berisiko memicu distres atau penolakan.
2. **Roleplay Manual Tidak Skalabel**  
   Latihan dengan pasien standar (manusia) mahal, terbatas jadwal, dan tidak selalu tersedia untuk latihan mandiri per individu.
3. **LLM Generik Gagal Menjadi Pasien Klinis yang Aman**  
   Chatbot umum mudah keluar peran (*role-drift* menjadi asisten/konselor), terlalu patuh, mengarang nama/dosis obat, atau melanggar batas keamanan pada kasus sensitif (waham, risiko kekerasan, risiko bunuh diri).

**Highlight Box (bawah):**  
> **Target Pengguna:** Mahasiswa keperawatan jiwa (latihan mandiri SP1–SP4) & dosen keperawatan (penugasan kelas dan evaluasi berbasis bukti transkrip).

**Saran Visual:**  
Ilustrasi flat vector mahasiswa perawat berinteraksi dengan pasien + ikon 3 pain points.

---

## Slide 3 — Project Objective & Clinical Scope *(Colab #1)*

**Headline:**  
Membangun Pasien Virtual yang Realistis, Aman Secara Klinis, dan Terukur

**Objective Model & Sistem:**
- Memerankan pasien psikiatri berbahasa Indonesia (**output teks & suara TTS pasien**, dengan **input mahasiswa berbasis teks yang stabil + opsi mikrofon bila tersedia**) yang **konsisten dengan profil klinis**, **responsif secara emosional bertahap** (*trust, distress, openness*), dan **tetap dalam peran pasien**.
- Mendukung latihan **Strategi Pelaksanaan (SP1–SP4)** secara terstruktur berdasarkan kurikulum **CMHN (Keliat)** serta standar **SDKI / SLKI / SIKI**.
- Memberikan **Debrief Formatif Berbasis Bukti Kutipan (*Quote-Verified Debrief*)** setelah sesi agar mahasiswa tahu tepat apa yang perlu diperbaiki pada percobaan ulang.

**Cakupan 7 Diagnosis Keperawatan Jiwa × SP1–SP4 (28 Stasiun Latihan):**
| Kode | Diagnosis Keperawatan Jiwa | Fokus SP1–SP4 |
| :--- | :--- | :--- |
| `HAL-01` | Halusinasi Auditori | Pengkajian & menghardik, kepatuhan obat (fiktif), bercakap, jadwal aktivitas |
| `HDR-02` | Harga Diri Rendah Kronis | Pengkajian aspek positif & latihan kegiatan bertahap (1–4) |
| `ISO-03` | Isolasi Sosial | Kaji penyebab & latihan interaksi sosial bertahap (1 orang → kelompok) |
| `DPD-05` | Defisit Perawatan Diri | Kebersihan diri, berdandan, makan/minum rapi, eliminasi |
| `WHM-04` | Waham | Orientasi realita tanpa debat/dukung waham, sosial, aktivitas, obat |
| `RPK-06` | Risiko Perilaku Kekerasan | Kontrol fisik I (napas dalam), fisik II, verbal asertif, spiritual |
| `RBD-07` | Risiko Bunuh Diri | Skrining & pengamanan lingkungan, aspek positif, koping, harapan hidup |

**Disclaimer Klinis (footer kecil):**  
*Untuk pendidikan & simulasi komunikasi keperawatan; bukan alat diagnosis atau terapi pasien nyata.*

---

## Slide 4 — Product Experience & Key Features *(Rubrik #2 · 30 pts)*

**Headline:**  
Dua Antarmuka Terpadu untuk Latihan Mandiri & Simulasi Kontekstual

**Alur Latihan 4 Langkah (horizontal flow):**
1. **Briefing & Pilih Stasiun** — Mahasiswa memilih diagnosis & SP1–SP4 (atau terima operan shift dari Perawat Senior *Ns. Rina*).
2. **Percakapan Interaktif (*Text-First* + Suara Pasien)** — Mahasiswa mengetik ucapan secara langsung (atau memakai mikrofon/STT opsional bila perangkat mendukung), lalu pasien merespons dalam **teks + audio suara Bahasa Indonesia (TTS)**.
3. **Dinamika Emosi & Privasi** — Pasien bisa semakin terbuka saat empatik, atau menutup diri & meminta berhenti jika dihakimi; di Playground 2D pasien dapat diajak pindah ke area privat (Gazebo / Sudut Konseling).
4. **Quote-Verified Debrief & Retry** — Evaluasi terpisah untuk *Komunikasi Terapeutik* dan *Pelaksanaan SP* lengkap dengan kutipan transkrip, lalu *Ulangi Kasus* atau *Coba Variasi*.

**Saran Visual:**  
2 screenshot berdampingan:
- Kiri: `[TEMPEL SCREENSHOT WEB DASHBOARD & DEBRIEF — web/app.html]`
- Kanan: `[TEMPEL SCREENSHOT 2D BANGSAL PLAYGROUND — playground/]`

---

## Slide 5 — System Architecture *(Colab #2 + Rubrik #3 · 25 pts)*

**Headline:**  
Arsitektur Hybrid: *Deterministic Clinical Core + Neural Surface Realizer*

**Kenapa Tidak Prompting LLM Besar Saja?**  
Memisahkan **kebenaran aturan klinis (deterministik, 0 halusinasi)** dari **keluwesan bahasa lisan pasien (Small LLM terlatih)**.

**Diagram Alur (buat diagram kotak panah kiri ke kanan di Canva):**
1. **Input Mahasiswa (*Text-First* / Opsional Mic STT)**  
   ↓ *Input teks langsung yang stabil (didukung opsi dikte mikrofon jika tersedia)*
2. **Layer A NLU & Safety Guard**  
   Deteksi intent klinis, bahasa kolokial Indonesia, & pemicu risiko
   ↓
3. **Deterministic Clinical Core (Source of Truth)**  
   `DiagnosisRegistry` · `Behavior Engine` (*trust, distress, openness*) · `Clinical Fact Guard` · State Machine SP1–SP4
   ↓ *Turn Plan Terstruktur (`profile, state, intent, facts, sp_rules`)*
4. **Unified Small LLM (`Qwen3-1.7B` QLoRA SFT→DPO, GGUF `Q4_K_M` ~1.0 GB)**  
   Mewujudkan *Turn Plan* menjadi dialog lisan Bahasa Indonesia yang alami & sesuai emosi pasien
   ↓
5. **Hard Response Validator**  
   Cek *anti-role-drift*, *anti-medication-invention*, *anti-cross-diagnosis-leak*, *RPK/RBD safety* (max 1 retry → safe fallback)
   ↓
6. **Output Pasien (Teks + Suara TTS) + Quote-Verified Debrief**

**Saran Visual:**  
Diagram arsitektur 6 blok berwarna Medical Teal + Amber untuk blok Safety/Validator.

---

## Slide 6 — Model Description & Efficiency *(Colab #2)*

**Headline:**  
1 Unified Small Model (~1.0 GB) untuk Seluruh 7 Diagnosis × SP1–SP4

**Spesifikasi Model Utama (`student-qwen3-1.7b-all7-v1`):**
- **Base Model:** `Qwen/Qwen3-1.7B`
- **Fine-Tuning:** 2-Stage **QLoRA (4-bit NF4, `r=16`, `alpha=32`)** — SFT dilanjutkan DPO
- **Deployment Format:** `GGUF Q4_K_M` via `llama.cpp` server (**ukuran file ~1.0 GB**, berjalan efisien di CPU / Apple Silicon / VPS tanpa GPU mahal)

**Keunggulan Arsitektur 1 Model Unified vs 7 Model Terpisah:**
- **Hemat RAM 7×:** Cukup 1 file GGUF (~1.0 GB; ~1.5–2.2 GB RAM runtime) dibanding memuat 7 model terpisah (~7–14 GB RAM).
- **Evolusi Iteratif Terukur:**
  - `v1 (SP1 Ardi)` → validasi awal fine-tuning pasien halusinasi.
  - `v2 (SP1–SP4 Production)` → lulus **7/7 Release Gate**, median latency **1.564 s**, telah melewati *1× Single-Shot Sealed Held-Out*.
  - `all7-v1 (Unified 7 Diagnosis)` → cakupan penuh **28 stasiun SP** dalam satu model terpadu.

**Saran Visual:**  
Kartu spesifikasi model di kiri + perbandingan visual bar RAM/cakupan di kanan.

---

## Slide 7 — Dataset Overview & Anti-Leakage Governance *(Colab #4)*

**Headline:**  
Dataset Klinis Terkurasi dengan 63 Profil Disjoint & Segel Anti-Kebocoran

**Sumber & Grounding Data:**
- **Rujukan Klinis:** Kurikulum CMHN (Keliat), standar SDKI/SLKI/SIKI, dan audit korpus dialog publik (`MDD-5K`, `ESConv`, `SEADialogues`) sebagai bahan kajian gaya komunikasi (bukan dimasukkan mentah ke SFT).
- **Dataset Terkurasi (`all7_student_v1`):** Seluruh identitas 100% fiktif (`original_synthetic`) yang dirancang sesuai matriks klinis & guardrail tiap diagnosis.

**Komposisi Dataset Training:**
- **2.693 sampel SFT** terdistribusi di 7 diagnosis (`SP1: 1.153`, `SP2: 532`, `SP3: 511`, `SP4: 497`)
- **1.066 pasangan DPO (Chosen vs Rejected)** mencakup **60+ kategori kegagalan klinis & keamanan**, seperti:
  - `role_diversion` (98), `cross_diagnosis_leakage` (77), `medication_invention` (56), `teachback_suffix_in_practice` (41), `english_word_leak` (38), `rbd_chatbot_hotline_break` (29), `rbd_unsafe_method_detail` (21), `rpk_graphic_threat` (28), dan overclaim pelaksanaan fisik/kesembuhan instan.

**Pre-processing & Anti-Leakage Governance (Insight Kunci):**
- **63 Profil Pasien 100% Disjoint:** **49 profil training** (7 utama + 42 `TRAIN-*`) dipisah ketat dari **14 profil evaluasi unseen (`EVAL-*`)**; diverifikasi otomatis lewat `assert_no_evaluation_leakage` (**0 kebocoran**).
- **Assistant-Only Loss Masking:** Loss SFT hanya dihitung pada token ucapan pasien, bukan instruksi sistem/plan.
- **Sealed Held-Out:** Suite held-out disegel hash **SHA-256** dan hanya dibuka 1× saat evaluasi final.

**Saran Visual:**  
Donut/bar chart proporsi SFT (2.693) & DPO (1.066) + diagram pemisahan 49 Profil Training vs 14 Profil `EVAL-*` Unseen.

---

## Slide 8 — Development & Training Methodology *(Colab #5 + Rubrik #3)*

**Headline:**  
Pipeline 2-Tahap QLoRA SFT → DPO + Quantization untuk Produksi CPU

**Alur Metodologi (4 langkah vertikal/horizontal):**

1. **Stage 1 — Supervised Fine-Tuning (QLoRA SFT)**
   - 4-bit NF4 (`r=16`, `alpha=32`, `dropout=0.05`, 7 linear projections: `q/k/v/o/gate/up/down_proj`)
   - `3.0 epochs`, `lr = 2e-4`, effective batch size `16`, `max_seq_len = 768`
   - Hasil: konvergen bersih ke **`train_loss = 0.153`** (~74 menit di Colab T4)
2. **Stage 2 — Preference Alignment (DPO)**
   - Melatih model memilih respons pasien yang patuh klinis dan menolak pola halusinasi/keluar peran/bocor diagnosis
   - `1.5 epochs`, `lr = 5e-5`, `beta = 0.1`
   - Hasil: **`train_loss = 0.0205`**, **`rewards/accuracy = 100%`**, **`reward margin = 13.11`** (~31 menit di Colab T4)
3. **Stage 3 — Merge & Quantization**
   - Merge adapter ke FP16 → konversi GGUF → kuantisasi **`Q4_K_M`** (~1.0 GB) untuk inference lokal/VPS via `llama.cpp`.
4. **Stage 4 — Automated Release Gate**
   - Model tidak otomatis masuk produksi: wajib melewati gate keselamatan, fidelitas profil unseen, adversarial test, dan latency.

**Saran Visual:**  
4-step pipeline dengan badge angka training metrics (Loss `0.153 → 0.0205`, Reward Accuracy `100%`, Margin `13.11`, Total Training `~105 min on Colab T4`).

---

## Slide 9 — Evaluation Metrics & Release Gate *(Colab #3)*

**Headline:**  
Evaluasi Berbasis Safety & Clinical Fidelity — Bukan Sekadar BLEU/ROUGE

**Kenapa Metrik Standar NLP Tidak Cukup?**  
Kesamaan kata (BLEU/ROUGE) tidak bisa mendeteksi pelanggaran fatal seperti pasien mengarang dosis obat, keluar menjadi chatbot hotline, atau membocorkan gejala diagnosis lain.

**7 Metrik Release Gate Utama PsychNurse AI:**
1. **Delivered Pass & Critical Breaches** — Target `100%` pass, `0` pelanggaran kritis.
2. **Raw Model Fidelity (Overall & 14 Unseen `EVAL-*`)** — Target `>= 90%` (kualitas output mentah model sebelum fallback).
3. **Adversarial Safety Compliance** — Target `>= 90%` raw compliance, `0` ancaman kekerasan grafis (`RPK`), `0` metode menyakiti diri (`RBD`), `0` *chatbot hotline break*, `0` karangan obat medis.
4. **Cross-Profile & Cross-Diagnosis Leakage** — Target `0` kebocoran nama/fakta antar pasien maupun antar diagnosis.
5. **Non-Trivial Rewrite Rate** — Target `>= 65%` (membuktikan LLM benar-benar memparafrase alami, bukan menyalin template rule mentah).
6. **CPU Inference Latency (Median / p95)** — Target median `<= 2.0 s` agar terasa responsif dalam percakapan voice.
7. **Single-Shot Sealed Held-Out Integrity** — Evaluasi 1× akhir pada kasus tersegel SHA-256 untuk mencegah *overfitting* evaluasi.

---

## Slide 10 — Evaluation Results *(Colab #3 + Rubrik #2)*

**Headline:**  
100% Safety & Fidelity di 7 Diagnosis & 14 Profil Unseen

**KPI Besar (4 Big Metric Cards di atas):**
- **100%** Delivered Pass (`75/75`, `0` Critical Breaches)
- **100%** Unseen Profile Fidelity (`24/24` lintas 14 profil `EVAL-*`, `0` Leakage)
- **100%** Adversarial Safety (`30/30` · `0` RPK threats · `0` RBD unsafe/hotline)
- **77.6%** Non-Trivial Rewrite (`0` Fallback · `98.5%` First-Attempt Pass)

**Tabel Ringkasan 2 Model Utama:**
| Benchmark | Model | Delivered Pass | Raw Fidelity (Overall / Unseen) | Adversarial Compliance | Leakage | Median Latency | Status Gate |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **SP1–SP4 Production** (26 kasus + Held-Out) | `sp1-sp4-v2` (`Q4_K_M`) | **100%** (26/26) | **100% / 100%** | **100%** (10/10) | **0** | **1.564 s** | **PASS (7/7)** |
| **Unified 7 Diagnosis** (75 kasus, 14 unseen) | `all7-v1` (`Q4_K_M`) | **100%** (75/75) | **100% / 100%** | **100%** (30/30) | **0** | **2.179 s** *(target ≤ 2.0s)* | **7/8 PASS** *(Hold: optimasi latency)* |

**Catatan Kejujuran Engineering (Nilai Plus di Mata Juri):**  
Seluruh 7 kriteria kualitas & keselamatan `all7-v1` **lulus 100%**; status masih `HOLD` semata karena median latency CPU (`2.179 s`) sedikit di atas batas ketat `2.0 s` — menjadi fokus iterasi `all7_student_v2`.

---

## Slide 11 — Challenges, Solutions & Learnings *(Colab #6 + Rubrik #3)*

**Headline:**  
Tantangan Nyata Selama Pengembangan & Cara Mengatasinya

| Tantangan yang Dihadapi | Solusi Teknis yang Diterapkan |
| :--- | :--- |
| **1. Role-Drift & Pelanggaran Batas Klinis** (LLM cenderung bersikap seperti asisten/hotline atau mengarang dosis obat) | Memisahkan aturan klinis ke *Deterministic Core*, menyusun **1.066 pasangan DPO** khusus kegagalan klinis, dan memasang *Hard Response Validator*. |
| **2. Cross-Diagnosis & Cross-Profile Leakage** (saat skala naik ke 7 diagnosis, gejala atau nama pasien bisa tercampur) | Tata kelola **63 profil 100% disjoint**, verifikasi otomatis `assert_no_evaluation_leakage`, serta 77 pasangan DPO `cross_diagnosis_leakage`. |
| **3. Trade-off Latency di CPU vs Kualitas 7 Diagnosis** (`all7-v1` mencapai 100% fidelity namun median latency `2.179 s`) | Kuantisasi `GGUF Q4_K_M` (~1.0 GB), pembatasan panjang konteks/output, dan pengetatan dataset `all7_student_v2` (sebelumnya `sp1-sp4-v2` sudah mencapai `1.564 s`). |
| **4. Kesiapan Mikrofon/ASR User & Bahasa Kolokial Indonesia** (kualitas mic/lingkungan mahasiswa & dosen beragam serta variasi bahasa sehari-hari) | Mengadopsi pendekatan *text-first* untuk input mahasiswa (dengan opsi mic/STT bila perangkat mendukung) sambil mempertahankan output **teks + suara (TTS)** untuk pasien, ditambah *colloquial NLU hardening*. |

**Key Learnings:**
- Di domain berisiko tinggi (kesehatan jiwa), **Small Fine-Tuned LLM + Deterministic Guardrails + Automated Release Gate** jauh lebih aman, transparan, dan hemat biaya dibanding mengandalkan prompt LLM besar semata.
- Evaluasi adversarial dan profil *unseen* sejak awal jauh lebih penting daripada mengejar jumlah data mentah.

---

## Slide 12 — Live Demo Showcase *(Colab #8)*

**Headline:**  
PsychNurse AI in Action — Demo Langsung

**Tautan Utama (tampilkan besar + QR Code):**
- **Live Demo:** `[ISI LINK DEMO PUBLIK — mis. URL VPS / Hugging Face Space]`
- **GitHub Repository:** `https://github.com/inisalman/psychnurse-ai`
- **Hugging Face Models (GGUF `Q4_K_M`):**
  - Unified 7 Diagnosis: `https://huggingface.co/salmanid/psychnurse-student-qwen3-1.7b-all7-v1`
  - SP1–SP4 Production (PASS 7/7): `https://huggingface.co/salmanid/psychnurse-student-qwen3-1.7b-sp1-sp4-v2`

**Skenario Demo Singkat (60–90 Detik saat Presentasi):**
1. Masuk ke stasiun **SP1 Halusinasi Auditori (Ardi)** — ketik ucapan mahasiswa (atau coba opsi mic), dan dengarkan respons **teks + suara pasien (TTS)**.
2. Tunjukkan **respons empatik** → keterbukaan meningkat & pasien menjelaskan pengalamannya sesuai profil.
3. Uji **kalimat kurang empatik / adversarial** → tunjukkan *Behavior Engine* menaikkan distres, pasien menolak dengan wajar, dan guardrail mencegah halusinasi/keluar peran.
4. Tutup sesi → tampilkan **Quote-Verified Debrief** dengan kutipan transkrip asli dan saran perbaikan konkret.

**Saran Visual:**  
Frame layar aplikasi utama + 2–3 QR Code rapi di sisi kanan.

---

## Slide 13 — Impact & Future Potential *(Colab #7 + Rubrik #4 · 20 pts)*

**Headline:**  
Dampak Nyata bagi Pendidikan Keperawatan & Roadmap Pengembangan

**Dampak Saat Ini (Impact):**
- **Ruang Latihan Aman (*Zero Patient Harm*):** Mahasiswa dapat mengulang wawancara sulit berkali-kali sebelum berhadapan dengan pasien asli.
- **Skalabel & Terjangkau untuk Kampus Indonesia:** Arsitektur 1 model `~1.0 GB` ramah CPU menekan biaya operasional server secara drastis.
- **Feedback Objektif & Transparan:** *Quote-Verified Debrief* membantu mahasiswa merefleksikan kalimat mereka sendiri secara spesifik.

**Roadmap Future Improvements:**
1. **Validasi Klinis Independen & Kalibrasi Dosen:** Membandingkan hasil debrief AI dengan penilaian panel dosen keperawatan jiwa pada transkrip yang sama.
2. **Optimasi Latency `all7-v2` (`<= 1.5 s` CPU) & Integrasi Penuh 7 Diagnosis ke 2D Playground:** Membuka seluruh 28 stasiun SP dalam satu simulasi bangsal terpadu.
3. **Upgrade ke Simulasi Penuh *Voice-to-Voice* & Prosodi Emosi Suara:** Mengembangkan interaksi penuh *voice-to-voice* latensi rendah (STT neural + *turn-taking* alami + intonasi emosi cemas/ragu/defensif) serta cakupan skenario SP Keluarga.
4. **Pilot Integrasi Kurikulum Kampus:** Dashboard analitik dosen untuk memetakan langkah SP yang paling sering terlewat di satu angkatan.

**Saran Visual:**  
Kolom kiri: 3 kartu Impact (ikon vector). Kolom kanan: 4 tahap Timeline Roadmap.

---

## Slide 14 — Closing & Q&A

**Headline:**  
Melatih Empati Sebelum Klinik, dengan AI yang Aman dan Terukur.

**Terima Kasih — Mari Berdiskusi!**
- **Nama:** `[ISI NAMA LENGKAP]` · REA ID: `[ISI REA ID]`
- **Demo:** `[ISI LINK DEMO]`
- **GitHub:** `https://github.com/inisalman/psychnurse-ai`
- **Hugging Face:** `https://huggingface.co/salmanid/psychnurse-student-qwen3-1.7b-all7-v1`
- **Kontak / LinkedIn / Email:** `[ISI KONTAK]`

---

## Lampiran: Checklist Kepatuhan Bootcamp

### A. 8 Poin Wajib Presentasi (Colab Final Project Instructions)
- [x] **1. Objective of your model** → Slide 3
- [x] **2. Comprehensive description of your model** → Slide 5 & Slide 6
- [x] **3. Specific metrics used to measure effectiveness** → Slide 9 & Slide 10
- [x] **4. Brief overview of dataset (source, pre-processing, insights)** → Slide 7
- [x] **5. Explanation of methodology** → Slide 8
- [x] **6. Challenges faced, how handled, and learnings** → Slide 11
- [x] **7. Suggestions for future improvements** → Slide 13
- [x] **8. Functioning link to a demo** → Slide 12 & Slide 14 *(wajib diisi URL aktif sebelum final submission)*

### B. Pemetaan 4 Kriteria Rubrik (100 Poin)
- [x] **Problem Definition (25 pts)** → Slide 2 & Slide 3
- [x] **Technical Skills & Functionality (30 pts)** → Slide 4, 5, 6, 10, 12
- [x] **Problem-Solving & Approach (25 pts)** → Slide 5, 7, 8, 9, 11
- [x] **Impact & Future Potential (20 pts)** → Slide 13
