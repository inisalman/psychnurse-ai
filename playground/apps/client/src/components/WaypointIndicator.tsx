import { useGameStore } from "../store/useGameStore";
import { CompassArrowIcon } from "./Icons";

export function WaypointIndicator() {
  const hint = useGameStore((s) => s.waypointHint);
  const hudPanelOpen = useGameStore((s) => s.hudPanelOpen);
  const minimapOpen = useGameStore((s) => s.minimapOpen);

  if (!hint || !hint.visible) return null;

  const deg = Math.round((hint.angleRad * 180) / Math.PI);
  const hideOnMobileDrawer = hudPanelOpen || minimapOpen;

  return (
    <div
      aria-live="polite"
      className={`pointer-events-none fixed left-1/2 top-[4.25rem] z-20 -translate-x-1/2 px-3 sm:top-4 ${
        hideOnMobileDrawer ? "hidden sm:block" : ""
      }`}
    >
      <div className="flex items-center gap-2 rounded-lg border border-[#B45309]/40 bg-[#FEF3C7] px-3 py-1.5 text-xs font-semibold text-[#92400E] shadow-[0_4px_12px_rgba(15,36,48,0.10)]">
        <span
          className="inline-flex h-5 w-5 shrink-0 items-center justify-center rounded bg-[#B45309] text-white"
          style={{ transform: `rotate(${deg}deg)` }}
        >
          <CompassArrowIcon className="h-3.5 w-3.5" />
        </span>
        <span className="max-w-[52vw] truncate sm:max-w-xs">{hint.label}</span>
        <span className="font-mono-code shrink-0 text-[11px] text-[#92400E]">
          {hint.distanceTiles}m
        </span>
      </div>
    </div>
  );
}
