# Paket Review Klinis & Kalibrasi Dosen: Halusinasi Pendengaran (SP1–SP4)

Status: **ACC Reviewer Klinis (`Ns. Salman Al Farisi, S.Kep`, 1 Desember 2026 — [`RD-002`](../data/evidence/pilot_v1/REVIEW_DECISIONS.md))** untuk simulasi & pilot SP1–SP4 *(validasi/kalibrasi buta eksternal dengan dosen independen tetap tersedia pada Bagian 3 sebelum pemakaian kelas kampus nyata)*.  
Cakupan: Satu diagnosis penuh **Halusinasi Pendengaran — SP1 sampai SP4** (mengikuti keputusan urutan [RD-001](../data/evidence/pilot_v1/REVIEW_DECISIONS.md) & persetujuan [RD-002](../data/evidence/pilot_v1/REVIEW_DECISIONS.md)).  
Catatan etika & klinis: Seluruh pasien (`Ardi`, `Budi`, `Damar`) adalah pasien fiktif sintetis (`original_synthetic`). Aplikasi ini adalah simulator edukasi komunikasi terapeutik, bukan alat diagnosis, resep, atau penilaian kelulusan sumatif.

---

## 1. Daftar Dokumen yang Perlu Ditinjau

| Stasiun | `skill_id` | Spesifikasi | Pemetaan Langkah | Rubrik Debrief | Contoh Transkrip | Kontrak JSON |
| --- | --- | --- | --- | --- | --- | --- |
| **SP1** | `menghardik` | [`sp1-ardi/SPEC.md`](sp1-ardi/SPEC.md) | [`sp1-ardi/MAPPING.md`](sp1-ardi/MAPPING.md) | [`sp1-ardi/RUBRIK.md`](sp1-ardi/RUBRIK.md) | [`sp1-ardi/TRANSKRIP_CONTOH.md`](sp1-ardi/TRANSKRIP_CONTOH.md) | [`ardi_sp1_v1.json`](../data/scenarios/ardi_sp1_v1.json) |
| **SP2** | `penggunaan_obat` | [`sp2-ardi/SPEC.md`](sp2-ardi/SPEC.md) | [`sp2-ardi/MAPPING.md`](sp2-ardi/MAPPING.md) | [`sp2-ardi/RUBRIK.md`](sp2-ardi/RUBRIK.md) | [`sp2-ardi/TRANSKRIP_CONTOH.md`](sp2-ardi/TRANSKRIP_CONTOH.md) | [`ardi_sp2_v1.json`](../data/scenarios/ardi_sp2_v1.json) |
| **SP3** | `bercakap_cakap` | [`sp3-ardi/SPEC.md`](sp3-ardi/SPEC.md) | [`sp3-ardi/MAPPING.md`](sp3-ardi/MAPPING.md) | [`sp3-ardi/RUBRIK.md`](sp3-ardi/RUBRIK.md) | [`sp3-ardi/TRANSKRIP_CONTOH.md`](sp3-ardi/TRANSKRIP_CONTOH.md) | [`ardi_sp3_v1.json`](../data/scenarios/ardi_sp3_v1.json) |
| **SP4** | `aktivitas_terjadwal` | [`sp4-ardi/SPEC.md`](sp4-ardi/SPEC.md) | [`sp4-ardi/MAPPING.md`](sp4-ardi/MAPPING.md) | [`sp4-ardi/RUBRIK.md`](sp4-ardi/RUBRIK.md) | [`sp4-ardi/TRANSKRIP_CONTOH.md`](sp4-ardi/TRANSKRIP_CONTOH.md) | [`ardi_sp4_v1.json`](../data/scenarios/ardi_sp4_v1.json) |

Rujukan pendukung:
- Keputusan pemetaan SP & evidence: [`data/evidence/pilot_v1/REVIEW_DECISIONS.md`](../data/evidence/pilot_v1/REVIEW_DECISIONS.md) · [`data/evidence/sp2_sp4_v1/EVIDENCE_SP2_SP4.md`](../data/evidence/sp2_sp4_v1/EVIDENCE_SP2_SP4.md)
- Profil evaluasi disjoint (tidak masuk training): `EVAL-AH-002` (**Budi**) & `EVAL-AH-003` (**Damar**) di `scenarios/demo_runtime.py`.

---

## 2. Keputusan Klinis yang Dimintakan Persetujuan Dosen

