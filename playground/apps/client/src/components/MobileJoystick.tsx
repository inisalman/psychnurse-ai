import { useRef, useState, type PointerEvent } from "react";
import { useGameStore } from "../store/useGameStore";

const MAX_RADIUS = 36;

export function MobileJoystick() {
  const baseRef = useRef<HTMLDivElement | null>(null);
  const [knob, setKnob] = useState({ x: 0, y: 0 });
  const [active, setActive] = useState(false);
  const setJoystickVector = useGameStore((s) => s.setJoystickVector);

  const updateFromPointer = (clientX: number, clientY: number) => {
    const rect = baseRef.current?.getBoundingClientRect();
    if (!rect) return;

    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    let dx = clientX - cx;
    let dy = clientY - cy;
    const dist = Math.hypot(dx, dy);

    if (dist > MAX_RADIUS) {
      dx = (dx / dist) * MAX_RADIUS;
      dy = (dy / dist) * MAX_RADIUS;
    }

    setKnob({ x: dx, y: dy });
    setJoystickVector(dx / MAX_RADIUS, dy / MAX_RADIUS);
  };

  const handleDown = (e: PointerEvent<HTMLDivElement>) => {
    e.currentTarget.setPointerCapture(e.pointerId);
    setActive(true);
    updateFromPointer(e.clientX, e.clientY);
  };

  const handleMove = (e: PointerEvent<HTMLDivElement>) => {
    if (!active) return;
    updateFromPointer(e.clientX, e.clientY);
  };

  const handleUp = () => {
    setActive(false);
    setKnob({ x: 0, y: 0 });
    setJoystickVector(0, 0);
  };

  return (
    <div
      ref={baseRef}
      onPointerDown={handleDown}
      onPointerMove={handleMove}
      onPointerUp={handleUp}
      onPointerCancel={handleUp}
      aria-label="Kontrol Arah Virtual"
      style={{
        bottom: "calc(1.25rem + env(safe-area-inset-bottom, 0px))",
      }}
      className="fixed left-4 z-30 flex h-24 w-24 touch-none items-center justify-center rounded-full border-2 border-[#7A94A6] bg-white/90 shadow-[0_4px_14px_rgba(15,36,48,0.14)] md:hidden"
    >
      <div
        className={`h-10 w-10 rounded-full border-2 border-white shadow-sm transition-colors ${
          active ? "bg-[#0A5B5E]" : "bg-[#0D7377]"
        }`}
        style={{
          transform: `translate(${knob.x}px, ${knob.y}px)`,
        }}
      />
    </div>
  );
}
