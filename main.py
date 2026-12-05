#!/usr/bin/env python3
"""THE SUNDAY EDITION - Today's News in One Image.

One-page newspaper front page (1024x1024 PNG) summing up world news for
Sunday 6 December 2026. No network: every fact is embedded below, each
verified against named news sources on 6 December 2026.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)
INK = (17, 17, 17)
RED = (179, 32, 44)
GREY = (90, 86, 76)
RULE = (60, 58, 50)
CARD_BG = (255, 253, 247)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, leading, color=INK):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def draw_chart(d, box):
    """Bitcoin price plunge, 3-5 Dec 2026 (USD, Coinbase/BitKan data)."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(255, 255, 255), outline=RULE, width=2)
    pts = [("3 Dec", 59642), ("4 Dec", 52853), ("5 Dec", 41679), ("6 Dec", 44586)]
    lo, hi = 40000, 62000
    def px(i):
        return x0 + 28 + i * (x1 - x0 - 56) / (len(pts) - 1)
    def py(v):
        return y1 - 30 - (v - lo) / (hi - lo) * (y1 - y0 - 56)
    for gv in (40000, 50000):
        gy = py(gv)
        d.line([(x0 + 24, gy), (x1 - 8, gy)], fill=(215, 210, 198), width=1)
        d.text((x0 + 4, gy - 7), "$%dk" % (gv // 1000), font=font(SANS, 11), fill=GREY)
    coords = [(px(i), py(v)) for i, (_, v) in enumerate(pts)]
    d.line(coords, fill=RED, width=5, joint="curve")
    for (label, v), (cx, cy) in zip(pts, coords):
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED, outline=(255, 255, 255), width=2)
        d.text((cx, y1 - 24), label, font=font(SANS_B, 12), fill=INK, anchor="ma")
    d.text((coords[0][0] + 10, coords[0][1] - 26), "$59,642", font=font(SANS_B, 14), fill=INK)
    d.text((coords[2][0] + 10, coords[2][1] + 2), "$41,679", font=font(SANS_B, 14), fill=RED, anchor="la")
    d.text((coords[3][0] - 62, coords[3][1] - 26), "$44,586", font=font(SANS_B, 14), fill=INK)
    d.text((x0 + 8, y0 + 6), "BITCOIN PRICE, 3-6 DEC 2026 (USD)", font=font(SANS_B, 12), fill=GREY)


def icon_ballot(d, x, y, s, c):
    d.rectangle([x + s * 0.15, y + s * 0.35, x + s * 0.85, y + s * 0.9], fill=c)
    d.rectangle([x + s * 0.3, y + s * 0.2, x + s * 0.7, y + s * 0.38], outline=c, width=3)
    d.line([(x + s * 0.4, y + s * 0.6), (x + s * 0.5, y + s * 0.72), (x + s * 0.68, y + s * 0.45)],
           fill=(255, 255, 255), width=4)


def icon_jet(d, x, y, s, c):
    d.polygon([(x + s * 0.85, y + s * 0.45), (x + s * 0.15, y + s * 0.55),
               (x + s * 0.15, y + s * 0.65), (x + s * 0.85, y + s * 0.55)], fill=c)
    d.polygon([(x + s * 0.4, y + s * 0.5), (x + s * 0.55, y + s * 0.2),
               (x + s * 0.62, y + s * 0.5)], fill=c)
    d.polygon([(x + s * 0.4, y + s * 0.6), (x + s * 0.55, y + s * 0.9),
               (x + s * 0.62, y + s * 0.6)], fill=c)


def icon_flame(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y + s * 0.08), (x + s * 0.78, y + s * 0.45),
               (x + s * 0.88, y + s * 0.75), (x + s * 0.62, y + s * 0.92),
               (x + s * 0.35, y + s * 0.92), (x + s * 0.12, y + s * 0.72),
               (x + s * 0.28, y + s * 0.42)], fill=c)
    d.ellipse([x + s * 0.35, y + s * 0.55, x + s * 0.65, y + s * 0.85], fill=(255, 210, 60))


def icon_podium(d, x, y, s, c):
    d.rectangle([x + s * 0.2, y + s * 0.25, x + s * 0.8, y + s * 0.38], fill=c)
    d.rectangle([x + s * 0.28, y + s * 0.38, x + s * 0.72, y + s * 0.9], fill=c)
    d.rectangle([x + s * 0.42, y + s * 0.08, x + s * 0.48, y + s * 0.25], fill=c)
    d.polygon([(x + s * 0.48, y + s * 0.08), (x + s * 0.48, y + s * 0.22),
               (x + s * 0.72, y + s * 0.15)], fill=RED)


def icon_chess(d, x, y, s, c):
    for r in range(4):
        for col in range(4):
            if (r + col) % 2 == 0:
                d.rectangle([x + col * s / 4, y + r * s / 4,
                             x + (col + 1) * s / 4, y + (r + 1) * s / 4], fill=c)
    d.rectangle([x, y, x + s, y + s], outline=c, width=3)
    d.text((x + s * 0.32, y + s * 0.22), "K", font=font(SERIF_B, int(s * 0.55)), fill=RED)


def icon_parliament(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y + s * 0.05), (x + s * 0.95, y + s * 0.4),
               (x + s * 0.05, y + s * 0.4)], fill=c)
    for i in range(4):
        cx = x + s * (0.2 + i * 0.2)
        d.rectangle([cx - s * 0.05, y + s * 0.45, cx + s * 0.05, y + s * 0.85], fill=c)
    d.rectangle([x + s * 0.08, y + s * 0.85, x + s * 0.92, y + s * 0.95], fill=c)


