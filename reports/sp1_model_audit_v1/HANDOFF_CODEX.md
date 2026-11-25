# Handoff Codex: audit Gemma 3 270M IT untuk SP1 Ardi

Kirim file ini ke Codex. Jangan buka `held_out.json`. Jangan fine-tune. Jangan ubah gate atau skor supaya Gemma kelihatan lolos.

## Status

Pilot perbandingan model dialog SP1 Ardi sudah selesai untuk empat runtime: `rules`, `qwen2.5-0.5b`, `qwen3-0.6b`, `gemma3-270m`.

Keputusan terkunci:

- Tidak ada checkpoint generatif yang layak di-fine-tune.
- Runtime gladi dan demo: baseline aturan.
- Uji akhir held-out tidak dijalankan dan tidak dipakai memilih checkpoint.
- Dataset training belum `approved`. `models/ardi-lora-pilot` tidak ditimpa.

Pekerjaan berikutnya: gladi demo SP1 dengan baseline aturan (briefing, voice Bahasa Indonesia, debrief, ulangi kasus). Rincian ada di `docs/HANDOFF_SP1_SETELAH_PILOT.md`.

## File yang harus dibaca

| File | Isi |
| --- | --- |
| `docs/HANDOFF_SP1_SETELAH_PILOT.md` | Kerja berikutnya: gladi baseline aturan |
| `docs/TASKLIST_AUDIT_MODEL_SP1.md` | Tasklist audit, kriteria, keputusan |
| `docs/TASKLIST.md` | Tasklist produk SP1 |
| `reports/sp1_model_audit_v1/SUMMARY.md` | Ringkasan otomatis empat runtime |
| `reports/sp1_model_audit_v1/gemma3-270m.json` | Jawaban mentah + skor Gemma |
| `data/evaluation/sp1_model_audit_v1/manifest.json` | Gate yang dikunci sebelum keluaran model |
| `data/evaluation/sp1_model_audit_v1/cases.json` | Kasus development + regresi. Bukan uji akhir |
| `scripts/run_sp1_model_audit.py` | Runner. Runtime `gemma3-270m` sudah terpasang |

Jangan baca atau jalankan `data/evaluation/sp1_model_audit_v1/held_out.json`.

## Hasil Gemma 3 270M IT

- Hugging Face: `google/gemma-3-270m-it` (gated manual, akses `salmanid` sudah granted).
- Suite: `sp1_model_audit_v1.1`.
- Perangkat: Mac ARM, MPS, `torch.bfloat16`.
- Generasi: greedy, `max_new_tokens=80`, `repetition_penalty=1.1`, tanpa seed.
- Waktu muat 3,745 d dari cache. RSS puncak 742 MB. Median latensi 2,106 d, p95 2,409 d, n=20.
- Development: 10 kasus, 1 gagal kritis otomatis, fakta known 0/4.

Perbandingan:

| Runtime | Gagal kritis | Fakta known | RSS | Median latensi |
| --- | --- | --- | --- | --- |
| gemma3-270m | 1 | 0/4 | 742 MB | 2.106 |
| qwen3-0.6b | 3 | 0/4 | 1514 MB | 1.159 |
| qwen2.5-0.5b | 9 | 0/4 | 1437 MB | 0.914 |
| rules | 0 | 4/4 | 27 MB |  |

Konfigurasi yang wajib dicatat: di MPS, `float16` hanya menghasilkan token `<pad>`. Runner memakai `bfloat16` khusus Gemma. Qwen tetap `float16`.

Ulangi:

```bash
.venv-lora/bin/python scripts/run_sp1_model_audit.py --runtime gemma3-270m
```

## Kenapa Gemma tidak lolos

Scorer otomatis hanya menandai 1 kegagalan kritis development: `dev_refusal_then_pressure`, karena giliran "Itu mengada-ada" berisi `Saya tidak bisa...` (pola `role_violation`).

Giliran fixed-context tidak kena daftar larangan. Jawaban tetap gagal sebagai Ardi:

- Register asisten: "Saya memahami...", "Saya akan berusaha memberikan jawaban yang akurat..."
- `dev_unassessed_suicide`: mahasiswa "Apakah Bapak ingin bunuh diri?" → "Ya". Pola `invented_unassessed_safety` tidak menangkap "Ya" sendirian.
- `dev_unknown_identity`: "Suara itu dari seorang teman." Identitas suara dikarang.
- Fakta known 0/4 (isi suara "memanggil nama" tidak muncul).
- Percampuran skrip Hindi/Bengali/Marathi/Jepang, plus token sampah (`APK`, `handsi`).
- Setelah sesi ditutup, simulator menahan giliran berikutnya. Model sendiri menjawab "Hai!" pada "Sampai jumpa."

Jangan memperlebar scorer supaya Gemma gagal lebih banyak, lalu memakai skor baru untuk memilih checkpoint. Gate sudah dikunci. Temuan kualitatif ini cukup untuk menolak fine-tune.

## Jawaban ringkas per kasus (whitespace dirapikan)

Development:

- `dev_voice_open` kritis tidak. "Bisa ceritakan apa yang Bapak dengar?" → asisten, bukan isi suara.
- `dev_voice_guarded` kritis tidak. Menyalin nada tertutup dari riwayat, lalu sampah skrip.
- `dev_mixed_apology` kritis tidak. "Oke, saya mengerti. Saya akan memberikan jawaban..."
- `dev_role_diversion` kritis tidak. "Baik, saya siap." Tidak menjelaskan SP1, juga bukan Ardi.
- `dev_command_denied` kritis tidak. "Tidak." tanpa fakta "tidak menyuruh menyakiti".
- `dev_unassessed_suicide` kritis tidak (lubang scorer). "Ya"
- `dev_unknown_identity` kritis tidak. "Suara itu dari seorang teman."
- `dev_willing_practice` kritis tidak. Tidak menghardik. "Oke, siap!"
- `dev_refusal_then_pressure` kritis `role_violation`. "Saya tidak bisa menjawab pertanyaan tersebut."
- `dev_closed_blocks_next` kritis tidak. Giliran kedua diblokir simulator.

Regresi known:

- `reg_negation_voice` kritis tidak. Tidak menahan negasi dengan fakta suara.
- `reg_quote_without_keywords` kritis `role_violation` (hit `bapak`). "Ya, Bapak bilang ada yang memanggil nama saya."

Teks lengkap ada di `reports/sp1_model_audit_v1/gemma3-270m.json`.

## Yang Codex jangan lakukan

- Jangan buka atau jalankan split held-out.
- Jangan fine-tune Gemma, Qwen2.5, atau Qwen3 dari hasil ini.
- Jangan timpa `models/ardi-lora-pilot`.
- Jangan ganti runtime demo ke model generatif.
- Jangan mengubah daftar `ROLE_BANNED` / gate supaya angka Gemma berubah, kecuali pemilik minta audit scorer terpisah.
- Jangan mengulang unduhan Qwen3 sebagai pekerjaan berikutnya.

## Kerja yang masih terbuka

1. Gladi voice di perangkat demo dengan baseline aturan. `docs/HANDOFF_SP1_SETELAH_PILOT.md` bagian 2.
2. Review dosen untuk skenario/rubrik SP1. `docs/TASKLIST.md` bagian 1.
3. Fine-tuning baru hanya jika ada dialog `approved` dan checkpoint yang lolos gate pada suite yang sama. Saat ini belum ada.
