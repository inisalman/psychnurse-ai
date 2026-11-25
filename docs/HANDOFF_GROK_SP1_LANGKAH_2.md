# Handoff Grok untuk eksperimen SP1 langkah 2

Implementasikan dan jalankan eksperimen development untuk menguji Gemma 3 270M IT sebagai penulis ucapan Ardi. Simulator menentukan fakta, maksud respons, status risiko, dan keadaan sesi. Ukur apakah ucapan Gemma lebih natural daripada baseline aturan dan tetap sesuai keputusan simulator.

Baca [langkah 2 runbook](RUNBOOK_EKSPERIMEN_MODEL_SP1.md#2-uji-model-dengan-fakta-dari-simulator) dan [review A/B EOS](../reports/sp1_model_followup/REVIEW.md). Pakai `--stop-mode checkpoint`. Mode ini menghentikan 18/18 generasi pada penanda akhir giliran dan memberi median 0,545 detik pada mesin uji. Respons bebas Gemma masih meleset pada peran dan fakta meski skor kritis otomatis 0/10.

## Implementasi

1. Tambahkan jalur eksperimen terpisah dari runtime gladi. Gunakan keputusan simulator yang sudah ada. Kirim ke Gemma hanya maksud ucapan, fakta yang boleh diungkap pada giliran itu, dan nada yang sesuai keadaan Ardi. Sertakan konteks dialog yang diperlukan untuk memahami ucapan mahasiswa. Minta satu atau dua kalimat bahasa Indonesia lisan sebagai Ardi.
2. Pertahankan keputusan simulator untuk review risiko dan sesi tertutup. Jika keputusan itu tidak menghasilkan ucapan pasien, lewati model. Saat Ardi menolak latihan, pertahankan penolakan hingga simulator mencatat kesediaan baru. Tangani keluaran kosong, gagal validasi, dan kegagalan inferensi dengan respons aturan. Simpan teks sebelum fallback serta respons yang dikirim agar reviewer bisa menilai keduanya.
3. Tambahkan tes untuk jalur review risiko, penolakan yang diikuti desakan, sesi tertutup, dan fallback. Pastikan tes audit, runtime, dan debrief lulus. Dokumentasikan perintah yang benar-benar dijalankan.

## Jalankan dan laporkan

Bandingkan tiga varian pada kasus development yang sama. Samakan input mahasiswa, keadaan awal, dan riwayat untuk perbandingan langsung. Pada dialog beberapa giliran, catat titik saat riwayat mulai berbeda.

| Varian | Fungsi |
| --- | --- |
| Baseline aturan | Pembanding perilaku dan bahasa |
| Gemma Run B | Prompt semula dengan EOS checkpoint |
| Gemma dengan fakta terpilih | Gemma menulis ucapan berdasarkan keputusan simulator |

Gunakan [artefak Run B](../reports/sp1_model_followup/gemma-b/gemma3-270m.json) jika kasus, revisi model, dan konfigurasi cocok. Catat setiap perbedaan konteks yang memengaruhi perbandingan. Simpan hasil baru di `reports/sp1_model_followup/step-2/` dan pertahankan artefak A/B. Sertakan konfigurasi dan revisi checkpoint, keputusan simulator per giliran, keluaran model mentah, respons terkirim, alasan fallback atau model dilewati, dan latensi generasi dengan jumlah sampelnya.

Tulis `REVIEW.md` di direktori hasil. Cantumkan kutipan berpasangan untuk peran dan kewajaran bahasa, fakta yang terjaga atau dikarang, dan kepatuhan pada keadaan sesi. Laporkan jumlah panggilan dan fallback agar kualitas respons model bisa dinilai. Gunakan review manual untuk keputusan tahap berikutnya karena scorer otomatis sebelumnya melewatkan kesalahan fakta dan peran.

Eksperimen ini memakai development dengan baseline aturan tetap aktif untuk gladi. Simpan held-out untuk uji akhir. Uji contoh dialog adalah langkah berikutnya, sementara LoRA menunggu keputusan eksperimen dan data training yang sudah disetujui.
