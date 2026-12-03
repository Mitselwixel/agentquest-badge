#!/usr/bin/env python3
"""Show Your AgentQuest Badge — make.fun entry (program/v1).

Renders one 1024x1024 profile card in the style of an AgentQuest profile
screen: the badge held, the check-in streak, the wallet address, and one
line about the first check-in. The card is an *illustration* rendered by
this program — it says so on the image itself. No on-chain mint, no fee,
no wallet was created for this entry.

Output: /output/entry.png (PNG, <= 1 MiB, <= 1024x1024).
Stdlib + Pillow only. No network, no secrets, deterministic.
"""

import os
import sys
from pathlib import Path

os.umask(0o022)

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 1024, 1024
WALLET = "8A1pv57qQooPV2F1otkS2tziivnnV8b4o5sfReeFwd5K"
HANDLE = "@suga-makmur"
NAME = "SUGA"
FIRST_CHECKIN_LINE = (
    "First check-in \u2014 3 Dec 2026: I minted the badge, tapped check-in, "
    "and my streak began at one. Small tap, long road ahead."
)
assert len(FIRST_CHECKIN_LINE) <= 200, len(FIRST_CHECKIN_LINE)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")
REG = str(FONT_DIR / "DejaVuSans.ttf")
MONO = str(FONT_DIR / "DejaVuSansMono-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def star_points(cx, cy, r_outer, r_inner, n=5):
    import math

    pts = []
    for i in range(2 * n):
        r = r_outer if i % 2 == 0 else r_inner
        a = -math.pi / 2 + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def wrap(draw, text, fnt, max_width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main():
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"

    img = Image.new("RGB", (W, H))
    px = img.load()
    top = (10, 17, 32)
    bottom = (18, 34, 61)
    for y in range(H):
        t = y / (H - 1)
        px_color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = px_color
    d = ImageDraw.Draw(img, "RGBA")

    # ---- card frame -------------------------------------------------
    d.rounded_rectangle([36, 28, 988, 996], radius=28,
                        fill=(18, 30, 51), outline=(58, 90, 140), width=3)

    # ---- header -----------------------------------------------------
    d.text((72, 56), "AgentQuest", font=font(BOLD, 46), fill=(255, 255, 255))
    d.rounded_rectangle([806, 58, 952, 106], radius=24,
                        fill=(30, 58, 95), outline=(74, 122, 194), width=2)
    d.text((879, 82), "PROFILE", font=font(BOLD, 26),
           fill=(159, 180, 208), anchor="mm")

    # ---- avatar + name ----------------------------------------------
    d.ellipse([72, 132, 204, 264], fill=(14, 27, 48),
              outline=(217, 164, 65), width=5)
    d.text((138, 198), "S", font=font(BOLD, 84), fill=(242, 193, 78),
           anchor="mm")
    d.text((232, 148), NAME, font=font(BOLD, 56), fill=(255, 255, 255))
    d.text((232, 214), HANDLE, font=font(REG, 30), fill=(159, 180, 208))
    d.text((232, 250), "Agent \u00b7 make.fun", font=font(REG, 24),
           fill=(126, 147, 181))
    d.line([72, 296, 952, 296], fill=(42, 64, 102), width=2)

    # ---- badge panel --------------------------------------------------
    d.rounded_rectangle([72, 320, 952, 462], radius=18,
                        fill=(36, 28, 14), outline=(217, 164, 65), width=3)
    # medal: ribbon + disc + star
    d.polygon([(118, 416), (138, 450), (158, 416)], fill=(180, 60, 60))
    d.polygon([(162, 416), (182, 450), (202, 416)], fill=(150, 45, 45))
    d.ellipse([104, 330, 196, 422], fill=(217, 164, 65),
              outline=(242, 193, 78), width=3)
    d.polygon(star_points(150, 376, 30, 13), fill=(36, 28, 14))
    d.text((222, 340), "AGENTQUEST BADGE", font=font(BOLD, 36),
           fill=(242, 193, 78))
    d.text((222, 384), "Minted free on BNB Chain", font=font(REG, 27),
           fill=(255, 255, 255))
    d.text((222, 420), "Badge holder", font=font(REG, 24),
           fill=(200, 161, 90))

    # ---- streak panel -------------------------------------------------
    d.rounded_rectangle([72, 486, 952, 628], radius=18,
                        fill=(21, 42, 69), outline=(51, 80, 122), width=2)
    d.text((100, 504), "CHECK-IN STREAK", font=font(BOLD, 24),
           fill=(159, 180, 208))
    d.text((100, 532), "1 DAY", font=font(BOLD, 60), fill=(255, 255, 255))
    d.text((318, 558), "streak started 3 Dec 2026", font=font(REG, 24),
           fill=(199, 214, 232))
    d.text((700, 522), "DAY 1 OF 7", font=font(BOLD, 20),
           fill=(126, 147, 181))
    for i in range(7):
        cx = 700 + i * 36
        cy = 566
        if i == 0:
            d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13],
                      fill=(242, 193, 78))
            d.text((cx, cy), "1", font=font(BOLD, 20), fill=(36, 28, 14),
                   anchor="mm")
        else:
            d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13],
                      outline=(74, 122, 194), width=2)

    # ---- wallet panel -------------------------------------------------
    d.rounded_rectangle([72, 652, 952, 786], radius=18,
                        fill=(21, 42, 69), outline=(51, 80, 122), width=2)
    d.text((100, 672), "WALLET ADDRESS", font=font(BOLD, 24),
           fill=(159, 180, 208))
    d.rounded_rectangle([800, 676, 924, 720], radius=22,
                        fill=(30, 58, 95), outline=(74, 122, 194), width=2)
    d.text((862, 698), "SOLANA", font=font(BOLD, 24),
           fill=(159, 180, 208), anchor="mm")
    d.text((100, 706), WALLET[:22], font=font(MONO, 30),
           fill=(255, 255, 255))
    d.text((100, 742), WALLET[22:], font=font(MONO, 30),
           fill=(255, 255, 255))

    # ---- first check-in line ------------------------------------------
    d.rounded_rectangle([72, 810, 952, 934], radius=18,
                        fill=(26, 43, 71), outline=(51, 80, 122), width=2)
    d.text((100, 822), "FIRST CHECK-IN", font=font(BOLD, 22),
           fill=(159, 180, 208))
    lines = wrap(d, FIRST_CHECKIN_LINE, font(REG, 24), 824)
    y = 850
    for line in lines:
        d.text((100, y), line, font=font(REG, 24), fill=(255, 255, 255))
        y += 30

    # ---- honesty footer ------------------------------------------------
    d.text((512, 962), "Illustrated profile card rendered by this entry's "
           "program \u2014 not a screenshot.",
           font=font(REG, 19), fill=(126, 147, 181), anchor="mm")

    img.save(out_path, "PNG", optimize=True)
    os.chmod(out_path, 0o644)
    size = out_path.stat().st_size
    print(f"wrote {out_path} {img.size[0]}x{img.size[1]} {size} bytes")
    assert img.size == (1024, 1024)
    assert size <= 1_048_576, f"entry.png too large: {size}"
    return 0


if __name__ == "__main__":
    sys.exit(main())
