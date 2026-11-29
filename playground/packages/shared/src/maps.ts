import { TILE_ID } from "./constants.js";
import type { MapDefinition, MapId } from "./types.js";

function createGrid(width: number, height: number, fill: number): number[][] {
  return Array.from({ length: height }, () => Array(width).fill(fill));
}

function fillRect(
  grid: number[][],
  x: number,
  y: number,
  w: number,
  h: number,
  value: number,
): void {
  for (let row = y; row < y + h; row++) {
    for (let col = x; col < x + w; col++) {
      if (grid[row] && col >= 0 && col < grid[row].length) {
        grid[row][col] = value;
      }
    }
  }
}

function buildParkMap(): MapDefinition {
  const width = 30;
  const height = 22;
  const ground = createGrid(width, height, TILE_ID.GRASS);
  const collision = createGrid(width, height, TILE_ID.EMPTY);

  // Perimeter trees & fences
  for (let x = 0; x < width; x++) {
    collision[0][x] = TILE_ID.TREE;
    collision[height - 1][x] = TILE_ID.FENCE;
  }
  for (let y = 1; y < height - 1; y++) {
    collision[y][0] = TILE_ID.TREE;
    collision[y][width - 1] = TILE_ID.TREE;
  }

  // Bunga acak deterministik
  const flowers: Array<[number, number]> = [
    [3, 4], [5, 7], [8, 15], [11, 18], [20, 16], [25, 13], [24, 5], [17, 17],
  ];
  for (const [fx, fy] of flowers) {
    ground[fy][fx] = TILE_ID.GRASS_FLOWER;
  }

  // Jalan setapak utama berbentuk palang + akses ke gedung diskusi & gazebo
  fillRect(ground, 13, 6, 4, 14, TILE_ID.PATH);
  fillRect(ground, 4, 11, 22, 3, TILE_ID.PATH);

  // Gedung Ruang Diskusi di utara tengah
  fillRect(collision, 11, 2, 8, 2, TILE_ID.BUILDING_ROOF);
  fillRect(collision, 11, 4, 8, 2, TILE_ID.BUILDING_WALL);
  // Bukaan pintu di tengah gedung (kolom 14-15, baris 5)
  collision[5][14] = TILE_ID.EMPTY;
  collision[5][15] = TILE_ID.EMPTY;
  ground[5][14] = TILE_ID.PORTAL_MAT;
  ground[5][15] = TILE_ID.PORTAL_MAT;

  // Gazebo 1 (Kiri Bawah - Private Audio Zone)
  fillRect(ground, 3, 15, 6, 4, TILE_ID.GAZEBO_FLOOR);
  collision[16][5] = TILE_ID.TABLE;
  collision[16][6] = TILE_ID.TABLE;

  // Gazebo 2 (Kanan Bawah - Private Audio Zone)
  fillRect(ground, 21, 15, 6, 4, TILE_ID.GAZEBO_FLOOR);
  collision[16][23] = TILE_ID.TABLE;
  collision[16][24] = TILE_ID.TABLE;

  // Dekorasi pohon di taman
  const trees: Array<[number, number]> = [
    [3, 3], [4, 3], [7, 4], [22, 3], [25, 4], [26, 7], [4, 8], [23, 8],
  ];
  for (const [tx, ty] of trees) {
    collision[ty][tx] = TILE_ID.TREE;
  }

  // Bangku santai di pinggir jalan
  collision[10][9] = TILE_ID.BENCH;
  collision[10][19] = TILE_ID.BENCH;

  return {
    id: "park",
    title: "Taman Kampus",
    subtitle: "Area Publik • Masuk Gazebo untuk latihan privat",
    width,
    height,
    ground,
    collision,
    spawns: [
      { name: "default", tileX: 14, tileY: 12 },
      { name: "from_discussion_room", tileX: 14, tileY: 7 },
    ],
    portals: [
      {
        id: "to_discussion_room",
        label: "Masuk Ruang Diskusi",
        tileX: 14,
        tileY: 5,
        widthTiles: 2,
        heightTiles: 1,
        targetMap: "discussion_room",
        targetSpawn: "from_park",
      },
    ],
    audioZones: [
      {
        zoneId: "gazebo_1",
        label: "Gazebo Barat (Privat)",
        tileX: 3,
        tileY: 15,
        widthTiles: 6,
        heightTiles: 4,
      },
      {
        zoneId: "gazebo_2",
        label: "Gazebo Timur (Privat)",
        tileX: 21,
        tileY: 15,
        widthTiles: 6,
        heightTiles: 4,
      },
    ],
  };
}

