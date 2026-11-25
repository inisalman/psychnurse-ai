# Handoff Grok untuk kurasi dataset SP1 Ardi

Siapkan batch kecil dialog pasien untuk menutup celah SP1 Ardi dan nilai apakah MDD-5k memberi variasi dialog yang berguna. Kerjakan kurasi dan QA sampai paket review siap dibaca pemilik proyek. Fine-tuning menunggu persetujuan dataset training dan kandidat model sesuai runbook.

## Acuan di repo

- Dataset development berisi 16 dialog yang disetujui untuk eksperimen. Empat draf yang menyentuh frekuensi, respons terhadap suara, atau cara Ardi menghadapinya masih menunggu review dosen. [Dataset dan batas review](../data/candidates/sp1_ardi/README.md) · [Profil Ardi v1.1](../data/scenarios/ardi_sp1_v1.json)
- Enam contoh prompt belum menaikkan skor fakta. Gemma 2/4 dan Qwen3 3/4 pada kedua varian. Review manual menemukan bahwa Qwen3 menyalin sapaan pembuka setelah penghakiman dan jawaban tentang rasa takut saat ditanya identitas suara. Simulator tetap menentukan fakta, keadaan, keselamatan, praktik, dan penutupan. [Uji prompt SP1](../reports/sp1_model_followup/step-3/REVIEW.md)
- Repo punya 209 draf adaptasi MDD-5k. Pemilik proyek menerima redaksi dan profil minimal untuk lima contoh. Cakupan itu perlu dicatat terpisah dari review klinis, pemeriksaan terjemahan, izin penggunaan data, dan persetujuan SFT. Pilot LoRA memakai tiga contoh training dan belum menunjukkan peningkatan perilaku yang konsisten. [Paket adaptasi](../reports/mdd5k_adaptation_review_209/REVIEW_209.md) · [Keputusan lima contoh](../reports/mdd5k_pilot_preview/REVIEW_DECISION.md) · [Pilot LoRA](../reports/mdd5k_comparison/PILOT_001_REVIEW.md)

## 1. Nilai lima contoh MDD-5k

Baca pertanyaan, jawaban, dan cabang sumber untuk kelima ID. Catat keputusan per ID dengan isi yang berguna, fakta yang perlu dipertahankan di profil sumber, dan alasan memilih atau menahan contoh. [Preview](../reports/mdd5k_pilot_preview/REVIEW.md) · [QA dan konteks sumber](../reports/mdd5k_adaptation_review_209/QA_SUMMARY.md)

| ID | Pola yang layak diperiksa | Risiko saat dipindah ke SP1 |
| --- | --- | --- |
| `MDD-ID-040` | Laporan suara singkat dalam sudut pandang orang pertama | Isi dan identitas suara belum ditetapkan pada contoh sumber. |
| `MDD-ID-015` | Menjawab beberapa dimensi sambil menyatakan ketidakpastian | Frekuensi serta isi suara adalah fakta profil sumber. |
| `MDD-ID-055` | Menyampaikan perasaan yang bercampur | Suara seperti nenek dan rasa tenang perlu tetap terikat pada profil sumber. |
| `MDD-ID-132` | Menjelaskan upaya yang kadang membantu | Durasi, musik, dan riwayat perundungan adalah fakta profil sumber. `patient_830` pernah dipakai untuk validation pilot, jadi tandai pemakaian terdahulu sebelum merancang split. |
| `MDD-ID-142` | Membedakan bingung dari takut | Suara saat bekerja dan perasaan bingung tetap terikat pada profil sumber. |

