import { useEffect, useState } from "react";
import { AVATAR_PRESETS, getWardCaseById } from "@playground/shared";
import { useGameStore } from "../store/useGameStore";
import {
  speakIndonesian,
  stopSpeaking,
  type TtsProvider,
  type VoiceCharacter,
} from "../services/voiceService";
import {
  CloseIcon,
  ReplayAudioIcon,
  SpeakerOffIcon,
  SpeakerOnIcon,
} from "./Icons";

const PRECEPTOR_PORTRAIT = {
  src: "/assets/portraits/ns_rina.png",
  alt: "Potret Ns. Rina",
} as const;

export function DialogueBox() {
  const activeDialogue = useGameStore((s) => s.activeDialogue);
  const activeCaseId = useGameStore((s) => s.activeCaseId);
  const profile = useGameStore((s) => s.profile);
  const audioEnabled = useGameStore((s) => s.audioEnabled);
  const ttsProvider = useGameStore((s) => s.ttsProvider);
  const ttsNotice = useGameStore((s) => s.ttsNotice);
  const toggleAudioEnabled = useGameStore((s) => s.toggleAudioEnabled);
  const selectTtsProvider = useGameStore((s) => s.selectTtsProvider);
  const setTtsNotice = useGameStore((s) => s.setTtsNotice);
  const advanceDialogue = useGameStore((s) => s.advanceDialogue);
  const closeDialogue = useGameStore((s) => s.closeDialogue);

  const [isLoadingAudio, setIsLoadingAudio] = useState(false);
  const [isSpeakingAudio, setIsSpeakingAudio] = useState(false);

  const studentPreset =
    AVATAR_PRESETS.find((p) => p.id === profile?.avatarId) ?? AVATAR_PRESETS[0];
  const activeCase = getWardCaseById(activeCaseId);
  const patientVoiceChar: VoiceCharacter =
    activeCase?.voiceCharacter || "patient_ardi";
  const patientPortrait = {
    src: activeCase?.portraitUrl || "/assets/portraits/ardi.png",
    alt: `Potret ${activeCase?.patientName || "Pasien"}`,
  };

  const frame = activeDialogue?.frames[activeDialogue.frameIndex] ?? null;

  // Bacakan dialog Ns. Rina / Pasien aktif lewat mesin TTS terpilih bila Audio aktif
  useEffect(() => {
    if (!frame || !audioEnabled) {
      stopSpeaking();
      setIsLoadingAudio(false);
      setIsSpeakingAudio(false);
      return;
    }

    if (frame.speakerKind === "preceptor" || frame.speakerKind === "patient") {
      const voiceChar: VoiceCharacter =
        frame.speakerKind === "patient" ? patientVoiceChar : "preceptor";
      setTtsNotice(null);
      speakIndonesian(frame.text, voiceChar, {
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
        },
        onFallback: (reason) => {
          setIsLoadingAudio(false);
          setTtsNotice(reason);
        },
      });
    } else {
      stopSpeaking();
      setIsLoadingAudio(false);
      setIsSpeakingAudio(false);
    }

    return () => {
      stopSpeaking();
    };
  }, [
    activeDialogue?.id,
    activeDialogue?.frameIndex,
    frame,
    audioEnabled,
    ttsProvider,
    patientVoiceChar,
    setTtsNotice,
  ]);

  useEffect(() => {
    if (!activeDialogue) return;
    const currentFrame = activeDialogue.frames[activeDialogue.frameIndex];
    const choices = currentFrame?.choices;

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        closeDialogue();
        return;
      }

      if (choices && choices.length > 0) {
        const idx = Number(e.key) - 1;
        if (!Number.isNaN(idx) && idx >= 0 && idx < choices.length) {
          e.preventDefault();
          choices[idx].onSelect();
        }
        return;
      }

      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        advanceDialogue();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [activeDialogue, advanceDialogue, closeDialogue]);

  if (!activeDialogue || !frame) return null;

  const hasChoices = Boolean(frame.choices && frame.choices.length > 0);
  const isLastFrame =
    activeDialogue.frameIndex >= activeDialogue.frames.length - 1;

  // Tentukan lawan bicara di sisi kanan (menghadap kiri ke arah Mahasiswa)
  const partnerKind: "preceptor" | "patient" | null =
    frame.speakerKind === "preceptor" || activeDialogue.id.startsWith("preceptor_")
      ? "preceptor"
      : frame.speakerKind === "patient" ||
          activeDialogue.id.startsWith("patient_") ||
          activeDialogue.id.startsWith("ardi_") ||
          activeDialogue.id.startsWith("sari_")
        ? "patient"
        : null;

  const partnerPortrait =
    partnerKind === "preceptor"
      ? PRECEPTOR_PORTRAIT
      : partnerKind === "patient"
        ? patientPortrait
        : null;

  // Active Speaker Spotlight:
  // - Kiri (Mahasiswa) aktif saat ada pilihan respons mahasiswa (narrator + choices)
  // - Kanan (Ns. Rina / Pasien) aktif saat mereka berbicara
  const studentActive = frame.speakerKind === "narrator" && hasChoices;
  const partnerActive =
    frame.speakerKind === "preceptor" || frame.speakerKind === "patient";

  const canReplayAudio =
    frame.speakerKind === "preceptor" || frame.speakerKind === "patient";

  const handleReplay = (overrideProvider?: TtsProvider) => {
    if (!canReplayAudio) return;
    const activeProvider = overrideProvider ?? ttsProvider;
    const voiceChar: VoiceCharacter =
      frame.speakerKind === "patient" ? patientVoiceChar : "preceptor";
    setTtsNotice(null);
    speakIndonesian(frame.text, voiceChar, {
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
      },
      onFallback: (reason) => {
        setIsLoadingAudio(false);
        setTtsNotice(reason);
      },
    });
  };

  const handleSelectProvider = (nextProvider: TtsProvider) => {
    if (nextProvider === ttsProvider && audioEnabled) {
      handleReplay(nextProvider);
      return;
    }
    selectTtsProvider(nextProvider);
  };

  const ribbonOnLeft = studentActive || frame.speakerKind === "narrator";
  const ribbonBg = studentActive
    ? "bg-[#1E6F9F] text-white"
    : frame.speakerKind === "preceptor"
      ? "bg-[#0D7377] text-white"
      : frame.speakerKind === "patient"
        ? "bg-[#B45309] text-white"
        : "bg-[#0F2430] text-white";

  const barAccentBorder = studentActive
    ? "border-[#1E6F9F]"
    : frame.speakerKind === "preceptor"
      ? "border-[#0D7377]"
      : frame.speakerKind === "patient"
        ? "border-[#B45309]"
        : "border-[#0F2430]";

  const accentHex = studentActive
    ? "#1E6F9F"
    : frame.speakerKind === "preceptor"
      ? "#0D7377"
      : frame.speakerKind === "patient"
        ? "#B45309"
        : "#0F2430";

  const displaySpeakerName = studentActive
    ? profile?.name || "Mahasiswa"
    : frame.speakerName;
  const displaySpeakerRole = studentActive
    ? "Mahasiswa Perawat"
    : frame.speakerRole;

  return (
    <div
      role="dialog"
      aria-modal="false"
      aria-label={`Dialog ${displaySpeakerName}`}
      className="pointer-events-none fixed inset-x-0 bottom-0 z-40"
    >
      <div className="relative mx-auto w-full">
        {/* === MOBILE (< 640px): 1 Bust Pembicara Aktif Saja agar Layar Lega === */}
        {studentActive ? (
          <img
            src={studentPreset.portraitUrl}
            alt={`Potret ${profile?.name || "Mahasiswa"}`}
            className="pointer-events-none absolute bottom-full left-2 z-20 h-36 w-auto select-none object-contain drop-shadow-[0_4px_10px_rgba(15,36,48,0.22)] sm:hidden"
          />
        ) : partnerPortrait ? (
          <div className="pointer-events-none absolute bottom-full right-2 z-20 sm:hidden">
            <img
              src={partnerPortrait.src}
              alt={partnerPortrait.alt}
              className="h-36 w-auto -scale-x-100 select-none object-contain drop-shadow-[0_4px_10px_rgba(15,36,48,0.22)]"
            />
          </div>
        ) : null}

        {/* === DESKTOP & TABLET (>= 640px): Dual-Side JRPG Stage (Kiri = Mahasiswa, Kanan = Lawan Bicara) === */}
        <div
          className={`pointer-events-none absolute bottom-0 left-2 hidden origin-bottom-left transition-all duration-200 sm:block md:left-4 lg:left-6 ${
            studentActive
              ? "z-30 scale-100 brightness-100 saturate-100"
              : "z-20 scale-[0.94] brightness-[0.78] saturate-[0.72]"
          }`}
        >
          <img
            src={studentPreset.portraitUrl}
            alt={`Potret ${profile?.name || "Mahasiswa"}`}
            className="w-auto select-none object-contain drop-shadow-[0_6px_16px_rgba(15,36,48,0.24)] sm:h-52 md:h-64 lg:h-72"
          />
        </div>

        {partnerPortrait && (
          <div
            className={`pointer-events-none absolute bottom-0 right-2 hidden origin-bottom-right transition-all duration-200 sm:block md:right-4 lg:right-6 ${
              partnerActive
                ? "z-30 scale-100 brightness-100 saturate-100"
                : "z-20 scale-[0.94] brightness-[0.78] saturate-[0.72]"
            }`}
          >
            <img
              src={partnerPortrait.src}
              alt={partnerPortrait.alt}
              className="w-auto -scale-x-100 select-none object-contain drop-shadow-[0_6px_16px_rgba(15,36,48,0.24)] sm:h-52 md:h-64 lg:h-72"
            />
          </div>
        )}

        {/* Angled Nameplate Ribbon di Tepi Atas Bar (mengikuti sisi pembicara aktif) */}
        <div
          className={`pointer-events-auto absolute bottom-full z-20 flex items-center gap-2 py-1.5 shadow-[0_-2px_10px_rgba(15,36,48,0.12)] ${ribbonBg} ${
            ribbonOnLeft
              ? "left-[120px] pl-4 pr-7 sm:left-[204px] md:left-[252px] lg:left-[304px]"
              : "right-[120px] pl-7 pr-4 sm:right-[204px] md:right-[252px] lg:right-[304px]"
          }`}
          style={{
            clipPath: ribbonOnLeft
              ? "polygon(0 0, calc(100% - 16px) 0, 100% 100%, 0 100%)"
              : "polygon(16px 0, 100% 0, 100% 100%, 0 100%)",
          }}
        >
          <span className="text-xs font-bold tracking-wide sm:text-sm">
            {displaySpeakerName}
          </span>
          {displaySpeakerRole && (
            <span className="hidden border-l border-white/35 pl-2 text-[11px] font-medium text-white/95 md:inline">
              {displaySpeakerRole}
            </span>
          )}
        </div>

        {/* Full-Width Clinical Dialogue Bar (konten duduk bersih di antara kedua bust pada desktop) */}
        <div
          onClick={() => {
            if (!hasChoices) advanceDialogue();
          }}
          style={{
            paddingBottom: "calc(1rem + env(safe-area-inset-bottom, 0px))",
          }}
          className={`pointer-events-auto relative z-10 w-full border-t-[3px] bg-[#FAFDFE]/97 pt-3.5 text-[#0F2430] shadow-[0_-8px_28px_rgba(15,36,48,0.16)] ${barAccentBorder} ${
            !hasChoices ? "cursor-pointer" : ""
          } px-4 sm:px-[210px] md:px-[260px] lg:px-[312px]`}
        >
          <div className="mx-auto max-w-3xl">
            {/* Baris Kontrol Audio & Frame */}
            <div
              onClick={(e) => e.stopPropagation()}
              className="mb-1.5 flex flex-wrap items-center justify-between gap-2"
            >
              <div className="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  onClick={toggleAudioEnabled}
                  aria-pressed={audioEnabled}
                  className={`inline-flex min-h-8 items-center gap-1.5 rounded-md border px-2.5 py-1 text-[11px] font-semibold transition-colors ${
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
                  <span>{audioEnabled ? "Audio ON" : "Audio OFF"}</span>
                </button>

                <div
                  role="group"
                  aria-label="Pilih mesin suara"
                  className="inline-flex min-h-8 overflow-hidden rounded-md border border-[#CBD9E2] bg-white"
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

                {canReplayAudio && (
                  <button
                    type="button"
                    onClick={() => handleReplay()}
                    className="inline-flex min-h-8 items-center gap-1 rounded-md border border-[#CBD9E2] bg-white px-2.5 py-1 text-[11px] font-semibold text-[#0F2430] transition-colors hover:bg-[#F4F8FA]"
                  >
                    <ReplayAudioIcon className="h-3.5 w-3.5 text-[#0D7377]" />
                    <span>
                      {isLoadingAudio
                        ? "Memuat suara..."
                        : isSpeakingAudio
                          ? "Memutar..."
                          : "Putar Ulang"}
                    </span>
                  </button>
                )}
              </div>

              <div className="flex items-center gap-1.5">
                {activeDialogue.frames.length > 1 && (
                  <span className="font-mono-code rounded bg-[#EBF2F6] px-1.5 py-0.5 text-[11px] font-semibold text-[#415A6B]">
                    {activeDialogue.frameIndex + 1}/
                    {activeDialogue.frames.length}
                  </span>
                )}
                <button
                  type="button"
                  onClick={closeDialogue}
                  aria-label="Tutup kotak dialog"
                  className="flex h-8 w-8 items-center justify-center rounded-md text-[#415A6B] transition-colors hover:bg-[#EBF2F6] hover:text-[#0F2430]"
                >
                  <CloseIcon className="h-4 w-4" />
                </button>
              </div>
            </div>

            {ttsNotice && (
              <p
                onClick={(e) => e.stopPropagation()}
                role="status"
                className="mb-1.5 rounded-md border border-[#F59E0B]/40 bg-[#FEF3C7] px-2.5 py-1 text-[11px] font-medium text-[#92400E]"
              >
                {ttsNotice}
              </p>
            )}

            {/* Teks Dialog */}
            <p className="min-h-[2.75rem] text-[14.5px] font-medium leading-relaxed text-[#0F2430] sm:text-base">
              {frame.text}
            </p>

            {/* Pilihan Dialog atau Tombol Lanjut */}
            {hasChoices && frame.choices ? (
              <div
                onClick={(e) => e.stopPropagation()}
                className="mt-3 flex flex-col gap-2 border-t border-[#CBD9E2] pt-3"
              >
                {frame.choices.map((choice, index) => {
                  const btnStyle =
                    choice.tone === "amber"
                      ? "border-[#92400E] bg-[#B45309] text-white hover:bg-[#92400E]"
                      : choice.tone === "primary"
                        ? "border-[#0A5B5E] bg-[#0D7377] text-white hover:bg-[#0A5B5E]"
                        : "border-[#7A94A6] bg-white text-[#0F2430] hover:bg-[#EBF2F6]";

                  const keyBadgeStyle =
                    choice.tone === "primary" || choice.tone === "amber"
                      ? "bg-white/20 text-white"
                      : "bg-[#F4F8FA] text-[#415A6B] border border-[#CBD9E2]";

                  return (
                    <button
                      key={choice.id}
                      type="button"
                      onClick={choice.onSelect}
                      className={`flex min-h-11 w-full items-center gap-2.5 rounded-lg border px-3.5 py-2 text-left text-xs font-semibold transition-colors sm:text-[13px] ${btnStyle}`}
                    >
                      <kbd
                        className={`font-mono-code hidden shrink-0 rounded px-1.5 py-0.5 text-[11px] font-semibold sm:inline ${keyBadgeStyle}`}
                      >
                        {index + 1}
                      </kbd>
                      <span className="leading-snug">{choice.label}</span>
                    </button>
                  );
                })}
              </div>
            ) : (
              <div
                onClick={(e) => e.stopPropagation()}
                className="mt-2 flex items-center justify-end"
              >
                <button
                  type="button"
                  onClick={advanceDialogue}
                  className="flex min-h-11 items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-bold text-[#0F2430] transition-colors hover:bg-[#EBF2F6] sm:text-sm"
                >
                  <span>{isLastFrame ? "Selesai" : "Lanjut"}</span>
                  <kbd className="font-mono-code hidden rounded border border-[#CBD9E2] bg-white px-1.5 py-0.5 text-[10px] font-semibold text-[#415A6B] sm:inline">
                    Enter
                  </kbd>
                  <svg
                    aria-hidden="true"
                    width="12"
                    height="10"
                    viewBox="0 0 12 10"
                    fill={accentHex}
                  >
                    <path d="M1 1.5 L11 1.5 L6 8.5 Z" />
                  </svg>
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
