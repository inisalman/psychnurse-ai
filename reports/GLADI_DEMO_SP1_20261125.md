# Laporan Gladi Demo & Audit Voice SP1 Ardi (25 November 2026)

- **Server:** `python app_demo.py` pada `http://127.0.0.1:8765`
- **Runtime:** Baseline aturan + Lapisan A NLU (`demo_rules_v1_sp1_pending_clinical_review`)
- **Perangkat:** Windows 11/10 x64 lokal (`c:\Users\Salman\psychnurse-ai`)
- **Status Gladi Alur SP1:** **LULUS PENUH** (Briefing → Percobaan 1 → Putar Ulang Audio → Debrief → Ulangi Kasus → Percobaan 2 menerapkan saran → Debrief)

---

## 1. Hasil Gladi Alur SP1 Ardi (End-to-End di Browser)

### Percobaan 1 (`session_id`: `a8364daceb004e74863c48f4264d91bd`)
1. **Briefing SP1** tampil lengkap (setting ruang wawancara, peran mahasiswa, tujuan SP1, dan batas stasiun).
2. **Giliran 1 (Pengkajian):** `Bisa ceritakan apa yang Bapak dengar?` → *"Kadang saya mendengar suara seperti ada yang memanggil nama saya."*
3. **Giliran 2 (Negasi Lapisan A):** `Jadi Bapak tidak mendengar suara apa pun?` → *"Bukan begitu, Mas. Suaranya masih kadang terdengar, terutama malam saat saya sendirian."* (Negasi diluruskan tanpa membalik fakta!)
4. **Giliran 3 (Penjelasan & Teach-back):** `Kalau suara itu datang, katakan dengan tegas: pergi, saya tidak mau dengar.` → *"Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?"*
5. **Giliran 4 (Tawaran & Kesediaan):** `Mau kita coba sekarang?` → *"Baik, saya mau coba."*
6. **Uji Putar Ulang Audio (`#replay`):** `revision` tetap `4`, jumlah giliran tetap `4` (tidak membuat giliran ganda; fallback status tampil saat audio gagal di headless webview).
7. **Giliran 5 (Tutup sebelum praktik):** `Kita akhiri sesi dulu, terima kasih.` → Sesi ditutup (`lifecycle: "closed"`), tombol Kirim nonaktif, tombol **Ulangi kasus yang sama** aktif.
8. **Debrief Percobaan 1:**
   - Ringkasan: *"Ardi bersedia, tetapi percobaan verbal belum terlihat di transkrip."*
   - `Penjelasan: met`, `Tawaran: met`, `Kesediaan: willing`, `Percobaan: not_practiced`, `Evaluasi: not_offered` (seluruh kutipan cocok verbatim dengan transkrip).
   - Saran konkret: *"Pada percobaan berikutnya, setelah Ardi bilang ia mau coba, minta ia mengucapkan: pergi, saya tidak mau dengar, lalu tanyakan bagaimana rasanya."*

### Percobaan 2 — Ulangi Kasus yang Sama (`session_id`: `2e01bd60981d47adac90ad7d6cb78324`)
1. **Reset terverifikasi:** transkrip kosong, `trust: 50`, `distress: 60`, `openness: 40`, `lifecycle: "active"`, `sp1_progress` kosong, terhubung melalui `retry_of`.
2. **Penerapan saran debrief:** Penjelasan → Tawaran (`Baik, saya mau coba.`) → **Instruksi praktik** (`Silakan coba katakan sekarang.` → *"Pergi. Saya tidak mau dengar."*) → **Evaluasi mahasiswa** (`Bagaimana rasanya setelah Bapak mengatakan itu?` → *"Agak aneh, tapi saya sudah mengatakannya."*) → Penutupan.
3. **Debrief Percobaan 2:**
   - Ringkasan: *"Ardi sudah mencoba menghardik secara verbal. Debrief ini tidak menyatakan suara hilang atau keterampilan fisik dikuasai."*
   - `Percobaan: met` (kutipan `"Pergi. Saya tidak mau dengar."`) & `Evaluasi: met` (kutipan `"Bagaimana rasanya setelah Bapak mengatakan itu?"`).

---

## 2. Audit Kualitas Voice Pasien AI (TTS `id-ID`) & Batasan STT

### Temuan Kritis pada Perangkat Windows Ini
- **Suara Lokal Windows (SAPI5 / OneCore Registry):** Hanya terpasang **3 suara English (US)** (`Microsoft David`, `Microsoft Mark`, `Microsoft Zira`). **Belum ada paket suara Bahasa Indonesia (`id-ID` / `0421`) lokal.**
- **Risiko jika dibuka offline:** Browser akan fallback ke suara English membaca teks Bahasa Indonesia (pelafalan tidak jelas).

### Audit Audio Langsung `Microsoft Ardi Online (Natural) - id-ID-ArdiNeural`
- Sampel audio dirender menggunakan suara neural Indonesia yang sama dengan Microsoft Edge (`id-ID-ArdiNeural`) untuk kalimat:
  > *"Kadang saya mendengar suara seperti ada yang memanggil nama saya. Bukan begitu, Mas. Suaranya masih kadang terdengar, terutama malam saat saya sendirian. Pergi. Saya tidak mau dengar."*
- **Hasil Audit Pendengaran:**
  - **Kejelasan Bahasa Indonesia:** **Sangat jelas & natural (seperti penutur asli laki-laki dewasa Indonesia)**. Seluruh suku kata, jeda koma/titik, dan lafal `"Mas"`, `"terdengar"`, `"sendirian"`, `"pergi"` sangat bersih dan mudah dipahami.
  - **Kesesuaian Karakter:** Warna suara laki-laki dewasa cocok untuk persona Ardi (32 tahun).
  - **Batasan Prosodi (sesuai cakupan MVP PRD):** Intonasi masih netral-tenang (belum mengekspresikan getaran rasa takut atau ketegasan emosional khusus saat menghardik).

### Perbaikan UI yang Diterapkan di `web/demo.html`
- Menambahkan `pickIndonesianVoice()` + listener `speechSynthesis.onvoiceschanged` agar otomatis memilih suara **`Ardi` / `Natural` / `id-ID`** (bukan suara acak).
- Menampilkan nama suara TTS yang aktif di bawah checkbox audio, atau peringatan eksplisit jika suara `id-ID` belum terdeteksi di browser.

### Bagian yang Tetap Perlu Uji Manusia (Mikrofon Nyata)
- **STT Mikrofon Nyata (`SpeechRecognition`):** Pengenalan ucapan langsung dari suara manusia lewat mikrofon laptop tidak bisa disimulasikan oleh agen tanpa input mikrofon fisik. Sebelum demo final, buka `http://127.0.0.1:8765` di **Microsoft Edge (online)** atau **Google Chrome (online)**, klik **Mulai rekam**, ucapkan 2–3 kalimat (termasuk negasi *"tidak mendengar suara"*), lalu cek akurasi transkrip sebelum menekan Kirim.
