#!/usr/bin/env python3
"""Draw the WORLD NEWS front page for Saturday 28 November 2026.

A dense one-page newspaper front page, 1024x1024 PNG, drawn with Pillow.
Every story on the page happened, or was first reported, on Sat 28 Nov 2026
in some time zone; borderline items first reported 11:00-19:30 UTC on Fri 27
Nov are included because 28 Nov had already begun in New Zealand/Tonga
(UTC+13/+14). See README.md for the story list and first-report times.

Run:  python3 draw.py            -> writes entry.png next to this file
"""

import hashlib
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"
W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
NAVY = (15, 30, 66)
NAVY_SOFT = (28, 48, 92)
GOLD = (214, 172, 60)
RED = (178, 28, 32)
RED_DARK = (146, 20, 24)
INK = (18, 18, 18)
GREY = (96, 96, 96)
GREY_SOFT = (150, 150, 150)
RULE = (15, 30, 66)
CREAM = (246, 239, 221)
MAP_BG = (220, 236, 241)
LAND = (168, 191, 143)
SEA_DARK = (13, 27, 54)
SEA = (20, 56, 94)
GREEN_UP = (38, 148, 84)
RED_DOWN = (214, 64, 52)
WHITE = (255, 255, 255)
LABEL_GREY = (172, 184, 204)

# ------------------------------------------------------------------ fonts ---
DJ = "/usr/share/fonts/truetype/dejavu"
LIB = "/usr/share/fonts/truetype/liberation"


def font(path, size):
    return ImageFont.truetype(path, size)


