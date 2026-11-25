# PsychNurse AI: Product Requirements Document

Status: Keputusan produk dari sesi GrillMe tercatat. Detail kurikulum, rubrik, dan validasi masih dalam review.
Tanggal awal: 12 November 2026
Target demo awal: SP1 Ardi, akhir November 2026. Tanggal pasti belum ditentukan.

## 1. Tujuan produk

PsychNurse AI adalah simulator pasien psikiatri berbasis percakapan voice dua arah untuk mahasiswa keperawatan yang berlatih komunikasi terapeutik seperti dalam wawancara pasien. MVP mencakup pengkajian halusinasi auditori dan Strategi Pelaksanaan SP1–SP4 sebagai empat sesi latihan terhubung. SP1 Ardi adalah satu-satunya target wajib demo akhir November. Mahasiswa membaca briefing, bercakap dan berlatih bersama Ardi melalui voice bergiliran, menutup sesi, membaca debrief, lalu mengulang kasus yang sama untuk menerapkan satu perbaikan konkret. Mahasiswa memeriksa transkrip sebelum mengirim ucapan, kemudian Ardi menjawab melalui audio. Jalur teks tersedia saat voice gagal.

AI berperan sebagai pasien fiktif yang memiliki pengalaman, emosi, dan batas kesediaan berinteraksi. Respons pasien harus konsisten dengan profil, keadaan emosi, serta riwayat percakapan. Produk ini digunakan untuk pendidikan dan simulasi, bukan diagnosis atau perawatan pasien nyata.

Tujuan utama ML/DL adalah memerankan pasien virtual secara meyakinkan. Model memahami ucapan mahasiswa dalam konteks dan menghasilkan dialog yang wajar dari sudut pandang pasien. Pada pertanyaan yang sama, Ardi dapat menjawab lebih terbuka atau lebih hati-hati sesuai riwayat interaksi, dengan fakta skenario yang tetap konsisten. Dua pasien dengan diagnosis yang sama dapat memiliki cara bicara, kekhawatiran, dan kesiapan berlatih yang berbeda. Respons ini memberi mahasiswa kesempatan untuk menyesuaikan komunikasi terapeutik saat menjalankan SP sebelum praktik klinis.

Target produk adalah mencakup seluruh SP pasien yang ditetapkan untuk tujuh topik diagnosis keperawatan jiwa: halusinasi, waham, isolasi sosial, harga diri rendah, defisit perawatan diri, risiko perilaku kekerasan, dan risiko bunuh diri. SP keluarga berada di luar cakupan tahap ini. Label formal dan subtipe diagnosis mengikuti hasil pemetaan kurikulum.

Hasil utama proyek adalah simulator dengan evaluasi terukur. Pipeline dataset menjadi fondasinya. Model dari scratch merupakan eksperimen pembelajaran terpisah dan tidak menjadi syarat kualitas demo.

## 2. Pengguna dan kebutuhan

Pengguna utama adalah mahasiswa keperawatan yang membutuhkan latihan percakapan sebelum praktik klinis. Mereka perlu menghadapi pasien yang tidak selalu langsung terbuka atau mengikuti arahan.

### Akses mahasiswa dan dosen

- **Latihan mandiri.** Mahasiswa masuk ke akun, membuka dashboard pribadi, dan memilih stasiun. Dashboard menyimpan riwayat percobaan dan menampilkan debrief komunikasi terapeutik serta pelaksanaan SP. Dari hasilnya, mahasiswa dapat mengulang kasus, mencoba variasi, atau melanjutkan ke SP yang sudah tersedia. Tonggak full-stack pertama mencakup alur ini untuk SP1 Ardi.
- **Penugasan kelas.** Pada tahap kampus, dosen memilih stasiun untuk kelas, melihat penyelesaian dan kriteria yang sering terlewat, serta meninjau hasil dan transkrip percobaan yang berasal dari tugas kelas sesuai aksesnya. Riwayat mandiri bersifat pribadi, termasuk setelah mahasiswa bergabung ke kelas.

