# Integrasi demo PsychNurse, 13 November 2026

## Hasil yang tersedia

Aplikasi lokal baru `app_demo.py` menyediakan percakapan berbasis aturan dan fakta Ardi, browser voice input menjadi draf transkrip, pembacaan respons, hubungan kontekstual, sesi persisten SQLite, pemulihan pertemuan, empat pilihan SP, dan ekspor JSON. Aplikasi ini tidak mengganti eksperimen Qwen dan tidak menggunakan keluaran Qwen sebagai fakta pasien.

Tampilan menggunakan latar terang, teks gelap, aksen hijau untuk tindakan utama, area transkrip sebagai fokus, dan panel debug terpisah. Pilihan ini mendukung membaca wawancara dan membedakan tindakan kirim dari pengaturan. Kontrol memiliki label, fokus keyboard, status aria-live, dan pembungkusan pada lebar kecil. Antislop diterapkan selama pengerjaan sesuai pilihan pemilik. Pemeriksaan viewport kecil belum dilakukan langsung di browser.

## Bukti verifikasi

- `scripts/test_demo_runtime.py`: 9 tes lulus. Cakupan mencakup transisi hubungan, closing/farewell, unknown safety tanpa commit, safety ketika tertutup, idempotensi dan revision conflict, isolasi mahasiswa, persistensi, SP dan aktivitas, serta perbedaan dua profil evaluasi.
- Tes engine kontekstual, engine lama, pipeline fact guard, dan response validator lama lulus. Validator lama memerlukan `PYTHONPATH=.` saat dipanggil sebagai skrip.
- Uji browser Brave pada localhost: membuat sesi, menanyakan isi suara, penghakiman, permintaan maaf, penghakiman berulang, salam penutup, pemblokiran kirim sesudah closed, dan pertemuan berikutnya. Trust tetap 13/openness 2 saat pertemuan berikutnya dibuka, sesuai keadaan sebelum resume.
- Tombol putar ulang menghasilkan status browser “Memutar jawaban pasien…”. Mutu suara dan rekaman mikrofon nyata belum dikonfirmasi; dukungan SpeechRecognition terdeteksi di browser, tetapi belum membuktikan layanan pengenalannya berhasil.
- Dua profil original synthetic evaluasi tersimpan di `data/evaluation/simulator_profiles_v1.json`, status draft pending owner review, tidak digunakan untuk training. Pemeriksaan profil bersifat deterministik, bukan bukti generalisasi LLM.

## Status terhadap target penuh

Demo rekayasa sudah dapat dijalankan dengan `python3 app_demo.py`. Target produk klinis dan model generatif belum dinyatakan selesai. Hal yang masih membutuhkan pekerjaan/review:

1. Materi, aturan perubahan emosi, dan varian respons memerlukan review klinis; kesepakatan rubrik terdahulu tidak otomatis menyetujui konten baru.
2. SP1–SP4 saat ini percakapan terbatas. Belum ada program obat terverifikasi, evaluasi pelaksanaan teknik menghardik, atau bukti bahwa keterampilan/aktivitas telah dilakukan. Respons SP tidak otomatis membuktikan gejala membaik.
3. Pengujian rekaman mikrofon dan kualitas suara Indonesia perlu dilakukan langsung di perangkat pengguna. Speech recognition browser dapat memakai layanan eksternal dan internet.
4. Classifier berbasis frasa terbatas dalam negasi, kutipan, konteks, dan variasi bahasa. Belum menjadi alat penilaian mahasiswa.
5. Model generatif tetap perlu eksperimen terkontrol pada data lebih luas dan evaluasi terpisah. Mode aturan ini tidak boleh dilaporkan sebagai perbaikan bobot Qwen.

Panduan penggunaan dan batas teknis tersedia di `docs/DEMO_GUIDE.md`.
