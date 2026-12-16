import { execSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const EDGE_DIR = path.resolve(__dirname, "..");
const REPO_ROOT = path.resolve(EDGE_DIR, "..", "..");
const PUBLIC_DIR = path.join(EDGE_DIR, "public");
const PLAYGROUND_DIR = path.join(REPO_ROOT, "playground");
const PLAYGROUND_CLIENT_DIR = path.join(PLAYGROUND_DIR, "apps", "client");
const PLAYGROUND_CLIENT_DIST = path.join(PLAYGROUND_CLIENT_DIR, "dist");
const PLAYGROUND_ASSETS = path.join(PLAYGROUND_CLIENT_DIR, "public", "assets");
const WEB_APP_HTML = path.join(REPO_ROOT, "web", "app.html");

console.log("[prepare-assets] Building 2D Playground client with VITE_BASE_PATH=/playground/ ...");
execSync("npm run build", {
  cwd: PLAYGROUND_CLIENT_DIR,
  stdio: "inherit",
  env: {
    ...process.env,
    VITE_BASE_PATH: "/playground/",
  },
});

console.log("[prepare-assets] Assembling static assets into deploy/cloudflare/public/ ...");
fs.rmSync(PUBLIC_DIR, { recursive: true, force: true });
fs.mkdirSync(PUBLIC_DIR, { recursive: true });

// 1. Web Dashboard -> /
fs.copyFileSync(WEB_APP_HTML, path.join(PUBLIC_DIR, "index.html"));

// 2. 2D Pixel Art Playground -> /playground/
fs.cpSync(PLAYGROUND_CLIENT_DIST, path.join(PUBLIC_DIR, "playground"), { recursive: true });

// 3. Mirror /assets/ at root so root-relative portrait URLs (/assets/portraits/*.png) resolve cleanly
if (fs.existsSync(PLAYGROUND_ASSETS)) {
  fs.cpSync(PLAYGROUND_ASSETS, path.join(PUBLIC_DIR, "assets"), { recursive: true });
}

console.log("[prepare-assets] Done! Output ready in deploy/cloudflare/public/");
