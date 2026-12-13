import { useEffect, useMemo, useState } from "react";
import {
  WARD_CASES,
  WARD_ZONE_GUIDANCE,
  type WardCaseDefinition,
} from "@playground/shared";
import { renderPatientPreviewDataUrl } from "../game/pixelArtGenerator";
import { useGameStore } from "../store/useGameStore";
import { acceptWardCase } from "../story/shiftDialogues";
import {
  AlertNoticeIcon,
  CheckMarkIcon,
  ClipboardCaseIcon,
  CloseIcon,
  LocationPinIcon,
} from "./Icons";

export function NurseStationModal() {
  const open = useGameStore((s) => s.nurseModalOpen);
  const tab = useGameStore((s) => s.nurseModalTab);
  const profile = useGameStore((s) => s.profile);
  const activeCaseId = useGameStore((s) => s.activeCaseId);
  const openNurseModal = useGameStore((s) => s.openNurseModal);
  const closeNurseModal = useGameStore((s) => s.closeNurseModal);

  const [selectedCaseId, setSelectedCaseId] = useState<string>(
    activeCaseId || WARD_CASES[0].id,
  );

  useEffect(() => {
    if (open && activeCaseId) {
      setSelectedCaseId(activeCaseId);
    }
  }, [open, activeCaseId]);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        closeNurseModal();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, closeNurseModal]);

  const selectedCase: WardCaseDefinition = useMemo(
    () => WARD_CASES.find((c) => c.id === selectedCaseId) ?? WARD_CASES[0],
    [selectedCaseId],
  );

  const patientAvatarUrl = useMemo(
    () => renderPatientPreviewDataUrl(selectedCase.spriteKey),
    [selectedCase.spriteKey],
  );

  if (!open) return null;

  const isSelectedActive = activeCaseId === selectedCase.id;

  const handleActivateCase = () => {
    if (selectedCase.status !== "available") return;
    acceptWardCase(selectedCase.id);
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="nurse-station-title"
      onClick={(e) => {
        if (e.target === e.currentTarget) closeNurseModal();
      }}
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#0F2430]/40 p-3 sm:p-5"
    >
      <div className="flex max-h-[calc(100dvh-1.5rem)] w-full max-w-4xl flex-col overflow-hidden rounded-xl border border-[#CBD9E2] bg-white text-[#0F2430] shadow-[0_14px_36px_rgba(15,36,48,0.20)] sm:max-h-[calc(100dvh-2.5rem)]">
        {/* Header Modal */}
        <div className="flex items-start justify-between gap-3 border-b border-[#CBD9E2] bg-[#F4F8FA] px-4 py-3.5 sm:px-6">
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <ClipboardCaseIcon className="h-4 w-4 shrink-0 text-[#0D7377]" />
              <span className="text-xs font-semibold text-[#0A5B5E]">
                Nurse Station Bangsal Jiwa
              </span>
            </div>
            <h2
              id="nurse-station-title"
              className="mt-1 text-base font-bold text-[#0F2430] sm:text-lg"
            >
              Papan Kasus &amp; Panduan Bangsal
            </h2>
          </div>

          <button
            type="button"
            onClick={closeNurseModal}
            aria-label="Tutup Papan Kasus Nurse Station"
            className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg border border-[#7A94A6] bg-white text-[#0F2430] transition-colors hover:bg-[#E6F4F4]"
          >
            <CloseIcon className="h-4 w-4" />
          </button>
        </div>

        {/* Tab Navigasi */}
        <div
          role="tablist"
          aria-label="Menu Nurse Station"
          className="flex gap-2 border-b border-[#CBD9E2] bg-white px-4 py-2.5 sm:px-6"
        >
          <button
            type="button"
            role="tab"
            aria-selected={tab === "cases"}
            onClick={() => openNurseModal("cases")}
            className={`min-h-11 rounded-lg border px-3.5 py-2 text-xs font-semibold transition-colors sm:text-sm ${
              tab === "cases"
                ? "border-[#0D7377] bg-[#E6F4F4] text-[#0A5B5E]"
                : "border-[#CBD9E2] bg-white text-[#415A6B] hover:bg-[#F4F8FA] hover:text-[#0F2430]"
            }`}
          >
            Daftar Kasus &amp; Rekam Medis
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={tab === "guide"}
            onClick={() => openNurseModal("guide")}
            className={`min-h-11 rounded-lg border px-3.5 py-2 text-xs font-semibold transition-colors sm:text-sm ${
              tab === "guide"
                ? "border-[#0D7377] bg-[#E6F4F4] text-[#0A5B5E]"
                : "border-[#CBD9E2] bg-white text-[#415A6B] hover:bg-[#F4F8FA] hover:text-[#0F2430]"
            }`}
          >
            Panduan Zona &amp; Kontrol
          </button>
        </div>

        {/* Isi Modal */}
        <div className="min-h-0 flex-1 overflow-y-auto p-4 sm:p-6">
          {tab === "cases" ? (
            <div className="grid grid-cols-1 gap-5 md:grid-cols-[248px_1fr]">
              {/* Kolom Kiri: Daftar Diagnosis Kurikulum PsychNurse */}
              <div className="min-w-0">
                <p className="mb-2 text-xs font-bold uppercase tracking-wide text-[#415A6B]">
                  Diagnosis Bangsal ({WARD_CASES.length})
                </p>
                <div className="space-y-1.5">
                  {WARD_CASES.map((item) => {
                    const selected = item.id === selectedCase.id;
                    const active = item.id === activeCaseId;
                    const available = item.status === "available";
                    return (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => setSelectedCaseId(item.id)}
                        className={`flex min-h-11 w-full flex-col gap-1 rounded-lg border px-3 py-2.5 text-left transition-colors ${
                          selected
                            ? "border-[#0D7377] bg-[#E6F4F4]"
                            : "border-[#CBD9E2] bg-white hover:bg-[#F4F8FA]"
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="font-mono-code text-[11px] font-semibold text-[#415A6B]">
                            {item.diagnosisCode}
                          </span>
                          {available ? (
                            <span className="rounded bg-[#DCFCE7] px-1.5 py-0.5 text-[10px] font-semibold text-[#166534]">
                              {active ? "Fokus Aktif" : "Tersedia"}
                            </span>
                          ) : (
                            <span className="rounded bg-[#F4F8FA] px-1.5 py-0.5 text-[10px] font-semibold text-[#415A6B]">
                              Segera hadir
                            </span>
                          )}
                        </div>
                        <span className="text-xs font-bold text-[#0F2430] sm:text-[13px]">
                          {item.diagnosisLabel}
                        </span>
                        <span className="text-[11px] text-[#415A6B]">
                          {item.patientName
                            ? `Pasien: ${item.patientName} (${item.patientAge} th)`
                            : "Pasien belum tersedia"}
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Kolom Kanan: Detail Rekam Medis Singkat atau Status Segera Hadir */}
              <div className="min-w-0">
                {selectedCase.status === "available" ? (
                  <div className="space-y-4">
                    {/* Header Identitas Pasien */}
                    <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#CBD9E2] bg-[#F4F8FA] p-4">
                      <div className="flex items-center gap-3.5">
                        <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-lg border border-[#CBD9E2] bg-white">
                          {patientAvatarUrl ? (
                            <img
                              src={patientAvatarUrl}
                              alt={`Sprite pasien ${selectedCase.patientName}`}
                              width={48}
                              height={48}
                              className="pixel-img h-12 w-12"
                            />
                          ) : null}
                        </div>
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <h3 className="text-base font-bold text-[#0F2430]">
                              {selectedCase.patientName} ({selectedCase.patientAge} th)
                            </h3>
                            <span className="rounded-md bg-[#E6F4F4] px-2 py-0.5 text-[11px] font-semibold text-[#0A5B5E]">
                              Pasien Simulasi (Fiktif)
                            </span>
                          </div>
                          <p className="mt-0.5 text-xs font-medium text-[#415A6B]">
                            {selectedCase.patientGender} | {selectedCase.diagnosisLabel} |{" "}
                            <span className="font-mono-code font-semibold text-[#0F2430]">
                              {selectedCase.activeSpLabel}
                            </span>
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Lokasi Pasien di Bangsal */}
                    <div className="flex items-start gap-2.5 rounded-lg border border-[#CBD9E2] bg-white p-3.5 text-xs text-[#0F2430]">
                      <LocationPinIcon className="mt-0.5 h-4 w-4 shrink-0 text-[#B45309]" />
                      <div>
                        <p className="font-semibold text-[#0F2430]">
                          Catatan Lokasi Terakhir di Bangsal
                        </p>
                        <p className="mt-0.5 leading-relaxed text-[#415A6B]">
                          {selectedCase.locationHint}
                        </p>
                      </div>
                    </div>

                    {/* Ringkasan Handover */}
                    <section>
                      <h4 className="text-xs font-bold uppercase tracking-wide text-[#415A6B]">
                        Ringkasan Handover Perawat
                      </h4>
                      <p className="mt-1.5 text-[13.5px] leading-relaxed text-[#0F2430]">
                        {selectedCase.handoverSummary}
                      </p>
                    </section>

                    {/* Fokus Tujuan & Pendekatan */}
                    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
                      {selectedCase.spGoals && (
                        <section className="rounded-lg border border-[#CBD9E2] bg-[#F4F8FA] p-3.5">
                          <h4 className="text-xs font-bold text-[#0F2430]">
                            Tujuan Latihan SP1
                          </h4>
                          <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs leading-relaxed text-[#0F2430]">
                            {selectedCase.spGoals.map((goal) => (
                              <li key={goal}>{goal}</li>
                            ))}
                          </ul>
                        </section>
                      )}

                      {selectedCase.approachNotes && (
                        <section className="rounded-lg border border-[#CBD9E2] bg-[#F4F8FA] p-3.5">
                          <h4 className="text-xs font-bold text-[#0F2430]">
                            Catatan Pendekatan &amp; Privasi
                          </h4>
                          <ul className="mt-2 list-disc space-y-1.5 pl-4 text-xs leading-relaxed text-[#0F2430]">
                            {selectedCase.approachNotes.map((note) => (
                              <li key={note}>{note}</li>
                            ))}
                          </ul>
                        </section>
                      )}
                    </div>

                    {/* Peta SP1-SP4 */}
                    {selectedCase.spRoadmap && (
                      <section>
                        <h4 className="text-xs font-bold uppercase tracking-wide text-[#415A6B]">
                          Rangkaian Strategi Pelaksanaan (SP1-SP4)
                        </h4>
                        <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
                          {selectedCase.spRoadmap.map((step) => (
                            <div
                              key={step.spId}
                              className="rounded-lg border border-[#CBD9E2] bg-white p-2.5"
                            >
                              <div className="flex items-center gap-2">
                                <span className="font-mono-code rounded bg-[#E6F4F4] px-1.5 py-0.5 text-[11px] font-semibold text-[#0A5B5E]">
                                  {step.spId}
                                </span>
                                <span className="text-xs font-bold text-[#0F2430]">
                                  {step.label}
                                </span>
                              </div>
                              <p className="mt-1 text-xs leading-snug text-[#415A6B]">
                                {step.summary}
                              </p>
                            </div>
                          ))}
                        </div>
                      </section>
                    )}

                    {/* Batas Klinis */}
                    {selectedCase.clinicalBoundaries && (
                      <div className="rounded-lg border border-[#B45309]/30 bg-[#FEF3C7] p-3.5 text-[#92400E]">
                        <div className="flex items-center gap-1.5 text-xs font-bold">
                          <AlertNoticeIcon className="h-4 w-4 shrink-0" />
                          <span>Batas Klinis Simulasi</span>
                        </div>
                        <ul className="mt-1.5 list-disc space-y-1 pl-4 text-xs leading-relaxed">
                          {selectedCase.clinicalBoundaries.map((b) => (
                            <li key={b}>{b}</li>
                          ))}
                        </ul>
                        {selectedCase.sourceNote && (
                          <p className="mt-2 text-[11px] font-medium">
                            {selectedCase.sourceNote}
                          </p>
                        )}
                      </div>
                    )}

                    {/* Aksi Terima Operan Kasus */}
                    <div className="flex flex-wrap items-center justify-between gap-2.5 border-t border-[#CBD9E2] pt-4">
                      {isSelectedActive ? (
                        <>
                          <span className="inline-flex items-center gap-1.5 rounded-md bg-[#DCFCE7] px-3 py-2 text-xs font-semibold text-[#166534]">
                            <CheckMarkIcon className="h-4 w-4" />
                            <span>
                              Operan Aktif: {selectedCase.patientName} sedang didampingi di shift ini
                            </span>
                          </span>
                          <button
                            type="button"
                            onClick={closeNurseModal}
                            className="min-h-11 rounded-lg bg-[#0D7377] px-4 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#0A5B5E]"
                          >
                            Kembali ke Bangsal
                          </button>
                        </>
                      ) : (
                        <button
                          type="button"
                          onClick={handleActivateCase}
                          className="min-h-11 w-full rounded-lg bg-[#0D7377] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#0A5B5E] sm:w-auto"
                        >
                          Terima Operan: {selectedCase.patientName} (SP1)
                        </button>
                      )}
                    </div>
                  </div>
                ) : (
                  /* State Jujur untuk Diagnosis yang Belum Aktif (R-27, R-38) */
                  <div className="flex h-full flex-col justify-center rounded-xl border border-[#CBD9E2] bg-[#F4F8FA] p-6">
                    <span className="font-mono-code inline-block w-fit rounded bg-white px-2 py-0.5 text-xs font-semibold text-[#415A6B] border border-[#CBD9E2]">
                      {selectedCase.diagnosisCode} | Segera hadir
                    </span>
                    <h3 className="mt-3 text-lg font-bold text-[#0F2430]">
                      {selectedCase.diagnosisLabel}
                    </h3>
                    <p className="mt-2 max-w-lg text-sm leading-relaxed text-[#415A6B]">
                      Kasus pasien simulasi dan catatan handover untuk diagnosis{" "}
                      <strong className="text-[#0F2430]">
                        {selectedCase.diagnosisLabel}
                      </strong>{" "}
                      belum tersedia di bangsal saat ini. Slot ini disiapkan agar
                      penambahan pasien baru cukup menambahkan data kasus pada
                      bangsal.
                    </p>
                    <div className="mt-5 flex flex-wrap gap-2">
                      {WARD_CASES.filter((c) => c.status === "available").map(
                        (avail) => (
                          <button
                            key={avail.id}
                            type="button"
                            onClick={() => setSelectedCaseId(avail.id)}
                            className="min-h-11 rounded-lg bg-[#0D7377] px-4 py-2.5 text-xs font-semibold text-white transition-colors hover:bg-[#0A5B5E]"
                          >
                            Lihat Kasus: {avail.patientName} ({avail.diagnosisLabel})
                          </button>
                        ),
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            /* Tab 2: Panduan Zona & Kontrol */
            <div className="space-y-5">
              {profile && (
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-[#CBD9E2] bg-[#F4F8FA] px-4 py-3 text-xs">
                  <div>
                    <span className="text-[#415A6B]">Mahasiswa aktif: </span>
                    <strong className="font-bold text-[#0F2430]">
                      {profile.name}
                    </strong>
                    {profile.studentId && (
                      <span className="font-mono-code ml-2 rounded bg-white px-1.5 py-0.5 text-[#415A6B] border border-[#CBD9E2]">
                        NIM {profile.studentId}
                      </span>
                    )}
                  </div>
                  <span className="rounded bg-[#E6F4F4] px-2 py-0.5 font-semibold text-[#0A5B5E]">
                    Mode Latihan Mandiri (Singleplayer)
                  </span>
                </div>
              )}

              <div>
                <h3 className="text-xs font-bold uppercase tracking-wide text-[#415A6B]">
                  4 Zona Inti Bangsal Jiwa &amp; Taman Bangsal
                </h3>
                <div className="mt-2.5 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  {WARD_ZONE_GUIDANCE.map((zone) => (
                    <article
                      key={zone.id}
                      className="rounded-xl border border-[#CBD9E2] bg-white p-4"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <h4 className="text-sm font-bold text-[#0F2430]">
                          {zone.title}
                        </h4>
                        <span className="rounded-md bg-[#E6F4F4] px-2 py-0.5 text-[11px] font-semibold text-[#0A5B5E]">
                          {zone.privacyLabel}
                        </span>
                      </div>
                      <p className="mt-1 text-xs font-medium text-[#415A6B]">
                        {zone.areaLabel}
                      </p>
                      <p className="mt-2 text-xs leading-relaxed text-[#0F2430]">
                        {zone.description}
                      </p>
                    </article>
                  ))}
                </div>
              </div>

              <div className="rounded-xl border border-[#CBD9E2] bg-[#F4F8FA] p-4">
                <h3 className="text-xs font-bold uppercase tracking-wide text-[#415A6B]">
                  Kontrol Navigasi
                </h3>
                <div className="mt-2.5 grid grid-cols-1 gap-2 text-xs text-[#0F2430] sm:grid-cols-2">
                  <p>
                    <kbd className="font-mono-code mr-1.5 rounded border border-[#CBD9E2] bg-white px-1.5 py-0.5 font-semibold">
                      WASD
                    </kbd>
                    atau tombol Panah: berjalan di bangsal &amp; taman (desktop).
                  </p>
                  <p>
                    <kbd className="font-mono-code mr-1.5 rounded border border-[#CBD9E2] bg-white px-1.5 py-0.5 font-semibold">
                      E
                    </kbd>
                    : buka Papan Kasus di Nurse Station atau lihat info pasien saat dekat.
                  </p>
                  <p>
                    <kbd className="font-mono-code mr-1.5 rounded border border-[#CBD9E2] bg-white px-1.5 py-0.5 font-semibold">
                      M
                    </kbd>
                    : tampilkan atau sembunyikan Denah Bangsal (mini-map).
                  </p>
                  <p>
                    <strong>Layar Sentuh (HP):</strong> gunakan Kontrol Arah Virtual
                    di kiri bawah dan tombol aksi di layar.
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
