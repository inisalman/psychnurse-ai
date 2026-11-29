import { useState, type FormEvent } from "react";
import { MAPS, type PortalDefinition } from "@playground/shared";
import { networkClient, SERVER_HTTP_URL } from "../network/ColyseusClient";
import { useGameStore } from "../store/useGameStore";

interface HudOverlayProps {
  onUsePortal: (portal: PortalDefinition) => void;
}

export function HudOverlay({ onUsePortal }: HudOverlayProps) {
  const [chatText, setChatText] = useState("");
  const [mobileChatOpen, setMobileChatOpen] = useState(false);

  const profile = useGameStore((s) => s.profile);
  const currentMapId = useGameStore((s) => s.currentMapId);
  const currentZoneLabel = useGameStore((s) => s.currentZoneLabel);
  const currentZoneId = useGameStore((s) => s.currentZoneId);
  const nearbyPortal = useGameStore((s) => s.nearbyPortal);
  const playerCount = useGameStore((s) => s.playerCount);
  const connectionStatus = useGameStore((s) => s.connectionStatus);
  const messages = useGameStore((s) => s.messages);
  const isObserver = useGameStore((s) => s.isObserver);
  const setObserver = useGameStore((s) => s.setObserver);
  const setChatFocused = useGameStore((s) => s.setChatFocused);

  const mapMeta = MAPS[currentMapId];

  const handleSendChat = (e: FormEvent) => {
    e.preventDefault();
    if (!chatText.trim()) return;
    networkClient.sendChat(chatText);
    setChatText("");
  };

  const handleToggleObserver = () => {
    const next = !isObserver;
    setObserver(next);
    networkClient.sendObserverToggle(next, currentZoneId);
  };

  const handleExportCsv = () => {
    if (!profile) return;
    const url = `${SERVER_HTTP_URL}/api/sessions/${encodeURIComponent(
      profile.sessionCode,
    )}/export?format=csv&passcode=${encodeURIComponent(profile.lecturerPasscode)}`;
    window.open(url, "_blank", "noopener,noreferrer");
  };

  return (
    <>
      {/* Top HUD Bar */}
      <div className="pointer-events-none fixed inset-x-0 top-0 z-30 flex items-start justify-between gap-2 p-3">
        <div className="pointer-events-auto rounded-xl border border-slate-700/80 bg-slate-900/85 px-3 py-2 backdrop-blur-sm">
          <div className="flex items-center gap-2">
            <span
              className={`h-2 w-2 rounded-full ${
                connectionStatus === "connected"
                  ? "bg-emerald-400"
                  : "bg-amber-400"
              }`}
            />
            <span className="text-xs font-bold text-white sm:text-sm">
              {mapMeta.title}
            </span>
            <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[10px] text-slate-300">
              {playerCount} online
            </span>
          </div>
          <p className="mt-0.5 text-[11px] text-sky-300">
            Zona: {currentZoneLabel}
          </p>
        </div>

        {/* Kontrol Cepat Role Dosen */}
        {profile?.role === "dosen" && (
          <div className="pointer-events-auto flex flex-wrap items-center justify-end gap-1.5">
            <button
              type="button"
              onClick={handleToggleObserver}
              className={`rounded-xl border px-2.5 py-1.5 text-xs font-medium backdrop-blur-sm transition ${
                isObserver
                  ? "border-amber-400 bg-amber-500/25 text-amber-200"
                  : "border-slate-700 bg-slate-900/85 text-slate-200 hover:border-slate-500"
              }`}
            >
              {isObserver ? "Mode Observer: ON" : "Mode Observer: OFF"}
            </button>
            <button
              type="button"
              onClick={handleExportCsv}
              className="rounded-xl border border-emerald-500/50 bg-emerald-500/20 px-2.5 py-1.5 text-xs font-medium text-emerald-200 backdrop-blur-sm hover:bg-emerald-500/30"
            >
              Export Log CSV
            </button>
          </div>
        )}
      </div>

      {/* Tombol Portal Saat Dekat Pintu */}
      {nearbyPortal && (
        <div className="fixed bottom-28 left-1/2 z-30 -translate-x-1/2 md:bottom-8">
          <button
            type="button"
            onClick={() => onUsePortal(nearbyPortal)}
            className="rounded-full border-2 border-amber-300 bg-amber-500 px-5 py-2 text-xs font-bold text-slate-950 shadow-xl transition hover:bg-amber-400"
          >
            🚪 {nearbyPortal.label}
          </button>
        </div>
      )}

      {/* Desktop Chat Panel */}
      <div className="fixed bottom-4 left-4 z-30 hidden w-80 flex-col rounded-2xl border border-slate-700/80 bg-slate-900/80 backdrop-blur-md md:flex">
        <div className="max-h-44 space-y-1.5 overflow-y-auto p-3 text-xs">
          {messages.length === 0 ? (
            <p className="text-slate-400">
              Gunakan WASD / panah untuk jalan. Ketik pesan untuk memunculkan speech bubble.
            </p>
          ) : (
            messages.map((m) => (
              <div key={m.id} className="leading-relaxed">
                <span
                  className={`font-semibold ${
                    m.role === "dosen" ? "text-amber-300" : "text-emerald-300"
                  }`}
                >
                  {m.role === "dosen" ? "[Dosen] " : ""}
                  {m.senderName}:
                </span>{" "}
                <span className="text-slate-100">{m.text}</span>
              </div>
            ))
          )}
        </div>
        <form
          onSubmit={handleSendChat}
          className="flex border-t border-slate-700/70 p-2"
        >
          <input
            type="text"
            value={chatText}
            onFocus={() => setChatFocused(true)}
            onBlur={() => setChatFocused(false)}
            onChange={(e) => setChatText(e.target.value)}
            placeholder="Tulis pesan..."
            className="flex-1 bg-transparent px-2 text-xs text-white outline-none placeholder:text-slate-400"
          />
          <button
            type="submit"
            className="rounded-lg bg-emerald-500 px-3 py-1 text-xs font-semibold text-slate-950 hover:bg-emerald-400"
          >
            Kirim
          </button>
        </form>
      </div>

      {/* Mobile Floating Chat Trigger + Drawer */}
      <button
        type="button"
        onClick={() => setMobileChatOpen((v) => !v)}
        className="fixed bottom-6 right-6 z-30 flex h-12 items-center gap-1.5 rounded-full border border-slate-600 bg-slate-900/90 px-4 text-xs font-semibold text-white shadow-lg md:hidden"
      >
        💬 Chat {messages.length > 0 ? `(${messages.length})` : ""}
      </button>

      {mobileChatOpen && (
        <div className="fixed inset-x-3 bottom-20 z-40 flex flex-col rounded-2xl border border-slate-700 bg-slate-900/95 shadow-2xl backdrop-blur-md md:hidden">
          <div className="flex items-center justify-between border-b border-slate-800 px-3 py-2">
            <span className="text-xs font-semibold text-slate-200">
              Chat — {mapMeta.title}
            </span>
            <button
              type="button"
              onClick={() => setMobileChatOpen(false)}
              className="text-xs text-slate-400"
            >
              Tutup
            </button>
          </div>
          <div className="max-h-40 space-y-1.5 overflow-y-auto p-3 text-xs">
            {messages.map((m) => (
              <div key={m.id}>
                <span className="font-semibold text-emerald-300">
                  {m.senderName}:
                </span>{" "}
                <span className="text-slate-100">{m.text}</span>
              </div>
            ))}
          </div>
          <form
            onSubmit={handleSendChat}
            className="flex border-t border-slate-800 p-2"
          >
            <input
              type="text"
              value={chatText}
              onFocus={() => setChatFocused(true)}
              onBlur={() => setChatFocused(false)}
              onChange={(e) => setChatText(e.target.value)}
              placeholder="Ketik pesan..."
              className="flex-1 bg-transparent px-2 text-xs text-white outline-none"
            />
            <button
              type="submit"
              className="rounded-lg bg-emerald-500 px-3 py-1.5 text-xs font-semibold text-slate-950"
            >
              Kirim
            </button>
          </form>
        </div>
      )}
    </>
  );
}