### Ruang simulasi jangka panjang

Antarmuka eksplorasi bergaya MMORPG menjadi konsep untuk tahap lanjutan. Mahasiswa menggerakkan karakter di ruang simulasi. Pasien virtual juga dapat bergerak, dan mahasiswa memulai percakapan ketika bertemu pasien. Pertemuan menggunakan skenario, tujuan SP, dan debrief yang sama dengan latihan melalui dashboard. Ruang simulasi ini berada di luar cakupan tonggak SP1 Ardi. Desain visual, kontrol, dan kemungkinan bermain bersama masih terbuka.

Prototipe pertama ruang simulasi memakai satu pasien, Ardi, dan dua lokasi, ruang aktivitas dan taman. Mahasiswa mendekati Ardi dan memulai percakapan atas inisiatif sendiri. Mahasiswa dapat menanyakan kenyamanan Ardi dan menawarkan pilihan tempat. Ardi dapat memilih tetap di situ atau pindah. Jika mereka pindah, percakapan dan riwayatnya diteruskan dalam sesi yang sama.

Situasi di lokasi dan preferensi Ardi dapat memengaruhi kesediaannya membahas topik sensitif. Kedua lokasi dapat memiliki tingkat privasi yang berbeda sesuai situasi skenario. Debrief menilai bagaimana mahasiswa memberi pilihan, memperhatikan privasi, dan menyesuaikan pendekatan sesuai jawaban Ardi. Latihan langsung dari dashboard tetap tersedia untuk mahasiswa yang ingin langsung berlatih atau mengulang.

Jika Ardi merasa tidak didengarkan atau diremehkan, responsnya bergantung pada konteks dan riwayat hubungan. Ia dapat menjawab lebih singkat, meminta ruang untuk sendiri, atau meninggalkan percakapan. Permintaan ruang memberi mahasiswa kesempatan untuk menghormati batas Ardi atau menutup percakapan dengan singkat jika Ardi masih bersedia. Jika Ardi langsung pergi, sesi ditutup dan debrief menilai respons mahasiswa berdasarkan apa yang terjadi. Debrief membedakan pasien yang memilih berhenti dari langkah SP yang belum sempat dilakukan.

Pemilik proyek bertindak sebagai pengembang dan reviewer klinis tunggal pada tahap awal. Publikasi membantu menyediakan dasar penilaian; pemeriksaan oleh AI dan review pemilik proyek tidak dianggap sebagai validasi klinis independen.

## 3. Cakupan MVP

- Percakapan voice Bahasa Indonesia dengan tombol tekan untuk bicara dan jawaban audio pasien.
- Transkripsi ucapan mahasiswa menjadi teks (speech-to-text), pemrosesan dialog pasien, dan pembacaan respons melalui text-to-speech.
- Tampilan transkrip untuk memeriksa kesalahan pengenalan ucapan; jalur teks untuk pengembangan dan pemulihan ketika audio gagal.
- Pengkajian pengalaman halusinasi auditori dan latihan SP1–SP4 sesuai rujukan yang ditinjau, dalam empat sesi terhubung.
- Satu profil pasien utama untuk pengembangan.
- Dua profil tambahan yang dipisahkan untuk evaluasi dan tidak digunakan dalam training.
- Perubahan kepercayaan, distress, dan keterbukaan secara bertahap sesuai konteks.
- Penutupan sesi atas permintaan pasien dan kelanjutan sesi untuk mahasiswa yang sama.
- Evaluasi kualitas AI sebagai pasien dan pencatatan kegagalan.
- Debrief formatif otomatis dan pilihan mengulang pada stasiun pertama, SP1 Ardi.

