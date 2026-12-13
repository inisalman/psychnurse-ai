import Phaser from "phaser";
import {
  AVATAR_PRESETS,
  TILE_ID,
  TILE_SIZE,
  type AvatarId,
  type AvatarPreset,
} from "@playground/shared";

const px = (
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  color: string,
) => {
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
};

interface SpriteAppearance {
  shirtHex: string;
  shirtShadowHex: string;
  collarHex: string;
  pantsHex: string;
  hairHex: string;
  skinHex: string;
  isNurse: boolean;
  hijabHex?: string;
  hijabShadowHex?: string;
}

export const ARDI_APPEARANCE: SpriteAppearance = {
  shirtHex: "#64748B",
  shirtShadowHex: "#475569",
  collarHex: "#E2E8F0",
  pantsHex: "#334155",
  hairHex: "#1E293B",
  skinHex: "#EBC094",
  isNurse: false,
};

export const SARI_APPEARANCE: SpriteAppearance = {
  shirtHex: "#9D7F89",
  shirtShadowHex: "#7B5F69",
  collarHex: "#F5F3F0",
  pantsHex: "#334155",
  hairHex: "#1F2026",
  skinHex: "#E8BC8F",
  isNurse: false,
};

export const PRECEPTOR_APPEARANCE: SpriteAppearance = {
  shirtHex: "#F8FAFC",
  shirtShadowHex: "#CBD5E1",
  collarHex: "#0D7377",
  pantsHex: "#1E3A5F",
  hairHex: "#3B2314",
  skinHex: "#F2C79B",
  isNurse: true,
  hijabHex: "#0D7377",
  hijabShadowHex: "#095457",
};

function presetToAppearance(preset: AvatarPreset): SpriteAppearance {
  return {
    shirtHex: preset.shirtHex,
    shirtShadowHex: preset.shirtShadowHex,
    collarHex: preset.collarHex,
    pantsHex: preset.pantsHex,
    hairHex: preset.hairHex,
    skinHex: preset.skinHex,
    isNurse: true,
    hijabHex: preset.hijabHex,
    hijabShadowHex: preset.hijabShadowHex,
  };
}

