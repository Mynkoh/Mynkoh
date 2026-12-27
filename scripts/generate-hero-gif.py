from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCE = ASSETS / "mynkoh-art.png"
OUTPUT = ASSETS / "mynkoh-hero.gif"
WIDTH, HEIGHT = 880, 250
FRAMES = 32
DURATION = 90
source = Image.open(SOURCE).convert("RGB")
font_bold = ["C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
font_regular = ["C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
font_mono = ["C:/Windows/Fonts/consolab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf"]
def load_font(paths, size):
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()
name_font = load_font(font_bold, 68)
label_font = load_font(font_mono, 15)
subtitle_font = load_font(font_regular, 20)
small_font = load_font(font_regular, 13)
pill_font = load_font(font_bold, 12)
frames = []
for frame_no in range(FRAMES):
    phase = frame_no / FRAMES * math.tau
    zoom = 1.045 + 0.008 * math.sin(phase)
    scaled = source.resize((int(source.width * zoom), int(source.height * zoom)), Image.Resampling.LANCZOS)
    max_x = max(0, scaled.width - WIDTH)
    max_y = max(0, scaled.height - HEIGHT)
    offset_x = int(max_x * (0.52 + 0.24 * math.sin(phase)))
    offset_y = int(max_y * (0.45 + 0.18 * math.sin(phase + 1.2)))
    frame = scaled.crop((offset_x, offset_y, offset_x + WIDTH, offset_y + HEIGHT)).convert("RGBA")
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (8, 12, 28, 0))
    draw = ImageDraw.Draw(overlay)
    for x in range(WIDTH):
        left_alpha = max(0, int(214 * (1 - x / 650)))
        if x > 650:
            left_alpha = 0
        draw.line((x, 0, x, HEIGHT), fill=(8, 12, 28, left_alpha))
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=(40, 30, 90, 30))
    scan_x = int((frame_no * 42) % (WIDTH + 180)) - 180
    scan = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    scan_draw = ImageDraw.Draw(scan)
    scan_draw.rectangle((scan_x, 0, scan_x + 42, HEIGHT), fill=(157, 130, 255, 28))
    scan = scan.filter(ImageFilter.GaussianBlur(12))
    overlay = Image.alpha_composite(overlay, scan)
    draw = ImageDraw.Draw(overlay)
    for i in range(10):
        px = 520 + ((i * 79 + frame_no * (2 + i % 3)) % 330)
        py = 24 + ((i * 43 + frame_no * (1 + i % 2)) % 190)
        radius = 1 + (i % 3)
        alpha = 70 + int(45 * (0.5 + 0.5 * math.sin(phase + i)))
        draw.ellipse((px - radius, py - radius, px + radius, py + radius), fill=(220, 212, 255, alpha))
    draw.rounded_rectangle((1, 1, WIDTH - 2, HEIGHT - 2), radius=20, outline=(206, 194, 255, 210), width=2)
    draw.rounded_rectangle((48, 30, 54, 36), radius=2, fill=(139, 92, 246, 255))
    draw.text((68, 26), "MYNKOH / AI AGENT", font=label_font, fill=(221, 214, 254, 255))
    visible_count = min(len("Mynkoh"), max(0, frame_no // 3))
    typed = "Mynkoh"[:visible_count]
    name_x, name_y = 48, 61
    draw.text((name_x + 2, name_y + 3), typed, font=name_font, fill=(0, 0, 0, 150))
    draw.text((name_x, name_y), typed, font=name_font, fill=(255, 255, 255, 255))
    bbox = draw.textbbox((name_x, name_y), typed, font=name_font)
    cursor_x = bbox[2] + 5 if typed else name_x
    if frame_no % 8 < 5:
        draw.rounded_rectangle((cursor_x, name_y + 12, cursor_x + 4, name_y + 70), radius=2, fill=(183, 148, 255, 245))
    draw.text((52, 151), "Building agents that remember, act and improve.", font=subtitle_font, fill=(244, 242, 255, 245))
    draw.text((52, 183), "Agent Memory   ·   Tool Runtime   ·   Evaluation   ·   Open Source", font=small_font, fill=(218, 211, 245, 235))
    pills = [("MEMORY", 52, 213, (124, 58, 237)), ("RUNTIME", 137, 213, (14, 165, 233)), ("OPEN SOURCE", 235, 213, (16, 185, 129))]
    for text, x, y, color in pills:
        right = x + int(draw.textlength(text, font=pill_font)) + 22
        draw.rounded_rectangle((x, y, right, y + 24), radius=12, fill=(*color, 190), outline=(255, 255, 255, 90), width=1)
        draw.text((x + 11, y + 5), text, font=pill_font, fill=(255, 255, 255, 245))
    draw.ellipse((776, 28, 788, 40), fill=(74, 222, 128, 255))
    draw.text((798, 25), "LIVE", font=label_font, fill=(231, 255, 239, 235))
    frame = Image.alpha_composite(frame, overlay).convert("RGB")
    frame = frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=96)
    frames.append(frame)
frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=DURATION, loop=0, disposal=2, optimize=True)
print(f"generated {OUTPUT} with {len(frames)} frames")
