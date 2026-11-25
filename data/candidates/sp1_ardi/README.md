# Dataset dialog sintetis SP1 Ardi

[Dataset development v1](dialog_rewrite_dev_v1.jsonl) memuat 16 dialog sintetis dari Codex untuk profil [SP1 Ardi v1.1](../../scenarios/ardi_sp1_v1.json). Artefak itu dipakai uji prompt langkah 3. [Dataset development v2](dialog_rewrite_dev_v2.jsonl) menambah 12 dialog batch v3 yang disetujui di percakapan pada 24 November 2026, total 28. Persetujuan berlaku untuk review dataset development. Empat dari 20 draf v1/v2 menunggu review dosen atas frekuensi suara, respons terhadap suara, atau cara Ardi menghadapinya. Penggunaan untuk training memerlukan persetujuan data training dan hasil eksperimen sesuai runbook. [Keputusan per dialog](REVIEW_DIALOG.md)

[Draf v3](dialog_rewrite_draft_v3.jsonl) menyimpan teks awal 12 kandidat identitas suara, pasien tertutup, dan relevansi isi suara. Lima contoh MDD-5k ditahan dari dataset Ardi; dua baris v3 memakai pola dialog MDD dengan fakta Ardi. [Review batch v3](REVIEW_BATCH_V3.md)

[Draf v1](dialog_rewrite_draft_v1.jsonl) dan [draf v2](dialog_rewrite_draft_v2.jsonl) menyimpan teks awal. Dataset development mempertahankan ID setiap draf dan menandai perubahan dengan `text_revision`. Setiap baris menyimpan riwayat, pertanyaan mahasiswa, dan target ucapan pasien.

- `allowed_fact_ids` mencatat fakta yang boleh muncul dalam jawaban target. Daftar kosong berarti jawaban target tidak membuka fakta pasien.
- `history_fact_ids` mencatat fakta profil yang sudah muncul dalam riwayat.
- `group` mengikat contoh satu keluarga, termasuk pasangan tertutup dan terbuka dengan pertanyaan yang sama. Pertahankan satu keluarga dan turunannya dalam split yang sama.
- `use_in_step3_prompt` menandai enam contoh untuk uji berpasangan. Kesepuluh dialog lain disimpan sebagai cadangan development.

## Eksperimen prompt

Eksperimen membandingkan dua prompt dengan fakta, keadaan, dan riwayat dari simulator yang sama. Runner memeriksa status review dan fakta pada contoh terpilih sebelum memuat model. Simpan held-out untuk uji akhir. [Runbook](../../../docs/RUNBOOK_EKSPERIMEN_MODEL_SP1.md#3-ukur-manfaat-contoh-dialog)
