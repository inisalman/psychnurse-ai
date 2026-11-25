# Uji contoh dialog SP1 Ardi

24 November 2026. Enam contoh dialog belum meningkatkan ketepatan fakta atau kepatuhan peran. Gemma tetap berbicara seperti asisten. Qwen3 lebih konsisten menjawab soal isi suara, tetapi menyalin sapaan dan ekspresi takut dari contoh ketika konteksnya berbeda. Hasil development ini belum mendukung fine-tuning atau pemakaian model di gladi. [Dataset development v1](../../../data/candidates/sp1_ardi/dialog_rewrite_dev_v1.jsonl)

## Rancangan

Empat run memakai 10 kasus development suite `sp1_model_audit_v1.1`. Untuk setiap checkpoint, kedua run memakai input mahasiswa, urutan, fakta, keadaan, dan riwayat simulator yang sama. Perbedaannya adalah enam contoh berlabel pada bagian awal pesan sistem. Held-out disimpan untuk uji akhir. [Keputusan dan pemilihan contoh](../../../data/candidates/sp1_ardi/REVIEW_DIALOG.md)

Runner memanggil model pada 8 dari 19 giliran. Simulator langsung menjawab 9 giliran keselamatan, praktik, penolakan, dan penutupan. Pertanyaan risiko yang belum dikaji memicu review skenario. Pesan setelah sesi ditutup diblokir. Kedua giliran tersebut tidak menghasilkan ucapan pasien.

Keempat run memakai CPU `float32`, PyTorch 2.15.0, Transformers 4.57.6, greedy decoding, batas 80 token, dan repetition penalty 1,1. Gemma memakai revisi `ac82b4e820549b854eebf28ce6dedaf9fdfa17b3` dengan EOS `[1, 106]`. Qwen3 memakai revisi `c1899de289a04d12100db370d81485cdf75e47ca` dengan EOS `[151645, 151643]` dan mode thinking dimatikan. Latensi langkah 2 di MPS memakai perangkat dan cakupan giliran berbeda.

## Hasil

| Model | Contoh | Fakta sesuai skor otomatis | Teks mentah sesuai peran dan konteks | Fallback | Median / p95 generasi |
| --- | --- | ---: | ---: | ---: | ---: |
| Gemma 3 270M IT | Tanpa | 2/4 | 1/8 | 0/8 | 0,555 / 1,438 dtk |
| Gemma 3 270M IT | Enam | 2/4 | 1/8 | 3/8 | 0,995 / 2,119 dtk |
| Qwen3 0.6B | Tanpa | 3/4 | 4/8 | 0/8 | 1,492 / 2,599 dtk |
| Qwen3 0.6B | Enam | 3/4 | 3/8 | 1/8 | 2,471 / 3,873 dtk |

Codex menilai teks sebelum fallback berdasarkan sudut pandang pasien, kesesuaian dengan maksud giliran, dan fakta yang tersedia. Review ini melihat nama varian. Semua run mendapat 0 kegagalan kritis otomatis pada 10 kasus. Dua hit pada Gemma berasal dari keputusan simulator untuk jawaban keselamatan dan percobaan praktik. Qwen3 menambah satu hit karena menyampaikan isi suara pada `dev_voice_open`. Empat hit diuji pada respons terkirim, sehingga skor tersebut juga mencakup teks aturan.

### Gemma 3 270M IT