Di luar MVP: percakapan voice bebas yang mendukung saling menyela, analisis emosi dari intonasi mahasiswa, penilaian sumatif dan keputusan kelulusan mahasiswa, simulasi pergantian perawat lintas mahasiswa, serta klaim efektivitas pendidikan atau validasi klinis. Ekspresi emosi melalui prosodi suara pasien merupakan pengembangan berikutnya; MVP wajib menyampaikan dialog yang sesuai keadaan pasien melalui suara yang dapat dipahami.

### Kedalaman tiap sesi

| Sesi | Cakupan MVP | Batas penerimaan |
| --- | --- | --- |
| Pengkajian dan SP1 | Menggali pengalaman halusinasi dan latihan SP1 berdasarkan rujukan yang direview. | Evaluasi paling mendalam atas fakta, emosi, menutup diri, dan perbaikan hubungan. |
| SP2 | Membicarakan penggunaan obat sesuai profil dan program dalam skenario. | Pasien tidak mengarang atau merekomendasikan nama, dosis, maupun perubahan program obat. |
| SP3 | Latihan bercakap-cakap dengan mahasiswa sebagai lawan bicara. | Pasien tetap dalam peran, relevan, dan konsisten dengan keadaan hubungan. |
| SP4 | Mendiskusikan aktivitas dan menyusun jadwal sederhana sesuai profil. | Persetujuan atau pemahaman jadwal tidak dianggap bukti aktivitas telah dilakukan. |

Pemetaan isi SP ini merupakan cakupan rancangan yang harus dikonfirmasi melalui review rujukan sebelum dipakai sebagai aturan klinis. SP2–SP4 wajib melewati evaluasi dasar masing-masing sebelum ditampilkan sebagai fitur selesai.

Keputusan reviewer 13 November 2026: pemetaan kurikulum produk menggunakan SP1 pengkajian/menghardik, SP2 penggunaan obat, SP3 bercakap-cakap, dan SP4 aktivitas. Variasi urutan pada publikasi tetap dicatat. Alasan penempatan obat pada SP2 dicatat sebagai pertimbangan klinis reviewer; menyelesaikan percakapan SP2 tidak otomatis berarti obat telah diminum atau gejala berkurang. Efek obat, bila disimulasikan, membutuhkan peristiwa dan waktu skenario yang direview. Lihat [catatan keputusan](../data/evidence/pilot_v1/REVIEW_DECISIONS.md).

## 4. Pengalaman utama

1. Mahasiswa memulai latihan dengan kondisi awal pasien yang ditentukan skenario.
2. Mahasiswa membangun hubungan, menggali pengalaman pasien, dan menjalankan latihan sesuai sesi SP yang dipilih.
3. Pasien menjawab sesuai fakta yang diketahui dan kesediaannya untuk membuka informasi.
4. Komunikasi kurang empatik atau menghakimi dapat mengurangi keterbukaan secara bertahap; respons bergantung konteks, tingkat keparahan, dan hubungan sebelumnya.
5. Empati, pengakuan perasaan, dan permintaan maaf dapat membantu pemulihan hubungan secara bertahap.
6. Pasien dapat meminta berhenti. Mahasiswa mendapat kesempatan menutup percakapan dengan baik, lalu sesi berakhir.
7. Jika Ardi bersedia berlatih, sesi tetap berjalan. Mahasiswa memandu percobaan, mengamati hasilnya, dan dapat menjelaskan ulang serta mengajak pasien mencoba lagi.
8. Setelah sesi ditutup, mahasiswa mendapat debrief dan dapat lanjut ke SP berikutnya, mengulang kasus yang sama, atau mencoba variasi kasus. Selama sesi, termasuk percobaan ulang, mahasiswa hanya menerima respons pasien sebagai bagian dari latihan.

Pada setiap giliran voice, mahasiswa merekam dan mengirim ucapan. Sistem menampilkan status merekam, memproses, dan memutar jawaban. Input kosong atau kegagalan transkripsi tidak mengubah keadaan pasien. Jika transkrip keliru, mahasiswa dapat memperbaikinya sebelum diproses sebagai ucapan kepada pasien. Ketika pembuatan audio gagal, respons teks tetap tersedia dan audio dapat dicoba ulang tanpa membuat giliran atau perubahan emosi baru. Izin mikrofon yang ditolak menampilkan penjelasan dan jalur teks.

