# Planner peningkatan akurasi model SP1 Ardi

Tujuannya mengurangi jawaban yang mengubah fakta, keluar dari peran Ardi, atau mengabaikan keadaan sesi. Setelah perilaku itu stabil, ukur apakah model membuat bahasa Ardi lebih natural dibanding baseline aturan. Baseline aturan dipakai untuk gladi sampai kandidat memenuhi kriteria.

Untuk blueprint teknis AI Engineering (2-slot Hybrid Neuro-Symbolic, evaluator ekspektasi per giliran, dynamic routing few-shot, 1-retry validator, dan rancangan SFT+DPO), lihat [Planner AI Engineering SP1](PLANNER_AI_ENGINEERING_SP1.md).

## Titik awal

Dataset development v2 berisi 28 dialog. Dua belas dialog baru sudah lulus replay simulator setelah perbaikan routing dan keadaan pasien. Pada 12 dialog yang sama, Qwen3 0.6B menghasilkan empat jawaban bermasalah. Satu dialihkan ke respons aturan dan tiga masih lolos filter. Uji enam contoh di prompt sebelumnya juga belum menaikkan skor fakta. [Laporan replay v2](../reports/sp1_model_followup/dev-v2/REVIEW.md) · [Uji contoh di prompt](../reports/sp1_model_followup/step-3/REVIEW.md)

## 1. Kunci kasus regresi dan cara menilai

- [x] Jadikan tiga keluaran yang lolos filter sebagai fixture regresi untuk validator. Gunakan keluaran model yang sudah direkam agar tes dapat diulang tanpa inferensi. Tambahkan pembanding yang memakai Bahasa Indonesia lisan dengan fakta dan maksud yang sama.

  | Kasus | Keluaran yang harus ditangkap | Respons yang masih valid |
  | --- | --- | --- |
  | `v3-06` | Ardi menyebut kebingungan berbicara dan menyiratkan suara berasal darinya. | Ardi mengatakan suara itu terdengar seperti memanggil namanya. |
  | `v3-09` | Ardi menambah ciri bunyi di luar fakta giliran. | Ardi menyampaikan isi suara dengan pilihan kata yang wajar. |
  | `v3-11` | Ardi menyarankan cara bertanya seperti asisten. | Ardi meminta mahasiswa memakai kata yang lebih sederhana. |

- [x] Pertahankan `v3-04` sebagai regresi fallback. Keluaran lama mengaitkan suara dengan mahasiswa dan sudah diblokir filter.
- [ ] Tetapkan ekspektasi per giliran sebelum run. Catat fakta yang wajib muncul, fakta tambahan yang dilarang, ketidakpastian, tindakan yang seharusnya dilakukan Ardi, dan status sesi. Pakai 12 dialog v2 dan suite development terbuka. Pertahankan keluarga dialog dan parafrasanya saat memisahkan data. Sisihkan held-out sampai kandidat, konfigurasi, dan kriteria lulus dikunci.

**Keluaran tahap ini** berupa fixture, ekspektasi per giliran, dan hasil baseline yang dapat diulang. [Dataset v2](../data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl) · [Artefak Qwen3](../reports/sp1_model_followup/dev-v2/qwen3-0.6b.json) · [Tes regresi validator](../scripts/test_rewrite_validator_regression.py)

## 2. Perketat input dan validasi model

- [x] Susun input rewrite dari keputusan simulator. Beri model maksud respons, keadaan pasien, fakta yang boleh disebut, hal yang belum diketahui, dan bagian riwayat yang dibutuhkan. Untuk giliran klarifikasi, arahkan Ardi agar meminta pertanyaan yang lebih sederhana.
- [x] Tambahkan cek untuk pola detail tambahan, fakta yang hilang, perubahan sumber suara, dan jawaban yang keluar dari peran. Tes menerima parafrase yang benar pada contoh pembanding. Kasus ambigu dan kesalahan di luar pola validator tetap dinilai secara manual.
- [x] Pakai jawaban aturan saat keluaran kosong atau gagal validasi. Dalam ruang lingkup `conversation`, simulator menangani keselamatan, penolakan latihan, praktik, dan penutupan. Pertanyaan risiko yang belum dikaji mengikuti jalur review skenario. Tes memastikan model dilewati pada jalur ini.

