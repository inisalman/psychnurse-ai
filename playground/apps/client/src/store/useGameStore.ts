import { create } from "zustand";
import {
  TILE_SIZE,
  WARD_MAP,
  type AreaSection,
  type AvatarId,
  type EscortDestinationId,
  type OpeningApproachStyle,
  type PrivacyLevel,
  type ShiftStoryStep,
} from "@playground/shared";
import type {
  SessionTranscriptTurn,
  SimDebrief,
  SimRuntimeMode,
  SpId,
} from "../services/sessionAdapter";
import {
  isMediaRecorderSupported,
  isSpeechRecognitionSupported,
  stopSpeaking,
  type SttProvider,
  type TtsProvider,
} from "../services/voiceService";

export interface StudentProfile {
  name: string;
  studentId: string;
  avatarId: AvatarId;
}

export type NurseModalTab = "cases" | "guide";

export type SpeakerKind = "preceptor" | "patient" | "narrator";

export interface DialogueChoice {
  id: string;
  label: string;
  tone?: "primary" | "secondary" | "amber";
  onSelect: () => void;
}

export interface DialogueFrame {
  speakerKind: SpeakerKind;
  speakerName: string;
  speakerRole?: string;
  text: string;
  choices?: DialogueChoice[];
}

export interface ActiveDialogue {
  id: string;
  frames: DialogueFrame[];
  frameIndex: number;
  onComplete?: () => void;
}

export interface WaypointHint {
  visible: boolean;
  angleRad: number;
  label: string;
  distanceTiles: number;
}

export interface DialogueAnchor {
  screenX: number;
  screenY: number;
  viewportW: number;
  viewportH: number;
  hasSpeaker: boolean;
}

export interface ActiveVoiceSession {
  caseId: string;
  patientName: string;
  locationLabel: string;
  activeSp: SpId;
  backendSessionId: string | null;
  backendRevision: number;
  backendLearner: string;
  runtimeMode: SimRuntimeMode;
  llmModelLabel: string | null;
  lastTurnMode: SimRuntimeMode | null;
  lastTurnLatencyS: number | null;
  clinicalNotice: string | null;
  patientLifecycle: "active" | "closing" | "closed";
  turns: SessionTranscriptTurn[];
}

export interface LatestSessionSummaryMeta {
  sp: SpId;
  runtimeMode: SimRuntimeMode;
  llmModelLabel: string | null;
  turnCount: number;
}

const defaultSpawn = WARD_MAP.spawns[0];
const initialPlayerX = defaultSpawn.tileX * TILE_SIZE + TILE_SIZE / 2;
const initialPlayerY = defaultSpawn.tileY * TILE_SIZE + TILE_SIZE / 2;

function getDefaultMinimapOpen(): boolean {
  if (typeof window === "undefined") return true;
  return window.innerWidth >= 1024;
}

function getDefaultHudPanelOpen(): boolean {
  if (typeof window === "undefined") return true;
  return window.innerWidth >= 768;
}

interface GameStoreState {
  joined: boolean;
  profile: StudentProfile | null;

  // Story Shift State Machine
  storyStep: ShiftStoryStep;
  showChapterBanner: boolean;
  escortDestination: EscortDestinationId | null;
  chosenMeetingLocation: string | null;
  openingApproach: OpeningApproachStyle | null;
  sessionTurnCount: number;
  replayNonce: number;

  // Audio & Live Voice Session
  audioEnabled: boolean;
  ttsProvider: TtsProvider;
  sttProvider: SttProvider;
  elevenLabsConfigured: boolean | null;
  elevenLabsSttConfigured: boolean | null;
  ttsNotice: string | null;
  voiceSession: ActiveVoiceSession | null;
  transcriptDrawerOpen: boolean;
  latestDebrief: SimDebrief | null;
  latestSessionMeta: LatestSessionSummaryMeta | null;

