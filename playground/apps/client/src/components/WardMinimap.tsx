import {
  TILE_SIZE,
  WARD_MAP,
  getWardCaseById,
} from "@playground/shared";
import { useGameStore } from "../store/useGameStore";
import { CloseIcon, MapLayoutIcon } from "./Icons";

export function WardMinimap() {
  const playerPos = useGameStore((s) => s.playerPos);
  const patientPos = useGameStore((s) => s.patientPos);
  const activeCaseId = useGameStore((s) => s.activeCaseId);
  const storyStep = useGameStore((s) => s.storyStep);
  const escortDestination = useGameStore((s) => s.escortDestination);
  const minimapOpen = useGameStore((s) => s.minimapOpen);
  const toggleMinimap = useGameStore((s) => s.toggleMinimap);

  const activeCase = getWardCaseById(activeCaseId);
  const worldWidth = WARD_MAP.width * TILE_SIZE;
  const worldHeight = WARD_MAP.height * TILE_SIZE;

  const playerPctX = Math.min(97, Math.max(3, (playerPos.x / worldWidth) * 100));
  const playerPctY = Math.min(97, Math.max(3, (playerPos.y / worldHeight) * 100));

  const patientPctX = patientPos
    ? Math.min(97, Math.max(3, (patientPos.x / worldWidth) * 100))
    : null;
  const patientPctY = patientPos
    ? Math.min(97, Math.max(3, (patientPos.y / worldHeight) * 100))
    : null;

  const indoorSplitPct = ((WARD_MAP.indoorMaxRow + 0.5) / WARD_MAP.height) * 100;

  return (
    <div className="pointer-events-auto flex flex-col items-end gap-2">
      <button
        type="button"
        onClick={toggleMinimap}
        aria-expanded={minimapOpen}
        aria-controls="ward-minimap-panel"
        className="flex min-h-11 items-center gap-2 rounded-lg border border-[#7A94A6] bg-white px-3 py-2 text-xs font-semibold text-[#0F2430] shadow-[0_4px_14px_rgba(15,36,48,0.10)] transition-colors hover:bg-[#F4F8FA] sm:px-3.5"
      >
        <MapLayoutIcon className="h-4 w-4 text-[#0D7377]" />
        <span className="sm:hidden">{minimapOpen ? "Tutup" : "Denah"}</span>
        <span className="hidden sm:inline">
          {minimapOpen ? "Tutup Denah" : "Denah Bangsal"}
        </span>
        <kbd className="font-mono-code hidden rounded border border-[#CBD9E2] bg-[#F4F8FA] px-1.5 py-0.5 text-[10px] font-semibold text-[#415A6B] lg:inline">
          M
        </kbd>
      </button>

      {minimapOpen && (
        <section
          id="ward-minimap-panel"
          aria-label="Denah Bangsal Jiwa dan Taman Bangsal"
          className="fixed right-3 top-[4.25rem] z-40 w-[min(14rem,calc(100vw-1.5rem))] rounded-xl border border-[#CBD9E2] bg-white p-2.5 shadow-[0_4px_14px_rgba(15,36,48,0.12)] sm:static sm:w-56"
        >
          <div className="mb-2 flex items-center justify-between">
            <span className="text-xs font-bold text-[#0F2430]">
              Denah Bangsal
            </span>
            <button
              type="button"
              onClick={toggleMinimap}
              aria-label="Perkecil denah bangsal"
              className="flex h-7 w-7 items-center justify-center rounded-md text-[#415A6B] transition-colors hover:bg-[#F4F8FA] hover:text-[#0F2430]"
            >
              <CloseIcon className="h-3.5 w-3.5" />
            </button>
          </div>

          <div
            className="relative w-full overflow-hidden rounded-lg border border-[#7A94A6]"
            style={{ aspectRatio: `${WARD_MAP.width} / ${WARD_MAP.height}` }}
          >
            <div
              className="absolute inset-x-0 top-0 bg-[#E8F0F5]"
              style={{ height: `${indoorSplitPct}%` }}
            />
            <div
              className="absolute inset-x-0 bottom-0 bg-[#8CD190]"
              style={{ top: `${indoorSplitPct}%` }}
            />

            <div
              className="absolute inset-x-0 h-[2px] bg-[#7A94A6]"
              style={{ top: `${indoorSplitPct}%` }}
            />
            <div
              className="absolute h-[4px] bg-[#E8F0F5]"
              style={{
                top: `calc(${indoorSplitPct}% - 1px)`,
                left: `${(15 / WARD_MAP.width) * 100}%`,
                width: `${(5 / WARD_MAP.width) * 100}%`,
              }}
            />

            {/* Penanda Nurse Station */}
            <div
              title="Nurse Station (Ns. Rina)"
              className={`absolute rounded-[2px] border ${
                storyStep === "report_preceptor" ||
                storyStep === "pick_case" ||
                storyStep === "return_debrief"
                  ? "border-2 border-[#B45309] bg-[#FEF3C7]"
                  : "border-[#0D7377] bg-[#0D7377]/25"
              }`}
              style={{
                left: `${(3 / WARD_MAP.width) * 100}%`,
                top: `${(4 / WARD_MAP.height) * 100}%`,
                width: `${(6 / WARD_MAP.width) * 100}%`,
                height: `${(3 / WARD_MAP.height) * 100}%`,
              }}
            />

            {/* Zona Privasi & Highlight Tujuan Escort */}
            {WARD_MAP.audioZones.map((zone) => {
              const isEscortTarget =
                storyStep === "escort_patient" &&
                escortDestination === zone.zoneId;
              return (
                <div
                  key={zone.zoneId}
                  title={zone.label}
                  className={`absolute rounded-[2px] border ${
                    isEscortTarget
                      ? "border-2 border-[#B45309] bg-[#FEF3C7]/90"
                      : zone.section === "outdoor"
                        ? "border-[#8F5A2E] bg-[#C8915C]/75"
                        : zone.privacy === "private"
                          ? "border-[#92400E]/70 bg-[#F5EFE6]"
                          : "border-[#0D7377]/65 bg-[#CFEAE9]"
                  }`}
                  style={{
                    left: `${(zone.tileX / WARD_MAP.width) * 100}%`,
                    top: `${(zone.tileY / WARD_MAP.height) * 100}%`,
                    width: `${(zone.widthTiles / WARD_MAP.width) * 100}%`,
                    height: `${(zone.heightTiles / WARD_MAP.height) * 100}%`,
                  }}
                />
              );
            })}

            <div
              className="absolute rounded-sm border border-[#0D7377]/50 bg-[#7DD3FC]"
              style={{
                left: `${(16 / WARD_MAP.width) * 100}%`,
                top: `${(26 / WARD_MAP.height) * 100}%`,
                width: `${(3 / WARD_MAP.width) * 100}%`,
                height: `${(3 / WARD_MAP.height) * 100}%`,
              }}
            />

            <span className="pointer-events-none absolute left-1.5 top-1 text-[8px] font-bold text-[#0F2430]">
              Bangsal
            </span>
            <span
              className="pointer-events-none absolute left-1.5 text-[8px] font-bold text-[#0F2430]"
              style={{ top: `calc(${indoorSplitPct}% + 3px)` }}
            >
              Taman
            </span>

            {/* Titik Pasien Aktif (live mengikuti saat escort!) */}
            {patientPctX !== null && patientPctY !== null && activeCase && (
              <div
                title={`${activeCase.patientName} (Pasien)`}
                className="absolute h-2.5 w-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-[1.5px] border-white bg-[#B45309]"
                style={{ left: `${patientPctX}%`, top: `${patientPctY}%` }}
              />
            )}

            {/* Titik Posisi Mahasiswa */}
            <div
              title="Posisi Anda"
              className="absolute h-3 w-3 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white bg-[#0D7377] shadow-sm"
              style={{ left: `${playerPctX}%`, top: `${playerPctY}%` }}
            />
          </div>

          <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-[#415A6B]">
            <span className="flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-full bg-[#0D7377]" />
              <span>Anda</span>
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-sm border border-[#0D7377] bg-[#0D7377]/25" />
              <span>Ns. Rina</span>
            </span>
            {activeCase && (
              <span className="flex items-center gap-1.5 font-semibold text-[#92400E]">
                <span className="h-2.5 w-2.5 rounded-full bg-[#B45309]" />
                <span>{activeCase.patientName}</span>
              </span>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
