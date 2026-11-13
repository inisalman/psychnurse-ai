# Audit kandidat tambahan PsychNurse AI

Tanggal: 13 November 2026. Status: audit awal metadata dan preview publik; bukan audit seluruh file. Tidak ada data baru dimasukkan ke training atau sumber diekspor ulang.

## SEADialogues

Sumber: [dataset resmi](https://huggingface.co/datasets/SEACrowd/SEADialogues), [repository penulis](https://github.com/SEACrowd/SEADialogues).

**Teramati:** viewer menampilkan 8.000 baris, field bahasa/persona/topik, dan empat kolom generasi model. Repository melaporkan 32.000 percakapan dan delapan bahasa termasuk Indonesia. Lisensi dataset tercantum CC BY-SA 4.0. Angka baris dan percakapan perlu dibedakan; kelengkapan empat keluaran per baris belum dihitung dari file.

**Interpretasi untuk produk:** kandidat percakapan umum/persona, bukan bukti klinis atau role pasien. Satu skenario dengan beberapa versi model harus menjadi satu kelompok split. Dua persona tidak otomatis mahasiswa dan pasien.

**Temuan preview:** format penanda nama/Markdown berbeda antar kolom. Preview yang terbaca berada pada bahasa Minangkabau; sebagian keluaran terlihat bercampur Bahasa Indonesia. Itu alasan memeriksa kepatuhan bahasa, bukan estimasi tingkat kesalahan seluruh korpus. Naturalitas subset Indonesia belum dinilai dari sampel terfilter.

**Keputusan:** lanjut audit file subset Indonesia; belum approved untuk training. Tinjau atribusi dan kewajiban ShareAlike sesuai artefak yang akan dibagikan; tidak menetapkan status lisensi adapter secara otomatis.

## Synthetic Therapy Conversations

Target: [Kaggle thedevastator](https://www.kaggle.com/datasets/thedevastator/synthetic-therapy-conversations-dataset). Halaman terbuka tetapi tidak mengembalikan isi terbaca; endpoint metadata yang dicoba juga tidak dapat diakses melalui alat web.

Kandidat salinan yang diperiksa: [Mr-Bhaskar/Synthetic_Therapy_Conversations](https://huggingface.co/datasets/Mr-Bhaskar/Synthetic_Therapy_Conversations). Kesamaan nama bukan verifikasi bahwa file identik dengan Kaggle. Provenance, hash, dan lisensi asal belum diselesaikan.

**Teramati pada salinan:** kolom human dan ai, tiga split, train sekitar 6,72 ribu baris. Human mengungkap keluhan; ai memberi dukungan, pertanyaan dan saran. Preview memuat frasa yang tampak terputus, tetapi perlu file mentah untuk membedakan truncation viewer dari kerusakan data. Identitas sesi tidak terlihat pada schema preview dua kolom.

**Implikasi:** memakai ai sebagai target mengajarkan pemberi dukungan. Untuk target pasien, perlu konteks percakapan sebelumnya menuju human berikutnya, bukan membalik pasangan human/ai saat ini. Tanpa batas sesi dan urutan yang dapat diverifikasi, hubungan konteks-target tidak aman direkonstruksi. Tema keluhan pada preview tidak membuktikan cakupan halusinasi auditori.

**Keputusan:** tahan penggunaan training sampai file Kaggle, sumber asli, izin dan batas sesi diperiksa. Tidak memberikan lisensi salinan yang tidak tertera atau mewariskan lisensi Kaggle tanpa bukti.

## Rencana audit file berikutnya

1. Simpan metadata versi, hash, lisensi dan sumber setiap unduhan. Data mentah tetap terpisah.
2. SEADialogues: hitung lang, field kosong, keluaran per generator, panjang dan pola speaker; audit manual sampel Indonesia terstratifikasi menurut generator. Pertahankan source row/scenario ID untuk grouping lintas varian.
3. Therapy: identifikasi file/kolom dan dokumentasi urutan sesi. Cocokkan dengan sumber asal sebelum mengambil contoh patient-side. Split bawaan tidak otomatis dipercaya bebas kebocoran sesi.
4. Periksa duplikat/kemiripan, bahasa, konten sensitif dan arah target. Ambang panjang dan aturan parsing harus dilaporkan; jangan menghapus baris diam-diam.
5. Uji kontribusi subset tambahan sebagai eksperimen terpisah terhadap baseline MDD-5K; jangan mencampur semua kandidat dan mengatribusikan hasil tanpa kontrol.

## Batas audit

Belum ada unduhan file dataset yang berhasil di sesi ini. Percobaan jaringan Python lokal gagal pada resolusi host; akses web preview tersedia. Karena itu belum ada jumlah subset Indonesia terukur, statistik duplikasi, inspeksi seluruh lisensi file, atau hasil parser. Temuan preview tidak dipromosikan menjadi statistik korpus. Tidak ada permintaan akses akun atau penerimaan ketentuan atas nama pengguna.

## Ringkasan keputusan

| Kandidat | Peran yang mungkin | Status |
| --- | --- | --- |
| SEADialogues | Bahasa percakapan dan konsistensi persona | Lanjut audit subset Indonesia; bukan data klinis approved |
| Synthetic Therapy Conversations Kaggle | Kemungkinan pola respons pihak pasien bila konteks tersedia | Tahan training; file, provenance, izin dan sesi belum terverifikasi |

MDD-5K tetap sumber utama saat ini. Tidak ada klaim bahwa kedua kandidat otomatis menyelesaikan kegagalan model Qwen kecil atau kebutuhan evidence SP1–SP4.
