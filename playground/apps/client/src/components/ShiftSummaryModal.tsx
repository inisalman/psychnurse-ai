import { useEffect } from "react";
import { useGameStore } from "../store/useGameStore";
import { AlertNoticeIcon, CheckMarkIcon, CloseIcon } from "./Icons";

export function ShiftSummaryModal() {
  const open = useGameStore((s) => s.shiftSummaryOpen);
  const profile = useGameStore((s) => s.profile);
  const chosenMeetingLocation = useGameStore((s) => s.chosenMeetingLocation);
  const openingApproach = useGameStore((s) => s.openingApproach);
  const sessionTurnCount = useGameStore((s) => s.sessionTurnCount);
  const closeShiftSummary = useGameStore((s) => s.closeShiftSummary);
  const resetShiftStory = useGameStore((s) => s.resetShiftStory);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        closeShiftSummary();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, closeShiftSummary]);

  if (!open) return null;

  const approachSummary =
    openingApproach === "direct_recovered"
      ? "Sempat langsung mengajak latihan, lalu memperbaiki nada menjadi lebih tenang saat Ardi menjaga jarak."
      : "Membuka percakapan dengan tenang, memperkenalkan diri, dan meminta izin sebelum duduk menemani.";

  const locationSummary =
    chosenMeetingLocation || "Taman Bangsal (Bangku Barat)";

  const completedBeats = [
    "Lapor shift pagi dan membaca catatan handover di Nurse Station",
    "Mengamati kondisi awal Ardi di Taman Bangsal sebelum menyapa",
    sessionTurnCount > 0
      ? `Mendampingi Ardi di ${locationSummary} (${sessionTurnCount} giliran percakapan tercatat)`
      : `Memberi pilihan tempat dan mendampingi sesi di ${locationSummary}`,
    "Menutup pertemuan dengan baik dan kembali melapor ke Ns. Rina",
  ];

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="shift-summary-title"
      onClick={(e) => {
        if (e.target === e.currentTarget) closeShiftSummary();
      }}
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#0F2430]/40 p-4"
    >
      <div className="w-full max-w-lg max-h-[calc(100dvh-2rem)] overflow-y-auto rounded-xl border border-[#CBD9E2] bg-white p-5 text-[#0F2430] shadow-[0_14px_36px_rgba(15,36,48,0.20)] sm:p-6">
        <div className="flex items-start justify-between gap-3 border-b border-[#CBD9E2] pb-4">
          <div>
            <span className="inline-block rounded-md bg-[#DCFCE7] px-2.5 py-0.5 text-xs font-semibold text-[#166534]">
              Post-Conference Shift Pagi
            </span>
            <h2
              id="shift-summary-title"
              className="mt-2 text-lg font-bold text-[#0F2430]"
            >
              Ringkasan Refleksi Shift
            </h2>
            <p className="mt-0.5 text-xs text-[#415A6B]">
              Mahasiswa: <strong className="text-[#0F2430]">{profile?.name}</strong>{" "}
              | Kasus: Ardi (32 th, Halusinasi Auditori)
            </p>
          </div>
          <button
            type="button"
            onClick={closeShiftSummary}
            aria-label="Tutup ringkasan refleksi shift"
            className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg border border-[#7A94A6] bg-white text-[#0F2430] transition-colors hover:bg-[#F4F8FA]"
          >
            <CloseIcon className="h-4 w-4" />
          </button>
        </div>

        <div className="mt-4 space-y-4">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div className="rounded-lg border border-[#CBD9E2] bg-[#F4F8FA] p-3.5">
              <p className="text-[11px] font-bold uppercase tracking-wide text-[#415A6B]">
                Lokasi Pertemuan Dipilih
              </p>
              <p className="mt-1 text-sm font-bold text-[#0A5B5E]">
                {locationSummary}
              </p>
            </div>
            <div className="rounded-lg border border-[#CBD9E2] bg-[#F4F8FA] p-3.5">
              <p className="text-[11px] font-bold uppercase tracking-wide text-[#415A6B]">
                Status Alur Cerita
              </p>
              <p className="mt-1 text-sm font-bold text-[#166534]">
                5/5 Langkah Tuntas
              </p>
            </div>
          </div>

          <div className="rounded-lg border border-[#CBD9E2] bg-white p-3.5">
            <p className="text-xs font-bold text-[#0F2430]">
              Catatan Pendekatan Pembuka
            </p>
            <p className="mt-1 text-xs leading-relaxed text-[#415A6B]">
              {approachSummary}
            </p>
          </div>

          <div>
            <p className="text-xs font-bold uppercase tracking-wide text-[#415A6B]">
              Tahapan Shift yang Diselesaikan
            </p>
            <ul className="mt-2 space-y-2">
              {completedBeats.map((beat) => (
                <li
                  key={beat}
                  className="flex items-start gap-2 text-xs leading-relaxed text-[#0F2430]"
                >
                  <span className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded bg-[#DCFCE7] text-[#166534]">
                    <CheckMarkIcon className="h-3 w-3" />
                  </span>
                  <span>{beat}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-lg border border-[#B45309]/30 bg-[#FEF3C7] p-3.5 text-xs leading-relaxed text-[#92400E]">
            <div className="flex items-center gap-1.5 font-bold">
              <AlertNoticeIcon className="h-4 w-4 shrink-0" />
              <span>Tahap Berikutnya: Integrasi Percakapan AI SP1</span>
            </div>
            <p className="mt-1">
              Ringkasan ini mencatat alur eksplorasi dan pilihan lokasi Anda di
              bangsal. Penilaian rubrik komunikasi SP1-SP4 penuh akan terhubung
              saat sesi dialog AI Ardi diaktifkan.
            </p>
          </div>
        </div>

        <div className="mt-5 flex flex-wrap gap-2.5 border-t border-[#CBD9E2] pt-4">
          <button
            type="button"
            onClick={resetShiftStory}
            className="min-h-11 flex-1 rounded-lg border border-[#7A94A6] bg-white px-4 py-2 text-xs font-semibold text-[#0F2430] transition-colors hover:bg-[#F4F8FA] sm:text-sm"
          >
            Ulangi Shift (Coba Rute Lain)
          </button>
          <button
            type="button"
            onClick={closeShiftSummary}
            className="min-h-11 flex-1 rounded-lg bg-[#0D7377] px-4 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#0A5B5E] sm:text-sm"
          >
            Lanjut Jelajah Bangsal
          </button>
        </div>
      </div>
    </div>
  );
}
