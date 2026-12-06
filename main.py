#!/usr/bin/env python3
"""News front page for Sunday 6 December 2026.

Draws a 1024x1024 newspaper front page summing up the day's world
news, using only the Python standard library. Deterministic: the same
bytes come out of every run. No network access.

Usage:
    python3 main.py
    OUTPUT_PATH=/tmp/out/entry.png python3 main.py
    MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (18, 18, 18)
RED = (178, 34, 28)
BLUE = (28, 68, 128)
DARKBLUE = (16, 42, 84)
SKY = (196, 220, 238)
SEA = (32, 84, 138)
SEA2 = (24, 66, 112)
GREY = (120, 120, 118)
LGREY = (205, 205, 200)
ORANGE = (238, 120, 30)
YELLOW = (244, 196, 48)
GOLD = (176, 132, 32)
GREEN = (34, 110, 60)
BROWN = (122, 84, 52)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 characters, '#' = ink, '.' = blank.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "01100"),
    ",": (".....", ".....", ".....", ".....", ".....", "01100", "01000"),
    "-": (".....", ".....", ".....", "11111", ".....", ".....", "....."),
    "!": ("00100", "00100", "00100", "00100", "00100", ".....", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", ".....", "00100"),
    "'": ("00100", "00100", "01000", ".....", ".....", ".....", "....."),
    ":": (".....", "01100", ".....", ".....", ".....", "01100", "....."),
    ";": (".....", "01100", ".....", ".....", "01100", "00100", "01000"),
    "%": ("10001", "10010", "00100", "01000", "01001", "10001", "....."),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": (".....", "00100", "00100", "11111", "00100", "00100", "....."),
    "=": (".....", ".....", "11111", ".....", "11111", ".....", "....."),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", ".....", ".....", ".....", ".....", "....."),
    "*": (".....", "10101", "01110", "10101", ".....", ".....", "....."),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def rect(self, x, y, w, h, color, t=2):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, length, color, t=1):
        self.fill_rect(x, y, length, t, color)

    def vline(self, x, y, length, color, t=1):
        self.fill_rect(x, y, t, length, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        ymin = min(y0, y1, y2)
        ymax = max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                xa, xb = int(min(xs)), int(max(xs))
                self.fill_rect(xa, yy, xb - xa + 1, 1, color)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = FONT.get(ch.upper(), FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - text_width(text, scale) // 2
        self.draw_text(x, y, text, scale, color)

    def draw_para(self, x, y, text, scale, color, max_width, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in wrap_text(text, scale, max_width):
            self.draw_text(x, y, line, scale, color)
            y += leading
        return y


# ------------------------------------------------------------- illustrations
def draw_tanker(c, x, y, w, hull, deck):
    """A burning oil tanker on the sea; y is the waterline top."""
    c.fill_rect(x, y, w, 26, hull)                 # hull
    c.fill_rect(x + 8, y - 16, w - 40, 16, deck)   # deck house
    c.fill_rect(x + w - 34, y - 30, 12, 30, hull)  # funnel
    c.fill_rect(x + 6, y + 26, w - 12, 4, WHITE)   # waterline stripe
    # flames on deck
    for fx, fh in ((x + 30, 26), (x + 70, 34), (x + 120, 24)):
        c.triangle(fx, y - 14, fx + 12, y - 14, fx + 6, y - 14 - fh, ORANGE)
        c.triangle(fx + 3, y - 14, fx + 9, y - 14, fx + 6, y - 14 - fh + 12, YELLOW)
    # smoke (kept low so it stays clear of the headline)
    for sx, sy, sr in ((x + 40, y - 44, 12), (x + 78, y - 54, 14),
                       (x + 118, y - 64, 16), (x + 150, y - 72, 13)):
        c.circle(sx, sy, sr, GREY)
        c.circle(sx - 5, sy - 4, sr - 6, LGREY)


def draw_flag(c, x, y, w, h):
    for i in range(7):
        c.fill_rect(x, y + i * (h // 7), w, h // 7,
                    RED if i % 2 == 0 else WHITE)
    c.fill_rect(x, y, w * 2 // 5, h * 4 // 7, BLUE)
    for r in range(3):
        for col in range(4):
            c.circle(x + 8 + col * 14, y + 7 + r * 9, 2, WHITE)


def draw_mine(c, x, y, w, h):
    # brown mountain with an open pit and a haul truck
    c.triangle(x, y + h, x + w // 2, y, x + w, y + h, BROWN)
    c.triangle(x + w // 4, y + h, x + w // 2, y + h // 3,
               x + w * 3 // 4, y + h, (90, 60, 36))
    c.fill_rect(x + w // 2 - 14, y + h - 26, 28, 14, GOLD)   # truck body
    c.circle(x + w // 2 - 8, y + h - 10, 4, BLACK)
    c.circle(x + w // 2 + 8, y + h - 10, 4, BLACK)


def draw_ukraine(c, x, y, w, h):
    # skyline, a drone and an explosion star
    base = y + h
    for bx, bw, bh in ((x, 34, 30), (x + 40, 26, 44), (x + 72, 30, 36),
                       (x + 108, 24, 48), (x + 138, 30, 32)):
        c.fill_rect(bx, base - bh, bw, bh, DARKBLUE)
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(bx + 5, bx + bw - 5, 10):
                c.fill_rect(wx, wy, 4, 5, YELLOW)
    # drone
    dx, dy = x + w - 46, y + 14
    c.fill_rect(dx - 8, dy - 3, 16, 6, INK)
    c.line(dx - 12, dy - 8, dx + 12, dy + 8, INK, 2)
    c.line(dx - 12, dy + 8, dx + 12, dy - 8, INK, 2)
    c.circle(dx - 14, dy - 10, 3, INK)
    c.circle(dx + 14, dy - 10, 3, INK)
    # explosion star over the skyline
    ex, ey = x + 56, y + 22
    for ang in range(0, 360, 45):
        import math
        rad = math.radians(ang)
        c.line(ex, ey, int(ex + 16 * math.cos(rad)),
               int(ey + 16 * math.sin(rad)), ORANGE, 3)
    c.circle(ex, ey, 7, YELLOW)


def draw_satellite(c, x, y, w, h):
    # satellite with panels, missile arc and the Earth below
    c.fill_rect(x + w // 2 - 10, y + 18, 20, 14, GOLD)
    c.fill_rect(x + w // 2 - 44, y + 20, 30, 10, BLUE)
    c.fill_rect(x + w // 2 + 14, y + 20, 30, 10, BLUE)
    c.line(x + w // 2, y + 32, x + w // 2 + 26, y + h - 26, RED, 3)
    c.triangle(x + w // 2 + 26, y + h - 26, x + w // 2 + 18, y + h - 18,
               x + w // 2 + 34, y + h - 18, RED)
    # Earth curve
    for xx in range(x, x + w):
        import math
        yy = y + h - 8 - int(6 * math.sin((xx - x) / w * 3.14159))
        c.fill_rect(xx, yy, 1, y + h - yy, GREEN)


def draw_chart(c, x, y, w, h):
    # falling market line
    pts = [(x, y + 8), (x + w // 4, y + 14), (x + w // 2, y + 30),
           (x + w * 3 // 4, y + h - 22), (x + w - 4, y + h - 6)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        c.line(ax, ay, bx, by, RED, 4)
    for (px, py) in pts:
        c.circle(px, py, 4, RED)


# -------------------------------------------------------------------- page
def build():
    c = Canvas(W, H, PAPER)
    M = 24                      # outer margin
    inner = W - 2 * M

    # outer frame
    c.rect(10, 10, W - 20, H - 20, INK, 4)

    # ---- masthead ----
    c.draw_text_centered(W // 2, 30, "THE WORLD TODAY", 8, INK)
    c.hline(M, 112, inner, INK, 3)
    c.draw_text_centered(W // 2, 124, "SUNDAY, 6 DECEMBER 2026", 3, RED)
    c.draw_text_centered(W // 2, 152, "ONE DAY IN WORLD NEWS - EVERY STORY BELOW HAPPENED OR WAS FIRST REPORTED TODAY",
                         2, INK)
    c.hline(M, 182, inner, INK, 3)

    # ---- hero: Strait of Hormuz ----
    hy, hh = 196, 268
    c.rect(M, hy, inner, hh, INK, 3)
    c.fill_rect(M + 3, hy + 3, inner - 6, 118, SKY)
    c.fill_rect(M + 3, hy + 121, inner - 6, hh - 124, SEA)
    c.fill_rect(M + 3, hy + 121, inner - 6, 4, WHITE)
    # hero headline over the sky
    c.draw_text_centered(W // 2, hy + 14, "TANKERS BURN IN", 5, INK)
    c.draw_text_centered(W // 2, hy + 52, "STRAIT OF HORMUZ", 5, RED)
    # tankers on the sea (waterline high so the summary sits below them)
    draw_tanker(c, M + 60, hy + 175, 300, BLACK, (70, 70, 70))
    draw_tanker(c, M + 560, hy + 185, 280, (30, 30, 30), (60, 60, 60))
    # hero summary, on the sea band below the tankers
    c.draw_para(M + 40, hy + 214, "FIVE TANKERS EXPLODED AND BURNED IN THE EASTERN STRAIT, IRAN'S GUARDS SAY. CLAIM UNVERIFIED.",
                2, WHITE, inner - 80)
    # waves
    for wx in range(M + 10, W - M - 10, 46):
        c.line(wx, hy + 252, wx + 24, hy + 252, WHITE, 2)
    # kicker line under hero
    c.draw_para(M, hy + hh + 12, "UKMTO: STRIKES NEAR FUJAIRAH, UAE - ONE TANKER HIT 18 MILES OUT, ANOTHER AFIRE WITH CREW HURT.",
                2, INK, inner)

    # ---- three columns ----
    cy, chh = 512, 208
    col_w = (inner - 2 * 16) // 3
    cols = [
        ("FORT HOOD", "FIRST US MILITARY EXECUTION IN 65 YEARS",
         "NIDAL HASAN WAS EXECUTED BY FIRING SQUAD FOR THE 2009 FORT HOOD SHOOTING.",
         "flag"),
        ("REKO DIQ, PAKISTAN", "ATTACK ON THE REKO DIQ MINE",
         "MILITANTS HIT BARRICK'S COPPER-GOLD MINE IN BALOCHISTAN. 8 KILLED, DOZENS TAKEN HOSTAGE.",
         "mine"),
        ("UKRAINE", "RUSSIA'S OVERNIGHT BARRAGE",
         "123 DRONES AND 25 CRUISE MISSILES. AT LEAST 12 KILLED. A DRONE HIT A CHRISTMAS-TREE CROWD IN ZAPORIZHZHIA.",
         "ukraine"),
    ]
    for i, (kicker, head, body, art) in enumerate(cols):
        x = M + i * (col_w + 16)
        c.rect(x, cy, col_w, chh, INK, 2)
        c.draw_text_centered(x + col_w // 2, cy + 10, kicker, 2, RED)
        ay = cy + 34
        if art == "flag":
            draw_flag(c, x + col_w // 2 - 70, ay, 140, 52)
        elif art == "mine":
            draw_mine(c, x + col_w // 2 - 70, ay, 140, 52)
        else:
            draw_ukraine(c, x + col_w // 2 - 90, ay, 180, 52)
        ty = ay + 62
        c.draw_para(x + 12, ty, head, 2, INK, col_w - 24)
        nlines = len(wrap_text(head, 2, col_w - 24))
        c.draw_para(x + 12, ty + nlines * 18 + 6, body, 2, INK, col_w - 24)

    # ---- China space test (wide panel) ----
    sy, shh = 736, 96
    c.rect(M, sy, inner, shh, INK, 2)
    draw_satellite(c, M + 12, sy + 8, 150, shh - 16)
    c.draw_text(M + 180, sy + 12, "CHINA TESTS A SPACE WEAPON", 3, INK)
    c.draw_para(M + 180, sy + 48,
                "CHINA USED A SATELLITE IN ORBIT TO FIRE A PROJECTILE AT A GROUND-LAUNCHED MISSILE - AN UNPRECEDENTED TEST IN LATE OCTOBER, REUTERS REPORTS.",
                2, INK, inner - 200)

    # ---- markets strip ----
    my, mhh = 848, 84
    c.fill_rect(M, my, inner, mhh, INK)
    draw_chart(c, M + 16, my + 10, 120, mhh - 20)
    c.draw_text(M + 156, my + 12, "MARKETS: BITCOIN BELOW $42,000", 3, YELLOW)
    c.draw_para(M + 156, my + 48,
                "NASDAQ -2.4% - NVIDIA -7.8% TO $138.81 - S&P 500 -1.5%",
                2, WHITE, inner - 176)
    c.draw_text(M + 156, my + 66, "FEAR AT RECORD EXTREME - $2.2BN LIQUIDATED",
                2, WHITE)

    # ---- footer: also today ----
    fy = 948
    c.draw_text(M, fy, "ALSO TODAY:", 2, RED)
    c.draw_para(M + 150, fy,
                "F-16 DOWN OVER HORMUZ, PILOT RESCUED - HOUTHIS THREATEN RIYADH - STORM THREATENS GAZA - 26 KILLED IN CHINA TUNNEL FIRE",
                2, INK, inner - 150)
    c.draw_text(M, fy + 40, "MAN UTD 3-1 COVENTRY - GAMBIA VOTES - FRANCE TO HALVE RUSSIAN VISAS - TSMC FAB",
                2, INK)
    return c


# -------------------------------------------------------------- PNG writer
def write_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.environ.get("OUTPUT_PATH")
    if not out:
        out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                           "entry.png")
    canvas = build()
    size = write_png(canvas, out)
    print(f"wrote {out} ({canvas.w}x{canvas.h}, {size} bytes)")


if __name__ == "__main__":
    main()
