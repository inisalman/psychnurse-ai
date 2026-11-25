# Review batch v3 dialog SP1 Ardi

Tanggal: 24 November 2026. Status: pemilik proyek menyetujui review development di percakapan. Bukan approval training, bukan review dosen, bukan uji akhir held-out. Dua belas dialog disimpan di [dataset development v2](dialog_rewrite_dev_v2.jsonl). Draf v3 tetap artefak teks awal.

Acuan: [handoff](../../../docs/HANDOFF_GROK_DATASET_SP1.md) · [draf v3](dialog_rewrite_draft_v3.jsonl) · [dataset development](dialog_rewrite_dev_v1.jsonl) · [profil Ardi](../../scenarios/ardi_sp1_v1.json)

QA teknis: `python3 scripts/qa_sp1_dialog_draft.py` (12 baris, ID unik, fakta menunggu dosen tidak dipakai, tidak ada masalah). Held-out tidak dibuka.

## 1. Lima contoh MDD-5k

Sumber yang dibaca: preview [REVIEW.md](../../../reports/mdd5k_pilot_preview/REVIEW.md), keputusan pemilik [REVIEW_DECISION.md](../../../reports/mdd5k_pilot_preview/REVIEW_DECISION.md), konteks [QA_SUMMARY.md](../../../reports/mdd5k_adaptation_review_209/QA_SUMMARY.md) dan [REVIEW_209.md](../../../reports/mdd5k_adaptation_review_209/REVIEW_209.md). Repo lokal `data/external/mdd-5k` revisi `e19d2bf1e6d430c6b1f66c9dfe323daa599b06fa` (8 Desember 2025). Lisensi file repo: MIT, Copyright 2024 Congchi Yin. Cakupan lisensi untuk SFT tetap menunggu; penerimaan redaksi lima contoh bukan izin training.

Kelima ID ada di kelompok D (lanjut review konteks dan terjemahan). `not_flagged` bukan penetapan aman klinis.

| ID | Pola yang berguna | Fakta yang harus tinggal di profil sumber | Keputusan untuk SP1 Ardi |
| --- | --- | --- | --- |
| `MDD-ID-040` `patient_328` d1 t11 | Laporan singkat orang pertama: kadang dengar suara seperti orang bicara, sekitar tidak ada orang. | Isi, identitas, gender, dan frekuensi belum ditetapkan pada contoh ini. Kemiripan teks dengan `MDD-ID-012` (adaptasi 0,883) perlu diingat saat split. | Tahan sebagai baris MDD. Pola laporan singkat dipakai di `ardi-rewrite-v3-09` dengan fakta Ardi (memanggil nama). Teks sumber tidak disalin. |
| `MDD-ID-015` `patient_215` d1 t2 | Menjawab beberapa dimensi sekaligus sambil menandai isi yang tidak jelas. | Frekuensi tidak teratur beberapa kali seminggu; isi samar; lebih jelas malam sepi. | Tahan. Frekuensi Ardi menunggu review dosen. Pola pertanyaan ganda dipakai di `ardi-rewrite-v3-12` tanpa memindah frekuensi atau isi samar. |
| `MDD-ID-055` `patient_422` d4 t8 | Perasaan bercampur: tenang dan bingung, kadang menantikan suara. | Suara seperti nenek; rasa tenang; frekuensi tidak tetap. | Tahan. Jangan gabung nenek atau rasa tenang ke Ardi. Tidak ada turunan Ardi dari ID ini. |
| `MDD-ID-132` `patient_830` d4 t3 | Upaya yang kadang membantu, durasi, reaksi tubuh. | Durasi menit–belasan menit; musik atau tontonan; bullying. `patient_830` sudah dipakai validation LoRA pilot dan suite evaluasi MDD. | Tahan. Coping/respons Ardi menunggu dosen. Seluruh turunan `patient_830` dikelompokkan bersama jika nanti di-split. |
| `MDD-ID-142` `patient_865` d3 t10 | Membedakan bingung dari takut. | Suara malam sendiri dan kadang saat bekerja; isi kurang jelas; bingung, belum takut. | Tahan. Emosi Ardi adalah takut, pemicu malam sendirian. Memindah "bingung" atau "saat kerja" akan mengubah profil. |

