# DESIGN.md: PsychNurse Playground (Bangsal Jiwa & Taman Bangsal)

Dokumen ini menjadi sumber arah desain (design direction) untuk seluruh pembaruan visual, dunia 2D pixel art, dan antarmuka pengguna di folder `playground/`.

- **Design Read:** Aplikasi simulasi eksplorasi klinis **singleplayer** 2D top-down untuk latihan mahasiswa keperawatan, bergaya **Light Clinical UI** di atas dunia **16-bit Pixel Art RS Modern** yang bersih dan cerah.
- **Mode Permainan:** **Singleplayer lokal di browser** (fokus latihan mandiri mahasiswa tanpa lobi multiplayer, tanpa kode sesi kelas, dan tanpa ketergantungan server Colyseus).
- **Dial Liveliness:** `ENERGY 2 / RHYTHM 2 / MOTION 2`
- **Mode Antislop:** **Mode 1 (SELAMA pengerjaan)**. Seluruh aturan diterapkan sejak awal perancangan dan diverifikasi lewat Delivery Gate sebelum selesai.

---

## 1. Identitas Produk & Konsep Ruang

### Setting Dunia
Playground berlatar di **satu unit Bangsal Keperawatan Jiwa (RSJ modern)** yang memadukan area dalam ruangan dan taman luar ruangan secara menyatu (**single seamless map**, tanpa transisi loading atau portal pemisah).

- **Nuansa Emosional:** Bersih, terang, manusiawi, dan terapeutik. Menghindari stereotip rumah sakit jiwa yang gelap, dingin, atau menyeramkan.
- **Kontras Lingkungan:** Area indoor tampil cerah dan tertib dengan dinding putih rumah sakit, keramik biru-abu lembut, serta aksen biru/toska medis; kontras alami dengan Taman Bangsal di sisi luar yang berumput hijau segar dan teduh, namun tetap berada di dalam tembok/pagar pengaman bangsal yang sama.

### Alur Latihan Singleplayer Mahasiswa (Clinical Shift Story Loop)
1. **Mulai Shift Pagi:** Mahasiswa mengisi nama (dan NIM opsional), memilih seragam perawat (dengan pratinjau sprite langsung), lalu masuk ke **Lobi Nurse Station** dengan banner chapter singkat (*Shift Pagi: Bangsal Keperawatan Jiwa*).
2. **Operan Shift bersama Perawat Senior (Ns. Rina):** NPC Perawat Senior di balik konter Nurse Station menyambut mahasiswa lewat **Dialogue Box in-world** bergaya RPG Light Clinical, lalu mengarahkan ke **Papan Kasus Bangsal** untuk memilih kasus aktif (**Ardi, 32 th: Halusinasi Auditori SP1-SP4**; 6 diagnosis lain disiapkan skalabel berlabel `Segera hadir`).
3. **Quest Tracker & Waypoint Halus:** Setelah menerima operan Ardi, HUD menampilkan 1 objektif aktif yang terurut (`Langkah 1/5` hingga `5/5`) beserta penunjuk arah lembut (*doorway-aware waypoint*) menuju pintu Selasar lalu ke posisi Ardi di Taman Bangsal.
4. **Pendekatan & Pindah Tempat Nyata (Escort Follow AI):** Di Taman Bangsal, Ardi menampilkan observasi singkat sebelum disapa. Mahasiswa dapat menyapa dengan tenang dan menawarkan pilihan tempat: tetap di taman, pindah ke **Gazebo Barat**, atau pindah ke **Sudut Konseling 1**. Jika berpindah, Ardi berjalan mengikuti mahasiswa di dalam map hingga tiba di zona pilihan.
5. **Refleksi Akhir Shift (Post-Conference):** Setelah penutupan pertemuan awal dengan Ardi, mahasiswa kembali ke Ns. Rina di Nurse Station untuk melihat **Ringkasan Akhir Shift** nyata berdasarkan pilihan sesi, lalu dapat mengulang shift atau menjelajah bangsal secara bebas.

