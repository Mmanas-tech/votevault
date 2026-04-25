import { useScrollFrame } from "../../hooks/useScrollFrame";

export function HeroBackground() {
  const { canvasRef } = useScrollFrame();

  return (
    <div className="absolute inset-0 -z-10 overflow-hidden">
      <canvas ref={canvasRef} className="h-full w-full" />
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,transparent_20%,#0A0A0F_100%)]" />
    </div>
  );
}
