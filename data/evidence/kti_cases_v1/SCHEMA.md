# Skema Dataset `kti_cases_v1`

Dataset referensi kasus nyata dari Karya Tulis Ilmiah (KTI) DIII Keperawatan Poltekkes Kemenkes Jakarta I.
Setiap KTI berisi satu kasus asuhan keperawatan jiwa (pengkajian → diagnosis → rencana → SP → evaluasi).

Sumber teks: OCR (macOS Vision) dari PDF hasil scan, disimpan lokal di `data/raw/kti_v1/*.txt`
(tidak di-commit; `data/raw/` ada di `.gitignore`). Penanda halaman `===== PAGE n =====` = nomor halaman PDF.

## Tata kelola

- Kasus pasien nyata dengan identitas inisial. **Jangan** salin nomor rekam medis (No.CM), nama keluarga,
  alamat, atau tanggal lahir. Nama mahasiswa penulis, institusi, dan RS hanya ada di metadata sumber.
- `training_permission: "not_cleared"` untuk semua record. Dataset ini untuk **referensi desain skenario,
  rubrik, dan evaluasi**, bukan bahan SFT/DPO langsung (lihat PRD §provenance: dialog latih wajib sintetis).
- Teks dialog SP disimpan mendekati verbatim dengan koreksi kesalahan OCR yang jelas
  (`text_normalization: "ocr_corrected"`). Jangan mengarang isi yang tidak terbaca; tandai `"[tidak terbaca]"`.
- Setiap record wajib punya `source_pages` (nomor halaman PDF) agar dapat ditelusuri.

## Struktur folder

```
data/evidence/kti_cases_v1/
  SCHEMA.md · README.md · sources.json · dataset_manifest.json
  <case_id>/
    case.json             # profil kasus, pengkajian, analisa data, pohon masalah, diagnosis, rencana
    sp_sessions.jsonl     # satu baris per dokumen SP (strategi pelaksanaan) beserta dialog
    progress_notes.jsonl  # satu baris per catatan perkembangan (implementasi + SOAP) per diagnosis per hari
    discussion.json       # ringkasan parafrase BAB IV (pembahasan) & BAB V (kesimpulan/saran)
```

## `case.json`

```json
{
  "case_id": "KTI-ISO-01",
  "source_id": "SRC-KTI-001",
  "record_type": "kti_case",
  "client": {"initial": "Tn. D", "sex": "L", "age": 25, "marital_status": "...", "education": "...",
             "occupation": "...", "religion": "...", "ward": "Sadewa", "admission_context": "..."},
  "primary_diagnosis": {"label_kti": "Isolasi Sosial", "project_code": "ISO-03", "sdki": "D.0121"},
  "nursing_diagnoses_prioritized": ["Isolasi Sosial", "Harga Diri Rendah Kronis", "..."],
  "medical_diagnosis": "...",
  "assessment": {
    "reason_for_admission": "...",
    "predisposing_factors": {"past_mental_illness": "...", "previous_treatment": "...", "trauma": [...],
                             "family_history": "...", "unpleasant_experience": "..."},
    "precipitating_factors": "...",
    "physical": {"vital_signs": {...}, "height_weight": "...", "complaints": "..."},
    "psychosocial": {"genogram_summary": "...", "self_concept": {"body_image": "...", "identity": "...",
                     "role": "...", "ideal": "...", "self_esteem": "..."},
                     "social_relations": {"significant_other": "...", "group_participation": "...",
                     "barriers": "..."}, "spiritual": {"values_beliefs": "...", "worship": "..."}},
    "mental_status": {"appearance": "...", "speech": "...", "motor_activity": "...", "mood": "...",
                      "affect": "...", "interaction": "...", "perception": "...", "thought_process": "...",
                      "thought_content": "...", "consciousness": "...", "memory": "...",
                      "concentration_calculation": "...", "judgment": "...", "insight": "..."},
    "discharge_needs": {"eating": "...", "bathing": "...", "dressing": "...", "elimination": "...",
                        "sleep": "...", "medication": "...", "health_maintenance": "...", "activities": "..."},
    "coping_mechanism": {"adaptive": [...], "maladaptive": [...]},
    "psychosocial_environmental_problems": [...],
    "knowledge_deficits": [...],
    "medical_therapy_as_documented": [...]
  },
  "data_analysis": [{"problem": "...", "subjective": ["..."], "objective": ["..."]}],
  "problem_tree": {"effect": ["..."], "core_problem": "...", "causa": ["..."]},
  "care_plan": [{"diagnosis": "...", "goals": ["TUM/TUK ..."], "evaluation_criteria": ["..."],
                 "interventions": ["..."], "rationale": ["..."]}],
  "source_pages": {"case_narrative_bab3": [38, 51], "assessment_form": [83, 98], "care_plan": [99, 109]},
  "ocr_quality": "good|fair|poor",
  "notes": "...",
  "review_status": "pending_human_review",
  "training_permission": "not_cleared"
}
```