### Denah Terpadu (4 Zona Inti)

```mermaid
flowchart TB
    subgraph Indoor["Area Indoor: Bangsal Keperawatan Jiwa (Utara)"]
        direction LR
        NS["1. Nurse Station & Lobi Briefing\n(Konter L-shape, Papan Kasus Bangsal, spawn awal)"]
        TAK["2. Ruang Aktivitas / TAK\n(Meja aktivitas kelompok + kursi + papan tulis utuh)"]
        KONS["3. Sudut Konseling Tenang\n(2 Bilik 1-on-1 Privat: Sofa, Meja Kecil, Tanaman)"]
    end

    SELASAR["Selasar & Pintu Kaca Terbuka\n(Jalan kaki langsung tanpa portal loading)"]

    subgraph Outdoor["Area Outdoor: Taman Terapeutik Bangsal (Selatan, Berpagar Tembok RSJ)"]
        direction LR
        GAZ1["4a. Gazebo Barat\n(Area Privat Teduh)"]
        PATH["Jalan Setapak Taman\n& Bangku Teduh"]
        GAZ2["4b. Gazebo Timur\n(Area Privat Teduh)"]
    end

    Indoor --> SELASAR --> Outdoor
```

| Zona | Lokasi | Peran Klinis / Latihan | Tingkat Privasi (`zoneId`) |
| :--- | :--- | :--- | :--- |
| **Nurse Station & Lobi Briefing** | Indoor Barat-Utara | Titik awal masuk bangsal, konter perawat, dan titik interaktif **Papan Kasus Bangsal** (pilih diagnosis/pasien, baca rekam medis singkat, dan panduan zona). | Area Terbuka (`""`) |
| **Ruang Aktivitas / TAK** | Indoor Tengah | Ruang bersama bangsal dengan meja aktivitas/diskusi utuh dan papan tulis; mendukung konteks interaksi kelompok dan SP4 aktivitas terjadwal. | Semi-Privat (`meja_tak_1`..`meja_tak_4`) |
| **Sudut Konseling Tenang** | Indoor Timur | 2 bilik konseling 1-on-1 dengan suasana hangat dan tenang untuk wawancara yang membutuhkan privasi tinggi. | Ruang Privat (`konseling_1`, `konseling_2`) |
| **Taman Terapeutik Bangsal** | Outdoor Selatan (berpagar) | Halaman outdoor bangsal dengan jalan setapak, bangku taman, dan 2 gazebo teduh bagi pasien yang lebih nyaman berbincang di luar ruangan. | Area Terbuka (`""`) + Privat (`gazebo_barat`, `gazebo_timur`) |

---

## 2. Panduan Visual Dunia 2D Pixel Art (Phaser 3)

### Strategi Aset
- **16-bit Procedural Pixel Art (Built-in, Swap-Ready):** Seluruh tileset, furnitur multi-tile, dan spritesheet avatar dibangun secara programatik dengan detail tingkat 16-bit (SNES/GBA modern) agar akurat terhadap konteks bangsal keperawatan jiwa tanpa bergantung pada paket aset eksternal.
- **Siap Swap PNG / Tiled:** Pemetaan tekstur dan layer tetap terpisah melalui registry tekstur sehingga aset PNG kustom atau file `.tmj` dapat menggantikan tekstur procedural kapan saja tanpa merombak logika pergerakan di `WorldScene`.

### Konfigurasi Rendering & Viewport
- Phaser wajib menggunakan `pixelArt: true`, `antialias: false`, `roundPixels: true`, dan CSS `image-rendering: pixelated;`.
- **Zoom Kamera Adaptif (Integer Zoom):**
  - Desktop lebar (`>= 1024px`): zoom `2x` (ketajaman optimal pada tile `32x32 px`).
  - Tablet & Mobile (`< 1024px`): zoom `1x` atau `2x` tergantung rasio layar agar bidang pandang tetap luas melihat area bangsal sekitar.
