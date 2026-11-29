# Technical Architecture & Documentation: 2D Pixel Art Playground (Taman & Ruang Diskusi)

Dokumen ini menjadi acuan teknis untuk membangun prototype **2D Top-Down Pixel Art Playground** di dalam folder terpisah `playground/` pada repository `psychnurse-ai`. Prototype ini dirancang untuk **latihan interaksi/diskusi mahasiswa** dengan pondasi arsitektur yang siap dikembangkan untuk **penggunaan kampus dan evaluasi dosen**.

---

## 1. Ringkasan Produk & Konteks Kampus

### Tujuan Utama
Menyediakan ruang virtual 2D bergaya **Pixel Art Top-Down** yang dapat diakses langsung melalui browser (Desktop & Mobile) tanpa instalasi, terdiri dari:
- **Taman (`park`)**: Area publik terbuka untuk berkumpul, simulasi percakapan santai, dan *private gazebo/bangku taman*.
- **Ruang Diskusi (`discussion_room`)**: Ruangan indoor berisi beberapa **meja diskusi (*breakout audio zones*)** sehingga beberapa kelompok mahasiswa dapat berlatih/berdiskusi secara bersamaan tanpa saling mengganggu, sementara **Dosen** dapat berkeliling atau memantau untuk evaluasi.

### Ruang Lingkup MVP (In-Scope)
- **Visual 2D Pixel Art:** Rendering tajam (*crisp pixel*) dengan `pixelArt: true` di Phaser 3.
- **Map Terhubung Portal:** `Taman` <-> `Ruang Diskusi` (dilengkapi zona audio privat per gazebo & per meja diskusi).
- **Peran Pengguna (Role):** `mahasiswa` (peserta latihan) dan `dosen` (fasilitator/evaluator dengan badge khusus & kontrol pemantauan).
- **Interaksi Inti:** Jalan (*top-down movement*), teks chat + *speech bubble*, dan *proximity voice* (LiveKit SFU).
- **Fondasi Evaluasi Dosen (Session Logging):** Pencatatan otomatis aktivitas sesi di server (kehadiran, riwayat perpindahan zona, transkrip teks chat, dan durasi bicara per mahasiswa) yang dapat diekspor (`JSON` / `CSV`) untuk bahan penilaian atau *debrief formatif*.
- **Multi-Perangkat:** Responsive penuh di browser Desktop (keyboard) dan Mobile (virtual joystick + layout adaptif).

### Rencana Ekspansi Pasca-MVP (Campus Roadmap)
- Integrasi autentikasi kampus (NIM/NIDN) & database persisten (Supabase/PostgreSQL).
- Panel **Rubrik Penilaian & Debrief Formatif** langsung di sisi Dosen.
- Integrasi **AI Patient / NPC** atau transkrip suara otomatis (*Speech-to-Text* via LiveKit Agents) agar selaras dengan ekosistem `PsychNurse`.

---

## 2. Tech Stack

| Layer | Teknologi | Peran & Alasan Pemilihan |
| :--- | :--- | :--- |
| **Game Engine** | **Phaser 3** (TypeScript) | Mendukung rendering pixel art tajam (`pixelArt: true`, `roundPixels: true`), tilemap Tiled native, collision, dan *Y-sorting*. |
| **UI Overlay** | **React + Vite + Tailwind CSS** | Menangani HUD (layar masuk, chatbox, kontrol mic, panel evaluator dosen, virtual joystick) agar responsif tanpa membebani Canvas. |
| **Map Builder** | **Tiled Map Editor** | Membuat map `park.tmj` dan `discussion_room.tmj` lengkap dengan collision, pintu portal, dan *breakout audio zones*. |
| **Game Server** | **Colyseus** (Node.js / TypeScript) | Manajemen state berbasis *Room* (`park`, `discussion_room`), delta sync ringan, serta hook server-side untuk pencatatan sesi evaluasi. |
| **Voice Engine** | **LiveKit** (SFU WebRTC) | Mendukung puluhan peserta di browser HP tanpa lag lewat *selective track subscription* (`autoSubscribe: false`). |
| **Monorepo** | **pnpm Workspaces** | Terisolasi penuh di dalam folder `playground/` agar tidak bercampur dengan kode Python/web utama di root repo. |

---

## 3. Arsitektur Sistem

