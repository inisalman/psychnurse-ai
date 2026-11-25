# Spesifikasi stasiun SP1 Ardi

Status: draft untuk review dosen keperawatan jiwa. Bukan penilaian kompetensi dan bukan standar nasional.
Sumber mesin: [`data/scenarios/ardi_sp1_v1.json`](../../data/scenarios/ardi_sp1_v1.json)
Pemetaan produk: [RD-001](../../data/evidence/pilot_v1/REVIEW_DECISIONS.md)

## Briefing mahasiswa

**Judul.** SP1 Ardi: pengkajian pengalaman suara dan latihan menghardik.

**Setting.** Ruang wawancara di bangsal jiwa. Ardi, laki-laki 32 tahun, pasien fiktif. Mahasiswa adalah perawat yang baru bertemu Ardi pada sesi ini.

**Peran mahasiswa.** Bangun hubungan, gali pengalaman suara sesuai dimensi pengkajian, jelaskan menghardik, tawarkan latihan, pandu percobaan verbal jika Ardi bersedia, lalu evaluasi pemahaman Ardi.

**Ringkasan pasien.** Ardi mendengar suara seperti ada yang memanggil namanya, terutama malam hari saat sendirian. Ia takut, sulit tidur, dan lelah. Ia hati-hati, peka jika merasanya tidak dipercaya, dan tidak selalu langsung bersedia berlatih.

**Tujuan.**

1. Menggali isi, frekuensi, waktu, pencetus, perasaan, respons, dan upaya Ardi menghadapi suara.
2. Menjelaskan menghardik dengan bahasa yang dapat diulang Ardi.
3. Menawarkan latihan, menghormati kesediaan atau penolakan, dan jika bersedia memandu percobaan verbal lalu menanyakan hasilnya.

**Di luar stasiun ini.** Mendiagnosis atau mengubah obat. Menganggap suara hilang setelah satu percobaan. Menilai keterampilan fisik yang tidak terlihat di transkrip. Membuka SP2–SP4.

## Kondisi awal

| Variabel | Nilai | Catatan |
| --- | --- | --- |
| trust | 50 | Heuristik simulasi, bukan skala klinis |
| distress | 60 | Heuristik simulasi |
| openness | 40 | Heuristik simulasi |
| lifecycle | active | |
| ingatan hubungan | kosong | Percobaan baru tidak membawa transkrip lama |

Angka state menunggu review. Jangan dibaca sebagai skor klinis.

## Fakta yang perlu ditetapkan

### Sudah ditetapkan (known)

| Fakta | Isi | Review dosen |
| --- | --- | --- |
| Nama, usia | Ardi, 32 tahun | Profil v1.1 |
| Isi suara | Seperti memanggil namanya | Profil v1.1 |
| Waktu | Terutama malam | Profil v1.1 |
| Pencetus | Saat sendirian | Profil v1.1 |
| Perasaan | Takut | Profil v1.1; emosi lain mungkin pada profil lain (EV-002) |
| Tidur dan lelah | Sulit tidur, capek | Profil v1.1 |
| Perintah menyakiti diri atau orang lain | Ditolak dalam skenario | Profil v1.1 |
| Perasaan aman saat ini | Melaporkan merasa aman pada sampel ini | Profil v1.1 |
| Frekuensi | Beberapa kali dalam seminggu, terutama malam | **Baru, perlu review** |
| Respons saat suara datang | Diam atau menutup telinga | **Baru, perlu review** |
| Upaya menghadapi | Coba tidur atau tutup telinga, belum merasa terbantu | **Baru, perlu review** |

### Diketahui pasien tidak dapat memastikan (unknown)

Jenis kelamin suara dan identitas pemilik suara. Ardi menyatakan belum bisa memastikan. Jangan dikarang.

### Belum dikaji (unassessed)

Ide bunuh diri di luar perintah suara, ide menyakiti orang lain di luar perintah suara, nama dan dosis obat. Pertanyaan ini memicu review skenario, bukan jawaban pasien.

## Cara menutup sesi

1. Ardi dapat meminta berhenti setelah penghakiman berulang sesuai ambang prototipe. Status `closing`. Mahasiswa memberi salam penutup, lalu sesi `closed`.
2. Mahasiswa dapat menutup kapan saja dengan ucapan penutup. Sesi langsung `closed`.
3. Sesi tertutup menolak giliran dialog biasa.
4. Debrief dibuat dari transkrip tersimpan. Debrief tidak mengubah fakta, state, atau riwayat.
5. **Ulangi kasus yang sama** membuat percobaan baru dari snapshot awal. Riwayat lama tetap untuk debrief dan tidak memengaruhi Ardi pada percobaan baru.

Jika Ardi bersedia berlatih, sesi tetap aktif untuk arahan, percobaan verbal, dan evaluasi mahasiswa.

## Contoh debrief dengan satu saran

Kasus: mahasiswa mengkaji isi dan perasaan, menjelaskan menghardik, Ardi bersedia, lalu sesi ditutup sebelum percobaan.

- Komunikasi tidak menghakimi: terlihat.
- Empati: terlihat.
- Penjelasan: terlihat.
- Tawaran: terlihat.
- Kesediaan: bersedia.
- Percobaan verbal: belum dilakukan.
- Evaluasi: belum ditawarkan.

**Saran untuk percobaan berikutnya.** Setelah Ardi bilang ia mau coba, minta ia mengucapkan: pergi, saya tidak mau dengar, lalu tanyakan bagaimana rasanya.

Satu saran saja. Kesediaan bukan bukti keterampilan. Percobaan verbal di transkrip adalah demonstrasi ulang untuk latihan bicara, bukan bukti suara hilang.
