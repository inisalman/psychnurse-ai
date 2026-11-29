import Phaser from "phaser";
import {
  MAPS,
  NETWORK_SEND_INTERVAL_MS,
  PLAYER_SPEED,
  TILE_ID,
  TILE_SIZE,
  type AvatarId,
  type Direction,
  type MapDefinition,
  type MapId,
  type PortalDefinition,
} from "@playground/shared";
import { registerPixelArtTextures } from "../pixelArtGenerator";
import { useGameStore, type RemotePlayerSnapshot } from "../../store/useGameStore";
import { networkClient } from "../../network/ColyseusClient";

interface RemoteActor {
  container: Phaser.GameObjects.Container;
  sprite: Phaser.GameObjects.Sprite;
  label: Phaser.GameObjects.Text;
  speakingRing: Phaser.GameObjects.Arc;
  bubble?: Phaser.GameObjects.Container;
  bubbleTimer?: Phaser.Time.TimerEvent;
  targetX: number;
  targetY: number;
  avatarId: AvatarId;
  direction: Direction;
  isMoving: boolean;
}

export class WorldScene extends Phaser.Scene {
  private currentMap!: MapDefinition;
  private localContainer!: Phaser.GameObjects.Container;
  private localSprite!: Phaser.GameObjects.Sprite;
  private localLabel!: Phaser.GameObjects.Text;
  private localBubble?: Phaser.GameObjects.Container;
  private localBubbleTimer?: Phaser.Time.TimerEvent;
  private localDirection: Direction = "down";
  private localAvatarId: AvatarId = "student_blue";

  private cursors?: Phaser.Types.Input.Keyboard.CursorKeys;
  private wasd?: {
    W: Phaser.Input.Keyboard.Key;
    A: Phaser.Input.Keyboard.Key;
    S: Phaser.Input.Keyboard.Key;
    D: Phaser.Input.Keyboard.Key;
  };

  private remoteActors = new Map<string, RemoteActor>();
  private lastNetworkSentAt = 0;
  private lastSentPos = { x: 0, y: 0, dir: "down", moving: false, zoneId: "" };
  private isSwitchingMap = false;
  private unsubStore?: () => void;
  private unsubBubble?: () => void;

  constructor() {
    super("WorldScene");
  }

