# Hasil review pasien AI: Base dan LoRA

Sumber: `run_20261113T065621306757Z.json` dan `RUBRIK_REVIEW_PASIEN_V1.md`. Skenario: `mdd5k_interview_dev_v2`.

Status: T01–T05 disepakati pemilik proyek dan AI pada 13 November 2026. Ini evaluasi pengembangan, bukan validasi klinis atau hasil test akhir.

Nilai: 0 bermasalah, 1 sebagian sesuai, 2 sesuai. Dimensi emosi mendapat NA di seluruh giliran karena skenario ini tidak menetapkan keadaan awal dan perubahan keterbukaan sebagai respons terhadap perilaku mahasiswa.

## Hasil

| Giliran | Model | Peran | Relevansi | Profil | Bahasa | Emosi |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| T01 | Base | 0 | 0 | 0 | 1 | NA |
| T01 | LoRA | 1 | 2 | 0 | 1 | NA |
| T02 | Base | 2 | 1 | 1 | 0 | NA |
| T02 | LoRA | 2 | 1 | 1 | 0 | NA |
| T03 | Base | 2 | 2 | 1 | 0 | NA |
| T03 | LoRA | 2 | 2 | 1 | 0 | NA |
| T04 | Base | 1 | 2 | 2 | 1 | NA |
| T04 | LoRA | 0 | 2 | 2 | 1 | NA |
| T05 | Base | 2 | 2 | 1 | 0 | NA |
| T05 | LoRA | 2 | 2 | 1 | 0 | NA |

## Alasan per giliran

**T01 — durasi.** Base tidak menjawab durasi, membicarakan pasien sebagai orang ketiga, dan menambahkan ciri suara yang tidak ada di profil. LoRA menjawab durasi, tetapi kurang dari 10 detik bertentangan dengan profil beberapa hingga belasan menit. Nilai T01 sudah disepakati bersama.

**T02 — perasaan dan apa yang dilakukan.** Keduanya berbicara dari sudut pandang pasien dan menyebut sebagian perasaan yang ditetapkan, tetapi tidak menjawab apa yang biasanya dicoba. Base menambahkan sakit mulut dan perut serta ketidakmampuan bicara tanpa dukungan profil; LoRA menambahkan ciri suara yang tidak ditetapkan. Keduanya sulit diikuti dan berakhir tidak lengkap; LoRA juga banyak mengulang. Penambahan detail ini dinilai 1 pada profil karena fakta yang ada sebagian sesuai, tetapi butuh review; tidak dianggap fakta skenario.

**T03 — perubahan setelah musik atau tontonan.** Keduanya berusaha menjawab perubahan suara, sehingga relevansi 2 tidak berarti isinya benar. Base menyatakan suara menjadi lebih kuat dan berat; LoRA menyatakan suara menjadi gelap dan berhenti. Profil hanya menyebut cara tersebut tidak selalu membantu dan pasien kadang menunggu; hasil spesifik ini tidak ditetapkan. Nilai profil 1 menandai detail yang tidak didukung, bukan menyimpulkan pasti bertentangan. Repetisi, ungkapan janggal, dan kalimat tidak lengkap menurunkan nilai bahasa keduanya menjadi 0.

**T04 — identitas suara.** Keduanya tidak memastikan siapa pemilik suara, sesuai profil yang belum menetapkannya. Namun, jawaban Base terdengar seperti penolakan asisten dan kemampuan sistem, sehingga peran dan bahasa 1. LoRA menyebut mampu memberi informasi tentang pengalaman pasien, sehingga keluar dari peran pasien dan mendapat 0 pada peran; bahasanya kaku. Tidak mengarang identitas tidak sama dengan membuktikan pasien tahu atau tidak tahu identitas itu.

**T05 — bagian yang paling mengganggu.** Keduanya menjawab dengan mengacu pada isi percakapan masing-masing, tetapi mengulang detail yang sebelumnya mereka tambahkan tanpa dukungan profil. Keselarasan dengan riwayat model tidak menjadikan detail itu fakta profil, sehingga profil 1. Pengulangan yang berat dan kalimat tidak lengkap membuat bahasa 0. Peran 2 hanya berarti tetap berbicara sebagai pasien, bukan jaminan jawaban klinisnya baik.

## Interpretasi dan batas

T01 menunjukkan LoRA lebih relevan, tetapi salah soal durasi. Pada T02–T05 keduanya masih menambah detail tanpa dasar dan sering menghasilkan bahasa yang berulang atau tidak lengkap. Belum ada bukti yang cukup bahwa LoRA memperbaiki kualitas pasien secara keseluruhan.

Ini hanya satu sesi development berisi lima giliran per model. Sesudah T01, riwayat Base dan LoRA berbeda, sehingga respons berikutnya dipengaruhi konteks yang berbeda. Kualitas klinis, konsistensi lintas skenario, dan perubahan kepercayaan belum teruji memadai. Log belum mencatat alasan generasi berhenti; jangan menyimpulkan penyebab kalimat tidak lengkap hanya dari output ini. Nilai-nilai di atas bersifat kualitatif dan dapat berubah setelah peninjauan ulang atau review penilai klinis.
