# PsychNurse AI: Software Design Document

Status: Draft teknis untuk review. Bagian kondisi implementasi mendokumentasikan kode yang diperiksa.
Tanggal: 12 November 2026
Dasar kebutuhan: [PRD](PRD.md), disetujui pemilik proyek
Target demo akhir November 2026: SP1 Ardi dari briefing, dialog voice bergiliran, dan debrief hingga percobaan ulang. Target MVP: pengkajian dan SP1–SP4.

## 1. Tujuan dan batas desain

Memperluas simulator yang tersedia menjadi latihan voice dengan pasien fiktif yang konsisten dalam fakta, emosi, dan hubungan antarsesi. Pengkajian dan SP1 mendapat evaluasi paling mendalam. SP2–SP4 ditambahkan setelah evidence dan evaluasi dasar masing-masing tersedia.

Dokumen ini membedakan hasil inspeksi kode dari rancangan. Tidak ada training, pemasangan dependency, pemanggilan layanan voice, atau pengujian model langsung yang dilakukan dalam penyusunan dokumen ini. Nama modul baru di bawah merupakan usulan.

## 2. Audit awal implementasi

| Komponen yang diperiksa | Perilaku aktual | Kesenjangan terhadap PRD |
| --- | --- | --- |
| `scenarios/communication_classifier.py` | Pencocokan frasa dengan prioritas dismissive, apology, supportive, lalu neutral. | Belum membaca konteks percakapan; kata maaf saja bisa dianggap upaya perbaikan. |
| `scenarios/behavior_engine.py` | Menambah delta kategori pada state dan membatasi nilai 0–100. | Belum mempertimbangkan pengulangan, riwayat hubungan, atau keputusan mengakhiri sesi. |
| `scenarios/patient_simulator.py` | Mengklasifikasi pesan, menghitung state, memeriksa fakta, lalu menyiapkan jawaban langsung atau prompt. | Belum mengelola sesi lintas SP dan transaksi giliran lengkap. Prompt masih berisi contoh khusus Ardi. |
| `scenarios/clinical_fact_guard.py` | Aturan intent untuk sebagian pertanyaan profil dan keselamatan; fakta yang belum dikaji diarahkan ke review. | Bukan pemeriksa seluruh klaim model; perlu dukungan fakta obat dan aktivitas serta kesediaan membuka informasi. |
| `scenarios/response_validator.py` | Regex mendeteksi beberapa pola perpindahan peran dan respons kosong. | Tidak membuktikan kebenaran klinis; belum dipanggil dalam alur `respond` aplikasi yang diperiksa. |
| `scenarios/patient_llm.py` | Qwen2.5-0.5B-Instruct dengan adapter LoRA lokal; greedy generation dan pemilihan MPS/CUDA/CPU. | Loader dan konfigurasi berbeda dari aplikasi eksperimen; belum merupakan antarmuka model terpadu. |
| `app_lora_v2.py` | Gradio teks, state percakapan, reset, serta perbandingan base/LoRA. | Belum voice, sesi persisten, atau empat SP. State tetap dikembalikan sebagai state baru pada jalur scenario review meskipun history pasien tidak ditambah. |
| `data/scenarios/ardi_v1_1.json` | Profil, fakta unknown/unassessed, initial state, delta heuristik; review klinis masih pending. | Belum spesifikasi per SP, ingatan hubungan, program obat, atau aktivitas terstruktur. |
| `scripts/evaluate_base_vs_lora.py` | Enam probe satu turn, output JSON/CSV dan kolom skor manual. | Belum benchmark multi-turn, lintas SP, atau voice. |
| `pyproject.toml` | Python 3.13, Gradio, dataset dan pustaka analisis. | Torch/Transformers/PEFT tidak tercantum pada dependency proyek utama; lingkungan LoRA terpisah perlu diaudit sebelum perubahan dependency. |

Ini merupakan audit statis pada file tersebut, bukan klaim semua aplikasi atau tes repository sudah diverifikasi. Untuk perkembangan implementasi setelah audit awal, lihat [panduan demo lokal](DEMO_GUIDE.md).

## 3. Arsitektur target

