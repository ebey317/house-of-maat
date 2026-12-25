"""Generate the Ma'at court-filing logo (PNG) with Pillow.

Design: deep indigo field, gold Ma'at feather (the ostrich feather that
stands for truth/order), scales motif, wordmark. Deterministic output —
same input, same bytes.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 640
BG = (13, 20, 36)        # deep indigo
GOLD = (212, 175, 55)    # Ma'at gold
LIGHT = (232, 226, 210)  # parchment text
DIM = (120, 132, 152)    # muted slate

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def _feather(draw, cx, cy, scale, color):
    """An ostrich-feather silhouette: central shaft + barbs fanning up."""
    # shaft
    draw.line([(cx, cy + 150 * scale), (cx, cy - 190 * scale)],
              fill=color, width=max(2, int(6 * scale)))
    # barbs: pairs of short lines curving from the shaft outward
    for i in range(1, 13):
        t = i / 12.0
        y = cy - 160 * scale * t
        spread = (40 + 90 * t) * scale
        width = max(1, int(2 * scale * (1.15 - 0.5 * t)))
        # left barb
        draw.line([(cx, y), (cx - spread, y - 26 * scale)],
                  fill=color, width=width)
        # right barb
        draw.line([(cx, y), (cx + spread, y - 26 * scale)],
                  fill=color, width=width)
    # tip fringe
    for dx in (-14, 0, 14):
        draw.line([(cx, cy - 185 * scale), (cx + dx * scale, cy - 215 * scale)],
                  fill=color, width=max(1, int(2 * scale)))


def _scales(draw, cx, cy, scale, color):
    """Scales of justice above the feather: beam + two pans."""
    # central post
    draw.line([(cx, cy + 120 * scale), (cx, cy - 40 * scale)],
              fill=color, width=max(2, int(5 * scale)))
    # beam
    draw.line([(cx - 130 * scale, cy - 40 * scale), (cx + 130 * scale, cy - 40 * scale)],
              fill=color, width=max(2, int(5 * scale)))
    # stalks
    for sx in (-1, 1):
        x = cx + sx * 110 * scale
        draw.line([(x, cy - 40 * scale), (x, cy + 30 * scale)],
                  fill=color, width=max(1, int(3 * scale)))
        # pan (arc)
        draw.arc([x - 42 * scale, cy + 30 * scale, x + 42 * scale, cy + 114 * scale],
                 200, 340, fill=color, width=max(1, int(3 * scale)))


def make_logo(path: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # subtle border frame
    d.rectangle([18, 18, W - 18, H - 18], outline=(40, 52, 76), width=2)

    # scales mark (top), feather mark (bottom) — one emblem stacked
    _scales(d, W // 2, 250, 1.05, GOLD)
    _feather(d, W // 2, 430, 0.95, GOLD)

    font_word = ImageFont.truetype(FONT_BOLD, 54)
    font_sub = ImageFont.truetype(FONT_REG, 26)
    font_tag = ImageFont.truetype(FONT_REG, 20)

    word = "HOUSE OF MA'AT"
    bbox = d.textbbox((0, 0), word, font=font_word)
    d.text(((W - (bbox[2] - bbox[0])) / 2, 560), word, font=font_word, fill=LIGHT)

    sub = "COURT FILING & DOCUMENT SYSTEM"
    bbox = d.textbbox((0, 0), sub, font=font_sub)
    d.text(((W - (bbox[2] - bbox[0])) / 2, 626), sub, font=font_sub, fill=DIM)

    # thin gold rule under the wordmark
    d.line([(220, 616), (W - 220, 616)], fill=GOLD, width=2)

    img.save(path, "PNG")
    return path


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "maat-logo.png"
    print(make_logo(out))
