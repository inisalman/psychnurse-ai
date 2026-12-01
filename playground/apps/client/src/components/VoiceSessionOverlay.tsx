import { useEffect, useRef, useState, type FormEvent } from "react";
import { AVATAR_PRESETS } from "@playground/shared";
import { useGameStore } from "../store/useGameStore";
import { previewArdiAdapter } from "../services/sessionAdapter";
import {
  createIndonesianRecognizer,
  isSpeechRecognitionSupported,
  speakIndonesian,
  stopSpeaking,
  type SttController,
  type TtsProvider,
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
  | "student_recording"
  | "patient_thinking";

export function VoiceSessionOverlay() {
  const voiceSession = useGameStore((s) => s.voiceSession);
  const profile = useGameStore((s) => s.profile);
  const audioEnabled = useGameStore((s) => s.audioEnabled);
  const ttsProvider = useGameStore((s) => s.ttsProvider);
  const ttsNotice = useGameStore((s) => s.ttsNotice);
  const transcriptDrawerOpen = useGameStore((s) => s.transcriptDrawerOpen);
  const toggleAudioEnabled = useGameStore((s) => s.toggleAudioEnabled);
  const selectTtsProvider = useGameStore((s) => s.selectTtsProvider);
  const setTtsNotice = useGameStore((s) => s.setTtsNotice);
  const toggleTranscriptDrawer = useGameStore((s) => s.toggleTranscriptDrawer);
  const appendVoiceTurn = useGameStore((s) => s.appendVoiceTurn);

  const [draft, setDraft] = useState("");
  const [draftFromVoice, setDraftFromVoice] = useState(false);
  const [phase, setPhase] = useState<VoiceTurnPhase>("patient_speaking");
  const [voiceNotice, setVoiceNotice] = useState<string | null>(null);
  const [isLoadingAudio, setIsLoadingAudio] = useState(false);
  const [isSpeakingAudio, setIsSpeakingAudio] = useState(false);
  const [inputFocused, setInputFocused] = useState(false);

  const recognizerRef = useRef<SttController | null>(null);
  const lastSpokenTurnIdRef = useRef<string | null>(null);

  const sttSupported = isSpeechRecognitionSupported();
  const studentPreset =
    AVATAR_PRESETS.find((p) => p.id === profile?.avatarId) ?? AVATAR_PRESETS[0];

  const latestPatientTurn = voiceSession
    ? [...voiceSession.turns].reverse().find((t) => t.speaker === "patient") ??
      null
    : null;

  // Bacakan jawaban pasien terbaru otomatis saat giliran Ardi
  useEffect(() => {
    if (!voiceSession || !latestPatientTurn) return;
    if (lastSpokenTurnIdRef.current === latestPatientTurn.id) return;
    lastSpokenTurnIdRef.current = latestPatientTurn.id;

    if (audioEnabled) {
      setPhase("patient_speaking");
      setTtsNotice(null);
      speakIndonesian(latestPatientTurn.text, "patient", {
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
      setPhase("patient_speaking");
    }
  }, [voiceSession, latestPatientTurn, audioEnabled, ttsProvider, setTtsNotice]);

  useEffect(() => {
    return () => {
      recognizerRef.current?.abort();
      stopSpeaking();
    };
  }, []);

  if (!voiceSession) return null;

  const studentActive =
    phase === "student_recording" ||
    inputFocused ||
    draft.trim().length > 0 ||
    phase === "student_turn";
  const patientActive =
    phase === "patient_thinking" ||
    phase === "patient_speaking" ||
    !studentActive;

  const ribbonOnLeft = studentActive && !patientActive;

  const handleToggleRecord = () => {
    if (!sttSupported) return;
    setVoiceNotice(null);

    if (phase === "student_recording") {
      recognizerRef.current?.stop();
      setPhase("student_turn");
      return;
    }

    stopSpeaking();
    setIsSpeakingAudio(false);

    if (!recognizerRef.current) {
      recognizerRef.current = createIndonesianRecognizer({
        onStart: () => {
          setPhase("student_recording");
          setVoiceNotice(null);
        },
        onTranscript: (text, isFinal) => {
          setDraft(text);
          setDraftFromVoice(true);
          if (isFinal) {
            setPhase("student_turn");
          }
        },
        onError: (friendly) => {
          setVoiceNotice(friendly);
          setPhase("student_turn");
        },
        onEnd: () => {
          setPhase((prev) =>
            prev === "student_recording" ? "student_turn" : prev,
          );
        },
      });
    }

    recognizerRef.current?.start();
  };

  const handleSendTurn = async (e?: FormEvent) => {
    e?.preventDefault();
    const cleaned = draft.trim();
    if (!cleaned || phase === "patient_thinking") return;

    if (phase === "student_recording") {
      recognizerRef.current?.stop();
    }

    const studentName = profile?.name || "Mahasiswa";
    const studentTurn = {
      id: `turn-student-${Date.now()}`,
      speaker: "student" as const,
      speakerName: studentName,
      text: cleaned,
      timestamp: Date.now(),
      viaVoice: draftFromVoice,
    };

    appendVoiceTurn(studentTurn);
    setDraft("");
    setDraftFromVoice(false);
    setInputFocused(false);
    setVoiceNotice(null);
    setPhase("patient_thinking");

    const updatedHistory = [...voiceSession.turns, studentTurn];
    const result = await previewArdiAdapter.sendStudentTurn({
      caseId: voiceSession.caseId,
      locationLabel: voiceSession.locationLabel,
      studentName,
      studentText: cleaned,
      history: updatedHistory,
    });

    appendVoiceTurn({
      id: `turn-patient-${Date.now()}`,
      speaker: "patient",
      speakerName: voiceSession.patientName,
      text: result.replyText,
      timestamp: Date.now(),
    });
  };

  const handleReplayPatientAudio = (overrideProvider?: TtsProvider) => {
    if (!latestPatientTurn) return;
    const activeProvider = overrideProvider ?? ttsProvider;
    setPhase("patient_speaking");
    setTtsNotice(null);
    speakIndonesian(latestPatientTurn.text, "patient", {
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

  const handleCloseSession = () => {
    recognizerRef.current?.abort();
    stopSpeaking();
    finishVoiceSessionWithClosingBeat();
  };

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
              src="/assets/portraits/ardi.png"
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
            src="/assets/portraits/ardi.png"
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
              ? phase === "student_recording"
                ? "Sedang Merekam Suara"
                : "Giliran Mahasiswa"
              : phase === "patient_thinking"
                ? "Menyimak..."
                : "Pasien Simulasi"}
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
            {/* Baris Metadata Sesi & Kontrol Cepat */}
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="rounded bg-[#FEF3C7] px-2 py-0.5 text-[11px] font-semibold text-[#92400E]">
                  {voiceSession.locationLabel}
                </span>
                <span className="hidden rounded border border-[#CBD9E2] bg-white px-2 py-0.5 text-[11px] font-medium text-[#415A6B] md:inline">
                  {previewArdiAdapter.modeLabel}
                </span>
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
                  onClick={handleCloseSession}
                  className="inline-flex min-h-9 items-center rounded-md border border-[#7A94A6] bg-white px-2.5 py-1 text-[11px] font-semibold text-[#0F2430] transition-colors hover:bg-[#FEE2E2] hover:border-[#991B1B] hover:text-[#991B1B]"
                >
                  Tutup Sesi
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

            {/* Composer Giliran Mahasiswa: Voice-First + Periksa Transkrip + Fallback Ketik */}
            <form onSubmit={handleSendTurn} className="space-y-1.5">
              <div className="flex flex-wrap items-stretch gap-2 sm:flex-nowrap">
                <button
                  type="button"
                  onClick={handleToggleRecord}
                  disabled={!sttSupported || phase === "patient_thinking"}
                  className={`flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-lg border px-3.5 py-2 text-xs font-semibold transition-colors disabled:opacity-50 ${
                    phase === "student_recording"
                      ? "border-[#991B1B] bg-[#991B1B] text-white hover:bg-[#7F1D1D]"
                      : "border-[#0A5B5E] bg-[#0D7377] text-white hover:bg-[#0A5B5E]"
                  }`}
                >
                  {phase === "student_recording" ? (
                    <>
                      <StopSquareIcon className="h-3.5 w-3.5" />
                      <span>Selesai Rekam</span>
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
                  }}
                  disabled={phase === "patient_thinking"}
                  aria-label="Ucapan mahasiswa untuk pasien (periksa transkrip sebelum dikirim)"
                  placeholder={
                    phase === "student_recording"
                      ? "Mendengarkan suara Anda (id-ID)..."
                      : "Rekam suara atau ketik ucapan Anda ke Ardi..."
                  }
                  className="min-h-11 min-w-0 flex-1 rounded-lg border border-[#7A94A6] bg-white px-3.5 py-2 text-sm text-[#0F2430] placeholder:text-[#415A6B] disabled:bg-[#F4F8FA]"
                />

                <button
                  type="submit"
                  disabled={!draft.trim() || phase === "patient_thinking"}
                  className="flex min-h-11 shrink-0 items-center justify-center gap-1.5 rounded-lg bg-[#1E6F9F] px-4 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#155275] disabled:opacity-45 sm:text-sm"
                >
                  <span>Kirim</span>
                  <SendArrowIcon className="h-4 w-4" />
                </button>
              </div>

              {/* Catatan Status Transkrip / Fallback Mikrofon */}
              {voiceNotice ? (
                <p
                  role="alert"
                  className="flex items-center gap-1.5 rounded-md bg-[#FEE2E2] px-2.5 py-1 text-[11px] font-medium text-[#991B1B]"
                >
                  <AlertNoticeIcon className="h-3.5 w-3.5 shrink-0" />
                  <span>{voiceNotice}</span>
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
                <p className="text-[11px] text-[#415A6B]">
                  Klik Rekam untuk berbicara (id-ID), periksa transkrip di kotak
                  teks, lalu klik Kirim.
                </p>
              )}
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
