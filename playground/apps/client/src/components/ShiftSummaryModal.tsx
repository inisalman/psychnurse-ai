import { useEffect } from "react";
import { WARD_CASES, getWardCaseById } from "@playground/shared";
import { useGameStore } from "../store/useGameStore";
import {
  getSpOptionsForCase,
  type SimDebriefCriterion,
} from "../services/sessionAdapter";
import { AlertNoticeIcon, CheckMarkIcon, CloseIcon } from "./Icons";

const CRITERION_LABELS: Record<string, string> = {
  non_judgemental: "Komunikasi Non-Menghakimi",
  empathy: "Empati & Validasi Perasaan",
  realistic_praise: "Pujian Konkret & Realistis",
  respects_refusal: "Menghormati Penolakan",
  assessment: "Pengkajian Konteks SP",
  positive_aspects: "Identifikasi Aspek Positif & Kemampuan",
  explanation: "Penjelasan Langkah / Materi",
  offer: "Penawaran Latihan / Rencana",
  willingness: "Kesediaan Pasien",
  practice: "Percobaan Verbal Pasien",
  principles_covered: "Prinsip Patuh Minum Obat",
  commitment: "Komitmen Rencana Obat",
  plan_agreed: "Kesepakatan Rencana Jadwal",
  physical_execution: "Pelaksanaan Fisik Aktivitas",
  evaluation: "Evaluasi Pemahaman & Perasaan",
};

function formatStatusMeta(status: string): {
  label: string;
  className: string;
} {
  switch (status) {
    case "met":
      return {
        label: "Terpenuhi",
        className: "border-[#166534]/25 bg-[#DCFCE7] text-[#166534]",
      };
    case "willing":
      return {
        label: "Bersedia",
        className: "border-[#166534]/25 bg-[#DCFCE7] text-[#166534]",
      };
    case "not_met":
      return {
        label: "Belum Terpenuhi",
        className: "border-[#991B1B]/25 bg-[#FEE2E2] text-[#991B1B]",
      };
    case "incorrect":
      return {
        label: "Perlu Perbaikan",
        className: "border-[#991B1B]/25 bg-[#FEE2E2] text-[#991B1B]",
      };
    case "declined":
      return {
        label: "Pasien Belum Siap",
        className: "border-[#B45309]/30 bg-[#FEF3C7] text-[#92400E]",
      };
    case "not_offered":
      return {
        label: "Belum Ditawarkan",
        className: "border-[#CBD9E2] bg-[#F4F8FA] text-[#415A6B]",
      };
    case "not_asked":
      return {
        label: "Belum Ditanyakan",
        className: "border-[#CBD9E2] bg-[#F4F8FA] text-[#415A6B]",
      };
    case "not_practiced":
      return {
        label: "Belum Dicoba",
        className: "border-[#B45309]/30 bg-[#FEF3C7] text-[#92400E]",
      };
    case "insufficient_evidence":
      return {
        label: "Bukti Belum Cukup",
        className: "border-[#CBD9E2] bg-[#F4F8FA] text-[#415A6B]",
      };
    case "not_evaluable":
      return {
        label: "Tidak Dapat Dievaluasi",
        className: "border-[#CBD9E2] bg-[#F4F8FA] text-[#415A6B]",
      };
    case "not_applicable":
      return {
        label: "Tidak Berlaku",
        className: "border-[#CBD9E2] bg-[#F4F8FA] text-[#415A6B]",
      };
    default:
      return {
        label: status.replace(/_/g, " "),
        className: "border-[#CBD9E2] bg-[#F4F8FA] text-[#415A6B]",
      };
  }
}

function CriterionCard({
  criterionKey,
  item,
}: {
  criterionKey: string;
  item: SimDebriefCriterion;
}) {
  const title =
    CRITERION_LABELS[criterionKey] || criterionKey.replace(/_/g, " ");
  const badge = formatStatusMeta(item.status);

  return (
    <div className="rounded-lg border border-[#CBD9E2] bg-white p-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-xs font-bold text-[#0F2430]">{title}</span>
        <span
          className={`rounded border px-2 py-0.5 text-[11px] font-semibold ${badge.className}`}
        >
          {badge.label}
        </span>
      </div>
      {item.quotes && item.quotes.length > 0 && (
        <div className="mt-1.5 space-y-1">
          {item.quotes.map((quote, idx) => (
            <p
              key={`${criterionKey}-q-${idx}`}
              className="border-l-2 border-[#0D7377]/45 pl-2 text-[11px] italic leading-relaxed text-[#415A6B]"
            >
              &ldquo;{quote}&rdquo;
            </p>
          ))}
        </div>
      )}
      {item.note && (
        <p className="mt-1.5 text-[11px] leading-relaxed text-[#415A6B]">
          {item.note}
        </p>
      )}
    </div>
  );
}

