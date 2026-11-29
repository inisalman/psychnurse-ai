import Phaser from "phaser";
import { AVATAR_PRESETS, TILE_ID, TILE_SIZE, type AvatarId } from "@playground/shared";

const px = (
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  color: string,
) => {
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w, h);
};

export function registerPixelArtTextures(scene: Phaser.Scene): void {
  if (!scene.textures.exists("tileset_pixel")) {
    generateTilesetTexture(scene);
  }

  for (const preset of AVATAR_PRESETS) {
    const key = `avatar_${preset.id}`;
    if (!scene.textures.exists(key)) {
      generateAvatarSpritesheet(
        scene,
        key,
        preset.shirtHex,
        preset.hairHex,
        preset.accentHex,
      );
      registerAvatarAnimations(scene, preset.id);
    }
  }
}

function generateTilesetTexture(scene: Phaser.Scene): void {
  const tileCount = 16; // indeks 0..15
  const canvasTex = scene.textures.createCanvas(
    "tileset_pixel",
    TILE_SIZE * tileCount,
    TILE_SIZE,
  );
  if (!canvasTex) return;
  const ctx = canvasTex.getContext();
  ctx.imageSmoothingEnabled = false;

  const drawTile = (id: number, fn: (ox: number) => void) => {
    fn(id * TILE_SIZE);
  };

  // 1: GRASS
  drawTile(TILE_ID.GRASS, (ox) => {
    px(ctx, ox, 0, 32, 32, "#4ade80");
    px(ctx, ox + 4, 6, 4, 2, "#22c55e");
    px(ctx, ox + 20, 14, 4, 2, "#22c55e");
    px(ctx, ox + 10, 24, 4, 2, "#22c55e");
    px(ctx, ox + 24, 4, 2, 2, "#86efac");
  });

  // 2: GRASS_FLOWER
  drawTile(TILE_ID.GRASS_FLOWER, (ox) => {
    px(ctx, ox, 0, 32, 32, "#4ade80");
    px(ctx, ox + 8, 10, 4, 4, "#fef08a");
    px(ctx, ox + 10, 12, 2, 2, "#f59e0b");
    px(ctx, ox + 20, 20, 4, 4, "#fbcfe8");
    px(ctx, ox + 22, 22, 2, 2, "#ec4899");
  });

  // 3: PATH (jalan setapak batu)
  drawTile(TILE_ID.PATH, (ox) => {
    px(ctx, ox, 0, 32, 32, "#d6d3d1");
    px(ctx, ox + 2, 2, 12, 12, "#e7e5e4");
    px(ctx, ox + 16, 4, 14, 10, "#e7e5e4");
    px(ctx, ox + 4, 16, 14, 14, "#e7e5e4");
    px(ctx, ox + 20, 18, 10, 12, "#e7e5e4");
  });

  // 4: GAZEBO_FLOOR (lantai kayu hangat)
  drawTile(TILE_ID.GAZEBO_FLOOR, (ox) => {
    px(ctx, ox, 0, 32, 32, "#b45309");
    px(ctx, ox, 2, 32, 6, "#d97706");
    px(ctx, ox, 10, 32, 6, "#ca8a04");
    px(ctx, ox, 18, 32, 6, "#d97706");
    px(ctx, ox, 26, 32, 5, "#ca8a04");
  });

  // 5: INDOOR_FLOOR (lantai kayu ruang diskusi)
  drawTile(TILE_ID.INDOOR_FLOOR, (ox) => {
    px(ctx, ox, 0, 32, 32, "#e2e8f0");
    px(ctx, ox, 0, 32, 1, "#cbd5e1");
    px(ctx, ox, 16, 32, 1, "#cbd5e1");
    px(ctx, ox + 15, 0, 1, 16, "#cbd5e1");
    px(ctx, ox + 31, 16, 1, 16, "#cbd5e1");
  });

  // 6: ZONE_CARPET (karpet meja diskusi privat)
  drawTile(TILE_ID.ZONE_CARPET, (ox) => {
    px(ctx, ox, 0, 32, 32, "#dbeafe");
    px(ctx, ox + 2, 2, 28, 28, "#bfdbfe");
    px(ctx, ox + 6, 6, 20, 20, "#93c5fd");
  });

  // 7: PORTAL_MAT (keset pintu masuk/keluar)
  drawTile(TILE_ID.PORTAL_MAT, (ox) => {
    px(ctx, ox, 0, 32, 32, "#f59e0b");
    px(ctx, ox + 4, 4, 24, 24, "#fef3c7");
    px(ctx, ox + 10, 12, 12, 8, "#d97706");
  });

  // 8: TREE (pohon pixel art)
  drawTile(TILE_ID.TREE, (ox) => {
    px(ctx, ox + 12, 20, 8, 12, "#78350f");
    px(ctx, ox + 4, 6, 24, 18, "#15803d");
    px(ctx, ox + 6, 2, 20, 16, "#16a34a");
    px(ctx, ox + 10, 6, 8, 6, "#4ade80");
  });

  // 9: WALL (dinding indoor)
  drawTile(TILE_ID.WALL, (ox) => {
    px(ctx, ox, 0, 32, 32, "#334155");
    px(ctx, ox, 0, 32, 22, "#475569");
    px(ctx, ox, 22, 32, 4, "#1e293b");
  });

  // 10: FENCE (pagar kayu taman)
  drawTile(TILE_ID.FENCE, (ox) => {
    px(ctx, ox + 4, 8, 6, 20, "#92400e");
    px(ctx, ox + 22, 8, 6, 20, "#92400e");
    px(ctx, ox, 12, 32, 4, "#b45309");
    px(ctx, ox, 20, 32, 4, "#b45309");
  });

  // 11: TABLE (meja kayu)
  drawTile(TILE_ID.TABLE, (ox) => {
    px(ctx, ox + 2, 4, 28, 22, "#92400e");
    px(ctx, ox + 4, 6, 24, 16, "#b45309");
    px(ctx, ox + 4, 24, 4, 6, "#78350f");
    px(ctx, ox + 24, 24, 4, 6, "#78350f");
  });

  // 12: WHITEBOARD (papan tulis ruang diskusi)
  drawTile(TILE_ID.WHITEBOARD, (ox) => {
    px(ctx, ox, 0, 32, 32, "#475569");
    px(ctx, ox + 2, 4, 28, 20, "#f8fafc");
    px(ctx, ox + 6, 10, 16, 2, "#3b82f6");
    px(ctx, ox + 6, 15, 12, 2, "#10b981");
    px(ctx, ox + 2, 24, 28, 3, "#94a3b8");
  });

  // 13: BUILDING_WALL (dinding luar gedung diskusi)
  drawTile(TILE_ID.BUILDING_WALL, (ox) => {
    px(ctx, ox, 0, 32, 32, "#f1f5f9");
    px(ctx, ox, 26, 32, 6, "#94a3b8");
    px(ctx, ox + 8, 6, 16, 14, "#38bdf8");
    px(ctx, ox + 15, 6, 2, 14, "#e2e8f0");
    px(ctx, ox + 8, 12, 16, 2, "#e2e8f0");
  });

  // 14: BUILDING_ROOF (atap gedung diskusi)
  drawTile(TILE_ID.BUILDING_ROOF, (ox) => {
    px(ctx, ox, 0, 32, 32, "#b91c1c");
    px(ctx, ox, 6, 32, 4, "#dc2626");
    px(ctx, ox, 16, 32, 4, "#dc2626");
    px(ctx, ox, 26, 32, 6, "#991b1b");
  });

  // 15: BENCH (bangku taman)
  drawTile(TILE_ID.BENCH, (ox) => {
    px(ctx, ox + 4, 10, 24, 6, "#92400e");
    px(ctx, ox + 2, 18, 28, 6, "#b45309");
    px(ctx, ox + 6, 24, 4, 6, "#451a03");
    px(ctx, ox + 22, 24, 4, 6, "#451a03");
  });

  canvasTex.refresh();

  // Daftarkan frame per tile agar mudah dipakai oleh Image/Tilemap
  for (let i = 0; i < tileCount; i++) {
    canvasTex.add(String(i), 0, i * TILE_SIZE, 0, TILE_SIZE, TILE_SIZE);
  }
}

