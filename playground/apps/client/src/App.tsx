import { useEffect, useRef } from "react";
import type Phaser from "phaser";
import { createPlaygroundGame } from "./game/PhaserGame";
import { JoinModal } from "./components/JoinModal";
import { HudOverlay } from "./components/HudOverlay";
import { MobileJoystick } from "./components/MobileJoystick";
import { NurseStationModal } from "./components/NurseStationModal";
import { DialogueBox } from "./components/DialogueBox";
import { VoiceSessionOverlay } from "./components/VoiceSessionOverlay";
import { TranscriptDrawer } from "./components/TranscriptDrawer";
import { ShiftChapterBanner } from "./components/ShiftChapterBanner";
import { WaypointIndicator } from "./components/WaypointIndicator";
import { ShiftSummaryModal } from "./components/ShiftSummaryModal";
import { useGameStore } from "./store/useGameStore";
import { fetchTtsStatus } from "./services/voiceService";
import {
  triggerPatientInteraction,
  triggerPreceptorInteraction,
} from "./story/shiftDialogues";

export function App() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const gameRef = useRef<Phaser.Game | null>(null);
  const joined = useGameStore((s) => s.joined);
  const activeDialogue = useGameStore((s) => s.activeDialogue);
  const voiceSession = useGameStore((s) => s.voiceSession);

  const inConversation = Boolean(activeDialogue || voiceSession);

  useEffect(() => {
    let active = true;
    void fetchTtsStatus().then((status) => {
      if (!active) return;
      useGameStore
        .getState()
        .setElevenLabsStatus(
          status.configured,
          status.keyFormatWarning,
          status.sttConfigured,
        );
    });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!containerRef.current || gameRef.current) return;
    gameRef.current = createPlaygroundGame(containerRef.current);

    return () => {
      gameRef.current?.destroy(true);
      gameRef.current = null;
    };
  }, []);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const store = useGameStore.getState();
      if (
        !store.joined ||
        store.nurseModalOpen ||
        store.shiftSummaryOpen ||
        store.activeDialogue ||
        store.voiceSession
      ) {
        return;
      }
      const tag = document.activeElement?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;

      const key = e.key.toLowerCase();
      if (key === "m") {
        e.preventDefault();
        store.toggleMinimap();
      } else if (key === "e") {
        if (store.nearActivePatient && store.activeCaseId) {
          e.preventDefault();
          triggerPatientInteraction();
        } else if (store.nearNurseStation) {
          e.preventDefault();
          if (store.storyStep === "pick_case") {
            store.openNurseModal("cases");
          } else {
            triggerPreceptorInteraction();
          }
        }
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  return (
    <main className="relative h-dvh w-screen overflow-hidden bg-[#DCE6EC]">
      <div ref={containerRef} className="h-full w-full" />
      {!joined ? (
        <JoinModal />
      ) : (
        <>
          <HudOverlay />
          <ShiftChapterBanner />
          <WaypointIndicator />
          {!inConversation && <MobileJoystick />}
          <DialogueBox />
          <VoiceSessionOverlay />
          <TranscriptDrawer />
          <NurseStationModal />
          <ShiftSummaryModal />
        </>
      )}
    </main>
  );
}