SERIF_B = lambda s: font(f"{DJ}/DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font(f"{DJ}/DejaVuSans.ttf", s)
SANS_B = lambda s: font(f"{DJ}/DejaVuSans-Bold.ttf", s)
ITALIC = lambda s: font(f"{LIB}/LiberationSans-Italic.ttf", s)


# --------------------------------------------------------------- text utils ---
def wrap(text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(d, x, y, lines, fnt, fill, leading):
    """Draw lines top-left anchored; return the y just below the last line."""
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(d, x, y, w, color=RULE, width=2):
    d.line([(x, y), (x + w, y)], fill=color, width=width)


# ------------------------------------------------------------------- content --
KICKER = ("SUMMING UP SATURDAY 28 NOVEMBER 2026 — HORMUZ FLASHPOINT, "
          "EU SUMMIT FAILS, WALL ST RALLIES")
SOURCES_LINE = "Sources: Reuters  •  AP  •  Xinhua  •  BBC  •  Interfax  •  dpa"

LEAD_HEADLINE = ("Hormuz flashpoint: tanker 'hits mine', "
                 "US disables ship, strait stays shut")
LEAD_BODY = ("Iran's Guards say a tanker exploded after hitting a mine north "
             "of Oman's Ghanam Island; no ship named, no independent "
             "confirmation. The US said its aircraft disabled the "
             "Palau-flagged Pacific Archer in the Gulf of Oman. A supreme "
             "leader adviser vowed Hormuz stays shut.")
LEAD_SOURCES = "Reuters; AP; IRNA"

NUMBERS = [
    ("NIKKEI 225", "58,711.11", "+2.11%", True),
    ("KOSPI", "4,915.68", "+4.34%", True),
    ("S&P 500", "7,297.49", "+1.60%", True),
    ("BRENT", "$95.44", "-1.2%", False),
    ("GOLD / OZ", "$3,668.50", "+2.91%", True),
    ("WTI", "$83.08", "-0.72%", False),
    ("DOW", "50,774.94", "+1.18%", True),
    ("NASDAQ", "24,129.50", "+2.31%", True),
]
NUMBERS_BASIS = ("Asia: Fri 27 Nov closes; US: Fri 27 Nov closes; "
                 "oil/gold: Fri 27 Nov settles.")

TIMELINE = [
    ("00:16", "Germany passes €610bn budget"),
    ("01:35", "Karachi miracle rescue"),
    ("01:57", "Mokhber: Hormuz stays shut"),
    ("02:15", "US disables Pacific Archer"),
    ("03:30", "Davis Cup: Italy into final"),
    ("07:44", "EU summit ends in failure"),
]

# (headline, body, sources) — bodies kept near 100 chars so each fits 2 lines.
COLUMNS = [
    ("MIDDLE EAST & GULF", [
        ("Iran 'retrieves' two tankers",
         "Navy chief says commandos retook two tankers the US 'stole' "
         "while crews slept. No names or proof.",
         "Anadolu; TASS"),
        ("Turkey ratifies Mecca pact",
         "Erdogan formally approves the Mecca defence pact with Pakistan "
         "and Saudi Arabia.",
         "Reuters; AP"),
    ]),
    ("ASIA & OCEANIA", [
        ("Karachi miracle rescue",
         "Marble worker Muhammad Adil, 28, pulled alive after 54 hours "
         "under a collapsed building.",
         "Dawn; Abb Takk"),
        ("India: Lok Sabha to grow 50%",
         "Cabinet clears a bill to raise the lower house from 543 to 850 "
         "seats.",
         "Reuters; Hindu BusinessLine"),
        ("Rohit Sharma back as MI captain",
         "Mumbai Indians name Rohit Sharma captain for IPL 2027 after "
         "trading Hardik Pandya.",
         "Reuters; Cricinfo"),
    ]),
    ("UKRAINE & EUROPE", [
        ("EU summit ends in failure",
         "Leaders leave with no deal on the €1.78tn budget or the €45bn "
         "Ukraine loan; next try 17–18 Dec.",
         "Xinhua; Euronews"),
        ("Germany passes €610bn budget",
         "Bundestag approves a record €556bn 2027 budget, 317–260, with "
         "defence up and borrowing near €210bn.",
         "Reuters; dpa"),
        ("Poland arrests six over graffiti",
         "Six held over 'Glory to UPA' slogans at Warsaw monuments; "
         "police say they may have acted for Russia.",
         "The Insider; RMF24"),
        ("Russia extends jet-fuel export ban",
         "Moscow bans jet-fuel exports to 31 Mar 2027 as Ukrainian "
         "strikes strain domestic supplies.",
         "Interfax; Xinhua"),
        ("Spain votes tomorrow",
         "Sánchez insists he can defy the polls as campaigns end; today "
         "is the day of reflection before the vote.",
         "Reuters; SER"),
    ]),
    ("AMERICAS & AFRICA", [
        ("Brazil markets rally on Trabuco",
         "Real jumps as much as 4.7% and Bovespa climbs after Lula taps "
         "Trabuco as finance minister.",
         "Reuters; LatinFinance"),
        ("Wall St's best week in a year",
         "S&P 500 +1.6% to 7,297.49 in a short Black Friday session; "
         "best week since Apr 2025.",
         "AP; NYPost"),
        ("Niger: 13 soldiers killed",
         "Militants hit a National Guard post at Sanam, killing 13 and "
         "wounding 20; Islamic State claimed the attack.",
         "Reuters; AP"),
        ("Uganda pulls out of Lubero",
         "UPDF says it will leave Lubero town in east DR Congo within "
         "two weeks.",
         "BBC; Al Jazeera"),
        ("Mackenzie guilty of 123 deaths",
         "Kenyan cult leader convicted of manslaughter for 123 Shakahola "
         "followers; already serving 200 years.",
         "Reuters; BBC"),
    ]),
]

ALSO_TODAY = [
    ("Davis Cup: Italy beat Czechia 2–1",
     "Musetti wins singles then the deciding doubles; Italy reach a "
     "fourth final.",
     "ATP; Tennis Majors"),
    ("Chess: Gukesh–Sindarov resume",
     "Game 4 in Geneva today, 15:00 CET, level 1.5–1.5 after three draws.",
     "Chess.com; FIDE"),
    ("OPEC+ meets on 2027 output",
     "Ministers gather this weekend to set next year's output; Brent "
     "settled at $95.44.",
     "Reuters; WSJ"),
    ("Spain: day of reflection",
     "No rallies or ads today; 38.7m voters choose 350 MPs tomorrow in "
     "the snap election.",
     "Reuters; SER"),
]

DATE_BOX_BODY = ("Every story above happened, or was first reported, on Sat "
                 "28 Nov 2026 in some time zone. Names, numbers and dates "
                 "are as reported by the sources named. Nothing here is "
                 "invented.")

# Stylised continents, local coords inside the map box (620 x 92).
CONTINENTS = [
    # North America
    [(30, 16), (75, 6), (125, 8), (150, 20), (138, 36), (108, 40),
     (95, 54), (68, 50), (44, 38), (28, 26)],
    # Greenland
    [(168, 6), (186, 4), (192, 12), (178, 16), (166, 12)],
    # South America
    [(148, 54), (172, 50), (192, 60), (184, 86), (164, 90), (150, 70)],
    # United Kingdom
    [(292, 20), (300, 18), (302, 26), (294, 28)],
    # Europe
    [(298, 16), (328, 8), (358, 14), (352, 30), (328, 36), (304, 30)],
    # Africa
    [(298, 40), (338, 38), (362, 48), (352, 74), (328, 86), (304, 68),
     (294, 52)],
    # Asia
    [(362, 10), (428, 4), (500, 8), (560, 16), (578, 28), (540, 40),
     (480, 38), (428, 36), (388, 28), (366, 20)],
    # Indonesia
    [(498, 54), (516, 52), (522, 60), (506, 64)],
    [(528, 58), (542, 56), (546, 62), (532, 66)],
    # Japan
    [(556, 26), (564, 24), (566, 32), (558, 34)],
    # Australia
    [(518, 70), (568, 68), (584, 80), (558, 90), (524, 86)],
]

# (label, x, y, anchor, dx, dy) — x, y are the pin; dx, dy offset the label.
PINS = [
    ("NEW YORK", 206, 20, "ma", 0, 8),
    ("BRASÍLIA", 251, 62, "la", 7, -4),
    ("MADRID", 328, 20, "ra", -7, -4),
    ("BRUSSELS", 341, 12, "ra", -7, -14),
    ("BERLIN", 357, 11, "ma", 0, -16),
    ("WARSAW", 370, 11, "la", 7, -4),
    ("NIAMEY", 338, 40, "ma", 0, 8),
    ("GHANAM", 431, 30, "ra", -7, 8),
    ("KARACHI", 449, 32, "ma", 0, -13),
    ("NEW DELHI", 467, 29, "la", 7, 6),
]


# ------------------------------------------------------------------ sections --
def draw_masthead(d):
    d.rectangle([0, 0, W, 98], fill=NAVY)
    micro = "THE WORLD IN ONE DAY  •  A FRONT PAGE OF SATURDAY'S NEWS"
    f = SANS_B(11)
    d.text((W / 2, 10), micro, font=f, fill=WHITE, anchor="ma")
    d.text((16, 24), "WORLD NEWS", font=SERIF_B(62), fill=WHITE)
    d.text((1008, 28), "SATURDAY", font=SANS_B(26), fill=WHITE, anchor="ra")
    d.text((1008, 60), "28 NOVEMBER 2026", font=SANS_B(20), fill=GOLD,
           anchor="ra")


def draw_kicker(d):
    d.text((16, 106), KICKER, font=SANS_B(15), fill=RED)
    d.text((16, 127), SOURCES_LINE, font=SANS(11), fill=GREY)


def draw_illustration(d, x, y, w, h):
    """Night strait scene: stars, moon, tanker, spiked mine, flash."""
    d.rectangle([x, y, x + w, y + h], fill=SEA_DARK)
    # stars (fixed seed -> identical every run)
    rng = random.Random(20261128)
    for _ in range(30):
        sx = x + rng.randint(6, w - 8)
        sy = y + rng.randint(6, 82)
        r = rng.choice([1, 1, 2])
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(235, 235, 220))
    # moon + faint halo
    d.ellipse([x + w - 46, y + 14, x + w - 14, y + 46], fill=(38, 56, 96))
    d.ellipse([x + w - 40, y + 20, x + w - 20, y + 40], fill=(232, 224, 192))
    # sea
    d.rectangle([x, y + 94, x + w, y + h], fill=SEA)
    for wy in (y + 108, y + 118, y + 128):
        d.line([(x + 8, wy), (x + w - 8, wy)], fill=(44, 96, 140), width=1)
    # tanker silhouette
    hull = [(x + 10, y + 112), (x + 132, y + 112), (x + 120, y + 128),
            (x + 22, y + 128)]
    d.polygon(hull, fill=(5, 8, 14))
    d.rectangle([x + 80, y + 96, x + 114, y + 112], fill=(5, 8, 14))
    d.rectangle([x + 116, y + 92, x + 125, y + 112], fill=(5, 8, 14))
    d.rectangle([x + 116, y + 92, x + 125, y + 97], fill=(150, 52, 48))
    # explosion flash above the mine
    cx, cy = x + 146, y + 88
    flash = []
    for i in range(16):
        ang = 3.14159 * i / 8
        rad = 26 if i % 2 == 0 else 10
        flash.append((cx + rad * math.cos(ang),
                      cy + rad * math.sin(ang)))
    d.polygon(flash, fill=(245, 197, 66))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(232, 134, 46))
    # spiked naval mine
    mx, my = x + 160, y + 116
    for k in range(8):
        ang = 3.14159 * k / 4
        d.line([(mx + 8 * math.cos(ang),
                 my + 8 * math.sin(ang)),
                (mx + 15 * math.cos(ang),
                 my + 15 * math.sin(ang))],
               fill=(8, 12, 22), width=2)
    d.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=(8, 12, 22))
    d.ellipse([mx - 3, my - 4, mx + 1, my + 0], fill=(120, 130, 145))
    # red banner
    d.rectangle([x, y + h - 22, x + w, y + h], fill=RED)
    d.text((x + w / 2, y + h - 19), "HORMUZ FLASHPOINT", font=SANS_B(13),
           fill=WHITE, anchor="ma")