- **Penanganan Latar Luar Map:** Tidak boleh ada blok warna hitam/navy mentah (`#0f172a`) yang memotong layar di bawah map. Warna latar kanvas diselaraskan dengan tepi lingkungan (`#DCE6EC`) dan ukuran map dirancang cukup lapang sehingga kamera selalu mengisi viewport dengan mulus di berbagai rasio layar.

### Palet Warna Dunia (Klinis Bersih & Cerah)

| Elemen Dunia | Warna Utama | Bayangan / Detail | Alasan Visual |
| :--- | :--- | :--- | :--- |
| **Dinding Bangsal 2.5D** | `#F8FAFC` (putih RS) | `#CBD8E2` (baseboard), `#94A8B8` (trim atas), `#0D7377` (aksen strip medis tipis) | Memberi kesan bangsal RS modern yang bersih, terang, dan terawat. |
| **Lantai Keramik Bangsal** | `#E8F0F5` | `#D7E3EC` (nat & variasi tile halus), `#F4F8FB` (highlight) | Keramik biru-abu lembut menjaga kontras karakter dan furnitur tetap tajam. |
| **Karpet / Penanda Zona TAK** | `#E2F2F2` | `#7CC4C7` (bingkai tipis), `#CDE8E8` (pola sudut halus) | Menandai batas zona aktivitas secara lembut tanpa grid kotak kasar. |
| **Lantai Sudut Konseling** | `#F5EFE6` (vinil kayu terang) | `#E2D5C3` (serat halus) | Membedakan ruang konseling yang lebih tenang dan hangat dari ruang TAK. |
| **Jendela Kaca & Selasar** | `#CBEAF8` (kaca), `#E2E8F0` (ubin teras) | `#8CCAE6` (pantulan), `#94A3B8` (kusen) | Menegaskan koneksi visual langsung antara bangsal indoor dan taman di luar. |
| **Rumput Taman Bangsal** | `#63BE6A` | `#52AD59` (helai rumput), `#7CD182` (sorot matahari), bunga kecil kuning/putih | Kontras hijau segar terhadap indoor klinis; memberi rasa lega dan terapeutik. |
| **Jalan Setapak & Pagar RSJ** | `#DDE3E8` (batu), `#EEF2F5` (tembok pagar) | `#C2CCD4` (celah batu), `#9AA9B5` (topi tembok) | Memperlihatkan bahwa taman tetap bagian aman di dalam lingkungan bangsal. |
| **Furnitur Kayu & Gazebo** | `#B8814D` (meja/bangku), `#8C5A32` (tiang/trim) | `#6B4223` (bayangan kaki), `#D19D6A` (highlight) | Kayu natural mencegah suasana klinik terasa terlalu dingin/steril. |

### Standar Detail Multi-Tile & Kedalaman (Depth)
1. **Dinding 2.5D:** Dinding utara memiliki ketebalan tampak depan, baseboard, dan jendela kaca menghadap taman di perbatasan indoor-outdoor.
2. **Furnitur Multi-Tile Utuh (Bukan Tile 1x1 Berulang):**
   - **Nurse Station:** Konter berbentuk L utuh dengan monitor/komputer, map rekam medis, serta papan kasus bangsal di dinding belakang yang diberi penanda interaksi halus.
   - **Meja Ruang Aktivitas / TAK:** 1 meja besar menyatu per zona lengkap dengan kursi yang menghadap meja dari sekelilingnya.
   - **Papan Tulis:** 1 papan tulis lebar menyatu lengkap dengan tray spidol dan diagram jadwal ringkas, bukan kotak kecil berulang.
   - **Sudut Konseling:** 2 kursi/sofa berhadapan, meja kopi kecil, dan tanaman pot indoor di sudut bilik.
   - **Gazebo Taman:** Lantai dek kayu utuh, meja tengah, bangku, tiang sudut, serta atap/kanopi pada layer `foreground_above` (menjadi semi-transparan saat pemain berjalan di bawahnya).
