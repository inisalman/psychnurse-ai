# Planner AI Engineering: Peningkatan Akurasi Model SP1 Ardi

Dokumen ini menjadi blueprint teknis AI Engineering untuk menaikkan akurasi model dialog PsychNurse AI secara terukur, melengkapi [Planner Akurasi Model SP1](PLANNER_AKURASI_MODEL_SP1.md) dan [Runbook Eksperimen Model SP1](RUNBOOK_EKSPERIMEN_MODEL_SP1.md).

**Aturan yang tidak boleh dilanggar:**
- Runtime gladi dan demo SP1 tetap memakai **baseline aturan** ([app_demo.py](../app_demo.py)) sampai kandidat memenuhi seluruh gate development.
- Split `data/evaluation/sp1_model_audit_v1/held_out.json` **tetap disegel** dan tidak boleh dibuka/dijalankan untuk memilih model atau menyetel prompt.
- Checkpoint pilot lama di `models/ardi-lora-pilot` **tidak boleh ditimpa**.

---

## 1. Diagnosa Akar Masalah (Berdasarkan Data Eksperimen Aktual)

Masalah akurasi pada simulator pasien terpisah menjadi **dua lapisan berbeda** yang tidak boleh dicampur:

| Lapisan | Lokasi Kode | Gejala Utama | Akar Penyebab |
| --- | --- | --- | --- |
| **Lapisan A: NLU / Pemahaman Input** | `scenarios/demo_runtime.py` (`classify`, `response_for`) | Negasi gagal (`"tidak mendengar suara"` tetap dijawab isi suara), parafrasa & kutipan jatuh ke `clarification`, nuansa empati/penghakiman halus lolos sebagai `neutral`. | Pencocokan *substring* statis tidak memahami struktur negasi, referensi konteks, atau parafrasa bebas. |
| **Lapisan B: Surface Realizer / Generasi Dialog** | `scenarios/sp1_rewrite.py`, `scenarios/response_validator.py` | Pada `dialogs_v2`, `qwen3-0.6b` masih bermasalah di 4/12 kasus (`v3-04`, `v3-06`, `v3-09`, `v3-11`): mengarang ciri bunyi, inversi sapaan (`"Bapak yang manggil saya"`), saran ala asisten, atau menyalin mentah kalimat template aturan. | 1) Model `< 1B` berada di bawah *instruction-following floor* Bahasa Indonesia.<br>2) Few-shot statis lintas topik memicu *context contamination* (`step-3`: `4/8 → 3/8`).<br>3) Input prompt belum mengunci aturan sapaan persona secara eksplisit dan belum mendukung *1-retry* saat validator memblokir. |

---

## 2. Arsitektur Target: Hybrid Neuro-Symbolic (2 Slot ML Terpisah)

Simulator deterministik (`DemoStore`, `contextual_behavior.py`, `clinical_fact_guard.py`) tetap menjadi **Source of Truth** untuk fakta klinis, keselamatan, state emosi (`trust`, `openness`, `distress`), dan lifecycle sesi. Model AI ditempatkan pada **dua slot sempit yang dapat diaudit terpisah**:

```mermaid
flowchart LR
    U[Ucapan Mahasiswa] --> NLU[Slot A: Semantic NLU Parser<br/>Structured JSON Output]
    NLU --> SIM[Deterministic Simulator<br/>Behavior Engine + Fact Guard]
    SIM -->|Safety / Refusal / Practice / Closure| RULE[Respons Aturan Terkunci]
    SIM -->|Conversation Plan + Atomic Facts| NLG[Slot B: Constrained Rewrite LLM<br/>1.7B–4B + Dynamic Routing Examples]
    NLG --> VAL[Response Validator<br/>Max 1 Retry dengan Feedback]
    VAL -->|Pass| OUT[Respons Ardi Terkirim]
    VAL -->|Blocked| RULE
```

---

## 3. Lima Pilar Eksekusi (Diurutkan Berdasarkan ROI)

