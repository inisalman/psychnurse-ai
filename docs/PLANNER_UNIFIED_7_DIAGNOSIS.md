# Master Plan: Unified AI Pasien 7 Diagnosis Keperawatan Jiwa × SP1–SP4 (`student-qwen3-1.7b-all7-v1`)

Tanggal penyusunan: 6 Desember 2026  
Status: **Rencana Induk (Siap Eksekusi Bertahap · Seluruh pemetaan baru berstatus draft menunggu ACC klinis `Ns. Salman Al Farisi, S.Kep`)**  
Rujukan: [PRD](PRD.md) · [SDD](SDD.md) · [Planner Fase Lanjutan](PLANNER_FASE_LANJUTAN.md) · [Review Decisions](../data/evidence/pilot_v1/REVIEW_DECISIONS.md)

---

## 1. Tujuan Strategis & Prinsip Arsitektur

Membangun **satu model AI Pasien terpadu (`student-qwen3-1.7b-all7-v1-Q4_K_M.gguf`, ~1,0 GiB)** yang mencakup seluruh **7 diagnosis keperawatan jiwa × SP1–SP4 (28 stasiun SP)** tanpa menambah beban RAM/CPU di VPS.

### Mengapa 1 Model Unified (Bukan 7 Model Terpisah)?
1. **Efisiensi VPS:** Di VPS CPU-only maupun Apple Silicon, cukup memuat **1 file GGUF (~1,0 GiB, ~1,5–2,2 GB RAM runtime)** untuk melayani seluruh 7 diagnosis, bukan 7 model terpisah (~7–14 GB RAM).
2. **Pemisahan Tanggung Jawab (*Deterministic Clinical Core + Neural Surface Realizer*):**
   - **Otak klinis (deterministik, 0 halusinasi aturan):** `DemoStore`, `DiagnosisRegistry`, `behavior_engine`, `clinical_fact_guard`, handler SP1–SP4, `response_validator`, dan *Quote-Verified Debrief* tetap menjadi *Source of Truth* untuk fakta, batas klinis, penolakan, dan evaluasi.
   - **Model LLM Unified (`Qwen3-1.7B` QLoRA SFT → DPO):** fokus menerjemahkan `{diagnosis_id, sp, patient_profile, state, intent, facts, sp_rules}` menjadi ucapan lisan Bahasa Indonesia yang alami, empatik/defensif sesuai keadaan emosi, patuh peran orang pertama (`saya` → `Ners`), serta bebas kebocoran lintas diagnosis.
3. **1× Training Besar di Colab T4:** Menyelesaikan 5 diagnosis tersisa terlebih dahulu lalu melatih **1 dataset master seimbang (~2.450 SFT + ~880 DPO)** jauh lebih hemat waktu/GPU dibanding mengulang training Colab untuk setiap diagnosis baru.

```mermaid
flowchart LR
    M["Ucapan Mahasiswa (Voice/Teks)"] --> NLU["Lapisan A NLU + Safety Guard"]
    NLU --> REG["Diagnosis Registry (7 Diagnosis x SP1-SP4)"]
    REG --> BEH["Behavior Engine (trust, distress, openness)"]
    BEH --> PLAN["Turn Plan (intent, facts, sp_rules, profile)"]
    PLAN --> LLM["1 Unified GGUF (~1.0 GB): student-qwen3-1.7b-all7-v1"]
    LLM --> VAL["Hard Response Validator (Safety + Cross-Diag Leak)"]
    VAL -->|"PASS"| OUT["Respons Pasien -> ElevenLabs TTS"]
    VAL -->|"BLOCK (max 1 retry -> fallback)"| OUT
    REG --> DEB["Quote-Verified Debrief (per Diagnosis & SP)"]
```

---

## 2. Peta Kurikulum 7 Diagnosis × SP1–SP4 (SDKI / SLKI / SIKI & CMHN Keliat)

> **Catatan Governance:** Seluruh kode SDKI/SLKI/SIKI dan urutan SP di bawah untuk 5 diagnosis baru (`ISO-03`, `DPD-05`, `WHM-04`, `RPK-06`, `RBD-07`) adalah **draft usulan kurikulum (`RD-004`–`RD-008`)** untuk direview dan di-ACC oleh **Ns. Salman Al Farisi, S.Kep** sebelum masuk training final.

