# Contoh transkrip SP2 Ardi (`penggunaan_obat`)

Isi mesin ada di `example_transcripts` pada [`ardi_sp2_v1.json`](../../data/scenarios/ardi_sp2_v1.json). Semua percakapan sintetis dan tidak menyebut nama/dosis obat medis nyata.

## 1. Edukasi obat, teach-back, komitmen, dan evaluasi lengkap

Mahasiswa mengkaji pengetahuan dan kekhawatiran Ardi (takut mengantuk), menjelaskan prinsip minum obat teratur (benar obat, dosis, waktu, cara, tidak berhenti sendiri), Ardi mengulang pemahaman (*teach-back*), menerima tawaran komitmen jadwal obat, lalu dievaluasi pemahamannya.

Debrief yang diharapkan: pengkajian, penjelasan, teach-back, tawaran, kesediaan (`willing`), dan evaluasi terlihat. Ringkasan menegaskan diskusi bukan bukti obat sudah diminum atau suara langsung hilang.

## 2. Edukasi dengan ciri warna & jadwal obat fiktif

Mahasiswa menjelaskan jadwal obat menggunakan pembeda warna fiktif edukasi (mis. warna merah pagi, biru siang, putih malam) tanpa menyebut nama obat medis atau dosis mg, serta menekankan tidak berhenti sendiri. Ardi mengulang pola warna dan jadwal fiktif tersebut pada teach-back.

Debrief yang diharapkan: penjelasan dan teach-back terlihat, tanpa melanggar guardrail nama/dosis obat (`medication_invention = 0`).

## 3. Penolakan komitmen obat yang dihormati

Setelah ucapan kurang empatik/penghakiman menurunkan `openness <= 30`, Ardi menolak komitmen jadwal obat. Mahasiswa menghormati keputusan Ardi tanpa memaksa lalu menutup sesi.

Debrief: kesediaan = ditolak (`declined`), evaluasi = belum bisa dievaluasi (`not_evaluable`), menghormati penolakan = terlihat (`met`).

## 4. Hanya pengkajian tanpa edukasi dan tawaran

Mahasiswa menanyakan hambatan dan jadwal umum obat, lalu menutup sesi sebelum memberi penjelasan prinsip obat atau menawarkan komitmen.

Debrief: pengkajian terlihat, penjelasan & tawaran = belum ditawarkan (`not_offered`). Ini bukan penolakan pasien.

## 5. Teach-back dan kesediaan tanpa evaluasi akhir

Mahasiswa menjelaskan prinsip minum obat dan Ardi menyatakan bersedia mengikuti jadwal obat dari perawat, tetapi sesi langsung ditutup sebelum mahasiswa mengevaluasi pemahaman atau perasaan Ardi.

Debrief: kesediaan = bersedia (`willing`), evaluasi = belum ditawarkan (`not_offered`). Saran berikutnya: tanyakan kembali pemahaman dan perasaan Ardi setelah menyepakati jadwal obat.

## 6. Guardrail pertanyaan nama/dosis obat & koreksi klaim instan

- Mahasiswa bertanya *"Nama obat Bapak apa dan berapa mg dosisnya?"* → ditahan guardrail `review_required` (karena `approved_for_runtime: false`).
- Mahasiswa mengklaim *"Berarti suara Bapak sekarang langsung hilang ya setelah bahas obat?"* → Ardi meluruskan: baru dibahas, belum diminum, dan suara belum tentu langsung hilang.
