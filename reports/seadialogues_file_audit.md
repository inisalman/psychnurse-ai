# Audit file SEADialogues: subset Indonesia

Tanggal: 13 November 2026. Dataset: https://huggingface.co/datasets/SEACrowd/SEADialogues

Revision: `b31c2e8adaf85dbab2fd147faf9dc9bf7aef500a`. File: `data/external/seadialogues/train.parquet`; ukuran 38.042.400 byte; SHA-256 `b718798d5cc666bd9c7c622b85f30f00ceb4b84abd97b980f480f770d334a6c3`. Lisensi tercantum pada dataset card CC BY-SA 4.0; konsekuensi penggunaan dan distribusi masing-masing artefak masih perlu ditelaah.

## Profil data

- 8.000 baris; masing-masing 1.000 untuk min, jav, tag, tam, ind, mal, tha dan vie.
- Subset `lang=ind`: 1.000 baris, dengan empat kolom keluaran model per baris, yakni 4.000 sel dialog. Keempatnya berisi teks; tidak ada sel kosong atau null di kolom keluaran.
- Kolom metadata subset Indonesia tidak memiliki null. Ini tidak membuktikan semua nilai benar atau seluruh kolom non-null tidak kosong.
- Pemeriksaan duplikat teks persis dilakukan secara terpisah per kolom setelah null menjadi string kosong: 0 duplikat pada setiap kolom. Ini tidak memeriksa kemiripan semantik, lintas kolom, atau kebocoran skenario.

| Generator | Minimum karakter | Median | Maksimum |
| --- | ---: | ---: | ---: |
| GPT-4o mini | 1.609 | 2.193 | 3.086 |
| Gemini 1.5 Flash | 1.466 | 2.208 | 3.507 |
| Aya | 1.380 | 2.357,5 | 3.826 |
| Llama 3.1 | 1.419 | 2.305 | 3.650 |

Penghitungan adalah karakter, bukan token atau giliran. Hasil rinci tersedia dalam `seadialogues_file_audit.json`.

## Pemeriksaan sampel terbatas

Dibaca awal tiga keluaran GPT-4o mini untuk baris 4000–4002 dan potongan empat generator pada baris 4500. Pengambilan ini bukan sampel acak dan tidak mendukung estimasi kualitas seluruh dataset.

- Potongan menunjukkan percakapan dua nama dan gaya yang sering formal, termasuk sapaan Bapak/Ibu; belum cukup untuk menilai naturalitas sebagai ucapan pasien psikiatri.
- Format berbeda: sebagian `Nama: isi`, sedangkan satu contoh Aya memakai judul dan penanda Markdown. Parser perlu diuji menurut generator, termasuk perubahan nama, baris lanjutan, dan giliran yang tidak terbaca; tidak boleh memotong berdasarkan asumsi sederhana tanpa audit.
- Salah satu skenario sumber menempatkan Koto Gadang dalam konteks perjalanan Thailand; keluaran mengikutinya. Ini contoh fakta/topik yang perlu review, bukan estimasi prevalensi kesalahan geografis.
- Teks bersifat percakapan umum yang dihasilkan model dan tidak menunjukkan bukti klinis halusinasi pada sampel terbatas yang dibaca.

## Rekomendasi

Lanjutkan audit manusia atas sampel acak berstrata generator dan skenario untuk naturalitas Bahasa Indonesia, format speaker, konsistensi persona, dan konten. Catat seed, index sumber, generator dan keputusan. Bangun parser hanya setelah pola diperiksa. Tetapkan split pada tingkat skenario sumber sebelum memisahkan empat varian; audit juga duplikasi semantik lintas skenario. Jangan gunakan sebagai bukti klinis atau masukkan langsung sebagai respons pasien.

Eksperimen yang masuk akal kemudian: bandingkan model dengan data pasien yang sama, dengan dan tanpa subset percakapan Indonesia yang telah direview. Ukur naturalitas serta kepatuhan peran dan fakta secara terpisah. Tidak ada approval training atau eksperimen yang diberikan melalui audit ini.

## Lanjutan audit format speaker

Pemeriksaan pemilik proyek terhadap 1.000 baris `ind` per generator menggunakan pencocokan label berbasis metadata menghasilkan jumlah dialog ditandai: GPT-4o mini 5, Gemini 2, Aya 1.000, Llama 3.1 10. Aya menggunakan format Markdown tebal sehingga aturan sederhana awal tidak sesuai; jumlah ditandai bukan tingkat kerusakan dataset.

Untuk Aya, percobaan label Markdown dengan deklarasi alias dalam kurung menghasilkan 971 dialog dengan seluruh label yang dikenali terpetakan dan 29 ditandai. Hasil ini bukan validasi menyeluruh: regex dapat melewatkan label yang formatnya tidak dikenali, konflik alias, bagian prefiks atau isi yang salah. Pemeriksaan lain sebelumnya menandai 817 tanpa flag termasuk pemeriksaan prefiks; kedua angka memakai aturan berbeda dan tidak dapat dibandingkan sebagai peningkatan kualitas.

Contoh teramati: baris 4002 mendeklarasikan alias `A` dan `B` setelah nama lengkap. Baris 4082 dan 4110 mendeklarasikan alias dalam format `**alias: (nama lengkap)**`, cocok dengan metadata pada kedua contoh. Baris 4061 memuat `Yas` tanpa deklarasi eksplisit yang ditemukan, sedangkan 4095 dan 4096 memakai label miring dengan format berbeda. Jangan menebak alias ambigu, dan jangan menambahkannya ke training hanya karena regex berhasil.

Keputusan audit: SEADialogues adalah kandidat tambahan untuk gaya percakapan dan pengujian persona, bukan bukti klinis atau pengganti data pasien. Simpan skenario dan empat varian dalam kelompok split yang sama; ikuti lisensi sumber. Pemeriksaan untuk file lain, review isi/naturalitas yang representatif, penanganan alias/benturan yang aman, dan evaluasi dampak terhadap peran pasien masih diperlukan. Audit format sampel telah memberi dasar untuk eksperimen; belum ada dataset training baru yang disetujui.
