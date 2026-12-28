from base64 import b64encode
from io import BytesIO
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFilter, ImageSequence


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
BASE_PATH = ASSETS / "mynkoh-base.jpg"
WEBP_PATH = ASSETS / "banner.webp"
SVG_PATH = ASSETS / "banner.svg"
FRAMES = 32
DURATION = 120


def flame_layer(size, frame):
    width, height = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    phase = frame / FRAMES * math.tau
    cx, cy = 205, 316
    for index in range(5):
        wobble = math.sin(phase * 1.2 + index * 1.7) * (8 + index * 2)
        rise = math.cos(phase * 1.4 + index) * 10
        x = cx + wobble + (index - 2) * 10
        y = cy + rise - index * 6
        rx = 42 - index * 4
        ry = 88 - index * 8
        points = [(x, y + ry), (x - rx, y + 18), (x - rx * 0.4, y - ry), (x + rx * 0.35, y - 12), (x + rx, y + 20)]
        draw.polygon(points, fill=(145, 61, 255, max(18, 74 - index * 9)))
    draw.ellipse((105, 242, 295, 430), fill=(138, 62, 246, 54))
    glow = layer.filter(ImageFilter.GaussianBlur(18))
    layer = Image.alpha_composite(glow, layer)
    draw = ImageDraw.Draw(layer)
    for index in range(8):
        angle = phase * 0.9 + index * 0.8
        radius = 44 + (index % 3) * 24
        x = cx + math.cos(angle) * radius
        y = cy - 10 + math.sin(angle) * radius * 0.65
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(224, 175, 255, 170))
    return layer


def make_webp(base):
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).ellipse((70, 178, 335, 454), fill=255)
    ImageDraw.Draw(mask).rectangle((0, 0, base.width, int(base.height * 0.22)), fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(20))
    frames = []
    for frame_no in range(FRAMES):
        overlay = flame_layer(base.size, frame_no)
        composite = Image.composite(overlay, Image.new("RGBA", base.size, (0, 0, 0, 0)), mask)
        result = Image.alpha_composite(base.convert("RGBA"), composite).convert("RGB")
        frames.append(result)
    frames[0].save(WEBP_PATH, save_all=True, append_images=frames[1:], duration=DURATION, loop=0, quality=94, method=6)


def make_svg(base):
    buffer = BytesIO()
    base.save(buffer, format="JPEG", quality=96, optimize=True)
    image_uri = "data:image/jpeg;base64," + b64encode(buffer.getvalue()).decode("ascii")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{base.width}" height="{base.height}" viewBox="0 0 {base.width} {base.height}" role="img" aria-label="Mynkoh animated banner">
  <title>Mynkoh animated banner</title>
  <defs>
    <clipPath id="eyeClip"><ellipse cx="202" cy="316" rx="132" ry="138"/></clipPath>
    <filter id="flameNoise" x="-30%" y="-30%" width="160%" height="160%">
      <feTurbulence type="fractalNoise" baseFrequency="0.018 0.055" numOctaves="2" seed="7" result="noise">
        <animate attributeName="baseFrequency" dur="2.8s" values="0.018 0.055;0.024 0.072;0.018 0.055" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="18" xChannelSelector="R" yChannelSelector="G"/>
      <feGaussianBlur stdDeviation="1.4"/>
    </filter>
    <filter id="glow"><feGaussianBlur stdDeviation="9"/></filter>
  </defs>
  <image href="{image_uri}" width="{base.width}" height="{base.height}" preserveAspectRatio="none"/>
  <g clip-path="url(#eyeClip)" filter="url(#flameNoise)" opacity="0.72">
    <ellipse cx="202" cy="316" rx="100" ry="126" fill="#9a43ff" opacity="0.27" filter="url(#glow)">
      <animateTransform attributeName="transform" type="translate" values="0 0;4 -6;-3 3;0 0" dur="3.6s" repeatCount="indefinite"/>
    </ellipse>
    <path d="M202 426 C140 374 168 332 188 300 C177 267 212 238 218 204 C253 261 240 290 263 320 C286 355 253 396 202 426Z" fill="#9f4cff" opacity="0.56">
      <animateTransform attributeName="transform" type="translate" values="0 0;-5 -4;5 2;0 0" dur="2.4s" repeatCount="indefinite"/>
    </path>
    <path d="M190 420 C149 374 183 347 201 319 C188 290 215 262 231 232 C252 289 230 314 250 342 C265 375 232 405 190 420Z" fill="#d28aff" opacity="0.42">
      <animateTransform attributeName="transform" type="translate" values="0 0;3 -8;-4 1;0 0" dur="1.9s" repeatCount="indefinite"/>
    </path>
    <g fill="#e0aaff">
      <circle cx="158" cy="306" r="3"><animate attributeName="cy" values="306;256;306" dur="2.6s" repeatCount="indefinite"/></circle>
      <circle cx="241" cy="351" r="3"><animate attributeName="cy" values="351;286;351" dur="3.1s" repeatCount="indefinite"/></circle>
      <circle cx="225" cy="276" r="2"><animate attributeName="cy" values="276;232;276" dur="2.1s" repeatCount="indefinite"/></circle>
    </g>
  </g>
</svg>\n'''
    SVG_PATH.write_text(svg, encoding="utf-8")


def main():
    base = Image.open(BASE_PATH).convert("RGB")
    make_webp(base)
    make_svg(base)
    print(f"generated {WEBP_PATH} and {SVG_PATH}")


if __name__ == "__main__":
    main()