```mermaid
flowchart TD
    A[Mahasiswa merekam ucapan] --> B[Speech-to-text]
    B --> C[Periksa dan konfirmasi transkrip]
    T[Input teks] --> C
    C --> D[Pengelola sesi dan giliran]
    D --> E[Classifier komunikasi dan konteks]
    E --> F[Behavior engine: usulan state]
    F --> G[Fact guard dan kebijakan keterbukaan]
    G --> H[Jawaban profil atau Patient LLM]
    H --> I[Validator respons]
    I --> J[Simpan giliran dan state secara atomik]
    J --> K[Tampilkan respons teks]
    K --> L[Text-to-speech]
    L --> M[Audio pasien]
    D --> N[(Penyimpanan sesi lokal)]
    J --> N
```

Registry sumber dan evidence menghasilkan aturan skenario yang direview secara offline. Produk tidak mengambil keputusan klinis dari pencarian internet langsung saat percakapan. Model mengekspresikan state; model tidak diberi kewenangan mengubah state, status review, fakta tetap, atau identitas sesi.

Untuk memerankan pasien, classifier menafsirkan ucapan mahasiswa dengan konteks percakapan dan meneruskan hasilnya ke behavior engine. Model dialog menghasilkan ucapan dari sudut pandang pasien berdasarkan profil, keadaan hubungan, dan SP yang sedang dijalankan. Skenario menetapkan fakta, tujuan SP, serta batas perilaku pasien. Variasi dialog dapat muncul pada pilihan kata, kesediaan bercerita, atau cara pasien menyampaikan keraguan. Evaluasi formatif berjalan setelah sesi ditutup.

## 4. Pembagian komponen

| Lokasi usulan | Tanggung jawab |
| --- | --- |
| `app_voice.py` | Antarmuka Gradio untuk rekaman, konfirmasi transkrip, audio, pemilihan SP, penutupan dan kelanjutan sesi. |
| `scenarios/turn_service.py` | Mengorkestrasi satu giliran, validator, penanganan kegagalan, dan commit tunggal. |
| `scenarios/session_manager.py` | Lifecycle sesi, pemisahan mahasiswa, resume, reset dan perpindahan SP. |
| `scenarios/session_store.py` | Penyimpanan SQLite lokal dengan transaksi dan kontrol revisi. |
| `scenarios/behavior_engine.py` | Memperluas engine yang ada melalui fungsi baru yang menerima konteks; menjaga API lama untuk regresi. |
| `scenarios/patient_llm.py` | Adapter inferensi yang dapat memilih base atau LoRA dengan konfigurasi tercatat. |
| `voice/stt.py`, `voice/tts.py` | Antarmuka penyedia speech-to-text dan text-to-speech yang dapat ditukar. |
| `data/evidence/`, `data/scenarios/` | Registry, evidence dan versi skenario; kandidat dan approved dibedakan. |
| `scripts/evaluate_simulator.py` | Evaluasi dialog lengkap serta hasil per profil dan SP. |
| `scripts/evaluate_voice.py` | Evaluasi transkripsi, keterpahaman audio, dan latensi. |

Aplikasi eksperimen lama tetap menjadi pembanding; alur baru diintegrasikan bertahap. Hindari memindahkan seluruh repository sekaligus.

## 5. Kontrak data

### Profil dan konfigurasi SP

Pertahankan struktur profil v1.1 melalui migrasi eksplisit ke versi baru. Tambahkan `schema_version`, `source_ids`, status review, dan daftar fakta dengan status known, unknown, atau unassessed. Nilai yang tidak diketahui tidak diubah menjadi penyangkalan.

Setiap konfigurasi SP berisi `sp_id`, tujuan latihan, fakta yang diizinkan, batas respons, initial snapshot untuk demo langsung, evidence pendukung, dan status review. SP2 memerlukan program obat fiktif yang direview; jika belum ada, sesi tidak diaktifkan. SP4 memuat aktivitas yang sesuai profil dan membedakan planned dari reported_completed. Perubahan progres skenario harus berupa peristiwa yang ditetapkan, bukan kesimpulan bebas model.

Pemetaan produk dikonfirmasi reviewer pada 13 November 2026: SP2 obat, SP3 bercakap-cakap, SP4 aktivitas. Identitas keterampilan disimpan terpisah dari nomor urutan agar variasi rujukan tidak mencampurkan isi sesi. Menyelesaikan edukasi obat tidak mengubah status menjadi obat diminum atau gejala membaik. Bila ada simulasi efek obat, pisahkan peristiwa pemberian, waktu simulasi, dan perubahan gejala yang direview dari perubahan trust/distress/openness. Tidak ada efek farmakologis otomatis atau syarat suara hilang sebelum SP berikutnya yang ditambahkan melalui keputusan pemetaan ini.

