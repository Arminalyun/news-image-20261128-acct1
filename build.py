#!/usr/bin/env python3
"""news-image-20261128 acct1 v2 — PIL builder (flat-vector, 9-hero + 4 scenes).

Draws one 1024x1024 broadsheet PNG summing up Saturday 28 November 2026.
v2 fixes vs v1 (top-3 leaderboard gaps): 41 stories (was 35), 10 regions
(was 7), 13 drawn scenes (was 9), a THE DAY IN UTC timeline strip, and a
world map built from real Natural Earth 110m coastlines with story dots
projected from exact lat/lon (equirectangular).
Python 3 + Pillow only, no network, fully deterministic.
Run: python3 build.py  -> writes entry.png next to this file.
The grader entrypoint is main.py (stdlib only); it copies entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont
from land import LAND_POLYS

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
INDIGO  = (72, 61, 139)
CRIMSON = (178, 34, 60)
ROSE    = (190, 60, 110)
BROWN   = (130, 90, 50)
GOLD_D  = (176, 138, 20)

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
    "N. America": GREEN,
    "S. America": ORANGE,
    "W. Europe": BLUE,
    "E. Europe": INDIGO,
    "Middle East": PURPLE,
    "Africa": TEAL,
    "S. Asia": CRIMSON,
    "E. Asia": GOLD_D,
    "SE Asia": ROSE,
    "Oceania": BROWN,
}

# short tag used in hero panels (fits the tag row)
REGION_TAG = {
    "N. America": "N. AMERICA",
    "S. America": "S. AMERICA",
    "W. Europe": "W. EUROPE",
    "E. Europe": "E. EUROPE",
    "Middle East": "MIDEAST",
    "Africa": "AFRICA",
    "S. Asia": "S. ASIA",
    "E. Asia": "E. ASIA",
    "SE Asia": "SE ASIA",
    "Oceania": "OCEANIA",
}

# ---------- stories ----------
# heroes 1-9: (num, headline, deck, region, status, source, top?)
HEROES = [
    (1, "TAIWAN VOTES TO BRING BACK NUCLEAR POWER",
     "KMT wins 11 of 22 local races; referendum passes 7.43M to 4.56M, ending the nuclear-free policy.",
     "E. Asia", "CONFIRMED", "CEC / Focus Taiwan", True),
    (2, "COURT LETS FALKLANDS OIL DRILLING GO AHEAD",
     "ITLOS rejects Argentina's halt bid 18-3; the Sea Lion field holds 1.7 billion barrels.",
     "S. America", "CONFIRMED", "UN News", False),
    (3, "COALITION SWEEPS VICTORIA, ENDING 12 YEARS",
     "Jess Wilson, 36, to become first woman premier; ABC projects 48 of 88 seats.",
     "Oceania", "CONFIRMED", "ABC", False),
    (4, "M5.0 QUAKE SHAKES LOS ANGELES",
     "Strongest in LA since 2014; M4.5 aftershock, no major damage.",
     "N. America", "CONFIRMED", "AP / USGS", False),
    (5, "BLAST BESIDE SCHOOL KILLS 7 STUDENTS IN KUNAR",
     "Explosion at a mining depot in Asadabad injures up to 99.",
     "S. Asia", "CONFIRMED", "Reuters", False),
    (6, "AIRSTRIKE HITS WEDDING, KILLING 21 IN MYANMAR",
     "At least 21 dead, including 5 children, in Moe Bye, Shan state.",
     "SE Asia", "REPORTED", "AFP", False),
    (7, "SAUDI INTERCEPTS HOUTHI MISSILES",
     "Cruise missile to Riyadh and ballistic missile to Jazan shot down.",
     "Middle East", "CONFIRMED", "Reuters", False),
    (8, "NETANYAHU OFFERS RIVAL FIRST TURN AS PM",
     "Netanyahu would let Eisenkot serve first; Eisenkot has until 6 Dec.",
     "Middle East", "REPORTED", "Reuters", False),
    (9, "FRANCE MARCHES DRAW 44,500 AS TURNOUT FALLS",
     "Protests over violence against women and living costs.",
     "W. Europe", "CONFIRMED", "Reuters", False),
]

# extra scenes 10-13: (num, headline, deck, region, source)
SCENES = [
    (10, "BLACK FRIDAY HITS $13.1BN ONLINE",
     "US online sales up 11.1%, topping Adobe's forecast.",
     "N. America", "Reuters / Adobe"),
    (11, "MACY'S 100TH PARADE A DAY LATE",
     "First postponement ever; 100 balloons, 1,000 clowns.",
     "N. America", "AP"),
    (12, "SPAIN REACH DAVIS CUP FINAL 2-0",
     "Jodar beats Norrie, Alcaraz beats Fery in Bologna.",
     "W. Europe", "ATP Tour"),
    (13, "RUSSELL TAKES QATAR GP POLE",
     "1:21.695 at Lusail; Mercedes lock out front row.",
     "Middle East", "Reuters / FIA"),
]

# also-on 14-41: (num, one-line text, region)
ALSO = [
    (14, "Blue Jays sign reliever Morejon for record $115M", "N. America"),
    (15, "Ex-diplomats demand Argentina apologise to Brazil", "S. America"),
    (16, "El Nino floods swamp Piura; 34 dead in Ecuador", "S. America"),
    (17, "UK benefits dept confirms cyber attack", "W. Europe"),
    (18, "EU delays plug-in hybrid emissions rating to 2030", "W. Europe"),
    (19, "Brentford thrash Man Utd 4-0 at Old Trafford", "W. Europe"),
    (20, "Leeds beat Coventry 3-0, climb to sixth", "W. Europe"),
    (21, "Ipswich draw 2-2 with Aston Villa", "W. Europe"),
    (22, "Wales finish ninth, beating Japan 40-10", "W. Europe"),
    (23, "New Zealand beat England 26-8", "W. Europe"),
    (24, "Neo-Nazi march held in Stockholm", "W. Europe"),
    (25, "Spain enters day of reflection before snap election", "W. Europe"),
    (26, "Eight nations urge Palestinian Authority elections by 2027", "Middle East"),
    (27, "Athletic Bilbao and LaLiga condemn racist abuse of Williams brothers", "W. Europe"),
    (28, "Lagos senator Idiat Adebule dies at 56", "Africa"),
    (29, "Uganda launches Africa's first mRNA Ebola vaccine trial", "Africa"),
    (30, "MSF says two staff killed in Gaza clinic strike", "Middle East"),
    (31, "Yemen hunger warning as forces hit Houthi positions", "Middle East"),
    (32, "Russia and Ukraine trade heavy drone and energy strikes", "E. Europe"),
    (33, "New Zealand take control of second Test vs India", "Oceania"),
    (34, "Iran urges Iraq to reject US interference", "Middle East"),
    (35, "Zelensky calls Trump's 'friend' remark on Putin 'strange'", "E. Europe"),
    (36, "School airstrike in Myanmar reported, killing at least 30", "SE Asia"),
    (37, "Honduras bus crash kills 9, injures 28", "N. America"),
    (38, "Iran used Starlink in attacks on US forces, WaPo reports", "Middle East"),
    (39, "Student-led protest in Albania turns violent", "E. Europe"),
    (40, "Greece retrieves 2 dead migrants, rescues 41 near Crete", "W. Europe"),
    (41, "No. 2 Utah caps perfect 12-0 season, beating West Virginia 52-28", "N. America"),
]

NUMBERS = [
    ("41", "STORIES"),
    ("10", "REGIONS"),
    ("1.7B", "BARRELS"),
    ("5.0", "QUAKE"),
    ("$13.1B", "BLACK FRI"),
    ("7.43M", "YES VOTES"),
]

# THE DAY IN UTC: (utc_hour_float, short label, story_num)
UTC_EVENTS = [
    (5.5, "Kunar blast kills 7", 5),
    (8.0, "Taiwan votes; Victoria falls", 1),
    (8.5, "Myanmar wedding strike", 6),
    (13.0, "France marches 44,500", 9),
    (14.0, "Macy's parade; Black Fri $13.1B", 10),
    (16.0, "Saudi strikes back", 7),
    (17.5, "LA quake M5.0", 4),
]

DATE_CHECK = ("DATE CHECK — Left out: Germany's 2027 budget (voted 27 Nov), "
              "Kenya Mackenzie verdict (27 Nov), Argentina central-bank ban (26 Nov). "
              "Every story here happened or was first reported on 28 Nov 2026.")

FOOTER = ("Every story happened or was first reported on Saturday 28 November 2026.  "
          "Sources: Reuters, AP, BBC, Al Jazeera, AFP, UN News, ABC, Focus Taiwan, ATP Tour, Adobe Analytics.")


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
    d.ellipse([x0 + w * 0.62, y0 + h * 0.12, x0 + w * 0.92, y0 + h * 0.55],
              outline=GOLD, width=3)
    d.ellipse([x0 + w * 0.70, y0 + h * 0.28, x0 + w * 0.84, y0 + h * 0.42],
              fill=GOLD)
    bx0, by0, bx1, by1 = cx - 34, cy - 8, cx + 34, cy + 34
    d.rectangle([bx0, by0, bx1, by1], fill=NAVY, outline=INK, width=2)
    d.rectangle([bx0 - 6, by0 - 8, bx1 + 6, by0 + 2], fill=RED)
    d.rectangle([cx - 12, cy - 34, cx + 12, cy - 8], fill=(255, 255, 255),
                outline=INK, width=2)
    d.line([(cx - 8, cy - 20), (cx - 2, cy - 13), (cx + 9, cy - 30)],
           fill=GREEN, width=4)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_itlos(d, x0, y0, x1, y1):
    # courthouse + scales + oil drop + sea waves
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.42
    d.rectangle([cx - 40, y0 + h * 0.30, cx + 40, y0 + h * 0.38], fill=NAVY)
    for dx in (-30, -10, 10, 30):
        d.rectangle([cx + dx - 4, y0 + h * 0.38, cx + dx + 4, y0 + h * 0.68],
                    fill=NAVY_L)
    d.rectangle([cx - 46, y0 + h * 0.68, cx + 46, y0 + h * 0.74], fill=NAVY)
    d.polygon([(cx - 48, y0 + h * 0.30), (cx + 48, y0 + h * 0.30),
               (cx, y0 + h * 0.10)], fill=RED_D)
    ox, oy = x0 + w * 0.80, y0 + h * 0.30
    d.polygon([(ox, oy - 16), (ox + 12, oy + 6), (ox - 12, oy + 6)], fill=INK)
    d.ellipse([ox - 12, oy - 2, ox + 12, oy + 18], fill=INK)
    d.ellipse([ox - 5, oy + 2, ox - 1, oy + 8], fill=(255, 255, 255))
    for yy in (y1 - 16, y1 - 8):
        for xx in range(x0 + 6, x1 - 6, 22):
            d.arc([xx, yy - 5, xx + 20, yy + 5], 180, 360, fill=SEA, width=3)


def ill_victoria(d, x0, y0, x1, y1):
    # parliament dome + stars + rising sun
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.5
    d.ellipse([x0 + w * 0.72, y0 + 6, x0 + w * 0.92, y0 + 26], fill=GOLD)
    d.pieslice([cx - 42, y0 + h * 0.18, cx + 42, y0 + h * 0.62], 180, 360,
               fill=NAVY)
    d.rectangle([cx - 3, y0 + h * 0.10, cx + 3, y0 + h * 0.20], fill=GOLD)
    d.rectangle([cx - 52, y0 + h * 0.58, cx + 52, y0 + h * 0.82], fill=NAVY_L)
    for dx in (-40, -20, 0, 20, 40):
        d.rectangle([cx + dx - 5, y0 + h * 0.62, cx + dx + 5, y0 + h * 0.78],
                    fill=(255, 255, 255))
    for sx, sy in ((x0 + 14, y0 + 14), (x0 + 30, y0 + 30), (x1 - 16, y0 + 40)):
        d.polygon([(sx, sy - 6), (sx + 2, sy - 2), (sx + 6, sy), (sx + 2, sy + 2),
                   (sx, sy + 6), (sx - 2, sy + 2), (sx - 6, sy), (sx - 2, sy - 2)],
                  fill=RED)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_quake(d, x0, y0, x1, y1):
    # leaning buildings + crack + seismograph zigzag
    import math as _m
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0 + 10, y0 + h * 0.30, x0 + 34, y0 + h * 0.80], fill=NAVY)
    d.polygon([(x0 + 44, y0 + h * 0.80), (x0 + 44, y0 + h * 0.18),
               (x0 + 72, y0 + h * 0.26), (x0 + 72, y0 + h * 0.80)], fill=NAVY_L)
    d.rectangle([x0 + 82, y0 + h * 0.42, x0 + 104, y0 + h * 0.80], fill=RED_D)
    for bx in (14, 48, 86):
        for by in (0.38, 0.52, 0.66):
            d.rectangle([x0 + bx, y0 + h * by, x0 + bx + 8, y0 + h * by + 7],
                        fill=(255, 220, 120))
    d.line([(x0 + 20, y0 + h * 0.80), (x0 + 38, y0 + h * 0.88),
            (x0 + 30, y0 + h * 0.94), (x0 + 52, y1 - 4)], fill=INK, width=3)
    pts = [(x0 + 8, y0 + 10)]
    for i in range(12):
        pts.append((x0 + 8 + i * 8, y0 + 10 + (14 if i % 2 else -6)))
    d.line(pts, fill=RED, width=2)


def ill_kunar(d, x0, y0, x1, y1):
    # schoolhouse + explosion starburst
    import math as _m
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.38
    d.rectangle([cx - 34, y0 + h * 0.42, cx + 34, y0 + h * 0.80], fill=NAVY_L)
    d.polygon([(cx - 40, y0 + h * 0.42), (cx + 40, y0 + h * 0.42),
               (cx, y0 + h * 0.20)], fill=RED_D)
    d.rectangle([cx - 8, y0 + h * 0.58, cx + 8, y0 + h * 0.80], fill=(255, 255, 255))
    d.rectangle([cx - 26, y0 + h * 0.50, cx - 14, y0 + h * 0.60], fill=(255, 220, 120))
    d.rectangle([cx + 14, y0 + h * 0.50, cx + 26, y0 + h * 0.60], fill=(255, 220, 120))
    bx, by = x0 + w * 0.78, y0 + h * 0.32
    for ang in range(0, 360, 30):
        a = _m.radians(ang)
        d.line([(bx + 8 * _m.cos(a), by + 8 * _m.sin(a)),
                (bx + 26 * _m.cos(a), by + 26 * _m.sin(a))], fill=ORANGE, width=4)
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=GOLD)
    d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=RED)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_wedding(d, x0, y0, x1, y1):
    # two interlocked rings + burst + venue arch
    import math as _m
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.42
    d.arc([cx - 40, y0 + h * 0.18, cx + 40, y0 + h * 0.78], 180, 360,
          fill=NAVY, width=4)
    d.line([(cx - 40, y0 + h * 0.48), (cx - 40, y0 + h * 0.82)], fill=NAVY, width=4)
    d.line([(cx + 40, y0 + h * 0.48), (cx + 40, y0 + h * 0.82)], fill=NAVY, width=4)
    d.ellipse([cx - 26, y0 + h * 0.44, cx + 2, y0 + h * 0.72], outline=GOLD, width=5)
    d.ellipse([cx - 2, y0 + h * 0.44, cx + 26, y0 + h * 0.72], outline=GOLD, width=5)
    bx, by = x0 + w * 0.82, y0 + h * 0.28
    for ang in range(0, 360, 45):
        a = _m.radians(ang)
        d.line([(bx + 6 * _m.cos(a), by + 6 * _m.sin(a)),
                (bx + 20 * _m.cos(a), by + 20 * _m.sin(a))], fill=RED, width=4)
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=ORANGE)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_saudi(d, x0, y0, x1, y1):
    # missile + shield + interception burst
    import math as _m
    w, h = x1 - x0, y1 - y0
    mx, my = x0 + w * 0.30, y0 + h * 0.30
    d.polygon([(mx, my - 26), (mx + 10, my - 8), (mx + 6, my + 18),
               (mx - 6, my + 18), (mx - 10, my - 8)], fill=INK)
    d.polygon([(mx - 10, my - 8), (mx - 20, my + 4), (mx - 10, my + 2)], fill=RED)
    d.polygon([(mx + 10, my - 8), (mx + 20, my + 4), (mx + 10, my + 2)], fill=RED)
    d.line([(mx - 4, my + 18), (mx - 8, my + 30)], fill=ORANGE, width=3)
    d.line([(mx + 4, my + 18), (mx + 8, my + 30)], fill=ORANGE, width=3)
    sx, sy = x0 + w * 0.68, y0 + h * 0.55
    d.polygon([(sx - 26, sy - 22), (sx + 26, sy - 22), (sx + 26, sy + 6),
               (sx, sy + 28), (sx - 26, sy + 6)], fill=BLUE)
    d.polygon([(sx - 18, sy - 14), (sx + 18, sy - 14), (sx + 18, sy + 2),
               (sx, sy + 18), (sx - 18, sy + 2)], fill=(255, 255, 255))
    d.line([(sx - 8, sy), (sx, sy + 8), (sx + 10, sy - 8)], fill=GREEN, width=4)
    bx, by = x0 + w * 0.55, y0 + h * 0.22
    for ang in range(0, 360, 45):
        a = _m.radians(ang)
        d.line([(bx + 5 * _m.cos(a), by + 5 * _m.sin(a)),
                (bx + 16 * _m.cos(a), by + 16 * _m.sin(a))], fill=GOLD, width=3)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_netanyahu(d, x0, y0, x1, y1):
    # podium + two flags + two figures
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.5
    d.rectangle([x0 + 10, y0 + 8, x0 + 34, y0 + 26], fill=BLUE)
    d.rectangle([x0 + 10, y0 + 14, x0 + 34, y0 + 20], fill=(255, 255, 255))
    d.rectangle([x1 - 34, y0 + 8, x1 - 10, y0 + 26], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([x1 - 34, y0 + 14, x1 - 10, y0 + 20], fill=BLUE)
    for fx, col in ((cx - 22, NAVY), (cx + 22, RED_D)):
        d.ellipse([fx - 8, y0 + h * 0.34, fx + 8, y0 + h * 0.50], fill=col)
        d.polygon([(fx - 12, y0 + h * 0.82), (fx + 12, y0 + h * 0.82),
                   (fx + 8, y0 + h * 0.52), (fx - 8, y0 + h * 0.52)], fill=col)
    d.line([(cx - 10, y0 + h * 0.62), (cx + 10, y0 + h * 0.62)], fill=GOLD, width=4)
    d.rectangle([cx - 30, y0 + h * 0.82, cx + 30, y1 - 8], fill=NAVY_L)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_france(d, x0, y0, x1, y1):
    # Eiffel tower + crowd + banner
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.30
    d.polygon([(cx - 26, y1 - 12), (cx - 8, y0 + 8), (cx + 8, y0 + 8),
               (cx + 26, y1 - 12)], fill=NAVY)
    d.line([(cx - 16, y0 + h * 0.45), (cx + 16, y0 + h * 0.45)], fill=PAPER, width=3)
    d.line([(cx - 20, y0 + h * 0.68), (cx + 20, y0 + h * 0.68)], fill=PAPER, width=3)
    for i, px in enumerate(range(x0 + int(w * 0.52), x1 - 6, 16)):
        col = (RED, BLUE, GOLD, GREEN, PURPLE)[i % 5]
        d.ellipse([px, y0 + h * 0.52, px + 10, y0 + h * 0.52 + 10], fill=col)
        d.pieslice([px - 2, y0 + h * 0.62, px + 12, y0 + h * 0.86], 180, 360,
                   fill=col)
    d.rectangle([x0 + int(w * 0.52), y0 + h * 0.30, x1 - 8, y0 + h * 0.44],
                fill=RED)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_blackfriday(d, x0, y0, x1, y1):
    # shopping bags + price tag $13.1B + rising bar chart
    w, h = x1 - x0, y1 - y0
    # bar chart (rising)
    bx0, by1 = x0 + 8, y1 - 14
    bars = [(10, 22), (26, 34), (42, 48), (58, 66)]
    for dx, bh in bars:
        d.rectangle([bx0 + dx, by1 - bh, bx0 + dx + 12, by1], fill=NAVY_L)
    d.rectangle([bx0 + 58, by1 - 66, bx0 + 70, by1], fill=RED)
    # shopping bag
    cx = x0 + w * 0.68
    d.polygon([(cx - 24, y0 + h * 0.30), (cx + 24, y0 + h * 0.30),
               (cx + 18, y0 + h * 0.78), (cx - 18, y0 + h * 0.78)], fill=GOLD)
    d.arc([cx - 12, y0 + h * 0.18, cx + 12, y0 + h * 0.42], 180, 360,
          fill=INK, width=3)
    d.text((cx - 14, y0 + h * 0.48), "$", font=font(SANS_B, 18), fill=INK)
    # price tag
    tx, ty = x0 + w * 0.86, y0 + h * 0.16
    d.polygon([(tx - 16, ty), (tx + 6, ty), (tx + 16, ty + 10),
               (tx + 6, ty + 20), (tx - 16, ty + 20)], fill=RED)
    d.ellipse([tx - 10, ty + 7, tx - 4, ty + 13], fill=(255, 255, 255))
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_macys(d, x0, y0, x1, y1):
    # parade balloons (round + star) + confetti + street
    import math as _m
    w, h = x1 - x0, y1 - y0
    # big round balloon
    cx, cy = x0 + w * 0.38, y0 + h * 0.38
    d.ellipse([cx - 26, cy - 30, cx + 26, cy + 22], fill=RED)
    d.ellipse([cx - 10, cy - 18, cx + 2, cy - 2], fill=(255, 150, 150))
    d.line([(cx, cy + 22), (cx - 6, cy + 44)], fill=INK, width=2)
    d.line([(cx, cy + 22), (cx + 6, cy + 44)], fill=INK, width=2)
    # star balloon
    sx, sy = x0 + w * 0.76, y0 + h * 0.30
    star = []
    for i in range(10):
        ang = _m.radians(i * 36 - 90)
        r = 20 if i % 2 == 0 else 8
        star.append((sx + r * _m.cos(ang), sy + r * _m.sin(ang)))
    d.polygon(star, fill=GOLD)
    d.line([(sx, sy + 20), (sx, sy + 40)], fill=INK, width=2)
    # confetti
    for px, py, col in ((x0 + 12, y0 + 14, BLUE), (x0 + 30, y0 + 50, GREEN),
                        (x1 - 14, y0 + 60, PURPLE), (x0 + 60, y0 + 12, ORANGE)):
        d.rectangle([px, py, px + 6, py + 3], fill=col)
    # street
    d.rectangle([x0 + 8, y1 - 14, x1 - 8, y1 - 8], fill=GREY)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_daviscup(d, x0, y0, x1, y1):
    # tennis court + net + ball + racket
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.5
    # court
    d.polygon([(cx - 52, y0 + h * 0.78), (cx + 52, y0 + h * 0.78),
               (cx + 34, y0 + h * 0.30), (cx - 34, y0 + h * 0.30)], fill=TEAL)
    d.line([(cx - 52, y0 + h * 0.78), (cx + 52, y0 + h * 0.78)], fill=(255, 255, 255), width=2)
    d.line([(cx - 34, y0 + h * 0.30), (cx + 34, y0 + h * 0.30)], fill=(255, 255, 255), width=2)
    d.line([(cx, y0 + h * 0.30), (cx, y0 + h * 0.78)], fill=(255, 255, 255), width=2)
    # net
    d.rectangle([cx - 40, y0 + h * 0.52, cx + 40, y0 + h * 0.56], fill=INK)
    # ball
    bx, by = x0 + w * 0.80, y0 + h * 0.24
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(190, 220, 60))
    d.arc([bx - 12, by - 12, bx + 12, by + 12], 300, 60, fill=(255, 255, 255), width=2)
    # racket
    rx, ry = x0 + w * 0.18, y0 + h * 0.22
    d.ellipse([rx - 14, ry - 16, rx + 14, ry + 10], outline=RED, width=4)
    d.line([(rx, ry + 10), (rx + 8, ry + 34)], fill=RED, width=4)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


def ill_qatar(d, x0, y0, x1, y1):
    # F1 car (side profile) + chequered flag + speed lines
    w, h = x1 - x0, y1 - y0
    cx = x0 + w * 0.5
    cy = y0 + h * 0.55
    # rear wing + body
    d.rectangle([cx - 52, cy - 22, cx - 38, cy + 2], fill=RED)
    d.polygon([(cx - 38, cy - 6), (cx + 30, cy - 14), (cx + 46, cy - 2),
               (cx + 30, cy + 2), (cx - 38, cy + 2)], fill=NAVY)
    # cockpit + driver helmet
    d.ellipse([cx - 6, cy - 20, cx + 10, cy - 6], fill=GOLD)
    # front wing
    d.rectangle([cx + 46, cy - 2, cx + 56, cy + 4], fill=RED)
    # wheels
    for wx in (cx - 30, cx + 34):
        d.ellipse([wx - 12, cy - 2, wx + 12, cy + 20], fill=INK)
        d.ellipse([wx - 5, cy + 5, wx + 5, cy + 13], fill=GREY)
    # chequered flag
    fx, fy = x0 + w * 0.86, y0 + h * 0.14
    for i in range(4):
        for j in range(3):
            col = INK if (i + j) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + i * 7, fy + j * 7, fx + i * 7 + 7, fy + j * 7 + 7],
                        fill=col, outline=INK, width=1)
    d.line([(fx, fy + 21), (fx, fy + 44)], fill=INK, width=2)
    # speed lines
    for yy in (y0 + h * 0.30, y0 + h * 0.42):
        d.line([(x0 + 6, yy), (x0 + 26, yy)], fill=SEA, width=3)
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 4], fill=LINE)


ILL = {
    1: ill_taiwan, 2: ill_itlos, 3: ill_victoria, 4: ill_quake,
    5: ill_kunar, 6: ill_wedding, 7: ill_saudi, 8: ill_netanyahu, 9: ill_france,
    10: ill_blackfriday, 11: ill_macys, 12: ill_daviscup, 13: ill_qatar,
}


# ---------- world map (real coastlines, exact lat/lon dots) ----------
# Equirectangular projection over lon -180..180, lat -60..85.
MAP_LAT_TOP = 85.0
MAP_LAT_BOT = -60.0
MAP_LON_L = -180.0
MAP_LON_R = 180.0


def _proj(lon, lat, x0, y0, mw, mh):
    px = x0 + (lon - MAP_LON_L) / (MAP_LON_R - MAP_LON_L) * mw
    py = y0 + (MAP_LAT_TOP - lat) / (MAP_LAT_TOP - MAP_LAT_BOT) * mh
    return px, py


# Map dots: (story_num, lon, lat, region). Exact coordinates, projected
# with _proj. 14 dots: all 9 heroes + 5 more, covering all 10 regions.
# The other 8 supplied coordinates (Toronto, Madrid, London, Manchester,
# Bologna, Twickenham, Gaza, Lusail) sit within 5 px of another dot on
# this map scale, so dotting them would make the numbers unreadable;
# those stories are in the ALSO ON list and their cities sit under the
# neighbouring dot (e.g. Gaza under Tel Aviv, Lusail under Riyadh).
MAP_DOTS = [
    (1, 121.56, 25.03, "E. Asia"),      # Taipei
    (2, -57.85, -51.69, "S. America"),  # Falklands
    (3, 144.96, -37.81, "Oceania"),     # Melbourne
    (4, -118.24, 34.05, "N. America"),  # Los Angeles
    (5, 70.90, 34.85, "S. Asia"),       # Kunar
    (6, 97.00, 19.50, "SE Asia"),       # Moe Bye, Myanmar
    (7, 46.68, 24.71, "Middle East"),   # Riyadh
    (8, 34.78, 32.08, "Middle East"),   # Tel Aviv
    (9, 2.35, 48.86, "W. Europe"),      # Paris
    (10, -74.01, 40.71, "N. America"),  # New York (Black Friday)
    (24, 18.07, 59.33, "W. Europe"),    # Stockholm
    (28, 3.38, 6.52, "Africa"),         # Lagos
    (32, 30.52, 50.45, "E. Europe"),    # Kyiv
    (33, 172.64, -43.53, "Oceania"),    # Christchurch
]


def draw_map(d, x0, y0, x1, y1):
    """Real coastlines (Natural Earth 110m) + numbered dots at exact lat/lon."""
    mw, mh = x1 - x0, y1 - y0
    LAND = (214, 200, 160)
    LAND_OUT = (150, 138, 108)
    # graticule every 30 deg
    for lon in range(-150, 181, 30):
        gx, _ = _proj(lon, 0, x0, y0, mw, mh)
        d.line([(gx, y0 + 2), (gx, y1 - 2)], fill=(205, 196, 172), width=1)
    for lat in range(-30, 91, 30):
        _, gy = _proj(0, lat, x0, y0, mw, mh)
        d.line([(x0 + 2, gy), (x1 - 2, gy)], fill=(205, 196, 172), width=1)
    # land polygons
    for poly in LAND_POLYS:
        for ring in poly:
            pts = [_proj(lon, lat, x0, y0, mw, mh) for lon, lat in ring]
            if len(pts) >= 3:
                d.polygon(pts, fill=LAND, outline=LAND_OUT)
    # dots
    for n, lon, lat, reg in MAP_DOTS:
        cx, cy = _proj(lon, lat, x0, y0, mw, mh)
        col = REGION_COLOR[reg]
        r = 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col,
                  outline=(255, 255, 255), width=1)
        s = str(n)
        f = font(SANS_B, 8 if len(s) == 1 else 7)
        w_ = tw(d, s, f)
        d.text((cx - w_ / 2, cy - 5 if len(s) == 1 else cy - 4), s, font=f,
               fill=(255, 255, 255))


# ---------- panels ----------

def hero_panel(d, x0, y0, x1, y1, num, headline, deck, region, status, source,
               top=False, big=True):
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
    col = REGION_COLOR[region]
    tag = REGION_TAG[region]
    if big:
        ill_h = 84
        head_size, deck_size = 20, 12
    else:
        ill_h = 0
        head_size, deck_size = 15, 11
    if big:
        iw, ih = x1 - x0 - 2, ill_h
        layer, ld = _layer(iw, ih, bg=(250, 244, 228))
        ILL[num](ld, 0, 0, iw, ih)
        _paste(d._image, layer, x0 + 1, y0 + 1)
        ty = y0 + ill_h + 4
        tx = x0 + 8
        tw_ = x1 - x0 - 16
    else:
        iw = 100
        ih = y1 - y0 - 2
        layer, ld = _layer(iw, ih, bg=(250, 244, 228))
        ILL[num](ld, 0, 0, iw, ih)
        _paste(d._image, layer, x0 + 1, y0 + 1)
        ty = y0 + 6
        tx = x0 + iw + 8
        tw_ = x1 - tx - 8
    if big:
        num_badge(d, x0 + 16, y0 + 16, num, r=12)
        if top:
            rb = "TOP STORY"
            f = font(SANS_B, 11)
            rw = tw(d, rb, f) + 14
            d.rectangle([x1 - rw - 6, y0 + 6, x1 - 6, y0 + 26], fill=RED)
            d.text((x1 - rw + 1, y0 + 8), rb, font=f, fill=(255, 255, 255))
    else:
        num_badge(d, x0 + 16, y0 + 16, num, r=11)
    hf = fit(d, headline, SERIF_B, head_size, tw_, min_size=10)
    max_lines = 3 if big else 2
    lines = wrap(d, headline, hf, tw_)
    lines = lines[:max_lines]
    lh = 22 if big else 18
    y = ty
    for ln in lines:
        d.text((tx, y), ln, font=hf, fill=INK)
        y += lh
    df = font(SANS, deck_size)
    dl = wrap(d, deck, df, tw_)
    dl = dl[:2]
    y += 2
    for ln in dl:
        d.text((tx, y), ln, font=df, fill=(60, 60, 60))
        y += 14 if big else 14
    ty2 = y1 - 20
    tag_size = 10 if big else 9
    tf = font(SANS_B, tag_size)
    twg = tw(d, tag, tf) + 10
    d.rectangle([tx, ty2, tx + twg, ty2 + 14], fill=col)
    d.text((tx + 5, ty2 + 2), tag, font=tf, fill=(255, 255, 255))
    sf = font(SANS_B, tag_size)
    d.text((tx + twg + 8, ty2 + 2), status, font=sf,
           fill=GREEN if status == "CONFIRMED" else ORANGE)
    srcf = font(SANS, tag_size)
    sw = tw(d, source, srcf)
    st_end = tx + twg + 8 + tw(d, status, sf)
    if x1 - 8 - sw > st_end + 6:
        d.text((x1 - 8 - sw, ty2 + 2), source, font=srcf, fill=GREY)


def scene_panel(d, x0, y0, x1, y1, num, headline, deck, region, source):
    """Small illustrated scene panel (stories 10-13)."""
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
    col = REGION_COLOR[region]
    tag = REGION_TAG[region]
    iw = 74
    ih = y1 - y0 - 2
    layer, ld = _layer(iw, ih, bg=(250, 244, 228))
    ILL[num](ld, 0, 0, iw, ih)
    _paste(d._image, layer, x0 + 1, y0 + 1)
    num_badge(d, x0 + 14, y0 + 14, num, r=10)
    tx = x0 + iw + 8
    tw_ = x1 - tx - 8
    hf = fit(d, headline, SERIF_B, 13, tw_, min_size=9)
    lines = wrap(d, headline, hf, tw_)[:2]
    y = y0 + 6
    for ln in lines:
        d.text((tx, y), ln, font=hf, fill=INK)
        y += 15
    df = font(SANS, 10)
    dl = wrap(d, deck, df, tw_)[:2]
    y += 1
    for ln in dl:
        d.text((tx, y), ln, font=df, fill=(60, 60, 60))
        y += 12
    ty2 = y1 - 17
    tf = font(SANS_B, 8)
    twg = tw(d, tag, tf) + 8
    d.rectangle([tx, ty2, tx + twg, ty2 + 12], fill=col)
    d.text((tx + 4, ty2 + 2), tag, font=tf, fill=(255, 255, 255))
    srcf = font(SANS, 8)
    sw = tw(d, source, srcf)
    if x1 - 6 - sw > tx + twg + 6:
        d.text((x1 - 6 - sw, ty2 + 2), source, font=srcf, fill=GREY)


def utc_strip(d, x0, y0, x1, y1):
    """THE DAY IN UTC: axis 00-24h with event dots + a timed list."""
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
    lf = font(SANS_B, 11)
    d.text((x0 + 8, y0 + 5), "THE DAY IN UTC", font=lf, fill=NAVY)
    ax0, ax1 = x0 + 128, x1 - 10
    ay = y0 + 20
    d.line([(ax0, ay), (ax1, ay)], fill=NAVY, width=2)
    tf = font(SANS, 8)
    for hh in (0, 6, 12, 18, 24):
        tx = ax0 + (hh / 24.0) * (ax1 - ax0)
        d.line([(tx, ay - 3), (tx, ay + 3)], fill=NAVY, width=1)
        lab = "%02d" % hh
        lw = tw(d, lab, tf)
        d.text((tx - lw / 2, ay + 5), lab, font=tf, fill=GREY)
    for hh, lab, n in UTC_EVENTS:
        tx = ax0 + (hh / 24.0) * (ax1 - ax0)
        reg = _region_of(n)
        col = REGION_COLOR[reg]
        d.ellipse([tx - 5, ay - 5, tx + 5, ay + 5], fill=col,
                  outline=(255, 255, 255), width=1)
    # timed list under the axis
    parts = []
    for hh, lab, n in UTC_EVENTS:
        h = int(hh)
        m = int(round((hh - h) * 60))
        parts.append("%02d:%02d %s" % (h, m, lab))
    txt = "  ·  ".join(parts)
    sf = fit(d, txt, SANS, 10, (x1 - x0) - 16, min_size=8)
    center(d, y1 - 14, txt, sf, x0, x1, fill=(60, 60, 60))


def _region_of(n):
    for num, _h, _de, reg, _s, _so, _t in HEROES:
        if num == n:
            return reg
    for num, _h, _de, reg, _so in SCENES:
        if num == n:
            return reg
    for num, _t, reg in ALSO:
        if num == n:
            return reg
    return "N. America"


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
    y += 7
    # ---- UTC strip ----
    utc_strip(d, M, y, W - M, y + 44)
    y += 44 + 7
    # ---- numbers strip ----
    d.rectangle([M, y, W - M, y + 50], fill=NAVY)
    d.text((M + 10, y + 5), "THE DAY IN", font=font(SANS_B, 11), fill=(255, 255, 255))
    d.text((M + 10, y + 21), "NUMBERS", font=font(SANS_B, 11), fill=GOLD)
    cell_w = (CW - 120) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx0 = M + 120 + i * cell_w
        nf = font(SERIF_B, 22)
        nw = tw(d, num, nf)
        d.text((cx0 + (cell_w - nw) / 2, y + 5), num, font=nf, fill=(255, 255, 255))
        lf = font(SANS_B, 9)
        lw = tw(d, lab, lf)
        d.text((cx0 + (cell_w - lw) / 2, y + 31), lab, font=lf, fill=(200, 200, 200))
        if i < 5:
            d.line([(cx0 + cell_w, y + 7), (cx0 + cell_w, y + 43)], fill=(80, 100, 130), width=1)
    y += 50 + 7
    # ---- 3 large heroes ----
    gap = 11
    hw = (CW - 2 * gap) // 3
    hero_y0, hero_y1 = y, y + 186
    for i in range(3):
        num, head, deck, reg, st, src, top = HEROES[i]
        x0 = M + i * (hw + gap)
        hero_panel(d, x0, hero_y0, x0 + hw, hero_y1, num, head, deck, reg, st, src,
                   top=top, big=True)
    y = hero_y1 + 7
    # ---- 6 small heroes, 2 rows of 3 ----
    sh = 110
    for row in range(2):
        for i in range(3):
            idx = 3 + row * 3 + i
            num, head, deck, reg, st, src, top = HEROES[idx]
            x0 = M + i * (hw + gap)
            hero_panel(d, x0, y, x0 + hw, y + sh, num, head, deck, reg, st, src,
                       top=False, big=False)
        y += sh + 7
    # y is now after small heroes + gap
    # ---- 4 extra scenes row (10-13) ----
    sgap = 8
    sw = (CW - 3 * sgap) // 4
    for i, (num, head, deck, reg, src) in enumerate(SCENES):
        x0 = M + i * (sw + sgap)
        scene_panel(d, x0, y, x0 + sw, y + 82, num, head, deck, reg, src)
    y += 82 + 7
    # ---- map + ALSO ON ----
    map_y0 = y
    map_y1 = y + 196
    map_w = 300
    d.rectangle([M, map_y0, M + map_w, map_y1], fill=CARD, outline=LINE, width=1)
    mf = font(SANS_B, 12)
    center(d, map_y0 + 6, "WHERE IT HAPPENED", mf, M, M + map_w, fill=NAVY)
    draw_map(d, M + 6, map_y0 + 24, M + map_w - 6, map_y1 - 64)
    # region index legend: 2 columns x 5 rows, 9px font
    ly = map_y1 - 60
    lf = font(SANS_B, 10)
    d.text((M + 8, ly), "REGION INDEX", font=lf, fill=NAVY)
    ly += 14
    counts_l = [("N. America", 6), ("S. America", 3), ("W. Europe", 13),
                ("E. Europe", 3), ("Middle East", 8)]
    counts_r = [("Africa", 2), ("S. Asia", 1), ("E. Asia", 1),
                ("SE Asia", 2), ("Oceania", 2)]
    tf = font(SANS, 9)
    for ri in range(5):
        for ci, (reg, cnt) in enumerate(
                (counts_l[ri], counts_r[ri])):
            lx = M + 8 + ci * 148
            col = REGION_COLOR[reg]
            d.rectangle([lx, ly, lx + 8, ly + 8], fill=col)
            t = "%s %d" % (reg, cnt)
            d.text((lx + 11, ly - 1), t, font=tf, fill=INK)
        ly += 11
    # ALSO ON list (right of map) — stories 14-41, 2 columns x 14
    ax0 = M + map_w + 12
    ax1 = W - M
    af = font(SANS_B, 13)
    d.text((ax0, map_y0 + 2), "ALSO ON 28 NOVEMBER", font=af, fill=NAVY)
    hline(d, map_y0 + 22, ax0, ax1, fill=LINE, width=1)
    col_w = (ax1 - ax0 - 12) // 2
    itf = font(SANS, 10)
    itf_b = font(SANS_B, 10)
    line_h = 12
    for ci in range(2):
        cx0 = ax0 + ci * (col_w + 12)
        for ri in range(14):
            idx = ci * 14 + ri
            if idx >= len(ALSO):
                break
            n, txt, reg = ALSO[idx]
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
    y = map_y1 + 7
    # ---- DATE CHECK bar ----
    d.rectangle([M, y, W - M, y + 28], fill=(255, 248, 220), outline=LINE, width=1)
    df = fit(d, DATE_CHECK, SANS, 11, CW - 16, min_size=8)
    dl = wrap(d, DATE_CHECK, df, CW - 16)
    yy = y + 3
    for ln in dl[:2]:
        d.text((M + 8, yy), ln, font=df, fill=INK)
        yy += 13
    y += 28 + 7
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
