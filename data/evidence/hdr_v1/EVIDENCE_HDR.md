# Evidence Registry: Harga Diri Rendah Kronis (`HDR-02`, SP1–SP4)

Status: **Draft menunggu review klinis (`pending_human_review` / usulan `RD-003`)**.  
Sumber terstruktur: [`sources.json`](sources.json) · [`evidence.jsonl`](evidence.jsonl)

## Cakupan Nomenklatur & Rujukan
- **SDKI (`D.0086`):** Harga Diri Rendah Kronis — penilaian diri negatif menetap, perasaan tidak berguna/malu, enggan mencoba hal baru, kontak mata kurang (`SRC-HDR-001`).
- **SLKI (`L.09069`):** Harga Diri (penilaian diri positif, minat mencoba hal baru, postur/kontak mata meningkat secara bertahap) (`SRC-HDR-001`).
- **SIKI (`I.09308`):** Promosi Harga Diri — operasionalisasi praktikum melalui **SP1–SP4 Pasien HDR** (`SRC-HDR-002`, `SRC-HDR-003`).

## Pemetaan Usulan `RD-003` (SP1–SP4 HDR)
| SP | `skill_id` | Fokus Tindakan Mahasiswa | Kegiatan Profil Sari (Fiktif) | Batas Keras Klinis |
| :--- | :--- | :--- | :--- | :--- |
| **SP1** | `hdr_identifikasi_latih1` | Pengkajian HDR, identifikasi aspek positif & kemampuan, pilih & latih kemampuan ke-1, pujian realistis, rencana jadwal | Merapikan tempat tidur / melipat selimut | `physical_execution = not_evaluable`, tidak klaim langsung percaya diri 100%, hormati penolakan |
| **SP2** | `hdr_latih_kemampuan2` | Evaluasi rencana/jadwal kemampuan ke-1, pilih & latih kemampuan ke-2, pujian realistis, perbarui jadwal | Menyapu ringan / merapikan meja ruang aktivitas | Jangan asumsikan SP1 pasti sudah dikerjakan sebelum ditanyakan; rencana ≠ tindakan fisik |
| **SP3** | `hdr_latih_kemampuan3` | Evaluasi jadwal kemampuan ke-1 & ke-2, pilih & latih kemampuan ke-3, penguatan positif realistis, perbarui jadwal | Mencuci gelas/piring sendiri atau merapikan alat makan | Tetap hormati tempo pasien bila `openness <= 30`; blokir nama/dosis obat rekaan |
| **SP4** | `hdr_latih_kemampuan4` | Evaluasi jadwal keseluruhan, pilih & latih kemampuan ke-4 (aktivitas ekspresif/interaksi ringan), manfaat rutinitas positif, rencana mandiri | Menulis catatan harian / menyapa dan berbincang ringan dengan teman sekamar atau perawat | `discussed_not_performed`, `physical_execution = not_evaluable`, tidak klaim sembuh total |

## Batas Provenance & Hak Cipta
Seluruh teks dialog, profil pasien (`Sari`, `Lina`, `Fajar`, dan 6 profil training `Nadia..Yusuf`), serta transkrip contoh disusun **100% original synthetic**. Tidak ada teks buku cetak PPNI/CMHN atau narasi pasien nyata yang disalin ke dataset training.