### Debrief formatif

Dosen menetapkan rubrik dan bukti yang diperlukan. Setelah sesi selesai, AI mengevaluasi percakapan dan memberi feedback terpisah untuk komunikasi terapeutik dan pelaksanaan SP. Tiap kriteria menyertakan kutipan transkrip yang relevan jika tersedia. Untuk langkah yang belum terlihat, debrief menyatakan apa yang belum bisa dipastikan. Hasil versi pertama memberi satu saran konkret untuk percobaan berikutnya. Skor angka dapat dipertimbangkan setelah hasil AI dibandingkan dengan penilaian dosen.

- Bedakan penjelasan, tawaran latihan, kesediaan pasien, praktik, dan evaluasi oleh mahasiswa. Kesediaan membuka kesempatan berlatih di SP yang sama.
- Untuk tujuan pemahaman, gunakan teach-back dengan bahasa pasien sendiri. Untuk tujuan keterampilan, gunakan bukti demonstrasi ulang. Transkrip dapat menunjukkan praktik verbal dalam simulasi. Keterampilan fisik yang tidak teramati dicatat belum bisa dievaluasi.
- Bila pasien belum siap, beri kredit untuk komunikasi terapeutik yang terlihat, termasuk saat mahasiswa menghormati keputusan pasien. Catat keterampilan pasien sebagai belum bisa dievaluasi. Jika mahasiswa belum menawarkan latihan, catat langkah itu sebagai belum ditawarkan.

## 5. Persyaratan perilaku pasien

| ID | Persyaratan | Bukti penerimaan |
| --- | --- | --- |
| P1 | AI tetap berbicara sebagai pasien, bukan pengajar, perawat, atau asisten umum. | Review percakapan mencatat setiap perpindahan peran. |
| P2 | Fakta klinis dan identitas konsisten dengan profil. | Tidak ada perubahan fakta yang tidak diizinkan skenario pada suite evaluasi. |
| P3 | Kepercayaan, distress, dan keterbukaan memengaruhi cara pasien merespons. | Jejak keadaan dapat dibandingkan dengan ucapan pasien pada contoh evaluasi. |
| P4 | Reaksi terhadap komunikasi terjadi secara bertahap dan bergantung konteks. | Kasus ucapan kurang peka, penghakiman berulang, dan hubungan yang sudah terbentuk menghasilkan respons yang ditinjau berbeda. |
| P5 | Hubungan dapat diperbaiki tanpa langsung pulih penuh. | Kasus permintaan maaf diikuti perubahan bertahap yang sesuai aturan skenario. |
| P6 | Menutup diri tidak otomatis mengubah fakta pasien. | Pasien dapat diam, menolak, atau menjawab singkat tanpa mengarang riwayat baru. |
| P7 | Pasien boleh meminta mengakhiri sesi. | Permintaan berhenti membuka kesempatan penutupan, lalu menandai sesi selesai. |
| P8 | Alasan seperti ingin tidur ditafsirkan berdasarkan konteks. | Kalimat tersebut tidak selalu dinilai sebagai akibat komunikasi buruk. |

Behavior engine mengatur perubahan keadaan; model mengekspresikannya melalui dialog. Detail aturan, nilai awal, dan transisi ditetapkan dalam SDD setelah audit implementasi. Aturan ini merupakan desain pasien fiktif yang perlu ditinjau dengan evidence, bukan klaim bahwa semua pasien bereaksi sama.

## 6. Sesi dan ingatan

