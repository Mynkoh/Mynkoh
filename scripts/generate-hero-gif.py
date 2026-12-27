from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCE = ASSETS / "mynkoh-art.png"
OUTPUT = ASSETS / "mynkoh-hero.gif"
WIDTH, HEIGHT = 880, 250
FRAMES = 48
DURATION = 140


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

source = Image.open(SOURCE).convert("RGB")
base = ImageOps.fit(source, (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)).convert("RGBA")

# Only the dark outlines and shadows in the right-side character are animated.
# The original background remains the fixed base image for every frame.
avatar = base.crop((500, 0, WIDTH, HEIGHT)).copy()
gray = ImageOps.grayscale(avatar)
mask = gray.point(lambda value: max(0, min(255, (226 - value) * 2)))
mask = mask.filter(ImageFilter.GaussianBlur(0.7))

name_font = load_font(FONT_BOLD, 48)
label_font = load_font(FONT_MONO, 12)
subtitle_font = load_font(FONT_REGULAR, 15)
small_font = load_font(FONT_REGULAR, 10)

frames = []
for frame_no in range(FRAMES):
    phase = frame_no / FRAMES * math.tau
    frame = base.copy()

    # Gentle breathing motion. The background is never translated or scaled.
    dx = int(round(math.sin(phase) * 2.0))
    dy = int(round(math.sin(phase + math.pi / 2) * 1.0))
    moving = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    moving.paste(avatar, (500 + dx, dy), mask)
    frame = Image.alpha_composite(frame, moving)

    draw = ImageDraw.Draw(frame)
    # Static text with restrained sizing. It does not animate with the image.
    draw.text((48, 24), "MYNKOH  /  AI AGENT", font=label_font, fill=(42, 61, 82, 245), stroke_width=1, stroke_fill=(255, 255, 255, 160))
    draw.text((48, 52), "Mynkoh", font=name_font, fill=(25, 42, 62, 255), stroke_width=2, stroke_fill=(255, 255, 255, 210))
    draw.text((51, 119), "Building agents that remember, act and improve.", font=subtitle_font, fill=(42, 61, 82, 245), stroke_width=1, stroke_fill=(255, 255, 255, 180))
    draw.text((51, 148), "Agent Memory   ·   Tool Runtime   ·   Evaluation   ·   Open Source", font=small_font, fill=(74, 91, 108, 235), stroke_width=1, stroke_fill=(255, 255, 255, 160))
    draw.ellipse((778, 23, 788, 33), fill=(16, 145, 115, 245))
    draw.text((798, 20), "LIVE", font=label_font, fill=(42, 61, 82, 245), stroke_width=1, stroke_fill=(255, 255, 255, 160))
    draw.rounded_rectangle((1, 1, WIDTH - 2, HEIGHT - 2), radius=18, outline=(205, 211, 219, 230), width=2)
    frames.append(frame.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=96))

frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=DURATION, loop=0, disposal=2, optimize=False)
print(f"generated {OUTPUT} with {len(frames)} frames")