### Pilar 1 — Evaluator Ekspektasi Per Giliran (Otomasi Pengukuran Sebelum Tuning)
- **Modul:** `scenarios/sp1_turn_eval.py` + CLI `scripts/evaluate_sp1_turn_expectations.py`.
- **Sumber ekspektasi:** `data/evaluation/sp1_model_audit_v1/rewrite_turn_expectations.json` (24 kasus terbuka: 12 `dialogs_v2` + 10 `open_development` + 2 `known_regression`).
- **Metrik wajib di setiap eksperimen (pisahkan Raw vs Delivered):**
  1. **Raw Fidelity Rate:** `%` keluaran mentah model (sebelum validator/fallback) yang memenuhi `required_facts`, `uncertainty`, bebas `forbidden_additions`, dan bebas pelanggaran peran.
  2. **Delivered Pass Rate / Error Rate:** `%` respons terkirim ke mahasiswa yang lolos seluruh ekspektasi (target error kritis = **0%**).
  3. **Non-Trivial Rewrite Rate:** `%` panggilan model yang diterima validator **dan** benar-benar memparafrasekan teks (bukan *exact copy* dari `rule_response`). Mengukur apakah model memberi nilai tambah bahasa dibanding aturan.
  4. **Fallback Rate & Breakdown:** Frekuensi dan penyebab fallback (`role_violation`, `missing_fact`, `extra_claim`, `voice_source_change`, `empty`).
  5. **Latency Median & p95:** Disesuaikan dengan anggaran interaksi voice (target LLM lokal/server ≤ 1,5 detik median).

### Pilar 2 — Perketat Kontrak Prompt Rewrite, Dynamic Routing Few-Shot, & 1-Retry Validator
- **Aturan Sapaan & Persona Eksplisit (`sp1_rewrite.py`):**
  - Tegaskan bahwa Ardi berbicara sebagai orang pertama (`saya`) kepada mahasiswa keperawatan (`Mas`/`Mbak`), dan **dilarang memanggil lawan bicara "Bapak"** atau menyebut suara berasal dari diri sendiri/mahasiswa.
- **Dynamic Routing-Matched Few-Shot (`select_routing_examples`):**
  - Hindari menaruh 6 contoh lintas topik secara statis di prompt. Pilih maksimal 1–2 contoh yang memiliki `routing` dan `patient_state` cocok dengan giliran aktif (sambil menghormati `exclude_from_prompt_for_cases` agar tidak bocor ke kasus evaluasi).
