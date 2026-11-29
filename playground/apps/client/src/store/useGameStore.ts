import { create } from "zustand";
import type {
  AvatarId,
  ChatMessage,
  MapId,
  PortalDefinition,
  UserRole,
} from "@playground/shared";

export interface LocalProfile {
  name: string;
  studentId: string;
  role: UserRole;
  avatarId: AvatarId;
  sessionCode: string;
  lecturerPasscode: string;
}

export interface RemotePlayerSnapshot {
  sessionId: string;
  name: string;
  studentId: string;
  role: UserRole;
  avatarId: AvatarId;
  x: number;
  y: number;
  direction: "up" | "down" | "left" | "right";
  isMoving: boolean;
  zoneId: string;
  isMuted: boolean;
  isSpeaking: boolean;
  isObserver: boolean;
}

interface GameStoreState {
  joined: boolean;
  connectionStatus: "idle" | "connecting" | "connected" | "offline" | "error";
  connectionError: string | null;
  profile: LocalProfile | null;
  currentMapId: MapId;
  currentSpawnName: string;
  currentZoneId: string;
  currentZoneLabel: string;
  nearbyPortal: PortalDefinition | null;
  playerCount: number;
  isChatFocused: boolean;
  isMuted: boolean;
  isObserver: boolean;
  joystickVector: { x: number; y: number };
  messages: ChatMessage[];
  remotePlayers: Record<string, RemotePlayerSnapshot>;

  setProfileAndJoin: (profile: LocalProfile) => void;
  setConnectionStatus: (
    status: GameStoreState["connectionStatus"],
    error?: string | null,
  ) => void;
  setCurrentMap: (mapId: MapId, spawnName?: string) => void;
  setCurrentZone: (zoneId: string, zoneLabel: string) => void;
  setNearbyPortal: (portal: PortalDefinition | null) => void;
  setPlayerCount: (count: number) => void;
  setChatFocused: (focused: boolean) => void;
  toggleMuted: () => void;
  setObserver: (isObserver: boolean) => void;
  setJoystickVector: (x: number, y: number) => void;
  addMessage: (message: ChatMessage) => void;
  upsertRemotePlayer: (player: RemotePlayerSnapshot) => void;
  removeRemotePlayer: (sessionId: string) => void;
  clearRemotePlayers: () => void;
}

export const useGameStore = create<GameStoreState>((set) => ({
  joined: false,
  connectionStatus: "idle",
  connectionError: null,
  profile: null,
  currentMapId: "park",
  currentSpawnName: "default",
  currentZoneId: "",
  currentZoneLabel: "Area Terbuka",
  nearbyPortal: null,
  playerCount: 1,
  isChatFocused: false,
  isMuted: true,
  isObserver: false,
  joystickVector: { x: 0, y: 0 },
  messages: [],
  remotePlayers: {},

  setProfileAndJoin: (profile) =>
    set({
      profile,
      joined: true,
      connectionError: null,
    }),

  setConnectionStatus: (connectionStatus, error = null) =>
    set({ connectionStatus, connectionError: error }),

  setCurrentMap: (currentMapId, currentSpawnName = "default") =>
    set({
      currentMapId,
      currentSpawnName,
      currentZoneId: "",
      currentZoneLabel: "Area Terbuka",
      nearbyPortal: null,
      remotePlayers: {},
    }),

  setCurrentZone: (currentZoneId, currentZoneLabel) =>
    set({ currentZoneId, currentZoneLabel }),

  setNearbyPortal: (nearbyPortal) => set({ nearbyPortal }),
  setPlayerCount: (playerCount) => set({ playerCount }),
  setChatFocused: (isChatFocused) => set({ isChatFocused }),
  toggleMuted: () => set((s) => ({ isMuted: !s.isMuted })),
  setObserver: (isObserver) =>
    set((s) => ({
      isObserver,
      isMuted: isObserver ? true : s.isMuted,
    })),
  setJoystickVector: (x, y) => set({ joystickVector: { x, y } }),
  addMessage: (message) =>
    set((s) => ({
      messages: [...s.messages.slice(-79), message],
    })),
  upsertRemotePlayer: (player) =>
    set((s) => ({
      remotePlayers: { ...s.remotePlayers, [player.sessionId]: player },
    })),
  removeRemotePlayer: (sessionId) =>
    set((s) => {
      const next = { ...s.remotePlayers };
      delete next[sessionId];
      return { remotePlayers: next };
    }),
  clearRemotePlayers: () => set({ remotePlayers: {} }),
}));