function drawCharacterFrame(
  ctx: CanvasRenderingContext2D,
  ox: number,
  oy: number,
  dir: "down" | "up" | "left" | "right",
  col: number,
  a: SpriteAppearance,
): void {
  const bobY = col === 0 ? 0 : -1;
  const leftLegY = col === 1 ? -2 : 0;
  const rightLegY = col === 2 ? -2 : 0;
  const armSwing = col === 1 ? -1 : col === 2 ? 1 : 0;

  // Bayangan kaki lembut
  px(ctx, ox + 8, oy + 27, 16, 3, "rgba(15, 36, 48, 0.22)");
  px(ctx, ox + 10, oy + 26, 12, 1, "rgba(15, 36, 48, 0.16)");

  // Kaki & sepatu bersih
  px(ctx, ox + 10, oy + 22 + leftLegY, 4, 5, a.pantsHex);
  px(ctx, ox + 18, oy + 22 + rightLegY, 4, 5, a.pantsHex);
  px(ctx, ox + 9, oy + 26 + leftLegY, 5, 2, "#0F2430");
  px(ctx, ox + 18, oy + 26 + rightLegY, 5, 2, "#0F2430");

  // Badan / seragam scrubs atau pakaian kasual
  px(ctx, ox + 8, oy + 13 + bobY, 16, 10, a.shirtHex);
  // Bayangan samping & bawah baju
  px(ctx, ox + 8, oy + 21 + bobY, 16, 2, a.shirtShadowHex);
  px(ctx, ox + 8, oy + 14 + bobY, 2, 8, a.shirtShadowHex);
  px(ctx, ox + 22, oy + 14 + bobY, 2, 8, a.shirtShadowHex);

  // Detail kerah / V-neck & lencana ID perawat
  if (dir === "down") {
    px(ctx, ox + 13, oy + 13 + bobY, 6, 3, a.collarHex);
    px(ctx, ox + 15, oy + 16 + bobY, 2, 1, a.collarHex);
    if (a.isNurse) {
      // Saku & lencana ID kecil
      px(ctx, ox + 18, oy + 16 + bobY, 3, 2, "#FFFFFF");
      px(ctx, ox + 19, oy + 16 + bobY, 1, 1, "#0D7377");
      px(ctx, ox + 10, oy + 18 + bobY, 4, 3, a.shirtShadowHex);
    } else {
      // Kancing/garis cardigan kasual pasien
      px(ctx, ox + 15, oy + 16 + bobY, 2, 6, a.collarHex);
    }
  } else if (dir === "left" || dir === "right") {
    const collarX = dir === "left" ? 11 : 17;
    px(ctx, ox + collarX, oy + 13 + bobY, 4, 2, a.collarHex);
  }

  // Lengan & tangan
  px(ctx, ox + 6, oy + 14 + bobY + armSwing, 3, 6, a.shirtHex);
  px(ctx, ox + 6, oy + 19 + bobY + armSwing, 3, 2, a.skinHex);
  px(ctx, ox + 23, oy + 14 + bobY - armSwing, 3, 6, a.shirtHex);
  px(ctx, ox + 23, oy + 19 + bobY - armSwing, 3, 2, a.skinHex);

  // Leher & Kepala
  px(ctx, ox + 14, oy + 12 + bobY, 4, 2, a.hijabHex ?? a.skinHex);
  px(ctx, ox + 9, oy + 4 + bobY, 14, 9, a.skinHex);
  // Bayangan dagu lembut
  px(ctx, ox + 10, oy + 12 + bobY, 12, 1, "rgba(120, 72, 36, 0.2)");

  if (a.hijabHex) {
    const hMain = a.hijabHex;
    const hDark = a.hijabShadowHex ?? a.hijabHex;

    // Bentuk hijab medis rapi menutup kepala, samping wajah, dan leher
    px(ctx, ox + 8, oy + 1 + bobY, 16, 4, hMain);
    px(ctx, ox + 9, oy + 0 + bobY, 14, 2, hMain);
    px(ctx, ox + 11, oy + 1 + bobY, 8, 1, "rgba(255, 255, 255, 0.22)");

    if (dir === "up") {
      px(ctx, ox + 7, oy + 4 + bobY, 18, 11, hMain);
      px(ctx, ox + 8, oy + 13 + bobY, 16, 3, hDark);
    } else if (dir === "left") {
      px(ctx, ox + 13, oy + 4 + bobY, 11, 10, hMain);
      px(ctx, ox + 14, oy + 12 + bobY, 9, 3, hDark);
      px(ctx, ox + 9, oy + 12 + bobY, 6, 3, hMain);
      px(ctx, ox + 11, oy + 8 + bobY, 2, 2, "#0F2430");
    } else if (dir === "right") {
      px(ctx, ox + 8, oy + 4 + bobY, 11, 10, hMain);
      px(ctx, ox + 9, oy + 12 + bobY, 9, 3, hDark);
      px(ctx, ox + 17, oy + 12 + bobY, 6, 3, hMain);
      px(ctx, ox + 19, oy + 8 + bobY, 2, 2, "#0F2430");
    } else {
      // Bingkai hijab tampak depan + drape rapi menutupi leher
      px(ctx, ox + 7, oy + 4 + bobY, 3, 10, hMain);
      px(ctx, ox + 22, oy + 4 + bobY, 3, 10, hMain);
      px(ctx, ox + 8, oy + 12 + bobY, 16, 3, hMain);
      px(ctx, ox + 10, oy + 14 + bobY, 12, 2, hDark);
      // Mata & rona lembut
      px(ctx, ox + 12, oy + 8 + bobY, 2, 2, "#0F2430");
      px(ctx, ox + 18, oy + 8 + bobY, 2, 2, "#0F2430");
      px(ctx, ox + 10, oy + 10 + bobY, 2, 1, "rgba(217, 119, 102, 0.35)");
      px(ctx, ox + 20, oy + 10 + bobY, 2, 1, "rgba(217, 119, 102, 0.35)");
    }
  } else {
    // Rambut (detail 4 arah)
    px(ctx, ox + 8, oy + 2 + bobY, 16, 4, a.hairHex);
    px(ctx, ox + 9, oy + 1 + bobY, 14, 2, a.hairHex);
    // Highlight rambut tipis
    px(ctx, ox + 11, oy + 2 + bobY, 8, 1, "rgba(255, 255, 255, 0.18)");

    if (dir === "up") {
      px(ctx, ox + 8, oy + 5 + bobY, 16, 7, a.hairHex);
    } else if (dir === "left") {
      px(ctx, ox + 14, oy + 5 + bobY, 10, 6, a.hairHex);
      px(ctx, ox + 11, oy + 8 + bobY, 2, 2, "#0F2430");
    } else if (dir === "right") {
      px(ctx, ox + 8, oy + 5 + bobY, 10, 6, a.hairHex);
      px(ctx, ox + 19, oy + 8 + bobY, 2, 2, "#0F2430");
    } else {
      px(ctx, ox + 8, oy + 5 + bobY, 2, 4, a.hairHex);
      px(ctx, ox + 22, oy + 5 + bobY, 2, 4, a.hairHex);
      px(ctx, ox + 12, oy + 8 + bobY, 2, 2, "#0F2430");
      px(ctx, ox + 18, oy + 8 + bobY, 2, 2, "#0F2430");
      // Rona lembut
      px(ctx, ox + 10, oy + 10 + bobY, 2, 1, "rgba(217, 119, 102, 0.35)");
      px(ctx, ox + 20, oy + 10 + bobY, 2, 1, "rgba(217, 119, 102, 0.35)");
    }
  }
}

export function renderAvatarPreviewDataUrl(avatarId: AvatarId): string {
  if (typeof document === "undefined") return "";
  const preset =
    AVATAR_PRESETS.find((item) => item.id === avatarId) ?? AVATAR_PRESETS[0];
  const canvas = document.createElement("canvas");
  canvas.width = 32;
  canvas.height = 32;
  const ctx = canvas.getContext("2d");
  if (!ctx) return "";
  ctx.imageSmoothingEnabled = false;
  drawCharacterFrame(ctx, 0, 0, "down", 0, presetToAppearance(preset));
  return canvas.toDataURL("image/png");
}

export function renderPatientPreviewDataUrl(spriteKey?: string): string {
  if (typeof document === "undefined") return "";
  const canvas = document.createElement("canvas");
  canvas.width = 32;
  canvas.height = 32;
  const ctx = canvas.getContext("2d");
  if (!ctx) return "";
  ctx.imageSmoothingEnabled = false;
  const appearance =
    spriteKey === "npc_sari" ? SARI_APPEARANCE : ARDI_APPEARANCE;
  drawCharacterFrame(ctx, 0, 0, "down", 0, appearance);
  return canvas.toDataURL("image/png");
}

