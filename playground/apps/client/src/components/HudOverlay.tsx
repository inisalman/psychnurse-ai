import {
  getStoryObjectiveMeta,
  getWardCaseById,
} from "@playground/shared";
import { useGameStore } from "../store/useGameStore";
import {
  triggerPatientInteraction,
  triggerPreceptorInteraction,
} from "../story/shiftDialogues";
import {
  ChatSpeechIcon,
  ClipboardCaseIcon,
  CloseIcon,
  LocationPinIcon,
  LockPrivacyIcon,
  UserPatientIcon,
} from "./Icons";
import { WardMinimap } from "./WardMinimap";

export function HudOverlay() {
  const currentSection = useGameStore((s) => s.currentSection);
  const currentZoneLabel = useGameStore((s) => s.currentZoneLabel);
  const currentPrivacy = useGameStore((s) => s.currentPrivacy);
  const nearNurseStation = useGameStore((s) => s.nearNurseStation);
  const nearActivePatient = useGameStore((s) => s.nearActivePatient);
  const activeCaseId = useGameStore((s) => s.activeCaseId);
  const storyStep = useGameStore((s) => s.storyStep);
  const escortDestination = useGameStore((s) => s.escortDestination);
  const activeDialogue = useGameStore((s) => s.activeDialogue);
  const voiceSession = useGameStore((s) => s.voiceSession);
  const hudPanelOpen = useGameStore((s) => s.hudPanelOpen);
  const toggleHudPanel = useGameStore((s) => s.toggleHudPanel);
  const controlsHintVisible = useGameStore((s) => s.controlsHintVisible);

  const inConversation = Boolean(activeDialogue || voiceSession);

  const openNurseModal = useGameStore((s) => s.openNurseModal);
  const setControlsHintVisible = useGameStore((s) => s.setControlsHintVisible);

  const activeCase = getWardCaseById(activeCaseId);
  const objective = getStoryObjectiveMeta(
    storyStep,
    escortDestination,
    activeCase,
  );
  const sectionTitle =
    currentSection === "indoor" ? "Bangsal Jiwa" : "Taman Bangsal";

  const privacyBadge =
    currentPrivacy === "private"
      ? {
          text: `Privat: ${currentZoneLabel}`,
          className: "bg-[#E6F4F4] text-[#0A5B5E] border-[#0D7377]/35",
          showLock: true,
        }
      : currentPrivacy === "semi_private"
        ? {
            text: `Semi-Privat: ${currentZoneLabel}`,
            className: "bg-[#E6F4F4] text-[#0A5B5E] border-[#0D7377]/30",
            showLock: false,
          }
        : {
            text: currentZoneLabel,
            className: "bg-[#F4F8FA] text-[#415A6B] border-[#CBD9E2]",
            showLock: false,
          };

  const showContextualAction =
    !inConversation && (nearNurseStation || (nearActivePatient && activeCase));

  const getNurseAction = () => {
    if (storyStep === "report_preceptor") {
      return {
        label: "Lapor Shift ke Ns. Rina",
        onClick: () => triggerPreceptorInteraction(),
        icon: "chat" as const,
      };
    }
    if (storyStep === "pick_case") {
      return {
        label: "Buka Papan Operan Kasus",
        onClick: () => openNurseModal("cases"),
        icon: "board" as const,
      };
    }
    if (storyStep === "return_debrief") {
      return {
        label: "Lapor Akhir Shift ke Ns. Rina",
        onClick: () => triggerPreceptorInteraction(),
        icon: "chat" as const,
      };
    }
    return {
      label: "Bicara dengan Ns. Rina",
      onClick: () => triggerPreceptorInteraction(),
      icon: "chat" as const,
    };
  };

  const nurseAction = getNurseAction();

  return (
    <>
      {/* Top HUD Bar (otomatis menyingkir saat dialog/sesi voice aktif agar latar ruangan tampil penuh) */}
      {!inConversation && (
      <header className="pointer-events-none fixed inset-x-0 top-0 z-30 flex items-start justify-between gap-2 p-3 sm:p-4">
        {/* Kiri Atas: Toggle Ringkas + Panel Lokasi, Privasi & Shift Objective */}
        <div className="pointer-events-auto flex flex-col items-start gap-2">
          <button
            type="button"
            onClick={toggleHudPanel}
            aria-expanded={hudPanelOpen}
            aria-controls="shift-hud-panel"
            className="flex min-h-11 items-center gap-2 rounded-lg border border-[#7A94A6] bg-white px-3 py-2 text-xs font-semibold text-[#0F2430] shadow-[0_4px_14px_rgba(15,36,48,0.10)] transition-colors hover:bg-[#F4F8FA]"
          >
            <LocationPinIcon className="h-4 w-4 shrink-0 text-[#0D7377]" />
            <span>
              {hudPanelOpen
                ? "Tutup Info"
                : storyStep === "free_roam"
                  ? "Info Shift"
                  : `Tugas ${objective.stepNumber}/${objective.totalSteps}`}
            </span>
            {!hudPanelOpen && activeCase && (
              <span className="h-2 w-2 rounded-full bg-[#B45309]" aria-hidden="true" />
            )}
          </button>

          {hudPanelOpen && (
            <section
              id="shift-hud-panel"
              aria-label="Informasi Lokasi dan Tugas Shift"
              className="fixed left-3 top-[4.25rem] z-40 w-[min(19.5rem,calc(100vw-1.5rem))] rounded-xl border border-[#CBD9E2] bg-white px-3.5 py-2.5 shadow-[0_4px_14px_rgba(15,36,48,0.12)] sm:static sm:w-80"
            >
              {/* Baris Lokasi + Tombol Perkecil */}
              <div className="flex items-start justify-between gap-2">
                <div className="flex min-w-0 flex-wrap items-center gap-1.5">
                  <span className="flex items-center gap-1.5 text-sm font-bold text-[#0F2430]">
                    <LocationPinIcon className="h-4 w-4 shrink-0 text-[#0D7377]" />
                    <span>{sectionTitle}</span>
                  </span>
                  <span
                    className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-[11px] font-semibold transition-colors ${privacyBadge.className}`}
                  >
                    {privacyBadge.showLock && (
                      <LockPrivacyIcon className="h-3 w-3 shrink-0" />
                    )}
                    <span className="truncate">{privacyBadge.text}</span>
                  </span>
                </div>
                <button
                  type="button"
                  onClick={toggleHudPanel}
                  aria-label="Perkecil panel info shift"
                  className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md text-[#415A6B] transition-colors hover:bg-[#F4F8FA] hover:text-[#0F2430]"
                >
                  <CloseIcon className="h-3.5 w-3.5" />
                </button>
              </div>

              {/* Shift Objective Tracker */}
              <div className="mt-2 border-t border-[#E6EEF3] pt-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono-code rounded bg-[#E6F4F4] px-1.5 py-0.5 text-[10px] font-semibold text-[#0A5B5E]">
                    {storyStep === "free_roam"
                      ? "SELESAI"
                      : `TUGAS ${objective.stepNumber}/${objective.totalSteps}`}
                  </span>
                  {activeCase && (
                    <button
                      type="button"
                      onClick={() => openNurseModal("cases")}
                      className="inline-flex min-h-8 items-center gap-1 rounded bg-[#FEF3C7] px-2 py-0.5 text-[11px] font-semibold text-[#92400E] transition-colors hover:bg-[#FDE68A]"
                    >
                      <ClipboardCaseIcon className="h-3 w-3 shrink-0" />
                      <span>Handover {activeCase.patientName}</span>
                    </button>
                  )}
                </div>
                <p className="mt-1.5 text-xs font-bold leading-snug text-[#0F2430]">
                  {objective.shortTitle}
                </p>
                <p className="mt-0.5 text-[11px] leading-snug text-[#415A6B]">
                  {objective.detail}
                </p>
              </div>
            </section>
          )}
        </div>

        {/* Kanan Atas: Denah Bangsal Interaktif */}
        <WardMinimap />
      </header>
      )}

      {/* Tombol Aksi Kontekstual (tersembunyi otomatis saat kotak dialog terbuka) */}
      {showContextualAction && (
        <div
          className="fixed bottom-32 left-1/2 z-30 w-max max-w-[calc(100vw-2rem)] -translate-x-1/2 md:bottom-7"
          style={{
            paddingBottom: "env(safe-area-inset-bottom, 0px)",
          }}
        >
          {nearActivePatient && activeCase ? (
            <button
              type="button"
              onClick={triggerPatientInteraction}
              className="flex min-h-11 items-center gap-2.5 rounded-lg border border-[#92400E] bg-[#B45309] px-4 py-2.5 text-xs font-semibold text-white shadow-[0_6px_18px_rgba(15,36,48,0.18)] transition-colors hover:bg-[#92400E] sm:text-sm"
            >
              <UserPatientIcon className="h-4 w-4 shrink-0" />
              <span>
                {storyStep === "find_patient"
                  ? `Dekati & Sapa ${activeCase.patientName}`
                  : `Bicara dengan ${activeCase.patientName}`}
              </span>
              <kbd className="font-mono-code hidden rounded bg-white/20 px-1.5 py-0.5 text-[11px] font-semibold text-white md:inline">
                E
              </kbd>
            </button>
          ) : (
            <button
              type="button"
              onClick={nurseAction.onClick}
              className="flex min-h-11 items-center gap-2.5 rounded-lg border border-[#0A5B5E] bg-[#0D7377] px-4 py-2.5 text-xs font-semibold text-white shadow-[0_6px_18px_rgba(15,36,48,0.18)] transition-colors hover:bg-[#0A5B5E] sm:text-sm"
            >
              {nurseAction.icon === "chat" ? (
                <ChatSpeechIcon className="h-4 w-4 shrink-0" />
              ) : (
                <ClipboardCaseIcon className="h-4 w-4 shrink-0" />
              )}
              <span>{nurseAction.label}</span>
              <kbd className="font-mono-code hidden rounded bg-white/20 px-1.5 py-0.5 text-[11px] font-semibold text-white md:inline">
                E
              </kbd>
            </button>
          )}
        </div>
      )}

      {/* Desktop Controls Hint Ringkas (Kiri Bawah, hanya layar >= 1024px dan saat percakapan tertutup) */}
      {controlsHintVisible && !inConversation && (
        <div className="fixed bottom-4 left-4 z-30 hidden items-center gap-3 rounded-lg border border-[#CBD9E2] bg-white px-3 py-2 text-xs text-[#415A6B] shadow-[0_4px_14px_rgba(15,36,48,0.08)] lg:flex">
          <span className="flex items-center gap-1.5">
            <kbd className="font-mono-code rounded border border-[#CBD9E2] bg-[#F4F8FA] px-1.5 py-0.5 text-[11px] font-semibold text-[#0F2430]">
              WASD
            </kbd>
            <span>Jalan</span>
          </span>
          <span className="flex items-center gap-1.5">
            <kbd className="font-mono-code rounded border border-[#CBD9E2] bg-[#F4F8FA] px-1.5 py-0.5 text-[11px] font-semibold text-[#0F2430]">
              E
            </kbd>
            <span>Interaksi</span>
          </span>
          <span className="flex items-center gap-1.5">
            <kbd className="font-mono-code rounded border border-[#CBD9E2] bg-[#F4F8FA] px-1.5 py-0.5 text-[11px] font-semibold text-[#0F2430]">
              M
            </kbd>
            <span>Denah</span>
          </span>
          <button
            type="button"
            onClick={() => setControlsHintVisible(false)}
            aria-label="Sembunyikan petunjuk tombol"
            className="ml-1 flex h-6 w-6 items-center justify-center rounded text-[#415A6B] transition-colors hover:bg-[#F4F8FA] hover:text-[#0F2430]"
          >
            <CloseIcon className="h-3.5 w-3.5" />
          </button>
        </div>
      )}
    </>
  );
}