```mermaid
flowchart LR
    subgraph Client["Browser Client (Desktop & Mobile)"]
        UI["React UI Shell (HUD, Chat, Mic, Panel Dosen, Joystick)"]
        Engine["Phaser 3 Pixel Art Engine (Map, Sprites, Physics)"]
        Audio["LiveKit SDK + Web Audio API (Spatial Gain)"]
        UI <--> Engine
        Engine --> Audio
    end

    subgraph GameBackend["Backend Server (playground/apps/server)"]
        Colyseus["Colyseus Server (WorldRoom: Park & Ruang Diskusi)"]
        Logger["SessionLogger (Log Kehadiran, Chat, Durasi Bicara)"]
        API["REST API (LiveKit Token & Export Evaluasi)"]
        Colyseus --> Logger
        Logger --> API
    end

    subgraph VoiceInfra["Voice Infrastructure"]
        LiveKit["LiveKit SFU Server (Cloud / Self-Host)"]
    end

    Engine <-->|"WebSocket (State, Role, Chat)"| Colyseus
    UI -->|"HTTP (Token & Export Log)"| API
    Audio <-->|"WebRTC Audio Tracks"| LiveKit
    API -.->|"Signed JWT per Room"| LiveKit
```

### Prinsip Pemisahan Tanggung Jawab
1. **Phaser 3** fokus pada dunia 2D pixel art: render map, gerakan karakter, collision, animasi sprite, speech bubble, dan deteksi jarak/zona.
2. **React** mengurus seluruh UI: form masuk (nama, NIM opsional, pilih role Mahasiswa/Dosen), chat, tombol mic, virtual joystick, dan panel ringkas Evaluator untuk Dosen.
3. **Zustand Store** menjadi jembatan ringan antara React dan Phaser agar state UI dan game loop tetap sinkron tanpa tight coupling.
4. **Colyseus + `SessionLogger`** menjadi *source of truth* untuk posisi, status peran, pesan chat, dan perekaman data observasi sesi.

---

## 4. Struktur Folder Terisolasi (`playground/`)

Seluruh kode prototype ditempatkan di `c:\Users\Salman\psychnurse-ai\playground\` sehingga terpisah bersih dari proyek Python (`app*.py`, `web/`, `models/`, dll.) di root repository:

```text
psychnurse-ai/
├── (file & folder eksisting tidak disentuh)
└── playground/
    ├── package.json
    ├── pnpm-workspace.yaml
    ├── .gitignore
    ├── packages/
    │   └── shared/
    │       └── src/
    │           ├── types.ts          # UserRole, ChatMessage, PortalData, SessionSummary
    │           └── constants.ts      # TILE_SIZE (16/32), radius proximity, nama map
    └── apps/
        ├── server/
        │   └── src/
        │       ├── index.ts                  # Express + Colyseus + API Token & Export Log
        │       ├── rooms/
        │       │   ├── WorldRoom.ts          # Room generik (park / discussion_room)
        │       │   └── schema/
        │       │       └── WorldState.ts     # Schema Player (termasuk role) & WorldState
        │       └── services/
        │           ├── livekit.ts            # Generate JWT token LiveKit
        │           └── sessionLogger.ts      # Rekam log chat, kehadiran, durasi bicara
        └── client/
            ├── public/
            │   └── assets/
            │       ├── maps/                 # park.tmj, discussion_room.tmj
            │       ├── tilesets/             # Tileset pixel art PNG
            │       └── sprites/              # Spritesheet karakter pixel art 4 arah
            └── src/
                ├── game/
                │   ├── PhaserGame.ts         # Config pixelArt: true, Scale.RESIZE
                │   ├── scenes/
                │   │   ├── BootScene.ts
                │   │   └── WorldScene.ts
                │   └── entities/
                │       ├── LocalPlayer.ts
                │       └── RemotePlayer.ts
                ├── network/
                │   ├── ColyseusClient.ts
                │   └── VoiceManager.ts       # LiveKit + Web Audio proximity + Observer Listen
                ├── store/
                │   └── useGameStore.ts
                └── components/
                    ├── JoinModal.tsx         # Nama, NIM (opsional), Role (Mahasiswa/Dosen)
                    ├── ChatOverlay.tsx       # Panel Desktop / Drawer Mobile
                    ├── VoiceControls.tsx     # Mute/Unmute, indikator Zona Diskusi
                    ├── LecturerPanel.tsx     # Daftar zona/kelompok, Observer mode, Export log
                    └── MobileJoystick.tsx    # Virtual joystick untuk touch device
```

---

## 5. Desain State, Role & Protokol Networking (Colyseus)

### Colyseus State Schema
```ts
class Player extends Schema {
  @type("string") sessionId: string;
  @type("string") name: string;
  @type("string") studentId: string;     // Opsional (NIM / NIDN) untuk identifikasi evaluasi
  @type("string") role: string;          // "mahasiswa" | "dosen"
  @type("string") avatarId: string;
  @type("number") x: number;
  @type("number") y: number;
  @type("string") direction: string;     // "up" | "down" | "left" | "right"
  @type("boolean") isMoving: boolean;
  @type("string") zoneId: string;        // "" = area terbuka, misal "meja_diskusi_1"
  @type("boolean") isMuted: boolean;
  @type("boolean") isSpeaking: boolean;
  @type("boolean") isObserver: boolean;  // Khusus dosen: mode pantau (sprite semi-transparan)
}