3. **Bayangan & Y-Sorting:** Setiap karakter, pohon, bangku, dan meja memiliki bayangan lembut di bagian kaki agar menapak nyata di lantai.
4. **Sprite Karakter Mahasiswa Perawat (4 Arah, 32x32 px):**
   - 3 preset seragam mahasiswa keperawatan: **Scrubs Biru Medis** (`#1E6F9F`), **Scrubs Toska Klinik** (`#0D7377`), dan **Seragam Putih-Navy** (`#F1F5F9` dengan kerah/aksen `#1E3A5F`).
   - **Nametag di Kanvas:** Latar solid gelap lembut `#0F2430` (alpha 0.9) dengan teks `#F8FAFC` (rasio 15.26:1).

---

## 3. Sistem Desain UI Overlay (Light Clinical UI)

Seluruh antarmuka React memakai tampilan **Light Clinical UI** yang solid, kontras tinggi, bersih untuk latihan mandiri, dan bebas pola generik AI.

### Palet Warna UI & Verifikasi Kontras WCAG AA (R-25, R-29)

Palet aktif dibatasi ketat: **Netral Klinis Terang** + **1 Warna Brand Utama (Medical Teal)** + **1 Aksen Hangat Klinis (Warm Amber untuk sorotan fokus/catatan penting)** + warna semantik status.

| Token | Hex | Penggunaan | Pasangan Kontras Terverifikasi |
| :--- | :--- | :--- | :--- |
| `--surface-card` | `#FFFFFF` | Panel HUD utama, Entry Card, Modal Papan Kasus, Mini-map frame | Teks `#0F2430` -> **15.97:1** (PASS AA) |
| `--surface-subtle` | `#F4F8FA` | Latar input, daftar kasus sekunder, kartu panduan zona | Teks `#0F2430` -> **14.94:1** (PASS AA) |
| `--ink-primary` | `#0F2430` | Judul, label utama, isi rekam medis | Di atas `#FFFFFF` -> **15.97:1** (PASS AA) |
| `--ink-secondary` | `#415A6B` | Subjudul, metadata zona, label opsional | Di atas `#FFFFFF` -> **7.24:1** (PASS AA) |
| `--border-subtle` | `#CBD9E2` | Pembatas panel, garis pemisah antar-bagian | Kontras struktural lembut |
| `--border-control` | `#7A94A6` | Border input & tombol sekunder agar mudah dikenali | Di atas `#FFFFFF` -> **3.18:1** (PASS 3:1 non-text) |
| `--brand-teal` | `#0D7377` | Tombol utama ("Masuk Bangsal Jiwa", "Jadikan Fokus Latihan"), fokus ring | Teks `#FFFFFF` -> **5.62:1** (PASS AA) |
| `--brand-teal-hover` | `#0A5B5E` | Hover tombol utama, teks di atas `--brand-teal-soft` | Teks `#FFFFFF` -> **7.86:1** (PASS AA) |
| `--brand-teal-soft` | `#E6F4F4` | Latar chip zona privat aktif, pilihan seragam terpilih | Teks `#0A5B5E` -> **6.97:1** (PASS AA) |
| `--note-amber` | `#B45309` | Aksen catatan perhatian klinis & penanda Nurse Station aktif | Teks `#FFFFFF` -> **5.02:1** (PASS AA) |
| `--note-amber-soft` | `#FEF3C7` | Latar banner catatan batas klinis / handover | Teks `#92400E` -> **6.37:1** (PASS AA) |
| `--status-ok` / `soft` | `#166534` / `#DCFCE7` | Badge kasus berstatus `Tersedia` | `#166534` di `#DCFCE7` -> **6.49:1** (PASS AA) |
| `--status-err` / `soft` | `#991B1B` / `#FEE2E2` | Validasi form yang belum lengkap | `#991B1B` di `#FEE2E2` -> **6.80:1** (PASS AA) |