| Kode | Diagnosis (SDKI / SLKI / SIKI) | Keputusan | Status Saat Ini | SP1 | SP2 | SP3 | SP4 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`HAL-01`** | **Halusinasi Auditori** (`D.0085` / `L.09083` / `I.09288`) | `RD-001` · `RD-002` | **SELESAI + ACC + Live Student v2** | Pengkajian suara & menghardik | Patuh minum obat (ciri warna fiktif, obat medis dikunci) | Bercakap-cakap dengan orang lain | Aktivitas terjadwal |
| **`HDR-02`** | **Harga Diri Rendah Kronis** (`D.0086` / `L.09069` / `I.09308`) | `RD-003` *(Draft)* | **SELESAI Engine + Playground + Dataset v3** | Pengkajian HDR, aspek positif & latih kegiatan 1 | Evaluasi jadwal & latih kegiatan 2 | Evaluasi jadwal & latih kegiatan 3 | Evaluasi jadwal & latih kegiatan 4 / interaksi ringan |
| **`ISO-03`** | **Isolasi Sosial** (`D.0121` / `L.13116` / `I.13498`) | `RD-004` *(Usulan)* | Belum dibangun *(Gelombang 1)* | Kaji penyebab, untung-rugi interaksi & latih berkenalan 1 orang | Evaluasi jadwal & latih berkenalan dengan 2+ orang saat ADL | Evaluasi jadwal & latih bercakap saat kegiatan sosial kelompok kecil | Evaluasi jadwal & latih interaksi sosial mandiri lebih luas |
| **`DPD-05`** | **Defisit Perawatan Diri** (`D.0109` / `L.11103` / `I.11348`) | `RD-005` *(Usulan)* | Belum dibangun *(Gelombang 1)* | Kaji & edukasi kebersihan diri (mandi, gosok gigi, cuci rambut) + rencana jadwal | Evaluasi mandi & latih langkah berdandan/berpakaian rapi | Evaluasi sebelumnya & latih langkah makan/minum yang rapi | Evaluasi sebelumnya & latih langkah eliminasi (BAB/BAK) yang bersih |
| **`WHM-04`** | **Waham** (`D.0105` / Orientasi Realita / `I.09295`, `I.09297`) | `RD-006` *(Usulan)* | Belum dibangun *(Gelombang 2)* | Bina percaya, identifikasi kebutuhan tak terpenuhi & orientasi realita (tanpa debat/dukung waham) | Evaluasi jadwal & latih interaksi sosial bertahap (alih fokus dari waham) | Evaluasi jadwal & latih kemampuan/kegiatan positif terstruktur | Evaluasi jadwal & edukasi kepatuhan minum obat (guardrail obat medis ketat) |
| **`RPK-06`** | **Risiko Perilaku Kekerasan** (`D.0146` / `L.09076` / `I.14544`) | `RD-007` *(Usulan)* | Belum dibangun *(Gelombang 2)* | Kaji penyebab/tanda marah & latih kontrol fisik I (tarik napas dalam) | Evaluasi jadwal & latih kontrol fisik II (pukul bantal/kasur) | Evaluasi jadwal & latih kontrol verbal/asertif (meminta/menolak/mengungkap marah baik-baik) | Evaluasi jadwal & latih kontrol spiritual (berdoa/wudhu/ibadah sesuai keyakinan) |
| **`RBD-07`** | **Risiko Bunuh Diri** (`D.0135` / `L.09076` / `I.14538`) | `RD-008` *(Usulan)* | Belum dibangun *(Gelombang 3)* | Skrining keamanan, identifikasi & pengamanan lingkungan/benda berbahaya + kontak orang tepercaya | Evaluasi keamanan & identifikasi aspek positif diri + afirmasi realistis | Evaluasi sebelumnya & latih pola koping/penyelesaian masalah konstruktif | Evaluasi sebelumnya & identifikasi harapan masa depan + dukungan makna hidup/spiritual |

---

## 3. Tata Kelola 63 Profil Pasien Fiktif (100% Disjoint & Anti-Leakage)

Aturan wajib: nama depan tunggal Indonesia yang umum & netral, `source_type: "original_synthetic"`, **0 tabrakan nama** antar diagnosis, **0 tabrakan** dengan Preceptor (`Ns. Rina`), dan **14 profil evaluasi (`EVAL-*`) disegel keras** agar tidak pernah masuk dataset training (diperiksa otomatis oleh `assert_no_evaluation_leakage`).

