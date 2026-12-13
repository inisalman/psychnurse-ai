import Phaser from "phaser";
import {
  ESCORT_DESTINATIONS,
  PLAYER_SPEED,
  PRECEPTOR_PROFILE,
  SELASAR_WAYPOINT,
  TILE_ID,
  TILE_SIZE,
  WARD_MAP,
  getWardCaseById,
  type AreaSection,
  type AvatarId,
  type Direction,
  type MapDefinition,
  type PrivacyLevel,
} from "@playground/shared";
import { registerPixelArtTextures } from "../pixelArtGenerator";
import { useGameStore } from "../../store/useGameStore";
import {
  triggerEscortArrival,
  triggerPatientInteraction,
  triggerPreceptorInteraction,
} from "../../story/shiftDialogues";

interface ActivePatientActor {
  caseId: string;
  spriteKey: string;
  patientName: string;
  spawnSection: AreaSection;
  areaLabel: string;
  ambientBubble: string;
  container: Phaser.GameObjects.Container;
  sprite: Phaser.GameObjects.Sprite;
  markerRing: Phaser.GameObjects.Ellipse;
  objectiveBadge: Phaser.GameObjects.Container;
  x: number;
  y: number;
  direction: Direction;
  ambientShown: boolean;
  bubble?: Phaser.GameObjects.Container;
  bubbleTimer?: Phaser.Time.TimerEvent;
}

export class WorldScene extends Phaser.Scene {
  private mapDef: MapDefinition = WARD_MAP;
  private localContainer?: Phaser.GameObjects.Container;
  private localSprite?: Phaser.GameObjects.Sprite;
  private localLabel?: Phaser.GameObjects.Text;
  private localDirection: Direction = "up";
  private localAvatarId: AvatarId = "nurse_blue";

  private preceptorObjectiveBadge?: Phaser.GameObjects.Container;
  private preceptorPos = {
    x: PRECEPTOR_PROFILE.tileX * TILE_SIZE + TILE_SIZE / 2,
    y: PRECEPTOR_PROFILE.tileY * TILE_SIZE + TILE_SIZE / 2,
  };
  private gazeboRoofs = new Map<string, Phaser.GameObjects.Image>();
  private patientActor?: ActivePatientActor;
  private isDialogueCameraActive = false;

  private playerTrail: Array<{ x: number; y: number }> = [];
  private escortArrivalTriggered = false;
  private lastReplayNonce = 0;

  private keys?: {
    W: Phaser.Input.Keyboard.Key;
    A: Phaser.Input.Keyboard.Key;
    S: Phaser.Input.Keyboard.Key;
    D: Phaser.Input.Keyboard.Key;
    UP: Phaser.Input.Keyboard.Key;
    DOWN: Phaser.Input.Keyboard.Key;
    LEFT: Phaser.Input.Keyboard.Key;
    RIGHT: Phaser.Input.Keyboard.Key;
  };

  private prefersReducedMotion = false;
  private previewPhase = 0;
  private unsubStore?: () => void;

  constructor() {
    super("WorldScene");
  }

