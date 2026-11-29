import crypto from "node:crypto";
import colyseus, { type Client } from "colyseus";
const { Room } = colyseus;
import {
  MAPS,
  MAX_CHAT_LENGTH,
  ROOM_CAPACITY,
  TILE_SIZE,
  type ChatMessage,
  type ChatPayload,
  type JoinOptions,
  type MapId,
  type MovePayload,
  type ObserverTogglePayload,
  type UserRole,
  type VoiceStatePayload,
} from "@playground/shared";
import { Player, WorldState } from "./schema/WorldState.js";
import { sessionLogger } from "../services/sessionLogger.js";

const VALID_MAPS = new Set<MapId>(["park", "discussion_room"]);

export class WorldRoom extends Room<WorldState> {
  onCreate(options: Partial<JoinOptions>): void {
    const mapId: MapId =
      options.mapId && VALID_MAPS.has(options.mapId) ? options.mapId : "park";
    const sessionCode = (options.sessionCode || "LATIHAN-1").trim().toUpperCase();

    this.maxClients = ROOM_CAPACITY[mapId];
    this.setState(new WorldState());
    this.state.mapId = mapId;
    this.state.sessionCode = sessionCode;

    this.onMessage("move", (client, payload: MovePayload) => {
      const player = this.state.players.get(client.sessionId);
      if (!player) return;

      if (typeof payload.x === "number" && Number.isFinite(payload.x)) {
        player.x = payload.x;
      }
      if (typeof payload.y === "number" && Number.isFinite(payload.y)) {
        player.y = payload.y;
      }
      if (
        payload.direction === "up" ||
        payload.direction === "down" ||
        payload.direction === "left" ||
        payload.direction === "right"
      ) {
        player.direction = payload.direction;
      }
      player.isMoving = Boolean(payload.isMoving);

      const nextZoneId = typeof payload.zoneId === "string" ? payload.zoneId : "";
      if (nextZoneId !== player.zoneId) {
        player.zoneId = nextZoneId;
        sessionLogger.recordZoneChange(
          this.state.sessionCode,
          client.sessionId,
          nextZoneId,
        );
      }
    });

    this.onMessage("chat", (client, payload: ChatPayload) => {
      const player = this.state.players.get(client.sessionId);
      if (!player || typeof payload?.text !== "string") return;

      const text = payload.text.trim().slice(0, MAX_CHAT_LENGTH);
      if (!text) return;

      const message: ChatMessage = {
        id: crypto.randomUUID(),
        senderId: client.sessionId,
        senderName: player.name,
        role: (player.role as UserRole) || "mahasiswa",
        text,
        mapId: this.state.mapId as MapId,
        zoneId: player.zoneId,
        timestamp: Date.now(),
      };

      sessionLogger.recordMessage(this.state.sessionCode, message);
      this.broadcast("chat_broadcast", message);
    });

    this.onMessage("voice_state", (client, payload: VoiceStatePayload) => {
      const player = this.state.players.get(client.sessionId);
      if (!player) return;

      player.isMuted = Boolean(payload?.isMuted);
      player.isSpeaking = Boolean(payload?.isSpeaking);

      sessionLogger.recordSpeakingState(
        this.state.sessionCode,
        client.sessionId,
        player.isSpeaking,
      );
    });

    this.onMessage("observer_toggle", (client, payload: ObserverTogglePayload) => {
      const player = this.state.players.get(client.sessionId);
      if (!player || player.role !== "dosen") return;

      player.isObserver = Boolean(payload?.isObserver);
      if (player.isObserver) {
        player.isMuted = true;
        player.isSpeaking = false;
      }
    });
  }

  onAuth(_client: Client, options: Partial<JoinOptions>): boolean {
    if (options.role === "dosen") {
      const expected = process.env.LECTURER_PASSCODE || "DOSEN2026";
      if ((options.lecturerPasscode || "").trim() !== expected) {
        throw new Error("Passcode Dosen tidak valid.");
      }
    }
    return true;
  }

  onJoin(client: Client, options: Partial<JoinOptions>): void {
    const mapId = (this.state.mapId as MapId) || "park";
    const mapDef = MAPS[mapId];
    const spawn =
      mapDef.spawns.find((s) => s.name === options.spawnName) ?? mapDef.spawns[0];

    const player = new Player();
    player.sessionId = client.sessionId;
    player.name = (options.name || "Peserta").trim().slice(0, 28) || "Peserta";
    player.studentId = (options.studentId || "").trim().slice(0, 24);
    player.role = options.role === "dosen" ? "dosen" : "mahasiswa";
    player.avatarId = options.avatarId || (player.role === "dosen" ? "lecturer_navy" : "student_blue");
    player.x = spawn.tileX * TILE_SIZE + TILE_SIZE / 2;
    player.y = spawn.tileY * TILE_SIZE + TILE_SIZE / 2;
    player.direction = "down";
    player.isMoving = false;
    player.zoneId = "";
    player.isMuted = true;
    player.isSpeaking = false;
    player.isObserver = false;

    this.state.players.set(client.sessionId, player);

    sessionLogger.recordJoin({
      sessionCode: this.state.sessionCode,
      sessionId: client.sessionId,
      name: player.name,
      studentId: player.studentId,
      role: player.role as UserRole,
      mapId,
    });
  }

  onLeave(client: Client): void {
    this.state.players.delete(client.sessionId);
    sessionLogger.recordLeave(this.state.sessionCode, client.sessionId);
  }
}
