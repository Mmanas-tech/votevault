import sys
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

def generate_frames(image_path: str):
    print("Loading image...", image_path)
    base_img = Image.open(image_path).convert("RGBA")
    
    OUTPUT_DIR = Path(__file__).resolve().parents[1] / "frontend" / "public" / "frames"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    target_w, target_h = 1920, 1080
    
    bw, bh = base_img.size
    aspect = target_w / target_h
    
    if bw / bh > aspect:
        crop_h = bh
        crop_w = int(bh * aspect)
    else:
        crop_w = bw
        crop_h = int(bw / aspect)
        
    start_x = (bw - crop_w) // 2
    start_y = (bh - crop_h) // 2
    
    base_crop = base_img.crop((start_x, start_y, start_x + crop_w, start_y + crop_h))
    base_crop = base_crop.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    frames_count = 120
    
    for i in range(1, frames_count + 1):
        progress = (i - 1) / (frames_count - 1)
        
        # 1. Slow Zoom
        zoom = 1.0 + (0.1 * progress) # Zoom in 10%
        fw = int(target_w / zoom)
        fh = int(target_h / zoom)
        fx = (target_w - fw) // 2
        fy = (target_h - fh) // 2
        
        frame = base_crop.crop((fx, fy, fx + fw, fy + fh))
        frame = frame.resize((target_w, target_h), Image.Resampling.LANCZOS)
        
        # 2. Add Scanning Line
        # The scanner moves down and back up or loops
        scan_y = int((progress * 2) % 1.0 * target_h) if progress < 0.5 else int(((1.0 - progress) * 2) % 1.0 * target_h)
        
        # We need to draw on the image
        overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Draw a glowing cyan scanning line
        line_height = 20
        # Draw a gradient for the scanner
        for dy in range(line_height):
            alpha = int(255 * (1 - (dy / line_height)))
            draw.line([(0, scan_y - dy), (target_w, scan_y - dy)], fill=(0, 255, 255, alpha), width=1)
            draw.line([(0, scan_y + dy), (target_w, scan_y + dy)], fill=(0, 255, 255, alpha), width=1)
        
        # Brighten the area right under the scanner
        draw.rectangle([0, scan_y-2, target_w, scan_y+2], fill=(200, 255, 255, 180))
        
        # Add some binary text overlay or grid lines
        if i % 10 == 0:
            # Glitch effect: offset the RGB channels slightly for this frame
            r, g, b, a = frame.split()
            r = r.crop((5, 0, target_w + 5, target_h)).resize((target_w, target_h))
            b = b.crop((0, 0, target_w - 5, target_h)).resize((target_w, target_h))
            frame = Image.merge("RGBA", (r, g, b, a))
        
        final_frame = Image.alpha_composite(frame, overlay)
        
        # Convert back to RGB to save as WebP
        final_frame = final_frame.convert("RGB")
        out_path = OUTPUT_DIR / f"frame_{i:03d}.webp"
        final_frame.save(out_path, "WEBP", quality=85)
        
    print(f"Generated 120 animated frames in {OUTPUT_DIR}")

if __name__ == "__main__":
    image_path = sys.argv[1]
    generate_frames(image_path)