class WorldState extends Schema {
  @type("string") mapId: string;         // "park" | "discussion_room"
  @type("string") sessionCode: string;   // Kode sesi kelas/latihan (misal "KELAS-A")
  @type({ map: Player }) players = new MapSchema<Player>();
}
```

### Protokol Pesan (Client <-> Server)
| Event | Arah | Payload | Keterangan |
| :--- | :--- | :--- | :--- |
| `move` | Client -> Server | `{ x, y, direction, isMoving, zoneId }` | Throttle 50ms (20Hz). Perubahan `zoneId` dicatat oleh `SessionLogger`. |
| `chat` | Client -> Server | `{ text, scope }` | `scope`: `"room"` atau `"zone"` (chat khusus satu meja diskusi). Disimpan ke log sesi. |
| `chat_broadcast` | Server -> Client | `{ id, senderId, senderName, role, text, zoneId, timestamp }` | Ditampilkan di UI chat dan *speech bubble* di atas karakter (5 detik). |
| `voice_state` | Client -> Server | `{ isMuted, isSpeaking }` | Memicu cincin suara hijau di karakter & menghitung akumulasi durasi bicara di `SessionLogger`. |
| `observer_toggle` | Client -> Server | `{ isObserver, listenZoneId }` | Hanya diizinkan jika `role === "dosen"`. Memungkinkan dosen memantau zona tertentu tanpa mengganggu kelompok. |

### Pengaturan Khusus Pixel Art (Phaser 3)
Agar tampilan pixel art tetap tajam (*crisp*) di layar Retina Desktop maupun HP tanpa efek buram:
- `pixelArt: true`, `antialias: false`, `roundPixels: true` pada konfigurasi `Phaser.Game`.
- Zoom kamera menggunakan kelipatan bulat (*integer zoom*, misal `2x` atau `3x` untuk tile `16x16 px`, atau `1x`–`2x` untuk tile `32x32 px`).
- CSS canvas menggunakan `image-rendering: pixelated;`.

---

## 6. Spesifikasi Map Tiled (`.tmj`)

Menggunakan ukuran tile dasar **`16x16 px`** (dengan kamera zoom `3x` di Desktop / `2x` di Mobile) atau **`32x32 px`** tergantung tileset yang dipilih.

### Layer Wajib di Tiled
1. `ground` — Rumput taman, jalan setapak, lantai kayu/keramik ruang diskusi.
2. `ground_decor` — Bunga, bangku rendah, karpet meja diskusi.
3. `walls_collision` — Tembok, pohon, pagar, meja diskusi (`collides: true`).
4. `foreground_above` — Kanopi pohon, atap gazebo, bagian atas pintu (depth selalu di atas karakter).
5. `objects` *(Object Layer)*:
   - **`spawn`**: Titik awal (`default`, `from_discussion_room`, `from_park`).
   - **`portal`**: Pintu penghubung antar map (`targetMap`, `targetSpawn`, `label`).
   - **`audio_zone`**: Area kotak zona diskusi privat (`zoneId`, `zoneLabel`).

### Tata Letak 2 Map MVP
1. **`park.tmj` (Taman Kampus):**
   - Area rumput terbuka + jalan setapak + titik spawn utama.
   - 2 area **Gazebo / Bangku Taman** dengan `audio_zone` (`gazebo_1`, `gazebo_2`) untuk latihan berpasangan (*roleplay 1-on-1*).
   - 1 bangunan **Gedung Diskusi** dengan pintu `portal` menuju `discussion_room`.
2. **`discussion_room.tmj` (Ruang Diskusi):**
   - Area lobi kecil dekat pintu masuk (area terbuka untuk arahan awal dosen).
   - 3–4 **Meja Diskusi Kelompok** masing-masing dibungkus kotak `audio_zone` (`meja_1`, `meja_2`, `meja_3`, `meja_4`) — di dalam meja, suara seluruh anggota kelompok terdengar jelas 100% dan terisolasi dari meja lain.
   - 1 area **Papan Tulis / Podium Depan** (opsional zona `podium` untuk presentasi/debrief bersama).
   - Pintu `portal` kembali ke `park`.

---

## 7. Arsitektur Proximity Voice & Mode Evaluasi Dosen

```mermaid
sequenceDiagram
    actor User as Mahasiswa / Dosen
    participant Client as Browser Client
    participant Server as Colyseus + Logger + API
    participant LK as LiveKit SFU

    User->>Client: Isi Nama, Role, Klik "Masuk" (Unlock AudioContext + Mic)
    Client->>Server: Join WorldRoom (mapId="park", role)
    Server-->>Client: Room Connected (roomId="park_KELAS-A")
    Client->>Server: POST /api/livekit-token (roomId, sessionId, role)
    Server-->>Client: LiveKit JWT Token
    Client->>LK: Connect (autoSubscribe = false)

    loop Proximity Tick (200ms)
        Client->>Client: Cek jarak & zoneId ke tiap remote player
        alt Mode Normal (Area Terbuka)
            Client->>LK: Subscribe jika d < 352px, Unsubscribe jika d > 448px
            Client->>Client: Atur GainNode (quadratic rolloff) + StereoPanner
        else Sama-sama di Private Zone (Gazebo / Meja Diskusi)
            Client->>LK: Subscribe sesama penghuni zoneId (Gain = 1.0)
            Client->>LK: Unsubscribe pemain di luar zoneId
        else Dosen dalam Observer Listen ke Meja X
            Client->>LK: Subscribe seluruh penghuni Meja X (Mic Dosen default muted)
        end
    end
