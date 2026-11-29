import { useRef, useState, type PointerEvent } from "react";
import { useGameStore } from "../store/useGameStore";

const MAX_RADIUS = 38;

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
      aria-label="Virtual Joystick"
      className="fixed bottom-6 left-6 z-30 flex h-24 w-24 touch-none items-center justify-center rounded-full border-2 border-white/20 bg-slate-900/55 backdrop-blur-sm md:hidden"
    >
      <div
        className="h-10 w-10 rounded-full border border-white/40 bg-emerald-400/80 shadow-lg"
        style={{
          transform: `translate(${knob.x}px, ${knob.y}px)`,
        }}
      />
    </div>
  );
}
