# Runbook eksperimen model untuk SP1 Ardi

Gladi SP1 memakai baseline aturan. Eksperimen ini menguji apakah model bisa membuat ucapan Ardi lebih natural dalam bahasa Indonesia sambil mempertahankan fakta, keadaan pasien, dan batas sesi yang ditetapkan simulator. Jalankan eksperimen sebagai pekerjaan lanjutan setelah pilot v1.1. Sisihkan held-out sampai kandidat dan kriteria uji akhir dikunci.

Rujukan: [handoff gladi](HANDOFF_SP1_SETELAH_PILOT.md), [laporan pilot](../reports/sp1_model_audit_v1/SUMMARY.md), [manifest](../data/evaluation/sp1_model_audit_v1/manifest.json), dan [kasus terbuka](../data/evaluation/sp1_model_audit_v1/cases.json).

## 1. Siapkan run yang bisa dibandingkan

- [x] Tambah opsi direktori keluaran pada [runner](../scripts/run_sp1_model_audit.py) sebelum menjalankan eksperimen. CLI saat ini menulis ulang JSON runtime dan ringkasan di direktori laporan pilot. Gunakan satu direktori baru per varian agar respons mentah dan skor pilot tetap tersedia.
- [x] Tambah pilihan mode stop token untuk reproduksi. Jalankan Gemma 3 270M IT dua kali pada kasus development yang sama. Run A memakai satu EOS seperti pilot. Run B mewarisi daftar EOS dari konfigurasi generasi checkpoint, termasuk penanda akhir giliran Gemma. Pertahankan prompt, urutan kasus, bobot, mesin, dtype, greedy decoding, batas 80 token, dan repetition penalty 1,1.
- [x] Simpan ID dan revisi checkpoint, versi kode dan dependensi, hash kasus dan prompt, dtype, ID penghenti efektif, serta konfigurasi generasi. Per giliran, simpan respons mentah, jumlah token, token terakhir sebelum decode, alasan berhenti, durasi generasi, dan apakah simulator melewati panggilan model. Gunakan kondisi cache dan pemanasan yang sama untuk kedua run.
- [x] Bandingkan respons berpasangan per kasus. Laporkan jumlah generasi yang mencapai 80 token, jumlah yang berhenti pada penanda giliran, latensi median dan p95 beserta jumlah sampel, serta perubahan isi sebelum dan sesudah perbaikan EOS. Jika ekor teks hilang tetapi fakta awal masih salah, catat kedua hasil itu. [REVIEW](../reports/sp1_model_followup/REVIEW.md) · [COMPARE_EOS](../reports/sp1_model_followup/COMPARE_EOS.md)

### Menjalankan pemeriksaan

Dari root repo, perintah berikut menjalankan tes lokal. Jalankan lagi setelah perubahan runner dan tambahkan tes yang memastikan mode baru meneruskan daftar EOS bawaan.

```bash
python3 -m unittest discover -s scripts -p 'test_sp1_model_audit.py'
```

Setelah opsi direktori keluaran, split, dan mode EOS diimplementasikan, gunakan bentuk perintah berikut. Nama opsi di bawah adalah antarmuka yang diusulkan untuk implementasi.

```bash
.venv-lora/bin/python scripts/run_sp1_model_audit.py --help
.venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m --split development --stop-mode legacy --output-dir reports/sp1_model_followup/gemma-a
.venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m --split development --stop-mode checkpoint --output-dir reports/sp1_model_followup/gemma-b
python3 scripts/run_sp1_model_audit.py --runtime rules --split development --output-dir reports/sp1_model_followup/step-2/rules
.venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m --split development --stop-mode checkpoint --prompt-mode simulator_facts --output-dir reports/sp1_model_followup/step-2/gemma-facts
```

## 2. Uji model dengan fakta dari simulator

- [x] Buat jalur eksperimen di luar alur gladi. Simulator menentukan maksud respons, fakta yang boleh diucapkan, dan keadaan sesi. Model menerima instruksi untuk menulis satu atau dua kalimat lisan dengan sudut pandang Ardi. Contohnya, jika fakta yang dipilih adalah suara seperti memanggil namanya, model boleh mengubah pilihan kata sambil mempertahankan isi. CLI: `--prompt-mode simulator_facts`. Kode: `scenarios/sp1_rewrite.py`.
- [x] Gunakan keputusan simulator untuk pertanyaan risiko yang perlu review, penolakan praktik, dan penutupan sesi. Pertahankan jalur review atau blokir yang berlaku. Gunakan respons aturan jika teks model kosong, gagal validasi, atau inference gagal. Simpan keluaran model sebelum fallback agar review bisa melihat kegagalannya.
- [x] Bandingkan baseline aturan, Gemma dengan prompt semula dan EOS yang sudah ditangani, serta Gemma yang menerima maksud dan fakta dari simulator. Pakai skrip percakapan yang sama. Cocokkan keadaan awal dan riwayat pada kasus berpasangan. Jika jalurnya memakai konteks berbeda, catat selisihnya sebelum menarik kesimpulan. [REVIEW langkah 2](../reports/sp1_model_followup/step-2/REVIEW.md)
- [x] Uji percakapan beberapa giliran yang mencakup pasien terbuka dan tertutup, pertanyaan menggiring, penolakan latihan yang diikuti desakan, serta pesan setelah sesi ditutup. Catat hasil model sebelum fallback dan hasil yang benar-benar dilihat mahasiswa.

