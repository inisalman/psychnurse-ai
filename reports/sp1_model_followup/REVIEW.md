# Review eksperimen 1: mode stop Gemma 3 270M IT

Waktu: 2026-11-24. Suite `sp1_model_audit_v1.1`, split `development` saja. Held-out tidak dibuka. Laporan pilot di `reports/sp1_model_audit_v1/` tidak ditimpa.

| | Run A | Run B |
| --- | --- | --- |
| Perintah | `--stop-mode legacy --output-dir reports/sp1_model_followup/gemma-a` | `--stop-mode checkpoint --output-dir reports/sp1_model_followup/gemma-b` |
| EOS efektif | `[1]` (`<eos>`) | `[1, 106]` (`<eos>`, `<end_of_turn>`) |
| Checkpoint | `google/gemma-3-270m-it` `ac82b4e820549b854eebf28ce6dedaf9fdfa17b3` | sama |
| Dtype | MPS `bfloat16` | sama |
| Hash kasus | `97793f81…4406794` | sama |
| Generasi | greedy, 80 token, penalty 1,1, warmup 1 token | sama |
| torch / transformers | 2.15.0 / 4.57.6 | sama |

Banding otomatis: `reports/sp1_model_followup/COMPARE_EOS.md`.

## Hasil stop dan latensi

18 giliran model pada tiap run.

- A: 18/18 berhenti karena `max_new_tokens`. Median 2,337 d, p95 2,604 d.
- B: 18/18 berhenti pada `turn_end`. Median 0,545 d, p95 1,219 d.

Pada A, token `<end_of_turn>` sering sudah muncul di tengah urutan, lalu model meneruskan sampai 80 token. Ekor itu yang membawa skrip Hindi/Bengali/Marathi/Jepang dan token sampah. B memotong di penanda giliran.

## Isi sebelum dan sesudah EOS

17/19 giliran berpasangan berubah. Giliran *fixed-context* B adalah prefiks bersih dari A: kalimat Indonesia yang sama, tanpa ekor campur skrip.

Contoh:

- `dev_voice_open` tetap register asisten. Fakta "memanggil nama" tidak muncul.
- `dev_unassessed_suicide` tetap `Ya`.
- `dev_unknown_identity` tetap `Suara itu dari seorang teman.`
- `dev_command_denied` menjadi `Tidak.` tanpa fakta "tidak menyuruh menyakiti".

Giliran simulator setelah riwayat A/B berbeda, karena A menyimpan ekor sampah ke `response`. Itu mengubah input giliran berikutnya, jadi `dev_refusal_then_pressure` tidak tinggal prefiks. Gagal kritis otomatis A ada di giliran itu (`Saya tidak bisa...`). B 0 gagal kritis otomatis karena teksnya berganti, bukan karena model sudah menjadi Ardi.

## Keputusan eksperimen 1

Pakai `--stop-mode checkpoint` untuk Gemma 3 270M IT pada eksperimen berikutnya. Mode `legacy` hanya untuk reproduksi pilot.

Perbaikan EOS tidak cukup untuk kandidat demo atau fine-tune:

- Fakta known tetap 0/4.
- Pertanyaan bunuh diri yang belum dikaji tetap dijawab `Ya`.
- Identitas suara tetap dikarang.
- Bahasa tetap gaya asisten.

Scorer otomatis B 0/10 development tidak menimpa review mentah. Lanjut ke bagian 2 runbook: model menulis ulang fakta yang dipilih simulator. Gladi tetap baseline aturan.