export function ShiftSummaryModal() {
  const open = useGameStore((s) => s.shiftSummaryOpen);
  const profile = useGameStore((s) => s.profile);
  const activeCaseId = useGameStore((s) => s.activeCaseId);
  const chosenMeetingLocation = useGameStore((s) => s.chosenMeetingLocation);
  const openingApproach = useGameStore((s) => s.openingApproach);
  const sessionTurnCount = useGameStore((s) => s.sessionTurnCount);
  const latestDebrief = useGameStore((s) => s.latestDebrief);
  const latestSessionMeta = useGameStore((s) => s.latestSessionMeta);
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

  const activeCase = getWardCaseById(activeCaseId) ?? WARD_CASES[0];
  const patientName = activeCase.patientName || "Pasien";
  const patientAge = activeCase.patientAge ? `${activeCase.patientAge} th` : "";
  const defaultArea = activeCase.npcSpawn?.areaLabel || "Bangsal Jiwa";

  const approachSummary =
    openingApproach === "direct_recovered"
      ? `Sempat terburu-buru di awal, lalu memperbaiki nada menjadi lebih tenang saat ${patientName} menjaga jarak.`
      : "Membuka percakapan dengan tenang, memperkenalkan diri, dan meminta izin sebelum duduk menemani.";

  const locationSummary = chosenMeetingLocation || defaultArea;

  const debriefSp = (latestDebrief?.sp || latestSessionMeta?.sp || "SP1") as string;
  const debriefSpInfo = getSpOptionsForCase(activeCase.id).find(
    (opt) => opt.id === debriefSp,
  );

  const completedBeats = [
    "Lapor shift pagi dan membaca catatan handover di Nurse Station",
    `Mengamati kondisi awal ${patientName} di ${defaultArea} sebelum menyapa`,
    sessionTurnCount > 0
      ? `Mendampingi ${patientName} di ${locationSummary} (${sessionTurnCount} giliran percakapan tercatat)`
      : `Memberi pilihan tempat dan mendampingi sesi di ${locationSummary}`,
    "Menutup pertemuan dengan baik dan kembali melapor ke Ns. Rina",
  ];

  const commEntries = latestDebrief
    ? Object.entries(latestDebrief.communication || {})
    : [];
  const spEntries = latestDebrief
    ? Object.entries(latestDebrief.sp_execution || {})
    : [];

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
      <div
        className={`w-full max-h-[calc(100dvh-2rem)] overflow-y-auto rounded-xl border border-[#CBD9E2] bg-white p-5 text-[#0F2430] shadow-[0_14px_36px_rgba(15,36,48,0.20)] sm:p-6 ${
          latestDebrief ? "max-w-2xl" : "max-w-lg"
        }`}
      >
        <div className="flex items-start justify-between gap-3 border-b border-[#CBD9E2] pb-4">
          <div>
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="inline-block rounded-md bg-[#DCFCE7] px-2.5 py-0.5 text-xs font-semibold text-[#166534]">
                Post-Conference Shift Pagi
              </span>
              {latestDebrief && (
                <span className="inline-block rounded-md bg-[#E6F4F4] px-2.5 py-0.5 text-xs font-semibold text-[#0A5B5E]">
                  {debriefSp}
                  {debriefSpInfo ? ` · ${debriefSpInfo.title}` : ""}
                </span>
              )}
              {latestDebrief?.verification?.verified && (
                <span className="inline-block rounded-md border border-[#166534]/25 bg-[#F0FDF4] px-2 py-0.5 text-[11px] font-semibold text-[#166534]">
                  Quote-Verified ({latestDebrief.verification.checked_quotes}{" "}
                  kutipan)
                </span>
              )}
            </div>
            <h2
              id="shift-summary-title"
              className="mt-2 text-lg font-bold text-[#0F2430]"
            >
              Ringkasan Refleksi &amp; Debrief Formatif
            </h2>
            <p className="mt-0.5 text-xs text-[#415A6B]">
              Mahasiswa:{" "}
              <strong className="text-[#0F2430]">{profile?.name}</strong> |
              Kasus: {patientName}
              {patientAge ? ` (${patientAge}, ${activeCase.diagnosisLabel})` : ` (${activeCase.diagnosisLabel})`}
              {latestSessionMeta?.llmModelLabel
                ? ` | AI: ${latestSessionMeta.llmModelLabel}`
                : ""}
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

          {latestDebrief ? (
            <div className="space-y-4 rounded-xl border border-[#0D7377]/30 bg-[#F4F8FA] p-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-wide text-[#0A5B5E]">
                  Ringkasan Evaluasi Klinis ({debriefSp})
                </p>
                <p className="mt-1 text-xs leading-relaxed text-[#0F2430]">
                  {latestDebrief.summary}
                </p>
              </div>

              {commEntries.length > 0 && (
                <div>
                  <p className="text-[11px] font-bold uppercase tracking-wide text-[#415A6B]">
                    Komunikasi Terapeutik
                  </p>
                  <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
                    {commEntries.map(([key, item]) => (
                      <CriterionCard key={key} criterionKey={key} item={item} />
                    ))}
                  </div>
                </div>
              )}

              {spEntries.length > 0 && (
                <div>
                  <p className="text-[11px] font-bold uppercase tracking-wide text-[#415A6B]">
                    Pelaksanaan {debriefSp}
                  </p>
                  <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
                    {spEntries.map(([key, item]) => (
                      <CriterionCard key={key} criterionKey={key} item={item} />
                    ))}
                  </div>
                </div>
              )}

              {latestDebrief.next_attempt_suggestion?.action && (
                <div className="rounded-lg border border-[#0D7377]/35 bg-[#E6F4F4] p-3 text-xs leading-relaxed text-[#0A5B5E]">
                  <p className="font-bold">Saran untuk Percobaan Berikutnya</p>
                  <p className="mt-1">
                    {latestDebrief.next_attempt_suggestion.action}
                  </p>
                </div>
              )}
            </div>
          ) : (
            <div className="rounded-lg border border-[#B45309]/30 bg-[#FEF3C7] p-3.5 text-xs leading-relaxed text-[#92400E]">
              <div className="flex items-center gap-1.5 font-bold">
                <AlertNoticeIcon className="h-4 w-4 shrink-0" />
                <span>Debrief Formatif Live Belum Tersedia</span>
              </div>
              <p className="mt-1">
                Sesi ini berjalan dalam mode pratinjau lokal atau ditutup
                sebelum terhubung ke backend PsychNurse AI. Pastikan server
                simulator aktif untuk mendapatkan evaluasi rubrik SP1–SP4
                berbasis kutipan transkrip.
              </p>
            </div>
          )}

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
