# Implementation Plan: Prototype 2D Pixel Art Playground (`playground/`)

Rencana eksekusi ini telah disesuaikan dengan keputusan final:
- **Lokasi:** Folder terisolasi `c:\Users\Salman\psychnurse-ai\playground\`
- **Gaya Visual:** 2D Top-Down **Pixel Art**
- **Map MVP:** **Taman** (`park`) + **Ruang Diskusi** (`discussion_room`) dengan meja diskusi ber-zona audio privat
- **Konteks Penggunaan:** Latihan mahasiswa & pondasi **Evaluasi Dosen** (role, *observer mode*, dan *session logging*)

---

## 1. Peta Jalan Fase Eksekusi

```mermaid
flowchart LR
    P0["Fase 0: Setup Monorepo & Aset Pixel Art"]
    P1["Fase 1: Map Taman, Ruang Diskusi & Movement"]
    P2["Fase 2: Multiplayer, Role & Portal"]
    P3["Fase 3: Text Chat & Speech Bubble"]
    P4["Fase 4: Proximity Voice & Panel Dosen"]
    P5["Fase 5: Mobile Polish & Uji Kelas"]

    P0 --> P1 --> P2 --> P3 --> P4 --> P5
```

---

## 2. Rincian Pekerjaan per Fase

### Fase 0: Setup Monorepo Terisolasi & Aset Pixel Art
**Tujuan:** Menyiapkan struktur `playground/` yang bersih tanpa menyentuh file Python/`web/` eksisting di root repo.

- [ ] Inisialisasi `playground/` sebagai **pnpm workspace** (`apps/client`, `apps/server`, `packages/shared`) lengkap dengan `.gitignore` lokal.
- [ ] Setup `apps/client`: Vite + React + TypeScript + Tailwind CSS + Phaser 3 + Zustand.
- [ ] Setup `apps/server`: Node.js + TypeScript + Express + Colyseus + `livekit-server-sdk`.
- [ ] Setup `packages/shared`: konstanta (`TILE_SIZE`, radius proximity, daftar map & zona) serta tipe data (`UserRole`, `ChatMessage`, `SessionExport`).
- [ ] Siapkan aset **Pixel Art** awal (bisa langsung menggunakan tileset CC0/gratis atau generator *procedural placeholder* tile pixel art terlebih dahulu agar langsung bisa jalan sebelum dipoles di Tiled):
  - Map `park.tmj` (taman, jalan setapak, 2 gazebo `audio_zone`, pintu menuju Ruang Diskusi).
  - Map `discussion_room.tmj` (lobi ruangan, 3–4 meja diskusi `audio_zone` terpisah, pintu kembali ke Taman).
  - Spritesheet pixel art karakter 4 arah (minimal 3–4 preset avatar mahasiswa + 1 gaya/badge khusus dosen).

**Kriteria Selesai:** Menjalankan dev script di `playground/` menyalakan client & server secara bersamaan tanpa konflik dengan environment Python di root repo.

---

### Fase 1: Dunia Pixel Art, Movement Top-Down & Kontrol Mobile
**Tujuan:** Karakter bisa menjelajahi Taman & Ruang Diskusi dengan tampilan pixel tajam di Desktop maupun HP.

- [ ] Konfigurasi Phaser 3 dengan `pixelArt: true`, `antialias: false`, `roundPixels: true`, dan `Phaser.Scale.RESIZE`.
- [ ] Buat `BootScene` dan `WorldScene` untuk memuat map JSON (`park` & `discussion_room`), collision layer, dan *Y-sorting*.
- [ ] Implementasikan `LocalPlayer` dengan animasi jalan 4 arah (*idle* & *walk*) serta deteksi masuk/keluar area `audio_zone` (menampilkan indikator visual lembut saat masuk area Gazebo / Meja Diskusi).
- [ ] Terapkan viewport responsif `100vw x 100dvh` dan zoom kamera bulat (*integer zoom*) yang adaptif antara Desktop dan Mobile.
- [ ] Implementasikan kontrol ganda:
  - **Desktop:** `WASD` / Arrow Keys.
  - **Mobile:** `MobileJoystick` (virtual joystick sentuh di kiri bawah).

**Kriteria Selesai:** Karakter dapat bergerak mulus dengan visual pixel tajam, tertahan tembok/meja/pohon, indikator zona muncul saat duduk di Meja Diskusi/Gazebo, dan nyaman dikontrol di layar HP.

---

### Fase 2: Realtime Multiplayer, Role (Mahasiswa/Dosen) & Portal Ruangan
**Tujuan:** Mahasiswa dan dosen bisa masuk ke sesi kelas yang sama, saling melihat pergerakan, dan berpindah antara Taman dan Ruang Diskusi.

- [ ] Bangun `WorldState` schema & `WorldRoom` di Colyseus (mendukung `mapId`, `sessionCode`, dan atribut `role` + `studentId`).
- [ ] Buat `JoinModal`:
  - Input Nama, NIM/NIDN (opsional), Kode Sesi (default misal `LATIHAN-1`).
  - Pilihan Role: **Mahasiswa** atau **Dosen** (dengan input passcode sederhana dari `.env` server untuk role Dosen).
  - Pilihan preset avatar pixel art + tombol **"Masuk Taman"**.
- [ ] Sinkronisasi posisi `LocalPlayer` (20Hz) dan interpolasi halus (*Lerp*) pada `RemotePlayer` lengkap dengan nametag & badge role (`[Dosen]` berwarna kontras).
- [ ] Implementasikan **Portal Pintu** (`Taman` <-> `Ruang Diskusi`) dengan transisi *fade* dan penempatan spawn di depan pintu.
- [ ] Tampilkan HUD lokasi (nama ruangan, nama zona saat ini misal *"Meja Diskusi 2"*, dan jumlah peserta aktif).

**Kriteria Selesai:** 2–3 tab browser (kombinasi Mahasiswa & Dosen) tersinkronisasi mulus; berpindah dari Taman ke Ruang Diskusi memisahkan instance pemain dengan rapi.

---

### Fase 3: Text Chat, Speech Bubble & Pencatatan Sesi Awal
**Tujuan:** Komunikasi teks berjalan mulus sekaligus mulai merekam bukti percakapan untuk bahan evaluasi dosen.

- [ ] Implementasikan `chat` & `chat_broadcast` di `WorldRoom` (mendukung indikator apakah pesan dikirim di area terbuka atau di dalam zona meja diskusi tertentu).
- [ ] Buat `ChatOverlay`:
  - **Desktop:** Panel transparan di kiri bawah (`Enter` fokus ketik, `Esc` keluar).
  - **Mobile:** Tombol floating chat + drawer bottom-sheet agar tidak menghalangi layar permainan.
  - Isolasi input keyboard Phaser saat sedang mengetik chat.
- [ ] Render **Speech Bubble** bergaya pixel art di atas kepala karakter di dalam Canvas (otomatis hilang setelah 5 detik).
- [ ] Implementasikan **`SessionLogger`** di server:
  - Mencatat waktu masuk/keluar tiap peserta, perpindahan ruangan/meja, dan seluruh transkrip chat berstempel waktu.
  - Simpan snapshot log berkala ke file JSON lokal di server agar aman dari restart.

**Kriteria Selesai:** Pesan teks muncul realtime di panel chat & speech bubble, tidak memicu karakter berjalan saat mengetik, dan log transkrip tercatat rapi di server.

---

### Fase 4: Proximity Voice (LiveKit) & Panel Evaluator Dosen
**Tujuan:** Obrolan suara berbasis jarak, isolasi meja diskusi, dan fitur pemantauan serta ekspor data evaluasi untuk Dosen.

- [ ] Siapkan konfigurasi **LiveKit** (LiveKit Cloud free tier atau Docker lokal) dan endpoint `POST /api/livekit-token` di server.
- [ ] Bangun `VoiceManager` di client:
  - Unlock `AudioContext` dan minta izin mic (`echoCancellation`, `noiseSuppression`, `autoGainControl`) saat klik **"Masuk Taman"**.
  - Koneksi ke LiveKit (`autoSubscribe: false`) yang otomatis berpindah room saat melewati portal pintu.
- [ ] Implementasikan **Proximity Loop (200ms)**:
  - Area terbuka: *hysteresis* subscribe/unsubscribe berdasarkan jarak + Web Audio `GainNode` (quadratic rolloff) & `StereoPannerNode`.
  - Zona Privat (`gazebo_1`, `meja_1`, dll.): isolasi penuh antar zona (volume 100% hanya untuk sesama penghuni zona).
- [ ] Tambahkan `VoiceControls` (Mute/Unmute, indikator status mic) + **Visual Speaking Ring** di karakter + pencatatan durasi bicara aktif (`totalSpeakingSeconds`) ke `SessionLogger`.
- [ ] Bangun **`LecturerPanel`** (hanya tampil bagi `role === "dosen"`):
  - Ringkasan daftar mahasiswa online beserta lokasi/meja saat ini.
  - Toggle **Mode Observer** (karakter dosen menjadi semi-transparan dan bisa memilih *"Dengarkan Meja X"* dengan mic otomatis termute untuk mengobservasi kelompok secara tidak mengganggu).
  - Tombol **Unduh Laporan Sesi (CSV / JSON)** berisi daftar kehadiran, durasi bicara per mahasiswa, dan transkrip chat untuk bahan evaluasi / *debrief formatif*.

**Kriteria Selesai:** Obrolan suara jernih saat dekat dan hilang saat jauh, 2 meja diskusi di dalam Ruang Diskusi tidak saling bocor suara, dosen bisa berpindah memantau tiap meja, dan laporan sesi bisa diunduh dalam format CSV/JSON.

---

### Fase 5: Mobile Polish, Uji Stabilitas & Deploy Uji Coba Kampus
**Tujuan:** Memastikan prototype nyaman dipakai langsung oleh mahasiswa dan dosen dari HP masing-masing saat uji coba kelas.

- [ ] Poles interaksi virtual keyboard di **Chrome Android** dan **Safari iOS** (`visualViewport` API agar drawer chat tidak menutupi input atau merusak zoom pixel art).
- [ ] Tambahkan *auto-reconnect* ringan untuk WebSocket & LiveKit jika HP sempat mengunci layar atau pindah tab sebentar.
- [ ] Buat script uji beban (*load test*) 15–20 dummy bot mahasiswa yang bergerak di Taman & Ruang Diskusi untuk verifikasi FPS dan kestabilan server.
- [ ] Deploy client (Vercel/Cloudflare Pages — HTTPS) dan server (Railway/Fly.io), lalu uji langsung dengan kombinasi Laptop WiFi + HP 4G/5G.

**Kriteria Selesai:** Link prototype dapat dibuka dari HP mahasiswa tanpa error izin mic, audio stabil di jaringan seluler, dan dosen dapat mengunduh rekap aktivitas kelas setelah sesi selesai.

---

## 3. Rekomendasi Aset Pixel Art Gratis (Siap Pakai untuk Prototype)

- **LimeZu – Modern Exteriors & Modern Interiors (Free Demo, 16x16 / 32x32)** di itch.io — paling pas untuk vibe taman kampus modern + ruang diskusi bermeja.
- **Kenney – RPG Urban Pack / Roguelike Indoors** (CC0) — lisensi bebas penuh, sangat bersih untuk prototype awal.
- **Universal LPC Spritesheet Generator** — langsung ekspor spritesheet karakter pixel art 4 arah dengan variasi seragam/pakaian mahasiswa dan dosen.

> [!TIP]
> Pada **Fase 0–1**, kita bisa langsung membuat *pixel-art placeholder tileset & spritesheet* secara programatik/ringan terlebih dahulu agar game langsung jalan dalam hitungan menit, lalu tinggal menukar file gambar PNG dan `.tmj` di folder `assets/` saat aset final dari itch.io/Tiled sudah dipilih.

---

## 4. Matriks Risiko & Mitigasi (Konteks Kelas / Kampus)

| Risiko | Dampak | Mitigasi |
| :--- | :--- | :--- |
| **Gema audio saat mahasiswa di ruang fisik yang sama / tanpa headset** | Suara feedback keras saat uji coba di kelas. | Wajib `echoCancellation: true` & `noiseSuppression: true`; sediakan tombol Mute besar & default mute saat masuk mode Observer. |
| **Audio diblokir iOS Safari / Chrome Mobile** | Mahasiswa tidak mendengar suara rekan kelompok. | Unlock `AudioContext` dan `room.startAudio()` di dalam aksi klik tombol **"Masuk Taman"**; tampilkan banner fallback *"Ketuk untuk aktifkan suara"* jika diblokir browser. |
| **Mahasiswa menyamar jadi Dosen** | Bisa mengakses mode Observer / unduh laporan. | Validasi role Dosen di server menggunakan passcode khusus kelas (`LECTURER_PASSCODE` di `.env`) sebelum mengizinkan akses panel/endpoint evaluasi. |
| **Baterai HP cepat panas saat 30+ mahasiswa masuk Taman** | Pengalaman latihan terganggu. | `autoSubscribe: false` di LiveKit + unsubscribe otomatis di luar radius 14 tile + throttle update posisi ke 20Hz. |
| **Data evaluasi hilang jika server prototype restart** | Rekap latihan kelas tidak tersimpan. | `SessionLogger` otomatis flush ringkasan sesi ke file JSON di disk setiap beberapa menit dan saat room kosong. |