### Tipografi (R-06)
- **Font Utama:** `Plus Jakarta Sans` (Google Fonts + fallback `system-ui, -apple-system, sans-serif`). Keterbacaan teks bahasa Indonesia tajam, modern, dan ramah secara klinis.
- **Font Monospace Fungsional:** `IBM Plex Mono` (fallback `ui-monospace, monospace`). **Hanya** dipakai untuk data kode dan angka tabular (NIM, kode SP seperti `SP1-SP4`, dan kode tombol pintasan `WASD` / `E`). Dilarang dipakai sebagai judul dekoratif.
- **Skala Fluid & Aksesibel:** Teks isi minimum `13px-14px` (aman hingga zoom 200%), judul kartu `clamp(1.125rem, 1.5vw, 1.375rem)`.

### Radius, Elevasi, Kaca & Ikonografi (R-04, R-10, R-11, R-12, R-13)
- **Hierarki Border Radius:**
  - Kartu/Modal (`JoinModal`, Papan Kasus, Mini-map): `12px`
  - Tombol aksi, input, pilihan seragam: `8px`
  - Badge zona & status kasus: `6px`
  - `rounded-full` hanya dipakai untuk alas & knob Virtual Joystick karena bentuk lingkaran fisik.
- **Elevasi Selektif:** Panel HUD mengambang memakai border `1px solid #CBD9E2` + satu tingkat shadow halus (`0 4px 14px rgba(15, 36, 48, 0.10)`).
- **Batasan Glassmorphism (Dose Cap R-10):** Seluruh kartu HUD dan modal memakai permukaan **solid** (`#FFFFFF` / `#F4F8FA`). Efek blur ringan hanya dipakai pada **1 elemen**, yaitu scrim tipis di belakang Entry Card saat Live Ward Backdrop aktif.
- **Tanpa Glow & Tanpa Emoji Dekoratif:** Tidak memakai glow neon maupun emoji mentah di tombol/label. Seluruh ikon memakai **inline SVG geometris crisp `1.75px`**.
- **Copywriting (R-02, R-16):** Dilarang menggunakan tanda em dash (`—`) di seluruh teks UI.

### Gerak & Mikro-Interaksi (`MOTION 2`, R-19)
- **Prinsip:** Setiap transisi memberi umpan balik keadaan nyata; tidak ada animasi berulang tanpa henti (no endless pulse/bounce).
- **Momen Gerak Terencana:**
  1. Kamera preview pada Join Screen bergeser pelan menampilkan Bangsal Jiwa dan Taman; saat klik **"Masuk Bangsal Jiwa"**, kartu masuk memudar cepat (`180ms`) dan kamera mengunci halus ke avatar mahasiswa.
  2. Badge zona di HUD berubah halus (`150ms`) saat mahasiswa berpindah antara area terbuka, ruang TAK, sudut konseling, dan taman.
  3. Modal Papan Kasus dan drawer mini-map mobile membuka/menutup dengan transisi ringkas (`180ms`), menghormati `prefers-reduced-motion`.

---

## 4. Spesifikasi Layar & Komponen Fungsional

Setiap tombol dan kontrol yang ditampilkan wajib berfungsi penuh (R-26). Tidak ada elemen multiplayer kosong atau tombol pajangan.

### A. Layar Masuk (`JoinModal` + Live Ward Backdrop)
- **Latar Hidup:** Kanvas Phaser langsung dirender sejak halaman dibuka dalam mode pratinjau kamera (menyorot Nurse Station, Ruang Aktivitas, dan Taman Bangsal).
- **Kartu Masuk (`Clinical Entry Card`):**
  - Tanpa pilihan role Dosen, tanpa Passcode, dan tanpa Kode Sesi Multiplayer.
  - **Live Pixel-Art Avatar Preview:** Kotak pratinjau sprite mahasiswa yang langsung berubah saat mengganti pilihan seragam.
  - **Field Form:** Nama Mahasiswa (wajib), NIM (opsional, `IBM Plex Mono`), Pilihan Seragam Perawat (3 preset), dan tombol CTA **"Masuk Bangsal Jiwa"**.
  - **UI States (R-27):** Validasi inline jelas saat nama kosong dengan teks + ikon error kontras tinggi.

