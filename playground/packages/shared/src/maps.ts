import { TILE_ID } from "./constants.js";
import type {
  AudioZoneDefinition,
  InteractablePoint,
  MapDefinition,
  MapId,
  MultiTileProp,
} from "./types.js";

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

function buildUnifiedWardMap(): MapDefinition {
  const width = 38;
  const height = 34;
  const indoorMaxRow = 16;

  const ground = createGrid(width, height, TILE_ID.GRASS_PLAIN);
  const collision = createGrid(width, height, TILE_ID.EMPTY);

  // =========================================================================
  // 1. LANTAI INDOOR BANGSAL JIWA (rows 0..16)
  // =========================================================================
  for (let row = 1; row <= 15; row++) {
    for (let col = 1; col < width - 1; col++) {
      ground[row][col] =
        (row + col) % 2 === 0
          ? TILE_ID.INDOOR_CERAMIC
          : TILE_ID.INDOOR_CERAMIC_ALT;
    }
  }

  // Lantai vinil kayu hangat di Sudut Konseling 1 & 2 (Indoor Timur: cols 28..36)
  fillRect(ground, 28, 2, 9, 6, TILE_ID.COUNSELING_WOOD);
  fillRect(ground, 28, 9, 9, 7, TILE_ID.COUNSELING_WOOD);

  // =========================================================================
  // 2. DINDING INDOOR 2.5D & PARTISI RUANGAN
  // =========================================================================
  // Dinding utara utama (row 0 = top cap, row 1 = wall face 2.5D)
  fillRect(collision, 0, 0, width, 1, TILE_ID.WALL_TOP);
  fillRect(collision, 1, 1, width - 2, 1, TILE_ID.WALL_FACE);

  // Dinding samping indoor (barat & timur, rows 1..16)
  for (let row = 1; row <= 16; row++) {
    collision[row][0] = TILE_ID.WALL_SIDE;
    collision[row][width - 1] = TILE_ID.WALL_SIDE;
  }

  // Pilar pembatas lembut antara Nurse Station (barat) dan Ruang TAK (tengah)
  collision[2][11] = TILE_ID.PARTITION_WALL;
  collision[3][11] = TILE_ID.PARTITION_WALL;
  collision[14][11] = TILE_ID.PARTITION_WALL;
  collision[15][11] = TILE_ID.PARTITION_WALL;

  // Dinding partisi Sudut Konseling (col 27) dengan 2 pintu terbuka lebar
  for (let row = 2; row <= 15; row++) {
    const isDoor1 = row === 5 || row === 6;
    const isDoor2 = row === 12 || row === 13;
    if (!isDoor1 && !isDoor2) {
      collision[row][27] = TILE_ID.PARTITION_WALL;
    }
  }
  // Sekat pemisah antara Konseling 1 & Konseling 2 (row 8, cols 28..36)
  fillRect(collision, 28, 8, 9, 1, TILE_ID.WALL_FACE);

  // Dinding pembatas Indoor-Outdoor (row 16) dengan jendela kaca ke taman
  // dan bukaan pintu kaca lebar selasar (cols 15..19)
  for (let col = 1; col < width - 1; col++) {
    if (col >= 15 && col <= 19) {
      collision[16][col] = TILE_ID.EMPTY;
      ground[16][col] = TILE_ID.SELASAR_THRESHOLD;
    } else if (
      (col >= 3 && col <= 8) ||
      (col >= 21 && col <= 25) ||
      (col >= 30 && col <= 34)
    ) {
      collision[16][col] = TILE_ID.WALL_WINDOW_GARDEN;
    } else {
      collision[16][col] = TILE_ID.WALL_FACE;
    }
  }

  // =========================================================================
  // 3. SELASAR & TAMAN TERAPEUTIK BANGSAL (rows 17..33, berpagar RSJ)
  // =========================================================================
  // Teras / selasar terbuka sepanjang fasad selatan bangsal
  fillRect(ground, 1, 17, width - 2, 2, TILE_ID.SELASAR_TILE);

  // Variasi tekstur rumput deterministik di seluruh taman (rows 19..32)
  for (let row = 19; row < height - 1; row++) {
    for (let col = 1; col < width - 1; col++) {
      const hash = (row * 17 + col * 31) % 11;
      if (hash === 0 || hash === 4) {
        ground[row][col] = TILE_ID.GRASS_TEXTURE;
      } else if (hash === 7 && row >= 20 && row <= 31) {
        ground[row][col] = TILE_ID.GRASS_FLOWER;
      } else {
        ground[row][col] = TILE_ID.GRASS_PLAIN;
      }
    }
  }

  // Jalan setapak batu utama dari selasar ke tengah taman + lintasan timur-barat
  fillRect(ground, 16, 19, 3, 5, TILE_ID.GARDEN_PATH);
  fillRect(ground, 4, 21, 30, 3, TILE_ID.GARDEN_PATH);
  // Jalur melingkari kolam refleksi tengah (cols 14..20, rows 24..30)
  fillRect(ground, 14, 24, 7, 7, TILE_ID.GARDEN_PATH);
  // Sambungan jalan setapak ke Gazebo Barat & Timur
  fillRect(ground, 6, 24, 3, 2, TILE_ID.GARDEN_PATH);
  fillRect(ground, 29, 24, 3, 2, TILE_ID.GARDEN_PATH);

  // Tembok pagar pengaman Taman Bangsal (barat, timur, selatan)
  for (let row = 17; row < height; row++) {
    collision[row][0] = TILE_ID.COURTYARD_WALL;
    collision[row][width - 1] = TILE_ID.COURTYARD_WALL;
  }
  for (let col = 0; col < width; col++) {
    collision[height - 1][col] = TILE_ID.COURTYARD_WALL;
  }

  // Semak rapi di bawah jendela bangsal menghadap taman (row 19)
  const hedges: Array<[number, number]> = [
    [3, 19],
    [4, 19],
    [5, 19],
    [6, 19],
    [7, 19],
    [22, 19],
    [23, 19],
    [24, 19],
    [30, 19],
    [31, 19],
    [32, 19],
    [33, 19],
  ];
  for (const [hx, hy] of hedges) {
    collision[hy][hx] = TILE_ID.HEDGE;
  }

  // =========================================================================
  // 4. ZONA PRIVASI / AUDIO ZONES & KARPET LANTAI
  // =========================================================================
  const takZones: AudioZoneDefinition[] = [
    {
      zoneId: "meja_tak_1",
      label: "Meja Aktivitas 1",
      shortLabel: "TAK 1",
      section: "indoor",
      privacy: "semi_private",
      tileX: 12,
      tileY: 4,
      widthTiles: 6,
      heightTiles: 4,
    },
    {
      zoneId: "meja_tak_2",
      label: "Meja Aktivitas 2",
      shortLabel: "TAK 2",
      section: "indoor",
      privacy: "semi_private",
      tileX: 20,
      tileY: 4,
      widthTiles: 6,
      heightTiles: 4,
    },
    {
      zoneId: "meja_tak_3",
      label: "Meja Aktivitas 3",
      shortLabel: "TAK 3",
      section: "indoor",
      privacy: "semi_private",
      tileX: 12,
      tileY: 10,
      widthTiles: 6,
      heightTiles: 4,
    },
    {
      zoneId: "meja_tak_4",
      label: "Meja Aktivitas 4",
      shortLabel: "TAK 4",
      section: "indoor",
      privacy: "semi_private",
      tileX: 20,
      tileY: 10,
      widthTiles: 6,
      heightTiles: 4,
    },
  ];

  for (const tz of takZones) {
    fillRect(ground, tz.tileX, tz.tileY, tz.widthTiles, tz.heightTiles, TILE_ID.TAK_CARPET);
  }

  const counselingZones: AudioZoneDefinition[] = [
    {
      zoneId: "konseling_1",
      label: "Sudut Konseling 1",
      shortLabel: "Konseling 1",
      section: "indoor",
      privacy: "private",
      tileX: 28,
      tileY: 2,
      widthTiles: 9,
      heightTiles: 6,
    },
    {
      zoneId: "konseling_2",
      label: "Sudut Konseling 2",
      shortLabel: "Konseling 2",
      section: "indoor",
      privacy: "private",
      tileX: 28,
      tileY: 9,
      widthTiles: 9,
      heightTiles: 7,
    },
  ];

  const gazeboZones: AudioZoneDefinition[] = [
    {
      zoneId: "gazebo_barat",
      label: "Gazebo Barat",
      shortLabel: "Gazebo Barat",
      section: "outdoor",
      privacy: "private",
      tileX: 4,
      tileY: 25,
      widthTiles: 7,
      heightTiles: 6,
    },
    {
      zoneId: "gazebo_timur",
      label: "Gazebo Timur",
      shortLabel: "Gazebo Timur",
      section: "outdoor",
      privacy: "private",
      tileX: 27,
      tileY: 25,
      widthTiles: 7,
      heightTiles: 6,
    },
  ];

  for (const gz of gazeboZones) {
    fillRect(ground, gz.tileX, gz.tileY, gz.widthTiles, gz.heightTiles, TILE_ID.GAZEBO_DECK);
  }

  const audioZones: AudioZoneDefinition[] = [
    ...takZones,
    ...counselingZones,
    ...gazeboZones,
  ];

  // =========================================================================
  // 5. MULTI-TILE FURNITURE & PROPS (COLLISION + VISUALS)
  // =========================================================================
  const props: MultiTileProp[] = [];

  // Nurse Station: Papan Kasus di dinding utara (cols 4..7, row 1)
  props.push({
    id: "nurse_case_board",
    kind: "case_board",
    tileX: 4,
    tileY: 1,
    widthTiles: 4,
    heightTiles: 1,
    layer: "decor",
  });

  // Nurse Station: Konter L-shape utuh (cols 3..8, rows 4..6)
  props.push({
    id: "nurse_station_counter",
    kind: "nurse_counter",
    tileX: 3,
    tileY: 4,
    widthTiles: 6,
    heightTiles: 3,
    layer: "object",
  });
  fillRect(collision, 3, 4, 6, 1, TILE_ID.SOLID_BLOCKER);
  collision[5][8] = TILE_ID.SOLID_BLOCKER;
  collision[6][8] = TILE_ID.SOLID_BLOCKER;

  // Kursi tunggu rapi di dinding barat lobi
  props.push({
    id: "lobby_bench",
    kind: "waiting_bench",
    tileX: 1,
    tileY: 10,
    widthTiles: 1,
    heightTiles: 3,
    layer: "object",
  });
  fillRect(collision, 1, 10, 1, 3, TILE_ID.SOLID_BLOCKER);

  // Papan tulis panjang menyatu di Ruang Aktivitas / TAK (cols 15..22, row 1)
  props.push({
    id: "tak_whiteboard",
    kind: "whiteboard",
    tileX: 15,
    tileY: 1,
    widthTiles: 8,
    heightTiles: 1,
    layer: "decor",
  });

  // 4 Meja Aktivitas TAK utuh + kursi sekeliling (kursi di pinggir walkable)
  for (const tz of takZones) {
    props.push({
      id: `prop_${tz.zoneId}`,
      kind: "tak_table",
      tileX: tz.tileX + 1,
      tileY: tz.tileY,
      widthTiles: 4,
      heightTiles: 4,
      layer: "object",
    });
    // Hanya badan meja tengah (2x2) yang menghalangi jalan
    fillRect(collision, tz.tileX + 2, tz.tileY + 1, 2, 2, TILE_ID.SOLID_BLOCKER);
  }

  // Sudut Konseling 1 & 2 (sofa berhadapan + meja kopi kecil)
  const counselingSets: Array<{ id: string; x: number; y: number }> = [
    { id: "konseling_set_1", x: 30, y: 4 },
    { id: "konseling_set_2", x: 30, y: 11 },
  ];
  for (const cs of counselingSets) {
    props.push({
      id: cs.id,
      kind: "counseling_set",
      tileX: cs.x,
      tileY: cs.y,
      widthTiles: 5,
      heightTiles: 3,
      layer: "object",
    });
    // Meja kopi kecil di tengah yang collidable, area sekitar bebas dijelajahi
    fillRect(collision, cs.x + 2, cs.y + 1, 1, 1, TILE_ID.SOLID_BLOCKER);
  }

  // Gazebo Barat & Timur: meja tengah + atap foreground semi-transparan saat masuk
  for (const gz of gazeboZones) {
    props.push({
      id: `table_${gz.zoneId}`,
      kind: "tak_table",
      tileX: gz.tileX + 1,
      tileY: gz.tileY + 1,
      widthTiles: 4,
      heightTiles: 4,
      layer: "object",
    });
    fillRect(collision, gz.tileX + 2, gz.tileY + 2, 2, 2, TILE_ID.SOLID_BLOCKER);

    props.push({
      id: `roof_${gz.zoneId}`,
      kind: "gazebo_roof",
      tileX: gz.tileX,
      tileY: gz.tileY,
      widthTiles: gz.widthTiles,
      heightTiles: gz.heightTiles,
      layer: "foreground",
      zoneId: gz.zoneId,
    });
  }

  // Kolam refleksi / taman tengah (cols 16..18, rows 26..28)
  props.push({
    id: "garden_fountain",
    kind: "fountain",
    tileX: 16,
    tileY: 26,
    widthTiles: 3,
    heightTiles: 3,
    layer: "object",
  });
  fillRect(collision, 16, 26, 3, 3, TILE_ID.SOLID_BLOCKER);

  // Bangku Taman Teduh di pinggir promenade
  const benches: Array<[string, number, number]> = [
    ["bench_west", 9, 20],
    ["bench_east", 25, 20],
    ["bench_south", 16, 31],
  ];
  for (const [id, bx, by] of benches) {
    props.push({
      id,
      kind: "bench",
      tileX: bx,
      tileY: by,
      widthTiles: 2,
      heightTiles: 1,
      layer: "object",
    });
    collision[by][bx] = TILE_ID.SOLID_BLOCKER;
    collision[by][bx + 1] = TILE_ID.SOLID_BLOCKER;
  }

  // Pohon Rindang di Taman Bangsal (2x2 visual, batang 1x1 collidable di bawah)
  const trees: Array<[number, number]> = [
    [1, 19],
    [12, 19],
    [28, 19],
    [35, 19],
    [1, 26],
    [35, 26],
    [1, 30],
    [12, 30],
    [23, 30],
    [35, 30],
  ];
  trees.forEach(([tx, ty], idx) => {
    props.push({
      id: `tree_${idx}`,
      kind: "tree",
      tileX: tx,
      tileY: ty,
      widthTiles: 2,
      heightTiles: 2,
      layer: "object",
    });
    collision[ty + 1][tx] = TILE_ID.SOLID_BLOCKER;
    collision[ty + 1][tx + 1] = TILE_ID.SOLID_BLOCKER;
  });

  // Tanaman pot indoor & pengapit pintu kaca selasar
  const plants: Array<[number, number]> = [
    [2, 2],
    [10, 2],
    [13, 2],
    [24, 2],
    [35, 2],
    [35, 9],
    [14, 17],
    [20, 17],
  ];
  plants.forEach(([px, py], idx) => {
    props.push({
      id: `plant_${idx}`,
      kind: "potted_plant",
      tileX: px,
      tileY: py,
      widthTiles: 1,
      heightTiles: 1,
      layer: "object",
    });
    collision[py][px] = TILE_ID.SOLID_BLOCKER;
  });

  const interactables: InteractablePoint[] = [
    {
      id: "nurse_station",
      label: "Nurse Station & Papan Kasus",
      actionLabel: "Buka Papan Kasus & Rekam Medis",
      tileX: 2,
      tileY: 2,
      widthTiles: 8,
      heightTiles: 7,
    },
  ];

  return {
    id: "ward",
    title: "Bangsal Jiwa & Taman Bangsal",
    subtitle: "Simulasi Latihan Klinis Mahasiswa Keperawatan",
    width,
    height,
    indoorMaxRow,
    ground,
    collision,
    spawns: [{ name: "default", tileX: 5, tileY: 6 }],
    audioZones,
    interactables,
    props,
  };
}

export const WARD_MAP: MapDefinition = buildUnifiedWardMap();

export const MAPS: Record<MapId, MapDefinition> = {
  ward: WARD_MAP,
};