  create(): void {
    registerPixelArtTextures(this);

    if (typeof window !== "undefined" && window.matchMedia) {
      this.prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)",
      ).matches;
    }

    this.buildWardWorld();
    this.spawnPreceptorNpc();
    this.setupKeyboard();

    this.scale.on("resize", this.applyResponsiveCameraZoom, this);
    this.applyResponsiveCameraZoom();

    const initial = useGameStore.getState();
    this.lastReplayNonce = initial.replayNonce;
    if (initial.joined) {
      this.spawnLocalPlayer();
    } else {
      this.centerPreviewCamera();
    }

    this.syncActivePatient(initial.activeCaseId);
    this.updateNpcObjectiveMarkers();

    this.unsubStore = useGameStore.subscribe((next, prev) => {
      if (!this.sys || !this.sys.isActive() || !this.add) return;
      if (next.joined && !prev.joined) {
        this.spawnLocalPlayer();
      }
      if (next.activeCaseId !== prev.activeCaseId) {
        this.syncActivePatient(next.activeCaseId);
      }
      if (next.storyStep !== prev.storyStep) {
        if (next.storyStep === "escort_patient") {
          this.playerTrail = [];
          this.escortArrivalTriggered = false;
        }
        this.updateNpcObjectiveMarkers();
      }
      if (next.replayNonce !== prev.replayNonce) {
        this.handleReplayReset();
      }
    });

    const cleanup = () => {
      this.unsubStore?.();
      this.unsubStore = undefined;
      this.scale?.off("resize", this.applyResponsiveCameraZoom, this);
    };

    this.events.once(Phaser.Scenes.Events.SHUTDOWN, cleanup);
    this.events.once(Phaser.Scenes.Events.DESTROY, cleanup);
  }

  private setupKeyboard(): void {
    if (!this.input.keyboard) return;
    this.input.keyboard.disableGlobalCapture();
    const { KeyCodes } = Phaser.Input.Keyboard;
    this.keys = {
      W: this.input.keyboard.addKey(KeyCodes.W, false),
      A: this.input.keyboard.addKey(KeyCodes.A, false),
      S: this.input.keyboard.addKey(KeyCodes.S, false),
      D: this.input.keyboard.addKey(KeyCodes.D, false),
      UP: this.input.keyboard.addKey(KeyCodes.UP, false),
      DOWN: this.input.keyboard.addKey(KeyCodes.DOWN, false),
      LEFT: this.input.keyboard.addKey(KeyCodes.LEFT, false),
      RIGHT: this.input.keyboard.addKey(KeyCodes.RIGHT, false),
    };
  }

  private createObjectiveBadge(bgColor: number): Phaser.GameObjects.Container {
    const circle = this.add
      .circle(0, 0, 8, bgColor, 1)
      .setStrokeStyle(1.5, 0xffffff, 1);
    const mark = this.add
      .text(0, 0, "!", {
        fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
        fontSize: "10px",
        fontStyle: "bold",
        color: "#FFFFFF",
      })
      .setOrigin(0.5, 0.5);
    return this.add.container(0, -40, [circle, mark]);
  }

  private spawnPreceptorNpc(): void {
    const px = PRECEPTOR_PROFILE.tileX * TILE_SIZE + TILE_SIZE / 2;
    const py = PRECEPTOR_PROFILE.tileY * TILE_SIZE + TILE_SIZE / 2;

    const sprite = this.add.sprite(0, 0, "npc_preceptor", "0");
    sprite.setInteractive({ useHandCursor: true });
    sprite.on("pointerdown", () => {
      const store = useGameStore.getState();
      if (store.joined && !store.activeDialogue) {
        triggerPreceptorInteraction();
      }
    });

    const label = this.add
      .text(0, -20, PRECEPTOR_PROFILE.name, {
        fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
        fontSize: "10px",
        fontStyle: "bold",
        color: "#E6F4F4",
        backgroundColor: "rgba(13, 115, 119, 0.94)",
        padding: { x: 5, y: 2 },
      })
      .setOrigin(0.5, 1);

    this.preceptorObjectiveBadge = this.createObjectiveBadge(0xb45309);

    const container = this.add.container(px, py, [
      sprite,
      label,
      this.preceptorObjectiveBadge,
    ]);
    container.setDepth(py);
  }

  private buildWardWorld(): void {
    const mapDef = this.mapDef;
    const worldWidth = mapDef.width * TILE_SIZE;
    const worldHeight = mapDef.height * TILE_SIZE;

    // 1. Ground layer
    for (let y = 0; y < mapDef.height; y++) {
      for (let x = 0; x < mapDef.width; x++) {
        const gid = mapDef.ground[y][x];
        if (gid !== TILE_ID.EMPTY) {
          this.add
            .image(
              x * TILE_SIZE + TILE_SIZE / 2,
              y * TILE_SIZE + TILE_SIZE / 2,
              "tileset_ward",
              String(gid),
            )
            .setDepth(0);
        }
      }
    }

    // 2. Penanda batas lembut untuk zona privat & semi-privat
    for (const zone of mapDef.audioZones) {
      const zx = zone.tileX * TILE_SIZE;
      const zy = zone.tileY * TILE_SIZE;
      const zw = zone.widthTiles * TILE_SIZE;
      const zh = zone.heightTiles * TILE_SIZE;

      const strokeColor = zone.privacy === "private" ? 0x0d7377 : 0x5ca4a9;
      const fillAlpha = zone.privacy === "private" ? 0.05 : 0.03;

      this.add
        .rectangle(
          zx + zw / 2,
          zy + zh / 2,
          zw - 4,
          zh - 4,
          strokeColor,
          fillAlpha,
        )
        .setStrokeStyle(1.5, strokeColor, 0.42)
        .setDepth(1);

      this.add
        .text(zx + 8, zy + 6, zone.shortLabel, {
          fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
          fontSize: "10px",
          fontStyle: "bold",
          color: "#0F2430",
          backgroundColor: "rgba(255, 255, 255, 0.92)",
          padding: { x: 5, y: 2 },
        })
        .setOrigin(0, 0)
        .setDepth(15);
    }

    this.addAreaSign(8.3 * TILE_SIZE, 2.35 * TILE_SIZE, "Nurse Station");
    this.addAreaSign(19 * TILE_SIZE, 2.35 * TILE_SIZE, "Ruang Aktivitas / TAK");
    this.addAreaSign(
      17.5 * TILE_SIZE,
      16.45 * TILE_SIZE,
      "Selasar ke Taman Bangsal",
    );

    // 3. Dinding, jendela & pagar
    for (let y = 0; y < mapDef.height; y++) {
      for (let x = 0; x < mapDef.width; x++) {
        const cid = mapDef.collision[y][x];
        if (cid !== TILE_ID.EMPTY && cid !== TILE_ID.SOLID_BLOCKER) {
          const px = x * TILE_SIZE + TILE_SIZE / 2;
          const py = y * TILE_SIZE + TILE_SIZE / 2;
          const depth =
            cid === TILE_ID.WALL_TOP || cid === TILE_ID.WALL_FACE ? 6 : py;
          this.add
            .image(px, py, "tileset_ward", String(cid))
            .setDepth(depth);
        }
      }
    }

    // 4. Multi-tile props
    for (const prop of mapDef.props) {
      const cx = (prop.tileX + prop.widthTiles / 2) * TILE_SIZE;
      const cy = (prop.tileY + prop.heightTiles / 2) * TILE_SIZE;
      const texKey = `prop_${prop.kind}`;
      if (!this.textures.exists(texKey)) continue;

      const img = this.add.image(cx, cy, texKey);

      if (prop.layer === "decor") {
        img.setDepth(12);
      } else if (prop.layer === "foreground") {
        img.setDepth(9500);
        img.setAlpha(0.92);
        if (prop.zoneId) {
          this.gazeboRoofs.set(prop.zoneId, img);
        }
      } else {
        const baseY = (prop.tileY + prop.heightTiles) * TILE_SIZE - 6;
        img.setDepth(baseY);
      }

      if (prop.kind === "case_board") {
        img.setInteractive({ useHandCursor: true });
        img.on("pointerdown", () => {
          const store = useGameStore.getState();
          if (store.joined && !store.activeDialogue) {
            store.openNurseModal("cases");
          }
        });
      } else if (prop.kind === "nurse_counter") {
        img.setInteractive({ useHandCursor: true });
        img.on("pointerdown", () => {
          const store = useGameStore.getState();
          if (store.joined && !store.activeDialogue) {
            triggerPreceptorInteraction();
          }
        });
      }
    }

    this.cameras.main.setBounds(0, 0, worldWidth, worldHeight);
  }

  private addAreaSign(x: number, y: number, text: string): void {
    this.add
      .text(x, y, text, {
        fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
        fontSize: "10px",
        fontStyle: "bold",
        color: "#0A5B5E",
        backgroundColor: "rgba(230, 244, 244, 0.94)",
        padding: { x: 6, y: 2 },
      })
      .setOrigin(0.5, 0.5)
      .setDepth(14);
  }

  private centerPreviewCamera(): void {
    this.cameras.main.centerOn(16.5 * TILE_SIZE, 14.5 * TILE_SIZE);
  }

  private spawnLocalPlayer(): void {
    if (this.localContainer) return;

    const state = useGameStore.getState();
    const spawn = this.mapDef.spawns[0];
    const startX = spawn.tileX * TILE_SIZE + TILE_SIZE / 2;
    const startY = spawn.tileY * TILE_SIZE + TILE_SIZE / 2;

    this.localAvatarId = state.profile?.avatarId || "nurse_blue";
    const spriteKey = `avatar_${this.localAvatarId}`;

    this.localSprite = this.add.sprite(0, 0, spriteKey, "3"); // menghadap utara ke Ns. Rina
    this.localDirection = "up";

    this.localLabel = this.add
      .text(0, -20, state.profile?.name || "Mahasiswa", {
        fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
        fontSize: "10px",
        fontStyle: "bold",
        color: "#F8FAFC",
        backgroundColor: "rgba(15, 36, 48, 0.9)",
        padding: { x: 5, y: 2 },
      })
      .setOrigin(0.5, 1);

    this.localContainer = this.add.container(startX, startY, [
      this.localSprite,
      this.localLabel,
    ]);
    this.localContainer.setDepth(startY);

    this.cameras.main.startFollow(this.localContainer, true, 0.14, 0.14);
    this.updateSpatialTelemetry(startX, startY);
  }

  private handleReplayReset(): void {
    this.playerTrail = [];
    this.escortArrivalTriggered = false;
    this.syncActivePatient(null);

    if (this.localContainer) {
      const spawn = this.mapDef.spawns[0];
      const startX = spawn.tileX * TILE_SIZE + TILE_SIZE / 2;
      const startY = spawn.tileY * TILE_SIZE + TILE_SIZE / 2;
      this.localContainer.setPosition(startX, startY);
      this.localDirection = "up";
      this.localSprite?.play(`avatar_${this.localAvatarId}_idle_up`, true);
      this.updateSpatialTelemetry(startX, startY);
    }
    this.updateNpcObjectiveMarkers();
  }

  private syncActivePatient(caseId: string | null): void {
    if (this.patientActor && this.patientActor.caseId === caseId) return;

    if (this.patientActor) {
      this.patientActor.bubbleTimer?.remove(false);
      this.patientActor.container.destroy(true);
      this.patientActor = undefined;
    }

    const activeCase = getWardCaseById(caseId);
    if (!activeCase || activeCase.status !== "available" || !activeCase.npcSpawn) {
      useGameStore.getState().setPatientPos(null);
      return;
    }

    const px = activeCase.npcSpawn.tileX * TILE_SIZE + TILE_SIZE / 2;
    const py = activeCase.npcSpawn.tileY * TILE_SIZE + TILE_SIZE / 2;

    const markerRing = this.add
      .ellipse(0, 11, 24, 10, 0xb45309, 0.18)
      .setStrokeStyle(1.5, 0xb45309, 0.65);

    const spriteKey = activeCase.spriteKey || "npc_ardi";
    const sprite = this.add.sprite(0, 0, spriteKey, "0");
    sprite.setInteractive({ useHandCursor: true });
    sprite.on("pointerdown", () => {
      const store = useGameStore.getState();
      if (store.joined && !store.activeDialogue) {
        triggerPatientInteraction();
      }
    });

    const label = this.add
      .text(0, -20, `${activeCase.patientName} · Pasien`, {
        fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
        fontSize: "10px",
        fontStyle: "bold",
        color: "#FEF3C7",
        backgroundColor: "rgba(15, 36, 48, 0.9)",
        padding: { x: 5, y: 2 },
      })
      .setOrigin(0.5, 1);

    const objectiveBadge = this.createObjectiveBadge(0xb45309);

    const container = this.add.container(px, py, [
      markerRing,
      sprite,
      label,
      objectiveBadge,
    ]);
    container.setDepth(py);

    this.patientActor = {
      caseId: activeCase.id,
      spriteKey,
      patientName: activeCase.patientName || "Pasien",
      spawnSection: activeCase.npcSpawn.section || "outdoor",
      areaLabel: activeCase.npcSpawn.areaLabel,
      ambientBubble: activeCase.ambientBubble || "...",
      container,
      sprite,
      markerRing,
      objectiveBadge,
      x: px,
      y: py,
      direction: "down",
      ambientShown: false,
    };

    useGameStore.getState().setPatientPos({ x: Math.round(px), y: Math.round(py) });
    this.updateNpcObjectiveMarkers();
  }

  private updateNpcObjectiveMarkers(): void {
    const step = useGameStore.getState().storyStep;
    const showPreceptor =
      step === "report_preceptor" ||
      step === "pick_case" ||
      step === "return_debrief";
    this.preceptorObjectiveBadge?.setVisible(showPreceptor);

    if (this.patientActor) {
      this.patientActor.objectiveBadge.setVisible(step === "find_patient");
    }
  }

  private showPatientAmbientBubble(text: string): void {
    if (!this.patientActor) return;
    this.patientActor.bubble?.destroy(true);
    this.patientActor.bubbleTimer?.remove(false);

    const txt = this.add
      .text(0, 0, text, {
        fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
        fontSize: "10px",
        fontStyle: "italic",
        color: "#0F2430",
        padding: { x: 4, y: 2 },
      })
      .setOrigin(0.5, 0.5);

    const bg = this.add
      .rectangle(0, 0, txt.width + 12, txt.height + 6, 0xffffff, 0.96)
      .setStrokeStyle(1.5, 0x0f2430, 0.85);

    const bubble = this.add.container(0, -48, [bg, txt]);
    this.patientActor.container.add(bubble);
    this.patientActor.bubble = bubble;
    this.patientActor.bubbleTimer = this.time.delayedCall(3600, () => {
      if (!this.patientActor) return;
      this.patientActor.bubble?.destroy(true);
      this.patientActor.bubble = undefined;
    });
  }

  private applyResponsiveCameraZoom(): void {
    if (!this.cameras?.main) return;
    const width = this.scale.width;
    const zoom = width >= 1024 ? 2 : 1;
    this.cameras.main.setZoom(zoom);
  }

  update(_time: number, delta: number): void {
    const store = useGameStore.getState();

    if (store.replayNonce !== this.lastReplayNonce) {
      this.lastReplayNonce = store.replayNonce;
      this.handleReplayReset();
    }

    if (store.joined && !this.localContainer) {
      this.spawnLocalPlayer();
    }
    if ((store.activeCaseId ?? null) !== (this.patientActor?.caseId ?? null)) {
      this.syncActivePatient(store.activeCaseId);
    }

    if (!store.joined || !this.localContainer || !this.localSprite) {
      if (!this.prefersReducedMotion && this.cameras?.main) {
        this.previewPhase += delta * 0.00022;
        const centerX = 16.5 * TILE_SIZE + Math.sin(this.previewPhase) * 145;
        const centerY =
          14.5 * TILE_SIZE + Math.cos(this.previewPhase * 0.7) * 85;
        this.cameras.main.centerOn(centerX, centerY);
      }
      return;
    }

    const uiBlocking =
      store.nurseModalOpen ||
      store.shiftSummaryOpen ||
      Boolean(store.activeDialogue) ||
      Boolean(store.voiceSession);
    const activeTag = document.activeElement?.tagName;
    const typingInField =
      activeTag === "INPUT" ||
      activeTag === "TEXTAREA" ||
      activeTag === "SELECT";

    let vx = 0;
    let vy = 0;

    if (!uiBlocking && !typingInField) {
      if (this.keys?.LEFT.isDown || this.keys?.A.isDown) vx -= 1;
      if (this.keys?.RIGHT.isDown || this.keys?.D.isDown) vx += 1;
      if (this.keys?.UP.isDown || this.keys?.W.isDown) vy -= 1;
      if (this.keys?.DOWN.isDown || this.keys?.S.isDown) vy += 1;

      if (vx === 0 && vy === 0) {
        vx = store.joystickVector.x;
        vy = store.joystickVector.y;
      }
    }

    const mag = Math.hypot(vx, vy);
    const isMoving = mag > 0.1;

    if (isMoving) {
      if (store.showChapterBanner) {
        store.dismissChapterBanner();
      }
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

    // Update follow-path AI bila sedang mendampingi Ardi berpindah lokasi
    this.updatePatientFollowAI(delta, store.storyStep, store.escortDestination);

    // Update framing kamera sinematik & proyeksi koordinat tangkai dialog
    this.updateDialogueCameraAndAnchor();

    this.updateSpatialTelemetry(this.localContainer.x, this.localContainer.y);
  }

  private updateDialogueCameraAndAnchor(): void {
    const store = useGameStore.getState();
    const cam = this.cameras?.main;
    if (!cam || !this.localContainer) return;

    const dialogue = store.activeDialogue;
    const voiceSession = store.voiceSession;
    if (!dialogue && !voiceSession) {
      if (this.isDialogueCameraActive) {
        this.isDialogueCameraActive = false;
        cam.startFollow(this.localContainer, true, 0.14, 0.14);
        store.setDialogueAnchor(null);
      }
      return;
    }

    const frame = dialogue ? dialogue.frames[dialogue.frameIndex] : null;
    if (dialogue && !frame) return;

    if (!this.isDialogueCameraActive) {
      this.isDialogueCameraActive = true;
      cam.stopFollow();
    }

    const isPreceptorScene =
      Boolean(dialogue) &&
      (frame?.speakerKind === "preceptor" ||
        dialogue!.id.startsWith("preceptor_"));
    const isPatientScene =
      Boolean(voiceSession) ||
      (!isPreceptorScene && Boolean(this.patientActor));

    // Pusatkan pembicara & latar di tengah-atas, simetris di antara kedua bust kiri & kanan
    let focusX = this.localContainer.x;
    let focusY = this.localContainer.y;

    if (isPreceptorScene) {
      focusX = 5.6 * TILE_SIZE;
      focusY = 6.6 * TILE_SIZE;
    } else if (isPatientScene && this.patientActor) {
      focusX = (this.patientActor.x + this.localContainer.x) / 2;
      focusY = (this.patientActor.y + this.localContainer.y) / 2 + 56;
    }

    const targetScrollX = Phaser.Math.Clamp(
      focusX - cam.width / 2,
      0,
      Math.max(0, this.mapDef.width * TILE_SIZE - cam.width),
    );
    const targetScrollY = Phaser.Math.Clamp(
      focusY - cam.height / 2,
      0,
      Math.max(0, this.mapDef.height * TILE_SIZE - cam.height),
    );

    // Geser halus kamera menuju framing adegan (memakai worldView.center saat zoom != 1)
    const desiredScrollX = focusX - cam.width / 2;
    const desiredScrollY = focusY - cam.height / 2;
    const lerpFactor = this.prefersReducedMotion ? 1 : 0.14;
    const nextScrollX = Phaser.Math.Linear(
      cam.scrollX,
      cam.zoom === 1 ? targetScrollX : desiredScrollX,
      lerpFactor,
    );
    const nextScrollY = Phaser.Math.Linear(
      cam.scrollY,
      cam.zoom === 1 ? targetScrollY : desiredScrollY,
      lerpFactor,
    );
    cam.setScroll(nextScrollX, nextScrollY);

    // Proyeksikan posisi pembicara ke koordinat piksel viewport untuk tangkai dialog
    const rect = this.game.canvas.getBoundingClientRect();
    let speakerWorldX = this.localContainer.x;
    let speakerWorldY = this.localContainer.y;
    let hasSpeaker = false;

    if (frame?.speakerKind === "preceptor") {
      speakerWorldX = this.preceptorPos.x;
      speakerWorldY = this.preceptorPos.y;
      hasSpeaker = true;
    } else if (
      (frame?.speakerKind === "patient" || Boolean(voiceSession)) &&
      this.patientActor
    ) {
      speakerWorldX = this.patientActor.x;
      speakerWorldY = this.patientActor.y;
      hasSpeaker = true;
    }

    const wv = cam.worldView;
    const normX = wv.width > 0 ? (speakerWorldX - wv.x) / wv.width : 0.5;
    const normY = wv.height > 0 ? (speakerWorldY - wv.y) / wv.height : 0.35;

    store.setDialogueAnchor({
      screenX: Math.round(rect.left + normX * rect.width),
      screenY: Math.round(rect.top + normY * rect.height),
      viewportW: Math.round(window.innerWidth),
      viewportH: Math.round(window.innerHeight),
      hasSpeaker,
    });
  }

  private updatePatientFollowAI(
    delta: number,
    storyStep: string,
    escortDestination: "gazebo_barat" | "konseling_1" | null,
  ): void {
    if (
      storyStep !== "escort_patient" ||
      !this.patientActor ||
      !this.localContainer ||
      !escortDestination
    ) {
      return;
    }

    const px = this.localContainer.x;
    const py = this.localContainer.y;

    // Rekam jejak breadcrumb setiap 10px agar Ardi menyusuri pintu & koridor tanpa tersangkut dinding
    const lastCrumb = this.playerTrail[this.playerTrail.length - 1];
    if (!lastCrumb || Math.hypot(px - lastCrumb.x, py - lastCrumb.y) >= 10) {
      this.playerTrail.push({ x: px, y: py });
      if (this.playerTrail.length > 90) {
        this.playerTrail.shift();
      }
    }

    const actor = this.patientActor;
    const distToPlayer = Math.hypot(px - actor.x, py - actor.y);

    if (distToPlayer > 44 && this.playerTrail.length > 0) {
      const target = this.playerTrail[0];
      const dx = target.x - actor.x;
      const dy = target.y - actor.y;
      const distToTarget = Math.hypot(dx, dy);

      if (distToTarget <= 8) {
        this.playerTrail.shift();
      } else {
        const speed = (PLAYER_SPEED * 0.94 * delta) / 1000;
        const moveDist = Math.min(speed, distToTarget);
        actor.x += (dx / distToTarget) * moveDist;
        actor.y += (dy / distToTarget) * moveDist;
        actor.container.setPosition(actor.x, actor.y);
        actor.container.setDepth(actor.y);

        const dir: Direction =
          Math.abs(dx) > Math.abs(dy)
            ? dx < 0
              ? "left"
              : "right"
            : dy < 0
              ? "up"
              : "down";
        actor.direction = dir;
        actor.sprite.play(`${actor.spriteKey}_walk_${dir}`, true);

        useGameStore
          .getState()
          .setPatientPos({ x: Math.round(actor.x), y: Math.round(actor.y) });
      }
    } else {
      const dx = px - actor.x;
      const dy = py - actor.y;
      const lookDir: Direction =
        Math.abs(dx) > Math.abs(dy)
          ? dx < 0
            ? "left"
            : "right"
          : dy < 0
            ? "up"
            : "down";
      actor.direction = lookDir;
      actor.sprite.play(`${actor.spriteKey}_idle_${lookDir}`, true);
    }

    // Cek apakah mahasiswa & pasien telah tiba di zona tujuan pilihan
    const store = useGameStore.getState();
    if (
      !this.escortArrivalTriggered &&
      !store.activeDialogue &&
      store.currentZoneId === escortDestination &&
      distToPlayer <= TILE_SIZE * 4.2
    ) {
      this.escortArrivalTriggered = true;
      actor.sprite.play(`${actor.spriteKey}_idle_${actor.direction}`, true);
      triggerEscortArrival(escortDestination);
    }
  }

  private updateSpatialTelemetry(worldX: number, worldY: number): void {
    const tx = Math.floor(worldX / TILE_SIZE);
    const ty = Math.floor(worldY / TILE_SIZE);

    const section: AreaSection =
      ty <= this.mapDef.indoorMaxRow ? "indoor" : "outdoor";

    const activeZone = this.mapDef.audioZones.find(
      (z) =>
        tx >= z.tileX &&
        tx < z.tileX + z.widthTiles &&
        ty >= z.tileY &&
        ty < z.tileY + z.heightTiles,
    );

    const nurseInteractable = this.mapDef.interactables[0];
    const nearNurseStation =
      tx >= nurseInteractable.tileX &&
      tx < nurseInteractable.tileX + nurseInteractable.widthTiles &&
      ty >= nurseInteractable.tileY &&
      ty < nurseInteractable.tileY + nurseInteractable.heightTiles;

    let zoneId = activeZone?.zoneId ?? "";
    let zoneLabel = activeZone?.label ?? "";
    let privacy: PrivacyLevel = activeZone?.privacy ?? "open";

    if (!activeZone) {
      if (nearNurseStation || (section === "indoor" && tx <= 11)) {
        zoneLabel = "Lobi Nurse Station";
      } else if (section === "indoor") {
        zoneLabel = "Koridor Ruang Aktivitas";
      } else if (ty <= 18) {
        zoneLabel = "Selasar Bangsal";
      } else {
        zoneLabel = "Area Terbuka Taman";
      }
      zoneId = "";
      privacy = "open";
    }

    for (const [gzId, roofImg] of this.gazeboRoofs.entries()) {
      const targetAlpha = zoneId === gzId ? 0.24 : 0.92;
      roofImg.setAlpha(Phaser.Math.Linear(roofImg.alpha, targetAlpha, 0.18));
    }

    const store = useGameStore.getState();
    let nearActivePatient = false;
    if (this.patientActor) {
      const dist = Math.hypot(
        worldX - this.patientActor.x,
        worldY - this.patientActor.y,
      );
      nearActivePatient = dist <= TILE_SIZE * 2.5;

      // Ambient storytelling 1 kali saat mahasiswa pertama kali melihat pasien
      if (
        store.storyStep === "find_patient" &&
        !this.patientActor.ambientShown &&
        dist <= TILE_SIZE * 6.5
      ) {
        this.patientActor.ambientShown = true;
        this.showPatientAmbientBubble(this.patientActor.ambientBubble);
      }

      if (store.storyStep !== "escort_patient" && dist <= TILE_SIZE * 3.5) {
        const dx = worldX - this.patientActor.x;
        const dy = worldY - this.patientActor.y;
        const lookDir: Direction =
          Math.abs(dx) > Math.abs(dy)
            ? dx < 0
              ? "left"
              : "right"
            : dy < 0
              ? "up"
              : "down";
        if (lookDir !== this.patientActor.direction) {
          this.patientActor.direction = lookDir;
          this.patientActor.sprite.play(
            `${this.patientActor.spriteKey}_idle_${lookDir}`,
            true,
          );
        }
      }
    }

    store.updateSpatialState({
      x: Math.round(worldX),
      y: Math.round(worldY),
      section,
      zoneId,
      zoneLabel,
      privacy,
      nearNurseStation,
      nearActivePatient,
    });

    this.updateWaypointCompass(worldX, worldY, section);
  }

  private updateWaypointCompass(
    worldX: number,
    worldY: number,
    playerSection: AreaSection,
  ): void {
    const store = useGameStore.getState();
    const step = store.storyStep;

    if (
      step === "free_roam" ||
      store.activeDialogue ||
      store.voiceSession ||
      store.nurseModalOpen ||
      store.shiftSummaryOpen
    ) {
      store.setWaypointHint(null);
      return;
    }

    let finalTarget: {
      x: number;
      y: number;
      section: AreaSection;
      label: string;
    } | null = null;

    if (
      step === "report_preceptor" ||
      step === "pick_case" ||
      step === "return_debrief"
    ) {
      finalTarget = {
        x: (PRECEPTOR_PROFILE.tileX + 0.5) * TILE_SIZE,
        y: (PRECEPTOR_PROFILE.tileY + 1.5) * TILE_SIZE,
        section: "indoor",
        label: "Nurse Station (Ns. Rina)",
      };
    } else if (step === "find_patient" && this.patientActor) {
      finalTarget = {
        x: this.patientActor.x,
        y: this.patientActor.y,
        section: this.patientActor.spawnSection,
        label: `${this.patientActor.patientName} di ${this.patientActor.areaLabel}`,
      };
    } else if (step === "escort_patient" && store.escortDestination) {
      const dest = ESCORT_DESTINATIONS[store.escortDestination];
      finalTarget = {
        x: (dest.targetTileX + 0.5) * TILE_SIZE,
        y: (dest.targetTileY + 0.5) * TILE_SIZE,
        section: dest.section,
        label: dest.label,
      };
    }

    if (!finalTarget) {
      store.setWaypointHint(null);
      return;
    }

    // Jika target berada di sisi lain (indoor vs outdoor), arahkan dulu lewat pintu Selasar terbuka
    const crossingBoundary = playerSection !== finalTarget.section;
    const guideX = crossingBoundary
      ? (SELASAR_WAYPOINT.tileX + 0.5) * TILE_SIZE
      : finalTarget.x;
    const guideY = crossingBoundary
      ? (SELASAR_WAYPOINT.tileY + 0.5) * TILE_SIZE
      : finalTarget.y;
    const guideLabel = crossingBoundary
      ? `Lewat Selasar ke ${finalTarget.label}`
      : finalTarget.label;

    const camView = this.cameras.main.worldView;
    const margin = 36;
    const onScreen =
      !crossingBoundary &&
      guideX >= camView.x + margin &&
      guideX <= camView.x + camView.width - margin &&
      guideY >= camView.y + margin &&
      guideY <= camView.y + camView.height - margin;

    if (onScreen) {
      store.setWaypointHint(null);
      return;
    }

    const dx = guideX - worldX;
    const dy = guideY - worldY;
    const distanceTiles = Math.max(1, Math.round(Math.hypot(dx, dy) / TILE_SIZE));

    store.setWaypointHint({
      visible: true,
      angleRad: Math.atan2(dy, dx),
      label: guideLabel,
      distanceTiles,
    });
  }

  private collidesAt(worldX: number, worldY: number): boolean {
    const halfW = 9;
    const footTop = 3;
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
        tx >= this.mapDef.width ||
        ty >= this.mapDef.height
      ) {
        return true;
      }
      if (this.mapDef.collision[ty][tx] !== TILE_ID.EMPTY) {
        return true;
      }
    }

    // Selama escort, jangan halangi tubuh sendiri dengan Ardi yang berjalan di belakang
    const storyStep = useGameStore.getState().storyStep;
    if (this.patientActor && storyStep !== "escort_patient") {
      const dist = Math.hypot(
        worldX - this.patientActor.x,
        worldY - this.patientActor.y,
      );
      if (dist < 18) {
        return true;
      }
    }

    return false;
  }
}