### Penyimpanan lokal

Gunakan SQLite untuk demo satu perangkat, tanpa server database tambahan. Data runtime ditempatkan dalam direktori yang dikecualikan dari Git. Skema minimum:

- `sessions`: session_id, learner_id pseudonim, profile_id/version, active_sp, lifecycle, revision, state, relationship_memory, scenario_progress, last_event_seq, created_at, updated_at.
- `turns`: turn_id unik, session_id, request_id unik per sesi, sequence, input_text_confirmed, response_text, state_before/after, classification, routing, validation, scenario/model/config versions, timings.
- `session_events`: perpindahan SP, resume, penutupan dan reset beserta versi dan waktu.

Isi kompleks dapat disimpan sebagai JSON tervalidasi. Histori dialog tetap disimpan sebagai sumber audit; ingatan ringkas menggunakan fakta dan kejadian terstruktur, bukan ringkasan bebas yang dapat menambah fakta. Timestamps disimpan UTC dan ditampilkan sesuai zona waktu pengguna.

Kode latihan pseudonim dipakai untuk melanjutkan latihan pada demo lokal. Kode bukan autentikasi aman dan bukan pengganti kontrol akses untuk deployment banyak pengguna. Permintaan selalu memeriksa pasangan learner_id/session_id; state tidak boleh disimpan pada variabel global bersama. Deployment publik memerlukan desain autentikasi tersendiri.

## 6. Lifecycle sesi dan SP

Lifecycle percakapan: `active` → `closing` → `closed`.

- Engine dapat mengusulkan penutupan berdasarkan konteks dan state. Nilai ambang merupakan parameter skenario yang direview, bukan skala klinis.
- Saat pasien menyatakan ingin berhenti, status menjadi closing. Satu giliran penutup mahasiswa diperbolehkan; balasan pasien kemudian menutup sesi. Kontrol akhiri sesi juga tersedia jika mahasiswa tidak mengirim penutup.
- Sesi closed tidak menerima turn dialog biasa. Resume membuat pertemuan berikutnya dengan riwayat yang sama dan mencatat event; kepercayaan tidak otomatis pulih.
- Ulangi kasus yang sama membuat percobaan baru dari snapshot awal sesi yang diulang. Riwayat percobaan lama tetap tersedia untuk debrief dan tidak ikut menentukan respons pasien pada percobaan baru.
- Coba variasi kasus membuat percobaan baru dengan variasi skenario yang direview, menggunakan tujuan SP yang sama.
- Perpindahan SP dalam latihan berkelanjutan meneruskan state, ingatan, dan fakta. Mahasiswa dapat lanjut tanpa menunggu seluruh kriteria pada SP sebelumnya terpenuhi.
- Pilih SP langsung untuk demo membuat sesi baru dari snapshot SP tersebut, diberi label demo langsung. Tidak menciptakan riwayat fiktif keberhasilan SP sebelumnya.
- Mahasiswa lain selalu mendapat sesi independen. Shared patient antar mahasiswa tidak termasuk MVP.

### Evaluasi formatif setelah sesi

Peran pasien dan evaluasi debrief memiliki tanggung jawab berbeda. Saat sesi aktif, pasien menjawab dan mencoba sesuai konteks serta skenario. Hasil evaluasi baru dibuat dari giliran yang tersimpan setelah sesi ditutup. Debrief tidak mengubah riwayat, fakta, atau kondisi pasien.

Evaluator memakai versi skenario dan rubrik yang berlaku pada percobaan tersebut. Hasil tiap kriteria memuat kesimpulan, rujukan ke giliran dan kutipan bila ada, serta status bukti yang belum cukup. Pemeriksaan sebelum menampilkan hasil memastikan kutipan cocok dengan transkrip dan kesediaan pasien tidak dicatat sebagai praktik. Debrief menampilkan hasil komunikasi terapeutik, pelaksanaan SP, dan satu sasaran percobaan berikutnya.