function buildDiscussionRoomMap(): MapDefinition {
  const width = 26;
  const height = 18;
  const ground = createGrid(width, height, TILE_ID.INDOOR_FLOOR);
  const collision = createGrid(width, height, TILE_ID.EMPTY);

  // Dinding ruangan sekeliling
  for (let x = 0; x < width; x++) {
    collision[0][x] = TILE_ID.WALL;
    collision[1][x] = TILE_ID.WALL;
    collision[height - 1][x] = TILE_ID.WALL;
  }
  for (let y = 1; y < height - 1; y++) {
    collision[y][0] = TILE_ID.WALL;
    collision[y][width - 1] = TILE_ID.WALL;
  }

  // Papan tulis di bagian depan (utara)
  fillRect(collision, 9, 1, 8, 1, TILE_ID.WHITEBOARD);

  // Karpet & Meja Diskusi 1..4 (masing-masing private breakout audio zone)
  const tables: Array<{
    zoneId: string;
    label: string;
    x: number;
    y: number;
  }> = [
    { zoneId: "meja_1", label: "Meja Diskusi 1", x: 3, y: 4 },
    { zoneId: "meja_2", label: "Meja Diskusi 2", x: 16, y: 4 },
    { zoneId: "meja_3", label: "Meja Diskusi 3", x: 3, y: 11 },
    { zoneId: "meja_4", label: "Meja Diskusi 4", x: 16, y: 11 },
  ];

  for (const t of tables) {
    fillRect(ground, t.x, t.y, 7, 4, TILE_ID.ZONE_CARPET);
    collision[t.y + 1][t.x + 2] = TILE_ID.TABLE;
    collision[t.y + 1][t.x + 3] = TILE_ID.TABLE;
    collision[t.y + 1][t.x + 4] = TILE_ID.TABLE;
    collision[t.y + 2][t.x + 2] = TILE_ID.TABLE;
    collision[t.y + 2][t.x + 3] = TILE_ID.TABLE;
    collision[t.y + 2][t.x + 4] = TILE_ID.TABLE;
  }

  // Pintu keluar ke Taman (selatan tengah)
  collision[height - 1][12] = TILE_ID.EMPTY;
  collision[height - 1][13] = TILE_ID.EMPTY;
  ground[height - 1][12] = TILE_ID.PORTAL_MAT;
  ground[height - 1][13] = TILE_ID.PORTAL_MAT;

  return {
    id: "discussion_room",
    title: "Ruang Diskusi",
    subtitle: "4 Meja Kelompok Terisolasi • Cocok untuk Roleplay & Debrief",
    width,
    height,
    ground,
    collision,
    spawns: [
      { name: "default", tileX: 12, tileY: 15 },
      { name: "from_park", tileX: 12, tileY: 15 },
    ],
    portals: [
      {
        id: "to_park",
        label: "Keluar ke Taman",
        tileX: 12,
        tileY: height - 1,
        widthTiles: 2,
        heightTiles: 1,
        targetMap: "park",
        targetSpawn: "from_discussion_room",
      },
    ],
    audioZones: tables.map((t) => ({
      zoneId: t.zoneId,
      label: t.label,
      tileX: t.x,
      tileY: t.y,
      widthTiles: 7,
      heightTiles: 4,
    })),
  };
}

export const MAPS: Record<MapId, MapDefinition> = {
  park: buildParkMap(),
  discussion_room: buildDiscussionRoomMap(),
};
