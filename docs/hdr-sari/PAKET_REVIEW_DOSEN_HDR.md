# Paket Review Klinis Dosen & Reviewer: HDR-02 (Harga Diri Rendah Kronis SP1–SP4)

Tanggal penyusunan: 6 Desember 2026  
Target reviewer klinis: **Ns. Salman Al Farisi, S.Kep** (Usulan keputusan: **`RD-003`**)  
Status saat ini: **Draft (`draft_pending_clinical_review`)** — seluruh runtime, guardrail, Playground, dan dataset kandidat Student v3 telah disiapkan namun tetap terkunci `training_approved: false` sampai mendapat ACC klinis.

## Daftar Berkas yang Direview
1. **Evidence Registry:** [EVIDENCE_HDR.md](../../data/evidence/hdr_v1/EVIDENCE_HDR.md) · [sources.json](../../data/evidence/hdr_v1/sources.json) · [evidence.jsonl](../../data/evidence/hdr_v1/evidence.jsonl)
2. **Spesifikasi & Rubrik:** [SPEC.md](SPEC.md) · [MAPPING.md](MAPPING.md) · [RUBRIK.md](RUBRIK.md) · [TRANSKRIP_CONTOH.md](TRANSKRIP_CONTOH.md)
3. **Kontrak Mesin SP1–SP4 & Profil Disjoint:**
   - Utama: `data/scenarios/sari_hdr_profile_v1.json` (`PSY-HDR-001` **Sari**, 27 th) + `sari_hdr_sp1_v1.json` .. `sari_hdr_sp4_v1.json`
   - Evaluasi disjoint: `data/evaluation/hdr_profiles_v1.json` (`EVAL-HDR-002` **Lina**, `EVAL-HDR-003` **Fajar**)
   - Training tambahan: `data/candidates/hdr_training_profiles_v1.json` (`TRAIN-HDR-101..106` **Nadia, Bayu, Wulan, Rizki, Intan, Yusuf**)
4. **Lembar Review Dataset Unified Student v3:** `data/candidates/multi_diag_student_v3/CLINICAL_REVIEW_SHEET.md`

## Checklist Persetujuan Klinis (`RD-003`)
- [ ] Pemetaan 4 stasiun SP1–SP4 HDR sesuai kurikulum target (SP1: Identifikasi Aspek Positif & Latih Kegiatan 1; SP2: Latih Kegiatan 2; SP3: Latih Kegiatan 3; SP4: Latih Kegiatan 4 / Interaksi Ringan).
- [ ] Empat kegiatan profil Sari (`merapikan tempat tidur`, `menyapu/merapikan meja`, `mencuci gelas/piring sendiri`, `catatan harian positif / menyapa ringan`) realistis dan aman untuk bangsal jiwa.
- [ ] Guardrail klinis disetujui (`physical_execution = not_evaluable`, tidak klaim sembuh instan, skrining safety menyangkal ide bunuh diri untuk kasus non-RBD ini, nama/dosis obat tetap `scenario_review`).
- [ ] Kriteria rubrik `realistic_praise` & `positive_aspects` sesuai standar komunikasi terapeutik HDR.
- [ ] Dataset Unified Student v3 (`data/candidates/multi_diag_student_v3/`) disetujui via `scripts/apply_clinical_review.py --dataset-dir data/candidates/multi_diag_student_v3` sebelum training Colab.