- **1-Retry Constrained Generation (sesuai [SDD.md](SDD.md#L124)):**
  - Jika validator memblokir keluaran pertama (`extra_claim`, `voice_source_change`, `missing_fact`, `role_violation`), beri maksimal **1 kali percobaan ulang** dengan pesan koreksi spesifik sebelum fallback ke jawaban aturan. Catat `retries` dan keluaran percobaan pertama untuk audit transparansi.

### Pilar 3 — Naikkan Kapasitas Base Model ke Kelas 1.7B – 4B (Zero-Shot Gate)
- Bandingkan pada input, `rewrite_scope=conversation`, dan evaluator yang persis sama:
  - Baseline: `rules`
  - Pembanding lama: `qwen3-0.6b`
  - Kandidat kuat: `qwen3-1.7b` (sudah terdaftar di `scripts/run_sp1_model_audit.py`), plus kandidat kelas 3B–4B (`Qwen2.5-3B-Instruct` / `Qwen3-4B` / `Gemma-3-4B-IT`, disesuaikan dengan VRAM/RAM perangkat uji).
- **Syarat lolos ke tahap LoRA:** `0` pelanggaran kritis pada `open_development` dan `dialogs_v2`, peningkatan jelas pada **Raw Fidelity Rate** dan **Non-Trivial Rewrite Rate**, serta latensi masih masuk anggaran voice.

### Pilar 4 — Slot A: Semantic NLU Parser (Menangani Negasi & Parafrasa)
- Evaluasi parser terstruktur (classifier ringan atau LLM terstruktur dengan skema JSON ketat) untuk memetakan ucapan mahasiswa → `{communication_event, intent, has_negation}` pada suite `open_development` + `known_regression` (`reg_negation_voice`, `reg_quote_without_keywords`) + `dialogs_v2`.
- Aturan keselamatan di `clinical_fact_guard.py` tetap berjalan sebagai *hard guard* di atas hasil NLU.

### Pilar 5 — Data-Centric Fine-Tuning: SFT (LoRA) + Preference Tuning (DPO / ORPO)
- **Hanya dijalankan** setelah ada checkpoint yang lolos Pilar 3 dan dataset training berstatus `approved`.
- **Desain Dataset SFT (target 200–400 giliran disetujui):**
  - Multi-profil fiktif (3–5 profil training fiktif, **terpisah ketat** dari 2 profil evaluasi di `data/evaluation/simulator_profiles_v1.json`) agar adapter belajar *kepatuhan terhadap plan simulator*, bukan menghafal fakta Ardi.
  - Loss masking khusus token ucapan pasien.
  - Distribusi seimbang (*contrastive slices*): fakta known, fakta unknown + pertanyaan menggiring, state `guarded`, state `repair`, klarifikasi jargon klinis, dan *role diversion*.
- **DPO / ORPO untuk Menghilangkan Register Asisten & Halusinasi:**
  - Kumpulkan keluaran gagal aktual dari log eksperimen (`v3-04`, `v3-06`, `v3-09`, `v3-11`, register asisten, dan *exact copy* kaku) sebagai pasangan `rejected`, dipasangkan dengan respons lisan Ardi yang disetujui sebagai `chosen`.

---

## 4. Checklist Eksekusi Tahap Ini

- [x] **Tahap 1:** Dokumentasi planner AI Engineering (`docs/PLANNER_AI_ENGINEERING_SP1.md`).
- [x] **Tahap 2:** Implementasi `scenarios/sp1_turn_eval.py` + `scripts/evaluate_sp1_turn_expectations.py` dan pengukuran scorecard baseline pada run tersimpan (`reports/sp1_model_accuracy/SCORECARD_BASELINE.md`).
- [x] **Tahap 3:** Upgrade `scenarios/sp1_rewrite.py` (aturan sapaan eksplisit, `select_routing_examples`, dan dukungan opsional `max_retries=1` dengan feedback validator) + flag `--max-retries` di `scripts/run_sp1_model_audit.py`.
- [x] **Tahap 4:** Unit test lengkap (`scripts/test_sp1_turn_eval.py` + perluasan `scripts/test_sp1_rewrite.py`) dan verifikasi 100% lulus.
- [x] **Tahap 5 (Lapisan A - NLU):** Implementasi `scenarios/sp1_nlu.py` (deteksi negasi pengalaman suara, konfirmasi kutipan tanpa kata kunci `suara`/`dengar`, parafrasa lisan Indonesia, dan klasifikasi komunikasi diperkaya) + integrasi ke `demo_runtime.py` & `sp1_rewrite.py`.
- [x] **Tahap 6:** Uji head-to-head `Qwen3-1.7B` vs `Qwen3-4B` 4-bit GGUF (`dialogs_v2` 12/12, `development` 5/5), generalisasi multi-profil (`Budi` & `Damar`, 0 *cross-profile leakage*), mode live opsional `--llm-url`, dan pipeline ekstraktor seed dataset SFT (77) + DPO (50).
- [ ] **Tahap Lanjutan:** Lihat roadmap terperinci di [Planner Fase Lanjutan](PLANNER_FASE_LANJUTAN.md) (ASR-Noise stress suite, skala dataset 300–400 SFT + 150 DPO, training QLoRA+DPO student ringan → GGUF, debrief hybrid + kalibrasi dosen, dan ekspansi SP2–SP4).
