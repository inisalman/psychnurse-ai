import { useEffect, useRef } from "react";
import type Phaser from "phaser";
import type { PortalDefinition } from "@playground/shared";
import { createPlaygroundGame } from "./game/PhaserGame";
import type { WorldScene } from "./game/scenes/WorldScene";
import { JoinModal } from "./components/JoinModal";
import { HudOverlay } from "./components/HudOverlay";
import { MobileJoystick } from "./components/MobileJoystick";
import { useGameStore } from "./store/useGameStore";

export function App() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const gameRef = useRef<Phaser.Game | null>(null);
  const joined = useGameStore((s) => s.joined);

  useEffect(() => {
    if (!joined || !containerRef.current || gameRef.current) return;
    gameRef.current = createPlaygroundGame(containerRef.current);

    return () => {
      gameRef.current?.destroy(true);
      gameRef.current = null;
    };
  }, [joined]);

  const handleUsePortal = (portal: PortalDefinition) => {
    const scene = gameRef.current?.scene.getScene("WorldScene") as
      | WorldScene
      | undefined;
    scene?.triggerPortal(portal);
  };

  return (
    <main className="relative h-dvh w-screen overflow-hidden bg-slate-950">
      <div ref={containerRef} className="h-full w-full" />
      {!joined ? (
        <JoinModal />
      ) : (
        <>
          <HudOverlay onUsePortal={handleUsePortal} />
          <MobileJoystick />
        </>
      )}
    </main>
  );
}
