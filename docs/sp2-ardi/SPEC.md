# Spesifikasi stasiun SP2 Ardi

Status: draft untuk review dosen keperawatan jiwa. Bukan penilaian kompetensi dan bukan standar nasional.  
Sumber mesin: [`data/scenarios/ardi_sp2_v1.json`](../../data/scenarios/ardi_sp2_v1.json)  
Pemetaan produk: [RD-001](../../data/evidence/pilot_v1/REVIEW_DECISIONS.md) (`skill_id: penggunaan_obat`)

## Briefing mahasiswa

**Judul.** SP2 Ardi: pembahasan penggunaan obat teratur sesuai program.

**Setting.** Ruang wawancara di bangsal jiwa. Ardi, laki-laki 32 tahun, pasien fiktif. Sesi dapat dijalankan sebagai kelanjutan hubungan dari SP1 atau sebagai demo langsung dari snapshot awal SP2 (tanpa mengarang riwayat keberhasilan SP1).

**Peran mahasiswa.** Bangun atau lanjutkan hubungan terapeutik, kaji pengetahuan dan hambatan Ardi terkait obat rutinnya, jelaskan prinsip minum obat teratur (6/8 benar: benar obat, dosis, waktu, cara, kontinuitas, manfaat, serta risiko berhenti sendiri), cek pemahaman (teach-back), tawarkan komitmen mengikuti jadwal obat tanpa memaksa, lalu evaluasi pemahaman Ardi.

**Ringkasan pasien.** Ardi tahu ia mendapat obat rutin pagi dan malam dari program dokter bangsal, tetapi kadang ragu karena khawatir mengantuk dan belum paham mengapa tidak boleh berhenti sendiri.

**Di luar stasiun ini.** Meresepkan, menebak, atau mengubah nama/dosis obat. Menganggap obat sudah diminum atau suara langsung hilang hanya karena diskusi selesai.

## Fakta & Guardrail Obat Ketat

- **Program obat umum (`known`):** Obat rutin dari dokter bangsal pagi dan malam sesuai pemberian perawat.
- **Hambatan obat (`known`):** Kadang ragu karena takut mengantuk dan belum memahami manfaatnya.
- **Nama & dosis obat spesifik (`unassessed`, `approved_for_runtime: false`):** Sengaja dikunci sampai dosen menyetujui program obat fiktif secara eksplisit. Pertanyaan tentang nama atau dosis obat spesifik memicu `scenario_review` agar pasien tidak pernah mengarang resep.
- **Batas klaim klinis:** Diskusi SP2 dicatat sebagai edukasi/pemahaman verbal (`discussed_only_not_administered`), bukan bukti obat diminum atau gejala halusinasi hilang.