function generateAvatarSpritesheet(
  scene: Phaser.Scene,
  key: string,
  shirtHex: string,
  hairHex: string,
  accentHex: string,
): void {
  // 4 baris (down, up, left, right) x 3 kolom (idle, step1, step2)
  const frameW = 32;
  const frameH = 32;
  const cols = 3;
  const rows = 4;

  const canvasTex = scene.textures.createCanvas(key, frameW * cols, frameH * rows);
  if (!canvasTex) return;
  const ctx = canvasTex.getContext();
  ctx.imageSmoothingEnabled = false;

  const dirs: Array<"down" | "up" | "left" | "right"> = [
    "down",
    "up",
    "left",
    "right",
  ];

  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < cols; col++) {
      const ox = col * frameW;
      const oy = row * frameH;
      const dir = dirs[row];
      const stepOffset = col === 1 ? -2 : col === 2 ? 2 : 0;

      // Bayangan kaki
      px(ctx, ox + 8, oy + 26, 16, 4, "rgba(15, 23, 42, 0.35)");

      // Kaki (animasi jalan)
      px(ctx, ox + 10, oy + 22 + (col === 1 ? -1 : 0), 4, 6, "#1e293b");
      px(ctx, ox + 18, oy + 22 + (col === 2 ? -1 : 0), 4, 6, "#1e293b");

      // Badan / baju
      px(ctx, ox + 9, oy + 14, 14, 10, shirtHex);
      px(ctx, ox + 13, oy + 15, 6, 4, accentHex);

      // Tangan
      px(ctx, ox + 6, oy + 15 + Math.max(0, stepOffset), 3, 7, "#fcd34d");
      px(ctx, ox + 23, oy + 15 + Math.max(0, -stepOffset), 3, 7, "#fcd34d");

      // Kepala
      px(ctx, ox + 9, oy + 4, 14, 11, "#fde68a");

      // Rambut
      px(ctx, ox + 8, oy + 2, 16, 5, hairHex);
      if (dir === "up") {
        px(ctx, ox + 9, oy + 6, 14, 7, hairHex);
      } else if (dir === "left") {
        px(ctx, ox + 14, oy + 5, 9, 6, hairHex);
        px(ctx, ox + 11, oy + 9, 2, 2, "#0f172a");
      } else if (dir === "right") {
        px(ctx, ox + 9, oy + 5, 9, 6, hairHex);
        px(ctx, ox + 19, oy + 9, 2, 2, "#0f172a");
      } else {
        // down
        px(ctx, ox + 12, oy + 9, 2, 2, "#0f172a");
        px(ctx, ox + 18, oy + 9, 2, 2, "#0f172a");
      }
    }
  }

  canvasTex.refresh();

  let index = 0;
  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < cols; col++) {
      canvasTex.add(
        String(index),
        0,
        col * frameW,
        row * frameH,
        frameW,
        frameH,
      );
      index++;
    }
  }
}

function registerAvatarAnimations(scene: Phaser.Scene, avatarId: AvatarId): void {
  const key = `avatar_${avatarId}`;
  const dirs = ["down", "up", "left", "right"] as const;

  dirs.forEach((dir, rowIdx) => {
    const base = rowIdx * 3;
    const walkKey = `${key}_walk_${dir}`;
    const idleKey = `${key}_idle_${dir}`;

    if (!scene.anims.exists(walkKey)) {
      scene.anims.create({
        key: walkKey,
        frames: [
          { key, frame: String(base + 1) },
          { key, frame: String(base) },
          { key, frame: String(base + 2) },
          { key, frame: String(base) },
        ],
        frameRate: 8,
        repeat: -1,
      });
    }

    if (!scene.anims.exists(idleKey)) {
      scene.anims.create({
        key: idleKey,
        frames: [{ key, frame: String(base) }],
        frameRate: 1,
        repeat: -1,
      });
    }
  });
}