export function renderPreceptorPreviewDataUrl(): string {
  if (typeof document === "undefined") return "";
  const canvas = document.createElement("canvas");
  canvas.width = 32;
  canvas.height = 32;
  const ctx = canvas.getContext("2d");
  if (!ctx) return "";
  ctx.imageSmoothingEnabled = false;
  drawCharacterFrame(ctx, 0, 0, "down", 0, PRECEPTOR_APPEARANCE);
  return canvas.toDataURL("image/png");
}

export function registerPixelArtTextures(scene: Phaser.Scene): void {
  if (!scene.textures.exists("tileset_ward")) {
    generateWardTileset(scene);
  }

  generateMultiTileProps(scene);

  for (const preset of AVATAR_PRESETS) {
    const key = `avatar_${preset.id}`;
    if (!scene.textures.exists(key)) {
      generateCharacterSpritesheet(scene, key, presetToAppearance(preset));
      registerCharacterAnimations(scene, key);
    }
  }

  if (!scene.textures.exists("npc_ardi")) {
    generateCharacterSpritesheet(scene, "npc_ardi", ARDI_APPEARANCE);
    registerCharacterAnimations(scene, "npc_ardi");
  }

  if (!scene.textures.exists("npc_sari")) {
    generateCharacterSpritesheet(scene, "npc_sari", SARI_APPEARANCE);
    registerCharacterAnimations(scene, "npc_sari");
  }

  if (!scene.textures.exists("npc_preceptor")) {
    generateCharacterSpritesheet(scene, "npc_preceptor", PRECEPTOR_APPEARANCE);
    registerCharacterAnimations(scene, "npc_preceptor");
  }
}

