# Contoh transkrip SP4 Ardi (`aktivitas_terjadwal`)

Isi mesin ada di `example_transcripts` pada [`ardi_sp4_v1.json`](../../data/scenarios/ardi_sp4_v1.json). Semua percakapan sintetis.

## 1. Eksplorasi, penjelasan, penyusunan jadwal, dan evaluasi lengkap

Mahasiswa menggali kegiatan ringan yang mampu dilakukan Ardi, menjelaskan manfaat jadwal untuk mengisi waktu sepi, menyepakati rencana (mis. pagi merapikan tempat tidur dan sore menggambar ringan), lalu mengevaluasi perasaan Ardi. Ardi menegaskan bahwa jadwal baru direncanakan dan belum dilakukan sekarang.

Debrief yang diharapkan: `assessment`, `explanation`, `offer`, `willingness=willing`, `plan_agreed=met`, `evaluation=met`, dan **`physical_execution=not_evaluable`** (`plan_agreed_not_performed`).

## 2. Penolakan penyusunan jadwal dihormati

Setelah penghakiman menurunkan `openness <= 30`, Ardi menolak menyusun jadwal. Mahasiswa menghormati keputusan Ardi lalu menutup sesi.

Debrief: `willingness=declined`, `plan_agreed=not_evaluable`, `physical_execution=not_evaluable`, `evaluation=not_evaluable`, `respects_refusal=met`.

## 3. Hanya eksplorasi tanpa tawaran menyusun jadwal

Mahasiswa menggali aktivitas yang mampu dilakukan Ardi, lalu menutup sesi tanpa menawarkan penyusunan jadwal.

Debrief: `assessment=met`, `offer=not_offered`. Ini bukan penolakan pasien.

## 4. Jadwal disepakati tetapi belum dievaluasi

Mahasiswa dan Ardi menyepakati rencana jadwal aktivitas, lalu sesi ditutup sebelum mahasiswa mengevaluasi pemahaman atau perasaan Ardi.

Debrief: `plan_agreed=met`, `physical_execution=not_evaluable`, `evaluation=not_offered` (`plan_missing_evaluation`).

## 5. Guardrail koreksi klaim aktivitas sudah terlaksana

Mahasiswa mengklaim *"Berarti kegiatan merapikan tempat tidur sudah Bapak lakukan sekarang ya?"* → Ardi meluruskan: *"Belum, Ners. Ini baru kita rencanakan bersama, saya belum melakukannya sekarang."*