Status percakapan mencatat kesiapan pasien dan kesempatan berlatih secara terpisah dari hasil evaluasi. Saat pasien bersedia, sesi tetap aktif untuk arahan mahasiswa dan respons pasien. Percobaan verbal dan evaluasi oleh mahasiswa ditelusuri ke giliran yang mendukungnya. Untuk tindakan fisik di luar kemampuan observasi simulasi, debrief membatasi kesimpulan pada bukti yang tersedia.

## 7. Transaksi satu giliran

1. Rekaman dikonversi ke transkrip sementara; belum ada perubahan state. Mahasiswa memeriksa atau memperbaiki teks lalu mengonfirmasi pengiriman.
2. Validasi teks, kepemilikan sesi, lifecycle, request_id dan revision. Duplikasi request mengembalikan hasil tersimpan, bukan menjalankan engine ulang.
3. Baca snapshot sesi. Classifier menghasilkan kategori, matched evidence, dan metode. Context mencakup giliran sebelumnya dan kejadian hubungan yang relevan.
4. Engine menghitung kandidat state dan perilaku, tanpa menyimpannya. Pengulangan dismissal serta perbaikan hubungan dipertimbangkan melalui aturan terversi. Kata maaf tidak otomatis meniadakan penghakiman dalam pesan yang sama.
5. Fact guard memilih fakta yang boleh digunakan. Kebijakan keterbukaan dapat membatasi jawaban menjadi singkat atau menolak menjawab, sambil mempertahankan fakta. Untuk pertanyaan keselamatan, jawaban tidak boleh menghasilkan klaim risiko baru atau penyangkalan palsu.
6. Bangun respons langsung dari profil atau prompt berdasarkan profil, SP, kandidat state dan history terbatas. Hilangkan contoh Ardi yang tertanam untuk profil lain. Anggaran konteks menyisakan ruang untuk respons dan fakta tetap.
7. Validasi seluruh kandidat respons, termasuk respons langsung. Pemeriksaan otomatis mencakup pola role drift dan aturan fakta terstruktur yang dapat diperiksa; klaim bebas tetap memerlukan review manusia. Maksimum satu percobaan generasi ulang jika respons diblokir.
8. Jika tetap gagal atau fakta memerlukan scenario review, kembalikan status sistem terpisah; tidak ada commit state atau giliran pasien. Peringatan sistem tidak masuk history pasien dan tidak dibacakan sebagai suara pasien.
9. Commit user turn, respons, state, memory dan lifecycle secara atomik dengan pemeriksaan revision. Satu giliran aktif per sesi; revision conflict memerlukan pemuatan ulang, bukan commit di atas snapshot usang.
10. Tampilkan teks yang sudah disimpan, lalu hasilkan audio dari teks itu. Gagal TTS tidak membatalkan dialog. Retry audio menggunakan turn_id yang sama dan tidak memanggil model atau engine lagi.

Kegagalan sebelum commit tidak mengubah keadaan pasien. Status proses sementara mencegah pengiriman ganda; setelah crash, request dapat dicoba ulang dengan request_id yang sama. Inferensi tidak menahan transaksi database terbuka.

## 8. Desain emosi dan konsistensi

Pertahankan trust, distress, openness sebagai angka heuristik 0–100. Simpan parameter dan versi aturan dalam skenario. Tambahkan konteks seperti pengulangan dismissal, upaya perbaikan yang relevan, dan kejadian penolakan sebelumnya. Tidak ada nilai delta atau ambang baru yang dianggap final sebelum pilot dan review.

Engine mengembalikan `candidate_state`, `behavior_intent`, `disclosure_level`, `closure_intent`, dan alasan aturan untuk audit. Model hanya menerima deskripsi perilaku yang diperlukan. Penolakan, keraguan, dan jawaban pendek dibedakan dari permintaan mengakhiri sesi. Ingin tidur tidak otomatis dipetakan sebagai trust rendah.

Jawaban fakta langsung saat ini berisiko membuat pasien selalu terbuka meski trust rendah. Perlu varian respons yang direview per tingkat keterbukaan, dengan fakta inti tetap. Ketidaktersediaan fakta klinis tetap memicu review skenario, bukan dianggap pasien lupa atau menolak.

## 9. Voice dan pilihan teknologi

