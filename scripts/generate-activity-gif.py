from pathlib import Path
import json
import math
import os
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "agent-activity.gif"
WIDTH, HEIGHT = 880, 320
FRAMES = 60
DURATION = 90


def load_font(paths, size):
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


FONT_BOLD = ["C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
FONT_REGULAR = ["C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
FONT_MONO = ["C:/Windows/Fonts/consolab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]


def get_stats():
    user = os.environ.get("PROFILE_USER", "Mynkoh")
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mynkoh-profile-activity"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    def fetch(path):
        req = urllib.request.Request("https://api.github.com" + path, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))

    try:
        profile = fetch(f"/users/{urllib.parse.quote(user)}")
        merged = fetch(f"/search/issues?q={urllib.parse.quote(f'type:pr author:{user} is:merged')}")
        return int(profile.get("public_repos", 0)), int(merged.get("total_count", 0))
    except Exception:
        return 0, 0


def lerp(a, b, amount):
    return a[0] + (b[0] - a[0]) * amount, a[1] + (b[1] - a[1]) * amount


def sample_route(points, progress):
    total = len(points)
    position = (progress % 1.0) * total
    index = int(position)
    amount = position - index
    return lerp(points[index % total], points[(index + 1) % total], amount)


def draw_icon(draw, label, x, y, color):
    if label == "Context":
        draw.rounded_rectangle((x - 12, y - 9, x + 12, y + 9), radius=3, outline=color, width=2)
        draw.line((x - 7, y - 3, x + 7, y - 3), fill=color, width=2)
        draw.line((x - 7, y + 3, x + 3, y + 3), fill=color, width=2)
    elif label == "Plan":
        draw.line((x, y - 11, x, y + 6), fill=color, width=2)
        draw.line((x, y - 4, x - 10, y - 11), fill=color, width=2)
        draw.line((x, y - 4, x + 10, y - 11), fill=color, width=2)
        for px, py in ((x - 10, y - 11), (x + 10, y - 11), (x, y + 9)):
            draw.ellipse((px - 3, py - 3, px + 3, py + 3), outline=color, width=2)
    elif label == "Tools":
        draw.rounded_rectangle((x - 12, y - 9, x + 12, y + 9), radius=3, outline=color, width=2)
        draw.text((x - 8, y - 8), ">_", font=load_font(FONT_MONO, 12), fill=color)
    elif label == "Trace":
        draw.ellipse((x - 10, y - 10, x + 10, y + 10), outline=color, width=2)
        draw.line((x - 5, y, x - 1, y + 4), fill=color, width=2)
        draw.line((x - 1, y + 4, x + 7, y - 5), fill=color, width=2)
    else:
        draw.arc((x - 12, y - 12, x + 12, y + 12), 35, 210, fill=color, width=2)
        draw.arc((x - 12, y - 12, x + 12, y + 12), 215, 390, fill=color, width=2)
        draw.polygon([(x + 9, y - 11), (x + 12, y - 3), (x + 4, y - 5)], fill=color)


def build_frame(frame_no, repos, merged):
    image = Image.new("RGBA", (WIDTH, HEIGHT), (255, 255, 255, 255))
    draw = ImageDraw.Draw(image)
    title = load_font(FONT_BOLD, 22)
    label = load_font(FONT_MONO, 12)
    node_font = load_font(FONT_BOLD, 14)
    body = load_font(FONT_REGULAR, 11)
    code = load_font(FONT_MONO, 13)

    draw.line((28, 55, 852, 55), fill=(225, 232, 240, 255), width=1)
    draw.text((28, 20), "MYNKOH / OPEN SOURCE SIGNALS", font=title, fill=(31, 49, 72, 255))
    draw.text((652, 27), f"{merged} merged PRs  ·  {repos} repos", font=body, fill=(91, 108, 125, 255))
    draw.text((28, 72), "Context becomes tools, traces, and better memory.", font=body, fill=(76, 98, 119, 255))

    # A custom asymmetric loop, with a continuous pulse instead of discrete jumps.
    route = []
    for i in range(181):
        t = i / 180
        route.append((82 + 710 * t, 144 - 22 * math.sin(t * math.pi)))
    for i in range(1, 101):
        t = i / 100
        route.append((792 - 710 * t, 144 + 83 * math.sin(t * math.pi / 2)))
    for i in range(1, 61):
        t = i / 60
        route.append((82 + 30 * math.sin(t * math.pi), 227 - 83 * t))

    draw.line(route, fill=(201, 213, 230, 255), width=2, joint="curve")
    for x in (236, 394, 552, 710):
        draw.polygon([(x, 140), (x + 8, 144), (x, 148)], fill=(146, 163, 188, 210))

    nodes = [(112, 144, "Context", (118, 80, 208)), (278, 130, "Plan", (45, 110, 190)), (444, 126, "Tools", (10, 153, 205)), (610, 130, "Trace", (11, 143, 132)), (768, 144, "Improve", (6, 143, 111))]
    for x, y, name, color in nodes:
        draw.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(248, 252, 255, 255), outline=(*color, 255), width=2)
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(*color, 255))
        draw_icon(draw, name if name != "Improve" else "Feedback", x, y - 40, color)
        width = draw.textlength(name, font=node_font)
        draw.text((x - width / 2, y + 25), name, font=node_font, fill=(31, 49, 72, 255))

    pulse = sample_route(route, frame_no / FRAMES)
    draw.ellipse((pulse[0] - 9, pulse[1] - 9, pulse[0] + 9, pulse[1] + 9), fill=(255, 255, 255, 250), outline=(11, 145, 132, 255), width=3)

    # A smooth code snake beneath the loop.
    draw.rounded_rectangle((28, 254, 852, 304), radius=12, fill=(247, 250, 253, 255), outline=(201, 213, 230, 255), width=1)
    draw.text((48, 266), "context", font=code, fill=(113, 80, 208, 255))
    draw.text((126, 266), "→ plan", font=code, fill=(45, 110, 190, 255))
    draw.text((205, 266), "→ tools", font=code, fill=(10, 153, 205, 255))
    draw.text((293, 266), "→ trace", font=code, fill=(11, 143, 132, 255))
    draw.text((389, 266), "→ improve", font=code, fill=(6, 143, 111, 255))
    draw.text((48, 286), "remember what worked · verify what changed", font=code, fill=(77, 96, 115, 255))

    snake_route = [(x, 286 + 5 * math.sin(x / 42)) for x in range(500, 810)]
    snake_progress = (frame_no / FRAMES) * 0.8 + 0.12
    head_x = 500 + int((snake_progress % 1.0) * 300)
    for tail in range(0, 18):
        x = head_x - tail * 8
        if x < 500 or x > 810:
            continue
        y = 286 + 5 * math.sin(x / 42)
        alpha = 230 - tail * 10
        color = (113, 80, 208, alpha) if tail % 2 else (6, 143, 111, alpha)
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=color)
    draw.text((head_x - 5, 277), ">", font=label, fill=(31, 49, 72, 255))
    draw.text((28, 315), "Context / Plan / Tools / Trace / Improve", font=body, fill=(91, 108, 125, 255))

    return image.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=128)


def main():
    repos, merged = get_stats()
    frames = [build_frame(frame, repos, merged) for frame in range(FRAMES)]
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=DURATION, loop=0, disposal=2, optimize=False)
    print(f"generated {OUTPUT} with {len(frames)} frames")


if __name__ == "__main__":
    main()
