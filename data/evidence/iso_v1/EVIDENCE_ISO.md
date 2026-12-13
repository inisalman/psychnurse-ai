# Evidence Registry: Isolasi Sosial (`ISO-03`, SP1–SP4)

Status: **Draft menunggu review klinis (`pending_human_review` / usulan `RD-004`)**.  
Sumber terstruktur: [`sources.json`](sources.json) · [`evidence.jsonl`](evidence.jsonl)

## Cakupan Nomenklatur & Rujukan (3 Lapisan)
1. **Standar 3S PPNI (`SRC-ISO-001`):**
   - **SDKI (`D.0121`):** Isolasi Sosial — penurunan atau ketiadaan kemampuan berinteraksi dan membina hubungan dengan orang lain (kategori Relasional, subkategori Interaksi Sosial); relevan untuk wawancara verbal berupa perilaku menarik diri, jawaban singkat/ragu, verbalisasi kesepian atau tidak aman di tempat umum, dan rendahnya minat interaksi.
   - **SLKI (`L.13116`):** Keterlibatan Sosial (minat interaksi meningkat, perilaku menarik diri dan verbalisasi isolasi/ketidakamanan menurun secara bertahap).
   - **SIKI (`I.13498`):** Promosi Sosialisasi (identifikasi kemampuan & hambatan interaksi, dorongan keterlibatan bertahap, kesabaran dalam membina hubungan, latihan komunikasi).
2. **Kurikulum SP1–SP4 Keperawatan Jiwa Indonesia (`SRC-ISO-002`, `SRC-ISO-003`, `SRC-ISO-004`):**
   - Merujuk katalog CMHN Keliat dkk., Bahan Ajar Praktikum Unmuh Jember, serta laporan studi kasus komunikasi terapeutik isolasi sosial terindeks DOI (`10.56359/gj.v3i2.114`).
   - **Variasi Urutan SP yang Ditemukan:** Versi awal Keliat (2009/2011) menempatkan SP2 berkenalan orang kedua, SP3 bercakap saat kegiatan harian, SP4 berbicara sosial dalam kelompok; versi revisi (2014/2019+) dan beberapa KTI kampus menempatkan berkenalan 2+ orang di SP2, bercakap saat kegiatan harian/kelompok di SP3, serta sosialisasi lebih luas (terkadang disertai evaluasi obat) di SP4.
3. **Literatur Fenomenologi & Komunikasi Terapeutik (`SRC-ISO-005`, `SRC-ISO-006`, `SRC-ISO-007`):**
   - **Fulford & Holt (2023)** (`PMID: 37419082`) dan **Culbreth et al. (2021)** (`PMID: 34553952`): penarikan diri objektif sering disertai kesepian subjektif yang kuat dan keyakinan takut ditolak (*defeatist/asocial beliefs*).
   - **Ernstmeyer & Christman / Open RN (2022)** (`NBK590036`): bahasa singkat-konkret, tempo sabar, pendekatan bertahap (*low-demand gradual engagement*) membangun rasa aman, sedangkan paksaan sosial mendadak memperburuk penarikan diri.

## Pemetaan Usulan `RD-004` (SP1–SP4 Isolasi Sosial)
| SP | `skill_id` | Fokus Tindakan Mahasiswa (Teramati di Transkrip) | Contoh Konteks Fiktif Profil Bagas (24 th) | Batas Keras Klinis |
| :--- | :--- | :--- | :--- | :--- |
| **SP1** | `iso_kenalan_satu_orang` | BHSP tenang, kaji penyebab menarik diri & orang terdekat, diskusi untung-rugi interaksi, contohkan & latih berkenalan 1 orang, evaluasi perasaan, rencana jadwal | Canggung setelah menganggur/menarik diri di kamar; latihan perkenalan 1-lawan-1 bersama perawat | Tidak memaksa; `openness <= 30` hormati penolakan; `physical_execution = not_evaluable` |
| **SP2** | `iso_interaksi_dua_orang_adl` | Evaluasi rencana SP1, latih berkenalan/bercakap dengan 2+ orang sambil aktivitas harian (ADL), pujian realistis, perbarui jadwal | Latihan sapaan & percakapan singkat saat merapikan ruang aktivitas/ambil makan bersama 2 teman sekamar | Jangan asumsikan SP1 pasti sudah dilakukan fisik; `discussed_not_performed` |
| **SP3** | `iso_komunikasi_kelompok_kecil` | Evaluasi jadwal SP1–SP2, validasi cemas kelompok, latih kalimat pembuka & bercakap di kelompok kecil/kegiatan sosial terstruktur, perbarui jadwal | Persiapan & latihan peran verbal menyapa dan berbagi topik ringan pada kelompok kecil ruang TAK | Simulasi 1-lawan-1 memodelkan latihan peran verbal, bukan dinamika fisik multipeserta |
| **SP4** | `iso_sosialisasi_mandiri_luas` | Evaluasi jadwal keseluruhan, latih komunikasi sosial fungsional mandiri lebih luas (meminta tolong/menyampaikan kebutuhan ringan), rencana mandiri | Latihan verbal meminta bantuan sopan atau berinteraksi mandiri pada kegiatan bangsal bersama | Tidak klaim langsung ekstrovert/sembuh total; obat medis tetap dikunci (`scenario_review`) |

## Catatan Keputusan Terbuka untuk `RD-004`
1. Konfirmasi apakah **SP2–SP4** mengikuti usulan progresi sosial murni (`RD-004`: 1 orang → 2+ orang saat ADL → kelompok kecil → interaksi sosial mandiri lebih luas), atau ingin menyisipkan evaluasi kepatuhan obat di SP4 seperti sebagian kecil KTI kampus.
2. Konfirmasi batas fakta profil utama `PSY-ISO-001` (**Bagas**, 24 th) dan 2 profil evaluasi disjoint (`Tari`, `Ilham`) sebelum Gelombang 1 dimulai.

## Batas Provenance & Hak Cipta
Seluruh dialog dan profil fiktif (`Bagas`, `Tari`, `Ilham`, serta 6 profil training `Maya..Dika`) akan disusun **100% original synthetic**. Tidak ada teks buku cetak PPNI/CMHN, artikel berhak cipta, atau narasi pasien nyata dari KTI/studi kasus yang disalin ke dataset training. Seluruh sumber dan item evidence berstatus `pending_human_review` dan `approved_for_generation: false`.
