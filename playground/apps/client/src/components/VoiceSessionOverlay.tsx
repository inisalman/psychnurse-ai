import { useEffect, useRef, useState, type FormEvent } from "react";
import { AVATAR_PRESETS, getWardCaseById } from "@playground/shared";
import { useGameStore } from "../store/useGameStore";
import {
  getSpOptionsForCase,
  livePsychNurseAdapter,
  type SpId,
} from "../services/sessionAdapter";
import {
  createIndonesianRecognizer,
  isMediaRecorderSupported,
  isSpeechRecognitionSupported,
  speakIndonesian,
  stopSpeaking,
  type SttController,
  type SttProvider,
  type TtsProvider,
  type VoiceCharacter,
} from "../services/voiceService";
import { finishVoiceSessionWithClosingBeat } from "../story/shiftDialogues";
import {
  AlertNoticeIcon,
  MicrophoneIcon,
  ReplayAudioIcon,
  SendArrowIcon,
  SpeakerOffIcon,
  SpeakerOnIcon,
  StopSquareIcon,
  TranscriptListIcon,
} from "./Icons";

type VoiceTurnPhase =
  | "patient_speaking"
  | "student_turn"
  | "student_starting_mic"
  | "student_recording"
  | "student_transcribing"
  | "patient_thinking";

function formatRecordingDuration(totalSeconds: number): string {
  const mins = Math.floor(totalSeconds / 60);
  const secs = totalSeconds % 60;
  return `${mins}:${String(secs).padStart(2, "0")}`;
}