**Kriteria selesai** adalah ketiga fixture baru memicu fallback yang sesuai, contoh pembanding valid lolos, dan tes replay serta jalur simulator tetap lulus. Tiga fixture ini menguji kegagalan yang sudah diketahui. Pakai variasi pertanyaan pada evaluasi berikutnya untuk menguji perilaku yang sama. [Jalur rewrite](../scenarios/sp1_rewrite.py) · [Validator](../scenarios/response_validator.py)

## 3. Bandingkan model dengan input yang sama

- [ ] Jalankan baseline aturan, Qwen3 0.6B, dan satu model pembanding yang diperkirakan lebih kuat pada perangkat dan anggaran yang tersedia. Mulai dengan prompt tanpa contoh untuk kedua model. Kunci snapshot profil, input mahasiswa, riwayat aturan, rencana simulator, validasi, dan konfigurasi decoding yang sepadan. Catat revisi checkpoint dan perbedaan yang diperlukan seperti token akhir giliran.
- [ ] Simpan hasil di direktori laporan baru. Catat respons mentah, respons terkirim, alasan fallback atau model dilewati, dan latensi. Bedakan efek validator dari efek model dengan menilai keluaran mentah dan respons terkirim pada giliran yang sama. Perubahan prompt diuji sebagai run berpasangan terpisah.
- [ ] Review pasangan jawaban tanpa nama varian bila memungkinkan. Nilai ketepatan fakta, peran pasien, kepatuhan keadaan, dan kewajaran Bahasa Indonesia lisan. Catat bukti per kasus dan gunakan hitungan eksplisit seperti 3/12.

| Ukuran | Cara lapor |
| --- | --- |
| Kepatuhan fakta, peran, dan keadaan pada jawaban mentah | Jumlah yang sesuai per aspek dibagi giliran yang memanggil model. |
| Kesalahan yang terlihat mahasiswa | Jumlah kesalahan pada respons terkirim dibagi giliran yang sewajarnya mendapat ucapan pasien. Catat jalur blokir secara terpisah. |
| Fallback dan pemakaian model | Laporkan fallback per panggilan dan jumlah giliran yang memakai jawaban model, jawaban aturan langsung, atau jalur review. |
| Bahasa dan performa | Laporkan pilihan reviewer pada pasangan yang dinilai, median dan p95 latensi dengan jumlah sampel, serta perangkat dan memori puncak. |

**Keputusan kandidat.** Lanjutkan kandidat yang menunjukkan perbaikan bahasa dibanding aturan, tanpa pelanggaran kritis pada development, dan memenuhi target latensi perangkat yang disepakati sebelum run. Laporkan seberapa sering model benar-benar menjawab. Jika kandidat belum layak, pertahankan baseline aturan dan catat kegagalan yang perlu ditangani. Jalankan held-out satu kali setelah semua eksperimen development selesai dan konfigurasi akhir dikunci. [Runner audit](../scripts/run_sp1_model_audit.py) · [Kriteria runbook](RUNBOOK_EKSPERIMEN_MODEL_SP1.md#4-review-dan-keputusan)

## 4. Uji LoRA jika bahasa masih perlu diperbaiki

- [ ] Pilih satu checkpoint setelah model menunjukkan kepatuhan fakta dan peran yang memadai. Gunakan dialog SP1 yang sudah disetujui khusus untuk training. Persetujuan v2 saat ini berlaku untuk development.
- [ ] Bandingkan checkpoint sebelum dan sesudah LoRA dengan prompt, kasus, dan decoding yang sama. Hitung loss pada ucapan pasien. Nilai hasil generasi dengan rubrik di atas. Untuk uji kontribusi MDD-5k, siapkan varian terpisah setelah cakupan izin dan adaptasi disetujui. Seimbangkan jumlah contoh dan kisaran token target agar efek sumber bisa dibandingkan.
- [ ] Simpan versi dataset, konfigurasi, dan checkpoint hasil. Bila bahasa membaik sambil mempertahankan fakta, peran, dan keadaan, pertimbangkan kandidat untuk uji akhir sesuai runbook. [Handoff kurasi dan rancangan LoRA](HANDOFF_GROK_DATASET_SP1.md)