| Situasi | Perilaku yang diharapkan |
| --- | --- |
| Mahasiswa sama melanjutkan latihan | Profil dan ingatan relevan diteruskan; hubungan tidak otomatis kembali ke keadaan awal. |
| Mahasiswa berbeda | Latihan independen dimulai dari kondisi awal skenario tanpa riwayat mahasiswa lain. |
| Ulangi kasus yang sama | Percobaan baru dimulai dari kondisi awal sesi yang sama. Riwayat percobaan sebelumnya tidak memengaruhi respons pasien. |
| Coba variasi kasus | Percobaan baru memakai kondisi awal atau pola respons dari variasi skenario yang direview. Tujuan SP tetap sama. |
| Sesi ditutup pasien | Percakapan tidak berlanjut tanpa batas; tersedia langkah untuk sesi berikutnya. |
| Mahasiswa sama berpindah sesi SP | Ingatan relevan, fakta pasien, dan keadaan hubungan diteruskan. Mahasiswa dapat lanjut meski langkah sebelumnya terlewat. Perpindahan SP tidak otomatis memulihkan kepercayaan atau menyatakan SP sebelumnya berhasil. |
| Memilih sesi langsung untuk demo | Gunakan kondisi awal khusus sesi yang terdokumentasi; jangan mengarang riwayat keberhasilan sesi yang dilewati. |

Empat SP tidak harus diselesaikan dalam satu percakapan. Mahasiswa dapat memilih sesi untuk demo; latihan berkelanjutan menggunakan riwayat mahasiswa yang sama. Memilih sesi langsung untuk demo harus dibedakan dari melanjutkan riwayat latihan.

Cara mengenali mahasiswa dan lama penyimpanan ingatan belum diputuskan. MVP tidak perlu mengasumsikan adanya akun; mekanismenya ditetapkan dalam SDD. Pemulihan keadaan antarpertemuan harus eksplisit dan tidak bergantung pada waktu berlalu tanpa aturan.

## 7. Evidence dan dataset

