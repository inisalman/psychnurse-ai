import { useState, type FormEvent } from "react";
import { AVATAR_PRESETS, type AvatarId, type UserRole } from "@playground/shared";
import { networkClient } from "../network/ColyseusClient";
import { useGameStore } from "../store/useGameStore";

export function JoinModal() {
  const [name, setName] = useState("");
  const [studentId, setStudentId] = useState("");
  const [sessionCode, setSessionCode] = useState("LATIHAN-1");
  const [role, setRole] = useState<UserRole>("mahasiswa");
  const [lecturerPasscode, setLecturerPasscode] = useState("");
  const [avatarId, setAvatarId] = useState<AvatarId>("student_blue");
  const [submitting, setSubmitting] = useState(false);

  const connectionError = useGameStore((s) => s.connectionError);
  const setProfileAndJoin = useGameStore((s) => s.setProfileAndJoin);

  const handleRoleChange = (nextRole: UserRole) => {
    setRole(nextRole);
    if (nextRole === "dosen") {
      setAvatarId("lecturer_navy");
    } else if (avatarId === "lecturer_navy") {
      setAvatarId("student_blue");
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!name.trim() || submitting) return;

    setSubmitting(true);
    const profile = {
      name: name.trim(),
      studentId: studentId.trim(),
      role,
      avatarId,
      sessionCode: sessionCode.trim().toUpperCase() || "LATIHAN-1",
      lecturerPasscode: lecturerPasscode.trim(),
    };

    const ok = await networkClient.connectToMap(profile, "park", "default");
    setSubmitting(false);

    if (ok) {
      setProfileAndJoin(profile);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/90 p-4 backdrop-blur-sm">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-md rounded-2xl border border-slate-700 bg-slate-900 p-6 shadow-2xl"
      >
        <div className="mb-5">
          <span className="inline-block rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-medium text-emerald-300">
            Prototype 2D Pixel Art
          </span>
          <h1 className="mt-2 text-xl font-bold text-white">
            PsychNurse Playground
          </h1>
          <p className="mt-1 text-xs text-slate-400">
            Taman Kampus & Ruang Diskusi — latihan interaksi mahasiswa & pemantauan dosen.
          </p>
        </div>

        <div className="space-y-3.5">
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => handleRoleChange("mahasiswa")}
              className={`rounded-xl border px-3 py-2 text-sm font-medium transition ${
                role === "mahasiswa"
                  ? "border-emerald-400 bg-emerald-500/20 text-emerald-200"
                  : "border-slate-700 bg-slate-800 text-slate-300 hover:border-slate-600"
              }`}
            >
              Mahasiswa
            </button>
            <button
              type="button"
              onClick={() => handleRoleChange("dosen")}
              className={`rounded-xl border px-3 py-2 text-sm font-medium transition ${
                role === "dosen"
                  ? "border-amber-400 bg-amber-500/20 text-amber-200"
                  : "border-slate-700 bg-slate-800 text-slate-300 hover:border-slate-600"
              }`}
            >
              Dosen (Evaluator)
            </button>
          </div>

          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">
              Nama Tampilan *
            </label>
            <input
              type="text"
              required
              maxLength={28}
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Contoh: Nisa / Dr. Budi"
              className="w-full rounded-xl border border-slate-700 bg-slate-800 px-3 py-2 text-sm text-white outline-none focus:border-emerald-400"
            />
          </div>

          <div className="grid grid-cols-2 gap-2.5">
            <div>
              <label className="mb-1 block text-xs font-medium text-slate-300">
                {role === "dosen" ? "NIDN (Opsional)" : "NIM (Opsional)"}
              </label>
              <input
                type="text"
                maxLength={24}
                value={studentId}
                onChange={(e) => setStudentId(e.target.value)}
                placeholder="22010..."
                className="w-full rounded-xl border border-slate-700 bg-slate-800 px-3 py-2 text-sm text-white outline-none focus:border-emerald-400"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-slate-300">
                Kode Sesi Kelas
              </label>
              <input
                type="text"
                maxLength={20}
                value={sessionCode}
                onChange={(e) => setSessionCode(e.target.value.toUpperCase())}
                className="w-full rounded-xl border border-slate-700 bg-slate-800 px-3 py-2 text-sm uppercase text-white outline-none focus:border-emerald-400"
              />
            </div>
          </div>

          {role === "dosen" && (
            <div>
              <label className="mb-1 block text-xs font-medium text-amber-300">
                Passcode Dosen (default prototype: DOSEN2026)
              </label>
              <input
                type="password"
                value={lecturerPasscode}
                onChange={(e) => setLecturerPasscode(e.target.value)}
                placeholder="Masukkan passcode..."
                className="w-full rounded-xl border border-amber-500/50 bg-slate-800 px-3 py-2 text-sm text-white outline-none focus:border-amber-400"
              />
            </div>
          )}

          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">
              Pilih Avatar Pixel Art
            </label>
            <div className="grid grid-cols-2 gap-2">
              {AVATAR_PRESETS.map((preset) => (
                <button
                  key={preset.id}
                  type="button"
                  onClick={() => setAvatarId(preset.id)}
                  className={`flex items-center gap-2 rounded-xl border px-2.5 py-2 text-left text-xs transition ${
                    avatarId === preset.id
                      ? "border-emerald-400 bg-slate-800 text-white"
                      : "border-slate-700/80 bg-slate-800/50 text-slate-400 hover:border-slate-600"
                  }`}
                >
                  <span
                    className="h-4 w-4 shrink-0 rounded-sm border border-white/20"
                    style={{ backgroundColor: preset.shirtHex }}
                  />
                  <span className="truncate">{preset.label}</span>
                </button>
              ))}
            </div>
          </div>

          {connectionError && (
            <p className="rounded-lg bg-rose-500/15 px-3 py-2 text-xs text-rose-300">
              {connectionError}
            </p>
          )}

          <button
            type="submit"
            disabled={submitting || !name.trim()}
            className="mt-2 w-full rounded-xl bg-emerald-500 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:opacity-50"
          >
            {submitting ? "Menghubungkan..." : "Masuk Taman Kampus"}
          </button>
        </div>
      </form>
    </div>
  );
}