export function VoiceSessionOverlay() {
  const voiceSession = useGameStore((s) => s.voiceSession);
  const profile = useGameStore((s) => s.profile);
  const audioEnabled = useGameStore((s) => s.audioEnabled);
  const ttsProvider = useGameStore((s) => s.ttsProvider);
  const sttProvider = useGameStore((s) => s.sttProvider);
  const elevenLabsSttConfigured = useGameStore(
    (s) => s.elevenLabsSttConfigured,
  );
  const ttsNotice = useGameStore((s) => s.ttsNotice);
  const transcriptDrawerOpen = useGameStore((s) => s.transcriptDrawerOpen);
  const toggleAudioEnabled = useGameStore((s) => s.toggleAudioEnabled);
  const selectTtsProvider = useGameStore((s) => s.selectTtsProvider);
  const selectSttProvider = useGameStore((s) => s.selectSttProvider);
  const setTtsNotice = useGameStore((s) => s.setTtsNotice);
  const toggleTranscriptDrawer = useGameStore((s) => s.toggleTranscriptDrawer);
  const appendVoiceTurn = useGameStore((s) => s.appendVoiceTurn);
  const patchVoiceSession = useGameStore((s) => s.patchVoiceSession);
  const setLatestDebrief = useGameStore((s) => s.setLatestDebrief);

  const [draft, setDraft] = useState("");
  const [draftFromVoice, setDraftFromVoice] = useState(false);
  const [phase, setPhase] = useState<VoiceTurnPhase>("patient_speaking");
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const [voiceNotice, setVoiceNotice] = useState<string | null>(null);
  const [isLoadingAudio, setIsLoadingAudio] = useState(false);
  const [isSpeakingAudio, setIsSpeakingAudio] = useState(false);
  const [inputFocused, setInputFocused] = useState(false);
  const [isConnectingSim, setIsConnectingSim] = useState(false);
  const [isSwitchingSp, setIsSwitchingSp] = useState(false);
  const [isClosingSession, setIsClosingSession] = useState(false);

  const recognizerRef = useRef<SttController | null>(null);
  const failedSttProvidersRef = useRef<Set<SttProvider>>(new Set());
  const lastSpokenTurnIdRef = useRef<string | null>(null);
  const initializedKeyRef = useRef<string | null>(null);
  const initPromiseRef = useRef<Promise<void> | null>(null);

  const mediaRecorderSupported = isMediaRecorderSupported();
  const browserSttSupported = isSpeechRecognitionSupported();
  const canUseServerStt =
    elevenLabsSttConfigured !== false && mediaRecorderSupported;
  const effectiveSttProvider: SttProvider =
    sttProvider === "elevenlabs" && canUseServerStt
      ? "elevenlabs"
      : browserSttSupported
        ? "browser"
        : canUseServerStt
          ? "elevenlabs"
          : "browser";
  const sttSupported =
    effectiveSttProvider === "elevenlabs"
      ? canUseServerStt
      : browserSttSupported;
  const canSwitchStt = canUseServerStt && browserSttSupported;
  const studentPreset =
    AVATAR_PRESETS.find((p) => p.id === profile?.avatarId) ?? AVATAR_PRESETS[0];
  const activeWardCase = getWardCaseById(voiceSession?.caseId ?? null);
  const patientPortraitUrl =
    activeWardCase?.portraitUrl || "/assets/portraits/ardi.png";
  const patientVoiceChar: VoiceCharacter =
    activeWardCase?.voiceCharacter || "patient_ardi";
  const spOptions = getSpOptionsForCase(voiceSession?.caseId ?? null);

  const openingTurnId = voiceSession?.turns[0]?.id ?? null;

  // Buat sesi live di backend PsychNurse AI segera saat overlay percakapan dibuka
  useEffect(() => {
    if (!voiceSession || !openingTurnId) {
      initializedKeyRef.current = null;
      initPromiseRef.current = null;
      return;
    }
    if (voiceSession.backendSessionId || initializedKeyRef.current === openingTurnId) {
      return;
    }

    initializedKeyRef.current = openingTurnId;
    let cancelled = false;
    setIsConnectingSim(true);

    const run = (async () => {
      const wardCase = getWardCaseById(voiceSession.caseId);
      const created = await livePsychNurseAdapter.createSession({
        studentName: profile?.name,
        studentId: profile?.studentId,
        sp: voiceSession.activeSp,
        caseId: voiceSession.caseId,
        profileId: wardCase?.backendProfileId,
      });
      if (cancelled) return;
      setIsConnectingSim(false);
      if (created.ok && created.sessionId) {
        useGameStore.getState().patchVoiceSession({
          backendSessionId: created.sessionId,
          backendRevision: created.revision,
          backendLearner: created.learner,
          activeSp: created.sp,
          runtimeMode: created.runtimeMode,
          llmModelLabel: created.llmModelLabel,
          patientLifecycle: created.lifecycle,
          clinicalNotice: null,
        });
      } else {
        useGameStore.getState().patchVoiceSession({
          runtimeMode: "preview_local",
          llmModelLabel: null,
        });
      }
    })();

    initPromiseRef.current = run;
    return () => {
      cancelled = true;
    };
  }, [voiceSession, openingTurnId, profile?.name, profile?.studentId]);

  const latestPatientTurn = voiceSession
    ? [...voiceSession.turns].reverse().find((t) => t.speaker === "patient") ??
      null
    : null;

  // Bacakan jawaban pasien terbaru otomatis saat giliran Ardi (default ElevenLabs)
  useEffect(() => {
    if (!voiceSession || !latestPatientTurn) return;
    if (lastSpokenTurnIdRef.current === latestPatientTurn.id) return;
    lastSpokenTurnIdRef.current = latestPatientTurn.id;

    if (audioEnabled) {
      setPhase("patient_speaking");
      setTtsNotice(null);
      speakIndonesian(latestPatientTurn.text, patientVoiceChar, {
        provider: ttsProvider,
        onLoading: () => {
          setIsLoadingAudio(true);
          setIsSpeakingAudio(false);
        },
        onStart: () => {
          setIsLoadingAudio(false);
          setIsSpeakingAudio(true);
        },
        onEnd: () => {
          setIsLoadingAudio(false);
          setIsSpeakingAudio(false);
          setPhase((prev) =>
            prev === "patient_speaking" ? "student_turn" : prev,
          );
        },
        onFallback: (reason) => {
          setIsLoadingAudio(false);
          setTtsNotice(reason);
        },
      });
    } else {
      setIsLoadingAudio(false);
      setIsSpeakingAudio(false);
      setPhase("student_turn");
    }
  }, [voiceSession, latestPatientTurn, audioEnabled, ttsProvider, patientVoiceChar, setTtsNotice]);

  useEffect(() => {
    if (!openingTurnId) {
      recognizerRef.current?.abort();
      setVoiceNotice(null);
      setDraft("");
      setDraftFromVoice(false);
    }
  }, [openingTurnId]);

  useEffect(() => {
    if (phase !== "student_recording") {
      setRecordingSeconds(0);
      return;
    }
    setRecordingSeconds(0);
    const started = Date.now();
    const timer = window.setInterval(() => {
      setRecordingSeconds(Math.floor((Date.now() - started) / 1000));
    }, 250);
    return () => window.clearInterval(timer);
  }, [phase]);

  useEffect(() => {
    return () => {
      recognizerRef.current?.abort();
      stopSpeaking();
    };
  }, []);

  if (!voiceSession) return null;

  const isClosed = voiceSession.patientLifecycle === "closed";
  const activeSpMeta =
    spOptions.find((item) => item.id === voiceSession.activeSp) ?? spOptions[0];

  const isMicBusy =
    phase === "student_starting_mic" ||
    phase === "student_recording" ||
    phase === "student_transcribing";

  const studentActive =
    isMicBusy ||
    inputFocused ||
    draft.trim().length > 0 ||
    phase === "student_turn";
  const patientActive =
    phase === "patient_thinking" ||
    phase === "patient_speaking" ||
    !studentActive;

  const ribbonOnLeft = studentActive && !patientActive;

  const handleSwitchSttProvider = (nextProvider: SttProvider) => {
    if (isMicBusy) {
      recognizerRef.current?.abort();
      setPhase("student_turn");
    }
    recognizerRef.current = null;
    failedSttProvidersRef.current.delete(nextProvider);
    setVoiceNotice(null);
    selectSttProvider(nextProvider);
  };

  const handleToggleRecord = () => {
    if (
      !sttSupported ||
      isClosed ||
      phase === "patient_thinking" ||
      phase === "student_starting_mic" ||
      phase === "student_transcribing"
    ) {
      return;
    }
    setVoiceNotice(null);

    if (phase === "student_recording") {
      if (recognizerRef.current) {
        recognizerRef.current.stop();
      } else {
        setPhase("student_turn");
      }
      return;
    }

    stopSpeaking();
    setIsLoadingAudio(false);
    setIsSpeakingAudio(false);

    if (
      !recognizerRef.current ||
      recognizerRef.current.provider !== effectiveSttProvider
    ) {
      recognizerRef.current?.abort();
      recognizerRef.current = createIndonesianRecognizer(
        {
          onStarting: () => {
            setPhase("student_starting_mic");
            setVoiceNotice(null);
          },
          onStart: () => {
            setPhase("student_recording");
            setVoiceNotice(null);
          },
          onTranscribing: () => {
            setPhase("student_transcribing");
            setVoiceNotice(null);
          },
          onTranscript: (text) => {
            setDraft(text);
            setDraftFromVoice(true);
          },
          onError: (info) => {
            if (info.fallbackRecommended) {
              failedSttProvidersRef.current.add(info.provider);
              const altProvider: SttProvider =
                info.provider === "elevenlabs" ? "browser" : "elevenlabs";
              const altAvailable =
                altProvider === "elevenlabs"
                  ? canUseServerStt
                  : browserSttSupported;

              if (
                altAvailable &&
                !failedSttProvidersRef.current.has(altProvider)
              ) {
                recognizerRef.current = null;
                selectSttProvider(altProvider);
                const altLabel =
                  altProvider === "elevenlabs"
                    ? "ElevenLabs Scribe"
                    : "Browser STT";
                setVoiceNotice(
                  `${info.message} Mode rekam dialihkan otomatis ke ${altLabel}. Klik Rekam lagi untuk mencoba.`,
                );
                setPhase("student_turn");
                return;
              }
            }

            setVoiceNotice(info.message);
            setPhase("student_turn");
          },
          onEnd: () => {
            setPhase((prev) =>
              prev === "student_starting_mic" ||
              prev === "student_recording" ||
              prev === "student_transcribing"
                ? "student_turn"
                : prev,
            );
          },
        },
        { provider: effectiveSttProvider },
      );
    }

    recognizerRef.current?.start();
  };

  const handleSwitchSp = async (nextSp: SpId) => {
    if (
      nextSp === voiceSession.activeSp ||
      phase === "patient_thinking" ||
      isMicBusy ||
      isSwitchingSp ||
      isClosed
    ) {
      return;
    }

    setIsSwitchingSp(true);
    setVoiceNotice(null);
    if (initPromiseRef.current) {
      await initPromiseRef.current;
    }

    const latest = useGameStore.getState().voiceSession;
    if (!latest) {
      setIsSwitchingSp(false);
      return;
    }

    if (!latest.backendSessionId) {
      patchVoiceSession({ activeSp: nextSp, clinicalNotice: null });
      setIsSwitchingSp(false);
      return;
    }

    const switched = await livePsychNurseAdapter.switchSp({
      sessionId: latest.backendSessionId,
      learner: latest.backendLearner,
      revision: latest.backendRevision,
      sp: nextSp,
    });
    setIsSwitchingSp(false);

    if (switched.ok) {
      patchVoiceSession({
        activeSp: switched.sp ?? nextSp,
        backendRevision: switched.revision ?? latest.backendRevision,
        patientLifecycle: switched.lifecycle ?? latest.patientLifecycle,
        clinicalNotice: null,
      });
    } else {
      patchVoiceSession({
        clinicalNotice:
          switched.error || `Gagal berpindah ke ${nextSp}. Silakan coba lagi.`,
      });
    }
  };

  const handleSendTurn = async (e?: FormEvent) => {
    e?.preventDefault();
    const cleaned = draft.trim();
    if (
      !cleaned ||
      phase === "patient_thinking" ||
      phase === "student_starting_mic" ||
      phase === "student_transcribing" ||
      isClosed
    ) {
      return;
    }

    if (phase === "student_recording") {
      recognizerRef.current?.abort();
    }

    const studentName = profile?.name || "Mahasiswa";
    const wasVoice = draftFromVoice;
    setDraft("");
    setDraftFromVoice(false);
    setInputFocused(false);
    setVoiceNotice(null);
    patchVoiceSession({ clinicalNotice: null });
    setPhase("patient_thinking");

    if (initPromiseRef.current) {
      await initPromiseRef.current;
    }

    const currentSession = useGameStore.getState().voiceSession;
    if (!currentSession) return;

    const studentTurn = {
      id: `turn-student-${Date.now()}`,
      speaker: "student" as const,
      speakerName: studentName,
      text: cleaned,
      timestamp: Date.now(),
      viaVoice: wasVoice,
    };

    const result = await livePsychNurseAdapter.sendStudentTurn({
      sessionId: currentSession.backendSessionId,
      learner: currentSession.backendLearner,
      revision: currentSession.backendRevision,
      caseId: currentSession.caseId,
      locationLabel: currentSession.locationLabel,
      studentName,
      studentText: cleaned,
      history: [...currentSession.turns, studentTurn],
    });

    if (result.reviewRequired || !result.replyText) {
      // Guardrail klinis / review_required: jangan catat sebagai respons pasien & jangan bacakan TTS
      setDraft(cleaned);
      patchVoiceSession({
        backendRevision: result.revision ?? currentSession.backendRevision,
        patientLifecycle: result.lifecycle ?? currentSession.patientLifecycle,
        clinicalNotice:
          result.notice ||
          "Ucapan memerlukan peninjauan klinis sebelum dapat dilanjutkan.",
      });
      setPhase("student_turn");
      return;
    }

    appendVoiceTurn(studentTurn);
    appendVoiceTurn({
      id: `turn-patient-${Date.now()}`,
      speaker: "patient",
      speakerName: currentSession.patientName,
      text: result.replyText,
      timestamp: Date.now(),
      runtimeMode: result.mode,
      routing: result.routing ?? undefined,
    });

    const nextSp = result.sp ?? currentSession.activeSp;
    const nextLifecycle = result.lifecycle ?? currentSession.patientLifecycle;
    const nextRuntimeMode =
      result.mode === "preview_local"
        ? "preview_local"
        : currentSession.runtimeMode;

    patchVoiceSession({
      backendRevision: result.revision ?? currentSession.backendRevision,
      activeSp: nextSp,
      runtimeMode: nextRuntimeMode,
      lastTurnMode: result.mode,
      lastTurnLatencyS: result.rewriteMeta?.latency_s ?? null,
      patientLifecycle: nextLifecycle,
      clinicalNotice: result.notice ?? null,
    });

    if (result.debrief) {
      const updated = useGameStore.getState().voiceSession;
      const studentCount = updated
        ? updated.turns.filter((t) => t.speaker === "student").length
        : 0;
      setLatestDebrief(result.debrief, {
        sp: nextSp,
        runtimeMode: nextRuntimeMode,
        llmModelLabel: currentSession.llmModelLabel,
        turnCount: studentCount,
      });
    }
  };

  const handleReplayPatientAudio = (overrideProvider?: TtsProvider) => {
    if (!latestPatientTurn) return;
    const activeProvider = overrideProvider ?? ttsProvider;
    setPhase("patient_speaking");
    setTtsNotice(null);
    speakIndonesian(latestPatientTurn.text, patientVoiceChar, {
      provider: activeProvider,
      onLoading: () => {
        setIsLoadingAudio(true);
        setIsSpeakingAudio(false);
      },
      onStart: () => {
        setIsLoadingAudio(false);
        setIsSpeakingAudio(true);
      },
      onEnd: () => {
        setIsLoadingAudio(false);
        setIsSpeakingAudio(false);
        setPhase("student_turn");
      },
      onFallback: (reason) => {
        setIsLoadingAudio(false);
        setTtsNotice(reason);
      },
    });
  };

  const handleSelectProvider = (nextProvider: TtsProvider) => {
    selectTtsProvider(nextProvider);
    if (latestPatientTurn && phase !== "patient_thinking") {
      handleReplayPatientAudio(nextProvider);
    }
  };

  const handleCloseSession = async () => {
    if (isClosingSession) return;
    setIsClosingSession(true);
    recognizerRef.current?.abort();
    stopSpeaking();

    if (initPromiseRef.current) {
      await initPromiseRef.current;
    }

    const state = useGameStore.getState();
    const current = state.voiceSession;
    if (current?.backendSessionId && !state.latestDebrief) {
      const closed = await livePsychNurseAdapter.closeSession({
        sessionId: current.backendSessionId,
        learner: current.backendLearner,
        revision: current.backendRevision,
      });
      if (closed.debrief) {
        const studentCount = current.turns.filter(
          (t) => t.speaker === "student",
        ).length;
        setLatestDebrief(closed.debrief, {
          sp: current.activeSp,
          runtimeMode: current.runtimeMode,
          llmModelLabel: current.llmModelLabel,
          turnCount: studentCount,
        });
      }
    }

    setIsClosingSession(false);
    finishVoiceSessionWithClosingBeat();
  };

  const statusBadge = (() => {
    if (isConnectingSim) {
      return {
        label: "Menghubungkan AI Pasien...",
        className: "border-[#CBD9E2] bg-white text-[#415A6B]",
        dotClass: "bg-[#F59E0B]",
      };
    }
    if (voiceSession.runtimeMode === "live_llm") {
      const suffix =
        voiceSession.lastTurnMode === "rules_guardrail"
          ? " · Guardrail"
          : voiceSession.lastTurnLatencyS != null
            ? ` · ${voiceSession.lastTurnLatencyS.toFixed(1)}s`
            : "";
      return {
        label: `Live AI Pasien${suffix}`,
        className: "border-[#0D7377]/35 bg-[#E6F4F4] text-[#0A5B5E]",
        dotClass: "bg-[#16A34A]",
      };
    }
    if (voiceSession.runtimeMode === "rules_guardrail") {
      return {
        label: "Guardrail Klinis (Rules)",
        className: "border-[#1E6F9F]/35 bg-[#E8F4FA] text-[#155275]",
        dotClass: "bg-[#1E6F9F]",
      };
    }
    return {
      label: "Pratinjau Offline",
      className: "border-[#F59E0B]/40 bg-[#FEF3C7] text-[#92400E]",
      dotClass: "bg-[#B45309]",
    };
  })();

  return (
    <div
      role="dialog"
      aria-modal="false"
      aria-label={`Sesi Percakapan Suara dengan ${voiceSession.patientName}`}
      className="pointer-events-none fixed inset-x-0 bottom-0 z-40"
    >
      <div className="relative mx-auto w-full">
        {/* === MOBILE (< 640px): 1 Bust Pembicara Aktif Saja === */}
        {ribbonOnLeft ? (
          <img
            src={studentPreset.portraitUrl}
            alt={`Potret ${profile?.name || "Mahasiswa"}`}
            className="pointer-events-none absolute bottom-full left-2 z-20 h-32 w-auto select-none object-contain drop-shadow-[0_4px_10px_rgba(15,36,48,0.22)] sm:hidden"
          />
        ) : (
          <div className="pointer-events-none absolute bottom-full right-2 z-20 sm:hidden">
            <img
              src={patientPortraitUrl}
              alt={`Potret ${voiceSession.patientName}`}
              className="h-32 w-auto -scale-x-100 select-none object-contain drop-shadow-[0_4px_10px_rgba(15,36,48,0.22)]"
            />
          </div>
        )}

        {/* === DESKTOP & TABLET (>= 640px): Dual-Side Stage (Kiri = Mahasiswa, Kanan = Pasien) === */}
        <div
          className={`pointer-events-none absolute bottom-0 left-2 hidden origin-bottom-left transition-all duration-200 sm:block md:left-4 lg:left-6 ${
            ribbonOnLeft
              ? "z-30 scale-100 brightness-100 saturate-100"
              : "z-20 scale-[0.94] brightness-[0.78] saturate-[0.72]"
          }`}
        >
          <img
            src={studentPreset.portraitUrl}
            alt={`Potret ${profile?.name || "Mahasiswa"}`}
            className="w-auto select-none object-contain drop-shadow-[0_6px_16px_rgba(15,36,48,0.24)] sm:h-56 md:h-68 lg:h-76"
          />
        </div>

        <div
          className={`pointer-events-none absolute bottom-0 right-2 hidden origin-bottom-right transition-all duration-200 sm:block md:right-4 lg:right-6 ${
            !ribbonOnLeft
              ? "z-30 scale-100 brightness-100 saturate-100"
              : "z-20 scale-[0.94] brightness-[0.78] saturate-[0.72]"
          }`}
        >
          <img
            src={patientPortraitUrl}
            alt={`Potret ${voiceSession.patientName}`}
            className="w-auto -scale-x-100 select-none object-contain drop-shadow-[0_6px_16px_rgba(15,36,48,0.24)] sm:h-56 md:h-68 lg:h-76"
          />
        </div>

        {/* Angled Nameplate Ribbon Aktif (berpindah mulus kiri <-> kanan sesuai giliran bicara) */}
        <div
          className={`pointer-events-auto absolute bottom-full z-20 flex items-center gap-2 py-1.5 shadow-[0_-2px_10px_rgba(15,36,48,0.12)] ${
            ribbonOnLeft
              ? "left-[112px] bg-[#1E6F9F] pl-4 pr-7 text-white sm:left-[210px] md:left-[262px] lg:left-[318px]"
              : "right-[112px] bg-[#B45309] pl-7 pr-4 text-white sm:right-[210px] md:right-[262px] lg:right-[318px]"
          }`}
          style={{
            clipPath: ribbonOnLeft
              ? "polygon(0 0, calc(100% - 16px) 0, 100% 100%, 0 100%)"
              : "polygon(16px 0, 100% 0, 100% 100%, 0 100%)",
          }}
        >
          <span className="text-xs font-bold tracking-wide sm:text-sm">
            {ribbonOnLeft ? profile?.name || "Mahasiswa" : voiceSession.patientName}
          </span>
          <span className="hidden border-l border-white/35 pl-2 text-[11px] font-medium text-white/95 md:inline">
            {ribbonOnLeft
              ? phase === "student_starting_mic"
                ? "Menyiapkan Mikrofon..."
                : phase === "student_recording"
                  ? `Sedang Merekam (${formatRecordingDuration(recordingSeconds)})`
                  : phase === "student_transcribing"
                    ? "Mentranskripsi Suara..."
                    : `Giliran Mahasiswa · ${voiceSession.activeSp}`
              : phase === "patient_thinking"
                ? "Menyimak..."
                : `Pasien Simulasi · ${activeSpMeta.title}`}
          </span>
        </div>

        {/* Full-Width Clinical Voice Conversation Bar */}
        <div
          style={{
            paddingBottom: "calc(0.9rem + env(safe-area-inset-bottom, 0px))",
          }}
          className={`pointer-events-auto relative z-10 w-full border-t-[3px] bg-[#FAFDFE]/97 pt-3 text-[#0F2430] shadow-[0_-8px_28px_rgba(15,36,48,0.16)] transition-colors ${
            ribbonOnLeft ? "border-[#1E6F9F]" : "border-[#B45309]"
          } px-4 sm:px-[216px] md:px-[270px] lg:px-[326px]`}
        >
          <div className="mx-auto max-w-3xl space-y-2.5">
            {/* Baris Metadata Sesi, SP1–SP4 Switcher & Kontrol Suara ElevenLabs */}
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="rounded bg-[#FEF3C7] px-2 py-0.5 text-[11px] font-semibold text-[#92400E]">
                  {voiceSession.locationLabel}
                </span>

                <span
                  title={
                    voiceSession.llmModelLabel
                      ? `Model aktif: ${voiceSession.llmModelLabel}`
                      : undefined
                  }
                  className={`inline-flex items-center gap-1.5 rounded border px-2 py-0.5 text-[11px] font-semibold ${statusBadge.className}`}
                >
                  <span
                    className={`h-1.5 w-1.5 rounded-full ${statusBadge.dotClass}`}
                  />
                  <span>{statusBadge.label}</span>
                </span>

                <div
                  role="group"
                  aria-label="Pilih stasiun SP1 sampai SP4"
                  className="inline-flex min-h-8 overflow-hidden rounded-md border border-[#CBD9E2] bg-white"
                >
                  {spOptions.map((opt, idx) => {
                    const active = voiceSession.activeSp === opt.id;
                    return (
                      <button
                        key={opt.id}
                        type="button"
                        title={`${opt.shortLabel}: ${opt.title}`}
                        disabled={
                          phase === "patient_thinking" ||
                          isSwitchingSp ||
                          isClosed
                        }
                        onClick={() => void handleSwitchSp(opt.id)}
                        aria-pressed={active}
                        className={`px-2 py-1 text-[11px] font-semibold transition-colors disabled:opacity-50 ${
                          idx > 0 ? "border-l border-[#CBD9E2]" : ""
                        } ${
                          active
                            ? "bg-[#0D7377] text-white"
                            : "bg-white text-[#415A6B] hover:bg-[#F4F8FA] hover:text-[#0F2430]"
                        }`}
                      >
                        {opt.shortLabel}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  onClick={toggleAudioEnabled}
                  aria-pressed={audioEnabled}
                  className={`inline-flex min-h-9 items-center gap-1.5 rounded-md border px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                    audioEnabled
                      ? "border-[#0D7377]/40 bg-[#E6F4F4] text-[#0A5B5E] hover:bg-[#D2EDED]"
                      : "border-[#CBD9E2] bg-white text-[#415A6B] hover:bg-[#F4F8FA]"
                  }`}
                >
                  {audioEnabled ? (
                    <SpeakerOnIcon className="h-3.5 w-3.5" />
                  ) : (
                    <SpeakerOffIcon className="h-3.5 w-3.5" />
                  )}
                  <span className="hidden sm:inline">
                    {audioEnabled ? "Audio ON" : "Audio OFF"}
                  </span>
                </button>

                <div
                  role="group"
                  aria-label="Pilih mesin suara pasien"
                  className="inline-flex min-h-9 overflow-hidden rounded-md border border-[#CBD9E2] bg-white"
                >
                  <button
                    type="button"
                    onClick={() => handleSelectProvider("elevenlabs")}
                    aria-pressed={ttsProvider === "elevenlabs"}
                    className={`px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                      ttsProvider === "elevenlabs"
                        ? "bg-[#0D7377] text-white"
                        : "bg-white text-[#415A6B] hover:bg-[#F4F8FA] hover:text-[#0F2430]"
                    }`}
                  >
                    ElevenLabs
                  </button>
                  <button
                    type="button"
                    onClick={() => handleSelectProvider("browser")}
                    aria-pressed={ttsProvider === "browser"}
                    className={`border-l border-[#CBD9E2] px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                      ttsProvider === "browser"
                        ? "bg-[#0D7377] text-white"
                        : "bg-white text-[#415A6B] hover:bg-[#F4F8FA] hover:text-[#0F2430]"
                    }`}
                  >
                    Browser
                  </button>
                </div>

                <button
                  type="button"
                  onClick={toggleTranscriptDrawer}
                  aria-expanded={transcriptDrawerOpen}
                  className={`inline-flex min-h-9 items-center gap-1.5 rounded-md border px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                    transcriptDrawerOpen
                      ? "border-[#0D7377] bg-[#E6F4F4] text-[#0A5B5E]"
                      : "border-[#7A94A6] bg-white text-[#0F2430] hover:bg-[#F4F8FA]"
                  }`}
                >
                  <TranscriptListIcon className="h-3.5 w-3.5 text-[#0D7377]" />
                  <span>Transkrip ({voiceSession.turns.length})</span>
                </button>

                <button
                  type="button"
                  disabled={isClosingSession}
                  onClick={() => void handleCloseSession()}
                  className="inline-flex min-h-9 items-center rounded-md border border-[#7A94A6] bg-white px-2.5 py-1 text-[11px] font-semibold text-[#0F2430] transition-colors hover:border-[#991B1B] hover:bg-[#FEE2E2] hover:text-[#991B1B] disabled:opacity-50"
                >
                  {isClosingSession ? "Menyusun Debrief..." : "Tutup Sesi"}
                </button>
              </div>
            </div>

            {/* Area Ucapan Terbaru Pasien (Subtitle JRPG) */}
            <div className="rounded-lg border border-[#CBD9E2] bg-white px-3.5 py-2.5">
              {phase === "patient_thinking" ? (
                <p className="text-sm italic text-[#415A6B]">
                  {voiceSession.patientName} sedang menyimak ucapan Anda dan
                  menyiapkan jawaban...
                </p>
              ) : (
                <div className="flex items-start justify-between gap-2">
                  <p className="text-[14px] font-medium leading-relaxed text-[#0F2430] sm:text-[15px]">
                    {latestPatientTurn?.text}
                  </p>
                  <button
                    type="button"
                    onClick={() => handleReplayPatientAudio()}
                    aria-label="Putar ulang suara pasien"
                    className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md border border-[#CBD9E2] bg-[#F4F8FA] text-[#0D7377] transition-colors hover:bg-[#E6F4F4]"
                  >
                    <ReplayAudioIcon className="h-4 w-4" />
                  </button>
                </div>
              )}
              {isLoadingAudio && (
                <p className="mt-1 text-[11px] font-semibold text-[#0A5B5E]">
                  Memuat suara {voiceSession.patientName} (ElevenLabs)...
                </p>
              )}
              {!isLoadingAudio && isSpeakingAudio && (
                <p className="mt-1 text-[11px] font-semibold text-[#0A5B5E]">
                  Memutar suara {voiceSession.patientName} (
                  {ttsProvider === "elevenlabs" ? "ElevenLabs" : "Browser"})...
                </p>
              )}
              {ttsNotice && (
                <p
                  role="status"
                  className="mt-1.5 rounded-md border border-[#F59E0B]/40 bg-[#FEF3C7] px-2.5 py-1 text-[11px] font-medium text-[#92400E]"
                >
                  {ttsNotice}
                </p>
              )}
            </div>

            {/* Banner Guardrail Klinis / Lifecycle Sesi */}
            {voiceSession.clinicalNotice && (
              <div
                role="alert"
                className="flex items-start gap-2 rounded-lg border border-[#F59E0B]/50 bg-[#FEF3C7] px-3 py-2 text-xs text-[#92400E]"
              >
                <AlertNoticeIcon className="mt-0.5 h-4 w-4 shrink-0" />
                <div>
                  <span className="font-bold">Guardrail Klinis: </span>
                  <span>{voiceSession.clinicalNotice}</span>
                </div>
              </div>
            )}

            {voiceSession.patientLifecycle === "closing" && (
              <div
                role="status"
                className="rounded-lg border border-[#1E6F9F]/30 bg-[#E8F4FA] px-3 py-1.5 text-xs font-medium text-[#155275]"
              >
                {voiceSession.patientName} meminta pertemuan dicukupkan. Ucapkan salam penutup atau klik{" "}
                <strong>Tutup Sesi</strong> untuk melihat debrief terverifikasi.
              </div>
            )}

            {isClosed && (
              <div
                role="status"
                className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-[#0D7377]/35 bg-[#E6F4F4] px-3 py-2 text-xs text-[#0A5B5E]"
              >
                <span className="font-semibold">
                  Sesi {voiceSession.activeSp} selesai dan debrief terverifikasi
                  siap dilihat di Post-Conference.
                </span>
                <button
                  type="button"
                  disabled={isClosingSession}
                  onClick={() => void handleCloseSession()}
                  className="min-h-8 rounded-md bg-[#0D7377] px-3 py-1 text-xs font-semibold text-white transition-colors hover:bg-[#0A5B5E]"
                >
                  Lanjut ke Penutup &amp; Debrief
                </button>
              </div>
            )}

            {/* Composer Giliran Mahasiswa: Voice-First + Periksa Transkrip + Fallback Ketik */}
            <form onSubmit={handleSendTurn} className="space-y-1.5">
              <div className="flex flex-wrap items-stretch gap-2 sm:flex-nowrap">
                <button
                  type="button"
                  onClick={handleToggleRecord}
                  disabled={
                    !sttSupported ||
                    phase === "patient_thinking" ||
                    phase === "student_starting_mic" ||
                    phase === "student_transcribing" ||
                    isClosed
                  }
                  aria-pressed={phase === "student_recording"}
                  className={`flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-lg border px-3.5 py-2 text-xs font-semibold transition-colors disabled:opacity-50 ${
                    phase === "student_recording"
                      ? "border-[#991B1B] bg-[#991B1B] text-white hover:bg-[#7F1D1D]"
                      : "border-[#0A5B5E] bg-[#0D7377] text-white hover:bg-[#0A5B5E]"
                  }`}
                >
                  {phase === "student_recording" ? (
                    <>
                      <StopSquareIcon className="h-3.5 w-3.5" />
                      <span>
                        Selesai Rekam ({formatRecordingDuration(recordingSeconds)})
                      </span>
                    </>
                  ) : phase === "student_starting_mic" ? (
                    <>
                      <MicrophoneIcon className="h-4 w-4" />
                      <span>Menyiapkan Mic...</span>
                    </>
                  ) : phase === "student_transcribing" ? (
                    <>
                      <MicrophoneIcon className="h-4 w-4" />
                      <span>Mentranskripsi...</span>
                    </>
                  ) : (
                    <>
                      <MicrophoneIcon className="h-4 w-4" />
                      <span>Rekam</span>
                    </>
                  )}
                </button>

                <input
                  type="text"
                  value={draft}
                  onFocus={() => setInputFocused(true)}
                  onBlur={() => setInputFocused(false)}
                  onChange={(e) => {
                    setDraft(e.target.value);
                    if (!e.target.value) setDraftFromVoice(false);
                    if (voiceNotice) setVoiceNotice(null);
                  }}
                  disabled={
                    phase === "patient_thinking" ||
                    phase === "student_transcribing" ||
                    isClosed
                  }
                  aria-label="Ucapan mahasiswa untuk pasien (periksa transkrip sebelum dikirim)"
                  placeholder={
                    isClosed
                      ? "Sesi telah berakhir. Klik Tutup Sesi untuk melihat debrief."
                      : phase === "student_starting_mic"
                        ? "Meminta izin mikrofon browser..."
                        : phase === "student_recording"
                          ? effectiveSttProvider === "elevenlabs"
                            ? "Sedang merekam suara (id-ID)... ucapkan kalimat lalu klik Selesai Rekam"
                            : "Mendengarkan suara Anda (id-ID)..."
                          : phase === "student_transcribing"
                            ? "Mengubah rekaman suara menjadi teks (id-ID)..."
                            : `Rekam suara atau ketik ucapan Anda untuk ${voiceSession.activeSp} (${activeSpMeta.title})...`
                  }
                  className="min-h-11 min-w-0 flex-1 rounded-lg border border-[#7A94A6] bg-white px-3.5 py-2 text-sm text-[#0F2430] placeholder:text-[#415A6B] disabled:bg-[#F4F8FA]"
                />

                <button
                  type="submit"
                  disabled={
                    !draft.trim() ||
                    phase === "patient_thinking" ||
                    phase === "student_starting_mic" ||
                    phase === "student_transcribing" ||
                    isClosed
                  }
                  className="flex min-h-11 shrink-0 items-center justify-center gap-1.5 rounded-lg bg-[#1E6F9F] px-4 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#155275] disabled:opacity-45 sm:text-sm"
                >
                  <span>Kirim</span>
                  <SendArrowIcon className="h-4 w-4" />
                </button>
              </div>

              {/* Catatan Status Transkrip / Fallback Mikrofon */}
              {voiceNotice ? (
                <div
                  role="alert"
                  className="flex flex-wrap items-center justify-between gap-2 rounded-md bg-[#FEE2E2] px-2.5 py-1.5 text-[11px] font-medium text-[#991B1B]"
                >
                  <span className="flex min-w-0 flex-1 items-start gap-1.5">
                    <AlertNoticeIcon className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                    <span>{voiceNotice}</span>
                  </span>
                  {canSwitchStt && (
                    <button
                      type="button"
                      disabled={isMicBusy || isClosed}
                      onClick={() =>
                        handleSwitchSttProvider(
                          effectiveSttProvider === "elevenlabs"
                            ? "browser"
                            : "elevenlabs",
                        )
                      }
                      className="shrink-0 rounded border border-[#991B1B]/35 bg-white px-2 py-0.5 text-[11px] font-semibold text-[#991B1B] transition-colors hover:bg-[#FEF2F2] disabled:opacity-45"
                    >
                      {effectiveSttProvider === "elevenlabs"
                        ? "Pakai Browser STT"
                        : "Pakai ElevenLabs Scribe"}
                    </button>
                  )}
                </div>
              ) : phase === "student_recording" ? (
                <p className="text-[11px] font-medium text-[#991B1B]">
                  Mikrofon aktif ({formatRecordingDuration(recordingSeconds)}) ·
                  Ucapkan kalimat Anda lalu klik <strong>Selesai Rekam</strong>.
                </p>
              ) : phase === "student_transcribing" ? (
                <p className="text-[11px] font-medium text-[#0A5B5E]">
                  Mengonversi rekaman suara menjadi draf teks melalui ElevenLabs
                  Scribe...
                </p>
              ) : draftFromVoice && draft.trim() ? (
                <p className="text-[11px] font-medium text-[#0A5B5E]">
                  Transkrip suara siap. Periksa atau edit teks di atas sebelum
                  dikirim ke {voiceSession.patientName}.
                </p>
              ) : !sttSupported ? (
                <p className="text-[11px] text-[#415A6B]">
                  Browser ini belum mendukung rekaman suara otomatis. Anda dapat
                  langsung mengetik ucapan di kotak teks.
                </p>
              ) : (
                <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-[11px] text-[#415A6B]">
                  <span>
                    Fokus aktif: <strong>{activeSpMeta.shortLabel}</strong> (
                    {activeSpMeta.title}) · Rekam:{" "}
                    <strong>
                      {effectiveSttProvider === "elevenlabs"
                        ? "ElevenLabs Scribe"
                        : "Browser STT"}
                    </strong>{" "}
                    (id-ID)
                  </span>
                  {canSwitchStt && (
                    <button
                      type="button"
                      disabled={isMicBusy || isClosed}
                      onClick={() =>
                        handleSwitchSttProvider(
                          effectiveSttProvider === "elevenlabs"
                            ? "browser"
                            : "elevenlabs",
                        )
                      }
                      className="font-semibold text-[#0A5B5E] underline decoration-[#0A5B5E]/50 underline-offset-2 hover:text-[#0F2430] disabled:opacity-45"
                    >
                      {effectiveSttProvider === "elevenlabs"
                        ? "Ganti ke Browser STT"
                        : "Ganti ke ElevenLabs Scribe"}
                    </button>
                  )}
                </div>
              )}
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