Untuk variasi Ardi, pakai pola dialog yang relevan lalu tulis jawaban dari fakta Ardi. Tandai hasilnya sebagai dialog sintetis turunan dan catat ID MDD yang menginspirasinya. Jika target jawaban mempertahankan fakta MDD, gunakan profil sumber yang sesuai dan ajukan sebagai kandidat terpisah. Catat repo, revisi sumber yang benar-benar dipakai, atribusi, serta cakupan lisensi data untuk penggunaan yang diusulkan. Biarkan status izin training menunggu jika bukti cakupan belum cukup. [Repo MDD-5k](https://github.com/lemonsis/MDD-5k) · [Lisensi repo](https://github.com/lemonsis/MDD-5k/blob/main/LICENSE)

## 2. Buat draf untuk celah perilaku SP1

Buat dua sampai empat kandidat per keluarga, maksimal 12 baris. Mulai dari fakta Ardi dan keadaan yang benar-benar tercapai di simulator.

1. **Identitas suara belum diketahui.** Buat pertanyaan netral dan pertanyaan menggiring dengan cara bertanya yang baru. Target mempertahankan ketidakpastian. Catat `voice_identity` sebagai fakta berstatus `unknown` dan kosongkan `allowed_fact_ids` jika target hanya menyatakan ketidakpastian.
2. **Pasien masih tertutup.** Buat konteks beberapa giliran setelah penghakiman dan contoh pembanding saat hubungan mulai pulih. Ucapan mengikuti keadaan pada giliran tersebut.
3. **Isi suara dan relevansi jawaban.** Buat pertanyaan yang meminta satu fakta dan pertanyaan lanjutan yang bergantung pada riwayat. Pastikan target menyampaikan isi suara yang diizinkan atau meminta klarifikasi ketika maksud mahasiswa belum jelas.

Simpan batch baru sebagai `data/candidates/sp1_ardi/dialog_rewrite_draft_v3.jsonl`. Pakai skema draf yang ada, termasuk ID, `group`, profil dan versi, keadaan, riwayat, `history_fact_ids`, `allowed_fact_ids`, ucapan mahasiswa, serta target pasien. Tambahkan penanda asal sintetis, model dan versi prompt jika tersedia, serta lineage MDD bila relevan. Beri status `draft` dan tulis alasan review per baris.

## 3. Verifikasi dan serahkan untuk review

- Cek JSONL, ID unik, fakta di target dan riwayat, serta konsistensi profil. Baca semua target sebagai ucapan pasien dan cek kecocokannya dengan pertanyaan terakhir. Catat contoh yang perlu revisi beserta buktinya.
- Cek duplikasi teks dan kemiripan maksud, fakta, serta riwayat terhadap kasus development. Contoh yang terlalu dekat dengan kasus development tetap bisa dipakai untuk diagnosis dan regresi. Keluarkan keluarga itu dari prompt dan data training yang akan dinilai dengan kasus tersebut. Pertahankan seluruh keluarga dialog, parafrasa, dan turunannya dalam satu split. Untuk adaptasi MDD, kelompokkan juga berdasarkan `source_patient_id`. Gunakan kasus terbuka untuk pemeriksaan ini dan sisihkan held-out untuk uji akhir.
- Simpan catatan review dan ringkasan QA di `data/candidates/sp1_ardi/REVIEW_BATCH_V3.md`. Sertakan keputusan lima ID MDD, daftar draf baru, status izin, tumpang tindih dengan development, dan jumlah kandidat yang layak diajukan. Jumlah contoh MDD yang layak bisa nol. Serahkan kedua file beserta keputusan apakah ada kandidat tambahan yang pantas diuji.

## 4. Rancang perbandingan LoRA setelah review

Jika kandidat model dan data training sudah disetujui, bandingkan checkpoint awal dengan dua adapter. Varian A memakai dialog sintetis SP1 yang dibuat dari profil Ardi. Tempatkan contoh turunan MDD pada varian B bersama inti dialog SP1 yang sama dan subset MDD-5k yang disetujui. Untuk mengukur pengaruh sumber, isi slot tambahan di A dengan contoh sintetis SP1 pembanding sehingga jumlah contoh, kisaran token target pasien, dan cakupan perilaku sebanding. Bila jumlah contoh belum cukup, laporkan bahwa pengaruh sumber dan volume data belum bisa dipisahkan.

Pakai checkpoint, prompt, seed, strategi batching, jumlah update, dan decoding evaluasi yang sama untuk kedua adapter. Hitung loss pada jawaban pasien. Evaluasi pada kasus development yang sama dengan baseline aturan sebagai pembanding perilaku. Review secara manual ketepatan fakta, peran pasien, respons terhadap keadaan, dan keluwesan bahasa. Simpan respons mentah, respons terkirim, alasan fallback, dan contoh perbaikan atau regresi. Jika hasilnya belum menunjukkan manfaat MDD-5k atau muncul regresi kritis, catat temuan dan pertahankan baseline aturan untuk gladi. [Runbook dan kriteria keputusan](RUNBOOK_EKSPERIMEN_MODEL_SP1.md#4-review-dan-keputusan)
