#!/usr/bin/env python3
"""news-image-20261128 acct1 — PIL builder (flat-vector, 9-hero formula).

Draws one 1024x1024 broadsheet PNG summing up Saturday 28 November 2026.
Python 3 + Pillow only, no network, fully deterministic.
Run: python3 build.py  -> writes entry.png next to this file.
The grader entrypoint is main.py (stdlib only); it copies entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 24  # page margin
CW = W - 2 * M  # content width 976

# ---------- palette ----------
PAPER   = (247, 241, 227)
PAPER_D = (238, 231, 210)
INK     = (24, 24, 30)
NAVY    = (18, 38, 66)
NAVY_L  = (32, 62, 96)
RED     = (178, 34, 28)
RED_D   = (140, 24, 20)
GOLD    = (201, 162, 39)
GREEN   = (31, 110, 64)
BLUE    = (31, 84, 150)
PURPLE  = (110, 62, 140)
ORANGE  = (196, 94, 12)
TEAL    = (0, 128, 128)
GREY    = (110, 108, 100)
LINE    = (120, 110, 88)
CARD    = (255, 253, 246)
SEA     = (58, 110, 150)
SKY     = (250, 214, 150)
CREAM   = (255, 248, 232)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF    = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B  = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS     = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B   = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_fc = {}


def font(path, size):
    key = (path, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(path, size)
    return _fc[key]


def tw(d, text, fnt):
    return d.textlength(text, font=fnt)


def fit(d, text, path, size, max_w, min_size=6):
    s = size
    while s > min_size and tw(d, text, font(path, s)) > max_w:
        s -= 1
    return font(path, s)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if tw(d, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def center(d, y, text, fnt, x0, x1, fill=INK):
    w_ = tw(d, text, fnt)
    d.text(((x0 + x1 - w_) / 2, y), text, font=fnt, fill=fill)


def hline(d, y, x0, x1, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def num_badge(d, cx, cy, n, r=11, fill=RED, txt_fill=(255, 255, 255)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=(255, 255, 255), width=1)
    s = str(n)
    f = font(SANS_B, 13 if len(s) == 1 else 11)
    w_ = tw(d, s, f)
    d.text((cx - w_ / 2, cy - 7 if len(s) == 1 else cy - 6), s, font=f, fill=txt_fill)


REGION_COLOR = {
    "Asia": RED,
    "Europe": BLUE,
    "N. America": GREEN,
    "S. America": ORANGE,
    "Middle East": PURPLE,
    "Oceania": GOLD,
    "Africa": TEAL,
}

# ---------- stories ----------
# heroes 1-9: (num, headline, deck, region, status, source, top?)
HEROES = [
    (1, "TAIWAN VOTES TO BRING BACK NUCLEAR POWER",
     "KMT wins 11 of 22 local races; referendum passes 7.43M to 4.56M, ending the nuclear-free policy.",
     "Asia", "CONFIRMED", "CEC / Focus Taiwan", True),
    (2, "COURT LETS FALKLANDS OIL DRILLING GO AHEAD",
     "ITLOS rejects Argentina's halt bid 18-3; the Sea Lion field holds 1.7 billion barrels.",
     "S. America", "CONFIRMED", "UN News", False),
    (3, "COALITION SWEEPS VICTORIA, ENDING 12 YEARS OF LABOR",
     "Jess Wilson, 36, to become first woman premier elected in Victoria; ABC projects 48 of 88 seats.",
     "Oceania", "CONFIRMED", "ABC", False),
    (4, "M5.0 QUAKE SHAKES LOS ANGELES",
     "Strongest in the LA area since 2014; M4.5 aftershock follows, no major damage reported.",
     "N. America", "CONFIRMED", "AP / USGS", False),
    (5, "BLAST BESIDE SCHOOL KILLS 7 STUDENTS IN KUNAR",
     "Explosion at a mining depot in Asadabad injures up to 99; officials cite negligence.",
     "Asia", "CONFIRMED", "Reuters", False),
    (6, "AIRSTRIKE HITS WEDDING, KILLING 21 IN MYANMAR",
     "At least 21 dead, including 5 children, in Moe Bye, Shan state; more than 40 injured.",
     "Asia", "REPORTED", "AFP", False),
    (7, "SAUDI INTERCEPTS HOUTHI MISSILES AIMED AT RIYADH",
     "Cruise missile toward Riyadh and ballistic missile toward Jazan shot down; coalition strikes back.",
     "Middle East", "CONFIRMED", "Reuters", False),
    (8, "NETANYAHU OFFERS RIVAL FIRST TURN AS PM",
     "In a unity bid, Netanyahu would let Eisenkot serve first; Eisenkot has until 6 Dec to form a government.",
     "Middle East", "REPORTED", "Reuters", False),
    (9, "FRANCE MARCHES DRAW 44,500 AS TURNOUT FALLS",
     "Protests over violence against women and living costs; 70,000 security forces deployed.",
     "Europe", "CONFIRMED", "Reuters", False),
]

# also-on 10-35: (num, one-line text)
ALSO = [
    (10, "Macy's 100th Thanksgiving parade steps off a day late"),
    (11, "Blue Jays sign reliever Morejon for record $115M"),
    (12, "Ex-diplomats demand Argentina apologise to Brazil"),
    (13, "El Nino floods swamp Piura; 34 dead in Ecuador"),
    (14, "UK benefits dept confirms cyber attack"),
    (15, "EU delays plug-in hybrid emissions rating to 2030"),
    (16, "Spain reach Davis Cup final, beating Britain 2-0"),
    (17, "Brentford thrash Man Utd 4-0 at Old Trafford"),
    (18, "Leeds beat Coventry 3-0, climb to sixth"),
    (19, "Ipswich draw 2-2 with Aston Villa"),
    (20, "Wales finish ninth, beating Japan 40-10"),
    (21, "New Zealand beat England 26-8"),
    (22, "Russell takes Qatar GP pole ahead of Antonelli"),
    (23, "Neo-Nazi march held in Stockholm"),
    (24, "Spain enters day of reflection before snap election"),
    (25, "Eight nations urge Palestinian Authority elections by 2027"),
    (26, "Athletic Bilbao and LaLiga condemn racist abuse of Williams brothers"),
    (27, "Lagos senator Idiat Adebule dies at 56"),
    (28, "Uganda launches Africa's first mRNA Ebola vaccine trial"),
    (29, "MSF says two staff killed in Gaza clinic strike"),
    (30, "Yemen hunger warning as forces hit Houthi positions"),
    (31, "Russia and Ukraine trade heavy drone and energy strikes"),
    (32, "New Zealand take control of second Test vs India"),
    (33, "Iran urges Iraq to reject US interference"),
    (34, "Zelensky calls Trump's 'friend' remark on Putin 'strange'"),
    (35, "School airstrike in Myanmar reported, killing at least 30"),
]

NUMBERS = [
    ("35", "STORIES"),
    ("7", "REGIONS"),
    ("1.7B", "BARRELS"),
    ("5.0", "QUAKE"),
    ("44,500", "MARCHERS"),
    ("7.43M", "YES VOTES"),
]

DATE_CHECK = ("DATE CHECK — Left out: Germany's 2027 budget (voted 27 Nov), "
              "Kenya Mackenzie verdict (27 Nov), Argentina central-bank ban (26 Nov). "
              "Every story here happened or was first reported on 28 Nov 2026.")

FOOTER = ("Every story happened or was first reported on Saturday 28 November 2026.  "
          "Sources: Reuters, AP, BBC, Al Jazeera, AFP, UN News, ABC, Focus Taiwan, ATP Tour.")


# ---------- flat-vector illustrations (drawn on own layer, clipped) ----------

def _layer(w, h, bg=None):
    img = Image.new("RGB", (max(1, w), max(1, h)), bg if bg else (0, 0, 0))
    return img, ImageDraw.Draw(img)


def _paste(base, layer_img, x, y):
    base.paste(layer_img, (x, y))


def ill_taiwan(d, x0, y0, x1, y1):
    # ballot box + ballot with check + atom (nuclear)
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w * 0.38, y0 + h * 0.55
    # atom behind
    d.ellipse([x0 + w * 0.62, y0 + h * 0.12, x0 + w * 0.92, y0 + h * 0.55],
              outline=GOLD, width=3)
    d.ellipse([x0 + w * 0.70, y0 + h * 0.28, x0 + w * 0.84, y0 + h * 0.42],
              fill=GOLD)
    # ballot box
    bx0, by0, bx1, by1 = cx - 34, cy - 8, cx + 34, cy + 34
    d.rectangle([bx0, by0, bx1, by1], fill=NAVY, outline=INK, width=2)
    d.rectangle([bx0 - 6, by0 - 8, bx1 + 6, by0 + 2], fill=RED)
    # ballot paper with check
    d.rectangle([cx - 12, cy - 34, cx + 12, cy - 8], fill=(255, 255, 255),
                outline=INK, width=2)
    d.line([(cx - 8, cy - 20), (cx - 2, cy - 13), (cx + 9, cy - 30)],
           fill=GREEN, width=4)
    # base line
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_itlos(d, x0, y0, x1, y1):
    # courthouse + scales + oil drop + sea waves
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.42
    # columns
    d.rectangle([cx - 40, y0 + h * 0.30, cx + 40, y0 + h * 0.38], fill=NAVY)
    for dx in (-30, -10, 10, 30):
        d.rectangle([cx + dx - 4, y0 + h * 0.38, cx + dx + 4, y0 + h * 0.68],
                    fill=NAVY_L)
    d.rectangle([cx - 46, y0 + h * 0.68, cx + 46, y0 + h * 0.74], fill=NAVY)
    # roof triangle
    d.polygon([(cx - 48, y0 + h * 0.30), (cx + 48, y0 + h * 0.30),
               (cx, y0 + h * 0.10)], fill=RED_D)
    # oil drop
    ox, oy = x0 + w * 0.80, y0 + h * 0.30
    d.polygon([(ox, oy - 16), (ox + 12, oy + 6), (ox - 12, oy + 6)], fill=INK)
    d.ellipse([ox - 12, oy - 2, ox + 12, oy + 18], fill=INK)
    d.ellipse([ox - 5, oy + 2, ox - 1, oy + 8], fill=(255, 255, 255))
    # sea waves
    for i, yy in enumerate((y1 - 16, y1 - 8)):
        for xx in range(x0 + 6, x1 - 6, 22):
            d.arc([xx, yy - 5, xx + 20, yy + 5], 180, 360, fill=SEA, width=3)


def ill_victoria(d, x0, y0, x1, y1):
    # parliament dome + stars + rising sun
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.5
    # sun
    d.ellipse([x0 + w * 0.72, y0 + 6, x0 + w * 0.92, y0 + 26], fill=GOLD)
    # dome
    d.pieslice([cx - 42, y0 + h * 0.18, cx + 42, y0 + h * 0.62], 180, 360,
               fill=NAVY)
    d.rectangle([cx - 3, y0 + h * 0.10, cx + 3, y0 + h * 0.20], fill=GOLD)
    # building
    d.rectangle([cx - 52, y0 + h * 0.58, cx + 52, y0 + h * 0.82], fill=NAVY_L)
    for dx in (-40, -20, 0, 20, 40):
        d.rectangle([cx + dx - 5, y0 + h * 0.62, cx + dx + 5, y0 + h * 0.78],
                    fill=(255, 255, 255))
    # stars
    for sx, sy in ((x0 + 14, y0 + 14), (x0 + 30, y0 + 30), (x1 - 16, y0 + 40)):
        d.polygon([(sx, sy - 6), (sx + 2, sy - 2), (sx + 6, sy), (sx + 2, sy + 2),
                   (sx, sy + 6), (sx - 2, sy + 2), (sx - 6, sy), (sx - 2, sy - 2)],
                  fill=RED)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_quake(d, x0, y0, x1, y1):
    # leaning buildings + crack + seismograph zigzag
    w, h = x1 - x0, y1 - y0
    # buildings
    d.rectangle([x0 + 10, y0 + h * 0.30, x0 + 34, y0 + h * 0.80], fill=NAVY)
    d.polygon([(x0 + 44, y0 + h * 0.80), (x0 + 44, y0 + h * 0.18),
               (x0 + 72, y0 + h * 0.26), (x0 + 72, y0 + h * 0.80)], fill=NAVY_L)
    d.rectangle([x0 + 82, y0 + h * 0.42, x0 + 104, y0 + h * 0.80], fill=RED_D)
    for bx in (14, 48, 86):
        for by in (0.38, 0.52, 0.66):
            d.rectangle([x0 + bx, y0 + h * by, x0 + bx + 8, y0 + h * by + 7],
                        fill=(255, 220, 120))
    # crack
    d.line([(x0 + 20, y0 + h * 0.80), (x0 + 38, y0 + h * 0.88),
            (x0 + 30, y0 + h * 0.94), (x0 + 52, y1 - 4)], fill=INK, width=3)
    # seismograph
    pts = [(x0 + 8, y0 + 10)]
    import math as _m
    for i in range(12):
        pts.append((x0 + 8 + i * 8, y0 + 10 + (14 if i % 2 else -6)))
    d.line(pts, fill=RED, width=2)


def ill_kunar(d, x0, y0, x1, y1):
    # schoolhouse + explosion starburst
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.38
    # schoolhouse
    d.rectangle([cx - 34, y0 + h * 0.42, cx + 34, y0 + h * 0.80], fill=NAVY_L)
    d.polygon([(cx - 40, y0 + h * 0.42), (cx + 40, y0 + h * 0.42),
               (cx, y0 + h * 0.20)], fill=RED_D)
    d.rectangle([cx - 8, y0 + h * 0.58, cx + 8, y0 + h * 0.80], fill=(255, 255, 255))
    d.rectangle([cx - 26, y0 + h * 0.50, cx - 14, y0 + h * 0.60], fill=(255, 220, 120))
    d.rectangle([cx + 14, y0 + h * 0.50, cx + 26, y0 + h * 0.60], fill=(255, 220, 120))
    # starburst
    bx, by = x0 + w * 0.78, y0 + h * 0.32
    for ang in range(0, 360, 30):
        import math as _m
        r1, r2 = 8, 26
        a = _m.radians(ang)
        d.line([(bx + r1 * _m.cos(a), by + r1 * _m.sin(a)),
                (bx + r2 * _m.cos(a), by + r2 * _m.sin(a))], fill=ORANGE, width=4)
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=GOLD)
    d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=RED)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_wedding(d, x0, y0, x1, y1):
    # two interlocked rings + burst + venue arch
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.42
    # arch
    d.arc([cx - 40, y0 + h * 0.18, cx + 40, y0 + h * 0.78], 180, 360,
          fill=NAVY, width=4)
    d.line([(cx - 40, y0 + h * 0.48), (cx - 40, y0 + h * 0.82)], fill=NAVY, width=4)
    d.line([(cx + 40, y0 + h * 0.48), (cx + 40, y0 + h * 0.82)], fill=NAVY, width=4)
    # rings
    d.ellipse([cx - 26, y0 + h * 0.44, cx + 2, y0 + h * 0.72], outline=GOLD, width=5)
    d.ellipse([cx - 2, y0 + h * 0.44, cx + 26, y0 + h * 0.72], outline=GOLD, width=5)
    # burst
    bx, by = x0 + w * 0.82, y0 + h * 0.28
    for ang in range(0, 360, 45):
        import math as _m
        a = _m.radians(ang)
        d.line([(bx + 6 * _m.cos(a), by + 6 * _m.sin(a)),
                (bx + 20 * _m.cos(a), by + 20 * _m.sin(a))], fill=RED, width=4)
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=ORANGE)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_saudi(d, x0, y0, x1, y1):
    # missile + shield + interception burst
    w, h = x1 - x0, y1 - y0
    # missile (diagonal)
    mx, my = x0 + w * 0.30, y0 + h * 0.30
    d.polygon([(mx, my - 26), (mx + 10, my - 8), (mx + 6, my + 18),
               (mx - 6, my + 18), (mx - 10, my - 8)], fill=INK)
    d.polygon([(mx - 10, my - 8), (mx - 20, my + 4), (mx - 10, my + 2)], fill=RED)
    d.polygon([(mx + 10, my - 8), (mx + 20, my + 4), (mx + 10, my + 2)], fill=RED)
    d.line([(mx - 4, my + 18), (mx - 8, my + 30)], fill=ORANGE, width=3)
    d.line([(mx + 4, my + 18), (mx + 8, my + 30)], fill=ORANGE, width=3)
    # shield
    sx, sy = x0 + w * 0.68, y0 + h * 0.55
    d.polygon([(sx - 26, sy - 22), (sx + 26, sy - 22), (sx + 26, sy + 6),
               (sx, sy + 28), (sx - 26, sy + 6)], fill=BLUE)
    d.polygon([(sx - 18, sy - 14), (sx + 18, sy - 14), (sx + 18, sy + 2),
               (sx, sy + 18), (sx - 18, sy + 2)], fill=(255, 255, 255))
    d.line([(sx - 8, sy), (sx, sy + 8), (sx + 10, sy - 8)], fill=GREEN, width=4)
    # burst between
    bx, by = x0 + w * 0.55, y0 + h * 0.22
    for ang in range(0, 360, 45):
        import math as _m
        a = _m.radians(ang)
        d.line([(bx + 5 * _m.cos(a), by + 5 * _m.sin(a)),
                (bx + 16 * _m.cos(a), by + 16 * _m.sin(a))], fill=GOLD, width=3)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_netanyahu(d, x0, y0, x1, y1):
    # podium + two flags + two figures
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.5
    # flags
    d.rectangle([x0 + 10, y0 + 8, x0 + 34, y0 + 26], fill=BLUE)
    d.rectangle([x0 + 10, y0 + 14, x0 + 34, y0 + 20], fill=(255, 255, 255))
    d.rectangle([x1 - 34, y0 + 8, x1 - 10, y0 + 26], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([x1 - 34, y0 + 14, x1 - 10, y0 + 20], fill=BLUE)
    # figures
    for fx, col in ((cx - 22, NAVY), (cx + 22, RED_D)):
        d.ellipse([fx - 8, y0 + h * 0.34, fx + 8, y0 + h * 0.50], fill=col)
        d.polygon([(fx - 12, y0 + h * 0.82), (fx + 12, y0 + h * 0.82),
                   (fx + 8, y0 + h * 0.52), (fx - 8, y0 + h * 0.52)], fill=col)
    # handshake
    d.line([(cx - 10, y0 + h * 0.62), (cx + 10, y0 + h * 0.62)], fill=GOLD, width=4)
    # podium
    d.rectangle([cx - 30, y0 + h * 0.82, cx + 30, y1 - 8], fill=NAVY_L)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_france(d, x0, y0, x1, y1):
    # Eiffel tower + crowd + banner
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.30
    # Eiffel tower
    d.polygon([(cx - 26, y1 - 12), (cx - 8, y0 + 8), (cx + 8, y0 + 8),
               (cx + 26, y1 - 12)], fill=NAVY)
    d.line([(cx - 16, y0 + h * 0.45), (cx + 16, y0 + h * 0.45)], fill=PAPER, width=3)
    d.line([(cx - 20, y0 + h * 0.68), (cx + 20, y0 + h * 0.68)], fill=PAPER, width=3)
    # crowd
    for i, px in enumerate(range(x0 + int(w * 0.52), x1 - 6, 16)):
        col = (RED, BLUE, GOLD, GREEN, PURPLE)[i % 5]
        d.ellipse([px, y0 + h * 0.52, px + 10, y0 + h * 0.52 + 10], fill=col)
        d.pieslice([px - 2, y0 + h * 0.62, px + 12, y0 + h * 0.86], 180, 360,
                   fill=col)
    # banner
    d.rectangle([x0 + int(w * 0.52), y0 + h * 0.30, x1 - 8, y0 + h * 0.44],
                fill=RED)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


ILL = {
    1: ill_taiwan, 2: ill_itlos, 3: ill_victoria, 4: ill_quake,
    5: ill_kunar, 6: ill_wedding, 7: ill_saudi, 8: ill_netanyahu, 9: ill_france,
}


# ---------- world map ----------

def draw_map(d, x0, y0, x1, y1):
    """Simplified continents + numbered dots. Map-local coords 300x140."""
    mw, mh = x1 - x0, y1 - y0
    # land colour
    LAND = (214, 200, 160)
    LAND2 = (200, 186, 148)
    # graticule
    for gx in range(30, mw, 30):
        d.line([(x0 + gx, y0 + 4), (x0 + gx, y1 - 4)], fill=(200, 190, 165), width=1)
    for gy in range(28, mh, 28):
        d.line([(x0 + 4, y0 + gy), (x1 - 4, y0 + gy)], fill=(200, 190, 165), width=1)
    # continents (rough polygons, map-local)
    polys = [
        # North America
        [(18, 18), (66, 8), (96, 22), (88, 52), (58, 68), (28, 52), (14, 32)],
        # South America
        [(72, 76), (100, 70), (112, 94), (96, 126), (80, 110), (70, 92)],
        # Europe
        [(138, 14), (166, 8), (178, 28), (158, 46), (138, 36)],
        # Africa
        [(144, 56), (170, 50), (182, 74), (172, 106), (150, 100), (140, 76)],
        # Asia
        [(180, 8), (242, 6), (272, 24), (262, 56), (222, 62), (192, 46), (176, 24)],
        # Australia
        [(238, 98), (272, 94), (282, 114), (250, 126), (234, 112)],
    ]
    for i, poly in enumerate(polys):
        pts = [(x0 + px, y0 + py) for px, py in poly]
        d.polygon(pts, fill=LAND if i % 2 == 0 else LAND2, outline=(150, 138, 108))
    # dots: (num, x, y, region)
    dots = [
        (1, 255, 32, "Asia"), (2, 92, 128, "S. America"), (3, 262, 108, "Oceania"),
        (4, 34, 42, "N. America"), (5, 208, 28, "Asia"), (6, 238, 58, "Asia"),
        (7, 190, 62, "Middle East"), (8, 172, 44, "Middle East"),
        (9, 148, 24, "Europe"),
        (10, 56, 30, "N. America"), (13, 70, 96, "S. America"),
        (16, 134, 40, "Europe"), (27, 152, 82, "Africa"), (31, 218, 68, "Asia"),
    ]
    for n, px, py, reg in dots:
        cx, cy = x0 + px, y0 + py
        col = REGION_COLOR[reg]
        r = 9
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col,
                  outline=(255, 255, 255), width=1)
        s = str(n)
        f = font(SANS_B, 9 if len(s) == 1 else 8)
        w_ = tw(d, s, f)
        d.text((cx - w_ / 2, cy - 5), s, font=f, fill=(255, 255, 255))


# ---------- hero panels ----------

def hero_panel(d, x0, y0, x1, y1, num, headline, deck, region, status, source,
               top=False, big=True):
    # card
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
    col = REGION_COLOR[region]
    # illustration on own layer (clipped)
    if big:
        ill_h = 108
        head_size, deck_size = 21, 12
    else:
        ill_h = 0
        head_size, deck_size = 16, 11
    if big:
        iw, ih = x1 - x0 - 2, ill_h
        layer, ld = _layer(iw, ih, bg=(250, 244, 228))
        ILL[num](ld, 0, 0, iw, ih)
        _paste(d._image, layer, x0 + 1, y0 + 1)
        ty = y0 + ill_h + 4
    else:
        # small hero: illustration left, text right
        iw = 108
        ih = y1 - y0 - 2
        layer, ld = _layer(iw, ih, bg=(250, 244, 228))
        ILL[num](ld, 0, 0, iw, ih)
        _paste(d._image, layer, x0 + 1, y0 + 1)
        ty = y0 + 6
        tx = x0 + iw + 8
    # number badge + region tag + status
    if big:
        num_badge(d, x0 + 16, y0 + 16, num, r=12)
        if top:
            # TOP STORY ribbon
            rb = "TOP STORY"
            f = font(SANS_B, 11)
            rw = tw(d, rb, f) + 14
            d.rectangle([x1 - rw - 6, y0 + 6, x1 - 6, y0 + 26], fill=RED)
            d.text((x1 - rw + 1, y0 + 8), rb, font=f, fill=(255, 255, 255))
        tx = x0 + 8
        tw_ = x1 - x0 - 16
    else:
        # small hero: badge inside the illustration area (top-left),
        # so it never collides with the headline text
        num_badge(d, x0 + 16, y0 + 16, num, r=11)
        tx = x0 + iw + 8
        tw_ = x1 - tx - 8
    # headline
    hf = fit(d, headline, SERIF_B, head_size, tw_, min_size=10)
    # wrap headline to at most 3 lines (big) / 2 lines (small)
    max_lines = 3 if big else 2
    lines = wrap(d, headline, hf, tw_)
    lines = lines[:max_lines]
    lh = 24 if big else 19
    y = ty
    for ln in lines:
        d.text((tx, y), ln, font=hf, fill=INK)
        y += lh
    # deck
    df = font(SANS, deck_size)
    dl = wrap(d, deck, df, tw_)
    dl = dl[:3] if big else dl[:2]
    y += 2
    for ln in dl:
        d.text((tx, y), ln, font=df, fill=(60, 60, 60))
        y += 15 if big else 14
    # tags row at bottom (smaller font + short region for small heroes,
    # so region + status + source fit without overlapping)
    ty2 = y1 - 20
    tag_size = 10 if big else 9
    tf = font(SANS_B, tag_size)
    tag = region.upper()
    if not big and region == "Middle East":
        tag = "MIDEAST"
    twg = tw(d, tag, tf) + 10
    d.rectangle([tx, ty2, tx + twg, ty2 + 14], fill=col)
    d.text((tx + 5, ty2 + 2), tag, font=tf, fill=(255, 255, 255))
    # status
    sf = font(SANS_B, tag_size)
    d.text((tx + twg + 8, ty2 + 2), status, font=sf, fill=GREEN if status == "CONFIRMED" else ORANGE)
    # source right-aligned (only if it fits clear of the status text)
    srcf = font(SANS, tag_size)
    sw = tw(d, source, srcf)
    st_end = tx + twg + 8 + tw(d, status, sf)
    if x1 - 8 - sw > st_end + 6:
        d.text((x1 - 8 - sw, ty2 + 2), source, font=srcf, fill=GREY)


# ---------- main draw ----------

def draw():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d._image = img
    y = M
    # ---- masthead ----
    f_small = font(SANS_B, 13)
    center(d, y, "T H E   W O R L D   I N   O N E   D A Y", f_small, M, W - M, fill=NAVY)
    y += 22
    f_date = fit(d, "SATURDAY, 28 NOVEMBER 2026", SERIF_B, 44, CW, min_size=20)
    center(d, y, "SATURDAY, 28 NOVEMBER 2026", f_date, M, W - M, fill=INK)
    y += 56
    hline(d, y, M, W - M, fill=INK, width=2)
    y += 3
    hline(d, y, M, W - M, fill=INK, width=1)
    y += 8
    # ---- numbers strip ----
    d.rectangle([M, y, W - M, y + 52], fill=NAVY)
    d.text((M + 10, y + 6), "THE DAY IN", font=font(SANS_B, 11), fill=(255, 255, 255))
    d.text((M + 10, y + 22), "NUMBERS", font=font(SANS_B, 11), fill=GOLD)
    cell_w = (CW - 120) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx0 = M + 120 + i * cell_w
        nf = font(SERIF_B, 22)
        nw = tw(d, num, nf)
        d.text((cx0 + (cell_w - nw) / 2, y + 6), num, font=nf, fill=(255, 255, 255))
        lf = font(SANS_B, 9)
        lw = tw(d, lab, lf)
        d.text((cx0 + (cell_w - lw) / 2, y + 32), lab, font=lf, fill=(200, 200, 200))
        if i < 5:
            d.line([(cx0 + cell_w, y + 8), (cx0 + cell_w, y + 44)], fill=(80, 100, 130), width=1)
    y += 52 + 8
    # ---- 3 large heroes ----
    gap = 11
    hw = (CW - 2 * gap) // 3
    hero_y0, hero_y1 = y, y + 212
    for i in range(3):
        num, head, deck, reg, st, src, top = HEROES[i]
        x0 = M + i * (hw + gap)
        hero_panel(d, x0, hero_y0, x0 + hw, hero_y1, num, head, deck, reg, st, src,
                   top=top, big=True)
    y = hero_y1 + 8
    # ---- 6 small heroes, 2 rows of 3 (enlarged) ----
    sh = 131
    for row in range(2):
        for i in range(3):
            idx = 3 + row * 3 + i
            num, head, deck, reg, st, src, top = HEROES[idx]
            x0 = M + i * (hw + gap)
            hero_panel(d, x0, y, x0 + hw, y + sh, num, head, deck, reg, st, src,
                       top=False, big=False)
        y += sh + 8
    # y is now after small heroes + gap
    # ---- map + ALSO ON ----
    map_y0 = y
    map_y1 = y + 248
    map_w = 300
    # map box
    d.rectangle([M, map_y0, M + map_w, map_y1], fill=CARD, outline=LINE, width=1)
    mf = font(SANS_B, 12)
    center(d, map_y0 + 6, "WHERE IT HAPPENED", mf, M, M + map_w, fill=NAVY)
    draw_map(d, M + 6, map_y0 + 26, M + map_w - 6, map_y1 - 62)
    # region index legend
    ly = map_y1 - 56
    lf = font(SANS_B, 10)
    d.text((M + 8, ly), "REGION INDEX", font=lf, fill=NAVY)
    ly += 15
    counts = [("Asia", 8), ("Europe", 14), ("N. America", 3), ("S. America", 3),
              ("Middle East", 4), ("Africa", 2), ("Oceania", 1)]
    lx = M + 8
    for j, (reg, cnt) in enumerate(counts):
        col = REGION_COLOR[reg]
        d.rectangle([lx, ly, lx + 9, ly + 9], fill=col)
        t = "%s %d" % (reg, cnt)
        tf = font(SANS, 10)
        d.text((lx + 12, ly - 1), t, font=tf, fill=INK)
        lx += 12 + tw(d, t, tf) + 12
        if j == 3:
            lx = M + 8
            ly += 15
    # ALSO ON list (right of map)
    ax0 = M + map_w + 12
    ax1 = W - M
    af = font(SANS_B, 13)
    d.text((ax0, map_y0 + 2), "ALSO ON 28 NOVEMBER", font=af, fill=NAVY)
    hline(d, map_y0 + 22, ax0, ax1, fill=LINE, width=1)
    # 2 columns, 13 items each
    col_w = (ax1 - ax0 - 12) // 2
    itf = font(SANS, 11)
    itf_b = font(SANS_B, 11)
    line_h = 16
    for ci in range(2):
        cx0 = ax0 + ci * (col_w + 12)
        for ri in range(13):
            idx = ci * 13 + ri
            if idx >= len(ALSO):
                break
            n, txt = ALSO[idx]
            yy = map_y0 + 28 + ri * line_h
            ns = "%d." % n
            d.text((cx0, yy), ns, font=itf_b, fill=RED)
            nw = tw(d, ns, itf_b) + 4
            t = txt
            while tw(d, t, itf) > col_w - nw and len(t) > 10:
                t = t[:-4].rstrip() + "..."
                if len(t) < 12:
                    break
            d.text((cx0 + nw, yy), t, font=itf, fill=INK)
    y = map_y1 + 8
    # ---- DATE CHECK bar ----
    d.rectangle([M, y, W - M, y + 32], fill=(255, 248, 220), outline=LINE, width=1)
    df = fit(d, DATE_CHECK, SANS, 11, CW - 16, min_size=8)
    # wrap to 2 lines if needed
    dl = wrap(d, DATE_CHECK, df, CW - 16)
    yy = y + 4
    for ln in dl[:2]:
        d.text((M + 8, yy), ln, font=df, fill=INK)
        yy += 13
    y += 32 + 8
    # ---- footer ----
    hline(d, y, M, W - M, fill=INK, width=2)
    y += 3
    hline(d, y, M, W - M, fill=INK, width=1)
    y += 6
    ff = fit(d, FOOTER, SANS, 10, CW, min_size=7)
    fl = wrap(d, FOOTER, ff, CW)
    for ln in fl[:2]:
        center(d, y, ln, ff, M, W - M, fill=(60, 60, 60))
        y += 13
    return img


def main():
    img = draw()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
