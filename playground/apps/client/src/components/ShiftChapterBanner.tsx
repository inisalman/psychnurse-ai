import { useEffect } from "react";
import { useGameStore } from "../store/useGameStore";

export function ShiftChapterBanner() {
  const show = useGameStore((s) => s.showChapterBanner);
  const dismiss = useGameStore((s) => s.dismissChapterBanner);

  useEffect(() => {
    if (!show) return;
    const timer = window.setTimeout(() => {
      dismiss();
    }, 2800);
    return () => window.clearTimeout(timer);
  }, [show, dismiss]);

  if (!show) return null;

  return (
    <div className="pointer-events-none fixed inset-x-0 bottom-48 z-30 flex justify-center px-4 sm:bottom-auto sm:top-20">
      <button
        type="button"
        onClick={dismiss}
        className="pointer-events-auto rounded-xl border border-[#0D7377]/40 bg-white px-5 py-3 text-center shadow-[0_8px_24px_rgba(15,36,48,0.14)] transition-opacity"
      >
        <p className="font-mono-code text-[11px] font-semibold uppercase tracking-wider text-[#0A5B5E]">
          Shift Pagi | Hari 1
        </p>
        <p className="mt-0.5 text-base font-bold text-[#0F2430]">
          Bangsal Keperawatan Jiwa
        </p>
        <p className="mt-0.5 text-xs text-[#415A6B]">
          Lapor ke Ns. Rina di Nurse Station untuk memulai operan kasus
        </p>
      </button>
    </div>
  );
}
