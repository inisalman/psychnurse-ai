# Draft Isian Google Form Proposal — Soft Deadline (Max 14 Desember 2026, 23:59 WIB)

**Link Form:** https://docs.google.com/forms/d/e/1FAIpQLSfG19RI7-KznfYm2puO8wuC5037z1eScxwUW7l_umCe82WA-w/viewform

---

### 1. Program Yang Diikuti
- Pilih: **`AI Engineering Bootcamp Batch 14`**

### 2. Nama Lengkap & REA ID
- Isi sesuai data resmi peserta kamu.

### 3. Judul Project *(Boleh Diubah)*
```text
PsychNurse AI: Simulator Pasien Keperawatan Jiwa Berbasis Small LLM Terpadu (Text-First + Suara Pasien) untuk Latihan Komunikasi Terapeutik (SP1–SP4)
```

### 4. Opsi Tipe Project
- Pilih: **`Text Based`** *(di Colab ditegaskan mendukung text/voice/multimodal; kategori paling pas di form adalah Text Based)*

### 5. Ceritakan Konsep Project *(Copy-Paste Langsung ke Form)*
```text
Masalah:
Mahasiswa keperawatan jiwa membutuhkan latihan komunikasi terapeutik (Strategi Pelaksanaan/SP1–SP4) yang berulang sebelum berhadapan dengan pasien nyata di klinik. Namun, akses praktik langsung berisiko memicu distres pasien jika mahasiswa salah berkomunikasi, sementara roleplay dengan pasien standar manusia mahal dan tidak skalabel. Di sisi lain, chatbot LLM generik tidak aman dijadikan pasien virtual karena rentan keluar peran (role-drift menjadi asisten/konselor), terlalu patuh, mengarang nama/dosis obat, dan gagal menjaga batas keamanan pada kasus psikiatri sensitif.

Solusi & Konsep:
PsychNurse AI adalah simulator pasien keperawatan jiwa interaktif yang mencakup 7 diagnosis keperawatan jiwa inti (Halusinasi Auditori, Harga Diri Rendah, Isolasi Sosial, Defisit Perawatan Diri, Waham, Risiko Perilaku Kekerasan, dan Risiko Bunuh Diri) × SP1–SP4 (28 stasiun latihan) berbasis kurikulum CMHN dan standar SDKI/SLKI/SIKI. Pada tahap saat ini, interaksi mahasiswa difokuskan pada input teks yang stabil (dengan dukungan opsional mikrofon/STT bila perangkat mendukung), sementara pasien merespons dalam bentuk teks dan suara (TTS Bahasa Indonesia). Pengembangan penuh simulasi voice-to-voice disiapkan sebagai tahap lanjutan.

Pendekatan Teknis:
Sistem menggunakan arsitektur hybrid "Deterministic Clinical Core + Neural Surface Realizer":
1. Deterministic Clinical Core (NLU, Behavior Engine untuk trust/distress/openness, Clinical Fact Guard, dan state machine SP1–SP4) menjaga kepatuhan aturan klinis dan konsistensi fakta.
2. 1 Unified Small LLM (Qwen3-1.7B, fine-tuned 2-tahap QLoRA SFT -> DPO dengan 2.693 sampel SFT dan 1.066 pasangan DPO lintas 63 profil fiktif 100% disjoint, dikuantisasi ke GGUF Q4_K_M ~1.0 GB) menghasilkan dialog lisan pasien yang alami secara efisien di CPU.
3. Hard Response Validator mencegah role-drift, halusinasi obat, kebocoran lintas diagnosis, dan pelanggaran keamanan RPK/RBD.
4. Quote-Verified Debrief mengevaluasi komunikasi terapeutik dan pelaksanaan SP mahasiswa berdasarkan bukti kutipan transkrip asli, dilengkapi antarmuka Web Dashboard dan 2D Bangsal Playground.

Hasil & Rencana Finalisasi:
Model produksi SP1–SP4 (student-qwen3-1.7b-sp1-sp4-v2) telah lulus 7/7 Release Gate (100% raw fidelity, 0 adversarial breaches, 0 leakage, median latency 1.564s), sementara model terpadu 7 diagnosis (student-qwen3-1.7b-all7-v1) mencapai 100% delivered pass dan 100% unseen fidelity di 14 profil EVAL-* (75/75 kasus). Kedua model GGUF sudah dipublikasikan di Hugging Face. Menuju final submission, fokus utama adalah optimasi latency CPU model 7 diagnosis (<= 2.0s), deployment live demo publik, dan penyempurnaan evaluasi sebelum pengembangan simulasi penuh voice-to-voice pada tahap berikutnya.
```

### 6. Link Project *(Bentuk Link)*
```text
https://github.com/inisalman/psychnurse-ai
```
*(Pastikan repo sudah di-push dan diset Public sebelum H-1 mentoring; jika belum sempat push malam ini, di form sementara boleh diisi `-` dulu lalu lengkapi H-1 mentoring.)*

### 7. Jadwal Mentoring
- Pilih salah satu sesuai jadwal kosongmu: **`Sabtu, 19 Desember 2026`** atau **`Minggu, 20 Desember 2026`** *(ingat: tidak bisa reschedule).*