```

### Rumus Proximity & Hysteresis
- `MAX_VOLUME_RADIUS` ($R_{\min}$) = `3 tile` (volume 100%).
- `SUBSCRIBE_RADIUS` ($R_{\max}$) = `11 tile` (mulai subscribe & redaman halus).
- `UNSUBSCRIBE_RADIUS` = `14 tile` (putus subscribe untuk hemat kuota & baterai HP).

$$
\text{gain} = \left(1 - \frac{d - R_{\min}}{R_{\max} - R_{\min}}\right)^2
$$

### Pondasi Evaluasi Dosen (`SessionLogger`)
Di tahap prototype, `SessionLogger` berjalan *in-memory* (plus simpan berkala ke file JSON lokal di server agar aman jika restart) dan melacak data berikut per `sessionCode`:
- **Daftar Peserta:** Nama, NIM/ID, Role, waktu masuk & keluar.
- **Metrik Partisipasi per Mahasiswa:**
  - Total waktu berada di Taman vs Ruang Diskusi vs masing-masing Meja Diskusi.
  - Jumlah pesan chat yang dikirim.
  - Estimasi durasi berbicara aktif (`totalSpeakingSeconds` yang dihitung dari perubahan state `isSpeaking`).
- **Transkrip Chat Terurut Waktu:** Lengkap dengan stempel waktu, lokasi (`park` / `meja_1`), pengirim, dan isi pesan.
- **Endpoint Export (Khusus Role Dosen):** `GET /api/sessions/:sessionCode/export?format=json|csv` yang bisa langsung diunduh dari tombol di `LecturerPanel`.

> [!NOTE]
> Pada tahap prototype, role Dosen menggunakan kode akses sederhana (misal *passcode* di `.env` server) agar mahasiswa tidak sembarangan memilih mode Evaluator saat testing kelas. Saat naik ke tahap produksi kampus, ini langsung diganti dengan autentikasi akun kampus.

---

## 8. Desain Responsive: Desktop vs Mobile

| Aspek | Desktop (`>= 768px`) | Mobile (`< 768px` / Touch) |
| :--- | :--- | :--- |
| **Viewport** | `100vw x 100vh`, `Phaser.Scale.RESIZE`. | `100vw x 100dvh` (`dvh` agar kontrol bawah tidak ketutup address bar). |
| **Kamera Pixel Art** | Integer zoom `3x` (tile 16px) / `2x` (tile 32px). | Integer zoom `2x` (tile 16px) / `1x` (tile 32px) supaya bidang pandang luas di portrait. |
| **Kontrol Jalan** | `WASD` / Arrow Keys + tombol `E` (opsional interaksi). | **Virtual Joystick** di kiri bawah + tombol aksi kontekstual saat dekat pintu. |
| **Text Chat** | Panel transparan di kiri bawah (`Enter` fokus ketik, `Esc` tutup). | Tombol floating chat + drawer bottom-sheet + **Speech Bubble** di atas karakter. |
| **Panel Dosen** | Drawer kanan (daftar mahasiswa online, filter per Meja Diskusi, tombol *Listen* & *Export CSV/JSON*). | Modal ringkas lewat ikon *Clipboard/Evaluator* di pojok kanan atas. |
| **Audio Policy HP** | Unlock audio lewat klik tombol "Masuk". | Wajib `echoCancellation: true`, `noiseSuppression: true`, dan `AudioContext.resume()` di handler tap "Masuk". |

---

## 9. Strategi Hosting Prototype

1. **Client (`playground/apps/client`):** **Vercel** / **Cloudflare Pages** (Gratis, HTTPS otomatis — wajib untuk izin mikrofon WebRTC).
2. **Server (`playground/apps/server`):** **Railway** / **Fly.io** / **Render** (mendukung WebSocket Colyseus persisten, Gratis – \$5/bln).
3. **Voice Server:** **LiveKit Cloud** Free Tier (cukup untuk uji coba 1 kelas 20–40 mahasiswa).
