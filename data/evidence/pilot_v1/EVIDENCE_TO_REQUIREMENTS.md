# Peta evidence ke kebutuhan simulator

Status: draft pemetaan untuk review. Pemetaan SP dipilih reviewer; evidence belum approved untuk generasi.

| Kebutuhan | Evidence kandidat | Yang dapat ditopang | Yang belum ditopang |
| --- | --- | --- | --- |
| Profil pengalaman suara yang beragam | EV-001, EV-003 | Atribut dan pengalaman perlu digali secara individual. | Distribusi profil Indonesia, diagnosis otomatis, identitas Ardi baru. |
| Emosi pasien | EV-002, EV-004 | Variasi emosi dan konteks sensasi tubuh. | Delta angka state atau hubungan sebab-akibat gejala. |
| Kepercayaan dan empati | EV-005, EV-006 | Pentingnya hubungan yang empatik dan tidak menghakimi. | Satu kalimat pasti membuat pasien menutup diri atau pulih. |
| Pengkajian/SP1 | EV-007, EV-009 | Dimensi pengkajian dan adanya latihan menghardik pada rujukan. | Teknik pasti berhasil, suara langsung hilang, penilaian kompetensi mahasiswa. |
| SP2 obat | EV-008, RD-001 | Penempatan materi obat di SP2 untuk produk. | Program obat spesifik, dosis, waktu onset dan besar efek pada pasien fiktif. |
| SP3 percakapan | EV-008, EV-010, RD-001 | Bercakap-cakap merupakan materi dalam pemetaan yang dibahas. | Prosedur rinci dan kriteria keberhasilan yang sudah disahkan. |
| SP4 aktivitas | EV-008, EV-010, RD-001 | Aktivitas sebagai materi latihan; nomor SP mengikuti keputusan produk. | Jadwal individual dan bukti aktivitas telah dilaksanakan. |
| Pasien mengakhiri sesi | Belum ada evidence spesifik dalam pilot | Keinginan produk sudah didiskusikan. | Ambang penutupan, alasan menghindar, dan waktu pemulihan hubungan. |

RD-001 adalah keputusan reviewer di REVIEW_DECISIONS.md, bukan evidence publikasi baru.

## Contoh cara berpikir engineering

Temuan EV-002: emosi terhadap suara bervariasi.

Implikasi desain yang diajukan: profil menyimpan deskripsi respons emosional, dengan sumber dan review. Nilainya tidak diserahkan pada default bahwa setiap pasien takut.

Yang tidak boleh disimpulkan: artikel memberikan initial distress 60 atau aturan maaf menaikkan trust 5. Nilai tersebut adalah heuristik yang harus dilaporkan sebagai rancangan, bukan hasil artikel.

## Urutan kerja berikutnya

1. Lengkapi akses bagian sumber dan verifikasi izin penggunaan yang masih pending; telusuri rujukan asal SP. Status publik/terbuka tidak otomatis menjadi approval training.
2. Reviewer menilai temuan dan interpretasi: terima, revisi, atau tahan. Keputusan urutan SP tidak menyetujui seluruh isi sumber.
3. Gunakan subset approved untuk merancang satu skenario kecil, dengan fakta tetap, hal yang belum diketahui, dan aturan simulasi terpisah.
4. Baru hasilkan batch dialog sintetis kandidat, jalankan QA, lalu review manusia sebelum ekspor training.

Belum ada model dilatih atau data sintetis klinis baru dihasilkan oleh milestone ini. Validator hanya memeriksa struktur dan konsistensi status; hasil PASS bukan persetujuan ilmiah, hukum, atau klinis.