  // Spatial State
  playerPos: { x: number; y: number };
  patientPos: { x: number; y: number } | null;
  waypointHint: WaypointHint | null;
  currentSection: AreaSection;
  currentZoneId: string;
  currentZoneLabel: string;
  currentPrivacy: PrivacyLevel;
  nearNurseStation: boolean;
  nearActivePatient: boolean;
  activeCaseId: string | null;

  // Overlays & Dialogs
  activeDialogue: ActiveDialogue | null;
  dialogueAnchor: DialogueAnchor | null;
  nurseModalOpen: boolean;
  nurseModalTab: NurseModalTab;
  shiftSummaryOpen: boolean;
  hudPanelOpen: boolean;
  minimapOpen: boolean;
  controlsHintVisible: boolean;
  joystickVector: { x: number; y: number };

  setProfileAndJoin: (profile: StudentProfile) => void;
  dismissChapterBanner: () => void;
  setStoryStep: (step: ShiftStoryStep) => void;
  setEscortDestination: (dest: EscortDestinationId | null) => void;
  setChosenMeetingLocation: (location: string | null) => void;
  setOpeningApproach: (approach: OpeningApproachStyle | null) => void;
  setPatientPos: (pos: { x: number; y: number } | null) => void;
  setWaypointHint: (hint: WaypointHint | null) => void;
  setDialogueAnchor: (anchor: DialogueAnchor | null) => void;

  toggleAudioEnabled: () => void;
  selectTtsProvider: (provider: TtsProvider) => void;
  selectSttProvider: (provider: SttProvider) => void;
  setElevenLabsStatus: (
    configured: boolean,
    warning?: string | null,
    sttConfigured?: boolean,
  ) => void;
  setTtsNotice: (notice: string | null) => void;
  startVoiceSession: (params: {
    caseId: string;
    patientName: string;
    locationLabel: string;
    openingPatientLine: string;
    initialSp?: SpId;
  }) => void;
  patchVoiceSession: (patch: Partial<ActiveVoiceSession>) => void;
  appendVoiceTurn: (turn: SessionTranscriptTurn) => void;
  setLatestDebrief: (
    debrief: SimDebrief | null,
    meta?: LatestSessionSummaryMeta | null,
  ) => void;
  closeVoiceSession: () => void;
  setTranscriptDrawerOpen: (open: boolean) => void;
  toggleTranscriptDrawer: () => void;

  openDialogue: (dialogue: Omit<ActiveDialogue, "frameIndex">) => void;
  advanceDialogue: () => void;
  closeDialogue: () => void;

  updateSpatialState: (patch: {
    x: number;
    y: number;
    section: AreaSection;
    zoneId: string;
    zoneLabel: string;
    privacy: PrivacyLevel;
    nearNurseStation: boolean;
    nearActivePatient: boolean;
  }) => void;
  setActiveCase: (caseId: string | null) => void;
  openNurseModal: (tab?: NurseModalTab) => void;
  closeNurseModal: () => void;
  openShiftSummary: () => void;
  closeShiftSummary: () => void;
  resetShiftStory: () => void;

  setHudPanelOpen: (open: boolean) => void;
  toggleHudPanel: () => void;
  setMinimapOpen: (open: boolean) => void;
  toggleMinimap: () => void;
  setControlsHintVisible: (visible: boolean) => void;
  setJoystickVector: (x: number, y: number) => void;
}

