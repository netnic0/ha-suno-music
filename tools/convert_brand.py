"""Convert the Suno SVG logo to PNG assets for the HA brand/ folder.

Produces:
  icon.png    — 256x256  (square, logo centered with padding)
  icon@2x.png — 512x512
  logo.png    — 512x128  (wide, logo centered)
  logo@2x.png — 1024x256
"""

import io
import sys
from pathlib import Path

from PIL import Image
from reportlab.graphics import renderPM
from svglib.svglib import svg2rlg

SVG_PATH = Path(__file__).parent / "suno_logo.svg"
OUT_DIR = Path(__file__).parent / "brand_out"
OUT_DIR.mkdir(exist_ok=True)

SUNO_BLACK = (0, 0, 0, 255)
SUNO_WHITE = (255, 255, 255, 255)

# Source SVG viewBox: 606 x 149
SVG_W = 606
SVG_H = 149


def svg_to_pil(svg_path: Path, render_w: int, render_h: int) -> Image.Image:
    """Render SVG at exact pixel dimensions, return RGBA PIL image."""
    drawing = svg2rlg(str(svg_path))
    if drawing is None:
        sys.exit(f"Failed to parse SVG: {svg_path}")
    # Scale the drawing to fit render_w x render_h
    drawing.width = render_w
    drawing.height = render_h
    drawing.transform = f"scale({render_w / SVG_W}, {render_h / SVG_H})"

    buf = io.BytesIO()
    renderPM.drawToFile(drawing, buf, fmt="PNG", bg=0xFFFFFF)
    buf.seek(0)
    img = Image.open(buf).convert("RGBA")
    # Make white background transparent
    data = img.getdata()
    new_data = []
    for r, g, b, a in data:
        if r > 240 and g > 240 and b > 240:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append((r, g, b, a))
    img.putdata(new_data)
    return img


def make_icon(size: int) -> Image.Image:
    """Square icon: logo centred with ~15% padding on each side, black on transparent."""
    padding = int(size * 0.12)
    inner_w = size - 2 * padding
    inner_h = int(inner_w * SVG_H / SVG_W)
    if inner_h > size - 2 * padding:
        inner_h = size - 2 * padding
        inner_w = int(inner_h * SVG_W / SVG_H)

    logo = svg_to_pil(SVG_PATH, inner_w, inner_h)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    x = (size - inner_w) // 2
    y = (size - inner_h) // 2
    canvas.paste(logo, (x, y), logo)
    return canvas


def make_logo(width: int, height: int) -> Image.Image:
    """Wide logo: full-width with vertical centering, transparent background."""
    padding_x = int(width * 0.04)
    inner_w = width - 2 * padding_x
    inner_h = int(inner_w * SVG_H / SVG_W)
    if inner_h > height:
        inner_h = height
        inner_w = int(inner_h * SVG_W / SVG_H)

    logo = svg_to_pil(SVG_PATH, inner_w, inner_h)
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    x = (width - inner_w) // 2
    y = (height - inner_h) // 2
    canvas.paste(logo, (x, y), logo)
    return canvas


specs = [
    ("icon.png", make_icon, (256,)),
    ("icon@2x.png", make_icon, (512,)),
    ("logo.png", make_logo, (512, 128)),
    ("logo@2x.png", make_logo, (1024, 256)),
]

for filename, fn, args in specs:
    img = fn(*args)
    out = OUT_DIR / filename
    img.save(out, "PNG", optimize=True)
    print(f"  {out}  ({img.size[0]}x{img.size[1]})")

print("Done.")
