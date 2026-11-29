import { Client, type Room } from "colyseus.js";
import type {
  AvatarId,
  ChatMessage,
  Direction,
  JoinOptions,
  MapId,
  MovePayload,
  UserRole,
} from "@playground/shared";
import { useGameStore, type LocalProfile } from "../store/useGameStore";

const DEFAULT_WS_URL =
  import.meta.env.VITE_COLYSEUS_URL ||
  `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.hostname}:2567`;

export const SERVER_HTTP_URL =
  import.meta.env.VITE_SERVER_HTTP_URL ||
  `${window.location.protocol}//${window.location.hostname}:2567`;

type BubbleListener = (senderId: string, text: string) => void;

interface ClientPlayerSchema {
  sessionId?: string;
  name?: string;
  studentId?: string;
  role?: string;
  avatarId?: string;
  x?: number;
  y?: number;
  direction?: string;
  isMoving?: boolean;
  zoneId?: string;
  isMuted?: boolean;
  isSpeaking?: boolean;
  isObserver?: boolean;
  onChange?: (cb: () => void) => void;
}

interface ClientPlayersMap {
  size: number;
  onAdd?: (cb: (player: ClientPlayerSchema, sessionId: string) => void) => void;
  onRemove?: (cb: (player: ClientPlayerSchema, sessionId: string) => void) => void;
}

interface ClientWorldState {
  mapId?: string;
  sessionCode?: string;
  players?: ClientPlayersMap;
}

class PlaygroundNetworkClient {
  private client = new Client(DEFAULT_WS_URL);
  private room: Room<ClientWorldState> | null = null;
  private bubbleListeners = new Set<BubbleListener>();

  onSpeechBubble(listener: BubbleListener): () => void {
    this.bubbleListeners.add(listener);
    return () => this.bubbleListeners.delete(listener);
  }

  getSessionId(): string | null {
    return this.room?.sessionId ?? null;
  }

  async connectToMap(
    profile: LocalProfile,
    mapId: MapId,
    spawnName = "default",
  ): Promise<boolean> {
    const store = useGameStore.getState();
    store.setConnectionStatus("connecting", null);

    if (this.room) {
      try {
        await this.room.leave();
      } catch {
        // abaikan error leave
      }
      this.room = null;
    }

    store.clearRemotePlayers();

    const options: JoinOptions = {
      name: profile.name,
      studentId: profile.studentId,
      role: profile.role,
      avatarId: profile.avatarId,
      mapId,
      sessionCode: profile.sessionCode,
      spawnName,
      lecturerPasscode: profile.lecturerPasscode,
    };

    try {
      const room = await this.client.joinOrCreate<ClientWorldState>(
        "world",
        options,
      );
      this.room = room;
      store.setCurrentMap(mapId, spawnName);
      store.setConnectionStatus("connected", null);

      const syncCount = () => {
        const playersMap = room.state?.players;
        const size = playersMap ? playersMap.size : 1;
        useGameStore.getState().setPlayerCount(Math.max(1, size));
      };

      // Listener state Colyseus v0.15 MapSchema
      const players = room.state?.players;
      if (players && typeof players.onAdd === "function") {
        players.onAdd((player, sessionId) => {
          syncCount();
          if (sessionId === room.sessionId) return;

          const pushSnapshot = () => {
            useGameStore.getState().upsertRemotePlayer({
              sessionId,
              name: String(player.name ?? "Peserta"),
              studentId: String(player.studentId ?? ""),
              role: (player.role === "dosen" ? "dosen" : "mahasiswa") as UserRole,
              avatarId: (player.avatarId || "student_blue") as AvatarId,
              x: Number(player.x ?? 0),
              y: Number(player.y ?? 0),
              direction: (player.direction || "down") as Direction,
              isMoving: Boolean(player.isMoving),
              zoneId: String(player.zoneId ?? ""),
              isMuted: Boolean(player.isMuted),
              isSpeaking: Boolean(player.isSpeaking),
              isObserver: Boolean(player.isObserver),
            });
          };

          pushSnapshot();
          player.onChange?.(pushSnapshot);
        });

        players.onRemove?.((_player, sessionId) => {
          useGameStore.getState().removeRemotePlayer(sessionId);
          syncCount();
        });
      }

      room.onMessage("chat_broadcast", (msg: ChatMessage) => {
        useGameStore.getState().addMessage(msg);
        for (const listener of this.bubbleListeners) {
          listener(msg.senderId, msg.text);
        }
      });

      room.onLeave(() => {
        if (this.room === room) {
          useGameStore.getState().setConnectionStatus("offline", "Terputus dari server.");
        }
      });

      return true;
    } catch (error) {
      const msg =
        error instanceof Error
          ? error.message
          : "Tidak bisa terhubung ke server Colyseus.";
      if (msg.toLowerCase().includes("passcode")) {
        store.setConnectionStatus("error", msg);
        return false;
      }
      // Fallback ke mode lokal agar movement & map tetap bisa dicoba meski server belum menyala
      store.setCurrentMap(mapId, spawnName);
      store.setConnectionStatus(
        "offline",
        "Mode Offline (Server Colyseus belum aktif di port 2567)",
      );
      return true;
    }
  }

  sendMove(payload: MovePayload): void {
    this.room?.send("move", payload);
  }

  sendChat(text: string): void {
    const trimmed = text.trim();
    if (!trimmed) return;

    if (this.room) {
      this.room.send("chat", { text: trimmed });
      return;
    }

    // Fallback offline chat supaya tetap terlihat di speech bubble
    const state = useGameStore.getState();
    const localMsg: ChatMessage = {
      id: `local-${Date.now()}`,
      senderId: "local",
      senderName: state.profile?.name || "Saya",
      role: state.profile?.role || "mahasiswa",
      text: trimmed,
      mapId: state.currentMapId,
      zoneId: state.currentZoneId,
      timestamp: Date.now(),
    };
    state.addMessage(localMsg);
    for (const listener of this.bubbleListeners) {
      listener("local", trimmed);
    }
  }

  sendObserverToggle(isObserver: boolean, listenZoneId = ""): void {
    this.room?.send("observer_toggle", { isObserver, listenZoneId });
  }
}

export const networkClient = new PlaygroundNetworkClient();
