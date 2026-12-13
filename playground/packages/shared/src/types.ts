export type MapId = "ward";

export type AreaSection = "indoor" | "outdoor";

export type PrivacyLevel = "open" | "semi_private" | "private";

export type UserRole = "mahasiswa" | "dosen";

export type Direction = "up" | "down" | "left" | "right";

export type AvatarId =
  | "nurse_blue"
  | "nurse_teal"
  | "nurse_white";

export type CaseStatus = "available" | "coming_soon";

export type PatientVoiceCharacter = "patient" | "patient_ardi" | "patient_sari";

export interface WardCaseStoryBeats {
  handoverHint: string;
  reminderHint: string;
  observationLine: string;
  calmGreetingTemplate: string;
  directGreetingLabel: string;
  directPushbackLine: string;
  directRecoveryLabel: string;
  calmReplyLine: string;
  directRecoveredReplyLine: string;
  stayLocationChoiceLabel: string;
  stayLocationOpeningLine: string;
  closingPatientLine: string;
  afterSessionLine: string;
  afterSessionReplyLabel: string;
}

export interface WardCaseSpSummary {
  spId: string;
  label: string;
  summary: string;
}

export interface WardCaseDefinition {
  id: string;
  diagnosisId?: string;
  backendProfileId?: string;
  diagnosisCode: string;
  diagnosisLabel: string;
  status: CaseStatus;
  patientName: string | null;
  patientAge: number | null;
  patientGender: string | null;
  salutation?: string;
  portraitUrl?: string;
  spriteKey?: string;
  voiceCharacter?: PatientVoiceCharacter;
  ambientBubble?: string;
  activeSpLabel: string;
  locationHint: string;
  npcSpawn?: {
    tileX: number;
    tileY: number;
    section?: AreaSection;
    areaLabel: string;
  };
  handoverSummary?: string;
  approachNotes?: string[];
  spGoals?: string[];
  spRoadmap?: WardCaseSpSummary[];
  clinicalBoundaries?: string[];
  sourceNote?: string;
  storyBeats?: WardCaseStoryBeats;
}

export interface ZoneGuidanceItem {
  id: string;
  title: string;
  areaLabel: string;
  privacyLabel: string;
  description: string;
}

export interface InteractablePoint {
  id: "nurse_station";
  label: string;
  actionLabel: string;
  tileX: number;
  tileY: number;
  widthTiles: number;
  heightTiles: number;
}

export interface SpawnPoint {
  name: string;
  tileX: number;
  tileY: number;
}

export interface AudioZoneDefinition {
  zoneId: string;
  label: string;
  shortLabel: string;
  section: AreaSection;
  privacy: PrivacyLevel;
  tileX: number;
  tileY: number;
  widthTiles: number;
  heightTiles: number;
}

export interface MultiTileProp {
  id: string;
  kind:
    | "nurse_counter"
    | "case_board"
    | "whiteboard"
    | "tak_table"
    | "counseling_set"
    | "gazebo_roof"
    | "fountain"
    | "bench"
    | "tree"
    | "potted_plant"
    | "waiting_bench";
  tileX: number;
  tileY: number;
  widthTiles: number;
  heightTiles: number;
  layer: "decor" | "object" | "foreground";
  zoneId?: string;
}

export interface MapDefinition {
  id: MapId;
  title: string;
  subtitle: string;
  width: number;
  height: number;
  indoorMaxRow: number;
  ground: number[][];
  collision: number[][];
  spawns: SpawnPoint[];
  audioZones: AudioZoneDefinition[];
  interactables: InteractablePoint[];
  props: MultiTileProp[];
}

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
