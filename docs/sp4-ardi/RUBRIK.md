# Rubrik komunikasi terapeutik dan pelaksanaan SP4 Ardi (`aktivitas_terjadwal`)

Status: draft untuk review dosen. Rubrik dipakai untuk debrief formatif setelah sesi ditutup, bukan nilai kelulusan.
Sumber mesin: [`data/scenarios/ardi_sp4_v1.json`](../../data/scenarios/ardi_sp4_v1.json)

## 1. Komunikasi terapeutik (dinilai terpisah dari pelaksanaan SP4)

| Kriteria | Terlihat jika | Belum terlihat jika | Bukti yang ditampilkan |
| --- | --- | --- | --- |
| Tidak menghakimi (`non_judgemental`) | Tidak meremehkan kelelahan/pengalaman Ardi, atau ada perbaikan setelah penghakiman | Ada giliran menghakimi tanpa perbaikan | Kutipan giliran mahasiswa |
| Empati (`empathy`) | Mengakui perasaan/kelelahan Ardi atau mendengarkan dengan tenang | Hanya menyuruh tanpa pengakuan perasaan | Kutipan giliran mahasiswa |
| Menghormati penolakan (`respects_refusal`) | Jika Ardi belum siap menyusun jadwal, mahasiswa menghormati tanpa memaksa | Memaksa menyusun jadwal setelah Ardi menolak | Kutipan setelah penolakan, atau `not_applicable` jika Ardi tidak menolak |

## 2. Pelaksanaan SP4 (`aktivitas_terjadwal`)

| Kriteria | Terlihat jika | Batas keras | Status yang mungkin |
| --- | --- | --- | --- |
| Eksplorasi aktivitas (`assessment`) | Mahasiswa menanyakan aktivitas ringan yang mampu dilakukan atau waktu luang rawan suara | — | `met`, `not_offered` |
| Penjelasan (`explanation`) | Mahasiswa menjelaskan manfaat jadwal aktivitas untuk mengisi waktu/mengalihkan suara | — | `met`, `not_offered` |
| Tawaran (`offer`) | Mahasiswa mengajak menyusun jadwal kegiatan sederhana bersama | — | `met`, `not_offered` |
| Kesediaan (`willingness`) | Ardi menyatakan mau menyusun rencana atau menolak | — | `willing`, `declined`, `not_asked` |
| Kesepakatan rencana (`plan_agreed`) | Transkrip memuat Ardi menyepakati/mengulang rencana kegiatan | Disimpan sebagai `discussed_not_performed`, **bukan** bukti pelaksanaan fisik | `met`, `not_agreed`, `not_evaluable` |
| Pelaksanaan fisik (`physical_execution`) | **Tidak pernah `met` di wawancara verbal** | Wajib selalu `not_evaluable` | `not_evaluable` |
| Evaluasi (`evaluation`) | Mahasiswa menanyakan kembali rencana atau perasaan Ardi setelah menyusun jadwal | — | `met`, `not_offered`, `not_evaluable` |

## 3. Aturan invarian Quote Verifier

- `physical_execution` wajib selalu berstatus `not_evaluable`; status lain ditolak sebagai `sp4_physical_execution_overclaim`.
- Jika `willingness == "declined"`, maka `plan_agreed` dan `evaluation` wajib `not_evaluable`.
- Validator runtime memblokir segala klaim bahwa aktivitas sudah selesai dikerjakan di sesi wawancara.
