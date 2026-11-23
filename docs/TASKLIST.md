# Task list PsychNurse AI

Stasiun pertama adalah **SP1 Ardi**, dari briefing sampai mahasiswa bisa mencoba ulang dengan menerapkan feedback. Target jangka panjang mencakup seluruh SP pasien pada tujuh diagnosis keperawatan jiwa. [PRD](PRD.md) · [SDD](SDD.md)

## 1. Skenario dan rubrik SP1 Ardi

- [ ] **Mulai di sini.** Tulis spesifikasi satu stasiun dengan briefing, tujuan, kondisi awal Ardi, fakta yang perlu ditetapkan, serta cara menutup sesi.
- [ ] Petakan langkah SP1 ke tindakan mahasiswa yang dapat diamati dan bukti dari Ardi. Cantumkan sumber sampai halaman dan tandai bagian yang perlu review dosen. [Keputusan pemetaan SP Ardi](../data/evidence/pilot_v1/REVIEW_DECISIONS.md)
- [ ] Buat rubrik komunikasi terapeutik dan pelaksanaan SP. Bedakan penjelasan, tawaran, kesediaan, percobaan, dan evaluasi. Gunakan teach-back untuk pemahaman dan demonstrasi ulang untuk keterampilan yang teramati.
- [ ] Siapkan contoh transkrip yang mencakup latihan lengkap, penolakan yang dihormati, latihan belum ditawarkan, sesi ditutup setelah pasien bersedia, percobaan keliru, dan penjelasan ulang yang diikuti percobaan kedua.
- [ ] Minta dosen keperawatan jiwa meninjau skenario, rubrik, dan contoh bukti sebelum dipakai untuk penilaian pilot.

## 2. Pasien virtual dalam percakapan

- [x] Demo Ardi berbasis aturan sudah tersedia sebagai pembanding. [Panduan demo](DEMO_GUIDE.md)
- [ ] Catat respons baseline pada dialog SP1, termasuk parafrasa, negasi, kutipan, dan ucapan campuran.
- [ ] Uji penafsiran dengan LLM menggunakan konteks percakapan. Bandingkan dengan baseline menggunakan aturan perubahan keadaan Ardi yang sama.
- [ ] Uji model dialog sebagai Ardi dengan profil dan konteks yang ditetapkan. Bandingkan kewajaran bahasa, konsistensi fakta dan peran, serta kecocokan respons terhadap perubahan hubungan.
- [ ] Jalankan alur SP1 di demo. Saat Ardi bersedia, sesi tetap berjalan untuk arahan, percobaan verbal, dan evaluasi mahasiswa. Pertahankan respons yang masuk akal saat Ardi meminta penjelasan, belum siap, atau mencoba dengan keliru.

## 3. Debrief dan percobaan berikutnya

- [ ] Jalankan evaluasi AI setelah sesi ditutup. Tampilkan hasil komunikasi dan SP per kriteria, bukti transkrip bila tersedia, serta satu saran konkret untuk percobaan berikutnya.
- [ ] Cek bahwa kutipan cocok dengan transkrip dan kesimpulan mengikuti bukti. Saat pasien belum siap, tampilkan kredit untuk komunikasi yang terlihat dan status keterampilan belum bisa dievaluasi.
- [ ] Tambahkan **Ulangi kasus yang sama** dengan kondisi awal yang sama dan **Coba variasi kasus** dengan tujuan SP yang sama serta variasi pasien yang direview. Feedback tetap muncul setelah sesi.
- [ ] Saat SP berikutnya siap, sediakan pilihan lanjut meski ada langkah yang terlewat. Teruskan riwayat hubungan tanpa menandai SP sebelumnya otomatis tercapai.

## 4. Verifikasi SP1 sebelum latihan mandiri

- [ ] Minta dosen dan AI menilai transkrip uji yang sama secara terpisah. Tetapkan ukuran kesesuaian sebelum uji final, catat perbedaan, dan perbaiki klaim keterampilan yang tidak didukung bukti.
- [ ] Uji satu sesi dari briefing, percakapan, penutupan, debrief, sampai pengulangan. Uji juga input suara Bahasa Indonesia, koreksi transkrip, dan jalur teks saat voice gagal.
- [ ] Simpan cara menjalankan demo, contoh dialog, hasil perbandingan dengan baseline, dan keterbatasannya untuk portofolio. Evaluasi transfer ke stasiun dengan pasien standar manusia menjadi studi lanjutan.

## 5. Perluasan seluruh SP pasien

- [ ] Lengkapi dan uji SP2–SP4 halusinasi sesuai pemetaan Ardi. Catat bukti dan batas penilaian tiap sesi.
- [ ] Verifikasi jumlah, urutan, dan isi SP dari bab atau modul lengkap untuk keenam diagnosis lainnya. Catat sumber sampai halaman dan keputusan saat ada perbedaan kurikulum.
- [ ] Tambahkan skenario, rubrik, dan contoh uji per SP. Laporkan status tiap stasiun berdasarkan hasil review dan pengujian.

## Distribusi full-stack

- [ ] Untuk SP1 Ardi, bangun alur akun mahasiswa, mulai latihan, simpan percobaan dan transkrip, buka kembali debrief di dashboard pribadi, lalu coba ulang.
- [ ] Simpan pemilik dan konteks setiap percobaan. Uji bahwa mahasiswa hanya dapat membaca latihan pribadinya sendiri dan bahwa bergabung ke kelas tidak membuka riwayat pribadi ke dosen.
- [ ] Untuk tahap kampus, tambahkan kelas dan penugasan stasiun. Tampilkan penyelesaian kelas, pola kriteria yang terlewat, serta detail percobaan penugasan untuk dosen yang berwenang.

## Eksplorasi jangka panjang

- [ ] Buat prototipe playground dengan ruang aktivitas, taman, dan Ardi. Uji alur berjalan, mendekati pasien, dan memulai satu sesi SP atas inisiatif mahasiswa.
- [ ] Uji percakapan ketika mahasiswa menawarkan pilihan tempat. Ardi dapat memilih tetap di lokasi awal atau berpindah. Jika berpindah, lanjutkan sesi dan transkrip yang sama.
- [ ] Tambahkan konteks lokasi dan preferensi Ardi ke skenario. Uji apakah debrief memakai bukti percakapan untuk menilai pemberian pilihan, perhatian pada privasi, dan respons terhadap keputusan pasien.
- [ ] Uji respons Ardi saat merasa tidak didengarkan atau diremehkan. Ia dapat membatasi percakapan, meminta ruang, atau menjauh. Uji apakah debrief menilai cara mahasiswa merespons batas tersebut dan mencatat langkah SP yang belum sempat dilakukan.
- [ ] Hubungkan pertemuan di playground ke debrief dan riwayat dashboard yang sama dengan latihan langsung.