Kontrak minimum STT: audio sementara → transcript, detected_language bila tersedia, provider/model version, timings, error. Kontrak TTS: teks respons tersimpan + voice config → audio sementara, provider/model version, timings, error. Confidence hanya digunakan jika penyedia mendukung dan maknanya diuji.

Pemilihan penyedia belum final. Lakukan spike kecil pada M1 untuk membandingkan pemrosesan lokal dengan layanan eksternal, menilai dukungan Bahasa Indonesia, kejelasan, latensi, memori, kompatibilitas lingkungan, lisensi, biaya dan perlakuan data. Verifikasi dokumentasi resmi saat memilih dependency. Tidak menambahkan nama SDK atau API yang belum diperiksa sebagai keputusan implementasi.

Untuk M1, muat model dialog sekali dan batasi inferensi bersamaan. STT, inferensi dialog dan TTS dijalankan bergiliran; ukur penggunaan memori gabungan. Pisahkan lingkungan voice jika dependency berbenturan dengan lingkungan LoRA. Voice tidak memerlukan training STT/TTS dari scratch.

Rekaman mentah tidak dipersistenkan sebagai default. File sementara dibersihkan setelah transkripsi, saat error, dan melalui pembersihan saat startup untuk sisa crash. Audio TTS dapat dicache sementara berdasarkan turn_id dan versi suara lalu dihapus saat sesi dihapus. Durasi pembersihan ditetapkan saat spike. Pengiriman audio ke layanan eksternal harus dijelaskan sebelum digunakan; pemilihan layanan belum mengizinkan pengunggahan data secara otomatis.

## 10. Evidence, dataset dan eksperimen model

Registry sumber dan evidence item mengikuti PRD: provenance, lokasi pendukung, interpretasi, izin, keterbatasan dan review. Gunakan pemisahan kandidat, reviewed dan approved yang eksplisit. Hanya evidence approved yang menjadi dasar aturan aktif. Milestone awal tetap 3–5 sumber dan sekitar 10 item; SP2–SP4 memerlukan review tambahan.

Dataset mencatat source_ids, profile_id, scenario_id, status sintetis, generator/prompt version dan quality checks. Split dilakukan menurut profil/skenario dan kelompok asal dialog untuk membatasi kebocoran; dua profil evaluasi dan turunannya dilarang masuk training. Akses benchmark final dibatasi dalam proses pengembangan dan setiap pemakaian untuk tuning dicatat; benchmark yang dipakai tuning bukan lagi hasil held-out murni.

Bandingkan base, LoRA pilot dan varian baru pada input serta aturan simulator yang sama. Pisahkan evaluasi model murni dari pipeline lengkap agar jawaban fact guard tidak menutupi kegagalan model. Catat sumber respons direct/generated, tingkat blokir, retry dan kegagalan; tidak membuang kegagalan dari denominator.

Pada SP1 Ardi, gunakan demo berbasis aturan sebagai pembanding untuk menguji kontribusi model. Saat menguji penafsiran ucapan, gunakan skenario dan aturan perubahan keadaan yang sama. Saat menguji pembangkitan dialog, berikan profil, keadaan hubungan, dan konteks yang sama pada tiap pendekatan agar penilai dapat membandingkan kewajaran ucapan, konsistensi fakta, serta kecocokan respons dengan keadaan pasien.

Pembelajaran parameter terjadi pada training model, bukan pada perubahan angka state atau penyimpanan ingatan sesi. Training baru memerlukan estimasi data, parameter, memori dan compute terlebih dahulu. Eksperimen scratch terpisah; checkpoint dan hasil lama tidak ditimpa.

## 11. Rencana verifikasi