def draw_numbers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.text((x + 12, y + 8), "THE DAY IN NUMBERS", font=SANS_B(13), fill=GOLD)
    col_w = (w - 24) / 2
    f_lab, f_val, f_dlt = SANS_B(8), SANS_B(12), SANS_B(8)
    row_y = [y + 26, y + 50, y + 74, y + 98]
    for i, (label, value, delta, up) in enumerate(NUMBERS):
        cx = x + 12 + (i % 2) * col_w
        cy = row_y[i // 2]
        d.text((cx, cy), label, font=f_lab, fill=LABEL_GREY)
        d.text((cx, cy + 9), value, font=f_val, fill=WHITE)
        vw = f_val.getlength(value)
        d.text((cx + vw + 5, cy + 11), delta, font=f_dlt,
               fill=GREEN_UP if up else RED_DOWN)
    basis = wrap(NUMBERS_BASIS, SANS(9), w - 24)
    block(d, x + 12, y + 122, basis, SANS(9), LABEL_GREY, 11)


def draw_lead(d):
    draw_illustration(d, 16, 150, 208, 148)
    hx, hw = 236, 500
    head = wrap(LEAD_HEADLINE, SERIF_B(21), hw)
    y = block(d, hx, 150, head, SERIF_B(21), INK, 26)
    body = wrap(LEAD_BODY, SANS(12), hw)
    y = block(d, hx, y + 4, body, SANS(12), INK, 15)
    sy = 282
    f_src, f_bold = ITALIC(11), SANS_B(11)
    d.text((hx, sy), LEAD_SOURCES + "  •  Mine claim: ", font=f_src,
           fill=GREY)
    off = f_src.getlength(LEAD_SOURCES + "  •  Mine claim: ")
    d.text((hx + off, sy), "NOT CONFIRMED", font=f_bold, fill=RED)
    draw_numbers(d, 748, 150, 260, 148)


def draw_timeline(d):
    d.rectangle([16, 306, 1008, 360], fill=CREAM)
    d.text((16, 310), "HOW THE DAY UNFOLDED — WITA (UTC+8)",
           font=SANS_B(12), fill=RED)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = 16 + (i % 3) * 336
        cy = 330 + (i // 3) * 16
        d.text((cx, cy), t, font=SANS_B(11), fill=RED)
        tw = SANS_B(11).getlength(t)
        d.text((cx + tw + 6, cy), txt, font=SANS(11), fill=INK)


def draw_columns(d):
    xs = [16, 354, 692]
    col_w = 314
    # column 1 holds two sections; the others one each
    plan = [(0, [0, 1]), (1, [2]), (2, [3])]
    for col_i, sections in plan:
        x = xs[col_i]
        y = 368
        for sec_i in sections:
            title, items = COLUMNS[sec_i]
            d.text((x, y), title, font=SANS_B(13), fill=RED)
            rule(d, x, y + 18, col_w)
            y += 26
            for headline, body, sources in items:
                head = wrap(headline, SERIF_B(15), col_w)
                y = block(d, x, y, head, SERIF_B(15), INK, 18)
                blines = wrap(body, SANS(11.5), col_w)
                y = block(d, x, y + 1, blines, SANS(11.5), INK, 14)
                d.text((x, y + 1), sources, font=ITALIC(10.5), fill=GREY)
                y += 14 + 10


def draw_also_today(d):
    y0 = 784
    d.text((16, y0), "ALSO TODAY", font=SANS_B(13), fill=RED)
    rule(d, 16, y0 + 18, 992)
    col_w, gap = 233, 20
    for i, (headline, body, sources) in enumerate(ALSO_TODAY):
        x = 16 + i * (col_w + gap)
        y = y0 + 26
        head = wrap(headline, SERIF_B(13.5), col_w)
        y = block(d, x, y, head, SERIF_B(13.5), INK, 16)
        blines = wrap(body, SANS(11), col_w)
        y = block(d, x, y + 1, blines, SANS(11), INK, 13.5)
        d.text((x, y + 1), sources, font=ITALIC(10), fill=GREY)


def draw_map(d):
    mx, my, mw, mh = 16, 892, 636, 120
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG)
    d.text((mx + 10, my + 6), "WHERE IT HAPPENED", font=SANS_B(11.5),
           fill=NAVY)
    ox, oy = mx + 8, my + 22
    for poly in CONTINENTS:
        pts = [(ox + px, oy + py) for px, py in poly]
        d.polygon(pts, fill=LAND)
    f_pin = SANS_B(10)
    for label, px, py, anchor, dx, dy in PINS:
        x, y = ox + px, oy + py
        d.ellipse([x - 3.5, y - 3.5, x + 3.5, y + 3.5], fill=RED,
                  outline=WHITE, width=1)
        d.text((x + dx, y + dy), label, font=f_pin, fill=NAVY,
               anchor=anchor)


def draw_date_box(d):
    x, y, w, h = 668, 892, 340, 120
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=NAVY, width=2)
    d.text((x + 12, y + 8), "DATE-CHECKED  •  28 NOV 2026",
           font=SANS_B(13), fill=RED)
    lines = wrap(DATE_BOX_BODY, SANS(11.5), w - 24)
    block(d, x + 12, y + 30, lines, SANS(11.5), INK, 14)
    d.text((x + 12, y + h - 26), "WORLD NEWS — 28 NOVEMBER 2026",
           font=SANS_B(11), fill=NAVY)
    d.text((x + 12, y + h - 13), "news-image-20261128", font=SANS(10),
           fill=GREY)


def build():
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_kicker(d)
    draw_lead(d)
    draw_timeline(d)
    draw_columns(d)
    draw_also_today(d)
    draw_map(d)
    draw_date_box(d)
    return img


def main():
    img = build()
    img.save(OUT, format="PNG")
    data = OUT.read_bytes()
    print(f"wrote {OUT}  {len(data)} bytes  "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
