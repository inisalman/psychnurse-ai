import type { AvatarId, MapId } from "./types.js";

export const TILE_SIZE = 32;
export const PLAYER_SPEED = 155;
export const NETWORK_SEND_INTERVAL_MS = 50;
export const MAX_CHAT_LENGTH = 200;

export const PROXIMITY_CONFIG = {
  maxVolumeRadiusPx: TILE_SIZE * 3, // 96px -> volume 100%
  subscribeRadiusPx: TILE_SIZE * 11, // 352px -> mulai subscribe
  unsubscribeRadiusPx: TILE_SIZE * 14, // 448px -> hysteresis unsubscribe
  tickIntervalMs: 200,
} as const;

export const ROOM_CAPACITY: Record<MapId, number> = {
  park: 50,
  discussion_room: 30,
};

export const AVATAR_PRESETS: Array<{
  id: AvatarId;
  label: string;
  shirtHex: string;
  hairHex: string;
  accentHex: string;
}> = [
  {
    id: "student_blue",
    label: "Mahasiswa (Biru)",
    shirtHex: "#3b82f6",
    hairHex: "#27272a",
    accentHex: "#93c5fd",
  },
  {
    id: "student_green",
    label: "Mahasiswa (Hijau)",
    shirtHex: "#10b981",
    hairHex: "#451a03",
    accentHex: "#6ee7b7",
  },
  {
    id: "student_amber",
    label: "Mahasiswa (Kuning)",
    shirtHex: "#f59e0b",
    hairHex: "#1e1b4b",
    accentHex: "#fde68a",
  },
  {
    id: "lecturer_navy",
    label: "Dosen (Jas Navy)",
    shirtHex: "#1e3a8a",
    hairHex: "#3f3f46",
    accentHex: "#fbbf24",
  },
];

// Indeks tile standar untuk generator pixel-art & map JSON
export const TILE_ID = {
  EMPTY: 0,
  GRASS: 1,
  GRASS_FLOWER: 2,
  PATH: 3,
  GAZEBO_FLOOR: 4,
  INDOOR_FLOOR: 5,
  ZONE_CARPET: 6,
  PORTAL_MAT: 7,
  TREE: 8,
  WALL: 9,
  FENCE: 10,
  TABLE: 11,
  WHITEBOARD: 12,
  BUILDING_WALL: 13,
  BUILDING_ROOF: 14,
  BENCH: 15,
} as const;
