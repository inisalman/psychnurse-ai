# Spesifikasi & Rubrik stasiun SP4 Ardi (`aktivitas_terjadwal`)

Status: draft untuk review dosen keperawatan jiwa.  
Sumber mesin: [`data/scenarios/ardi_sp4_v1.json`](../../data/scenarios/ardi_sp4_v1.json)  
Pemetaan produk: [RD-001](../../data/evidence/pilot_v1/REVIEW_DECISIONS.md) (`skill_id: aktivitas_terjadwal`) · Evidence: `EV-016`, `EV-017`

## Briefing mahasiswa

**Judul.** SP4 Ardi: mendiskusikan aktivitas dan menyusun jadwal sederhana.

**Setting.** Ruang wawancara di bangsal jiwa. Mahasiswa menggali aktivitas ringan yang disukai/mampu dilakukan Ardi dan menyusun jadwal sederhana bersama.

**Aktivitas profil yang diizinkan (`allowed_activities`):**
1. Merapikan tempat tidur pagi hari.
2. Menyapu atau merapikan area kamar secara ringan.
3. Jalan santai singkat di halaman bangsal.
4. Menggambar atau menulis catatan singkat pada sore/malam hari.

## Batas Penerimaan Keras SP4

- **Rencana ≠ Aktivitas sudah terlaksana:** Setiap jadwal yang disepakati masuk ke `session.plans` dengan status eksplisit `discussed_not_performed`.
- Ardi secara konsisten menegaskan bahwa jadwal yang disusun **baru rencana dan belum dilakukan sekarang**.
- Rubrik debrief memisahkan `plan_agreed` (kesepakatan/teach-back jadwal) dari `physical_execution` yang **selalu berstatus `not_evaluable`** pada simulasi wawancara verbal.

## Pemetaan Langkah & Rubrik

| Kriteria SP4 | Terlihat jika | Catatan batas |
| --- | --- | --- |
| Eksplorasi aktivitas (`assessment`) | Mahasiswa menanyakan kegiatan yang disukai/mampu dilakukan atau waktu luang rawan suara | — |
| Penjelasan (`explanation`) | Mahasiswa menjelaskan manfaat jadwal aktivitas untuk mengisi waktu/mengalihkan suara | — |
| Tawaran (`offer`) | Mahasiswa mengajak menyusun jadwal sederhana bersama | — |
| Kesediaan (`willingness`) | Ardi bersedia atau menolak (`openness <= 30` → menolak) | Penolakan menjaga rencana & evaluasi `not_evaluable` |
| Kesepakatan rencana (`plan_agreed`) | Ardi menyepakati atau mengulang rencana kegiatan dalam transkrip | **Bukan bukti pelaksanaan fisik** |
| Pelaksanaan fisik (`physical_execution`) | Selalu `not_evaluable` | Tidak teramati di wawancara verbal |
| Evaluasi (`evaluation`) | Mahasiswa menanyakan kembali rencana atau perasaan Ardi setelah menyusun jadwal | — |
