from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "mynkoh-background.png"
OUTPUT = ROOT / "assets" / "mynkoh-hero.gif"
WIDTH, HEIGHT = 880, 492
FRAMES = 48
DURATION = 120


def load_font(paths, size):
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


FONT_BOLD = ["C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
FONT_REGULAR = ["C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
FONT_MONO = ["C:/Windows/Fonts/consolab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]

name_font = load_font(FONT_BOLD, 52)
label_font = load_font(FONT_MONO, 14)
subtitle_font = load_font(FONT_REGULAR, 16)
background = Image.open(SOURCE).convert("RGBA")

frames = []
for frame_no in range(FRAMES):
    frame = background.copy()
    draw = ImageDraw.Draw(frame)

    # Only this text layer changes. The supplied background is copied pixel-for-pixel.
    visible = min(len("Mynkoh"), max(0, frame_no // 2))
    typed = "Mynkoh"[:visible]
    x, y = 48, 28
    draw.text((x + 2, y + 3), typed, font=name_font, fill=(255, 255, 255, 220), stroke_width=2, stroke_fill=(255, 255, 255, 220))
    draw.text((x, y), typed, font=name_font, fill=(28, 44, 64, 255), stroke_width=1, stroke_fill=(255, 255, 255, 255))
    bbox = draw.textbbox((x, y), typed, font=name_font)
    cursor_x = bbox[2] + 6 if typed else x
    if frame_no % 8 < 5:
        draw.rectangle((cursor_x, y + 9, cursor_x + 3, y + 62), fill=(28, 44, 64, 230))
    draw.text((52, 92), "AI Agent  ·  Memory  ·  Runtime  ·  Open Source", font=subtitle_font, fill=(50, 65, 82, 235), stroke_width=1, stroke_fill=(255, 255, 255, 220))
    draw.text((52, 116), "Mynkoh", font=label_font, fill=(92, 105, 118, 220), stroke_width=1, stroke_fill=(255, 255, 255, 180))
    frames.append(frame.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=96))

frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=DURATION, loop=0, disposal=2, optimize=False)
print(f"generated {OUTPUT} with {len(frames)} frames")
