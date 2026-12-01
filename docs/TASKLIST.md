# Task list PsychNurse AI

**SP1 Ardi adalah satu-satunya target wajib demo akhir November 2026.** Prioritaskan briefing, percakapan voice Bahasa Indonesia, debrief setelah penutupan, dan percobaan ulang dengan satu perbaikan konkret. Validasi untuk latihan mandiri dan perluasan MVP ke SP2–SP4 punya kriteria tersendiri. [PRD](PRD.md) · [SDD](SDD.md)

## 1. Skenario dan rubrik SP1 Ardi

- [x] **Mulai di sini.** Tulis spesifikasi SP1 Ardi dengan briefing, tujuan, kondisi awal, fakta yang perlu ditetapkan, cara menutup sesi, dan contoh debrief dengan satu saran yang dapat dicoba. [Spec SP1](sp1-ardi/SPEC.md) · [JSON](../data/scenarios/ardi_sp1_v1.json)
- [x] Petakan langkah SP1 ke tindakan mahasiswa yang dapat diamati dan bukti dari Ardi. Cantumkan sumber sampai halaman dan tandai bagian yang perlu review dosen. [Pemetaan](sp1-ardi/MAPPING.md) · [Keputusan pemetaan SP Ardi](../data/evidence/pilot_v1/REVIEW_DECISIONS.md)
- [x] Buat rubrik komunikasi terapeutik dan pelaksanaan SP. Bedakan penjelasan, tawaran, kesediaan, percobaan, dan evaluasi. Gunakan teach-back untuk pemahaman dan demonstrasi ulang untuk keterampilan yang teramati. [Rubrik](sp1-ardi/RUBRIK.md)
- [x] Siapkan contoh transkrip yang mencakup latihan lengkap, penolakan yang dihormati, latihan belum ditawarkan, sesi ditutup setelah pasien bersedia, percobaan keliru, dan penjelasan ulang yang diikuti percobaan kedua. [Transkrip](sp1-ardi/TRANSKRIP_CONTOH.md)
- [ ] Minta dosen keperawatan jiwa meninjau skenario, rubrik, dan contoh bukti sebelum dipakai untuk penilaian pilot. Draft siap di `docs/sp1-ardi/`.

## 2. Pasien virtual dalam percakapan

- [x] Demo Ardi berbasis aturan sudah tersedia sebagai pembanding. [Panduan demo](DEMO_GUIDE.md)
- [x] Catat respons baseline pada dialog SP1, termasuk parafrasa, negasi, kutipan, dan ucapan campuran. [Baseline](../reports/sp1_baseline_responses_v1.json) · `python3 scripts/record_sp1_baseline.py`. Negasi "tidak mendengar" masih dijawab sebagai isi suara. Kutipan tanpa kata `suara`/`dengar` minta klarifikasi.
- [ ] Uji penafsiran dengan LLM menggunakan konteks percakapan. Bandingkan dengan baseline menggunakan aturan perubahan keadaan Ardi yang sama.
- [x] Jalankan alur SP1 di demo. Saat Ardi bersedia, sesi tetap berjalan untuk arahan, percobaan verbal, dan evaluasi mahasiswa. Pertahankan respons yang masuk akal saat Ardi meminta penjelasan, belum siap, atau mencoba dengan keliru.

### Pemilihan dan fine-tuning model dialog

- [x] Jalankan audit perbandingan model dialog SP1. Catat pilihan checkpoint untuk fine-tuning dan pilihan runtime untuk gladi berdasarkan hasil uji percakapan dan performa di perangkat demo. [Tasklist audit model SP1](TASKLIST_AUDIT_MODEL_SP1.md) · [Laporan pilot](../reports/sp1_model_audit_v1/SUMMARY.md). Belum ada checkpoint yang lolos gate kritis. Gladi tetap baseline aturan. Gemma 3 270M IT sudah diukur (gagal kritis 1/10, fakta known 0/4, register asisten). Uji akhir held-out belum dibuka.

## 3. Debrief dan percobaan berikutnya

- [x] Jalankan evaluasi AI setelah sesi ditutup. Tampilkan hasil komunikasi dan SP per kriteria, bukti transkrip bila tersedia, serta satu saran konkret untuk percobaan berikutnya. Evaluator aturan `scenarios/debrief.py`; belum perbandingan dengan dosen.
- [x] Cek bahwa kutipan cocok dengan transkrip dan kesimpulan mengikuti bukti. Saat pasien belum siap, tampilkan kredit untuk komunikasi yang terlihat dan status keterampilan belum bisa dievaluasi.
- [x] Tambahkan **Ulangi kasus yang sama**. Pastikan percobaan baru dimulai dari kondisi awal yang sama dan menerima masukan setelah sesi ditutup.

## 4. Gladi demo akhir November