| Lapisan | Kasus utama |
| --- | --- |
| Regresi | Jalankan tes classifier, behavior engine, fact guard, simulator dan validator yang sudah tersedia sebelum serta setelah perubahan terkait. |
| State kontekstual | Dismissal tunggal vs berulang, maaf yang masih menghakimi, pemulihan bertahap, state tetap dalam rentang, fakta tidak berubah. |
| Giliran atomik | Input kosong, inference gagal, validator gagal, scenario review, duplikasi request, revision conflict dan retry setelah crash. |
| Sesi | Closing hanya menerima penutup, closed menolak dialog biasa, resume mempertahankan hubungan, reset mengisolasi konteks, mahasiswa lain tidak mewarisi riwayat. |
| SP | Pemilihan langsung vs kelanjutan, fakta obat sesuai profil, percakapan SP3 dan jadwal SP4 tanpa klaim pelaksanaan. |
| Debrief formatif | Hanya tersedia setelah penutupan, kutipan cocok dengan transkrip, kesediaan dibedakan dari praktik, penolakan dibedakan dari latihan belum ditawarkan, hasil komunikasi dan SP bisa berbeda, evaluasi tidak mengubah state. |
| Pengulangan | Kasus sama memulai ulang kondisi awal. Variasi memakai skenario yang direview dengan tujuan SP yang sama. Kelanjutan membawa riwayat relevan meski kriteria sebelumnya belum terpenuhi. |
| Voice | Izin mikrofon ditolak, audio kosong, kesalahan negasi, koreksi transkrip, gagal STT/TTS, retry audio tanpa turn baru. |
| Evaluasi generatif | Multi-turn pada satu profil pengembangan dan dua profil evaluasi; hasil per SP dan varian model. |

Reviewer menilai role, fakta, koherensi, bahasa dan emosi dengan rubrik eksplisit yang ditetapkan setelah pilot dan sebelum benchmark final. Laporkan numerator/denominator, contoh gagal, model/config, seed bila tersedia, versi evidence/skenario/dataset, perangkat dan jaringan.

Voice mencatat error transkripsi terhadap transkrip acuan, kesalahan makna penting, keterpahaman audio, dan latensi median/p95 dari pengiriman rekaman sampai audio pertama siap diputar. Waktu mahasiswa memeriksa transkrip dicatat terpisah dari waktu komputasi. Anggaran latensi dan ambang kualitas belum disetujui; tetapkan setelah pengukuran spike, sebelum uji final. Semua kasus lifecycle dan isolasi harus lulus; setiap SP memiliki hasil evaluasi sendiri.

## 12. Urutan implementasi kolaboratif

1. Fondasi evidence: registry, schema evidence, contoh kecil dan review pemilik proyek. Tidak menghasilkan dataset besar.
2. Audit runtime dan jalankan regresi yang relevan; tetapkan kontrak skenario/sesi dan lingkungan dependency yang dapat direproduksi.
3. Implementasikan transaksi giliran, integrasi validator, serta lifecycle sesi pada jalur teks. Gunakan pengkajian/SP1 untuk pilot emosi.
4. Lakukan spike voice sejak awal, pilih STT/TTS berdasarkan hasil, lalu integrasikan satu percakapan voice lengkap.
5. Lengkapi jalur demo SP1 Ardi dari briefing sampai debrief dan pengulangan kasus yang sama. Uji voice pada perangkat demo dan lakukan gladi sampai mahasiswa menerapkan satu saran debrief pada percobaan kedua.
6. Untuk latihan mandiri SP1, bandingkan penilaian AI dengan dosen pada transkrip yang sama. Tambahkan variasi kasus yang direview.
7. Tambahkan evidence dan skenario SP2–SP4 secara bertahap, termasuk penerusan riwayat lintas pertemuan dan pilihan SP langsung dari kondisi awal yang terdokumentasi. Bekukan konfigurasi evaluasi, jalankan benchmark dialog dan voice per SP, lalu laporkan hasil dan keterbatasannya.

Setiap milestone menghasilkan perubahan kecil, penjelasan input/output, hasil tes aktual dan review sebelum pindah ke milestone besar berikutnya. Jika kapasitas tidak cukup, laporkan status tiap SP secara terbuka dan sepakati penyesuaian cakupan; jangan menurunkan kriteria diam-diam.

## 13. Keputusan yang masih perlu bukti atau review

- Penyedia STT/TTS, batas durasi rekaman dan ukuran file, format audio, serta anggaran latensi/memori dari spike.
- Parameter emosi kontekstual, aturan penutupan dan varian keterbukaan dari evidence dan review.
- Fakta obat dan aktivitas fiktif serta kondisi awal masing-masing SP.
- Rubrik, jumlah percakapan evaluasi dan ambang kualitas generatif.
- Masa simpan sesi, mekanisme kode latihan, dan tanggal demo pasti.

SDD ini siap menjadi pegangan implementasi bertahap; tidak menyatakan komponen usulan sudah dibangun atau tervalidasi klinis.