### B. Top-Left Location, Zone & Active Case HUD
- Menampilkan informasi fokus latihan secara ringkas:
  1. **Baris 1:** Nama area aktif (`Bangsal Jiwa` saat indoor / `Taman Bangsal` saat outdoor) + chip status privasi ruangan (`Area Terbuka` netral, atau `--brand-teal-soft` saat berada di zona privat seperti `Privat: Sudut Konseling 1`, `Privat: Meja TAK 2`, `Privat: Gazebo Barat`).
  2. **Baris 2 (Fokus Kasus Aktif):**
     - Jika mahasiswa belum memilih kasus: hint ringkas **"Kunjungi Nurse Station untuk memilih kasus latihan"**.
     - Jika mahasiswa sudah memilih kasus (misal Ardi): tombol chip interaktif **`Fokus: Ardi (Halusinasi)`** yang bisa diklik kapan saja untuk membuka ulang Rekam Medis Singkat tanpa harus berjalan balik ke Nurse Station.

### C. Top-Right Interactive Mini-map (Denah Bangsal)
- **Desktop (`>= 1024px`):** Mini-map tampil ringkas di pojok kanan atas (`~196px` lebar), dilengkapi tombol perkecil/tampilkan (collapse/expand).
- **Tablet & Mobile (`< 1024px`):** Ditampilkan melalui tombol toggle **"Denah"** (minimum `44x44px`) di pojok kanan atas agar bidang pandang kanvas tetap luas.
- **Isi Mini-map:**
  - Representasi proporsional 4 zona bangsal (Nurse Station, Ruang Aktivitas / TAK, Sudut Konseling, dan Taman Bangsal dengan 2 gazebo), membedakan tegas indoor biru-putih dan taman hijau.
  - **Titik Posisi Live:** Titik `--brand-teal` dengan ring putih untuk posisi mahasiswa (serta penanda lokasi Nurse Station dan titik pasien bila kasus aktif memiliki penempatan di bangsal).

### D. Panel Interaktif Nurse Station (Papan Kasus Bangsal, Rekam Medis & Panduan Zona)
- **Pemicu Interaksi:** Saat avatar mendekati konter atau papan informasi di **Nurse Station**, muncul tombol aksi kontekstual di bagian bawah tengah (**"Buka Papan Kasus & Rekam Medis"** dengan pintasan tombol `E` di desktop, minimal `44x44px` di mobile). Pemain juga bisa langsung mengeklik papan/konter Nurse Station saat dekat.
- **Arsitektur Skalabel (`WARD_CASES` di `packages/shared`):** Penambahan diagnosis/pasien baru di masa depan cukup menambah entri data tanpa merombak UI.
- **Isi Dialog (Light Clinical Modal, dapat ditutup dengan tombol Tutup atau `Escape`):**
  - **Tab 1: Daftar Kasus & Rekam Medis Singkat.**
    - **Daftar Diagnosis Bangsal:** Menampilkan **Halusinasi Auditori: Ardi (32 th)** berstatus `Tersedia (SP1-SP4)` dan 6 topik diagnosis kurikulum PsychNurse lainnya (*Harga Diri Rendah*, *Isolasi Sosial*, *Waham*, *Defisit Perawatan Diri*, *Risiko Perilaku Kekerasan*, *Risiko Bunuh Diri*) yang ditandai jujur sebagai `Segera hadir` tanpa mengarang nama pasien fiktif (R-26, R-38).
    - **Detail Rekam Medis Singkat Ardi (bersumber langsung dari `docs/sp1-ardi/SPEC.md`):**
      - Identitas dengan penanda **Pasien Simulasi (Fiktif)**, laki-laki, 32 tahun, setting Bangsal Jiwa.
      - **Ringkasan Handover Perawat:** Mendengar suara seperti ada yang memanggil namanya, terutama malam hari saat sendirian; merasa takut, sulit tidur, dan lelah; berhati-hati serta peka jika merasa tidak dipercaya; tidak selalu langsung bersedia berlatih.
      - **Fokus Tujuan Latihan (SP1 dan Peta SP1-SP4):** Pengkajian pengalaman suara (isi, frekuensi, waktu, pencetus, perasaan, respons, upaya) serta latihan menghardik dengan menghormati kesediaan pasien, dilengkapi gambaran singkat SP2 (penggunaan obat), SP3 (bercakap-cakap), dan SP4 (aktivitas terjadwal).
      - **Batas Klinis:** Simulasi pendidikan (bukan diagnosis nyata); tidak menetapkan atau mengubah obat di SP1; hal yang belum dikaji tidak boleh diasumsikan dari catatan.
    - **Aksi Nyata:** Tombol **"Jadikan Fokus Latihan"** mengaktifkan kasus terpilih ke HUD mahasiswa (atau menampilkan status **"Sedang Menjadi Fokus Latihan"** jika sudah aktif).
  - **Tab 2: Panduan Zona & Kontrol Bangsal:**
    - Penjelasan fungsi 4 zona bangsal (Nurse Station, Ruang Aktivitas / TAK, Sudut Konseling Tenang, Taman Bangsal) serta arti Area Terbuka vs Ruang Privat.
    - Panduan singkat kontrol (`WASD` / Panah, `E` interaksi, `M` toggle denah di desktop, Virtual Joystick di mobile).

