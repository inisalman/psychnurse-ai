# Panduan Deployment PsychNurse AI (Cloudflare Workers + VPS GreenCloud Docker Swarm)

Arsitektur produksi split yang hemat RAM, bebas CORS, bebas bug cookie lintas domain, dan otomatis HTTPS:

- **Frontend + Edge Proxy (Cloudflare Workers Static Assets):** `https://psychnurse.ngaskep.web.id`
  - `/` → **Web Full-Stack Dashboard** (7 Diagnosis × SP1–SP4, login mahasiswa/dosen, *text-first* + suara pasien, Quote-Verified Debrief)
  - `/playground/` → **2D Pixel Art Bangsal Playground** (Phaser 3 + React)
  - `/api/*` & `/health` → di-proxy **same-origin** ke VPS GreenCloud
- **Backend AI + LLM (VPS GreenCloud — 4 vCPU EPYC-Rome / 7.7 GiB RAM, Single-Node Swarm):** `https://api-psychnurse.ngaskep.web.id`
  - `llama` (`ghcr.io/ggml-org/llama.cpp:server`): auto-download `student-qwen3-1.7b-sp1-sp4-v2-Q4_K_M.gguf` (~1.03 GB) dari Hugging Face `salmanid/psychnurse-student-qwen3-1.7b-sp1-sp4-v2`, internal Swarm network saja (`memory limit 2.5G`, `cpus 3.0`, `--threads 3 --ctx-size 2048 --parallel 1 --flash-attn on`)
  - `api` (`psychnurse-api:latest`): melayani Web Dashboard API + 2D Playground `/api/sim/*` sekaligus (`memory limit 512M`, `cpus 1.0`)

---

## Bagian 1 — Deploy Backend AI di VPS GreenCloud (Docker Swarm)

SSH ke VPS GreenCloud (`build`), lalu jalankan:

```bash
# 1. Clone repo (atau git pull jika sudah ada)
git clone https://github.com/inisalman/psychnurse-ai.git
cd psychnurse-ai

# 2. Cek sisa RAM & Swarm node (pastikan sisa RAM >= 2.5 GiB)
free -h
docker node ls

# 3. Build image API Python (~160 MB)
docker build -t psychnurse-api:latest .

# 4. Deploy stack Docker Swarm
docker stack deploy -c deploy/vps/docker-compose.swarm.yml psychnurse

# 5. Pantau boot pertama (llama akan otomatis download model 1.03 GB dari Hugging Face sekali saja)
docker stack services psychnurse
docker service logs -f psychnurse_llama
docker service logs -f psychnurse_api

# 6. Verifikasi health lokal di VPS
curl -s http://127.0.0.1:8780/health
curl -s http://127.0.0.1:8780/api/sim/status
```

### Ekspos Backend ke `https://api-psychnurse.ngaskep.web.id`
Pilih salah satu sesuai setup VPS kamu:
- **Opsi A (Paling Aman — Cloudflare Tunnel, 0 port publik terbuka):**
  1. Buka Cloudflare Zero Trust → Networks → Tunnels → buat tunnel & ambil `CLOUDFLARED_TOKEN`.
  2. Tambah Public Hostname: `api-psychnurse.ngaskep.web.id` → Service: `http://api:8780`.
  3. Uncomment blok `cloudflared` di `deploy/vps/docker-compose.swarm.yml`, hapus blok `ports:` di service `api`, lalu jalankan:
     ```bash
     export CLOUDFLARED_TOKEN="eyJ..."
     docker stack deploy -c deploy/vps/docker-compose.swarm.yml psychnurse
     ```
- **Opsi B (Reverse Proxy Swarm / Host yang sudah ada — Traefik / Caddy / Nginx):**
  - Arahkan subdomain HTTPS `api-psychnurse.ngaskep.web.id` ke `http://127.0.0.1:8780` (atau attach service `api` ke overlay network proxy kamu dan hapus `ports:` agar port 8780 tidak terekspos langsung ke internet).

Verifikasi dari laptop:
```bash
curl -s https://api-psychnurse.ngaskep.web.id/health
```

---

## Bagian 2 — Deploy Frontend + Edge Proxy di Cloudflare Workers

Di laptop (Node.js `>= 22.18` & `pnpm`):

```bash
cd deploy/cloudflare

# 1. Install dependencies (termasuk cf CLI)
npm install

# 2. Login Cloudflare (cukup sekali)
npx cf auth login

# 3. Build Web Dashboard + 2D Playground & deploy ke psychnurse.ngaskep.web.id
npm run deploy
```

> **Catatan Custom Domain:** Pastikan zona `ngaskep.web.id` sudah aktif di akun Cloudflare yang sama (seperti `antibully.ngaskep.web.id` dan `cemas.ngaskep.web.id`). `cf deploy` akan otomatis mendaftarkan custom domain `psychnurse.ngaskep.web.id` sesuai `cloudflare.config.ts`.

---

## Bagian 3 — Verifikasi End-to-End Sebelum Presentasi

1. Buka **`https://psychnurse.ngaskep.web.id`** → login pakai akun demo **`mhs.ayu` / `demo1234`** (atau **`dosen.salman` / `demo1234`**).
2. Mulai sesi **SP1 Halusinasi Auditori (Ardi)** → ketik sapaan → pastikan respons pasien datang dari `student-qwen3-1.7b-sp1-sp4-v2` (cek badge mode di header) + suara TTS berbunyi.
3. Klik **`2D Bangsal Playground ↗`** di topbar → buka **`https://psychnurse.ngaskep.web.id/playground/`** → pastikan avatar, map 2D pixel art, portrait (`/assets/portraits/ardi.png`), dan percakapan live terhubung ke backend VPS.
4. Update link Live Demo di `README.md` dan slide Canva!
