# 2D Pixel Art Playground (Taman & Ruang Diskusi)

Prototype ruang virtual 2D top-down bergaya **Pixel Art** untuk latihan interaksi mahasiswa dan evaluasi dosen. Terisolasi di dalam folder `playground/`.

## Dokumentasi
- [Technical Architecture](./docs/technical-architecture.md)
- [Implementation Plan](./docs/implementation-plan.md)

## Struktur Monorepo
- `packages/shared` — Konstanta map, radius proximity, dan tipe data bersama (`client` & `server`).
- `apps/server` — Colyseus Game Server (`WorldRoom`), `SessionLogger` (evaluasi dosen), dan REST endpoint token LiveKit.
- `apps/client` — Vite + React + Tailwind + Phaser 3 (Pixel Art) + LiveKit Client.

## Menjalankan Secara Lokal

Pastikan Node.js (via `fnm`) dan `pnpm` aktif:

```bash
cd playground
pnpm install
pnpm dev
```

- **Client:** `http://localhost:5173`
- **Server (Colyseus + API):** `http://localhost:2567`
- **Health Check:** `http://localhost:2567/health`

## Konfigurasi Environment Server
Salin `apps/server/.env.example` menjadi `apps/server/.env` lalu isi kredensial LiveKit (opsional saat testing movement/multiplayer, wajib saat mengaktifkan proximity voice) serta `LECTURER_PASSCODE` untuk akses role Dosen.
