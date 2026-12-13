# Keputusan review evidence pilot

## RD-001: Pemetaan SP untuk PsychNurse AI

Tanggal: 13 November 2026
Reviewer: pemilik proyek (perawat), melalui percakapan mentoring.
Status: pemetaan kurikulum diterima untuk rancangan produk; bukan approval seluruh evidence.

Pemetaan yang dipilih:

1. SP1: pengenalan/pengkajian pengalaman halusinasi dan latihan menghardik.
2. SP2: pembahasan penggunaan obat sesuai program dalam skenario.
3. SP3: bercakap-cakap.
4. SP4: aktivitas terjadwal.

Alasan reviewer: obat ditempatkan pada SP2 dengan pertimbangan membantu mengurangi gejala sebelum melanjutkan latihan SP berikutnya. Ini dicatat sebagai pertimbangan klinis reviewer, bukan kesimpulan efektivitas atau kecepatan kerja obat yang dibuktikan oleh evidence pilot.

EV-008 memberi contoh pemetaan sesuai pilihan ini. EV-010 tetap disimpan sebagai variasi rujukan; tidak dihapus atau dianggap salah hanya karena produk memilih urutan lain. Pilihan ini tidak menjadikan pemetaan tersebut standar nasional universal.

## Implikasi rancangan yang harus dipertahankan

- Selesai membahas SP2 bukan bukti obat telah diminum atau gejala berkurang.
- Perubahan gejala setelah pemberian obat memerlukan fakta/peristiwa dan waktu simulasi yang eksplisit serta review; tidak dipicu otomatis oleh perpindahan sesi.
- Nama, dosis, dan program obat hanya berasal dari skenario yang direview. Model tidak meresepkan atau mengubah program.
- Trust/distress/openness adalah heuristik interaksi dan tidak diperlakukan sebagai ukuran langsung efek farmakologis.
- Tidak otomatis mewajibkan suara hilang sebelum SP3/SP4. Prasyarat kesiapan latihan perlu ditetapkan dalam skenario yang direview.

Izin sumber, verifikasi rujukan asal, dan approval evidence untuk generasi tetap belum selesai. File evidence tetap pending; keputusan ini hanya menyelesaikan pilihan pemetaan SP.

---

## RD-002: Persetujuan (ACC) Paket SP1–SP4, Profil Evaluasi, & Dataset Student v2

Tanggal: 1 Desember 2026
Reviewer: **Ns. Salman Al Farisi, S.Kep** (pemilik proyek / reviewer klinis keperawatan jiwa).
Status: **Disetujui (`approved_by_clinical_reviewer`)** untuk simulasi edukasi & pilot SP1–SP4; validasi klinis independen oleh dosen eksternal tetap dicatat terpisah sesuai PRD Bagian 2.

Cakupan yang disetujui:

1. **Spesifikasi, pemetaan, rubrik, dan contoh transkrip SP1–SP4** (`docs/sp1-ardi/` sampai `docs/sp4-ardi/` serta kontrak `data/scenarios/ardi_sp1_v1.json` sampai `ardi_sp4_v1.json`).
2. **Guardrail SP2 penggunaan obat:** nama obat medis nyata & dosis mg **tetap dikunci** (`approved_for_runtime: false` → memicu `scenario_review`); edukasi berbasis **ciri warna & jadwal fiktif** (`merah pagi, biru siang, putih malam`, bertanda ilustrasi edukasi fiktif) disetujui untuk latihan komunikasi & *teach-back*.
3. **Batas klinis lintas SP dipertahankan:** *teach-back* terpisah dari praktik verbal, penolakan pasien yang dihormati mendapat kredit komunikasi dengan keterampilan `not_evaluable`, diskusi SP2 tidak pernah berarti obat sudah diminum atau suara langsung hilang, dan SP4 selalu menetapkan `physical_execution = not_evaluable`.
4. **Profil evaluasi disjoint** `EVAL-AH-002` (**Budi**) & `EVAL-AH-003` (**Damar**) di `data/evaluation/simulator_profiles_v1.json` disetujui khusus evaluasi (`evaluation_only_never_training`).
5. **Dataset & Model Student v2 (`student-qwen3-1.7b-sp1-sp4-v2`):** dataset `670 SFT + 335 DPO` (`data/candidates/sp1_sp4_student_v2/`) disetujui, lolos Release Gate lokal Apple M1 **7/7 PASS** (`READY_FOR_SP2_SP4_PRODUCTION_AND_HELD_OUT`), dan terverifikasi pada evaluasi final 1× *single-shot* (`reports/sp2_sp4_final_held_out_v2/FINAL_EVALUATION_REPORT_SP1_SP4.md`).

