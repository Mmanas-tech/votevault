import { useEffect, useRef } from "react";
import { TOTAL_FRAMES } from "../utils/constants";

export const useScrollFrame = () => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const imagesRef = useRef<HTMLImageElement[]>([]);
  const currentFrameRef = useRef(1);
  const targetFrameRef = useRef(1);
  
  useEffect(() => {
    // Preload all frames for smooth animation
    for (let i = 1; i <= TOTAL_FRAMES; i++) {
      const img = new Image();
      img.src = `/frames/frame_${String(i).padStart(3, "0")}.webp`;
      imagesRef.current[i] = img;
    }
    
    let animationFrameId: number;
    
    const updateTargetFrame = () => {
      const maxScroll = document.body.scrollHeight - window.innerHeight;
      const progress = maxScroll > 0 ? window.scrollY / maxScroll : 0;
      targetFrameRef.current = Math.min(TOTAL_FRAMES, Math.max(1, progress * TOTAL_FRAMES));
    };

    window.addEventListener("scroll", updateTargetFrame, { passive: true });
    updateTargetFrame();
    
    const render = () => {
      // Linear interpolation for buttery smooth "professional" easing
      currentFrameRef.current += (targetFrameRef.current - currentFrameRef.current) * 0.1;
      
      const frameToDraw = Math.min(TOTAL_FRAMES, Math.max(1, Math.round(currentFrameRef.current)));
      const img = imagesRef.current[frameToDraw];
      
      if (img && img.complete) {
        const canvas = canvasRef.current;
        if (canvas) {
          const ctx = canvas.getContext("2d");
          if (ctx) {
            // Only update canvas dimensions if they don't match the window
            if (canvas.width !== window.innerWidth || canvas.height !== window.innerHeight) {
              canvas.width = window.innerWidth;
              canvas.height = window.innerHeight;
            }
            
            // Replicate object-fit: cover
            const imgRatio = img.width / img.height;
            const canvasRatio = canvas.width / canvas.height;
            let drawWidth, drawHeight, x, y;
            
            if (canvasRatio > imgRatio) {
              drawWidth = canvas.width;
              drawHeight = canvas.width / imgRatio;
              x = 0;
              y = (canvas.height - drawHeight) / 2;
            } else {
              drawHeight = canvas.height;
              drawWidth = canvas.height * imgRatio;
              y = 0;
              x = (canvas.width - drawWidth) / 2;
            }
            
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(img, x, y, drawWidth, drawHeight);
          }
        }
      }
      animationFrameId = requestAnimationFrame(render);
    };
    
    render();
    
    return () => {
      window.removeEventListener("scroll", updateTargetFrame);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return { canvasRef };
};