1. **Keselarasan isi pengkajian & urutan SP1–SP4 (RD-001):**
   - SP1: Pengkajian pengalaman halusinasi auditori + menghardik.
   - SP2: Pembahasan penggunaan obat teratur (prinsip 6/8 benar).
   - SP3: Latihan mengontrol halusinasi dengan bercakap-cakap.
   - SP4: Eksplorasi aktivitas positif & menyusun jadwal kegiatan sederhana.
2. **Guardrail SP2 obat (`ardi_sp2_v1.json`):**
   - Nama obat medis nyata & dosis mg saat ini **dikunci** (`approved_for_runtime: false` → memicu `scenario_review`). Mohon konfirmasi apakah tetap dikunci atau ingin menetapkan program obat fiktif yang disetujui.
   - Edukasi berbasis **ciri warna & jadwal fiktif** (contoh ilustrasi: merah pagi, biru siang, putih malam — bertanda *ilustrasi fiktif edukasi, bukan nama/dosis klinis*) didukung untuk membantu komunikasi dan *teach-back* tanpa mengarang nama/dosis obat. Mohon tinjau kesesuaiannya dengan praktik pengajaran keperawatan jiwa.
3. **Batas klinis lintas SP:**
   - *Teach-back* (`...begitu ya?`) dipisahkan tegas dari demonstrasi ulang/praktik verbal.
   - Penolakan pasien memberi kredit komunikasi bila dihormati, sementara keterampilan yang belum sempat dicoba berstatus `not_evaluable`.
   - SP2 tidak pernah mengklaim obat sudah diminum atau suara langsung hilang; SP4 selalu menandai `physical_execution = not_evaluable`.

---

## 3. Panduan Kalibrasi Buta Debrief AI vs Dosen (SP1–SP4)

Gunakan lembar rating buta terpadu **SP1–SP4** agar dosen menilai transkrip secara independen sebelum melihat skor AI:

1. Buka file [`data/evaluation/lecturer_calibration_template_sp1_sp4_v1.json`](../data/evaluation/lecturer_calibration_template_sp1_sp4_v1.json) (berisi transkrip uji SP1–SP4).
   - Untuk kalibrasi khusus SP1 saja, tersedia pula [`data/evaluation/lecturer_calibration_template_v1.json`](../data/evaluation/lecturer_calibration_template_v1.json).
2. Salin file tersebut (mis. menjadi `lecturer_rated_sp1_sp4.json`) lalu isi setiap field `lecturer_ratings` sesuai `valid_statuses` tanpa melihat hasil AI terlebih dahulu. Tambahkan catatan kualitatif pada `lecturer_notes` bila ada kriteria yang perlu direvisi.
3. Jalankan skrip pembanding untuk menghitung *Exact Agreement*, *Cohen's Kappa*, daftar ketidakcocokan, dan **jumlah clinical overclaim** (`AI=met` padahal `dosen!=met`):

```bash
python scripts/compare_debrief_vs_lecturer.py \
  --input path/to/lecturer_rated_sp1_sp4.json \
  --output-dir reports/sp1_sp4_calibration_v1
```

4. Tinjau `reports/sp1_sp4_calibration_v1/CALIBRATION_REPORT.md`. Perbaiki klaim keterampilan yang tidak didukung bukti sebelum membuka latihan mandiri.

---

## 4. Meninjau Sesi Mahasiswa di Dashboard Full-Stack (Demo Lokal SP1–SP4)

1. Jalankan server model lokal **`student-qwen3-1.7b-sp1-sp4-v2`** (sudah lulus 7/7 Release Gate SP1–SP4 & ACC `RD-002`) dan server full-stack:
   ```bash
   # Terminal 1 — Local GGUF inference server
   llama-server \
     -m models/student-qwen3-1.7b-sp1-sp4-v2/student-qwen3-1.7b-sp1-sp4-v2-Q4_K_M.gguf \
     --alias student-qwen3-1.7b-sp1-sp4-v2 --port 8081

   # Terminal 2 — Full-Stack Dashboard + Full SP1-SP4 LLM Rewrite
   python3 app_fullstack.py --seed-demo \
     --llm-url http://127.0.0.1:8081 \
     --llm-model student-qwen3-1.7b-sp1-sp4-v2 \
     --llm-sps SP1,SP2,SP3,SP4 \
     --llm-rewrite-sp-core
   ```
2. Masuk sebagai dosen demo (`dosen.salman` / `demo1234`) di `http://127.0.0.1:8780`.
3. Buka kelas, lihat pola kriteria rubrik yang sering terlewat, klik detail percobaan tugas mahasiswa (mode baca-saja), lalu gunakan tombol **Unduh JSON** atau **Unduh Markdown** untuk mengarsipkan transkrip dan debrief terverifikasi.
