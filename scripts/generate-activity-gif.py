from pathlib import Path
import json
import math
import os
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "agent-activity.gif"
WIDTH, HEIGHT = 880, 360
FRAME_COUNT = 36


def font(paths, size):
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


FONT_BOLD = [
    "C:/Windows/Fonts/segoeuib.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_REGULAR = [
    "C:/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
FONT_MONO = [
    "C:/Windows/Fonts/consolab.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]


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
        return user, int(profile.get("public_repos", 0)), int(merged.get("total_count", 0))
    except Exception:
        return user, 0, 0


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def interpolate(a, b, amount):
    return a[0] + (b[0] - a[0]) * amount, a[1] + (b[1] - a[1]) * amount


def build_frame(frame_no, user, repos, merged):
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), (249, 250, 252, 255))
    draw = ImageDraw.Draw(canvas)

    # Very light technical grid
    for x in range(0, WIDTH, 22):
        draw.line((x, 0, x, HEIGHT), fill=(226, 231, 240, 100), width=1)
    for y in range(0, HEIGHT, 22):
        draw.line((0, y, WIDTH, y), fill=(226, 231, 240, 100), width=1)

    title_font = font(FONT_BOLD, 22)
    label_font = font(FONT_MONO, 13)
    code_font = font(FONT_MONO, 14)
    stage_font = font(FONT_BOLD, 14)
    small_font = font(FONT_REGULAR, 11)

    draw.text((28, 20), "OPEN SOURCE / AGENT LOOP", font=title_font, fill=(31, 41, 55, 255))
    draw.text((620, 26), f"{merged} merged PRs  ·  {repos} repos", font=small_font, fill=(107, 114, 128, 255))

    # Terminal-like code panel
    rounded(draw, (28, 58, 852, 208), 18, (12, 18, 32, 255), (71, 85, 105, 255), 1)
    draw.ellipse((48, 76, 56, 84), fill=(248, 113, 113, 255))
    draw.ellipse((62, 76, 70, 84), fill=(250, 204, 21, 255))
    draw.ellipse((76, 76, 84, 84), fill=(74, 222, 128, 255))
    draw.text((106, 72), "agent_loop.py", font=label_font, fill=(148, 163, 184, 255))

    code_lines = [
        ("memory", " = recall(\"agent_context\")", (167, 139, 250)),
        ("plan", " = reason(memory)", (96, 165, 250)),
        ("result", " = act(plan)", (45, 212, 191)),
        ("score", " = evaluate(result)", (250, 204, 21)),
        ("memory", " = feedback(score)", (74, 222, 128)),
    ]
    for index, (name, rest, color) in enumerate(code_lines):
        y = 101 + index * 23
        draw.text((58, y), f"{index + 1:02d}", font=code_font, fill=(71, 85, 105, 255))
        draw.text((98, y), name, font=code_font, fill=(*color, 255))
        draw.text((98 + int(draw.textlength(name, font=code_font)), y), rest, font=code_font, fill=(226, 232, 240, 255))

    # A code snake running across the terminal lines
    route = []
    for x in range(125, 790, 18):
        route.append((x, 113))
    for y in range(113, 202, 18):
        route.append((790, y))
    for x in range(790, 125, -18):
        route.append((x, 194))
    for y in range(194, 113, -18):
        route.append((125, y))
    head = (frame_no * 2) % len(route)
    for tail_index in range(18, -1, -1):
        point = route[(head - tail_index) % len(route)]
        alpha = 50 + int(190 * (1 - tail_index / 19))
        color = (129, 140, 248, alpha) if tail_index % 2 else (45, 212, 191, alpha)
        radius = 4 if tail_index else 7
        draw.ellipse((point[0] - radius, point[1] - radius, point[0] + radius, point[1] + radius), fill=color)
    head_point = route[head]
    draw.ellipse((head_point[0] - 2, head_point[1] - 2, head_point[0] + 2, head_point[1] + 2), fill=(255, 255, 255, 255))

    # Agent loop diagram
    stages = ["Memory", "Reasoning", "Action", "Evaluation", "Feedback"]
    positions = [(92, 292), (260, 292), (428, 292), (596, 292), (764, 292)]
    line_y = 276
    colors = [(124, 58, 237), (37, 99, 235), (14, 165, 233), (13, 148, 136), (5, 150, 105)]
    draw.line((92, line_y, 764, line_y), fill=(165, 180, 210, 255), width=2)
    for index in range(len(positions) - 1):
        x = positions[index][0] + 25
        draw.polygon([(x, line_y - 4), (x + 8, line_y), (x, line_y + 4)], fill=(148, 163, 184, 255))
    for (x, y), label, color in zip(positions, stages, colors):
        draw.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(239, 246, 255, 255), outline=(*color, 255), width=3)
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(*color, 255))
        width = draw.textlength(label, font=stage_font)
        draw.text((x - width / 2, y + 22), label, font=stage_font, fill=(31, 41, 55, 255))
    travel = (frame_no % 30) / 29
    if travel > 0.5:
        travel = 1 - travel
    travel *= 2
    segment = min(3, int(travel * 4))
    local = travel * 4 - segment
    if segment >= 4:
        segment, local = 3, 1
    pulse = interpolate(positions[segment], positions[min(segment + 1, 4)], local)
    draw.ellipse((pulse[0] - 8, pulse[1] - 8, pulse[0] + 8, pulse[1] + 8), fill=(255, 255, 255, 245), outline=(16, 185, 129, 255), width=3)

    draw.text((28, 334), "code snake · memory → reasoning → action → evaluation → feedback", font=small_font, fill=(107, 114, 128, 255))
    return canvas.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=96)


def main():
    user, repos, merged = github_stats()
    frames = [build_frame(frame_no, user, repos, merged) for frame_no in range(FRAME_COUNT)]
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=95, loop=0, disposal=2, optimize=True)
    print(f"generated {OUTPUT} with {len(frames)} frames for {user}")


if __name__ == "__main__":
    main()
