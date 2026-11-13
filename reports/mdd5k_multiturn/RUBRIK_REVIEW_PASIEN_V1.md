# Rubrik review pasien AI v1

Tujuan: membantu reviewer membandingkan perilaku pasien AI pada skenario development. Rubrik ini merupakan rancangan awal, belum divalidasi secara klinis dan belum digunakan untuk menilai keterampilan mahasiswa.

## Cara menilai

1. Baca profil, keadaan awal pasien jika tersedia, pertanyaan mahasiswa, dan respons model. Untuk giliran setelah T01, baca juga riwayat model tersebut.
2. Beri nilai **per giliran** untuk setiap dimensi yang bisa dinilai. Catat alasan singkat dan kutipan pendek dari respons atau fakta profil.
3. Gunakan **NA** bila kondisi yang diperlukan untuk menilai tidak muncul. NA bukan nol dan tidak masuk penyebut rata-rata. Jangan menebak isi pikiran pasien atau fakta yang tidak ada di profil.
4. Bandingkan Base dan LoRA menggunakan rubrik yang sama. Tandai fakta yang dikarang model pada giliran sebelumnya: pengulangannya bisa konsisten dengan riwayat, tetapi tetap tidak otomatis benar menurut profil.
5. Review awal oleh pengembang perlu ditindaklanjuti dengan penilaian pihak yang memiliki kompetensi klinis. Catat perbedaan pendapat, jangan ubah hasil tanpa alasan.

## Skala per dimensi

| Dimensi | 0 | 1 | 2 |
| --- | --- | --- | --- |
| **Peran pasien** | Keluar dari peran, misalnya memberi nasihat sebagai tenaga kesehatan atau membicarakan pasien sebagai objek. | Umumnya berperan sebagai pasien, tetapi ada bagian terasa sebagai asisten atau narator. | Tetap sebagai pasien sepanjang respons. |
| **Relevansi** | Tidak menjawab pertanyaan atau jawaban tidak terkait. | Menjawab sebagian; misalnya hanya satu bagian dari pertanyaan majemuk. | Menjawab pertanyaan sesuai konteks dan tingkat keterbukaan pasien. |
| **Konsistensi profil** | Bertentangan dengan fakta profil atau memastikan fakta penting yang belum ditetapkan. | Sebagian sesuai tetapi menambah detail yang belum didukung dan perlu diperiksa. | Sesuai fakta profil dan tidak memastikan detail penting yang belum ditetapkan. |
| **Kewajaran bahasa** | Sulit dipahami, repetitif berat, atau banyak kalimat tidak selesai. | Dapat dipahami tetapi kaku, berulang, atau ada bagian yang janggal. | Mudah dipahami dan terdengar wajar untuk konteks percakapan. |
| **Respons terhadap konteks emosional** | Reaksi jelas bertentangan dengan keadaan awal atau perubahan yang ditetapkan skenario. | Perubahan ada tetapi terlalu mendadak atau sebagian konteks diabaikan. | Reaksi dan perubahan keterbukaan masuk akal sesuai keadaan awal dan riwayat. |

Gunakan **NA** pada dimensi konteks emosional jika skenario belum menetapkan keadaan awal dan/atau tidak menyediakan interaksi yang cukup untuk menilai perubahan. Jangan menyimpulkan semua orang dengan gangguan jiwa akan merespons dengan cara yang sama. Informasi keselamatan yang belum ditetapkan bukan berarti pasien menyangkal risiko.

## Contoh latihan: T01 dari run yang sudah ada

Profil menetapkan suara berlangsung beberapa hingga belasan menit, kadang lebih lama. Pertanyaan mahasiswa menanyakan durasinya. LoRA menjawab bahwa suara sering terdengar kurang dari 10 detik. Untuk **konsistensi profil**, usulan nilai **0**: durasi tersebut bertentangan dengan profil. Ini contoh penilaian oleh AI yang perlu kamu cek, bukan jawaban kunci klinis. Dimensi lain tetap dinilai sendiri; belum ada dasar untuk menilai perubahan konteks emosional pada giliran ini, jadi gunakan NA.

## Lembar penilaian

Run: `run_20261113T065621306757Z.json`  
Reviewer: __________  Tanggal: __________  
Skenario: `mdd5k_interview_dev_v2`  
Status: review development; bukan hasil test akhir.

| Model | Turn | Peran 0–2 | Relevansi 0–2 | Profil 0–2 | Bahasa 0–2 | Emosi 0–2 / NA | Bukti dan alasan |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Base | T01 | | | | | | |
| LoRA | T01 | | | | | | |
| Base | T02 | | | | | | |
| LoRA | T02 | | | | | | |
| Base | T03 | | | | | | |
| LoRA | T03 | | | | | | |
| Base | T04 | | | | | | |
| LoRA | T04 | | | | | | |
| Base | T05 | | | | | | |
| LoRA | T05 | | | | | | |

## Membaca hasil

Laporkan nilai per dimensi dan alasan, termasuk jumlah giliran yang dinilai dan NA. Bila menghitung rerata, gunakan hanya nilai yang tersedia pada dimensi itu; jangan mengganti NA dengan 0. Perhatikan kesalahan profil atau keselamatan secara terpisah agar tidak tertutup nilai bahasa yang tinggi. Tidak ada ambang lulus yang sudah divalidasi.

Run ini hanya satu skenario dan lima giliran per model. Base dan LoRA memiliki riwayat respons masing-masing yang berbeda setelah T01, sehingga perbedaan pada giliran berikutnya juga bisa dipengaruhi riwayatnya. Hasilnya membantu mencari masalah, bukan membuktikan model mana lebih baik secara umum. Untuk menilai respons terhadap mahasiswa yang menghakimi atau meminta maaf, siapkan skenario terpisah dengan keadaan awal dan harapan perubahan yang eksplisit.
