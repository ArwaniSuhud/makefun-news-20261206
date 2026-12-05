#!/usr/bin/env python3
"""The Sunday Edition - newspaper front page, 1024x1024 PNG.

Pure Python standard library only (os, struct, zlib). No Pillow, no
numpy, no third-party code. The PNG encoder and the 5x7 bitmap font
are written from scratch here. All facts are embedded; no network.
Writes entry.png to $MAKEFUN_OUTPUT_DIR (fallback /output/entry.png).
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 241, 227)
INK = (17, 17, 17)
WHITE = (255, 255, 255)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
TEAL = (13, 116, 128)
GOLD = (180, 130, 29)
GREEN = (34, 120, 60)
GREY = (90, 90, 90)
LIGHT = (232, 226, 210)
ORANGE = (217, 119, 6)
PURPLE = (107, 33, 168)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, capital letters, digits and basic punctuation.
# Each glyph is 7 rows of 5 characters; '#' is a set pixel.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(-r, r + 1):
            half = int((r * r - yy * yy) ** 0.5)
            for xx in range(-half, half + 1):
                self.set(cx + xx, cy + yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(-r, r + 1):
            for xx in range(-r, r + 1):
                d = (xx * xx + yy * yy) ** 0.5
                if r - t <= d <= r:
                    self.set(cx + xx, cy + yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        ymin = min(y0, y1, y2)
        ymax = max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by) or (yy == ymax and yy == max(ay, by)):
                    t = (yy - ay) / (by - ay)
                    xs.append(int(ax + t * (bx - ax)))
            if len(xs) >= 2:
                for xx in range(min(xs), max(xs) + 1):
                    self.set(xx, yy, c)


def text_width(s, scale, spacing=2):
    return len(s) * (5 * scale + spacing) - spacing


def draw_text(cv, x, y, s, scale, color, spacing=2):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 5 * scale + spacing
    return cx


def wrap_text(s, max_width, scale, spacing=2):
    s = s.upper()
    words = s.split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale, spacing) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(cv, x, y, s, max_width, scale, color, spacing=2, leading=None):
    if leading is None:
        leading = 7 * scale + 4
    lines = wrap_text(s, max_width, scale, spacing)
    yy = y
    for ln in lines:
        draw_text(cv, x, yy, ln, scale, color, spacing)
        yy += leading
    return yy

# ---------------------------------------------------------------- PNG
def chunk(ctype, data):
    out = struct.pack('>I', len(data)) + ctype + data
    out += struct.pack('>I', zlib.crc32(ctype + data) & 0xffffffff)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    data = b'\x89PNG\r\n\x1a\n'
    data += chunk(b'IHDR', ihdr)
    data += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    data += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)

# ---------------------------------------------------------------- icons
def draw_icon(cv, x, y, kind, accent):
    # 56x56 illustration box, drawn with pixel primitives only.
    cv.fill_rect(x, y, 56, 56, WHITE)
    cv.rect(x, y, 56, 56, INK, 2)
    if kind == 'ballot':
        cv.fill_rect(x + 12, y + 26, 32, 22, accent)
        cv.fill_rect(x + 12, y + 26, 32, 4, INK)
        cv.line(x + 20, y + 12, x + 28, y + 22, RED, 3)
        cv.line(x + 28, y + 22, x + 40, y + 6, RED, 3)
        cv.fill_rect(x + 22, y + 34, 12, 8, WHITE)
    elif kind == 'plane':
        cv.fill_rect(x + 6, y + 20, 44, 10, NAVY)
        cv.triangle(x + 44, y + 20, x + 52, y + 25, x + 44, y + 30, NAVY)
        cv.fill_rect(x + 18, y + 30, 16, 14, NAVY)
        cv.fill_rect(x + 24, y + 8, 6, 12, NAVY)
        cv.circle(x + 14, y + 25, 3, WHITE)
        cv.line(x + 6, y + 44, x + 50, y + 44, GREY, 2)
    elif kind == 'fire':
        cv.fill_rect(x + 8, y + 30, 40, 18, GREY)
        cv.fill_rect(x + 14, y + 36, 28, 12, INK)
        cv.triangle(x + 28, y + 6, x + 18, y + 32, x + 38, y + 32, ORANGE)
        cv.triangle(x + 28, y + 16, x + 22, y + 32, x + 34, y + 32, RED)
        cv.circle(x + 28, y + 28, 4, GOLD)
    elif kind == 'podium':
        cv.fill_rect(x + 8, y + 34, 12, 14, accent)
        cv.fill_rect(x + 22, y + 24, 12, 24, NAVY)
        cv.fill_rect(x + 36, y + 30, 12, 18, GREY)
        cv.circle(x + 28, y + 16, 6, GOLD)
        cv.fill_rect(x + 25, y + 10, 6, 3, GOLD)
    elif kind == 'chess':
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    cv.fill_rect(x + 8 + c * 10, y + 8 + r * 10, 10, 10, INK)
                else:
                    cv.fill_rect(x + 8 + c * 10, y + 8 + r * 10, 10, 10, WHITE)
        cv.rect(x + 8, y + 8, 40, 40, INK, 2)
        cv.circle(x + 28, y + 28, 9, RED)
        cv.circle(x + 28, y + 28, 4, WHITE)
    elif kind == 'flag':
        cv.vline(x + 12, y + 8, 40, INK, 3)
        cv.fill_rect(x + 15, y + 8, 30, 12, RED)
        cv.fill_rect(x + 15, y + 20, 30, 12, GOLD)
        cv.circle(x + 30, y + 14, 4, WHITE)
        cv.fill_rect(x + 8, y + 48, 40, 4, GREEN)

# ---------------------------------------------------------------- page
def build():
    cv = Canvas(W, H, PAPER)

    # Masthead
    title = "THE SUNDAY EDITION"
    tw = text_width(title, 6, 2)
    draw_text(cv, (W - tw) // 2, 22, title, 6, INK, 2)
    cv.hline(24, 76, 976, INK, 3)
    cv.hline(24, 82, 976, INK, 1)
    dateline = "SUNDAY, 6 DECEMBER 2026  -  SEVEN STORIES FROM AROUND THE WORLD"
    dw = text_width(dateline, 2, 2)
    draw_text(cv, (W - dw) // 2, 96, dateline, 2, NAVY, 2)
    cv.hline(24, 124, 976, INK, 2)

    # ---- Lead story box
    cv.fill_rect(24, 140, 976, 306, WHITE)
    cv.rect(24, 140, 976, 306, INK, 3)
    cv.fill_rect(24, 140, 976, 10, RED)
    draw_text(cv, 40, 162, "LEAD STORY", 2, RED, 2)
    draw_text(cv, 40, 188, "BITCOIN IN FREEFALL", 5, INK, 2)
    draw_text(cv, 40, 234, "BTC CRASHES TO ITS LOWEST SINCE JANUARY 2024", 2, NAVY, 2)
    cv.hline(40, 258, 580, INK, 2)
    body = ("BTC FELL TO $41,679 ON COINBASE, ITS LOWEST SINCE JANUARY 2024, "
            "BEFORE STEADYING NEAR $44,586, DOWN 13.2% IN 24 HOURS. ETH SLID "
            "11.6% TO ABOUT $1,370 AS ABOUT $3.9 BILLION IN LEVERAGED BETS "
            "WERE WIPED OUT.")
    draw_block(cv, 40, 270, body, 580, 2, INK, 1, 18)
    # stat boxes
    stats = [("BTC $44,586", "-13.2% IN 24H"), ("ETH $1,370", "-11.6% IN 24H"),
             ("WIPED OUT", "$3.9 BILLION")]
    for i, (a, b) in enumerate(stats):
        bx = 40 + i * 198
        cv.fill_rect(bx, 366, 182, 46, LIGHT)
        cv.rect(bx, 366, 182, 46, INK, 2)
        draw_text(cv, bx + 10, 374, a, 2, INK, 1)
        draw_text(cv, bx + 10, 392, b, 2, RED, 1)
    draw_text(cv, 40, 424, "SOURCE: COINGECKO / COINSTATS - 6 DECEMBER 2026",
              2, RED, 1)

    # ---- Chart (right side of lead)
    cx0, cy0, cw, chh = 640, 162, 344, 238
    cv.rect(cx0, cy0, cw, chh, INK, 2)
    draw_text(cv, cx0 + 14, cy0 + 10, "BTC PRICE, 3-6 DEC ($)", 2, INK, 1)
    px0, py0, pw, ph = cx0 + 52, cy0 + 44, 272, 120
    cv.rect(px0, py0, pw, ph, GREY, 1)
    for gy, lab in ((52000, "52K"), (47000, "47K"), (42000, "42K")):
        yy = py0 + int((52000 - gy) / 12000 * ph)
        cv.hline(px0, yy, pw, LIGHT, 1)
        draw_text(cv, px0 - 42, yy - 7, lab, 2, GREY, 1)
    vals = [52000, 49500, 47200, 41679, 44586]
    labels = ["3", "4", "5", "6", "6"]
    pts = []
    for i, v in enumerate(vals):
        xx = px0 + int(i * pw / 4)
        yy = py0 + int((52000 - v) / 12000 * ph)
        pts.append((xx, yy))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 3)
    for (xx, yy) in pts:
        cv.circle(xx, yy, 5, RED)
        cv.circle(xx, yy, 2, WHITE)
    for i, lab in enumerate(labels):
        xx = px0 + int(i * pw / 4)
        draw_text(cv, xx - 6, py0 + ph + 12, lab, 2, INK, 1)
    draw_text(cv, cx0 + 14, cy0 + 208, "LOW $41,679 - CLOSE $44,586", 2, RED, 1)

    # ---- Six story cards, 2 columns x 3 rows
    cards = [
        ("GAMBIA VOTES FOR A THIRD TERM",
         "PRESIDENTIAL ELECTION UNDER WAY. INCUMBENT ADAMA BARROW IS TIPPED "
         "TO WIN A THIRD TERM IN OFFICE.",
         "SOURCE: FRANCE 24 - 6 DECEMBER 2026", NAVY, 'ballot'),
        ("F-16 DOWN NEAR HORMUZ, PILOT RESCUED",
         "US F-16 DOWN NEAR THE STRAIT OF HORMUZ. PILOT RESCUED BY A US "
         "DRONE BOAT AND REPORTED WELL.",
         "SOURCE: THE WALL STREET JOURNAL - 6 DECEMBER 2026", TEAL, 'plane'),
        ("TUNNEL FIRE KILLS 26 IN FUJIAN",
         "A SEMI-TRAILER TRUCK CAUGHT FIRE IN THE JIKENG TUNNEL IN FUJIAN, "
         "KILLING 26 PEOPLE.",
         "SOURCE: SOUTH CHINA MORNING POST - 6 DECEMBER 2026", ORANGE, 'fire'),
        ("TRUMP TAPS WALTZ AS PRESS SECRETARY",
         "DONALD TRUMP PICKED UN AMBASSADOR MIKE WALTZ AS PRESS SECRETARY, "
         "STARTING 1 JANUARY 2027.",
         "SOURCE: THE DAILY JAGRAN - 6 DECEMBER 2026", RED, 'podium'),
        ("GUKESH DRAWS GAME 8 AT WORLD CHESS",
         "WORLD CHAMPION D. GUKESH DREW GAME 8 AGAINST JAVOKHIR SINDAROV AT "
         "THE WORLD CHESS CHAMPIONSHIP.",
         "SOURCE: THE DAILY JAGRAN - 6 DECEMBER 2026", PURPLE, 'chess'),
        ("SPAIN'S RIGHT WINS; SANCHEZ RESIGNS",
         "THE PEOPLE'S PARTY WON IN SPAIN AND TOOK A MAJORITY WITH VOX. PM "
         "SANCHEZ QUIT AS SOCIALIST LEADER.",
         "SOURCE: BBC - 6 DECEMBER 2026", GREEN, 'flag'),
    ]
    for idx, (ttl, bdy, src, accent, kind) in enumerate(cards):
        col = idx % 2
        row = idx // 2
        x = 24 + col * 500
        y = 462 + row * 182
        w, h = 476, 170
        cv.fill_rect(x, y, w, h, WHITE)
        cv.rect(x, y, w, h, INK, 2)
        cv.fill_rect(x, y, w, 10, accent)
        ty = draw_block(cv, x + 16, y + 20, ttl, w - 32, 3, INK, 2, 25)
        by = y + 74
        draw_block(cv, x + 16, by, bdy, 372, 2, INK, 1, 18)
        draw_icon(cv, x + 404, by, kind, accent)
        sy = y + 136
        draw_block(cv, x + 16, sy, src, w - 32, 2, accent, 1, 16)

    # Footer
    draw_text(cv, 24, 1004, "THE SUNDAY EDITION - ALL STORIES DATED 6 DECEMBER 2026",
              2, GREY, 1)
    return cv


def main():
    os.umask(0o022)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    write_png(cv, path)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
