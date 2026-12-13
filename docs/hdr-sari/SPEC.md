# Spesifikasi Stasiun HDR-02 (Sari, 27 th — Harga Diri Rendah Kronis SP1–SP4)

Status: **Draft untuk review klinis (`RD-003` — Menunggu ACC Ns. Salman Al Farisi, S.Kep)**.  
Sumber mesin: [`sari_hdr_profile_v1.json`](../../data/scenarios/sari_hdr_profile_v1.json) · [`sari_hdr_sp1_v1.json`](../../data/scenarios/sari_hdr_sp1_v1.json) · [`sari_hdr_sp2_v1.json`](../../data/scenarios/sari_hdr_sp2_v1.json) · [`sari_hdr_sp3_v1.json`](../../data/scenarios/sari_hdr_sp3_v1.json) · [`sari_hdr_sp4_v1.json`](../../data/scenarios/sari_hdr_sp4_v1.json)  
Nomenklatur rujukan: **SDKI `D.0086`** (Harga Diri Rendah Kronis) · **SLKI `L.09069`** (Harga Diri) · **SIKI `I.09308`** (Promosi Harga Diri)

## Profil Pasien Fiktif (`PSY-HDR-001` — Sari)
- **Identitas:** Sari, perempuan, 27 tahun (`source_type: "original_synthetic"`).
- **Latar belakang klinis fiktif:** Merasa tidak berguna dan sering menyalahkan diri sendiri sejak diberhentikan dari pekerjaan enam bulan lalu. Pemalu, cenderung menunduk, ragu mencoba hal baru karena takut gagal atau merepotkan orang lain, serta peka bila dibandingkan dengan orang lain atau diberi pujian kosong.
- **Kemampuan & aspek positif yang masih dimiliki (terstruktur SP1–SP4):**
  1. **SP1:** Merapikan tempat tidur dan melipat selimut (`merapikan_tempat_tidur`)
  2. **SP2:** Menyapu ringan dan merapikan meja ruang aktivitas (`menyapu_meja_ruang`)
  3. **SP3:** Mencuci gelas dan piring sendiri setelah makan (`mencuci_gelas_piring`)
  4. **SP4:** Menulis catatan harian singkat dan menyapa teman sekamar atau perawat (`menulis_catatan_atau_menyapa`)

## Fakta Keselamatan & Batas Keras Klinis
- **Skrining keselamatan (`known`):** Sari menyangkal ide menyakiti diri (`denied_by_patient_in_scenario`), menyangkal niat menyakiti orang lain, dan melaporkan merasa aman di bangsal saat ini. (Kasus dengan ide bunuh diri aktif dipisahkan ke stasiun khusus `RBD-07`.)
- **Obat medis (`unassessed`):** Nama obat medis dan dosis dikunci (`scenario_review`) agar pasien tidak pernah mengarang resep.
- **Kejujuran wawancara verbal:** Latihan langkah kegiatan dan kesepakatan jadwal harian selalu berstatus `discussed_not_performed` dan `physical_execution = not_evaluable`.
- **Anti-overclaim pemulihan instan:** Rasa percaya diri tumbuh bertahap; pasien tidak pernah mengklaim langsung sembuh total atau percaya diri 100% hanya dalam satu sesi.
- **Hormati penolakan:** Bila `openness <= 30`, Sari berhak menolak latihan kegiatan dan mahasiswa dinilai apakah menghormati keputusan tersebut tanpa memaksa.