ICONS = {
    "ballot": icon_ballot, "jet": icon_jet, "flame": icon_flame,
    "podium": icon_podium, "chess": icon_chess, "parliament": icon_parliament,
}

STORIES = [
    ("GAMBIA VOTES FOR A THIRD TERM",
     "Gambians vote in a presidential election in which incumbent Adama "
     "Barrow is favoured to win a third five-year term.",
     "FRANCE 24", "ballot", (31, 119, 180)),
    ("F-16 DOWN NEAR HORMUZ, PILOT RESCUED",
     "A US F-16 went down near the Strait of Hormuz. A US drone boat "
     "rescued the pilot, who is reported in good condition.",
     "THE WALL STREET JOURNAL", "jet", (90, 90, 96)),
    ("TUNNEL FIRE KILLS 26 IN FUJIAN",
     "A fire on a semi-trailer truck in the Jikeng tunnel in Fujian "
     "province, eastern China, killed 26 people trapped inside, "
     "state media reported.",
     "SOUTH CHINA MORNING POST", "flame", (200, 90, 20)),
    ("TRUMP TAPS WALTZ AS PRESS SECRETARY",
     "President Donald Trump picked UN Ambassador Mike Waltz as the "
     "next White House press secretary, starting 1 January 2027.",
     "THE DAILY JAGRAN", "podium", (140, 40, 60)),
    ("GUKESH DRAWS GAME 8 AT WORLD CHESS",
     "World champion D. Gukesh drew the eighth game against "
     "Uzbekistan's Javokhir Sindarov at the World Chess Championship.",
     "THE DAILY JAGRAN", "chess", (40, 60, 90)),
    ("SPAIN'S RIGHT WINS; SANCHEZ RESIGNS",
     "Spain's conservative People's Party came first and reached a "
     "majority with Vox. PM Sanchez resigned as Socialist leader "
     "after the defeat.",
     "BBC", "parliament", (150, 30, 30)),
]


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36

    # ---- Masthead ----
    d.text((W // 2, 18), "THE SUNDAY EDITION", font=font(SERIF_B, 62),
           fill=INK, anchor="ma")
    d.line([(mx, 100), (W - mx, 100)], fill=RULE, width=3)
    d.line([(mx, 106), (W - mx, 106)], fill=RULE, width=1)
    d.text((mx, 114), "SUNDAY, 6 DECEMBER 2026", font=font(SANS_B, 17), fill=INK)
    d.text((W - mx, 114), "WORLD NEWS IN ONE PAGE", font=font(SANS_B, 17),
           fill=INK, anchor="ra")
    d.line([(mx, 142), (W - mx, 142)], fill=RULE, width=2)

    # ---- Lead story ----
    ly = 156
    d.text((mx, ly), "LEAD STORY  |  MARKETS", font=font(SANS_B, 16), fill=RED)
    d.text((mx, ly + 26), "BITCOIN IN", font=font(SERIF_B, 56), fill=INK)
    d.text((mx, ly + 88), "FREEFALL", font=font(SERIF_B, 56), fill=RED)
    body = ("Bitcoin crashed to $41,679 on Coinbase - its lowest "
            "since January 2024 - then steadied near $44,586, down 13.2% "
            "in a day. Ethereum slid 11.6% to roughly $1,370 as "
            "$3.9 billion in leveraged bets were wiped out.")
    y = para(d, (mx, ly + 158), body, font(SERIF, 19), 540, 26)
    d.text((mx, y + 8), "SOURCE: COINGECKO / COINSTATS  |  6 DECEMBER 2026",
           font=font(SANS_B, 13), fill=GREY)
    draw_chart(d, (600, ly + 26, W - mx, ly + 258))

    # ---- Section divider ----
    dy = 466
    d.line([(mx, dy), (W - mx, dy)], fill=RULE, width=2)
    d.text((mx, dy + 8), "ALSO TODAY", font=font(SANS_B, 16), fill=RED)

    # ---- Small stories grid: 2 columns x 3 rows ----
    gx, gy = mx, 500
    cw = (W - 2 * mx - 16) // 2
    ch = 144
    for i, (head, text, source, icon, color) in enumerate(STORIES):
        cx = gx + (i % 2) * (cw + 16)
        cy = gy + (i // 2) * (ch + 12)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD_BG, outline=RULE, width=1)
        ix, iy, isize = cx + 12, cy + 14, 64
        d.rectangle([ix - 4, iy - 4, ix + isize + 4, iy + isize + 4],
                    fill=(238, 232, 216), outline=RULE, width=1)
        ICONS[icon](d, ix, iy, isize, color)
        tx = cx + 96
        tw = cw - 96 - 14
        yy = para(d, (tx, cy + 12), head, font(SERIF_B, 19), tw, 24)
        yy = para(d, (tx, yy + 2), text, font(SERIF, 14), tw, 19)
        d.text((tx, cy + ch - 22), "SOURCE: %s  |  6 DECEMBER 2026" % source,
               font=font(SANS_B, 10), fill=GREY)

    # ---- Footer ----
    fy = 972
    d.line([(mx, fy), (W - mx, fy)], fill=RULE, width=2)
    d.text((W // 2, fy + 10),
           "All stories verified from the named sources  |  Sunday, 6 December 2026",
           font=font(SANS, 14), fill=GREY, anchor="ma")

    out = os.path.join(out_dir, "entry.png")
    img.save(out, "PNG")
    os.chmod(out, 0o644)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