function generateWardTileset(scene: Phaser.Scene): void {
  const tileCount = 20;
  const canvasTex = scene.textures.createCanvas(
    "tileset_ward",
    TILE_SIZE * tileCount,
    TILE_SIZE,
  );
  if (!canvasTex) return;
  const ctx = canvasTex.getContext();
  ctx.imageSmoothingEnabled = false;

  const drawTile = (id: number, fn: (ox: number) => void) => {
    fn(id * TILE_SIZE);
  };

  // 1: INDOOR_CERAMIC (keramik RS modern biru-abu bersih)
  drawTile(TILE_ID.INDOOR_CERAMIC, (ox) => {
    px(ctx, ox, 0, 32, 32, "#EBF2F6");
    px(ctx, ox, 0, 32, 1, "#D6E2EB");
    px(ctx, ox, 0, 1, 32, "#D6E2EB");
    px(ctx, ox + 1, 1, 30, 1, "#F6FAFC");
    px(ctx, ox + 2, 2, 3, 2, "#F8FBFD");
  });

  // 2: INDOOR_CERAMIC_ALT (variasi lembut agar lantai luas tidak datar)
  drawTile(TILE_ID.INDOOR_CERAMIC_ALT, (ox) => {
    px(ctx, ox, 0, 32, 32, "#E5EEF3");
    px(ctx, ox, 0, 32, 1, "#D3E0E9");
    px(ctx, ox, 0, 1, 32, "#D3E0E9");
    px(ctx, ox + 1, 1, 30, 1, "#F1F7FA");
  });

  // 3: TAK_CARPET (karpet toska klinis lembut, tanpa kotak kasar)
  drawTile(TILE_ID.TAK_CARPET, (ox) => {
    px(ctx, ox, 0, 32, 32, "#E2F2F1");
    for (let y = 2; y < 32; y += 6) {
      for (let x = 2; x < 32; x += 6) {
        px(ctx, ox + x, y, 2, 1, "#D0E8E7");
      }
    }
    px(ctx, ox + 4, 14, 2, 1, "#F0FAFA");
    px(ctx, ox + 22, 26, 2, 1, "#F0FAFA");
  });

  // 4: COUNSELING_WOOD (vinil kayu terang hangat untuk Sudut Konseling)
  drawTile(TILE_ID.COUNSELING_WOOD, (ox) => {
    px(ctx, ox, 0, 32, 32, "#F2EAE0");
    px(ctx, ox, 0, 32, 8, "#F5EFE6");
    px(ctx, ox, 8, 32, 1, "#DDD0BE");
    px(ctx, ox, 16, 32, 8, "#F5EFE6");
    px(ctx, ox, 16, 32, 1, "#DDD0BE");
    px(ctx, ox, 24, 32, 1, "#DDD0BE");
    px(ctx, ox + 14, 0, 1, 8, "#E3D7C7");
    px(ctx, ox + 26, 8, 1, 8, "#E3D7C7");
    px(ctx, ox + 8, 16, 1, 8, "#E3D7C7");
    px(ctx, ox + 22, 24, 1, 8, "#E3D7C7");
  });

  // 5: SELASAR_TILE (ubin teras transisi indoor-outdoor)
  drawTile(TILE_ID.SELASAR_TILE, (ox) => {
    px(ctx, ox, 0, 32, 32, "#DCE5EC");
    px(ctx, ox + 1, 1, 14, 14, "#E6EEF3");
    px(ctx, ox + 17, 1, 14, 14, "#E2EBF0");
    px(ctx, ox + 1, 17, 14, 14, "#E2EBF0");
    px(ctx, ox + 17, 17, 14, 14, "#E6EEF3");
    px(ctx, ox, 0, 32, 1, "#C5D2DC");
    px(ctx, ox, 16, 32, 1, "#C5D2DC");
    px(ctx, ox + 16, 0, 1, 32, "#C5D2DC");
  });

  // 6: SELASAR_THRESHOLD (ambang pintu kaca terbuka menuju taman)
  drawTile(TILE_ID.SELASAR_THRESHOLD, (ox) => {
    px(ctx, ox, 0, 32, 32, "#DCE5EC");
    px(ctx, ox, 0, 32, 4, "#94A8B8");
    px(ctx, ox, 4, 32, 2, "#F8FAFC");
    px(ctx, ox, 13, 32, 6, "#C7D5DF");
    px(ctx, ox, 15, 32, 2, "#8EA2B2");
    px(ctx, ox, 28, 32, 4, "#C5D2DC");
  });

  // 7: GRASS_PLAIN (rumput hijau segar terapeutik)
  drawTile(TILE_ID.GRASS_PLAIN, (ox) => {
    px(ctx, ox, 0, 32, 32, "#63BE6A");
    px(ctx, ox + 5, 7, 2, 2, "#54AE5B");
    px(ctx, ox + 21, 18, 2, 2, "#54AE5B");
    px(ctx, ox + 12, 25, 2, 1, "#79D17F");
    px(ctx, ox + 26, 6, 2, 1, "#79D17F");
  });

  // 8: GRASS_TEXTURE (helai rumput bertekstur)
  drawTile(TILE_ID.GRASS_TEXTURE, (ox) => {
    px(ctx, ox, 0, 32, 32, "#63BE6A");
    px(ctx, ox + 6, 10, 2, 4, "#4CA653");
    px(ctx, ox + 8, 12, 2, 2, "#7AD280");
    px(ctx, ox + 20, 6, 2, 4, "#4CA653");
    px(ctx, ox + 22, 8, 2, 2, "#7AD280");
    px(ctx, ox + 15, 22, 2, 4, "#4CA653");
    px(ctx, ox + 17, 24, 2, 2, "#7AD280");
  });

  // 9: GRASS_FLOWER (bunga taman kecil putih & kuning lembut)
  drawTile(TILE_ID.GRASS_FLOWER, (ox) => {
    px(ctx, ox, 0, 32, 32, "#63BE6A");
    px(ctx, ox + 6, 11, 2, 3, "#43994B");
    px(ctx, ox + 5, 9, 4, 3, "#FFFDF5");
    px(ctx, ox + 6, 10, 2, 1, "#F59E0B");

    px(ctx, ox + 22, 21, 2, 3, "#43994B");
    px(ctx, ox + 21, 19, 4, 3, "#FEF08A");
    px(ctx, ox + 22, 20, 2, 1, "#D97706");

    px(ctx, ox + 16, 7, 2, 2, "#FFFFFF");
  });

  // 10: GARDEN_PATH (jalan setapak batu taman rapi)
  drawTile(TILE_ID.GARDEN_PATH, (ox) => {
    px(ctx, ox, 0, 32, 32, "#C6D0D8");
    px(ctx, ox + 1, 1, 14, 13, "#E1E7EC");
    px(ctx, ox + 17, 1, 14, 13, "#D9E1E7");
    px(ctx, ox + 1, 16, 9, 14, "#D9E1E7");
    px(ctx, ox + 12, 16, 19, 14, "#E4EAEE");
    px(ctx, ox + 2, 2, 12, 1, "#F0F4F7");
    px(ctx, ox + 13, 17, 16, 1, "#F0F4F7");
  });

  // 11: GAZEBO_DECK (dek kayu hangat gazebo)
  drawTile(TILE_ID.GAZEBO_DECK, (ox) => {
    px(ctx, ox, 0, 32, 32, "#B77F4B");
    px(ctx, ox, 0, 32, 7, "#C8915C");
    px(ctx, ox, 7, 32, 1, "#8F5A2E");
    px(ctx, ox, 8, 32, 7, "#BE8652");
    px(ctx, ox, 15, 32, 1, "#8F5A2E");
    px(ctx, ox, 16, 32, 7, "#C8915C");
    px(ctx, ox, 23, 32, 1, "#8F5A2E");
    px(ctx, ox, 24, 32, 7, "#BE8652");
    px(ctx, ox, 31, 32, 1, "#8F5A2E");
    // Detail serat & paku halus
    px(ctx, ox + 4, 3, 2, 1, "#8F5A2E");
    px(ctx, ox + 26, 19, 2, 1, "#8F5A2E");
  });

  // 12: WALL_TOP (topi dinding atas RS 2.5D)
  drawTile(TILE_ID.WALL_TOP, (ox) => {
    px(ctx, ox, 0, 32, 32, "#CFDCE5");
    px(ctx, ox, 0, 32, 4, "#9FB2C1");
    px(ctx, ox, 4, 32, 22, "#E4EDF3");
    px(ctx, ox, 26, 32, 4, "#BACAD6");
    px(ctx, ox, 30, 32, 2, "#8EA3B3");
  });

  // 13: WALL_FACE (dinding tampak depan RS modern putih + strip toska + baseboard)
  drawTile(TILE_ID.WALL_FACE, (ox) => {
    px(ctx, ox, 0, 32, 32, "#F8FAFC");
    px(ctx, ox, 0, 32, 3, "#DCE6EE");
    // Strip aksen medis toska tipis khas RS modern
    px(ctx, ox, 18, 32, 3, "#0D7377");
    px(ctx, ox, 18, 32, 1, "#3B9B9E");
    // Baseboard bawah & bayangan lantai
    px(ctx, ox, 25, 32, 5, "#CBD8E2");
    px(ctx, ox, 25, 32, 1, "#A8BAC8");
    px(ctx, ox, 30, 32, 2, "#94A8B8");
  });

  // 14: WALL_WINDOW_GARDEN (dinding selatan + jendela kaca lebar menghadap taman)
  drawTile(TILE_ID.WALL_WINDOW_GARDEN, (ox) => {
    px(ctx, ox, 0, 32, 32, "#F8FAFC");
    px(ctx, ox, 0, 32, 4, "#CFDCE5");
    // Kusen & kaca besar
    px(ctx, ox + 1, 5, 30, 18, "#8EA3B3");
    px(ctx, ox + 3, 7, 26, 14, "#BEE7F8");
    // Kilau kaca diagonal
    px(ctx, ox + 5, 8, 6, 3, "#E8F7FE");
    px(ctx, ox + 18, 12, 8, 4, "#D7F1FC");
    // Mullion jendela tengah
    px(ctx, ox + 15, 7, 2, 14, "#F8FAFC");
    // Ambang bawah jendela
    px(ctx, ox, 23, 32, 3, "#CBD8E2");
    px(ctx, ox, 26, 32, 4, "#E2EBF1");
    px(ctx, ox, 30, 32, 2, "#94A8B8");
  });

  // 15: WALL_SIDE (dinding samping vertikal bangsal)
  drawTile(TILE_ID.WALL_SIDE, (ox) => {
    px(ctx, ox, 0, 32, 32, "#CFDCE5");
    px(ctx, ox + 4, 0, 24, 32, "#E4EDF3");
    px(ctx, ox + 4, 0, 2, 32, "#F8FAFC");
    px(ctx, ox + 26, 0, 2, 32, "#9FB2C1");
  });

  // 16: PARTITION_WALL (partisi ruangan bangsal modern dengan kaca buram tipis)
  drawTile(TILE_ID.PARTITION_WALL, (ox) => {
    px(ctx, ox, 0, 32, 32, "#E4EDF3");
    px(ctx, ox + 6, 0, 20, 32, "#F8FAFC");
    px(ctx, ox + 10, 0, 12, 32, "#D2EDED");
    px(ctx, ox + 6, 0, 2, 32, "#94A8B8");
    px(ctx, ox + 24, 0, 2, 32, "#94A8B8");
    px(ctx, ox + 6, 28, 20, 4, "#CBD8E2");
  });

  // 17: COURTYARD_WALL (tembok pagar pengaman Taman Bangsal RSJ yang bersih)
  drawTile(TILE_ID.COURTYARD_WALL, (ox) => {
    px(ctx, ox, 0, 32, 32, "#E9EFF4");
    px(ctx, ox, 0, 32, 6, "#B9C7D2");
    px(ctx, ox, 6, 32, 2, "#F8FAFC");
    px(ctx, ox, 24, 32, 5, "#CBD6DF");
    px(ctx, ox, 29, 32, 3, "#6F8291");
    px(ctx, ox + 15, 8, 2, 16, "#D5E0E8");
  });

  // 18: HEDGE (semak taman terpangkas rapi)
  drawTile(TILE_ID.HEDGE, (ox) => {
    px(ctx, ox, 0, 32, 32, "#63BE6A");
    px(ctx, ox + 1, 24, 30, 6, "rgba(15, 36, 48, 0.2)");
    px(ctx, ox + 1, 5, 30, 21, "#2A7442");
    px(ctx, ox + 2, 4, 28, 17, "#389154");
    px(ctx, ox + 4, 5, 10, 7, "#52B06B");
    px(ctx, ox + 17, 6, 10, 6, "#52B06B");
    px(ctx, ox + 8, 14, 14, 5, "#46A05E");
    px(ctx, ox + 7, 8, 3, 2, "#FFFDF5");
    px(ctx, ox + 22, 12, 3, 2, "#FEF08A");
  });

  canvasTex.refresh();
  for (let i = 0; i < tileCount; i++) {
    canvasTex.add(String(i), 0, i * TILE_SIZE, 0, TILE_SIZE, TILE_SIZE);
  }
}

