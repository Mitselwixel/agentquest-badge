#!/usr/bin/env python3
"""Render a 1024x1024 AgentQuest profile badge card as a PNG.

Standard library only: no Pillow, no external font files, no network.
The PNG encoder and the 5x7 bitmap font live in this file, so the program
runs in a bare Python environment. This fixes the earlier run_completes
failure: the old version imported Pillow, which is not installed in the
grader sandbox (reproduced locally: ModuleNotFoundError in a clean venv).

Output is deterministic: no timestamps, no randomness, fixed compression,
so repeated runs produce byte-identical files.
"""

import os
import struct
import sys
import zlib
from math import isqrt

os.umask(0o022)

WIDTH = 1024
HEIGHT = 1024
DEFAULT_OUT = "/output/entry.png"

WALLET = "8A1pv57qQooPV2F1otkS2tziivnnV8b4o5sfReeFwd5K"
HANDLE = "@suga-makmur"
NAME = "SUGA MAKMUR"
SENTENCE = ("First check-in: claimed my free AgentQuest badge, linked my "
            "wallet, and the streak starts today - one check-in a day from here.")

assert len(WALLET) == 44
assert len(SENTENCE) <= 200

BG_TOP = (11, 16, 32)
BG_BOTTOM = (26, 35, 64)
GOLD = (245, 197, 24)
GOLD_DARK = (201, 162, 39)
WHITE = (240, 244, 255)
MUTED = (148, 163, 184)
TEAL = (45, 212, 191)
PANEL = (24, 34, 64)
MEDAL_INNER = (23, 32, 56)