  create(): void {
    registerPixelArtTextures(this);

    const state = useGameStore.getState();
    this.localAvatarId = state.profile?.avatarId || "student_blue";
    this.buildMap(state.currentMapId, state.currentSpawnName);

    if (this.input.keyboard) {
      this.cursors = this.input.keyboard.createCursorKeys();
      this.wasd = {
        W: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.W),
        A: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.A),
        S: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.S),
        D: this.input.keyboard.addKey(Phaser.Input.Keyboard.KeyCodes.D),
      };
    }

    this.scale.on("resize", this.applyResponsiveCameraZoom, this);
    this.applyResponsiveCameraZoom();

    this.unsubStore = useGameStore.subscribe((next, prev) => {
      if (next.currentMapId !== prev.currentMapId && !this.isSwitchingMap) {
        this.rebuildForMap(next.currentMapId, next.currentSpawnName);
      }
      if (next.remotePlayers !== prev.remotePlayers) {
        this.syncRemoteActors(next.remotePlayers);
      }
      if (next.isObserver !== prev.isObserver && this.localContainer) {
        this.localContainer.setAlpha(next.isObserver ? 0.5 : 1);
      }
    });

    this.unsubBubble = networkClient.onSpeechBubble((senderId, text) => {
      const localId = networkClient.getSessionId() || "local";
      if (senderId === localId || senderId === "local") {
        this.showLocalBubble(text);
      } else {
        this.showRemoteBubble(senderId, text);
      }
    });

    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      this.unsubStore?.();
      this.unsubBubble?.();
      this.scale.off("resize", this.applyResponsiveCameraZoom, this);
    });
  }

  private rebuildForMap(mapId: MapId, spawnName: string): void {
    this.children.removeAll(true);
    this.remoteActors.clear();
    this.buildMap(mapId, spawnName);
    this.applyResponsiveCameraZoom();
    this.syncRemoteActors(useGameStore.getState().remotePlayers);
  }

  private buildMap(mapId: MapId, spawnName: string): void {
    const mapDef = MAPS[mapId];
    this.currentMap = mapDef;

    const worldWidth = mapDef.width * TILE_SIZE;
    const worldHeight = mapDef.height * TILE_SIZE;

    // 1. Ground tiles
    for (let y = 0; y < mapDef.height; y++) {
      for (let x = 0; x < mapDef.width; x++) {
        const gid = mapDef.ground[y][x];
        if (gid !== TILE_ID.EMPTY) {
          this.add
            .image(
              x * TILE_SIZE + TILE_SIZE / 2,
              y * TILE_SIZE + TILE_SIZE / 2,
              "tileset_pixel",
              String(gid),
            )
            .setDepth(0);
        }
      }
    }

    // 2. Highlight visual untuk Audio Zones (Gazebo / Meja Diskusi)
    for (const zone of mapDef.audioZones) {
      const zx = zone.tileX * TILE_SIZE;
      const zy = zone.tileY * TILE_SIZE;
      const zw = zone.widthTiles * TILE_SIZE;
      const zh = zone.heightTiles * TILE_SIZE;

      this.add
        .rectangle(zx + zw / 2, zy + zh / 2, zw - 4, zh - 4, 0x38bdf8, 0.08)
        .setStrokeStyle(2, 0x38bdf8, 0.45)
        .setDepth(1);

      this.add
        .text(zx + zw / 2, zy + 8, zone.label, {
          fontFamily: "monospace",
          fontSize: "10px",
          color: "#0f172a",
          backgroundColor: "rgba(255,255,255,0.8)",
          padding: { x: 4, y: 2 },
        })
        .setOrigin(0.5, 0)
        .setDepth(2);
    }

    // 3. Collision objects dengan Y-sorting
    for (let y = 0; y < mapDef.height; y++) {
      for (let x = 0; x < mapDef.width; x++) {
        const cid = mapDef.collision[y][x];
        if (cid !== TILE_ID.EMPTY) {
          const px = x * TILE_SIZE + TILE_SIZE / 2;
          const py = y * TILE_SIZE + TILE_SIZE / 2;
          this.add
            .image(px, py, "tileset_pixel", String(cid))
            .setDepth(py);
        }
      }
    }

    // 4. Label Portal Pintu
    for (const portal of mapDef.portals) {
      const px = (portal.tileX + portal.widthTiles / 2) * TILE_SIZE;
      const py = portal.tileY * TILE_SIZE - 6;
      this.add
        .text(px, py, `🚪 ${portal.label}`, {
          fontFamily: "monospace",
          fontSize: "10px",
          color: "#fef3c7",
          backgroundColor: "rgba(15,23,42,0.85)",
          padding: { x: 5, y: 2 },
        })
        .setOrigin(0.5, 1)
        .setDepth(9000);
    }

    // 5. Local player spawn
    const spawn =
      mapDef.spawns.find((s) => s.name === spawnName) ?? mapDef.spawns[0];
    const startX = spawn.tileX * TILE_SIZE + TILE_SIZE / 2;
    const startY = spawn.tileY * TILE_SIZE + TILE_SIZE / 2;

    const profile = useGameStore.getState().profile;
    this.localAvatarId = profile?.avatarId || "student_blue";

    this.localSprite = this.add.sprite(0, 0, `avatar_${this.localAvatarId}`, "0");
    const roleTag = profile?.role === "dosen" ? "[Dosen] " : "";
    this.localLabel = this.add
      .text(0, -22, `${roleTag}${profile?.name || "Saya"}`, {
        fontFamily: "monospace",
        fontSize: "10px",
        color: profile?.role === "dosen" ? "#fde68a" : "#f8fafc",
        backgroundColor: "rgba(15, 23, 42, 0.78)",
        padding: { x: 4, y: 1 },
      })
      .setOrigin(0.5, 1);

    this.localContainer = this.add.container(startX, startY, [
      this.localSprite,
      this.localLabel,
    ]);
    this.localContainer.setDepth(startY);
    if (useGameStore.getState().isObserver) {
      this.localContainer.setAlpha(0.5);
    }

    this.cameras.main.setBounds(0, 0, worldWidth, worldHeight);
    this.cameras.main.startFollow(this.localContainer, true, 0.14, 0.14);
  }

  private applyResponsiveCameraZoom(): void {
    if (!this.cameras?.main) return;
    // Integer zoom agar pixel art selalu tajam (crisp) tanpa blur
    const width = this.scale.width;
    const zoom = width >= 900 ? 2 : 1;
    this.cameras.main.setZoom(zoom);
  }

  update(time: number, delta: number): void {
    if (!this.localContainer || !this.currentMap) return;

    const store = useGameStore.getState();
    let vx = 0;
    let vy = 0;

    // Input keyboard hanya aktif jika user tidak sedang mengetik chat
    if (!store.isChatFocused) {
      if (this.cursors?.left.isDown || this.wasd?.A.isDown) vx -= 1;
      if (this.cursors?.right.isDown || this.wasd?.D.isDown) vx += 1;
      if (this.cursors?.up.isDown || this.wasd?.W.isDown) vy -= 1;
      if (this.cursors?.down.isDown || this.wasd?.S.isDown) vy += 1;
    }

    // Input virtual joystick mobile
    if (vx === 0 && vy === 0) {
      vx = store.joystickVector.x;
      vy = store.joystickVector.y;
    }

    const mag = Math.hypot(vx, vy);
    const isMoving = mag > 0.1;

    if (isMoving) {
      const nx = vx / mag;
      const ny = vy / mag;
      const step = (PLAYER_SPEED * delta) / 1000;

      const nextX = this.localContainer.x + nx * step;
      if (!this.collidesAt(nextX, this.localContainer.y)) {
        this.localContainer.x = nextX;
      }

      const nextY = this.localContainer.y + ny * step;
      if (!this.collidesAt(this.localContainer.x, nextY)) {
        this.localContainer.y = nextY;
      }

      if (Math.abs(nx) > Math.abs(ny)) {
        this.localDirection = nx < 0 ? "left" : "right";
      } else {
        this.localDirection = ny < 0 ? "up" : "down";
      }

      this.localSprite.play(
        `avatar_${this.localAvatarId}_walk_${this.localDirection}`,
        true,
      );
    } else {
      this.localSprite.play(
        `avatar_${this.localAvatarId}_idle_${this.localDirection}`,
        true,
      );
    }

    this.localContainer.setDepth(this.localContainer.y);

    // Deteksi Audio Zone (Gazebo / Meja Diskusi)
    const activeZone = this.findAudioZone(
      this.localContainer.x,
      this.localContainer.y,
    );
    const zoneId = activeZone?.zoneId ?? "";
    const zoneLabel = activeZone?.label ?? "Area Terbuka";
    if (zoneId !== store.currentZoneId) {
      store.setCurrentZone(zoneId, zoneLabel);
    }

    // Deteksi kedekatan Portal Pintu
    const portal = this.findNearbyPortal(
      this.localContainer.x,
      this.localContainer.y,
    );
    if (portal?.id !== store.nearbyPortal?.id) {
      store.setNearbyPortal(portal);
    }

    // Kirim update posisi ke Colyseus dengan throttle 50ms (20Hz)
    if (time - this.lastNetworkSentAt >= NETWORK_SEND_INTERVAL_MS) {
      const rx = Math.round(this.localContainer.x);
      const ry = Math.round(this.localContainer.y);
      const changed =
        rx !== this.lastSentPos.x ||
        ry !== this.lastSentPos.y ||
        this.localDirection !== this.lastSentPos.dir ||
        isMoving !== this.lastSentPos.moving ||
        zoneId !== this.lastSentPos.zoneId;

      if (changed) {
        networkClient.sendMove({
          x: rx,
          y: ry,
          direction: this.localDirection,
          isMoving,
          zoneId,
        });
        this.lastSentPos = {
          x: rx,
          y: ry,
          dir: this.localDirection,
          moving: isMoving,
          zoneId,
        };
        this.lastNetworkSentAt = time;
      }
    }

    // Interpolasi halus untuk Remote Players
    for (const actor of this.remoteActors.values()) {
      actor.container.x = Phaser.Math.Linear(
        actor.container.x,
        actor.targetX,
        0.22,
      );
      actor.container.y = Phaser.Math.Linear(
        actor.container.y,
        actor.targetY,
        0.22,
      );
      actor.container.setDepth(actor.container.y);

      const animKey = `avatar_${actor.avatarId}_${
        actor.isMoving ? "walk" : "idle"
      }_${actor.direction}`;
      if (actor.sprite.anims.currentAnim?.key !== animKey) {
        actor.sprite.play(animKey, true);
      }
    }
  }

  async triggerPortal(portal: PortalDefinition): Promise<void> {
    if (this.isSwitchingMap) return;
    const profile = useGameStore.getState().profile;
    if (!profile) return;

    this.isSwitchingMap = true;
    this.cameras.main.fadeOut(180, 15, 23, 42);

    this.time.delayedCall(190, async () => {
      await networkClient.connectToMap(
        profile,
        portal.targetMap,
        portal.targetSpawn,
      );
      this.rebuildForMap(portal.targetMap, portal.targetSpawn);
      this.cameras.main.fadeIn(220, 15, 23, 42);
      this.isSwitchingMap = false;
    });
  }

  private collidesAt(worldX: number, worldY: number): boolean {
    const halfW = 9;
    const footTop = 2;
    const footBottom = 12;

    const points: Array<[number, number]> = [
      [worldX - halfW, worldY + footTop],
      [worldX + halfW, worldY + footTop],
      [worldX - halfW, worldY + footBottom],
      [worldX + halfW, worldY + footBottom],
    ];

    for (const [px, py] of points) {
      const tx = Math.floor(px / TILE_SIZE);
      const ty = Math.floor(py / TILE_SIZE);
      if (
        tx < 0 ||
        ty < 0 ||
        tx >= this.currentMap.width ||
        ty >= this.currentMap.height
      ) {
        return true;
      }
      if (this.currentMap.collision[ty][tx] !== TILE_ID.EMPTY) {
        return true;
      }
    }
    return false;
  }

  private findAudioZone(worldX: number, worldY: number) {
    const tx = Math.floor(worldX / TILE_SIZE);
    const ty = Math.floor(worldY / TILE_SIZE);
    return this.currentMap.audioZones.find(
      (z) =>
        tx >= z.tileX &&
        tx < z.tileX + z.widthTiles &&
        ty >= z.tileY &&
        ty < z.tileY + z.heightTiles,
    );
  }

  private findNearbyPortal(
    worldX: number,
    worldY: number,
  ): PortalDefinition | null {
    const tx = Math.floor(worldX / TILE_SIZE);
    const ty = Math.floor(worldY / TILE_SIZE);
    return (
      this.currentMap.portals.find(
        (p) =>
          tx >= p.tileX - 1 &&
          tx <= p.tileX + p.widthTiles &&
          ty >= p.tileY - 1 &&
          ty <= p.tileY + p.heightTiles,
      ) ?? null
    );
  }

  private syncRemoteActors(
    snapshots: Record<string, RemotePlayerSnapshot>,
  ): void {
    const activeIds = new Set(Object.keys(snapshots));

    // Hapus yang sudah keluar
    for (const [id, actor] of this.remoteActors.entries()) {
      if (!activeIds.has(id)) {
        actor.container.destroy(true);
        this.remoteActors.delete(id);
      }
    }

    // Tambah / update
    for (const snap of Object.values(snapshots)) {
      const existing = this.remoteActors.get(snap.sessionId);
      if (existing) {
        existing.targetX = snap.x;
        existing.targetY = snap.y;
        existing.direction = snap.direction;
        existing.isMoving = snap.isMoving;
        existing.speakingRing.setVisible(snap.isSpeaking);
        existing.container.setAlpha(snap.isObserver ? 0.45 : 1);
      } else {
        const speakingRing = this.add
          .circle(0, 10, 14, 0x22c55e, 0.25)
          .setStrokeStyle(2, 0x4ade80, 0.9)
          .setVisible(snap.isSpeaking);

        const sprite = this.add.sprite(0, 0, `avatar_${snap.avatarId}`, "0");
        const roleTag = snap.role === "dosen" ? "[Dosen] " : "";
        const label = this.add
          .text(0, -22, `${roleTag}${snap.name}`, {
            fontFamily: "monospace",
            fontSize: "10px",
            color: snap.role === "dosen" ? "#fde68a" : "#e2e8f0",
            backgroundColor: "rgba(15, 23, 42, 0.78)",
            padding: { x: 4, y: 1 },
          })
          .setOrigin(0.5, 1);

        const container = this.add.container(snap.x, snap.y, [
          speakingRing,
          sprite,
          label,
        ]);
        container.setDepth(snap.y);
        container.setAlpha(snap.isObserver ? 0.45 : 1);

        this.remoteActors.set(snap.sessionId, {
          container,
          sprite,
          label,
          speakingRing,
          targetX: snap.x,
          targetY: snap.y,
          avatarId: snap.avatarId,
          direction: snap.direction,
          isMoving: snap.isMoving,
        });
      }
    }
  }

  private createBubbleObject(text: string): Phaser.GameObjects.Container {
    const clipped = text.length > 48 ? `${text.slice(0, 47)}…` : text;
    const txt = this.add
      .text(0, 0, clipped, {
        fontFamily: "monospace",
        fontSize: "10px",
        color: "#0f172a",
        wordWrap: { width: 140 },
        align: "center",
      })
      .setOrigin(0.5, 0.5);

    const bg = this.add
      .rectangle(0, 0, txt.width + 12, txt.height + 8, 0xffffff, 0.95)
      .setStrokeStyle(1.5, 0x334155, 1);

    return this.add.container(0, -44, [bg, txt]);
  }

  private showLocalBubble(text: string): void {
    this.localBubble?.destroy(true);
    this.localBubbleTimer?.remove(false);
    this.localBubble = this.createBubbleObject(text);
    this.localContainer.add(this.localBubble);
    this.localBubbleTimer = this.time.delayedCall(5000, () => {
      this.localBubble?.destroy(true);
      this.localBubble = undefined;
    });
  }

  private showRemoteBubble(sessionId: string, text: string): void {
    const actor = this.remoteActors.get(sessionId);
    if (!actor) return;
    actor.bubble?.destroy(true);
    actor.bubbleTimer?.remove(false);
    actor.bubble = this.createBubbleObject(text);
    actor.container.add(actor.bubble);
    actor.bubbleTimer = this.time.delayedCall(5000, () => {
      actor.bubble?.destroy(true);
      actor.bubble = undefined;
    });
  }
}
