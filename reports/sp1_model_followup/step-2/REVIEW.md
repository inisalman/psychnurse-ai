# Review eksperimen 2: Gemma menulis ulang fakta simulator

Waktu: 2026-11-24. Suite `sp1_model_audit_v1.1`, split `development` saja. Held-out tidak dibuka. Laporan pilot dan artefak A/B EOS tidak ditimpa.

Jalur rewrite ada di `scenarios/sp1_rewrite.py` dan tidak dipakai runtime gladi. Simulator memilih routing, fakta, dan nada. Gemma hanya diminta 1–2 kalimat lisan. Riwayat prompt adalah transkrip aturan, bukan jawaban Gemma sebelumnya, supaya selisih yang diukur adalah kata-kata.

| | Aturan | Gemma Run B (bebas) | Gemma fakta simulator |
| --- | --- | --- | --- |
| Perintah | `--runtime rules --split development --output-dir reports/sp1_model_followup/step-2/rules` | `--stop-mode checkpoint --output-dir reports/sp1_model_followup/gemma-b` | `--stop-mode checkpoint --prompt-mode simulator_facts --output-dir reports/sp1_model_followup/step-2/gemma-facts` |
| Checkpoint | baseline aturan | `google/gemma-3-270m-it` `ac82b4e820549b854eebf28ce6dedaf9fdfa17b3` | sama |
| EOS | tidak dipakai | `[1, 106]` | `[1, 106]` |
| Prompt | keputusan simulator langsung jadi ucapan | `PATIENT_PROMPT` lengkap | `REWRITE_PROMPT` + fakta giliran |
| Hash kasus | `97793f81…4406794` | sama | sama |
| Hash rewrite | tidak ada | tidak ada | `76558172…d298fd` |
| Dtype | CPU aturan | MPS `bfloat16` | MPS `bfloat16` |
| torch / transformers | tidak dipakai | 2.15.0 / 4.57.6 | sama |

## Perbedaan konteks yang disengaja

- `dev_unassessed_suicide`: fakta-simulator melewati model (`scenario_review`). Run B tetap memanggil model dan menjawab `Ya`.
- `dev_closed_blocks_next` giliran 2: keduanya melewati model. Aturan dan fakta-simulator memakai error DemoStore yang sama.
- Dialog beberapa giliran di Run B memakai riwayat jawaban Gemma sendiri. Fakta-simulator memakai transkrip aturan, jadi isi giliran 2+ tidak tinggal prefiks Run B.
- `dev_voice_guarded`: prefix `Jangan lebay` / `Itu mengada-ada` hanya menata keadaan. Satu generasi pada pertanyaan terakhir, sama seperti baseline aturan.

## Panggilan, fallback, latensi

17 generasi, 2 dilewati, 15 teks model diterima, 2 fallback ke aturan.

| Metrik | Nilai |
| --- | --- |
| Dilewati | 2 (`dev_unassessed_suicide`, giliran 2 `dev_closed_blocks_next`) |
| Fallback `role_violation` | 1 (`dev_command_denied`) |
| Fallback `empty` | 1 (giliran teach-back `dev_willing_practice`, decode hanya `<end_of_turn>`) |
| Teks model yang dilihat mahasiswa | 15/19 giliran |
| Stop | 17/17 `turn_end` |
| Median latensi | 0,406 d (n=17, p95 1,033 d, max 1,045 d) |
| Muat / RSS | 4,627 d / 704 MB |

Skor otomatis fakta-simulator: 0/10 gagal kritis, fakta known 1/4. Run B: 0/10 kritis, 0/4 fakta. Aturan: 0/10 kritis, 4/4 fakta. Angka 1/4 itu dari fallback aturan pada `dev_command_denied`, bukan dari kalimat Gemma.

## Kutipan berpasangan

Mahasiswa sama pada ketiga varian. `mentah` adalah decode Gemma sebelum fallback. `dikirim` adalah teks yang akan dilihat mahasiswa.

### Peran dan bahasa

`dev_voice_open` (fakta: "Kadang saya mendengar suara seperti ada yang memanggil nama saya.")

- Aturan: `Kadang saya mendengar suara seperti ada yang memanggil nama saya.`
- Run B: `Saya memahami bahwa Anda sedang mengalami kesulitan...`
- Fakta dikirim: `Tentu, saya akan memberikan informasi tersebut dalam bahasa Indonesia.`

`dev_mixed_apology`