function generateMultiTileProps(scene: Phaser.Scene): void {
  // 1. Papan Kasus Bangsal (4x1 tiles = 128x32)
  if (!scene.textures.exists("prop_case_board")) {
    const tex = scene.textures.createCanvas("prop_case_board", 128, 32);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      // Bingkai aluminium
      px(ctx, 4, 2, 120, 26, "#64748B");
      px(ctx, 6, 4, 116, 22, "#FFFFFF");
      // Header toska Nurse Station
      px(ctx, 6, 4, 116, 5, "#0D7377");
      px(ctx, 10, 6, 36, 1, "#E6F4F4");
      // Kartu kasus pasien tertempel rapi
      px(ctx, 10, 11, 28, 12, "#E6F4F4");
      px(ctx, 12, 13, 18, 2, "#0D7377");
      px(ctx, 12, 17, 22, 1, "#415A6B");
      px(ctx, 12, 20, 16, 1, "#415A6B");
      // Pin penanda amber (kasus aktif Ardi)
      px(ctx, 33, 12, 3, 3, "#B45309");

      px(ctx, 44, 11, 28, 12, "#F4F8FA");
      px(ctx, 46, 13, 20, 2, "#94A3B8");
      px(ctx, 46, 17, 16, 1, "#CBD5E1");

      px(ctx, 78, 11, 38, 12, "#FEF3C7");
      px(ctx, 80, 13, 24, 2, "#92400E");
      px(ctx, 80, 17, 30, 1, "#B45309");
      px(ctx, 80, 20, 20, 1, "#B45309");
      tex.refresh();
    }
  }

  // 2. Konter Nurse Station L-shape (6x3 tiles = 192x96)
  if (!scene.textures.exists("prop_nurse_counter")) {
    const tex = scene.textures.createCanvas("prop_nurse_counter", 192, 96);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      // Bayangan lantai
      px(ctx, 4, 30, 184, 6, "rgba(15, 36, 48, 0.16)");
      px(ctx, 160, 32, 30, 62, "rgba(15, 36, 48, 0.16)");

      // Bagian horizontal utama (row 0 = y 0..32)
      px(ctx, 4, 4, 184, 26, "#CBD8E2");
      px(ctx, 4, 4, 184, 14, "#FFFFFF");
      px(ctx, 4, 16, 184, 3, "#C58C56"); // trim kayu hangat
      px(ctx, 4, 19, 184, 11, "#0D7377"); // panel depan toska klinis
      px(ctx, 4, 28, 184, 2, "#084C4F");

      // Bagian L kanan (cols 5, rows 1..2 = x 160..192, y 20..92)
      px(ctx, 162, 16, 26, 76, "#FFFFFF");
      px(ctx, 160, 16, 3, 76, "#C58C56");
      px(ctx, 186, 16, 3, 76, "#94A8B8");
      px(ctx, 162, 82, 26, 10, "#0D7377");
      px(ctx, 162, 90, 26, 2, "#084C4F");

      // Monitor komputer klinik di konter
      px(ctx, 28, 2, 22, 12, "#1E293B");
      px(ctx, 30, 4, 18, 8, "#E0F2FE");
      px(ctx, 32, 6, 10, 2, "#0D7377");
      px(ctx, 32, 9, 14, 1, "#64748B");
      px(ctx, 36, 14, 6, 2, "#475569");

      // Map rekam medis & clipboard di meja
      px(ctx, 72, 6, 16, 10, "#FEF3C7");
      px(ctx, 75, 5, 10, 2, "#92400E");
      px(ctx, 74, 9, 12, 1, "#64748B");
      px(ctx, 74, 12, 9, 1, "#64748B");

      px(ctx, 96, 7, 14, 9, "#E6F4F4");
      px(ctx, 98, 9, 10, 2, "#0D7377");

      // Telepon bangsal & tumpukan berkas di sisi kanan
      px(ctx, 134, 6, 14, 9, "#334155");
      px(ctx, 136, 8, 6, 5, "#64748B");
      px(ctx, 168, 42, 14, 18, "#F4F8FA");
      px(ctx, 170, 45, 10, 2, "#0D7377");
      px(ctx, 170, 50, 8, 2, "#B45309");
      tex.refresh();
    }
  }

  // 3. Papan Tulis Panjang Menyatu di Ruang TAK (8x1 tiles = 256x32)
  if (!scene.textures.exists("prop_whiteboard")) {
    const tex = scene.textures.createCanvas("prop_whiteboard", 256, 32);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      px(ctx, 4, 3, 248, 24, "#94A3B8");
      px(ctx, 6, 5, 244, 19, "#FFFFFF");
      // Judul jadwal TAK & garis rapi
      px(ctx, 14, 8, 56, 2, "#0D7377");
      px(ctx, 14, 13, 44, 1, "#64748B");
      px(ctx, 14, 17, 52, 1, "#64748B");
      px(ctx, 88, 7, 1, 15, "#CBD5E1");
      px(ctx, 98, 8, 68, 2, "#1E6F9F");
      px(ctx, 98, 13, 60, 1, "#64748B");
      px(ctx, 98, 17, 46, 1, "#64748B");
      px(ctx, 182, 7, 1, 15, "#CBD5E1");
      px(ctx, 192, 9, 44, 10, "#E6F4F4");
      px(ctx, 196, 12, 34, 2, "#0D7377");
      // Tray spidol & penghapus
      px(ctx, 20, 24, 216, 3, "#CBD5E1");
      px(ctx, 40, 23, 12, 2, "#0D7377");
      px(ctx, 56, 23, 12, 2, "#B45309");
      px(ctx, 74, 22, 14, 3, "#334155");
      tex.refresh();
    }
  }

  // 4. Meja Aktivitas TAK Utuh + 6 Kursi Sekeliling (4x4 tiles = 128x128)
  if (!scene.textures.exists("prop_tak_table")) {
    const tex = scene.textures.createCanvas("prop_tak_table", 128, 128);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;

      const drawChair = (cx: number, cy: number) => {
        px(ctx, cx + 2, cy + 16, 16, 4, "rgba(15, 36, 48, 0.16)");
        px(ctx, cx, cy + 2, 20, 15, "#476070");
        px(ctx, cx + 2, cy + 4, 16, 11, "#648294");
        px(ctx, cx + 3, cy + 5, 14, 4, "#85A2B4");
      };

      // 2 kursi utara, 2 kursi selatan, 1 barat, 1 timur
      drawChair(36, 10);
      drawChair(72, 10);
      drawChair(36, 98);
      drawChair(72, 98);
      drawChair(8, 54);
      drawChair(100, 54);

      // Bayangan besar meja tengah
      px(ctx, 32, 94, 66, 8, "rgba(15, 36, 48, 0.18)");
      // Kaki meja
      px(ctx, 34, 86, 6, 12, "#6E4526");
      px(ctx, 88, 86, 6, 12, "#6E4526");
      // Daun meja kayu hangat menyatu (x 30..98, y 32..90)
      px(ctx, 30, 32, 68, 58, "#8F5A2E");
      px(ctx, 32, 34, 64, 52, "#C48B54");
      px(ctx, 34, 36, 60, 46, "#D29B65");
      // Serat kayu halus
      px(ctx, 36, 46, 56, 1, "#BD854F");
      px(ctx, 36, 60, 56, 1, "#BD854F");
      px(ctx, 36, 74, 56, 1, "#BD854F");
      // Detail catatan & gelas air di atas meja
      px(ctx, 42, 42, 12, 14, "#FFFFFF");
      px(ctx, 44, 45, 8, 1, "#0D7377");
      px(ctx, 44, 48, 6, 1, "#94A3B8");
      px(ctx, 76, 66, 7, 7, "#E0F2FE");
      px(ctx, 77, 67, 5, 5, "#7DD3FC");
      tex.refresh();
    }
  }

  // 5. Set Sudut Konseling Tenang: Karpet + 2 Armchair Berhadapan + Meja Kecil (5x3 tiles = 160x96)
  if (!scene.textures.exists("prop_counseling_set")) {
    const tex = scene.textures.createCanvas("prop_counseling_set", 160, 96);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      // Karpet tenun hangat lembut
      px(ctx, 10, 12, 140, 72, "#E4D8C7");
      px(ctx, 14, 16, 132, 64, "#EFE7DA");

      // Armchair Kiri (menghadap kanan)
      px(ctx, 18, 68, 34, 8, "rgba(15, 36, 48, 0.16)");
      px(ctx, 18, 22, 32, 48, "#0A5B5E");
      px(ctx, 20, 24, 10, 44, "#0D7377"); // sandaran punggung kiri
      px(ctx, 30, 30, 18, 32, "#2A9093"); // dudukan empuk
      px(ctx, 20, 22, 28, 7, "#0E6468"); // sandaran tangan atas
      px(ctx, 20, 63, 28, 7, "#0E6468"); // sandaran tangan bawah

      // Armchair Kanan (menghadap kiri)
      px(ctx, 108, 68, 34, 8, "rgba(15, 36, 48, 0.16)");
      px(ctx, 110, 22, 32, 48, "#0A5B5E");
      px(ctx, 130, 24, 10, 44, "#0D7377"); // sandaran punggung kanan
      px(ctx, 112, 30, 18, 32, "#2A9093"); // dudukan empuk
      px(ctx, 112, 22, 28, 7, "#0E6468");
      px(ctx, 112, 63, 28, 7, "#0E6468");

      // Meja Kopi Tengah + Kotak Tisu & Mug
      px(ctx, 66, 62, 28, 6, "rgba(15, 36, 48, 0.18)");
      px(ctx, 64, 30, 32, 34, "#8F5A2E");
      px(ctx, 66, 32, 28, 28, "#C8915C");
      px(ctx, 72, 38, 12, 8, "#FFFFFF"); // kotak tisu konseling
      px(ctx, 76, 36, 4, 3, "#F1F5F9");
      px(ctx, 76, 51, 6, 6, "#E6F4F4"); // mug air
      tex.refresh();
    }
  }

  // 6. Atap Gazebo Taman (7x6 tiles = 224x192, foreground semi-transparan saat dimasuki)
  if (!scene.textures.exists("prop_gazebo_roof")) {
    const tex = scene.textures.createCanvas("prop_gazebo_roof", 224, 192);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      // Tiang sudut kayu kokoh (terlihat di tepi)
      const posts = [
        [6, 6],
        [208, 6],
        [6, 176],
        [208, 176],
      ];
      for (const [x, y] of posts) {
        px(ctx, x, y, 10, 10, "#6E4526");
        px(ctx, x + 2, y + 2, 6, 6, "#9C6538");
      }
      // Atap sirap kayu hangat berlapis dengan bukaan cahaya tengah lembut
      px(ctx, 6, 8, 212, 176, "rgba(15, 36, 48, 0.12)");
      px(ctx, 10, 10, 204, 168, "#7D4827");
      px(ctx, 14, 14, 196, 160, "#9A5B34");
      for (let y = 22; y < 170; y += 12) {
        px(ctx, 14, y, 196, 2, "#804B2A");
      }
      // Ring atap atas yang lebih terang (efek piramida 2.5D)
      px(ctx, 36, 32, 152, 124, "#AE6A40");
      px(ctx, 64, 54, 96, 80, "#BE784C");
      // Balok bubungan diagonal/silang halus
      px(ctx, 109, 14, 6, 160, "#6E4526");
      px(ctx, 14, 91, 196, 6, "#6E4526");
      px(ctx, 104, 86, 16, 16, "#7D4827");
      px(ctx, 107, 89, 10, 10, "#D49668");
      tex.refresh();
    }
  }

  // 7. Kolam Refleksi Taman (3x3 tiles = 96x96)
  if (!scene.textures.exists("prop_fountain")) {
    const tex = scene.textures.createCanvas("prop_fountain", 96, 96);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      px(ctx, 8, 12, 80, 80, "rgba(15, 36, 48, 0.16)");
      // Dinding batu kolam
      px(ctx, 10, 10, 76, 76, "#94A8B8");
      px(ctx, 12, 12, 72, 72, "#E4ECF2");
      px(ctx, 18, 18, 60, 60, "#8EA3B3");
      // Air tenang biru-toska
      px(ctx, 20, 20, 56, 56, "#38BDF8");
      px(ctx, 24, 24, 48, 48, "#7DD3FC");
      // Riak air & pancuran tengah
      px(ctx, 30, 32, 10, 2, "#E0F2FE");
      px(ctx, 56, 62, 12, 2, "#E0F2FE");
      px(ctx, 38, 38, 20, 20, "#CBD8E2");
      px(ctx, 40, 40, 16, 16, "#F8FAFC");
      px(ctx, 44, 44, 8, 8, "#0D7377");
      px(ctx, 46, 46, 4, 4, "#E0F2FE");
      tex.refresh();
    }
  }

  // 8. Bangku Taman Kayu (2x1 tiles = 64x32)
  if (!scene.textures.exists("prop_bench")) {
    const tex = scene.textures.createCanvas("prop_bench", 64, 32);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      px(ctx, 4, 24, 56, 6, "rgba(15, 36, 48, 0.22)");
      // Kaki besi
      px(ctx, 8, 18, 4, 10, "#334155");
      px(ctx, 52, 18, 4, 10, "#334155");
      // Sandaran kayu
      px(ctx, 4, 6, 56, 5, "#9C6538");
      px(ctx, 4, 7, 56, 2, "#C48B54");
      px(ctx, 4, 12, 56, 4, "#9C6538");
      // Dudukan kayu
      px(ctx, 3, 17, 58, 6, "#B87E49");
      px(ctx, 3, 17, 58, 2, "#D49B65");
      // Sandaran tangan besi
      px(ctx, 4, 13, 3, 9, "#334155");
      px(ctx, 57, 13, 3, 9, "#334155");
      tex.refresh();
    }
  }

  // 9. Kursi Tunggu Klinik (1x3 tiles = 32x96)
  if (!scene.textures.exists("prop_waiting_bench")) {
    const tex = scene.textures.createCanvas("prop_waiting_bench", 32, 96);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      px(ctx, 6, 6, 22, 86, "rgba(15, 36, 48, 0.14)");
      px(ctx, 6, 6, 4, 84, "#94A3B8");
      for (let i = 0; i < 3; i++) {
        const y = 8 + i * 28;
        px(ctx, 8, y, 18, 24, "#0D7377");
        px(ctx, 12, y + 3, 13, 18, "#2A9093");
        px(ctx, 8, y, 5, 24, "#084C4F");
      }
      tex.refresh();
    }
  }

  // 10. Pohon Rindang 16-bit (2x2 tiles = 64x64)
  if (!scene.textures.exists("prop_tree")) {
    const tex = scene.textures.createCanvas("prop_tree", 64, 64);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      // Bayangan tajuk lembut di rumput
      px(ctx, 10, 50, 44, 10, "rgba(15, 36, 48, 0.22)");
      px(ctx, 16, 48, 32, 13, "rgba(15, 36, 48, 0.16)");
      // Batang pohon bertekstur
      px(ctx, 26, 38, 12, 20, "#6E4526");
      px(ctx, 28, 38, 5, 19, "#8C5A32");
      px(ctx, 24, 54, 16, 4, "#5A361C");
      // Tajuk daun berlapis (4 tingkat warna)
      px(ctx, 10, 14, 44, 30, "#1F5F35");
      px(ctx, 6, 20, 52, 20, "#1F5F35");
      px(ctx, 12, 8, 40, 32, "#2E7D46");
      px(ctx, 8, 16, 48, 20, "#2E7D46");
      px(ctx, 16, 6, 32, 24, "#45A05A");
      px(ctx, 12, 14, 24, 14, "#45A05A");
      // Highlight sinar matahari atas kiri
      px(ctx, 18, 8, 16, 10, "#6EC978");
      px(ctx, 22, 12, 10, 5, "#8DE095");
      px(ctx, 36, 14, 10, 7, "#6EC978");
      tex.refresh();
    }
  }

  // 11. Tanaman Pot Indoor / Selasar (1x1 tile = 32x32)
  if (!scene.textures.exists("prop_potted_plant")) {
    const tex = scene.textures.createCanvas("prop_potted_plant", 32, 32);
    if (tex) {
      const ctx = tex.getContext();
      ctx.imageSmoothingEnabled = false;
      px(ctx, 8, 25, 16, 4, "rgba(15, 36, 48, 0.18)");
      // Pot putih-keramik modern
      px(ctx, 9, 17, 14, 10, "#CBD8E2");
      px(ctx, 10, 18, 12, 8, "#F8FAFC");
      px(ctx, 8, 16, 16, 3, "#94A8B8");
      px(ctx, 9, 16, 14, 2, "#FFFFFF");
      // Daun hijau rimbun
      px(ctx, 12, 8, 8, 10, "#2E7D46");
      px(ctx, 6, 10, 8, 6, "#3D9657");
      px(ctx, 18, 9, 8, 7, "#3D9657");
      px(ctx, 10, 5, 12, 6, "#5BB86B");
      px(ctx, 13, 6, 5, 3, "#86DF91");
      tex.refresh();
    }
  }
}

function generateCharacterSpritesheet(
  scene: Phaser.Scene,
  key: string,
  appearance: SpriteAppearance,
): void {
  const frameW = 32;
  const frameH = 32;
  const cols = 3;
  const rows = 4;

  const canvasTex = scene.textures.createCanvas(
    key,
    frameW * cols,
    frameH * rows,
  );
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
      drawCharacterFrame(
        ctx,
        col * frameW,
        row * frameH,
        dirs[row],
        col,
        appearance,
      );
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

function registerCharacterAnimations(scene: Phaser.Scene, key: string): void {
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
