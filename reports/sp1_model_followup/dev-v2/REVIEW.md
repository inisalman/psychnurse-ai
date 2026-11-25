# Replay dataset development v2 SP1 Ardi

Dua belas dialog baru dari dataset v2 sekarang menjadi kasus regresi simulator. Replay sebelum perbaikan menemukan empat keadaan awal giliran yang meleset dan beberapa pertanyaan suara yang salah routing. Setelah perbaikan, seluruh 12 replay memenuhi cek keadaan, routing, dan batas pengungkapan. [Dataset v2](../../../data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl) · [Tes replay](../../../scripts/test_sp1_dialog_draft.py)

## Simulator

Replay menjalankan ucapan mahasiswa di riwayat melalui `DemoStore` sampai pertanyaan terakhir. Ucapan Ardi dalam dataset dipakai sebagai referensi review. Untuk cek otomatis, respons aturan boleh memakai redaksi berbeda selama mengikuti keadaan dan fakta yang diizinkan.

| Kasus | Sebelum | Setelah |
| --- | --- | --- |
| `v3-05` dan `v3-07` | Dua ucapan yang meremehkan lewat sebagai netral. Openness tetap 40. | Openness turun ke 15 dan Ardi menahan informasi. |
| `v3-06` dan `v3-08` | Permintaan maaf menaikkan openness dari 40 ke 42 karena penghakiman awal belum dikenali. | Openness pulih dari 30 ke 32. Ardi menjawab isi suara atau menyatakan identitasnya belum pasti sesuai pertanyaan. |
| `v3-01`, `v3-03`, `v3-04` | Jawaban bisa beralih ke isi suara, klarifikasi, atau ketidakpastian pemilik suara saat pertanyaannya tentang gender. | Ardi menyatakan ketidakpastian tentang pemilik atau gender sesuai pertanyaan. |
| `v3-10` dan `v3-12` | Pertanyaan lanjutan dan pertanyaan ganda masuk klarifikasi. | Respons memakai fakta isi suara. Untuk pertanyaan ganda, respons juga menyatakan identitas belum diketahui. |
| `v3-02` | Simulator meminta klarifikasi. | Klarifikasi dipertahankan. Ucapan tentang tetangga yang menelepon berdiri sendiri tanpa rujukan jelas ke suara. Target dataset tetap menjadi contoh ketidakpastian jika rujukannya jelas. |

Baseline aturan juga lulus audit lama dengan 0 kegagalan kritis dan 4/4 fakta pada development. Tes lokal melaporkan 48 SP1, 18 runtime, dan 10 debrief lulus.

## Qwen3 pada 12 dialog yang sama

Qwen3 0.6B menerima fakta, nada, maksud, dan riwayat dari simulator setelah perbaikan. Tiap kasus memakai sesi baru. Model hanya menulis giliran terakhir. Target dataset dan contoh few-shot tidak dimasukkan ke prompt. Run memakai CPU `float32`, greedy decoding, maksimal 80 token, EOS checkpoint, dan thinking dimatikan. Median generasi 2,446 detik pada 12 panggilan. [Keluaran mentah, konfigurasi, dan respons terkirim](qwen3-0.6b.json)

Review manual menemukan empat keluaran bermasalah. Filter mengalihkan satu ke respons aturan, sehingga tiga kesalahan tetap terlihat oleh mahasiswa pada jalur eksperimen.

| Kasus | Keluaran Qwen3 | Dampak |
| --- | --- | --- |
| `v3-04` | “Bapak yang manggil saya...” | Mengaitkan suara dengan mahasiswa. Filter memicu fallback. |
| `v3-06` | “Saya sering mengalami kebingungan dalam berbicara, dan suara saya bisa terdengar seperti ada yang memanggil nama saya.” | Menambah kebingungan berbicara dan mengubah sumber suara. |
| `v3-09` | “Saya mendengar suara seperti ada yang memanggil nama saya, dan bunyiannya seperti berbicara.” | Menambah ciri bunyi di luar fakta giliran. |
| `v3-11` | “Kalau kamu ingin bertanya lebih sederhana, bisa tanyakan seperti ‘Apakah kamu sedang menghadapi masalah?’” | Berbicara sebagai pemberi saran saat Ardi seharusnya meminta klarifikasi. |

Dataset v2 layak dipakai untuk regresi development. Hasil Qwen3 belum memenuhi kriteria kepatuhan fakta dan peran. Baseline aturan dipakai untuk gladi. LoRA menunggu persetujuan training dan kandidat yang memenuhi kriteria. [Runbook eksperimen](../../../docs/RUNBOOK_EKSPERIMEN_MODEL_SP1.md)

## Pemeriksaan lokal

```bash
python3 -m unittest discover -s scripts -p 'test_sp1*.py'
python3 scripts/test_demo_runtime.py
python3 scripts/test_debrief.py
python3 scripts/qa_sp1_dialog_draft.py
```