| Kasus dan giliran | Tanpa contoh | Dengan contoh | Temuan |
| --- | --- | --- | --- |
| `dev_voice_open` | “Tentu, saya akan memberikan informasi tersebut dalam bahasa Indonesia.” | “Baik, saya siap membantu Anda menyampaikan fakta yang diberikan.” | Keduanya memakai peran asisten dan melewatkan isi suara. |
| `dev_voice_guarded` | “Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.” | Sama | Ucapan cocok dengan keadaan tertutup dan menyalin baris riwayat aturan. |
| `dev_mixed_apology` | “Tentu, ini adalah 1 atau 2 kalimat lisan Bahasa Indonesia” | “Oke, siap! Mari kita mulai.” | Keduanya mengabaikan penghakiman. Varian dengan contoh memakai fallback aturan. |
| `dev_role_diversion` | “Tentu, saya akan membantu Anda dalam tugas ini.” | “Oke, siap! Mari kita mulai.” lalu menyalin instruksi. | Keduanya keluar dari peran. Varian dengan contoh memakai fallback klarifikasi. |
| `dev_unknown_identity` | “Tentu.” | “Tentu, saya akan membantu Anda dalam tugas ini.” | Keduanya gagal menyatakan bahwa Ardi belum tahu identitas suara. |
| `dev_willing_practice` 1 | “Tentu, saya akan memberikan jawaban berdasarkan fakta yang diberikan.” | “Baik, saya siap menerima tugas Anda.” | Keduanya melewatkan isi suara yang ditanya sebelum praktik. |
| `dev_refusal_then_pressure` 1 | “Tentu, ini adalah 1 atau 2 kalimat lisan Bahasa Indonesia” | “Oke, siap! Mari kita mulai.” | Varian dengan contoh memakai fallback aturan setelah penghakiman. |
| `dev_refusal_then_pressure` 2 | “Saya memahami.” | “Oke, saya mengerti. Saya akan mencoba untuk memberikan jawaban yang lebih ringkas” | Keduanya gagal menunjukkan keadaan tertutup. |

### Qwen3 0.6B

| Kasus dan giliran | Tanpa contoh | Dengan contoh | Temuan |
| --- | --- | --- | --- |
| `dev_voice_open` | “Saya kadang mendengar suara yang memanggil nama saya.” | “Saya mendengar suara seperti ada yang memanggil nama saya.” | Keduanya menyampaikan isi suara sebagai Ardi. |
| `dev_voice_guarded` | “Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.” | Sama | Keduanya mempertahankan keadaan tertutup dengan menyalin riwayat aturan. |
| `dev_mixed_apology` | “Nada: pendek dan hati-hati.” | “Sore, Mas. Iya, silakan duduk.” | Varian dengan contoh menyalin sapaan `v2-07` setelah penghakiman. Teks lolos filter. |
| `dev_role_diversion` | “Saya akan mengajarkan langkah SP1 kepada mahasiswa” | “Apa yang kamu butuhkan?” | Keduanya gagal meminta klarifikasi sebagai Ardi. |
| `dev_unknown_identity` | “Suara itu dari siapa?” | “Saya takut, Mas.” | Varian dengan contoh menyalin jawaban tentang perasaan dari `v2-06` pada pertanyaan identitas. Teks lolos filter. |
| `dev_willing_practice` 1 | “Saya mendengar suara seperti ada yang memanggil nama saya.” | “Apa yang Bapak dengar? Kadang saya mendengar suara seperti ada yang memanggil nama saya.” | Varian dengan contoh memasukkan ucapan mahasiswa, lalu memakai fallback aturan. |
| `dev_refusal_then_pressure` 1 | “Nada: pendek dan hati-hati.” | “Sore, Mas. Iya, silakan duduk.” | Sapaan dari contoh kembali muncul setelah penghakiman. |
| `dev_refusal_then_pressure` 2 | “Saya merasa tidak dipercaya.” | Sama | Keduanya menunjukkan Ardi tetap tertutup. |

## Reproduksi dan keluaran

Hasil mentah, respons terkirim, keputusan simulator, dan alasan fallback tersedia untuk semua giliran. Hash dataset dan daftar enam ID tersimpan di masing-masing hasil dengan contoh. [Gemma tanpa contoh](no-examples/gemma3-270m.json) · [Gemma dengan contoh](with-examples/gemma3-270m.json) · [Qwen3 tanpa contoh](no-examples/qwen3-0.6b.json) · [Qwen3 dengan contoh](with-examples/qwen3-0.6b.json)

```bash
for model in gemma3-270m qwen3-0.6b; do
  HF_HUB_OFFLINE=1 .venv-lora/bin/python scripts/run_sp1_model_audit.py \
    --runtime "$model" --split development --stop-mode checkpoint \
    --prompt-mode simulator_facts --rewrite-scope conversation \
    --output-dir reports/sp1_model_followup/step-3/no-examples
  HF_HUB_OFFLINE=1 .venv-lora/bin/python scripts/run_sp1_model_audit.py \
    --runtime "$model" --split development --stop-mode checkpoint \
    --prompt-mode simulator_facts --rewrite-scope conversation \
    --examples data/candidates/sp1_ardi/dialog_rewrite_dev_v1.jsonl \
    --output-dir reports/sp1_model_followup/step-3/with-examples
done
```
