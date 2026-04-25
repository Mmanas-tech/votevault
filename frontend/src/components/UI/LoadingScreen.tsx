import { useEffect, useState } from "react";
import { TOTAL_FRAMES } from "../../utils/constants";

interface Props {
  onLoaded: () => void;
}

export function LoadingScreen({ onLoaded }: Props) {
  const [loadedFrames, setLoadedFrames] = useState(0);
  const [fadeOut, setFadeOut] = useState(false);

  useEffect(() => {
    let mounted = true;
    const preload = async () => {
      for (let i = 1; i <= TOTAL_FRAMES; i += 1) {
        await new Promise<void>((resolve) => {
          const img = new Image();
          img.onload = () => {
            if (mounted) setLoadedFrames((prev) => prev + 1);
            resolve();
          };
          img.onerror = () => {
            if (mounted) setLoadedFrames((prev) => prev + 1);
            resolve();
          };
          img.src = `/frames/frame_${String(i).padStart(3, "0")}.webp`;
        });
      }
      setFadeOut(true);
      window.setTimeout(onLoaded, 600);
    };
    void preload();
    return () => {
      mounted = false;
    };
  }, [onLoaded]);

  const progress = Math.min(100, (loadedFrames / TOTAL_FRAMES) * 100);

  return (
    <div
      className={`fixed inset-0 z-[200] flex flex-col items-center justify-center bg-bg transition-opacity duration-700 ${
        fadeOut ? "opacity-0 pointer-events-none" : "opacity-100"
      }`}
    >
      <h1 className="animate-pulse font-display text-5xl tracking-[0.15em]">VOTEVAULT</h1>
      <div className="mt-8 h-1 w-[min(560px,80vw)] overflow-hidden rounded-full bg-white/10">
        <div className="h-full bg-[var(--accent)] transition-all duration-150" style={{ width: `${progress}%` }} />
      </div>
      <p className="mt-4 text-sm text-textSecondary">
        Loading cinematic experience... {loadedFrames} / {TOTAL_FRAMES}
      </p>
    </div>
  );
}