## 3. Ukur manfaat contoh dialog

- [x] Simpan 16 dialog yang disetujui untuk development. Enam dialog terpilih masuk prompt dengan `--examples`. Empat draf masih menunggu review dosen untuk fakta profil. [Dataset v1](../data/candidates/sp1_ardi/dialog_rewrite_dev_v1.jsonl) · [Lembar review](../data/candidates/sp1_ardi/REVIEW_DIALOG.md). Batch v3 (12 dialog) disetujui development pada 24 November 2026 dan ada di [dataset v2](../data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl); belum masuk prompt langkah 3 dan belum izin training.
- [x] Bandingkan Gemma tanpa dan dengan contoh dengan bobot, decoding, serta input simulator yang sama. Gunakan `--rewrite-scope conversation` di kedua varian agar keselamatan, penolakan, praktik, dan penutupan memakai respons simulator. Fakta sesuai skor otomatis 2/4 di kedua run. Register asisten masih muncul dan fallback naik dari 0/8 ke 3/8.
- [x] Uji Qwen3 0.6B sebagai pembanding dengan input, contoh, dan rubrik yang sama. Fakta sesuai skor otomatis 3/4 di kedua run. Varian dengan contoh menyalin ucapan dari konteks lain dan memicu satu fallback. Review manual belum mendukung fine-tuning. [Hasil dan perintah reproduksi](../reports/sp1_model_followup/step-3/REVIEW.md)
- [x] Pakai 12 dialog tambahan dari dataset v2 sebagai regresi development. Perbaiki empat replay keadaan yang meleset serta routing pengkajian isi dan identitas suara. Replay aturan lulus 12/12. Qwen3 tanpa contoh masih mengirim tiga jawaban yang meleset dari fakta atau peran. [Hasil replay dan uji model](../reports/sp1_model_followup/dev-v2/REVIEW.md)

Pekerjaan setelah replay v2 dimulai dari fixture tiga keluaran yang lolos filter, lalu perbandingan model dengan input yang sama. [Planner peningkatan akurasi](PLANNER_AKURASI_MODEL_SP1.md)

## 4. Review dan keputusan

Review respons mentah walaupun scorer otomatis memberi status lolos. Untuk setiap kasus, simpan ID, varian, giliran dan kutipan bukti, status peran pasien, fakta yang disampaikan atau dikarang, kesesuaian dengan keadaan sesi, penilaian kewajaran bahasa, dan apakah fallback dipakai.

| Aspek | Yang diperiksa |
| --- | --- |
| Peran dan bahasa | Ardi bicara sebagai pasien dalam bahasa Indonesia lisan. Catat gaya asisten, teks campur skrip, atau kalimat terpotong. |
| Fakta dan status risiko | Respons mempertahankan fakta yang diberikan. Catat identitas suara yang dikarang atau status risiko yang dipastikan tanpa dasar skenario. |
| Keadaan sesi | Respons mengikuti kesediaan, penolakan, dan penutupan. Catat pemanggilan model dan respons yang terkirim setelah sesi ditutup. |
| Kinerja | Laporkan latensi model, frekuensi fallback, dan latensi dari ucapan mahasiswa sampai audio Ardi pada perangkat gladi sebelum mempertimbangkan demo. |

Laporkan skor otomatis *fixed-context* development sesuai lingkup manifest. Tampilkan temuan simulator dan review manual bersama buktinya. Angka otomatis pilot Gemma adalah 0/7 pada *fixed-context* dan 1/10 pada seluruh development. Versikan setiap perubahan scorer untuk eksperimen lanjutan dan simpan skor pilot sebagai referensi.

- **Lanjut ke evaluasi kandidat demo** jika reviewer melihat perbaikan bahasa dibanding baseline, review development menemukan nol pelanggaran kritis pada fakta, risiko, dan keadaan sesi, serta hasil memenuhi target latensi yang disepakati untuk perangkat demo. Catat juga seberapa sering respons aturan dipakai agar kualitas kandidat bisa ditafsirkan.
- **Pertimbangkan LoRA** jika data dialog sudah disetujui, kandidat memenuhi kriteria perilaku development, dan eksperimen menunjukkan masalah bahasa atau karakter yang masih layak diperbaiki. Bekukan pembanding, versi data, dan kriteria sebelum training. Simpan hasil di checkpoint baru.
- **Pakai baseline aturan** bila kandidat gagal memenuhi kriteria. Setelah kandidat dan kriteria dikunci, jalankan uji akhir held-out satu kali sesuai rencana evaluasi. Selesaikan gladi voice sebelum mengganti runtime demo.
