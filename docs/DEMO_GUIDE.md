# Menjalankan demo PsychNurse

Jalankan dari direktori proyek:

```bash
python3 app_demo.py
```

Buka http://127.0.0.1:8765 di browser. Server hanya mendengarkan koneksi lokal dan tidak memuat model, jadi tidak memerlukan environment LoRA. Data percakapan sintetis disimpan di `data/local_demo/sessions.sqlite3`. Ini demo satu komputer dengan kode latihan pseudonim, bukan sistem autentikasi atau deployment publik.

## Mencoba alur

1. Isi kode latihan dan pilih SP1, lalu mulai latihan baru. Baca briefing SP1 di panel atas.
2. Tanyakan apa yang didengar Ardi. Jawaban berasal dari profil original synthetic Ardi, bukan profil MDD patient_830.
3. Uji ucapan menghakimi, lalu minta maaf. Perhatikan pasien tetap ragu setelah maaf. Angka trust/distress/openness bisa dilihat pada catatan pengembang; angka ini heuristik simulasi.
4. Ulangi penghakiman sampai pasien meminta berhenti. Beri salam penutup. Setelah itu ucapan biasa diblokir sampai memilih pertemuan berikutnya atau **Ulangi kasus yang sama**. Ulangi kasus memulai trust/distress/openness dari awal; pertemuan berikutnya membawa hubungan yang sama.
5. Untuk alur SP1 lengkap: kaji isi suara, jelaskan menghardik (`pergi, saya tidak mau dengar`), tawarkan latihan, minta Ardi mengucapkan kalimat, tanyakan rasanya, lalu tutup sesi dan baca debrief.
6. Lanjutkan pertemuan. Hubungan tidak otomatis kembali ke awal. Berpindah SP juga mempertahankan hubungan dan tidak menandai keterampilan sudah dikuasai.
7. Mulai latihan baru dengan kode mahasiswa berbeda untuk memperoleh hubungan independen. Pulihkan latihan tersimpan untuk kembali ke sesi kode itu pada browser yang sama.
8. Unduh catatan JSON untuk evaluasi. File berisi respons, kategori komunikasi, routing, state per giliran, debrief SP1, dan rencana aktivitas yang baru dibicarakan.

## Voice

Mulai rekam, ucapkan kalimat, selesai rekam, lalu periksa teks sebelum menekan kirim. Rekaman/transkripsi saja tidak memanggil backend dan tidak mengubah state. Pembacaan jawaban dapat dimatikan atau diulang tanpa membuat giliran baru.

Voice menggunakan Web Speech API browser. Pengenalan ucapan tidak tersedia pada semua browser; sebagian implementasi menggunakan layanan server browser dan memerlukan internet. Teks tetap dapat digunakan jika mikrofon ditolak, transkripsi gagal, atau API tidak tersedia. Ketersediaan suara Indonesia untuk TTS bergantung perangkat. Mikrofon dan mutu audio percakapan nyata belum diuji otomatis oleh agen; lakukan uji langsung dengan ucapan fiktif sebelum demo. Referensi: [SpeechRecognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) dan [SpeechSynthesis](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis).

## Cakupan dan batas yang masih terbuka

Mode ini memberi baseline deterministik untuk menguji orkestrasi. Qwen belum dipakai untuk menghasilkan jawaban di mode ini; hasil eksperimen Base/LoRA terdahulu tetap disimpan terpisah. Kalimat bebas di luar cakupan aturan dapat menghasilkan permintaan klarifikasi; classifier berbasis frasa belum memahami negasi dan konteks bahasa secara menyeluruh. Jawaban template belum divalidasi klinis.

SP1 menyediakan pengkajian, penjelasan menghardik, kesediaan/penolakan, percobaan verbal, dan debrief formatif. Debrief tidak menyatakan teknik berhasil atau suara hilang. Spec dan rubrik masih menunggu review dosen (`docs/sp1-ardi/`). SP2 mendukung percakapan awal; nama, dosis dan program obat belum ada di profil dan pertanyaannya memicu review skenario. SP3 mendukung ajakan bercakap-cakap. SP4 menyimpan usulan rencana, bukan pelaksanaan aktivitas. Keempat sesi belum memenuhi seluruh kriteria penerimaan klinis PRD.

Dua profil evaluasi original synthetic tersedia di `data/evaluation/simulator_profiles_v1.json`, terpisah dari data training. Keduanya draft yang belum disetujui pemilik/penilai klinis. Tes backend memeriksa perbedaan isi pengalaman dan status keselamatannya; tes ini belum mengukur generalisasi LLM karena mode demo memakai aturan. UI utama tetap memakai Ardi.

Yang masih diperlukan untuk target proyek penuh: review kedua profil evaluasi, review rujukan/materi dan contoh ucapan SP1–SP4, evaluasi model generatif yang lebih mampu dengan konfigurasi tercatat, serta uji voice langsung. Jangan menyebut demo ini model klinis selesai atau hasil validasi independen.

## Verifikasi pengembang

```bash
python3 scripts/test_demo_runtime.py
python3 scripts/test_sp1_spec.py
python3 scripts/test_debrief.py
python3 scripts/test_sp1_baseline.py
python3 scripts/test_contextual_behavior.py
python3 scripts/test_behavior_engine.py
python3 scripts/test_fact_guard_pipeline.py
PYTHONPATH=. python3 scripts/test_response_validator.py
```

Sembilan tes runtime mencakup pemulihan bertahap, penutupan dan salam penutup, fakta keselamatan yang belum tersedia tanpa commit, fakta keselamatan ketika tertutup, idempotensi, revision conflict, isolasi mahasiswa, kelanjutan SP, rencana aktivitas, persistensi, dan input kosong. Ini pemeriksaan rekayasa perangkat lunak, bukan validasi kualitas klinis atau keterampilan mahasiswa.