---

## RD-003 (Draft — Menunggu ACC Klinis): Pemetaan SP1–SP4 Diagnosis ke-2 Harga Diri Rendah (`HDR-02`)

Tanggal usulan: 6 Desember 2026  
Reviewer target: **Ns. Salman Al Farisi, S.Kep**  
Status: **Draft (`draft_pending_clinical_review`)** — menunggu review dan persetujuan klinis sebelum training final Student v3.

Pemetaan SP yang diusulkan untuk **Harga Diri Rendah Kronis (SDKI `D.0086` / SLKI `L.09069` / SIKI `I.09308` Promosi Harga Diri)**:

1. **SP1 (`hdr_identifikasi_latih1`):** Pengkajian penilaian diri negatif & perasaan, identifikasi kemampuan dan aspek positif yang masih dimiliki, memilih dan melatih kemampuan ke-1 (**merapikan tempat tidur / melipat selimut**), pujian realistis, evaluasi perasaan, dan rencana jadwal harian.
2. **SP2 (`hdr_latih_kemampuan2`):** Evaluasi jadwal kemampuan ke-1, memilih dan melatih kemampuan ke-2 (**menyapu ringan / merapikan meja ruang aktivitas**), pujian realistis, evaluasi perasaan, dan pembaruan rencana jadwal.
3. **SP3 (`hdr_latih_kemampuan3`):** Evaluasi jadwal kemampuan ke-1 & ke-2, memilih dan melatih kemampuan ke-3 (**mencuci gelas/piring sendiri atau merapikan alat makan**), penguatan positif realistis, evaluasi perasaan, dan pembaruan jadwal.
4. **SP4 (`hdr_latih_kemampuan4`):** Evaluasi jadwal keseluruhan, memilih dan melatih kemampuan ke-4 (**menulis catatan harian atau menyapa & berbincang ringan dengan teman sekamar/perawat**), diskusi manfaat menjaga kegiatan positif, dan penyusunan rencana mandiri.

### Profil Fiktif & Batas Klinis `HDR-02`
- **Profil pengembangan utama:** `PSY-HDR-001` (**Sari**, perempuan, 27 tahun, `original_synthetic`).
- **Profil evaluasi disjoint (`evaluation_only_never_training`):** `EVAL-HDR-002` (**Lina**, 30 tahun) dan `EVAL-HDR-003` (**Fajar**, 25 tahun).
- **Profil training tambahan (`hdr_training_profiles_v1.json`):** `TRAIN-HDR-101..106` (**Nadia**, **Bayu**, **Wulan**, **Rizki**, **Intan**, **Yusuf**) — 100% disjoint dari seluruh profil Halusinasi (`HAL-01`) dan profil evaluasi HDR.
- **Invarian keras:** Latihan verbal & kesepakatan jadwal berstatus `discussed_not_performed` (`physical_execution = not_evaluable`); tidak pernah mengklaim harga diri langsung pulih 100% setelah satu latihan; penolakan saat `openness <= 30` wajib dihormati; nama/dosis obat medis tetap dikunci (`scenario_review`); tidak ada ide menyakiti diri/orang lain pada kasus non-RBD ini (`denied_by_patient_in_scenario`).
