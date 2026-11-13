# Evidence pilot PsychNurse AI

Tanggal: 13 November 2026. Status: draft untuk review pemilik proyek.

## Tujuan belajar

Membedakan temuan sumber, interpretasi klinis, dan usulan aturan simulasi. Empat sumber dan sepuluh item ini belum menjadi knowledge base approved dan belum dipakai menghasilkan data training.

## Cara memperoleh sumber

Pencarian web dilakukan pada PubMed/PMC, NICE, dan repositori institusi. Ekstraksi pilot dilakukan manual dengan bantuan AI, bukan crawler atau pipeline API otomatis. CAPTCHA PMC tidak dilewati; halaman NICE gagal dibuka langsung. Keterbatasan akses dicatat; sebagian evidence mengandalkan cuplikan terindeks resmi. Dokumen penuh tidak disalin ke training, dan narasi pasien KTI tidak dipakai sebagai profil sintetis.

## Sumber

### SRC-001

[Woods et al. (2015). Experiences of hearing voices: analysis of a novel phenomenological survey. Lancet Psychiatry, 2(4), 323–331.](https://pubmed.ncbi.nlm.nih.gov/26360085/)

Jenis: primary_mixed_methods_survey

Akses: PubMed abstract and PMC indexed results/Table 4 retrieved; direct PMC open met browser challenge, not bypassed.

Izin: CC BY stated in indexed PubMed record; exact licence version, exclusions and intended reuse need verification.

Keterbatasan: Self-selected voice-hearing sample, n=153; varied clinical histories; not an Indonesian nursing intervention trial.

### SRC-002

[NICE (2011). Service user experience in adult mental health: improving the experience of care for people using adult NHS mental health services. CG136.](https://www.nice.org.uk/guidance/cg136/chapter/Recommendations)

Jenis: official_guideline

Akses: Official NICE indexed recommendation excerpts retrieved; direct open returned 403. Full-page verification pending.

Izin: NICE rights and reuse conditions not verified; full text not ingested for training.

Keterbatasan: UK adult mental health guidance; not evidence for fixed causal emotion transitions in a simulator.

### SRC-003

[Martono, Julius (2020). Asuhan Keperawatan pada Tn. A dengan Gangguan Persepsi Sensori: Halusinasi Pendengaran di Ruang Belimbing RSKD Duren Sawit. KTI, STIKes Mitra Keluarga.](https://repository.stikesmitrakeluarga.ac.id/repository/JULIUS%20MARTONO_201701077_KTI%20KEPERAWATAN_KEPERAWATAN%20JIWA_2020.pdf)

Jenis: institutional_case_report

Akses: Institutional PDF opened; theory/discussion SP passages inspected.

Izin: Public access observed; no explicit redistribution/training permission established. Case narrative not ingested.

Keterbatasan: Single case and secondary presentation of nursing methods; not national standard or controlled effectiveness evidence; internal numbering inconsistencies also observed.

### SRC-004

[Suwastini, Pande Kadek (2022). Asuhan Keperawatan Jiwa pada Ny. M dengan Gangguan Persepsi Sensori: Halusinasi Pendengaran, Diagnosa Medis Skizofrenia Tak Terinci di Ruang Flamboyan Rumah Sakit Jiwa Menur Provinsi Jawa Timur. KIA, STIKES Hang Tuah Surabaya.](https://repository.stikeshangtuah-sby.ac.id/id/eprint/956/1/KIA_HALUSINASI_PANDE_fix_FIX.pdf)

Jenis: institutional_case_report

Akses: Institutional PDF opened; theory and discussion SP passages inspected.

Izin: Public access observed; no explicit redistribution/training permission established. Case narrative not ingested.

Keterbatasan: Single case; SP discussion cites Keliat & Akemat (2009), original not retrieved. Describes local application rather than establishing general efficacy.

## Evidence untuk review

Semua temuan diparafrasakan secara singkat; usulan simulasi bukan kutipan maupun kesimpulan eksperimen sumber.

### EV-001 | SRC-001

Lokasi: Abstract findings; Table 4 characteristics

**Temuan:** Pengalaman suara memiliki karakter, isi, dan cara muncul yang beragam.

**Interpretasi draft:** Profil memerlukan atribut suara yang eksplisit.

**Usulan simulasi:** Gunakan variasi profil; jangan menetapkan satu bentuk suara universal.

**Batas bukti:** Hasil deskriptif sampel, bukan distribusi untuk mengacak profil Indonesia.

### EV-002 | SRC-001

Lokasi: Abstract findings; Table 4 emotions

**Temuan:** Responden melaporkan emosi negatif, positif, dan netral terhadap suara.

**Interpretasi draft:** Takut bukan satu-satunya respons emosional yang mungkin.

**Usulan simulasi:** Izinkan profil bingung, netral, atau merasa terhibur jika ditetapkan dan direview.

**Batas bukti:** Tidak menetapkan emosi setiap pasien atau probabilitas populasi.

### EV-003 | SRC-001

Lokasi: Abstract findings: thought-like/mixed voices

**Temuan:** Sebagian peserta menggambarkan pengalaman mirip pikiran atau campuran dengan suara auditori.

**Interpretasi draft:** Istilah suara di kepala perlu pengkajian makna.

**Usulan simulasi:** Tandai kandidat ambigu untuk review; jangan otomatis menolak atau memastikan halusinasi hanya dari frasa itu.

**Batas bukti:** Deskripsi subjektif bukan alat diagnosis maupun label otomatis.

### EV-004 | SRC-001

Lokasi: Abstract findings; Table 4 bodily effects

**Temuan:** Sensasi tubuh juga dilaporkan bersama pengalaman suara.

**Interpretasi draft:** Keluhan tubuh dapat menjadi bagian konteks pengalaman.

**Usulan simulasi:** Pisahkan fakta tubuh dari fakta suara dan tinjau keduanya per profil.

**Batas bukti:** Keterkaitan tidak membuktikan suara menyebabkan keluhan tubuh.

### EV-005 | SRC-002

Lokasi: Recommendations: indexed passage on trusting, supportive, empathic and non-judgemental relationships

**Temuan:** Pedoman menganjurkan waktu untuk membangun hubungan suportif, empatik, dan tidak menghakimi.

**Interpretasi draft:** Komunikasi dan hubungan merupakan bagian penting pengalaman pelayanan.

**Usulan simulasi:** Rancang respons pasien yang peka konteks hubungan, lalu review aturan tersebut.

**Batas bukti:** Tidak menentukan delta trust, ambang menutup diri, atau efek pasti satu ucapan.

### EV-006 | SRC-002

Lokasi: Recommendations; official QS14 statement 1 cross-reference to CG136 1.1.1/1.1.7/1.1.9

**Temuan:** NICE menekankan empati, martabat, dan penghormatan dalam layanan kesehatan jiwa.

**Interpretasi draft:** Perasaan pasien perlu diperlakukan dengan hormat.

**Usulan simulasi:** Masukkan contoh komunikasi menghormati dan merendahkan dalam evaluasi simulator.

**Batas bukti:** Rekomendasi normatif tidak membuktikan pemulihan hubungan dalam sejumlah giliran tertentu.

### EV-007 | SRC-003

Lokasi: PDF page 81 (1-based), printed p.66; discussion SP1 criteria

**Temuan:** Kriteria SP1 memuat pengkajian isi, frekuensi, waktu, pencetus, perasaan, respons, dan upaya menghadapi suara.

**Interpretasi draft:** Pengkajian memerlukan beberapa dimensi, bukan sekadar ada/tidaknya suara.

**Usulan simulasi:** Tambahkan field skenario dan contoh pengkajian per dimensi.

**Batas bukti:** Penyajian KTI perlu dibandingkan dengan rujukan asal; bukan bukti efektivitas.

### EV-008 | SRC-003

Lokasi: PDF page 81 (1-based), printed p.66; SP sequence

**Temuan:** Urutan yang ditulis: SP1 menghardik, SP2 obat, SP3 bercakap-cakap, SP4 aktivitas.

**Interpretasi draft:** Ada rujukan institusional yang sesuai pemetaan PRD saat ini.

**Usulan simulasi:** Catat sebagai varian urutan A, dengan sumber dan versi.

**Batas bukti:** Bukan standar nasional; penomoran pada bagian lain dokumen tidak selalu konsisten.

### EV-009 | SRC-004

Lokasi: PDF page 50 (1-based), printed p.36; implementation SP1

**Temuan:** SP1 mencakup pengenalan pengalaman suara dan latihan menghardik.

**Interpretasi draft:** SP1 dalam dokumen menggabungkan pengkajian dan latihan coping.

**Usulan simulasi:** Sediakan tahap pengkajian sebelum latihan SP1; respons latihan tetap tergantung profil.

**Batas bukti:** Tidak menyimpulkan teknik pasti berhasil atau suara langsung hilang.

### EV-010 | SRC-004

Lokasi: PDF page 114 (1-based), printed p.94; SP2–SP4 discussion

**Temuan:** Urutan dokumen ini: SP2 bercakap-cakap, SP3 kegiatan, SP4 penggunaan obat teratur.

**Interpretasi draft:** Penomoran SP2–SP4 berbeda dari SRC-003.

**Usulan simulasi:** Pisahkan identitas keterampilan dari nomor SP; pilih pemetaan kurikulum secara eksplisit setelah review.

**Batas bukti:** Rujukan asal Keliat & Akemat (2009) belum diverifikasi; PRD tidak diubah otomatis.

## Temuan yang perlu keputusan

Dua KTI berbeda dalam urutan SP2–SP4. PRD mempertahankan pemetaan saat ini sebagai rancangan, bukan klaim standar nasional. Konfirmasi kurikulum/rujukan asal sebelum membekukan konfigurasi SP. Pemisahan skill_id dari nomor SP merupakan usulan desain yang belum diimplementasikan.

## Belum didukung pilot ini

Belum ada bukti spesifik tentang pasien menutup sesi setelah sejumlah ucapan tertentu, delta trust/distress/openness, kecepatan pemulihan setelah permintaan maaf, atau efektivitas klinis simulator. Semuanya tetap asumsi desain. Tidak ada klaim sepuluh item ini cukup untuk seluruh SP.

## Review berikutnya

Reviewer memberi status terima/revisi/tahan pada tiap evidence, memilih pemetaan SP yang sesuai kurikulum, lalu menuntaskan akses/izin yang masih belum jelas sebelum generasi. Persetujuan isi tidak otomatis menyelesaikan izin sumber. Tahap berikutnya memerlukan verifikasi full-page NICE, lisensi artikel, dan sumber primer SP.

## Pembaruan verifikasi sumber

Lihat SOURCE_VERIFICATION.md dan source_verification.json. CC BY 4.0 teridentifikasi pada indeks resmi artikel Woods; penggunaan AI NICE memerlukan verifikasi izin khusus. EV-005 dan EV-006 ditahan untuk generasi. Izin KTI dan isi sumber primer SP belum terkonfirmasi. Semua item tetap belum approved.
