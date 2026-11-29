export type MapId = "park" | "discussion_room";

export type UserRole = "mahasiswa" | "dosen";

export type Direction = "up" | "down" | "left" | "right";

export type AvatarId =
  | "student_blue"
  | "student_green"
  | "student_amber"
  | "lecturer_navy";

export interface JoinOptions {
  name: string;
  studentId?: string;
  role: UserRole;
  avatarId: AvatarId;
  mapId: MapId;
  sessionCode: string;
  spawnName?: string;
  lecturerPasscode?: string;
}

export interface MovePayload {
  x: number;
  y: number;
  direction: Direction;
  isMoving: boolean;
  zoneId: string;
}

export interface ChatPayload {
  text: string;
  scope?: "room" | "zone";
}

export interface ChatMessage {
  id: string;
  senderId: string;
  senderName: string;
  role: UserRole;
  text: string;
  mapId: MapId;
  zoneId: string;
  timestamp: number;
}

export interface VoiceStatePayload {
  isMuted: boolean;
  isSpeaking: boolean;
}

export interface ObserverTogglePayload {
  isObserver: boolean;
  listenZoneId: string;
}

export interface SpawnPoint {
  name: string;
  tileX: number;
  tileY: number;
}

export interface PortalDefinition {
  id: string;
  label: string;
  tileX: number;
  tileY: number;
  widthTiles: number;
  heightTiles: number;
  targetMap: MapId;
  targetSpawn: string;
}

export interface AudioZoneDefinition {
  zoneId: string;
  label: string;
  tileX: number;
  tileY: number;
  widthTiles: number;
  heightTiles: number;
}

export interface MapDefinition {
  id: MapId;
  title: string;
  subtitle: string;
  width: number;
  height: number;
  ground: number[][];
  collision: number[][];
  spawns: SpawnPoint[];
  portals: PortalDefinition[];
  audioZones: AudioZoneDefinition[];
}

export interface ParticipantLog {
  sessionId: string;
  name: string;
  studentId: string;
  role: UserRole;
  joinedAt: number;
  leftAt: number | null;
  lastMapId: MapId;
  lastZoneId: string;
  messageCount: number;
  totalSpeakingSeconds: number;
}

export interface SessionExport {
  sessionCode: string;
  exportedAt: string;
  participants: ParticipantLog[];
  messages: ChatMessage[];
}