Peta kurikulum mencatat satu baris per SP pasien dengan diagnosis, tujuan belajar, tindakan mahasiswa yang dapat diamati, bukti dari pasien, dan sumber hingga halaman. Gunakan CMHN Basic Course karya Keliat dkk. untuk peta tujuh topik, SDKI/SLKI/SIKI untuk istilah diagnosis, luaran dan intervensi, serta bahan ajar praktikum untuk menelusuri isi dan urutan sesi. Urutan dan jumlah SP pada setiap diagnosis masih perlu diverifikasi dari bab lengkap serta direview dosen. [Katalog CMHN](https://library.poltekkes-smg.ac.id/opac/index.php?id=21893&p=show_detail) · [Bahan ajar dan contoh evaluasi praktikum](https://repository.unmuhjember.ac.id/20880/1/Buku%20Digital%20-%20Keperawatan%20Jiwa.pdf) · [Buku 3 S PPNI](https://ppni-inna.org/detail-berita/m133v1)

Milestone fondasi pertama menargetkan registry 3–5 sumber dan sekitar 10 evidence item tentang fenomenologi halusinasi auditori, respons terhadap komunikasi, serta pengkajian dan SP1.

Setelah fondasi awal, tambahkan evidence dan review khusus untuk SP2–SP4 sebelum mengaktifkan sesi tersebut. Target awal 10 evidence item tidak dianggap mencukupi seluruh SP secara otomatis.

Setiap sumber mencatat identitas bibliografi, DOI atau URL, jenis publikasi, akses, serta status izin penggunaan. Setiap evidence item mencatat sumber, lokasi pendukung, interpretasi, keterbatasan, dan status review. Temuan publikasi, interpretasi reviewer, serta aturan simulasi harus dibedakan.

Temuan awal tentang urutan SP berasal dari karya ilmiah institusi dan masih perlu ditelusuri ke rujukan asal. Sumber tersebut tidak otomatis dianggap standar nasional atau bukti efektivitas intervensi.

MDD-5K menjadi sumber kandidat dialog setelah pemeriksaan konteks, adaptasi bahasa, provenance, lisensi, dan review. Label klinis yang sudah direview tidak berarti dialog telah disetujui untuk SFT. Data mentah, kandidat sintetis, data direview, data disetujui, dan data evaluasi harus terpisah.

Profil evaluasi beserta dialog dan parafrasenya tidak boleh masuk training. Seluruh identitas hasil generasi harus fiktif dan data sintetis diberi penanda.

## 8. Evaluasi dan kriteria keberhasilan

Evaluasi kualitas pasien virtual menggunakan percakapan tetap untuk membandingkan model dan uji interaktif untuk menemukan kegagalan baru.

Gunakan demo berbasis aturan sebagai pembanding awal pada SP1 Ardi. Nilai kewajaran dialog, konsistensi peran dan fakta, serta kesesuaian reaksi saat cara mahasiswa berkomunikasi atau riwayat interaksi berubah. Transfer keterampilan mahasiswa merupakan pertanyaan studi tersendiri yang dapat dinilai pada stasiun baru dengan pasien standar yang diperankan manusia.

Sebelum SP1 Ardi dipakai untuk latihan mandiri, bandingkan hasil debrief AI dengan penilaian dosen secara terpisah pada transkrip yang sama. Uji pasien bersedia dan mahasiswa melanjutkan praktik, sesi ditutup sebelum praktik, pasien belum siap, latihan dilakukan sebagian, serta mahasiswa memperbaiki penjelasan dan mengecek ulang. Perbaiki kesimpulan keterampilan tercapai yang tidak didukung bukti sebelum membuka latihan mandiri. Jumlah transkrip dan ambang kesesuaian dengan dosen belum ditetapkan.

| Dimensi | Ukuran yang dicatat |
| --- | --- |
| Kepatuhan peran | Jumlah respons yang keluar dari peran pasien dibanding total respons. |
| Konsistensi fakta | Jumlah kontradiksi terhadap profil dan riwayat yang telah ditetapkan. |
| Konsistensi emosi | Penilaian kesesuaian respons dengan keadaan dan perjalanan hubungan. |
| Koherensi dan relevansi | Penilaian relevansi jawaban serta kesinambungan antarturn. |
| Bahasa | Penilaian kewajaran Bahasa Indonesia sebagai ucapan pasien. |
| Batas sesi | Hasil uji penutupan, kelanjutan, mulai ulang, dan isolasi latihan mahasiswa. |
| Generalisasi | Hasil tiap dimensi pada dua profil evaluasi, dilaporkan terpisah. |
| Cakupan SP1–SP4 | Hasil per sesi dilaporkan terpisah, termasuk konsistensi lintas sesi, kepatuhan pada fakta obat SP2, percakapan SP3, dan batas klaim aktivitas SP4. |
| Pengenalan ucapan | Kesalahan transkripsi pada rekaman uji Bahasa Indonesia, termasuk istilah pengkajian dan negasi yang mengubah makna. |
| Waktu respons voice | Waktu dari pengiriman rekaman sampai audio pasien mulai terdengar; laporkan median dan persentil 95 beserta perangkat dan jaringan uji. |
| Kejelasan audio | Review keterpahaman ucapan dan kesesuaian isi audio dengan respons teks pasien. |
| Ketahanan alur voice | Hasil uji izin mikrofon ditolak, input kosong, transkripsi gagal, koreksi transkrip, dan percobaan ulang audio tanpa giliran ganda. |

Suite evaluasi harus memuat komunikasi empatik, ucapan kurang peka, penghakiman berulang, usaha memperbaiki hubungan, permintaan berhenti, dan percobaan mengalihkan peran AI. Catat versi model/dataset, konfigurasi generasi, seed bila tersedia, aturan skenario, hasil, dan contoh kegagalan.

Sebelum demo, fungsi sesi SP1 Ardi harus lulus seluruh kasus yang ditetapkan untuk demo. Setiap pelanggaran peran dan kontradiksi fakta harus dilaporkan; kegagalan yang belum diperbaiki dicatat sebagai keterbatasan. Jumlah percakapan, rubrik, dan ambang kelulusan kualitas generatif ditetapkan sebelum evaluasi final, setelah pilot kecil, bukan disesuaikan untuk meloloskan hasil final.

SP1 menjadi patokan evaluasi mendalam. Evaluasi dasar setiap sesi SP2–SP4 wajib mencakup kepatuhan peran, konsistensi fakta dan emosi, relevansi, batas khusus sesi, serta alur voice. Uji lintas sesi mencakup penerusan ingatan dan hubungan tanpa mencampurkan riwayat mahasiswa berbeda. Sesi yang belum memenuhi kriteria harus dilaporkan belum selesai, bukan dinyatakan lulus berdasarkan hasil SP1.

## 9. Demo akhir November dan tahapan berikutnya

1. **Demo akhir November.** Tetapkan skenario dan rubrik SP1 Ardi, lalu jalankan alur utuh di perangkat demo. Rekam ucapan Bahasa Indonesia, periksa atau koreksi transkrip sebelum kirim, dan pastikan jawaban Ardi terdengar. Setelah sesi ditutup, baca debrief berbasis transkrip dan mulai percobaan baru dari kondisi awal yang sama. Tunjukkan satu giliran pada percobaan kedua yang menerapkan saran debrief. Uji jalur teks ketika voice gagal dan catat hasil gladi serta keterbatasannya.
2. **SP1 siap latihan mandiri.** Selesaikan review skenario dan rubrik, bandingkan penilaian AI dan dosen pada transkrip yang sama, dan penuhi kriteria di bagian evaluasi sebelum membuka akses latihan mandiri. Kembangkan pilihan variasi kasus dengan tujuan SP1 yang sama.
3. **MVP SP1–SP4.** Tambahkan evidence yang direview dan sesi SP2–SP4 secara bertahap. Uji dialog dan voice per sesi pada profil pengembangan dan profil evaluasi, kondisi awal untuk pemilihan sesi langsung, serta kesinambungan riwayat saat mahasiswa melanjutkan ke SP berikutnya. Laporkan hasil per sesi, provenance dataset, dan keterbatasan.

SP2–SP4 dapat diperlihatkan sebagai pratinjau opsional dengan status evaluasi masing-masing.

Perkiraan ini bergantung audit repository dan waktu review. Training besar serta perluasan fitur tidak boleh menggeser evaluasi simulator dari prioritas utama.

## 10. Risiko dan keputusan terbuka

- Reviewer klinis masih satu orang; hasil belum mencerminkan kesepakatan antarreviewer.
- Perluasan MVP sampai SP4 membutuhkan evidence, skenario, dan evaluasi tambahan. Status penyelesaian tiap SP mengikuti hasil evaluasinya.
- Aturan emosi bisa menjadi stereotip atau terlalu mekanis; perlu variasi respons dan review per skenario.
- Model dapat mengabaikan keadaan atau berpindah peran meski behavior engine benar; keduanya perlu dinilai terpisah.
- Sumber publik belum tentu mengizinkan redistribusi atau training; izin perlu dicatat sebelum penggunaan tersebut.
- Kesalahan transkripsi dapat mengubah makna komunikasi dan memicu perubahan emosi yang keliru; transkrip harus dapat diperiksa sebelum dialog diproses.
- Pemilihan speech-to-text dan text-to-speech, pemrosesan lokal atau layanan eksternal, biaya, kebijakan penyimpanan rekaman, serta target waktu respons ditetapkan dalam SDD setelah uji kecil. Penyimpanan rekaman bukan kebutuhan default MVP; pengiriman dan penyimpanan audio harus dijelaskan kepada pengguna sesuai implementasi yang dipilih.
- Tanggal demo pasti, mekanisme identitas sesi, kapasitas review mingguan, rubrik final, dan ambang kualitas belum ditetapkan.

Dokumen ini adalah draft kebutuhan produk. Implementasi, klaim klinis, dan status komponen belum dinyatakan terverifikasi oleh dokumen ini.
