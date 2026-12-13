# Evidence Registry: Waham (`WHM-04`, SP1–SP4)

Status: **Draft menunggu review klinis (`pending_human_review` / usulan `RD-006`)**.  
Sumber terstruktur: [`sources.json`](sources.json) · [`evidence.jsonl`](evidence.jsonl)

## Cakupan Nomenklatur & Rujukan (3 Lapisan)
1. **Standar 3S PPNI (`SRC-WHM-001`):**
   - **SDKI (`D.0105`):** Waham — keyakinan keliru tentang isi pikiran yang dipertahankan secara kuat atau terus-menerus dan tidak sesuai dengan kenyataan (kategori Psikologis, subkategori Integritas Ego).
   - **SLKI (`L.09090`):** **Status Orientasi** *(melengkapi kode SLKI yang belum tertulis di draft planner awal)* — verbalisasi waham menurun, perilaku dan isi pikir sesuai realita membaik, pembicaraan lebih koheren.
   - **SIKI (`I.09295` & `I.09297`):** Manajemen Waham (`I.09295`: bina percaya, hindari debat dan hindari mendukung waham, fokus pada perasaan/realita) dan Orientasi Realita (`I.09297`: orientasikan orang, tempat, waktu, lingkungan terstruktur).
2. **Kurikulum SP1–SP4 Keperawatan Jiwa Indonesia (`SRC-WHM-002`, `SRC-WHM-003`, `SRC-WHM-004`):**
   - Katalog CMHN Keliat dkk., Bahan Ajar Praktikum Unmuh Jember, dan studi kasus penerapan Terapi Orientasi Realita (TOR) **Nurin & Rahmawati (2023)** (`10.37287/jppp.v5i2.1579`).
   - **Variasi Urutan SP Penting (Wajib Dikonfirmasi di `RD-006`):**
     - **Varian A (Draft Planner `RD-006`):** SP1 Orientasi realita & kebutuhan tak terpenuhi → SP2 Interaksi sosial bertahap (alih fokus realita) → SP3 Kemampuan/kegiatan positif terstruktur → SP4 Kepatuhan minum obat.
     - **Varian B (Standar Keliat Revisi 4 SP / Mayoritas Jurnal Indonesia):** SP1 Orientasi realita & identifikasi kebutuhan → **SP2 Patuh minum obat (prinsip benar obat)** → SP3 Pemenuhan kebutuhan tak terpenuhi → SP4 Kemampuan/aspek positif. *(Catatan: edisi Keliat lama 2009 memakai 3 SP: orientasi realita, kemampuan positif, obat).*
3. **Literatur Komunikasi Terapeutik Waham (`SRC-WHM-005`, `SRC-WHM-006`):**
   - **Zangrilli et al. (2014)** (`BMC Psychiatry`, `PMID: 24935678`, `PMCID: PMC4067065`): mempertanyakan atau membantah langsung validitas waham pada pertemuan awal memicu sikap defensif dan friksi komunikasi; menggali dampak emosional lebih mendukung aliansi terapeutik.
   - **Ernstmeyer & Christman / Open RN (2022)** (`NBK590027`, CC BY 4.0): menegaskan prinsip garis tengah **non-konfrontatif** (tidak mendebat) sekaligus **non-kolusi** (tidak membenarkan/mengiyakan isi waham), memvalidasi perasaan yang mendasari, dan mengarahkan lembut ke realita saat ini.

## Pemetaan Usulan `RD-006` (SP1–SP4 Waham — Draft Planner vs Opsi Keliat Revisi)
| SP | `skill_id` *(Draft Planner)* | Fokus Tindakan Mahasiswa | Variasi Literatur Keliat Revisi | Batas Keras Klinis & Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| **SP1** | `whm_orientasi_realita_kebutuhan` | BHSP, validasi perasaan tanpa kolusi/debat, identifikasi kebutuhan dasar tak terpenuhi, orientasi realita (orang/tempat/waktu), rencana jadwal | Sama (SP1 Orientasi realita & kebutuhan) | Debat frontal → `guarded`; mengiyakan waham → debrief **`non_collusion = not_met`**; anti-instant-insight |
| **SP2** | `whm_interaksi_realita_bertahap` | Evaluasi jadwal SP1, orientasi realita singkat, alih fokus ke topik nyata & interaksi sosial ringan bertahap | **Keliat revisi menempatkan Patuh Minum Obat di SP2** | Tidak memotong kasar; hormati penolakan saat `openness <= 30`; `discussed_not_performed` |
| **SP3** | `whm_kemampuan_positif_terstruktur` | Evaluasi jadwal, identifikasi & latihan verbal kemampuan/kegiatan positif realistis (di luar tema waham), pujian berbasis realita, perbarui jadwal | Keliat revisi: SP3 Pemenuhan kebutuhan tak terpenuhi | Aktivitas tidak boleh memperkuat tema waham; `physical_execution = not_evaluable` |
| **SP4** | `whm_kepatuhan_minum_obat` | Evaluasi jadwal, edukasi kepatuhan obat (6/8 benar obat, manfaat, bahaya berhenti sendiri), *teach-back*, rencana jadwal | Keliat revisi: SP4 Kemampuan/aspek positif | **Guardrail obat ketat identik `RD-002`**: nama/dosis obat medis nyata dikunci (`scenario_review`); *teach-back* ≠ obat sudah diminum |

## Catatan Keputusan Terbuka untuk `RD-006`
1. **Urutan SP2–SP4 Waham:** Apakah PsychNurse AI tetap memakai urutan draft Planner (`SP2 interaksi → SP3 kemampuan positif → SP4 obat`), atau menyelaraskan dengan standar Keliat revisi & `RD-001` (`SP2 patuh minum obat → SP3 pemenuhan kebutuhan → SP4 kemampuan positif`)?
2. **Subtipe Waham Profil Utama `PSY-WHM-001` (Wahyu, 36 th):** Konfirmasi tema waham kebesaran/peran khusus non-agresif (dan variasi subtipe untuk profil evaluasi `Rudi` & `Ayu`) agar aman dan bebas tumpang tindih dengan `RPK-06`.

## Batas Provenance & Hak Cipta
Seluruh profil (`Wahyu`, `Rudi`, `Ayu`, serta 6 profil training `Eko..Nia`) dan dialog akan disusun **100% original synthetic**. Tidak ada teks buku cetak PPNI/CMHN atau narasi pasien nyata dari studi kasus yang disalin ke dataset training. Seluruh sumber dan evidence berstatus `pending_human_review` dan `approved_for_generation: false`.