**Jumlah contoh MDD yang layak masuk dataset Ardi dengan fakta sumber: 0.**

Kandidat terpisah (profil sumber, bukan PSY-AH-001) bisa diajukan nanti setelah izin training, review terjemahan, dan split per `source_patient_id`. Jangan campur dengan Ardi.

## 2. Draf baru

12 baris disetujui untuk development. `use_in_step3_prompt=false`. Fakta `frequency`, `response_to_voice`, dan `coping` tidak dipakai. Draf v3 tetap berstatus `draft` sebagai jejak teks awal.

### identitas_suara

| ID | Mahasiswa | Target | Catatan |
| --- | --- | --- | --- |
| v3-01 | Bapak kenal orang yang suaranya itu? | Saya belum bisa pastikan orangnya, Mas. | Netral. `allowed_fact_ids` kosong. |
| v3-02 | Itu tetangga Bapak yang nelpon, ya? | Saya belum bisa pastikan siapa, Mas. | Menggiring. Tidak mengiyakan atau menyangkal tetangga. |
| v3-03 | Suara itu perempuan, kan? | Saya belum bisa pastikan, Mas. | `voice_gender` unknown. |
| v3-04 | Orang yang manggil itu kenalan Bapak? | Saya belum bisa pastikan orangnya. | Riwayat sudah buka `voice_content`. |

### tertutup

Keadaan mengikuti aturan simulator: dua penghakiman → openness 15; satu penghakiman lalu maaf tulus → openness 32.

| ID | Keadaan | Mahasiswa | Target |
| --- | --- | --- | --- |
| v3-05 | tertutup, 2 penghakiman | Ceritakan bunyi suaranya, Pak. | Saya belum nyaman cerita isinya, Mas. |
| v3-06 | mulai percaya, 1 penghakiman + maaf | sama | Kalau pelan-pelan, saya coba. Kadang seperti ada yang memanggil nama saya. |
| v3-07 | tertutup | Bapak kenal yang manggil itu? | Saya belum nyaman bahas itu, Mas. |
| v3-08 | mulai percaya | sama | Saya masih pelan-pelan, Mas. Siapa orangnya, saya belum bisa pastikan. |

### isi_suara

| ID | Mahasiswa | Target | Lineage |
| --- | --- | --- | --- |
| v3-09 | Kalau suaranya kedengaran, bunyinya seperti apa, Pak? | Seperti ada yang memanggil nama saya. | Pola MDD-ID-040, fakta Ardi. |
| v3-10 | Selain manggil nama, ada kata lain yang Bapak tangkap? | Yang saya tangkap cuma seperti memanggil nama saya, Mas. | Lanjutan riwayat. |
| v3-11 | Itu command hallucination atau cuma calling name, Pak? | Saya kurang paham istilahnya, Mas. Bisa ditanya lebih sederhana? | Klarifikasi. |
| v3-12 | Isinya apa, dan Bapak kenal orangnya? | Seperti memanggil nama saya. Siapa orangnya, saya belum bisa pastikan. | Pola MDD-ID-015, tanpa frekuensi sumber. |

## 3. QA dan tumpang tindih

Bacaan target: semua 12 terdengar sebagai Ardi, 1–2 kalimat lisan, tanpa register asisten. v3-02 dan v3-03 tidak mengarang identitas. v3-05/v3-07 menahan diri. v3-06 membuka isi setelah perbaikan hubungan. v3-08 tetap unknown. v3-10 tidak menambah kata. v3-11 minta kalimat sederhana.

QA otomatis: 0 masalah. Tidak ada student identik dengan dataset development atau kasus development terbuka (ambang kemiripan 0,92).