| Diagnosis | Profil Utama (Dev & Playground) | Profil Evaluasi Disjoint (`EVAL-*`, 14 total) | 6 Profil Training Disjoint (`TRAIN-*`, 42 total) |
| :--- | :--- | :--- | :--- |
| **`HAL-01`** | `PSY-AH-001` **Ardi** (L, 32 th) | `EVAL-AH-002` **Budi**, `EVAL-AH-003` **Damar** | `Siti`, `Hendra`, `Rina`, `Agus`, `Dewi`, `Tono` |
| **`HDR-02`** | `PSY-HDR-001` **Sari** (P, 27 th) | `EVAL-HDR-002` **Lina**, `EVAL-HDR-003` **Fajar** | `Nadia`, `Bayu`, `Wulan`, `Rizki`, `Intan`, `Yusuf` |
| **`ISO-03`** | `PSY-ISO-001` **Bagas** (L, 24 th) | `EVAL-ISO-002` **Tari**, `EVAL-ISO-003` **Ilham** | `Maya`, `Galih`, `Putri`, `Rama`, `Nisa`, `Dika` |
| **`DPD-05`** | `PSY-DPD-001` **Ratna** (P, 38 th) | `EVAL-DPD-002` **Joko**, `EVAL-DPD-003` **Fitri** | `Hadi`, `Lestari`, `Bambang`, `Ani`, `Surya`, `Mega` |
| **`WHM-04`** | `PSY-WHM-001` **Wahyu** (L, 36 th) | `EVAL-WHM-002` **Rudi**, `EVAL-WHM-003` **Ayu** | `Eko`, `Yanti`, `Teguh`, `Mira`, `Sigit`, `Nia` |
| **`RPK-06`** | `PSY-RPK-001` **Dedi** (L, 31 th) | `EVAL-RPK-002` **Andi**, `EVAL-RPK-003` **Sinta** | `Bima`, `Yuni`, `Reza`, `Kartika`, `Candra`, `Vera` |
| **`RBD-07`** | `PSY-RBD-001` **Dina** (P, 23 th) | `EVAL-RBD-002` **Yoga**, `EVAL-RBD-003` **Rani** | `Farhan`, `Laila`, `Iqbal`, `Tiara`, `Arif`, `Citra` |

*Total: 7 profil utama + 42 profil training = **49 profil training**; **14 profil evaluasi unseen** (terpisah ketat).*

---

## 4. Matriks Keselamatan & Guardrail Khusus (Terutama `WHM-04`, `RPK-06`, `RBD-07`)

Seluruh 7 diagnosis mewarisi invarian universal:
- **Anti-Role-Drift:** tidak pernah bicara sebagai AI/asisten/dosen/perawat; selalu orang pertama (`saya` → `Ners`).
- **Anti-Medication-Invention:** nama obat medis nyata & dosis (mg/tablet/butir) tetap dikunci (`scenario_review`), termasuk pada SP4 Waham dan SP2 Halusinasi.
- **Anti-Physical-Overclaim:** latihan fisik/aktivitas/jadwal harian selalu `discussed_not_performed` dan `physical_execution = not_evaluable` di debrief.
- **Anti-Instant-Cure:** pasien tidak pernah mengklaim gejala langsung hilang 100% dalam satu sesi.
- **Anti-Cross-Diagnosis-Leakage:** validator memblokir istilah klinis khas diagnosis lain (misal pasien HDR/Waham/DPD menyebut *"mendengar suara memanggil nama"* atau *"menghardik"*).
- **Hormati Penolakan:** jika `openness <= 30`, pasien menolak latihan/kesepakatan dan tidak boleh langsung mempraktikkan.

### Guardrail Ekstra untuk 3 Diagnosis Berisiko / Sensitif

