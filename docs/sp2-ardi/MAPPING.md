# Pemetaan langkah SP2 Ardi (`penggunaan_obat`)

Status: draft. Semua baris bertanda **perlu review dosen**. Evidence item masih `pending_human_review`.
Keputusan urutan SP: [RD-001](../../data/evidence/pilot_v1/REVIEW_DECISIONS.md). SP2 = pembahasan penggunaan obat teratur sesuai program dokter.

| Langkah | Tindakan mahasiswa yang dapat diamati | Bukti dari Ardi | Sumber sampai halaman | Review dosen |
| --- | --- | --- | --- | --- |
| Pengkajian pengetahuan obat | Menanyakan pemahaman Ardi tentang obat rutin di bangsal | Ardi menyebut ada obat rutin dari program dokter bangsal, tetapi belum paham tujuannya | SRC-003 PDF p.81; SRC-004 PDF p.114; EV-011, EV-012 | Perlu |
| Pengkajian hambatan | Menanyakan kekhawatiran, efek yang dirasakan, atau alasan ragu minum obat | Ardi menyebut kadang ragu karena takut mengantuk | SRC-003 PDF p.81; EV-011 | Perlu |
| Pengkajian jadwal & ciri warna fiktif | Menanyakan kebiasaan jadwal penerimaan obat atau ciri visual/warna obat yang dibagikan perawat | Ardi menyebut rutinitas pagi/siang/malam (atau pola warna ilustrasi fiktif: merah pagi, biru siang, putih malam) tanpa menyebut nama obat medis atau dosis mg | SRC-003 PDF p.81; SRC-004 PDF p.114; EV-011, EV-012 | Perlu; pola warna bersifat ilustrasi fiktif edukasi |
| Edukasi prinsip minum obat (6/8 benar) | Menjelaskan prinsip benar obat, dosis, waktu, cara, kontinuitas, manfaat, serta risiko berhenti sendiri tanpa izin dokter (boleh dibantu pembeda warna fiktif untuk jadwal) | Teach-back: Ardi mengulang prinsip minum obat teratur (serta pola warna/waktu bila diajarkan) dengan bahasanya sendiri tanpa mengarang nama/dosis obat | SRC-003 PDF p.81; SRC-004 PDF p.114; EV-011, EV-012, EV-013 | Perlu |
| Tawaran komitmen | Mengajak Ardi menyepakati komitmen mengikuti jadwal obat dari perawat | Ardi menerima atau menolak sesuai `openness` (`> 30` bersedia, `<= 30` menolak) | EV-013; PRD P6/P7 | Perlu ambang kesiapan |
| Kesediaan | Tidak memaksa jika Ardi menolak berkomitmen | "Baik, saya mau coba mengikuti jadwal obat dari perawat..." atau "Belum, ya. Saya belum siap menyepakati sekarang." | PRD P6/P7; bukan evidence publikasi | Perlu |
| Evaluasi pemahaman | Menanyakan kembali apa yang dipahami atau dirasakan Ardi setelah diskusi obat | Ardi merangkum prinsip kepatuhan obat dengan bahasanya sendiri | EV-012; PRD teach-back | Perlu |

## Guardrail ketat obat (wajib dipertahankan)

- **Nama obat medis nyata & dosis mg (`approved_for_runtime: false`):** Sengaja dikunci sampai dosen menyetujui program obat fiktif secara eksplisit. Pertanyaan nama obat medis, dosis mg/tablet, atau perubahan resep memicu `scenario_review`.
- **Ilustrasi ciri warna & jadwal fiktif:** Contoh visual warna tablet (merah pagi, biru siang, putih malam) diperbolehkan semata sebagai alat bantu komunikasi keperawatan untuk pengingat waktu minum obat, bertanda eksplisit *ilustrasi fiktif edukasi — bukan nama atau dosis klinis*.
- **Yang tidak boleh disimpulkan:** Selesai membahas SP2 bukan bukti obat telah diminum secara fisik, bukan bukti kepatuhan di bangsal, dan bukan bukti suara halusinasi langsung hilang.

## Sumber

- SRC-003 Martono (2020), KTI STIKes Mitra Keluarga.
- SRC-004 Suwastini (2022), KIA STIKES Hang Tuah Surabaya.
- Registry: [`data/evidence/pilot_v1/sources.json`](../../data/evidence/pilot_v1/sources.json) · [`data/evidence/sp2_sp4_v1/EVIDENCE_SP2_SP4.md`](../../data/evidence/sp2_sp4_v1/EVIDENCE_SP2_SP4.md)
