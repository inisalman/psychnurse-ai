import { useEffect, useRef } from "react";
import { useGameStore } from "../store/useGameStore";
import { CloseIcon, MicrophoneIcon, TranscriptListIcon } from "./Icons";

export function TranscriptDrawer() {
  const voiceSession = useGameStore((s) => s.voiceSession);
  const open = useGameStore((s) => s.transcriptDrawerOpen);
  const setOpen = useGameStore((s) => s.setTranscriptDrawerOpen);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (open) {
      bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [open, voiceSession?.turns.length]);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        setOpen(false);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, setOpen]);

  if (!voiceSession || !open) return null;

  return (
    <aside
      aria-label="Riwayat Transkrip Percakapan"
      className="fixed right-3 top-3 z-50 flex max-h-[52dvh] w-[min(22rem,calc(100vw-1.5rem))] flex-col overflow-hidden rounded-xl border border-[#CBD9E2] bg-white text-[#0F2430] shadow-[0_12px_32px_rgba(15,36,48,0.18)] sm:right-4 sm:top-4 sm:max-h-[56dvh]"
    >
      <div className="flex items-center justify-between gap-2 border-b border-[#CBD9E2] bg-[#F4F8FA] px-3.5 py-2.5">
        <div className="flex items-center gap-2">
          <TranscriptListIcon className="h-4 w-4 text-[#0D7377]" />
          <span className="text-xs font-bold text-[#0F2430]">
            Transkrip Sesi ({voiceSession.turns.length})
          </span>
        </div>
        <button
          type="button"
          onClick={() => setOpen(false)}
          aria-label="Tutup panel transkrip"
          className="flex h-9 w-9 items-center justify-center rounded-lg text-[#415A6B] transition-colors hover:bg-white hover:text-[#0F2430]"
        >
          <CloseIcon className="h-4 w-4" />
        </button>
      </div>

      <div className="flex-1 space-y-2.5 overflow-y-auto p-3.5 text-xs">
        {voiceSession.turns.map((turn) => {
          const isStudent = turn.speaker === "student";
          const timeLabel = new Date(turn.timestamp).toLocaleTimeString(
            "id-ID",
            {
              hour: "2-digit",
              minute: "2-digit",
            },
          );
          return (
            <div
              key={turn.id}
              className={`rounded-lg border p-2.5 ${
                isStudent
                  ? "border-[#0D7377]/30 bg-[#E6F4F4]"
                  : "border-[#CBD9E2] bg-[#F4F8FA]"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span
                  className={`font-bold ${
                    isStudent ? "text-[#0A5B5E]" : "text-[#92400E]"
                  }`}
                >
                  {turn.speakerName}
                </span>
                <span className="flex items-center gap-1 text-[10px] text-[#415A6B]">
                  {turn.viaVoice && (
                    <MicrophoneIcon className="h-3 w-3 text-[#0D7377]" />
                  )}
                  <span className="font-mono-code">{timeLabel}</span>
                </span>
              </div>
              <p className="mt-1 leading-relaxed text-[#0F2430]">{turn.text}</p>
            </div>
          );
        })}
        <div ref={bottomRef} />
      </div>
    </aside>
  );
}
