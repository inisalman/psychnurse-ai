import { useMemo, useState, type FormEvent } from "react";
import { AVATAR_PRESETS, type AvatarId } from "@playground/shared";
import { renderAvatarPreviewDataUrl } from "../game/pixelArtGenerator";
import { useGameStore } from "../store/useGameStore";
import { AlertNoticeIcon, CheckMarkIcon } from "./Icons";

export function JoinModal() {
  const [name, setName] = useState("");
  const [studentId, setStudentId] = useState("");
  const [avatarId, setAvatarId] = useState<AvatarId>("nurse_blue");
  const [nameError, setNameError] = useState<string | null>(null);

  const setProfileAndJoin = useGameStore((s) => s.setProfileAndJoin);

  const selectedPreset = useMemo(
    () => AVATAR_PRESETS.find((p) => p.id === avatarId) ?? AVATAR_PRESETS[0],
    [avatarId],
  );

  const previewUrl = useMemo(
    () => renderAvatarPreviewDataUrl(avatarId),
    [avatarId],
  );

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const cleaned = name.trim();
    if (!cleaned) {
      setNameError("Masukkan nama mahasiswa terlebih dahulu.");
      return;
    }

    setNameError(null);
    setProfileAndJoin({
      name: cleaned.slice(0, 28),
      studentId: studentId.trim().slice(0, 24),
      avatarId,
    });
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="join-ward-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#0F2430]/20 p-4 backdrop-blur-[2px] lg:justify-end lg:pr-12"
    >
      <form
        onSubmit={handleSubmit}
        noValidate
        className="w-full max-w-md max-h-[calc(100dvh-2rem)] overflow-y-auto rounded-xl border border-[#CBD9E2] bg-white p-5 text-[#0F2430] shadow-[0_12px_32px_rgba(15,36,48,0.16)] sm:p-6"
      >
        <div className="border-b border-[#CBD9E2] pb-4">
          <span className="inline-block rounded-md bg-[#E6F4F4] px-2.5 py-1 text-xs font-semibold text-[#0A5B5E]">
            Simulasi Bangsal Keperawatan Jiwa
          </span>
          <h1
            id="join-ward-title"
            className="mt-2.5 text-[clamp(1.2rem,2vw,1.4rem)] font-bold leading-snug text-[#0F2430]"
          >
            PsychNurse Playground
          </h1>
          <p className="mt-1 text-[13.5px] leading-relaxed text-[#415A6B]">
            Mulai shift pagi di Bangsal Jiwa, terima operan kasus dari Ns. Rina
            di Nurse Station, lalu temui dan dampingi pasien.
          </p>
        </div>

        {/* Pratinjau Karakter: Bust Portrait JRPG + Sprite 2D Pixel Art */}
        <div className="mt-4 flex items-center gap-3.5 rounded-lg border border-[#CBD9E2] bg-[#F4F8FA] p-3">
          <div className="flex h-16 w-16 shrink-0 items-end justify-center overflow-hidden rounded-lg border border-[#CBD9E2] bg-white pt-1">
            <img
              src={selectedPreset.portraitUrl}
              alt={`Potret JRPG ${selectedPreset.label}`}
              className="h-15 w-auto object-contain"
            />
          </div>
          <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-lg border border-[#CBD9E2] bg-white">
            {previewUrl ? (
              <img
                src={previewUrl}
                alt={`Pratinjau sprite ${selectedPreset.label}`}
                width={48}
                height={48}
                className="pixel-img h-12 w-12"
              />
            ) : null}
          </div>
          <div className="min-w-0">
            <p className="text-[11px] font-semibold text-[#415A6B]">
              Karakter &amp; Seragam Praktik
            </p>
            <p className="mt-0.5 truncate text-sm font-bold text-[#0F2430]">
              {name.trim() || "Mahasiswa Perawat"}
            </p>
            <p className="text-xs font-medium text-[#0A5B5E]">
              {selectedPreset.label}
            </p>
          </div>
        </div>

        <div className="mt-4 space-y-4">
          <div>
            <label
              htmlFor="student-name"
              className="mb-1.5 block text-[13px] font-semibold text-[#0F2430]"
            >
              Nama Mahasiswa <span className="text-[#991B1B]">*</span>
            </label>
            <input
              id="student-name"
              type="text"
              required
              autoFocus
              maxLength={28}
              value={name}
              onChange={(e) => {
                setName(e.target.value);
                if (nameError) setNameError(null);
              }}
              aria-invalid={Boolean(nameError)}
              aria-describedby={nameError ? "student-name-error" : undefined}
              placeholder="Nama lengkap atau panggilan"
              className="min-h-11 w-full rounded-lg border border-[#7A94A6] bg-white px-3.5 py-2 text-sm text-[#0F2430] placeholder:text-[#415A6B] transition-colors hover:border-[#0D7377]"
            />
            {nameError && (
              <p
                id="student-name-error"
                role="alert"
                className="mt-1.5 flex items-center gap-1.5 rounded-md bg-[#FEE2E2] px-2.5 py-1.5 text-xs font-medium text-[#991B1B]"
              >
                <AlertNoticeIcon className="h-3.5 w-3.5 shrink-0" />
                <span>{nameError}</span>
              </p>
            )}
          </div>

          <div>
            <label
              htmlFor="student-nim"
              className="mb-1.5 block text-[13px] font-semibold text-[#0F2430]"
            >
              NIM{" "}
              <span className="font-normal text-[#415A6B]">(Opsional)</span>
            </label>
            <input
              id="student-nim"
              type="text"
              maxLength={24}
              value={studentId}
              onChange={(e) => setStudentId(e.target.value)}
              placeholder="Nomor Induk Mahasiswa"
              className="font-mono-code min-h-11 w-full rounded-lg border border-[#7A94A6] bg-white px-3.5 py-2 text-sm text-[#0F2430] placeholder:font-sans placeholder:text-[#415A6B] transition-colors hover:border-[#0D7377]"
            />
          </div>

          <fieldset>
            <legend className="mb-1.5 block text-[13px] font-semibold text-[#0F2430]">
              Pilih Seragam Praktik
            </legend>
            <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
              {AVATAR_PRESETS.map((preset) => {
                const selected = avatarId === preset.id;
                return (
                  <button
                    key={preset.id}
                    type="button"
                    onClick={() => setAvatarId(preset.id)}
                    aria-pressed={selected}
                    className={`flex min-h-11 items-center justify-between gap-2 rounded-lg border px-3 py-2 text-left text-xs font-semibold transition-colors sm:flex-col sm:items-start sm:justify-center sm:gap-1.5 ${
                      selected
                        ? "border-[#0D7377] bg-[#E6F4F4] text-[#0A5B5E]"
                        : "border-[#7A94A6] bg-white text-[#0F2430] hover:bg-[#F4F8FA]"
                    }`}
                  >
                    <span className="flex items-center gap-2">
                      <span
                        className="h-3.5 w-3.5 shrink-0 rounded border border-[#0F2430]/25"
                        style={{ backgroundColor: preset.shirtHex }}
                      />
                      <span>{preset.shortLabel}</span>
                    </span>
                    {selected && (
                      <CheckMarkIcon className="h-3.5 w-3.5 shrink-0 text-[#0D7377] sm:hidden" />
                    )}
                  </button>
                );
              })}
            </div>
          </fieldset>

          <button
            type="submit"
            className="min-h-11 w-full rounded-lg bg-[#0D7377] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#0A5B5E] active:bg-[#084C4F]"
          >
            Mulai Shift Pagi
          </button>
        </div>
      </form>
    </div>
  );
}
