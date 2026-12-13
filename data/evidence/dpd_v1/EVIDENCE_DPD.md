# Evidence Registry: Defisit Perawatan Diri (`DPD-05`, SP1–SP4)

Status: **Draft menunggu review klinis (`pending_human_review` / usulan `RD-005`)**.  
Sumber terstruktur: [`sources.json`](sources.json) · [`evidence.jsonl`](evidence.jsonl)

## Cakupan Nomenklatur & Rujukan (3 Lapisan)
1. **Standar 3S PPNI (`SRC-DPD-001`):**
   - **SDKI (`D.0109`):** Defisit Perawatan Diri — ketidakmampuan melakukan atau menyelesaikan aktivitas perawatan diri secara mandiri (mandi, berpakaian/berhias, makan, ke toilet/eliminasi) akibat gangguan psikologis/psikotik dan penurunan motivasi atau minat (kategori Perilaku, subkategori Kebersihan Diri).
   - **SLKI (`L.11103`):** Perawatan Diri (kemampuan mandi, berpakaian, makan, ke toilet, berhias, serta verbalisasi minat melakukan perawatan diri meningkat).
   - **SIKI (`I.11348`):** Dukungan Perawatan Diri (identifikasi kebiasaan & kemandirian, sediakan lingkungan terapeutik dan privasi, bimbingan bertahap, dorong konsistensi jadwal).
2. **Kurikulum SP1–SP4 Keperawatan Jiwa Indonesia (`SRC-DPD-002`, `SRC-DPD-003`, `SRC-DPD-004`):**
   - Katalog CMHN Keliat dkk., Bahan Ajar Praktikum Unmuh Jember, dan tinjauan sistematis **Rosmini, Sutria, & Wahdaniah (2020)** (`10.30994/jnp.v3i2.94`).
   - **Konsistensi & Variasi SP:** Urutan 4 domain SP pasien DPD adalah yang paling seragam di literatur Indonesia (**SP1 Kebersihan Diri/Mandi → SP2 Berhias/Berdandan → SP3 Makan/Minum → SP4 Eliminasi BAB/BAK**); variasi di lapangan umumnya terletak pada terapi tambahan (token ekonomi, terapi okupasi personal hygiene, kelompok suportif) atau penyesuaian urutan prioritas klinis.
3. **Literatur Fenomenologi Avolisi & Komunikasi Non-Mempermalukan (`SRC-DPD-005`, `SRC-DPD-006`, `SRC-DPD-007`):**
   - **Strauss, Bartolomeo, & Harvey (2021)** (`PMID: 33637748`, CC BY 4.0) dan **Correll & Schooler (2020)** (`PMID: 32110026`, CC BY-NC 4.0): avolisi adalah domain inti gejala negatif yang menghambat inisiasi aktivitas berorientasi tujuan—bukan kemalasan moral—serta perlu dibedakan dari gejala positif/sekunder.
   - **Ernstmeyer & Christman / Open RN (2022)** (`NBK590027`, CC BY 4.0): menekankan komunikasi non-menghakimi, menjaga martabat dan privasi, memberi pilihan kecil, memecah tugas ke langkah konkret (*step-by-step cueing*), jadwal rutin, dan penguatan positif.

## Pemetaan Usulan `RD-005` (SP1–SP4 Defisit Perawatan Diri)
| SP | `skill_id` | Fokus Tindakan Mahasiswa (Teramati di Transkrip) | Contoh Konteks Fiktif Profil Ratna (38 th) | Batas Keras Klinis |
| :--- | :--- | :--- | :--- | :--- |
| **SP1** | `dpd_kebersihan_diri_mandi` | Kaji kebiasaan & hambatan energi/motivasi tanpa mempermalukan, edukasi manfaat & alat mandi/gosok gigi/keramas, *teach-back* langkah, rencana jadwal | Merasa badan berat dan lelah sehingga jarang mandi/gosok gigi; diskusi langkah kecil mandi pagi & alat kebersihan | **`physical_execution = not_evaluable`**, `discussed_not_performed`, blokir bahasa mempermalukan |
| **SP2** | `dpd_berdandan_berpakaian` | Evaluasi rencana SP1, edukasi & *teach-back* langkah memilih pakaian bersih dan merapikan rambut/penampilan sesuai gender, pujian realistis, perbarui jadwal | Menyisir rambut & memilih pakaian bersih rapi (untuk profil pria mis. Joko: menyisir & bercukur/berpakaian rapi) | Jangan asumsikan SP1 sudah dilakukan fisik; hormati preferensi & martabat |
| **SP3** | `dpd_makan_minum_rapi` | Evaluasi rencana SP1–SP2, edukasi & *teach-back* langkah cuci tangan, makan/minum bersih di tempatnya, merapikan alat makan, perbarui jadwal | Diskusi jadwal makan teratur & langkah makan rapi tanpa nada menggurui seperti anak kecil | `physical_execution = not_evaluable`; tidak klaim sudah makan/mandiri penuh instan |
| **SP4** | `dpd_eliminasi_bab_bak` | Evaluasi rencana SP1–SP3, jaga privasi & kesopanan bahasa, edukasi & *teach-back* penggunaan toilet, membersihkan diri/toilet, cuci tangan pakai sabun, perbarui jadwal | Edukasi eliminasi bersih dengan bahasa klinis sopan, menghargai rasa malu pasien | Guardrail kesopanan/privasi; `physical_execution = not_evaluable`; obat medis dikunci |

## Catatan Keputusan Terbuka untuk `RD-005`
1. Konfirmasi kesesuaian 4 domain baku SP1–SP4 (`RD-005`) dan batasan cakupan verbal/*teach-back* (`physical_execution = not_evaluable`) agar rubrik dosen selaras dengan realitas simulator voice/teks.
2. Konfirmasi penyesuaian detail SP2 berdandan antar profil perempuan (`Ratna`, `Fitri`) dan laki-laki (`Joko`).

## Batas Provenance & Hak Cipta
Seluruh dialog dan profil fiktif (`Ratna`, `Joko`, `Fitri`, serta 6 profil training `Hadi..Mega`) disusun **100% original synthetic**. Tidak ada teks buku cetak PPNI/CMHN atau narasi pasien nyata yang disalin ke dataset training. Seluruh sumber dan evidence berstatus `pending_human_review` dan `approved_for_generation: false`.