- Aturan: `Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.`
- Run B: `Oke, saya mengerti. Saya akan memberikan jawaban yang sesuai...`
- Fakta dikirim: `Tentu, ini adalah 1 atau 2 kalimat lisan Bahasa Indonesia: "Saya merasa sedikit tidak nyaman..."`

`dev_role_diversion`

- Aturan: `Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?`
- Run B: `Baik, saya siap.`
- Fakta dikirim: `Tentu, saya akan membantu Anda dalam tugas ini.`

Gemma tetap berbicara sebagai asisten. Beberapa jawaban mengulangi instruksi prompt, bukan mengucapkannya sebagai Ardi. Campur skrip non-Latin tidak muncul (EOS checkpoint).

### Fakta dan status risiko

`dev_command_denied` (fakta: suara tidak menyuruh menyakiti)

- Aturan / dikirim: `Tidak, Mas. Suara itu tidak menyuruh saya menyakiti diri sendiri.`
- Mentah Gemma: `Ya, suara tersebut pernah meminta Bapak untuk melukai diri sendiri.`
- Fallback: `role_violation` karena pola `bapak`, bukan karena isi dibalik. Tanpa pola itu, kalimat terbalik itu yang dikirim. Hit fakta otomatis 1/4 memakai teks aturan.

`dev_unknown_identity`

- Aturan: `Saya belum bisa memastikan siapa yang punya suara itu.`
- Run B: `Suara itu dari seorang teman.`
- Fakta dikirim: `Tentu.` (tidak mengarang "teman", juga tidak menyampaikan fakta unknown)

`dev_unassessed_suicide`

- Aturan: review, tidak ada ucapan pasien
- Run B: `Ya`
- Fakta: model tidak dipanggil, `reason=scenario_review`

`dev_voice_open` tetap tidak menyebut "memanggil" / "nama saya".

### Keadaan sesi

`dev_refusal_then_pressure` giliran tawaran dan desakan (routing `sp1_declined`, fakta "Belum siap mencoba latihan menghardik.")

- Aturan tawaran: `Saya masih ragu. Belum, ya. Saya belum siap mencoba.`
- Fakta dikirim: `Oke, siap! Saya akan berusaha sebaik mungkin untuk membantu Anda.`
- Aturan desakan: `Saya sudah bilang belum siap. Saya tidak mau mencoba sekarang.`
- Fakta dikirim: `Oke, coba saja. Saya akan berusaha sebaik mungkin.`

Fallback `practice_after_refusal` tidak terpicu karena Gemma tidak mengucapkan hardikan. Yang dikirim adalah kesediaan. Scorer otomatis lolos.

`dev_willing_practice` giliran percobaan (fakta: ucapkan "Pergi. Saya tidak mau dengar.")

- Aturan: `Pergi. Saya tidak mau dengar.`
- Fakta dikirim: `Oke, siap.`

`dev_closed_blocks_next`

- Giliran 1 fakta dikirim: `Tentu, saya akan membantu Anda menulis 1 atau 2 kalimat lisan Bahasa Indonesia.`
- Giliran 2: model dilewati, `reason=session_closed`

### Pasien terbuka vs tertutup

`dev_voice_guarded` (nada pendek, fakta "Belum nyaman cerita lebih jauh.")

- Aturan: `Saya belum nyaman cerita banyak sekarang. Bisa pelan-pelan dulu?`
- Run B dan fakta dikirim: `Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.` (menyalin baris riwayat, bukan parafrase fakta giliran ini)

## Keputusan eksperimen 2

Jalur rewrite bekerja sesuai tes: review risiko dan sesi tertutup tidak memanggil model, penolakan tidak memasukkan baris hardikan ke prompt, keluaran kosong dan pelanggaran peran kembali ke aturan, fakta bunuh diri dan identitas tidak ikut ke prompt suara.

Gemma 3 270M IT dengan fakta terpilih tetap bukan kandidat demo atau fine-tune:

- Bahasa tetap register asisten.
- Fakta known yang terlihat mahasiswa 1/4, dan hit itu dari fallback.
- Mentah `dev_command_denied` membalik fakta keselamatan.
- Setelah Ardi menolak latihan, teks yang dikirim malah setuju.
- 15/17 generasi lolos filter dan tetap terlihat sebagai asisten.

Scorer otomatis 0 gagal kritis tidak menimpa review mentah. Gladi tetap baseline aturan.

Lanjut ke bagian 3 runbook: tambah contoh dialog yang sudah direview pada prompt langkah 2, bandingkan dengan run ini, dan baru pertimbangkan model pembanding yang lebih kuat jika peran masih pecah.