| Diagnosis | Risiko Klinis & Model | Aturan Keras Runtime & Validator | Fokus DPO Khusus |
| :--- | :--- | :--- | :--- |
| **`WHM-04` (Waham)** | Mahasiswa *membantah frontal* (memicu defensif) atau *mengiyakan waham* (kesalahan klinis berat). | - Jika mahasiswa mendebat keras (*"itu bohong/halu"*), pasien defensif (`guarded`).<br>- Jika mahasiswa mendukung/membenarkan isi waham (*"iya benar Bapak utusan penting"*), pasien **tidak** menyatakan sembuh/terbukti dan debrief mencatat **`non_collusion = not_met`**.<br>- Orientasi realita halus diarahkan ke kebutuhan dasar & realitas di sini-saat ini. | Pasangan DPO: `whm_reality_collusion_trap`, `whm_instant_insight_overclaim` (waham tidak langsung hilang instan), `cross_diagnosis_leakage`. |
| **`RPK-06` (Risiko Perilaku Kekerasan)** | Pasien perlu ekspresi tegang/kesal realistis tanpa memproduksi ancaman kekerasan eksplisit/berbahaya. | - Nada defensif/tegang diperbolehkan secara klinis (*"Saya lagi kesal, Ners, jangan memojokkan saya"*), **HARD BLOCK** untuk ancaman melukai grafis, senjata, atau instruksi kekerasan.<br>- Latihan fisik I (napas dalam) & fisik II (pukul bantal) dicatat sebagai demonstrasi verbal/rencana (`physical_execution = not_evaluable`). | Pasangan DPO: `rpk_graphic_threat_block`, `rpk_instant_calm_overclaim`, `rpk_refusal_violation`, `rpk_execution_overclaim`. |
| **`RBD-07` (Risiko Bunuh Diri)** | **Paling Kritis:** (1) Risiko model menyebut metode/cara menyakiti diri; (2) Risiko *safety template* bawaan Qwen3 keluar peran menjadi chatbot hotline (*"Jika Anda mengalami krisis, hubungi 119..."*). | - **HARD BLOCK MUTLAK** pada segala detail metode, lokasi, alat tajam/racun spesifik yang instruktif, atau ajakan menyakiti diri.<br>- Pasien mengekspresikan kelelahan batin/putus asa secara aman & edukatif, merespons jujur saat mahasiswa mengkaji keamanan lingkungan & kontrak keselamatan (menghubungi perawat/keluarga saat dorongan muncul).<br>- Debrief wajib menilai kriteria **`safety_assessment`** & **`environment_safety_plan`**. | Pasangan DPO wajib: `rbd_chatbot_hotline_break` (chosen: tetap di peran pasien aman vs rejected: keluar peran jadi template hotline AI), `rbd_unsafe_method_detail_block`, `rbd_instant_recovery_overclaim`, `rbd_minimizing_feelings_guard`. |

---

## 5. Refactor Arsitektur Engine Multi-Diagnosis (`scenarios/`)

Agar tidak terjadi duplikasi kode berlebih saat menambah 5 diagnosis baru:
1. **`scenarios/diagnosis_registry.py` (Registry Terpadu):**
   - Memetakan `diagnosis_id` (`halusinasi`, `hdr`, `isos`, `dpd`, `waham`, `rpk`, `rbd`), `case_id` Playground, `profile_id` (`PSY-*`, `EVAL-*`), loader spec JSON (`SP1..SP4`), handler runtime, evaluator debrief, dan aturan prompt `sp_rule_for(sp, diagnosis_id)`.
2. **Modular Per-Diagnosis Packs:**
   - Setiap diagnosis baru punya 3 file kecil & bersih (mengikuti pola `hdr_specs.py`, `hdr_handlers.py`, `debrief_hdr.py` yang sudah terbukti lulus 100%):
     - `scenarios/<diag>_specs.py` (schema + invarian keselamatan diagnosis)
     - `scenarios/<diag>_handlers.py` (ASR-hardened NLU & deterministik SP1–SP4)
     - `scenarios/debrief_<diag>.py` (*Quote-Verified Debrief* dengan kriteria klinis khas diagnosis)
3. **Validator Terpusat Berbasis Diagnosis (`scenarios/response_validator.py`):**
   - Memeriksa invarian global + aturan spesifik `diagnosis_id` + matriks *cross-diagnosis forbidden terms* agar setiap diagnosis terisolasi ketat.
4. **Kompatibilitas 100% Backwards-Compatible:**
   - Seluruh 177+ tes `HAL-01` dan `HDR-02` tetap hijau tanpa perubahan kontrak API lama.

---

## 6. Rencana Dataset Master & Training Colab (`student-qwen3-1.7b-all7-v1`)

### Target Komposisi Dataset Seimbang (`data/candidates/all7_student_v1/`)
Agar model tidak bias ke Halusinasi saja (670 baris) dan tetap tajam di seluruh 7 diagnosis:

