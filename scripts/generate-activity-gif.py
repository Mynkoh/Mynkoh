from pathlib import Path
import json
import math
import os
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "agent-activity.gif"
WIDTH, HEIGHT = 880, 330
FRAMES = 36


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


def github_stats():
    user = os.environ.get("PROFILE_USER", "Mynkoh")
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mynkoh-profile-activity"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    def fetch(path):
        request = urllib.request.Request("https://api.github.com" + path, headers=headers)
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))

    try:
        profile = fetch(f"/users/{urllib.parse.quote(user)}")
        merged = fetch(f"/search/issues?q={urllib.parse.quote(f'type:pr author:{user} is:merged')}")
        return int(profile.get("public_repos", 0)), int(merged.get("total_count", 0))
    except Exception:
        return 0, 0


def lerp(a, b, amount):
    return a[0] + (b[0] - a[0]) * amount, a[1] + (b[1] - a[1]) * amount


def route_point(route, progress):
    total = len(route)
    index = int(progress * total) % total
    amount = progress * total - int(progress * total)
    return lerp(route[index], route[(index + 1) % total], amount)


def draw_icon(draw, stage, x, y, color):
    if stage == "Memory":
        for offset in (-7, 0, 7):
            draw.line((x - 11, y + offset, x + 11, y + offset), fill=color, width=2)
    elif stage == "Reasoning":
        draw.line((x, y - 10, x, y + 2), fill=color, width=2)
        draw.line((x, y - 3, x - 9, y - 10), fill=color, width=2)
        draw.line((x, y - 3, x + 9, y - 10), fill=color, width=2)
        for px, py in ((x, y + 5), (x - 10, y - 12), (x + 10, y - 12)):
            draw.ellipse((px - 3, py - 3, px + 3, py + 3), outline=color, width=2)
    elif stage == "Action":
        draw.rounded_rectangle((x - 13, y - 10, x + 13, y + 10), radius=3, outline=color, width=2)
        draw.text((x - 8, y - 8), ">_", font=load_font(FONT_MONO, 13), fill=color)
    elif stage == "Evaluation":
        draw.ellipse((x - 12, y - 12, x + 12, y + 12), outline=color, width=2)
        draw.line((x - 6, y, x - 1, y + 5), fill=color, width=2)
        draw.line((x - 1, y + 5, x + 8, y - 6), fill=color, width=2)
    else:
        draw.arc((x - 12, y - 12, x + 12, y + 12), 35, 205, fill=color, width=2)
        draw.arc((x - 12, y - 12, x + 12, y + 12), 215, 385, fill=color, width=2)
        draw.polygon([(x + 9, y - 11), (x + 12, y - 3), (x + 4, y - 5)], fill=color)


def build_frame(frame_no, repos, merged):
    image = Image.new("RGBA", (WIDTH, HEIGHT), (253, 252, 247, 255))
    draw = ImageDraw.Draw(image)
    title_font = load_font(FONT_BOLD, 21)
    label_font = load_font(FONT_MONO, 12)
    stage_font = load_font(FONT_BOLD, 14)
    body_font = load_font(FONT_REGULAR, 11)
    code_font = load_font(FONT_MONO, 13)

    for x in range(0, WIDTH, 22):
        draw.line((x, 0, x, HEIGHT), fill=(228, 232, 239, 135), width=1)
    for y in range(0, HEIGHT, 22):
        draw.line((0, y, WIDTH, y), fill=(228, 232, 239, 135), width=1)

    draw.text((28, 22), "OPEN SOURCE / AGENT LOOP", font=title_font, fill=(37, 55, 80, 255))
    draw.text((630, 27), f"{merged} merged PRs  ·  {repos} repos", font=body_font, fill=(94, 112, 130, 255))
    draw.text((28, 52), "A code snake moving through the Agent feedback loop", font=body_font, fill=(82, 101, 119, 255))

    track = [(70, 128), (810, 128), (810, 215), (70, 215)]
    for index in range(len(track)):
        start = track[index]
        end = track[(index + 1) % len(track)]
        draw.line((*start, *end), fill=(171, 161, 239, 170) if index == 0 else (91, 170, 220, 150), width=2)
    for x in (220, 370, 520, 670):
        draw.polygon([(x, 124), (x + 8, 128), (x, 132)], fill=(126, 136, 191, 190))
    draw.polygon([(440, 211), (432, 215), (440, 219)], fill=(126, 136, 191, 190))

    stages = ["Memory", "Reasoning", "Action", "Evaluation", "Feedback"]
    positions = [(104, 128), (280, 128), (456, 128), (632, 128), (790, 128)]
    colors = [(113, 74, 200), (42, 110, 190), (14, 157, 201), (10, 143, 132), (4, 143, 112)]
    for stage, (x, y), color in zip(stages, positions, colors):
        draw.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(235, 245, 250, 240), outline=(*color, 255), width=2)
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(*color, 255))
        draw_icon(draw, stage, x, y - 36, color)
        width = draw.textlength(stage, font=stage_font)
        draw.text((x - width / 2, y + 25), stage, font=stage_font, fill=(37, 55, 80, 255))

    flow_route = []
    for x in range(70, 811, 8): flow_route.append((x, 128))
    for y in range(136, 216, 8): flow_route.append((810, y))
    for x in range(802, 69, -8): flow_route.append((x, 215))
    for y in range(207, 127, -8): flow_route.append((70, y))
    pulse = route_point(flow_route, (frame_no % 48) / 48)
    draw.ellipse((pulse[0] - 8, pulse[1] - 8, pulse[0] + 8, pulse[1] + 8), fill=(255, 255, 255, 245), outline=(12, 145, 135, 255), width=3)

    draw.rounded_rectangle((28, 244, 852, 302), radius=12, fill=(239, 246, 252, 245), outline=(192, 210, 226, 255), width=1)
    draw.text((48, 256), "def agent_loop(memory):", font=code_font, fill=(77, 72, 155, 255))
    draw.text((250, 256), "recall → reason → act → evaluate → feedback", font=code_font, fill=(62, 87, 106, 255))
    draw.text((48, 278), "return memory.update(feedback)", font=code_font, fill=(11, 130, 110, 255))
    snake_route = [(x, 287) for x in range(430, 790, 14)] + [(x, 287) for x in range(790, 430, -14)]
    head = (frame_no * 2) % len(snake_route)
    for tail in range(14, -1, -1):
        x, y = snake_route[(head - tail) % len(snake_route)]
        color = (130, 91, 220, 70 + int((14 - tail) / 14 * 170)) if tail % 2 else (16, 157, 143, 70 + int((14 - tail) / 14 * 170))
        draw.rounded_rectangle((x - 5, y - 5, x + 5, y + 5), radius=3, fill=color)
    x, y = snake_route[head]
    draw.text((x - 6, y - 9), ">", font=label_font, fill=(25, 54, 92, 255))
    draw.text((28, 314), "Mynkoh · Memory / Runtime / Evaluation / Open Source", font=body_font, fill=(94, 112, 130, 255))
    return image.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=96)


def main():
    repos, merged = github_stats()
    frames = [build_frame(frame, repos, merged) for frame in range(FRAMES)]
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=95, loop=0, disposal=2, optimize=True)
    print(f"generated {OUTPUT} with {len(frames)} frames")


if __name__ == "__main__":
    main()
