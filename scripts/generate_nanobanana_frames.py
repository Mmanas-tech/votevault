import sys
from pathlib import Path
from PIL import Image

def generate_frames(image_path: str):
    print("Loading image...", image_path)
    base_img = Image.open(image_path).convert("RGB")
    
    OUTPUT_DIR = Path(__file__).resolve().parents[1] / "frontend" / "public" / "frames"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Target frame size
    target_w, target_h = 1920, 1080
    
    # We want to do a slow zoom-in effect.
    # Start with a crop that is slightly larger than 16:9, then zoom into a smaller 16:9 area.
    
    # Base image is likely square (e.g. 1024x1024).
    # First, let's crop the largest possible 16:9 rectangle from the center.
    bw, bh = base_img.size
    aspect = target_w / target_h
    
    if bw / bh > aspect:
        # Image is wider than 16:9
        crop_h = bh
        crop_w = int(bh * aspect)
    else:
        # Image is taller than 16:9
        crop_w = bw
        crop_h = int(bw / aspect)
        
    start_x = (bw - crop_w) // 2
    start_y = (bh - crop_h) // 2
    
    base_crop = base_img.crop((start_x, start_y, start_x + crop_w, start_y + crop_h))
    
    # Now base_crop is 16:9. We'll simulate a 10% zoom over 120 frames.
    frames_count = 120
    zoom_factor = 0.15 # zoom in by 15%
    
    cw, ch = base_crop.size
    
    for i in range(1, frames_count + 1):
        progress = (i - 1) / (frames_count - 1)
        
        # Calculate current zoom size
        current_zoom = 1.0 - (zoom_factor * progress)
        
        frame_w = int(cw * current_zoom)
        frame_h = int(ch * current_zoom)
        
        fx = (cw - frame_w) // 2
        fy = (ch - frame_h) // 2
        
        frame_img = base_crop.crop((fx, fy, fx + frame_w, fy + frame_h))
        frame_img = frame_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        
        out_path = OUTPUT_DIR / f"frame_{i:03d}.webp"
        frame_img.save(out_path, "WEBP", quality=85)
        
    print(f"Generated 120 frames in {OUTPUT_DIR}")

if __name__ == "__main__":
    image_path = sys.argv[1]
    generate_frames(image_path)
