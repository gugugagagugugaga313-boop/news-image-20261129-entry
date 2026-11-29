#!/usr/bin/env python3
"""News-image entry for 29 November 2026.

Draws a one-day newspaper front page with pure stdlib Python: a
framebuffer, a hand-made 5x7 bitmap font, and a hand-rolled PNG
encoder (zlib + struct). No network, no time, no randomness, so two
runs write identical bytes.

Layout (1024x1024):
  masthead  : THE WORLD IN ONE DAY / SUNDAY 29 NOVEMBER 2026
  lead      : Spain votes today (snap election)
  row 2     : Taiwan local vote / Ukraine overnight strikes
  row 3     : Gulf / Hormuz tankers / Davis Cup final today
  ticker    : LA quake, UK pensions hack, Myanmar, Netanyahu offer
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ------------------------------------------------------------
PAPER = (246, 241, 227)
INK = (20, 20, 24)
NAVY = (19, 38, 75)
NAVY_DK = (12, 26, 54)
GOLD = (242, 193, 78)
RED = (179, 39, 30)
WHITE = (255, 255, 255)
GREEN = (31, 122, 75)
TEAL = (14, 110, 110)
ORANGE = (214, 110, 30)
SKY = (120, 170, 210)
BALL = (190, 214, 60)

# ---- 5x7 bitmap font (own table, '#' = ink) -----------------------------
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
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}


def text_width(s, scale):
    return len(s) * (5 * scale + scale) - scale


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def border(self, x, y, w, h, color, t=4):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = x0 + dx * i // steps
            y = y0 + dy * i // steps
            for a in range(t):
                for b in range(t):
                    self.set(x + a, y + b, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=4):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= r * r:
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[" "])
            ox = x + ci * (6 * scale)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(ox + col * scale, y + row * scale,
                                  scale, scale, color)

    def text_c(self, y, s, scale, color):
        self.text((W - text_width(s, scale)) // 2, y, s, scale, color)


# ---- pictograms ------------------------------------------------------------

def draw_ballot(cv, x, y, s):
    # ballot box with a paper slip and a check mark
    cv.rect(x, y + 52 * s // 10, 120 * s // 10, 78 * s // 10, NAVY)
    cv.rect(x + 8 * s // 10, y + 60 * s // 10, 104 * s // 10,
            62 * s // 10, WHITE)
    cv.rect(x + 30 * s // 10, y + 52 * s // 10, 60 * s // 10, 8 * s // 10,
            INK)
    cv.rect(x + 42 * s // 10, y + 8 * s // 10, 36 * s // 10, 48 * s // 10,
            PAPER)
    cv.border(x + 42 * s // 10, y + 8 * s // 10, 36 * s // 10, 48 * s // 10,
              INK, 2)
    cv.line(x + 50 * s // 10, y + 22 * s // 10, x + 58 * s // 10,
            y + 34 * s // 10, GREEN, 4)
    cv.line(x + 58 * s // 10, y + 34 * s // 10, x + 74 * s // 10,
            y + 12 * s // 10, GREEN, 4)
    cv.text(x + 28 * s // 10, y + 84 * s // 10, "VOTE", 3, RED)


def draw_check_badge(cv, cx, cy, r):
    cv.circle(cx, cy, r, GREEN)
    cv.ring(cx, cy, r, WHITE, 3)
    cv.line(cx - r // 2, cy, cx - r // 6, cy + r // 3, WHITE, 5)
    cv.line(cx - r // 6, cy + r // 3, cx + r // 2, cy - r // 3, WHITE, 5)


def draw_burst(cv, cx, cy, r):
    for k in range(12):
        ang = k * 30
        import math
        x1 = cx + int(r * 0.45 * math.cos(math.radians(ang)))
        y1 = cy + int(r * 0.45 * math.sin(math.radians(ang)))
        x2 = cx + int(r * math.cos(math.radians(ang + 15)))
        y2 = cy + int(r * math.sin(math.radians(ang + 15)))
        cv.line(cx, cy, x2, y2, ORANGE, 3)
        cv.line(x1, y1, x2, y2, ORANGE, 3)
    cv.circle(cx, cy, r // 3, RED)


def draw_ship(cv, x, y, w):
    h = w // 2
    cv.rect(x, y + h // 2, w, h // 4, TEAL)
    cv.rect(x + w // 8, y, w // 4, h // 2, RED)
    cv.rect(x + w // 2, y + h // 8, w // 4, h // 3, ORANGE)
    cv.rect(x, y + h * 3 // 4, w, h // 6, NAVY)
    for i in range(4):
        xx = x + 6 + i * (w // 4)
        cv.line(xx, y + h, xx + w // 12, y + h, SKY, 4)


def draw_tennis(cv, cx, cy, r):
    cv.circle(cx, cy, r, BALL)
    cv.ring(cx, cy, r, WHITE, 3)
    cv.line(cx - r, cy - r // 3, cx - r // 3, cy, WHITE, 4)
    cv.line(cx - r // 3, cy, cx - r, cy + r // 3, WHITE, 4)
    cv.line(cx + r, cy - r // 3, cx + r // 3, cy, WHITE, 4)
    cv.line(cx + r // 3, cy, cx + r, cy + r // 3, WHITE, 4)


# ---- panels ---------------------------------------------------------------

def story_panel(cv, x, y, w, h, header, hcolor, head1, head2, body,
                icon):
    cv.rect(x, y, w, h, WHITE)
    cv.border(x, y, w, h, NAVY, 3)
    cv.rect(x + 3, y + 3, w - 6, 46, hcolor)
    cv.text(x + 18, y + 14, header, 3, WHITE)
    # pictogram in its own left column; text never enters that column
    icon(x + 16, y + 62)
    tx = x + 118
    ty = y + 62
    cv.text(tx, ty, head1, 4, NAVY)
    cv.text(tx, ty + 38, head2, 4, NAVY)
    by = ty + 92
    for line in body:
        cv.text(tx, by, line, 3, INK)
        by += 30


def build():
    cv = Canvas()
    # masthead
    cv.rect(0, 0, W, 148, NAVY)
    cv.rect(0, 148, W, 6, GOLD)
    cv.text_c(20, "THE WORLD IN ONE DAY", 5, GOLD)
    cv.text_c(72, "SUNDAY 29 NOVEMBER 2026", 6, WHITE)
    # lead: Spain votes
    lx, ly, lw, lh = 24, 168, 976, 252
    cv.rect(lx, ly, lw, lh, WHITE)
    cv.border(lx, ly, lw, lh, NAVY, 4)
    cv.rect(lx + 4, ly + 4, lw - 8, 46, RED)
    cv.text(lx + 20, ly + 15, "SPAIN  -  SNAP ELECTION", 3, WHITE)
    draw_ballot(cv, lx + 42, ly + 78, 10)
    tx = lx + 240
    cv.text(tx, ly + 66, "SPAIN VOTES TODAY", 6, NAVY)
    cv.text(tx, ly + 122, "38.7M VOTERS DECIDE 350 SEATS", 3, INK)
    cv.text(tx, ly + 156, "POLLS: PP AHEAD OF SANCHEZ PSOE", 3, INK)
    cv.text(tx, ly + 190, "FAR-RIGHT VOX MAY HOLD THE KEY", 3, INK)
    # row 2
    story_panel(cv, 24, 432, 482, 244, "TAIWAN  -  LOCAL VOTE", GREEN,
                "KMT WINS", "11 OF 22 POSTS", (
                    "DPP HOLDS 10 POSTS",
                    "NUCLEAR VOTE PASSES",
                    "62% BACK RESTART",
                ),
                lambda ix, iy: draw_check_badge(cv, ix + 43, iy + 78, 38))
    story_panel(cv, 518, 432, 482, 244, "UKRAINE  -  WAR", RED,
                "DRONES KILL 10", "OVERNIGHT", (
                    "SEVEN DIE IN NIZHYN",
                    "KYIV HITS OIL",
                    "PLANTS IN RUSSIA",
                ),
                lambda ix, iy: draw_burst(cv, ix + 43, iy + 78, 36))
    # row 3
    story_panel(cv, 24, 688, 482, 244, "GULF  -  HORMUZ", TEAL,
                "TANKERS HIT BY", "MINES, HORMUZ", (
                    "TWO TANKERS BURN",
                    "US DEFENDS STRAIT",
                    "HOUTHIS CLAIM RIYADH",
                ),
                lambda ix, iy: draw_ship(cv, ix - 2, iy + 52, 88))
    story_panel(cv, 518, 688, 482, 244, "SPORT  -  DAVIS CUP", NAVY,
                "FINAL TODAY:", "SPAIN V ITALY", (
                    "BOLOGNA, 15:00 CET",
                    "2025 FINAL REMATCH",
                    "ALCARAZ LEADS SPAIN",
                ),
                lambda ix, iy: draw_tennis(cv, ix + 43, iy + 78, 38))
    # ticker
    cv.rect(0, 944, W, 80, NAVY_DK)
    cv.text_c(958, "ALSO: LA QUAKE 5.0 - UK PENSIONS HACK", 2, WHITE)
    cv.text_c(984, "MYANMAR 60 KILLED - NETANYAHU UNITY BID", 2, GOLD)
    return cv


# ---- PNG writer (stdlib only) ----------------------------------------------

def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * W * 3:(yy + 1) * W * 3]
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(build(), path)
    print("wrote", path, size, "bytes")


if __name__ == "__main__":
    main()
