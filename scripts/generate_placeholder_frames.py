from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "frontend" / "public" / "frames"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def blend(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def palette_for_frame(i: int) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    if 1 <= i <= 24:
        return (20, 40, 110), (108, 99, 255)
    if 25 <= i <= 48:
        return (5, 55, 55), (0, 212, 170)
    if 49 <= i <= 72:
        return (65, 20, 10), (255, 107, 53)
    return (55, 10, 55), (224, 64, 251)


def generate_frame(i: int) -> None:
    width, height = 1920, 1080
    c1, c2 = palette_for_frame(i)
    img = Image.new("RGB", (width, height), c1)
    draw = ImageDraw.Draw(img)

    for y in range(height):
      t = y / max(height - 1, 1)
      color = blend(c1, c2, t)
      draw.line([(0, y), (width, y)], fill=color)

    text = f"FRAME {i:03d}"
    try:
        font = ImageFont.truetype("arial.ttf", 160)
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (width - tw) // 2
    y = (height - th) // 2
    draw.text((x, y), text, fill=(255, 255, 255), font=font)

    img.save(OUTPUT_DIR / f"frame_{i:03d}.webp", "WEBP", quality=88)


def main() -> None:
    for i in range(1, 121):
        generate_frame(i)
    print(f"Generated 120 frames in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