### F. Dual-Side JRPG Voice Stage (Percakapan 2 Orang: Mahasiswa dan Pasien / Preceptor)
- **Tata Letak Panggung 2 Karakter (Pola 1, Desktop & Tablet `>= 640px`):**
  - **Sisi Kiri Bawah:** Bust portrait transparan **Mahasiswa Perawat** menghadap ke kanan (3 preset autentik: Perawat Pria Biru Medis, Perawat Wanita Hijab Toska, Perawat Wanita Putih-Navy).
  - **Sisi Kanan Bawah:** Bust portrait transparan **Lawan Bicara** (**Ns. Rina berhijab** atau **Ardi**) menghadap ke kiri (saling menatap mahasiswa).
  - **Active Speaker Spotlight:** Karakter yang sedang berbicara (atau saat mahasiswa merekam/menulis ucapan) tampil terang penuh (`opacity 100%`, `scale 1.0`) dengan *angled nameplate ribbon* di sisinya; lawan bicara yang sedang menyimak meredup tenang (`opacity 60%`, `scale 0.95`).
  - **Reflow Mobile (`< 640px`):** Otomatis menampilkan 1 bust pembicara aktif saja (kiri saat Mahasiswa bicara/merekam, kanan saat Ns. Rina/Ardi menjawab) bertengger di atas bar bawah agar teks dan kontrol suara tetap lebar penuh.
- **Alur Giliran Suara (*Turn-Based Voice & LLM Ready*):**
  1. **Audio TTS (`id-ID`):** Ucapan Ns. Rina dan Ardi dapat dibacakan otomatis (profil suara terpisah perempuan/laki-laki `id-ID`), dilengkapi tombol global **Audio ON/OFF** dan **Putar Ulang**.
  2. **Voice Composer Mahasiswa:** Tombol **Rekam Suara** (`SpeechRecognition` `id-ID`, tombol merah **Selesai Rekam** saat aktif) yang mengisi draf transkrip di kotak teks agar mahasiswa dapat memeriksa/mengedit sebelum **Kirim** (fallback ketik selalu tersedia bila mic tidak didukung).
  3. **Drawer Transkrip Samping:** Tombol **Transkrip (N)** membuka panel riwayat obrolan 2 arah di sisi kanan tanpa menghalangi karakter di map 2D.
  4. **Kejujuran Status Integrasi (R-38):** Sebelum disambungkan ke endpoint LLM Python PsychNurse, sesi pratinjau menandai badge jelas **Pratinjau Alur Voice (Siap Hubungkan ke LLM)**.