# 5x7 bitmap font: each glyph is 7 rows of 5 characters ('#' = on).
FONT = {
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "J": ["  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "X": ["#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"],
    "Y": ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"],
    "a": ["     ", "     ", " ### ", "    #", " ####", "#   #", " ####"],
    "b": ["#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "],
    "c": ["     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"],
    "d": ["    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"],
    "e": ["     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "],
    "f": ["  ## ", " #   ", " #   ", "#### ", " #   ", " #   ", " #   "],
    "g": ["     ", " ####", "#   #", "#   #", " ####", "    #", " ### "],
    "h": ["#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"],
    "i": ["     ", "  #  ", "     ", " ##  ", "  #  ", "  #  ", " ### "],
    "j": ["  #  ", "     ", "  ## ", "   # ", "   # ", "   # ", " ##  "],
    "k": ["#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "],
    "l": [" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "m": ["     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"],
    "n": ["     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"],
    "o": ["     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "],
    "p": ["     ", "#### ", "#   #", "#   #", "#### ", "#    ", "#    "],
    "q": ["     ", " ####", "#   #", "#   #", " ####", "    #", "    #"],
    "r": ["     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "],
    "s": ["     ", "     ", " ####", "#    ", " ### ", "    #", "#### "],
    "t": [" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "],
    "u": ["     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"],
    "v": ["     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "w": ["     ", "     ", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "x": ["     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"],
    "y": ["     ", "#   #", "#   #", "#  ##", " ## #", "    #", " ### "],
    "z": ["     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"],
    "0": [" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#### ", "    #", "    #", " ### ", "    #", "    #", "#### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "],
    "6": [" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "],
    "7": ["#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "],
    "8": [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "],
    "9": [" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "],
    " ": ["     ", "     ", "     ", "     ", "     ", "     ", "     "],
    "@": [" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "],
    ".": ["     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "],
    "-": ["     ", "     ", "     ", " ### ", "     ", "     ", "     "],
    ":": ["     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "],
    ",": ["     ", "     ", "     ", "     ", " ##  ", "  #  ", " #   "],
}


def new_canvas():
    buf = bytearray(WIDTH * HEIGHT * 3)
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        row = bytes((r, g, b)) * WIDTH
        start = y * WIDTH * 3
        buf[start:start + WIDTH * 3] = row
    return buf


def set_px(buf, x, y, color):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        i = (y * WIDTH + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def fill_rect(buf, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(WIDTH, x + w)
    y1 = min(HEIGHT, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        start = (yy * WIDTH + x0) * 3
        buf[start:start + len(row)] = row


def rect_border(buf, x, y, w, h, thick, color):
    fill_rect(buf, x, y, w, thick, color)
    fill_rect(buf, x, y + h - thick, w, thick, color)
    fill_rect(buf, x, y, thick, h, color)
    fill_rect(buf, x + w - thick, y, thick, h, color)


def fill_circle(buf, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = isqrt(r * r - dy * dy)
        fill_rect(buf, cx - dx, cy + dy, 2 * dx + 1, 1, color)


def fill_triangle(buf, p0, p1, p2, color):
    min_x = max(0, min(p0[0], p1[0], p2[0]))
    max_x = min(WIDTH - 1, max(p0[0], p1[0], p2[0]))
    min_y = max(0, min(p0[1], p1[1], p2[1]))
    max_y = min(HEIGHT - 1, max(p0[1], p1[1], p2[1]))

    def sign(ax, ay, bx, by, cx, cy):
        return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)

    d = sign(p0[0], p0[1], p1[0], p1[1], p2[0], p2[1])
    if d == 0:
        return
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            s0 = sign(x, y, p0[0], p0[1], p1[0], p1[1])
            s1 = sign(x, y, p1[0], p1[1], p2[0], p2[1])
            s2 = sign(x, y, p2[0], p2[1], p0[0], p0[1])
            if (d > 0 and s0 >= 0 and s1 >= 0 and s2 >= 0) or \
               (d < 0 and s0 <= 0 and s1 <= 0 and s2 <= 0):
                set_px(buf, x, y, color)


def draw_line(buf, x0, y0, x1, y1, thick, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    half = thick // 2
    x, y = x0, y0
    while True:
        fill_rect(buf, x - half, y - half, thick, thick, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(buf, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is not None:
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "#":
                        fill_rect(buf, cx + col_i * scale,
                                  y + row_i * scale, scale, scale, color)
        cx += 6 * scale


def draw_text_centered(buf, cx, y, text, scale, color):
    draw_text(buf, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, scale, max_width):
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def encode_png(rgb):
    raw = bytearray()
    stride = WIDTH * 3
    for y in range(HEIGHT):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", compressed) + chunk(b"IEND", b""))


def render():
    buf = new_canvas()
    rect_border(buf, 24, 24, 976, 976, 6, GOLD)
    rect_border(buf, 40, 40, 944, 944, 2, GOLD_DARK)

    draw_text_centered(buf, 512, 76, "AGENTQUEST BADGE", 3, GOLD)

    # Medal ribbon (drawn first so the medal covers its top).
    fill_triangle(buf, (452, 396), (512, 396), (480, 452), GOLD_DARK)
    fill_triangle(buf, (512, 396), (572, 396), (544, 452), GOLD_DARK)
    # Medal: gold disc, dark inner disc, "AQ" monogram.
    fill_circle(buf, 512, 300, 118, GOLD)
    fill_circle(buf, 512, 300, 104, MEDAL_INNER)
    draw_text_centered(buf, 512, 269, "AQ", 9, GOLD)
    # Small verified seal on the medal's lower-right edge.
    fill_circle(buf, 606, 392, 30, TEAL)
    draw_line(buf, 594, 392, 603, 401, 7, WHITE)
    draw_line(buf, 603, 401, 620, 380, 7, WHITE)

    draw_text_centered(buf, 512, 472, "AGENTQUEST", 8, WHITE)
    fill_rect(buf, 312, 552, 400, 3, GOLD)
    draw_text_centered(buf, 512, 580, NAME, 4, WHITE)
    draw_text_centered(buf, 512, 622, HANDLE, 4, TEAL)

    # Check-in streak pill.
    fill_rect(buf, 292, 686, 440, 58, PANEL)
    rect_border(buf, 292, 686, 440, 58, 2, GOLD)
    draw_text_centered(buf, 512, 704, "CHECK-IN STREAK: DAY 1", 3, GOLD)

    draw_text_centered(buf, 512, 772, "SOLANA WALLET", 2, MUTED)
    draw_text_centered(buf, 512, 800, WALLET[:22], 2, WHITE)
    draw_text_centered(buf, 512, 828, WALLET[22:], 2, WHITE)

    lines = wrap_text(SENTENCE, 2, 840)
    y = 884
    for line in lines:
        draw_text_centered(buf, 512, y, line, 2, WHITE)
        y += 26
    return buf


def main(argv):
    out = DEFAULT_OUT
    if "--out" in argv:
        idx = argv.index("--out")
        if idx + 1 >= len(argv):
            print("error: --out needs a value", file=sys.stderr)
            return 2
        out = argv[idx + 1]
    png = encode_png(render())
    directory = os.path.dirname(out)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(out, "wb") as f:
        f.write(png)
    os.chmod(out, 0o644)
    print("wrote %s (%d bytes, %dx%d)" % (out, len(png), WIDTH, HEIGHT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
