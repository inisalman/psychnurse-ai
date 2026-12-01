import type { AvatarId, MapId, ZoneGuidanceItem } from "./types.js";

export const TILE_SIZE = 32;
export const PLAYER_SPEED = 162;
export const NETWORK_SEND_INTERVAL_MS = 50;
export const MAX_CHAT_LENGTH = 200;

export const PROXIMITY_CONFIG = {
  maxVolumeRadiusPx: TILE_SIZE * 3,
  subscribeRadiusPx: TILE_SIZE * 11,
  unsubscribeRadiusPx: TILE_SIZE * 14,
  tickIntervalMs: 200,
} as const;

export const ROOM_CAPACITY: Record<MapId, number> = {
  ward: 50,
};

export interface AvatarPreset {
  id: AvatarId;
  label: string;
  shortLabel: string;
  portraitUrl: string;
  shirtHex: string;
  shirtShadowHex: string;
  collarHex: string;
  pantsHex: string;
  hairHex: string;
  skinHex: string;
  hijabHex?: string;
  hijabShadowHex?: string;
}

export const AVATAR_PRESETS: AvatarPreset[] = [
  {
    id: "nurse_blue",
    label: "Perawat Pria (Biru Medis)",
    shortLabel: "Pria · Biru",
    portraitUrl: "/assets/portraits/student_male.png",
    shirtHex: "#1E6F9F",
    shirtShadowHex: "#155275",
    collarHex: "#BAE6FD",
    pantsHex: "#1E3A5F",
    hairHex: "#1F2937",
    skinHex: "#F5CFA0",
  },
  {
    id: "nurse_teal",
    label: "Perawat Wanita Hijab (Toska)",
    shortLabel: "Hijab · Toska",
    portraitUrl: "/assets/portraits/student_hijab.png",
    shirtHex: "#0D7377",
    shirtShadowHex: "#095457",
    collarHex: "#CCFBF1",
    pantsHex: "#134E4A",
    hairHex: "#3F2305",
    skinHex: "#EFC392",
    hijabHex: "#095457",
    hijabShadowHex: "#063D40",
  },
  {
    id: "nurse_white",
    label: "Perawat Wanita (Putih-Navy)",
    shortLabel: "Wanita · Putih",
    portraitUrl: "/assets/portraits/student_female.png",
    shirtHex: "#F1F5F9",
    shirtShadowHex: "#CBD5E1",
    collarHex: "#1E3A5F",
    pantsHex: "#1E293B",
    hairHex: "#27272A",
    skinHex: "#F6D4A8",
  },
];

export const WARD_ZONE_GUIDANCE: ZoneGuidanceItem[] = [
  {
    id: "nurse_station",
    title: "Nurse Station & Lobi Briefing",
    areaLabel: "Bangsal Jiwa (Indoor Barat)",
    privacyLabel: "Area Terbuka",
    description:
      "Titik awal masuk bangsal. Cek Papan Kasus untuk memilih fokus diagnosis pasien, membaca rekam medis singkat, dan meninjau batas klinis sebelum menghampiri pasien.",
  },
  {
    id: "ruang_tak",
    title: "Ruang Aktivitas / TAK",
    areaLabel: "Bangsal Jiwa (Indoor Tengah)",
    privacyLabel: "Semi-Privat (4 Meja)",
    description:
      "Area ruang bersama bangsal dengan papan tulis jadwal dan 4 meja aktivitas kelompok. Cocok untuk orientasi aktivitas terjadwal maupun pertemuan awal di dalam ruangan.",
  },
  {
    id: "sudut_konseling",
    title: "Sudut Konseling Tenang",
    areaLabel: "Bangsal Jiwa (Indoor Timur)",
    privacyLabel: "Ruang Privat (2 Bilik)",
    description:
      "Dua bilik wawancara tenang dengan kursi berhadapan. Cocok ditawarkan kepada pasien saat percakapan membutuhkan privasi lebih tinggi.",
  },
  {
    id: "taman_bangsal",
    title: "Taman Terapeutik Bangsal",
    areaLabel: "Taman Bangsal (Outdoor Selatan)",
    privacyLabel: "Terbuka & 2 Gazebo Privat",
    description:
      "Halaman hijau berpagar yang masih menyatu dalam bangsal. Menyediakan bangku teduh dan 2 gazebo privat bagi pasien yang lebih nyaman berbincang di luar ruangan.",
  },
];

// Indeks tile dasar untuk generator pixel art 16-bit Bangsal Jiwa & Taman
export const TILE_ID = {
  EMPTY: 0,
  INDOOR_CERAMIC: 1,
  INDOOR_CERAMIC_ALT: 2,
  TAK_CARPET: 3,
  COUNSELING_WOOD: 4,
  SELASAR_TILE: 5,
  SELASAR_THRESHOLD: 6,
  GRASS_PLAIN: 7,
  GRASS_TEXTURE: 8,
  GRASS_FLOWER: 9,
  GARDEN_PATH: 10,
  GAZEBO_DECK: 11,
  WALL_TOP: 12,
  WALL_FACE: 13,
  WALL_WINDOW_GARDEN: 14,
  WALL_SIDE: 15,
  PARTITION_WALL: 16,
  COURTYARD_WALL: 17,
  HEDGE: 18,
  SOLID_BLOCKER: 19,
} as const;