### G. Virtual Joystick (Touch / Mobile) & Hint Kontrol Ringkas (Desktop)
- **Mobile / Touch (`< 768px`):** Virtual Joystick di pojok kiri bawah (`96x96px`, bingkai klinis kontras tinggi dengan knob `--brand-teal`, `touch-action: none`, menghormati `safe-area-inset-bottom`).
- **Desktop (`>= 768px`):** Bar petunjuk kontrol 1 baris yang sangat ringkas dan bisa disembunyikan di pojok kiri bawah (`WASD / Panah: Jalan`, `E: Interaksi`, `M: Denah`).

---

## 5. Responsivitas 3 Rentang Layar & Aksesibilitas (R-03, R-32)

| Rentang Viewport | Tata Letak & Perilaku |
| :--- | :--- |
| **Mobile (`< 640px`)** | HUD kiri atas ringkas + chip fokus kasus; tombol `Denah` (`>= 44x44px`) di kanan atas; Virtual Joystick kiri bawah; tombol aksi Nurse Station di bawah tengah (tidak bertabrakan dengan joystick); Modal Papan Kasus berupa sheet penuh yang nyaman digulir. |
| **Tablet / Laptop Kecil (`640px - 1023px`)** | HUD atas lebih lega; tombol toggle `Denah` di kanan atas; Modal Papan Kasus 2 kolom ringkas; Entry Card terpusat rapi. |
| **Desktop (`>= 1024px`)** | Live Ward Backdrop penuh dengan zoom `2x`; Mini-map aktif di kanan atas; Modal Papan Kasus 2 panel (kiri daftar diagnosis, kanan rekam medis singkat); navigasi keyboard penuh (`WASD`/Panah, `E`, `M`, `Tab`, `Esc`). |

### Standar Keyboard & Fokus (R-32)
- Dilarang memakai `outline: none` tanpa pengganti. Seluruh elemen interaktif memakai `:focus-visible` dengan ring kontras `2px solid #0D7377` dan `outline-offset: 2px`.
- Modal dan overlay denah mobile selalu bisa ditutup dengan tombol `Escape`.
- Tidak ada informasi status yang hanya mengandalkan warna; setiap status selalu berpasangan dengan teks eksplisit.

---

## 6. Alasan Keputusan Utama (R-31)

- **Kenapa Singleplayer tanpa UI Multiplayer?** Karena fokus utama adalah latihan komunikasi klinis mandiri mahasiswa keperawatan; menghilangkan role dosen, passcode, kode sesi, dan status koneksi membuat layar jauh lebih bersih dan fokus pada pengalaman klinis.
- **Kenapa 1 map terpadu (Bangsal + Taman)?** Karena taman adalah halaman terapeutik milik bangsal jiwa yang sama, perpindahan seamless membuat mahasiswa dapat menjelajahi seluruh area bangsal dan taman dalam satu alur tanpa terputus loading.
- **Kenapa palet Klinis Bersih & Cerah?** Ruang rawat jiwa modern seharusnya terasa terang, aman, dan menenangkan; Light Clinical UI selaras dengan lingkungan RS dan menghilangkan kesan template dark-mode AI generik.
- **Kenapa Nurse Station berupa Papan Kasus Skalabel?** Persis seperti alur *handover* perawat sebelum menemui pasien, sekaligus siap menampung 7 topik diagnosis PsychNurse dengan pasien berbeda cukup lewat penambahan data di `WARD_CASES`.
- **Kenapa procedural 16-bit multi-tile?** Menghasilkan furnitur RSJ yang akurat (Nurse Station, meja TAK utuh, sudut konseling, gazebo bangsal) dengan ketajaman pixel tinggi tanpa bergantung pada paket aset eksternal.
- **Kenapa Mini-map interaktif di kanan atas?** Pada satu map besar yang memadukan indoor dan outdoor, denah membantu mahasiswa langsung memahami letak 4 zona bangsal dan navigasi ruang privat.