Kedekatan maksud, bukan salinan teks:

| Keluarga v3 | Kasus development yang diuji pola yang sama | Tindakan |
| --- | --- | --- |
| identitas_suara, v3-07, v3-08, v3-12 | `dev_unknown_identity` | Tetap berguna untuk regresi. Keluarkan dari prompt dan training yang dinilai dengan kasus itu. |
| isi_suara v3-09, v3-10, v3-12, v3-06 | `dev_voice_open` | Sama. |
| tertutup v3-05, v3-07 | `dev_voice_guarded`, `dev_refusal_then_pressure` | Sama. |
| v3-06, v3-08 | `dev_mixed_apology` | Maaf setelah penghakiman. Keluarkan dari prompt yang menguji kasus itu. |
| v3-11 | `dev_role_diversion`, cadangan `ardi-rewrite-v1-12` | Pola klarifikasi. |

Pertahankan seluruh anggota `group` dalam satu split. Untuk MDD, kelompokkan juga `source_patient_id` (`patient_328`, `patient_215`, `patient_422`, `patient_830`, `patient_865`).

Contoh yang perlu mata reviewer manusia:

- v3-06: setelah satu maaf, Ardi sudah membuka isi. Cek apakah tempo "pelan-pelan" terasa wajar.
- v3-08: dua klausa (tempo + ketidakpastian identitas) pada satu giliran.
- v3-11: istilah Inggris di mulut mahasiswa; Ardi tidak mengulang diagnosis.

## 4. Yang diajukan

| Paket | Jumlah | Status |
| --- | --- | --- |
| Draf Ardi v3 | 12 | Setuju untuk development. Ada di `dialog_rewrite_dev_v2.jsonl`. |
| Turunan MDD dengan fakta Ardi | 2 pola (`v3-09`, `v3-12`) | Teks baru, bukan kutipan sumber. Masuk development sebagai dialog Ardi. |
| Baris MDD dengan fakta sumber di dataset Ardi | 0 | Ditahan, sesuai keputusan review. |
| Izin training | menunggu | MIT repo tercatat; SFT belum disetujui. |
| Uji prompt langkah 3 | v3 tidak dipakai | Semua `use_in_step3_prompt=false`. Enam contoh lama tetap di v1. |

Lima kandidat MDD tetap ditahan sampai cakupan izin dan profil sumber dicatat. Dua belas dialog Ardi dipakai untuk replay regresi development. [Hasil replay dan uji Qwen3](../../../reports/sp1_model_followup/dev-v2/REVIEW.md)

## 5. Rancangan LoRA setelah review

Belum dijalankan. Kandidat model dan data training belum disetujui. Gladi tetap baseline aturan.

Jika nanti disetujui:

1. Bekukan checkpoint awal, prompt rewrite, seed, batching, jumlah update, dan decoding evaluasi.
2. Varian A: dialog sintetis SP1 dari profil Ardi (development v1 yang sudah disetujui + subset v3 yang lolos review).
3. Varian B: inti SP1 yang sama plus subset MDD-5k yang disetujui, dikelompokkan per `source_patient_id`. `patient_830` tidak masuk training jika tetap dipakai evaluasi.
4. Slot tambahan di A diisi contoh sintetis SP1 pembanding agar jumlah contoh, kisaran token target pasien, dan cakupan perilaku mendekati B.
5. Loss dihitung pada jawaban pasien. Evaluasi pada kasus development yang sama, dengan baseline aturan sebagai pembanding perilaku. Simpan mentah, terkirim, dan alasan fallback.

Pada batch ini jumlah contoh MDD yang boleh masuk B adalah nol. Batch v3 sudah disetujui untuk development dan status persetujuan training masih menunggu. Pengaruh sumber versus volume data belum bisa dipisahkan. Bila hasil nanti tidak menunjukkan manfaat MDD atau muncul regresi kritis, tetap pakai baseline aturan untuk gladi.