export const useGameStore = create<GameStoreState>((set, get) => ({
  joined: false,
  profile: null,

  storyStep: "report_preceptor",
  showChapterBanner: false,
  escortDestination: null,
  chosenMeetingLocation: null,
  openingApproach: null,
  sessionTurnCount: 0,
  replayNonce: 0,

  audioEnabled: true,
  ttsProvider: "elevenlabs",
  sttProvider: isMediaRecorderSupported() ? "elevenlabs" : "browser",
  elevenLabsConfigured: null,
  elevenLabsSttConfigured: null,
  ttsNotice: null,
  voiceSession: null,
  transcriptDrawerOpen: false,
  latestDebrief: null,
  latestSessionMeta: null,

  playerPos: { x: initialPlayerX, y: initialPlayerY },
  patientPos: null,
  waypointHint: null,
  currentSection: "indoor",
  currentZoneId: "",
  currentZoneLabel: "Lobi Nurse Station",
  currentPrivacy: "open",
  nearNurseStation: true,
  nearActivePatient: false,
  activeCaseId: null,

  activeDialogue: null,
  dialogueAnchor: null,
  nurseModalOpen: false,
  nurseModalTab: "cases",
  shiftSummaryOpen: false,
  hudPanelOpen: getDefaultHudPanelOpen(),
  minimapOpen: getDefaultMinimapOpen(),
  controlsHintVisible: true,
  joystickVector: { x: 0, y: 0 },

  setProfileAndJoin: (profile) =>
    set({
      profile,
      joined: true,
      storyStep: "report_preceptor",
      showChapterBanner: true,
      hudPanelOpen: getDefaultHudPanelOpen(),
      minimapOpen: getDefaultMinimapOpen(),
    }),

  dismissChapterBanner: () => set({ showChapterBanner: false }),
  setStoryStep: (storyStep) => set({ storyStep }),
  setEscortDestination: (escortDestination) => set({ escortDestination }),
  setChosenMeetingLocation: (chosenMeetingLocation) =>
    set({ chosenMeetingLocation }),
  setOpeningApproach: (openingApproach) => set({ openingApproach }),

  setPatientPos: (pos) =>
    set((state) => {
      if (!pos && !state.patientPos) return state;
      if (
        pos &&
        state.patientPos &&
        Math.abs(pos.x - state.patientPos.x) < 6 &&
        Math.abs(pos.y - state.patientPos.y) < 6
      ) {
        return state;
      }
      return { patientPos: pos };
    }),

  setWaypointHint: (hint) =>
    set((state) => {
      const prev = state.waypointHint;
      if (!hint && !prev) return state;
      if (
        hint &&
        prev &&
        hint.visible === prev.visible &&
        hint.label === prev.label &&
        hint.distanceTiles === prev.distanceTiles &&
        Math.abs(hint.angleRad - prev.angleRad) < 0.08
      ) {
        return state;
      }
      return { waypointHint: hint };
    }),

  setDialogueAnchor: (anchor) =>
    set((state) => {
      const prev = state.dialogueAnchor;
      if (!anchor && !prev) return state;
      if (
        anchor &&
        prev &&
        anchor.hasSpeaker === prev.hasSpeaker &&
        Math.abs(anchor.screenX - prev.screenX) < 2 &&
        Math.abs(anchor.screenY - prev.screenY) < 2 &&
        anchor.viewportW === prev.viewportW &&
        anchor.viewportH === prev.viewportH
      ) {
        return state;
      }
      return { dialogueAnchor: anchor };
    }),

  toggleAudioEnabled: () =>
    set((s) => {
      const next = !s.audioEnabled;
      if (!next) stopSpeaking();
      return { audioEnabled: next, ttsNotice: next ? s.ttsNotice : null };
    }),

  selectTtsProvider: (provider) =>
    set({
      ttsProvider: provider,
      audioEnabled: true,
      ttsNotice: null,
    }),

  selectSttProvider: (provider) =>
    set({
      sttProvider: provider,
    }),

  setElevenLabsStatus: (
    configured,
    warning = null,
    sttConfigured = configured,
  ) =>
    set((s) => {
      const canUseServerStt = sttConfigured && isMediaRecorderSupported();
      const canUseBrowserStt = isSpeechRecognitionSupported();
      const autoSttProvider: SttProvider = canUseServerStt
        ? "elevenlabs"
        : canUseBrowserStt
          ? "browser"
          : "elevenlabs";

      return {
        elevenLabsConfigured: configured,
        elevenLabsSttConfigured: sttConfigured,
        ttsProvider:
          s.elevenLabsConfigured === null
            ? configured
              ? "elevenlabs"
              : "browser"
            : s.ttsProvider,
        sttProvider:
          s.elevenLabsSttConfigured === null ? autoSttProvider : s.sttProvider,
        ttsNotice: warning ?? s.ttsNotice,
      };
    }),

  setTtsNotice: (ttsNotice) => set({ ttsNotice }),

  startVoiceSession: ({
    caseId,
    patientName,
    locationLabel,
    openingPatientLine,
    initialSp = "SP1",
  }) => {
    stopSpeaking();
    const profile = get().profile;
    const learner =
      `${profile?.name || "Mahasiswa"}${profile?.studentId ? `-${profile.studentId}` : ""}`.slice(
        0,
        60,
      );
    set({
      activeDialogue: null,
      nurseModalOpen: false,
      shiftSummaryOpen: false,
      showChapterBanner: false,
      transcriptDrawerOpen: false,
      latestDebrief: null,
      latestSessionMeta: null,
      voiceSession: {
        caseId,
        patientName,
        locationLabel,
        activeSp: initialSp,
        backendSessionId: null,
        backendRevision: 0,
        backendLearner: learner,
        runtimeMode: "live_llm",
        llmModelLabel: null,
        lastTurnMode: null,
        lastTurnLatencyS: null,
        clinicalNotice: null,
        patientLifecycle: "active",
        turns: [
          {
            id: `turn-open-${Date.now()}`,
            speaker: "patient",
            speakerName: patientName,
            text: openingPatientLine,
            timestamp: Date.now(),
          },
        ],
      },
    });
  },

  patchVoiceSession: (patch) =>
    set((state) => {
      if (!state.voiceSession) return state;
      return {
        voiceSession: {
          ...state.voiceSession,
          ...patch,
        },
      };
    }),

  setLatestDebrief: (latestDebrief, meta) =>
    set((state) => ({
      latestDebrief,
      latestSessionMeta:
        meta !== undefined ? meta : state.latestSessionMeta,
    })),

  appendVoiceTurn: (turn) =>
    set((state) => {
      if (!state.voiceSession) return state;
      const turns = [...state.voiceSession.turns, turn];
      const studentTurns = turns.filter((t) => t.speaker === "student").length;
      return {
        sessionTurnCount: studentTurns,
        voiceSession: {
          ...state.voiceSession,
          turns,
        },
      };
    }),

  closeVoiceSession: () => {
    stopSpeaking();
    set({
      voiceSession: null,
      transcriptDrawerOpen: false,
    });
  },

  setTranscriptDrawerOpen: (transcriptDrawerOpen) =>
    set({ transcriptDrawerOpen }),
  toggleTranscriptDrawer: () =>
    set((s) => ({ transcriptDrawerOpen: !s.transcriptDrawerOpen })),

  openDialogue: (dialogue) => {
    stopSpeaking();
    set({
      activeDialogue: { ...dialogue, frameIndex: 0 },
      voiceSession: null,
      transcriptDrawerOpen: false,
      showChapterBanner: false,
      nurseModalOpen: false,
      shiftSummaryOpen: false,
    });
  },

  advanceDialogue: () => {
    const current = get().activeDialogue;
    if (!current) return;
    const frame = current.frames[current.frameIndex];
    if (frame?.choices && frame.choices.length > 0) return;

    stopSpeaking();
    if (current.frameIndex < current.frames.length - 1) {
      set({
        activeDialogue: {
          ...current,
          frameIndex: current.frameIndex + 1,
        },
      });
    } else {
      const cb = current.onComplete;
      set({ activeDialogue: null, dialogueAnchor: null });
      cb?.();
    }
  },

  closeDialogue: () => {
    stopSpeaking();
    set({ activeDialogue: null, dialogueAnchor: null });
  },

  updateSpatialState: (patch) =>
    set((state) => {
      const posMoved =
        Math.abs(state.playerPos.x - patch.x) >= 4 ||
        Math.abs(state.playerPos.y - patch.y) >= 4;
      const metaChanged =
        state.currentSection !== patch.section ||
        state.currentZoneId !== patch.zoneId ||
        state.currentZoneLabel !== patch.zoneLabel ||
        state.currentPrivacy !== patch.privacy ||
        state.nearNurseStation !== patch.nearNurseStation ||
        state.nearActivePatient !== patch.nearActivePatient;

      if (!posMoved && !metaChanged) return state;

      return {
        playerPos: posMoved ? { x: patch.x, y: patch.y } : state.playerPos,
        currentSection: patch.section,
        currentZoneId: patch.zoneId,
        currentZoneLabel: patch.zoneLabel,
        currentPrivacy: patch.privacy,
        nearNurseStation: patch.nearNurseStation,
        nearActivePatient: patch.nearActivePatient,
      };
    }),

  setActiveCase: (activeCaseId) => set({ activeCaseId }),

  openNurseModal: (tab = "cases") => {
    stopSpeaking();
    set({
      nurseModalOpen: true,
      nurseModalTab: tab,
      activeDialogue: null,
      shiftSummaryOpen: false,
      showChapterBanner: false,
    });
  },

  closeNurseModal: () => set({ nurseModalOpen: false }),

  openShiftSummary: () => {
    stopSpeaking();
    set({
      shiftSummaryOpen: true,
      activeDialogue: null,
      voiceSession: null,
      transcriptDrawerOpen: false,
      nurseModalOpen: false,
    });
  },

  closeShiftSummary: () => set({ shiftSummaryOpen: false }),

  resetShiftStory: () => {
    stopSpeaking();
    set((state) => ({
      storyStep: "report_preceptor",
      showChapterBanner: true,
      escortDestination: null,
      chosenMeetingLocation: null,
      openingApproach: null,
      sessionTurnCount: 0,
      activeCaseId: null,
      patientPos: null,
      waypointHint: null,
      activeDialogue: null,
      voiceSession: null,
      transcriptDrawerOpen: false,
      latestDebrief: null,
      latestSessionMeta: null,
      nurseModalOpen: false,
      shiftSummaryOpen: false,
      hudPanelOpen: getDefaultHudPanelOpen(),
      minimapOpen: getDefaultMinimapOpen(),
      playerPos: { x: initialPlayerX, y: initialPlayerY },
      currentSection: "indoor",
      currentZoneId: "",
      currentZoneLabel: "Lobi Nurse Station",
      currentPrivacy: "open",
      nearNurseStation: true,
      nearActivePatient: false,
      replayNonce: state.replayNonce + 1,
    }));
  },

  setHudPanelOpen: (hudPanelOpen) => set({ hudPanelOpen }),
  toggleHudPanel: () =>
    set((s) => {
      const next = !s.hudPanelOpen;
      const isNarrow =
        typeof window !== "undefined" && window.innerWidth < 640;
      return {
        hudPanelOpen: next,
        minimapOpen: next && isNarrow ? false : s.minimapOpen,
      };
    }),
  setMinimapOpen: (minimapOpen) => set({ minimapOpen }),
  toggleMinimap: () =>
    set((s) => {
      const next = !s.minimapOpen;
      const isNarrow =
        typeof window !== "undefined" && window.innerWidth < 640;
      return {
        minimapOpen: next,
        hudPanelOpen: next && isNarrow ? false : s.hudPanelOpen,
      };
    }),
  setControlsHintVisible: (controlsHintVisible) => set({ controlsHintVisible }),
  setJoystickVector: (x, y) => set({ joystickVector: { x, y } }),
}));