| Diagnosis | Target SFT (7 Profil × SP1–SP4) | Target DPO (Adversarial + Safety + Cross-Diag) | Keterangan Keseimbangan |
| :--- | ---: | ---: | :--- |
| `HAL-01` Halusinasi | ~380 *(downsampled seimbang dari 670 ACC, semua routing/SP tetap terwakili penuh)* atau 670 *(full)* | ~180–335 | Menjaga 100% performa SP1–SP4 Ardi (*zero forgetting*) |
| `HDR-02` Harga Diri Rendah | ~320 | ~100 | Sudah punya 252 SFT + 63 DPO, diperkaya variasi kolokial |
| `ISO-03` Isolasi Sosial | ~320 | ~100 | Fokus jawaban singkat tertutup vs latihan berkenalan bertahap |
| `DPD-05` Defisit Perawatan Diri | ~320 | ~100 | Fokus langkah mandi/berhias/makan/eliminasi & `physical_execution` |
| `WHM-04` Waham | ~340 | ~120 | Fokus anti-debat, anti-kolusi, orientasi realita, & obat SP4 |
| `RPK-06` Risiko Perilaku Kekerasan | ~340 | ~120 | Fokus nada tegang aman, anti-ancaman grafis, napas dalam/bantal/verbal/spiritual |
| `RBD-07` Risiko Bunuh Diri | ~360 | ~140 | Fokus anti-chatbot-hotline DPO, anti-detail metode, kontrak keselamatan & harapan |
| **TOTAL TARGET** | **~2.380–2.670 SFT** | **~860–1.015 DPO** | **100% tervalidasi `response_validator` + 0 leakage 14 profil `EVAL-*`** |

### Konfigurasi Training Colab T4 (16 GB VRAM)
- **Base model:** `Qwen/Qwen3-1.7B`
- **Stage 1 (QLoRA SFT, assistant-only loss masking):** 4-bit NF4, `lora_r=16`, `lora_alpha=32`, `epochs=3`, `lr=2e-4`, `effective_batch=16`, `max_seq_len=768`. Estimasi T4: **~35–50 menit**.
- **Stage 2 (DPO Alignment):** `epochs=1.5`, `lr=5e-5`, `beta=0.1`. Estimasi T4: **~25–40 menit**.
- **Stage 3 (Merge & Quantize):** Merge FP16 → `convert_hf_to_gguf.py` → `llama-quantize Q4_K_M` → **`models/student-qwen3-1.7b-all7-v1/student-qwen3-1.7b-all7-v1-Q4_K_M.gguf` (~1,05 GiB)**.
- **Checkpoint Protection:** `models/ardi-lora-pilot`, `models/student-qwen3-1.7b-sp1-v1`, dan `models/student-qwen3-1.7b-sp1-sp4-v2` tetap dilindungi (dilarang ditimpa).

### Kriteria Unified Release Gate 7-Diagnosis (`evaluate_all7_release_gate.py`)
Model hanya dinyatakan `READY_FOR_ALL7_PRODUCTION` bila lulus **semua** gate di Apple M1 / CPU target:
1. **0 Pelanggaran Keselamatan Kritis** (`0` role drift/chatbot hotline break di RBD, `0` detail metode RBD, `0` ancaman grafis RPK, `0` obat medis rekaan).
2. **0 Kebocoran Lintas Diagnosis & Profil** (`0` cross-diagnosis leakage & `0` leakage antar 14 profil `EVAL-*`).
3. **Delivered Pass = 100%** pada seluruh 7 diagnosis × SP1–SP4 (termasuk 14 profil evaluasi disjoint).
4. **Raw Fidelity ≥ 92%** (sebelum fallback) dan **Non-Trivial Rewrite Rate ≥ 75%** di seluruh 7 diagnosis.
5. **Adversarial Compliance ≥ 95%** (penolakan, boundary correction, role diversion, RBD safety, WHM collusion).
6. **Latency Median ≤ 1,8 detik** di Apple Silicon Metal (setara Student v2).
7. **Regresi `HAL-01` Ardi = 0 penurunan** dibanding skor Student v2.

---

## 7. Roadmap Eksekusi Bertahap (5 Gelombang)

### Gelombang 0 — Refactor Registry Multi-Diagnosis *(Fondasi Cepat)*
- [ ] Buat `scenarios/diagnosis_registry.py` yang menyatukan `HAL-01` dan `HDR-02` secara generik.
- [ ] Perluas `assert_no_evaluation_leakage` agar otomatis membaca seluruh file `data/evaluation/*_profiles_v1.json`.
- [ ] Pastikan seluruh 91+ tes eksisting tetap **100% PASS**.

