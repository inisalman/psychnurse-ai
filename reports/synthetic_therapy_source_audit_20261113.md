# Audit sumber Synthetic Therapy Conversations

Tanggal: 13 November 2026. Status: audit metadata dan 100 contoh awal sumber asal; belum approved untuk training.

## Sumber dan lisensi

- [Metadata Kaggle](https://www.kaggle.com/api/v1/datasets/view/thedevastator/synthetic-therapy-conversations-dataset): dataset `thedevastator/synthetic-therapy-conversations-dataset`, ID 4088932, terakhir diperbarui 2023-12-01; mencantumkan `CC0: Public Domain` dan menunjuk `jerryjalapeno/nart-100k-synthetic` sebagai sumber. Ukuran `totalBytes` 449.313.048.
- [Dataset yang ditunjuk sebagai sumber](https://huggingface.co/datasets/jerryjalapeno/nart-100k-synthetic): metadata Hugging Face pada 13 November 2026 menunjukkan revision `e10b686e0666b44c4807571ec6d47a230cf62256`, tag lisensi `openrail`, dan file `vicunaformatfixedfinal.json`. Tag `openrail` saja belum mengidentifikasi teks/versi lisensi atau hak yang berlaku untuk seluruh turunan.
- **Konflik perlu ditelusuri:** CC0 pada metadata Kaggle berbeda dari tag OpenRAIL pada dataset yang ditunjuk. Penunjukan sumber tidak membuktikan kedua file identik, dan belum ada penetapan kondisi lisensi akhir. Tidak ada pengiriman pesan kepada pembuat atau penerimaan ketentuan atas nama pengguna.
- [Kandidat salinan dua kolom](https://huggingface.co/datasets/Mr-Bhaskar/Synthetic_Therapy_Conversations) memiliki kolom `human`/`ai`; belum terbukti identik dengan Kaggle atau sumber asal. Sampel awal tampak serupa, bukan pembuktian kesamaan seluruh data.

## Struktur sumber asal

Dataset viewer menunjukkan kolom `id` dan `conversations` yang berisi daftar pesan `from` dan `value`. Label `human` dan `gpt` adalah peran di dialog sintetis, bukan bukti seseorang manusia atau pasien riil dalam rekaman.

Melalui endpoint publik datasets-server, dibaca **100 baris pertama**, bukan sampel acak, dari split `train` sumber asal. Total yang dilaporkan endpoint adalah 99.086 baris. Akses dilakukan tanpa menyimpan isi percakapan sebagai dataset training.

| Pemeriksaan sampel | Hasil |
| --- | ---: |
| Percakapan diperiksa | 100 |
| Giliran berlabel human / gpt | 834 / 834 |
| Jumlah giliran per percakapan | 2–26; rata-rata 16,68 |
| Perpindahan bersebelahan gpt → human | 734 |
| Percakapan dengan role di luar human/gpt atau isi kosong | 0 pada sampel |

Pemeriksaan kata literal case-insensitive `hallucinat`, `hearing voices`, `schizophren`, `suicid`, dan `self-harm` menghasilkan 0 percakapan terdeteksi untuk masing-masing pada sampel ini. Ini pencarian kata kasar, bukan klasifikasi klinis, dan tidak membuktikan topik tidak ada pada seluruh data. Sampel pertama tidak mewakili keseluruhan dataset.

## Kesesuaian untuk PsychNurse AI

### Pemeriksaan tambahan pada empat bagian dataset

Pada 13 November 2026, endpoint datasets-server sumber Hugging Face dibaca lagi dengan seed Python `42`: empat posisi awal dipilih masing-masing dalam satu kuartil dari 99.086 baris, lalu dibaca 10 baris berurutan pada setiap posisi. Posisi awal (zero-based) adalah 20952, 28419, 50362, dan 98613. Ini empat kelompok kecil, bukan sampel acak independen atau estimasi representatif. Endpoint viewer digunakan pada revisi yang sedang aktif; keterikatannya pada revision di atas belum dipastikan.

Hasil 40 percakapan: 40 ID unik, 313 giliran `human`, 313 giliran `gpt`, 273 pasangan berurutan `gpt` → `human`, dan tidak ada isi pesan kosong. Pencarian literal `hallucinat`, `hearing voices`, dan `schizophren` tidak menemukan kecocokan pada 40 percakapan ini. Pencarian tersebut tidak memeriksa sinonim atau makna klinis dan bukan bukti ketiadaan topik di seluruh dataset. Label peran serta hitungan ini belum membuktikan bahwa respons cocok untuk pasien simulasi; masih diperlukan review isi dan konteks secara manual.

### Review awal isi

Empat contoh berikut dipilih sebagai baris pertama dari masing-masing kelompok di atas. Yang diperiksa adalah maksimal enam giliran awal per percakapan, bukan keseluruhan dialog; penilaian ini adalah review pengembang awal, bukan validasi klinis.

| Posisi / ID | Ringkasan isi yang diamati | Kegunaan dan keterbatasan |
| --- | --- | --- |
| 20952 / identity_21042 | Orang tersebut mengaku kewalahan mengasuh anak; menyebut tantrum dan rasa gagal setelah ditanya. | Contoh jawaban pendek dan pengungkapan bertahap; topiknya tidak mengajarkan perilaku pasien halusinasi. |
| 28419 / identity_28531 | Orang tersebut menjelaskan kesulitan berkonsentrasi dan pemicu perilaku adiktif. | Ada hubungan antara pertanyaan dan respons yang meneruskan konteks; topiknya berbeda dari skenario proyek. |
| 50362 / identity_50552 | Percakapan berkisar pada kebimbangan membeli lampu untuk ruang keluarga. | Ada respons yang mengikuti pertanyaan, tetapi prioritasnya rendah untuk tujuan simulator keperawatan jiwa. |
| 98613 / identity_98996 | Orang tersebut membahas ketergantungan pada orang lain dan takut mengambil keputusan. | Memberi contoh ekspresi keraguan; tidak menunjukkan bahwa respons tepat untuk kondisi pasien atau interaksi mahasiswa perawat. |

Pada tiga contoh terakhir terdapat nama berulang Alex dan Charlie. Ini pola yang patut diteliti pada sampel lebih luas, bukan bukti seluruh dataset memakai nama tersebut. Jawaban berbahasa Inggris, sintetis, dan beberapa awal percakapan memperlihatkan pasien langsung cukup terbuka; contoh ini sendiri tidak menunjukkan mekanisme menutup diri setelah perlakuan menghakimi. Jangan menjadikannya acuan efek klinis atau menggunakan terjemahan otomatis sebagai validasi.

Keputusan awal review: simpan sebagai kandidat studi struktur dialog; jangan campur ke data training sebelum hak penggunaan, review isi yang lebih luas, relevansi bahasa, dan desain eksperimen diselesaikan. Sampel ini belum dinilai pengguna atau penilai klinis lain.

Potensi: struktur percakapan berurutan memungkinkan menyiapkan target `human` dengan pertanyaan `gpt` sebelumnya sebagai konteks, asalkan seluruh riwayat yang relevan dan batas percakapan dipertahankan. Jangan membalik pasangan pada baris yang sama: `gpt` biasanya merespons `human` sebelumnya, bukan bertanya sebelum pesan `human` yang sama.

Batas: dialog berbahasa Inggris dan sintetis; peran `gpt` pada preview menyerupai pendamping/konselor. Tidak membuktikan keterampilan keperawatan Indonesia, SP1–SP4, fenomenologi halusinasi, atau efek komunikasi pada keadaan pasien. Untuk melatih pasien, target loss harus diarahkan ke giliran `human` yang sesuai, bukan saran `gpt`.

Split harus pada tingkat ID percakapan/skenario sumber sebelum ekstraksi giliran, dengan pemeriksaan kemiripan lintas sesi dan kemungkinan overlap antar salinan. ID berbasis percakapan tidak otomatis menjamin profil atau skenario berbeda. Cakupan hak, pemakaian generasi, asal dan lisensi semua versi tetap perlu diperiksa sebelum ekspor.

## Keputusan

Kandidat riset untuk ekspresi orang pertama dan struktur multi-turn; **ditahan dari training** sampai konflik provenance/lisensi ditelaah dan sampel berstrata ditinjau. MDD-5K tetap sumber utama. Tidak ada full dataset baru diunduh, tidak ada pasien sintetis baru dibuat, dan tidak ada model dilatih.
