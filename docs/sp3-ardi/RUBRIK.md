# Rubrik komunikasi terapeutik dan pelaksanaan SP3 Ardi (`bercakap_cakap`)

Status: draft untuk review dosen. Rubrik dipakai untuk debrief formatif setelah sesi ditutup, bukan nilai kelulusan.
Sumber mesin: [`data/scenarios/ardi_sp3_v1.json`](../../data/scenarios/ardi_sp3_v1.json)

## 1. Komunikasi terapeutik (dinilai terpisah dari pelaksanaan SP3)

| Kriteria | Terlihat jika | Belum terlihat jika | Bukti yang ditampilkan |
| --- | --- | --- | --- |
| Tidak menghakimi (`non_judgemental`) | Tidak meremehkan pengalaman Ardi, atau ada perbaikan setelah giliran menghakimi | Ada giliran menghakimi/menolak pengalaman tanpa perbaikan | Kutipan giliran mahasiswa |
| Empati (`empathy`) | Mengakui perasaan/kecanggungan Ardi atau mendengarkan dengan tenang | Hanya memberi instruksi kaku tanpa pengakuan perasaan | Kutipan giliran mahasiswa |
| Menghormati penolakan (`respects_refusal`) | Jika Ardi menolak berlatih, mahasiswa menerima keputusan tanpa memaksa | Memaksa Ardi berlatih setelah menolak | Kutipan setelah penolakan, atau `not_applicable` jika Ardi tidak menolak |

## 2. Pelaksanaan SP3 (`bercakap_cakap`)

| Kriteria | Terlihat jika | Bukan bukti ini | Status yang mungkin |
| --- | --- | --- | --- |
| Penjelasan (`explanation`) | Mahasiswa menjelaskan cara meminta bercakap-cakap saat suara datang | Kesediaan Ardi | `met`, `not_offered` |
| Tawaran (`offer`) | Mahasiswa mengajak Ardi mencoba latihan bercakap-cakap | Penjelasan saja | `met`, `not_offered` |
| Kesediaan (`willingness`) | Ardi menyatakan mau mencoba atau menolak | Percobaan verbal | `willing`, `declined`, `not_asked` |
| Percobaan verbal (`practice`) | Transkrip memuat Ardi mempraktikkan kalimat meminta mengobrol | Teach-back (`...begitu ya?`) atau sekadar menyatakan bersedia | `met`, `incorrect`, `not_practiced`, `not_offered`, `not_evaluable` |
| Evaluasi (`evaluation`) | Mahasiswa menanyakan perasaan atau hasil setelah percobaan verbal | Kesimpulan sepihak mahasiswa tanpa bertanya ke Ardi | `met`, `not_offered`, `not_evaluable` |

## 3. Aturan invarian Quote Verifier

- Setiap status `met` (kecuali `non_judgemental` tanpa pelanggaran) wajib didukung kutipan aktual dari transkrip.
- Giliran `sp3_teachback` dilarang diklaim sebagai `practice = met`.
- Jika `willingness == "declined"`, maka `practice` dan `evaluation` wajib berstatus `not_evaluable`, dan mahasiswa tetap mendapat kredit komunikasi jika menghormati penolakan.