- [x] Perbaiki regresi teach-back yang tercatat sebagai praktik dan Ardi yang berlatih setelah menolak. Uji kedua alur sampai debrief sebelum gladi. [Handoff setelah pilot](HANDOFF_SP1_SETELAH_PILOT.md) · tes di `scripts/test_demo_runtime.py` dan `scripts/test_debrief.py`.
- [ ] Uji voice sejak awal di perangkat demo. Rekam ucapan Bahasa Indonesia, koreksi transkrip sebelum kirim, lalu dengarkan respons Ardi. Uji jalur teks saat voice gagal dan putar ulang audio tanpa membuat giliran baru. Catat perangkat, browser, dan hasilnya.
- [ ] Jalankan skenario dan rubrik SP1 dari briefing sampai sesi ditutup. Baca debrief, pilih **Ulangi kasus yang sama**, lalu tunjukkan satu giliran yang menerapkan saran debrief. Simpan langkah menjalankan demo, contoh dialog, hasil gladi, dan keterbatasannya.

## 5. Verifikasi SP1 sebelum latihan mandiri

- [ ] Minta dosen dan AI menilai transkrip uji yang sama secara terpisah. Tetapkan ukuran kesesuaian sebelum uji final, catat perbedaan, dan perbaiki klaim keterampilan yang tidak didukung bukti.
- [ ] Tambahkan **Coba variasi kasus** dengan tujuan SP yang sama serta variasi pasien yang direview.
- [ ] Simpan hasil perbandingan dengan baseline dan keterbatasannya untuk portofolio. Evaluasi transfer ke stasiun dengan pasien standar manusia menjadi studi lanjutan.

## 6. Perluasan seluruh SP pasien

- [ ] Lengkapi dan uji SP2–SP4 halusinasi sesuai pemetaan Ardi. Catat bukti dan batas penilaian tiap sesi.
- [ ] Saat SP berikutnya siap, sediakan pilihan lanjut meski ada langkah yang terlewat. Teruskan riwayat hubungan tanpa menandai SP sebelumnya otomatis tercapai.
- [ ] Verifikasi jumlah, urutan, dan isi SP dari bab atau modul lengkap untuk keenam diagnosis lainnya. Catat sumber sampai halaman dan keputusan saat ada perbedaan kurikulum.
- [ ] Tambahkan skenario, rubrik, dan contoh uji per SP. Laporkan status tiap stasiun berdasarkan hasil review dan pengujian.

## Distribusi full-stack

- [x] Untuk SP1 Ardi (dan SP2–SP4), bangun alur akun mahasiswa, mulai latihan, simpan percobaan dan transkrip, buka kembali debrief di dashboard pribadi, lalu coba ulang. (`app_fullstack.py`, `scenarios/fullstack_store.py`, `web/app.html`; mendukung SP1–SP4 dan opsi `--llm-url` / `--seed-demo`; varian alternatif lokal juga ada di `app_portal.py`)
- [x] Simpan pemilik dan konteks setiap percobaan (`independent` vs `assignment`). Uji bahwa mahasiswa hanya dapat membaca latihan pribadinya sendiri dan bahwa bergabung ke kelas tidak membuka riwayat pribadi ke dosen. (`scripts/test_fullstack_dashboard.py` & `scripts/test_portal.py`: 403 lintas mahasiswa & 403 dosen ke latihan mandiri pra/pasca-gabung kelas)
- [x] Untuk tahap kampus, tambahkan kelas dan penugasan stasiun. Tampilkan penyelesaian kelas, pola kriteria yang terlewat, serta detail percobaan penugasan untuk dosen yang berwenang. (isolasi lintas dosen 403 & mode tinjauan baca-saja teruji)

## Eksplorasi jangka panjang

- [ ] Buat prototipe playground dengan ruang aktivitas, taman, dan Ardi. Uji alur berjalan, mendekati pasien, dan memulai satu sesi SP atas inisiatif mahasiswa.
- [ ] Uji percakapan ketika mahasiswa menawarkan pilihan tempat. Ardi dapat memilih tetap di lokasi awal atau berpindah. Jika berpindah, lanjutkan sesi dan transkrip yang sama.
- [ ] Tambahkan konteks lokasi dan preferensi Ardi ke skenario. Uji apakah debrief memakai bukti percakapan untuk menilai pemberian pilihan, perhatian pada privasi, dan respons terhadap keputusan pasien.
- [ ] Uji respons Ardi saat merasa tidak didengarkan atau diremehkan. Ia dapat membatasi percakapan, meminta ruang, atau menjauh. Uji apakah debrief menilai cara mahasiswa merespons batas tersebut dan mencatat langkah SP yang belum sempat dilakukan.
- [ ] Hubungkan pertemuan di playground ke debrief dan riwayat dashboard yang sama dengan latihan langsung.