Field yang tidak ada di KTI diisi `null` (jangan dihapus). Daftar boleh kosong.

## `sp_sessions.jsonl` (1 baris = 1 dokumen SP unik; duplikat halaman cukup sekali, catat semua halaman)

```json
{
  "record_id": "KTI-ISO-01-ISO-SP1",
  "case_id": "KTI-ISO-01",
  "diagnosis": "Isolasi Sosial",
  "project_code": "ISO-03",
  "sp_number": 1,
  "sp_title": "Mengidentifikasi penyebab isolasi sosial, ... berkenalan dengan 1 orang",
  "client_condition": "...",
  "nursing_diagnosis_text": "...",
  "objectives": ["Klien dapat menyebutkan penyebab isolasi sosial", "..."],
  "actions": ["Mengidentifikasi penyebab ...", "..."],
  "turns": [
    {"idx": 0, "phase": "orientasi", "subphase": "salam_terapeutik", "speaker": "perawat", "text": "..."},
    {"idx": 1, "phase": "orientasi", "subphase": "evaluasi_validasi", "speaker": "klien", "text": "..."}
  ],
  "contract": {"topic": "...", "place": "...", "duration": "...", "goal": "..."},
  "termination": {"subjective_eval": "...", "objective_eval": "...", "follow_up_plan": "...",
                  "next_contract": "..."},
  "is_template_script": true,
  "source_pages": [110, 111, 112, 113, 114],
  "ocr_quality": "good|fair|poor",
  "text_normalization": "ocr_corrected",
  "review_status": "pending_human_review",
  "training_permission": "not_cleared"
}
```

- `phase` ∈ `orientasi | kerja | terminasi`. `subphase` (opsional) ∈ `salam_terapeutik | evaluasi_validasi |
  kontrak | kerja | evaluasi_subjektif | evaluasi_objektif | rencana_tindak_lanjut | kontrak_yad`.
- `speaker` ∈ `perawat | klien`. Banyak SP KTI hanya menulis ucapan perawat; jangan mengarang respons klien.
- `is_template_script: true` bila SP adalah naskah rencana (bukan transkrip interaksi nyata).
- SP untuk diagnosis sekunder (mis. Halusinasi, HDR, RPK) tetap dimasukkan dengan `diagnosis` masing-masing.
- `project_code`: HAL-01 Halusinasi, HDR-02 Harga Diri Rendah, ISO-03 Isolasi Sosial, WHM-04 Waham,
  DPD-05 Defisit Perawatan Diri, RPK-06 Risiko Perilaku Kekerasan, RBD-07 Risiko Bunuh Diri; selain itu `null`.

## `progress_notes.jsonl`

```json
{
  "record_id": "KTI-ISO-01-PN-01",
  "case_id": "KTI-ISO-01",
  "day_index": 1,
  "date_as_written": "Senin, 15 April 2019",
  "time": "08.00",
  "diagnosis": "Isolasi Sosial",
  "project_code": "ISO-03",
  "sp_delivered": "SP1",
  "implementation": ["..."],
  "evaluation": {"S": ["..."], "O": ["..."], "A": "...", "P": ["..."]},
  "follow_up_plan": ["..."],
  "source_pages": [139],
  "ocr_quality": "good|fair|poor",
  "review_status": "pending_human_review",
  "training_permission": "not_cleared"
}
```

## `discussion.json`

```json
{
  "case_id": "KTI-ISO-01",
  "by_stage": {
    "assessment": {"theory_vs_case_gaps": ["..."], "supporting_factors": ["..."], "inhibiting_factors": ["..."], "solutions": ["..."]},
    "diagnosis": {...}, "planning": {...}, "implementation": {...}, "evaluation": {...}
  },
  "conclusions": ["..."],
  "recommendations": ["..."],
  "simulation_relevant_insights": ["Temuan yang berguna untuk desain pasien virtual/rubrik PsychNurse"],
  "source_pages": {"bab4": [52, 76], "bab5": [77, 79]},
  "text_normalization": "paraphrase",
  "review_status": "pending_human_review",
  "training_permission": "not_cleared"
}
```