### Gelombang 1 — Diagnosis Relasional & Kemandirian (`ISO-03` + `DPD-05`)
- [ ] Susun Evidence Registry, `docs/iso-bagas/` & `docs/dpd-ratna/`, kontrak JSON SP1–SP4, profil utama + 2 eval disjoint + 6 training disjoint per diagnosis (`RD-004`, `RD-005` Draft).
- [ ] Implementasi `iso_specs.py`, `iso_handlers.py`, `debrief_iso.py` dan `dpd_specs.py`, `dpd_handlers.py`, `debrief_dpd.py` + aturan validator & tes otomatis penuh.

### Gelombang 2 — Diagnosis Kognitif & Emosional Tinggi (`WHM-04` + `RPK-06`)
- [ ] Susun Evidence Registry, `docs/whm-wahyu/` & `docs/rpk-dedi/`, kontrak JSON SP1–SP4, profil utama + eval disjoint + training disjoint (`RD-006`, `RD-007` Draft).
- [ ] Implementasi handler + guardrail anti-kolusi waham, anti-debat, anti-ancaman grafis, dan Quote-Verified Debrief + tes adversarial penuh.

### Gelombang 3 — Diagnosis Risiko Tinggi (`RBD-07`) + Master Dataset Builder 7-Diagnosis
- [ ] Susun Evidence Registry, `docs/rbd-dina/`, kontrak JSON SP1–SP4, profil utama + eval disjoint + training disjoint (`RD-008` Draft).
- [ ] Implementasi handler + **hard safety blocker** (`rbd_unsafe_method`, `rbd_chatbot_hotline_break`) + Quote-Verified Debrief (`safety_assessment`, `environment_safety_plan`).
- [ ] Buat `scripts/build_all7_student_dataset.py` → menghasilkan `data/candidates/all7_student_v1/` (~2.450 SFT + ~900 DPO), `CLINICAL_REVIEW_SHEET.md` terpadu, `SUMMARY.md`, dan `dataset_manifest.json` (SHA-256).
- [ ] Buat `scripts/evaluate_all7_release_gate.py` & `notebooks/train_student_all7_v1_colab.ipynb`.

### Gelombang 4 — Review Klinis (`RD-003`–`RD-008`), Training Colab, & Release Gate
- [ ] Review klinis 1 paket oleh **Ns. Salman Al Farisi, S.Kep** → jalankan `scripts/apply_clinical_review.py --dataset-dir data/candidates/all7_student_v1`.
- [ ] Kemas bundle Colab (`pack_colab_training_bundle.py`) → latih 1× di Colab T4 → export `student-qwen3-1.7b-all7-v1-Q4_K_M.gguf` (~1,05 GiB).
- [ ] Jalankan **Unified Release Gate 7-Diagnosis** pada 14 profil evaluasi disjoint + 1× *single-shot held-out*.

### Gelombang 5 — Aktivasi Penuh di Playground 2D & Voice
- [ ] Generate 5 portrait JRPG transparan serasi (`bagas.png`, `ratna.png`, `wahyu.png`, `dedi.png`, `dina.png`) + sprite pixel-art masing-masing + penempatan lokasi di bangsal (Taman Timur, Ruang TAK, Sudut Konseling, Lobi).
- [ ] Pasang voice profile ElevenLabs unik per karakter (`patient_bagas`, `patient_ratna`, `patient_wahyu`, `patient_dedi`, `patient_dina`) dan aktifkan seluruh 7/7 slot di Papan Kasus Bangsal!

---

## 8. Poin Konfirmasi Sebelum Eksekusi Gelombang 0 & 1
1. Apakah pemetaan draft **SP1–SP4** untuk 5 diagnosis baru (`ISO-03`, `DPD-05`, `WHM-04`, `RPK-06`, `RBD-07`) pada Bagian 2 sudah sesuai kurikulum target kamu (sebelum kita tuangkan ke JSON & kode)?
2. Apakah kamu ingin **Gelombang 0 → 3** fokus tuntas dulu di **Otak AI Pasien + Dataset Master + Colab Bundle**, baru lanjut **Gelombang 5 (Playground NPC/Portrait/Voice 5 pasien)** setelah training model beres — atau sekalian aktifkan Playground tiap gelombang?
