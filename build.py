#!/usr/bin/env python3
"""news-image-20261128 acct1 v4 — PIL builder (flat-vector, 9-hero + 4 scenes).

Draws one 1024x1024 broadsheet PNG summing up Saturday 28 November 2026.
v4 vs v3 (top-leaderboard research 29 Nov): Kunar toll updated to the
corrected figures — 10 dead, 110 hurt (AP/CNN; v3 used the early Reuters
wire 7/99, which the top entries all beat with "kills 10") — in the
headline, deck, illustration numbers, UTC strip and source tag (now
"Reuters / AP"). One story added: Myanmar jets hit Rakhine town, 9 killed
(#42, SE Asia), so 42 stories, 15 map dots (Rakhine dot at Mrauk-U).
Layout, text, facts, numbers, map and all other stories unchanged from v3.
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
    (5, "BLAST BESIDE SCHOOL KILLS 10 STUDENTS IN KUNAR",
     "Explosion at a mining depot in Asadabad injures 110.",
     "S. Asia", "CONFIRMED", "Reuters / AP", False),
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
    (42, "Myanmar jets hit Rakhine town, 9 killed", "SE Asia"),
]

NUMBERS = [
    ("42", "STORIES"),
    ("10", "REGIONS"),
    ("1.7B", "BARRELS"),
    ("5.0", "QUAKE"),
    ("$13.1B", "BLACK FRI"),
    ("7.43M", "YES VOTES"),
]

# THE DAY IN UTC: (utc_hour_float, short label, story_num)
UTC_EVENTS = [
    (5.5, "Kunar blast kills 10", 5),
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


def _star(d, cx, cy, r, fill):
    """4-point sparkle star (8 vertices, alternating radii)."""
    import math as _m
    pts = []
    for i in range(8):
        ang = _m.radians(i * 45 - 90)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * _m.cos(ang), cy + rr * _m.sin(ang)))
    d.polygon(pts, fill=fill)


def ill_taiwan(d, x0, y0, x1, y1):
    # v3: nuclear cooling towers + steam, ballot box + YES ballot,
    # Taiwan island, sun, sky/ground, "7.43M YES VOTES".
    # Top-right kept clear sky (TOP STORY ribbon overlays it).
    import math as _m
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 58], fill=(226, 238, 248))
    d.rectangle([x0, y0 + 58, x1, y1], fill=(172, 198, 140))
    sx, sy = x0 + 108, y0 + 13
    for ang in range(0, 360, 45):
        a = _m.radians(ang)
        d.line([(sx + 11 * _m.cos(a), sy + 11 * _m.sin(a)),
                (sx + 17 * _m.cos(a), sy + 17 * _m.sin(a))], fill=GOLD, width=2)
    d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=GOLD)
    tx1 = x0 + 150
    d.polygon([(tx1 - 22, y0 + 58), (tx1 + 22, y0 + 58),
               (tx1 + 14, y0 + 24), (tx1 - 14, y0 + 24)],
              fill=(236, 236, 230), outline=(150, 150, 145))
    d.ellipse([tx1 - 14, y0 + 19, tx1 + 14, y0 + 27], fill=(214, 214, 208))
    d.ellipse([tx1 - 14, y0 + 19, tx1 + 14, y0 + 23], fill=(245, 245, 240))
    for px, py, r in ((tx1 - 8, y0 + 12, 5), (tx1 + 1, y0 + 7, 6),
                      (tx1 + 9, y0 + 12, 5)):
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255))
    tx2 = x0 + 206
    d.polygon([(tx2 - 17, y0 + 58), (tx2 + 17, y0 + 58),
               (tx2 + 11, y0 + 30), (tx2 - 11, y0 + 30)],
              fill=(222, 222, 216), outline=(150, 150, 145))
    d.ellipse([tx2 - 11, y0 + 26, tx2 + 11, y0 + 33], fill=(206, 206, 200))
    for px, py, r in ((tx2 - 6, y0 + 19, 4), (tx2 + 2, y0 + 15, 5),
                      (tx2 + 8, y0 + 19, 4)):
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255))
    bx0, bx1 = x0 + 42, x0 + 94
    d.rectangle([bx0, y0 + 36, bx1, y0 + 58], fill=NAVY, outline=INK, width=1)
    d.rectangle([bx0 - 4, y0 + 29, bx1 + 4, y0 + 37], fill=RED)
    d.rectangle([x0 + 58, y0 + 10, x0 + 80, y0 + 31], fill=(255, 255, 255),
                outline=INK, width=1)
    d.line([(x0 + 62, y0 + 21), (x0 + 67, y0 + 27), (x0 + 77, y0 + 13)],
           fill=GREEN, width=3)
    d.polygon([(x0 + 100, y0 + 70), (x0 + 108, y0 + 62), (x0 + 120, y0 + 64),
               (x0 + 124, y0 + 72), (x0 + 114, y0 + 78), (x0 + 104, y0 + 76)],
              fill=(31, 110, 64))
    d.ellipse([x0 + 109, y0 + 66, x0 + 113, y0 + 70], fill=RED)
    d.text((x0 + 238, y0 + 60), "7.43M", font=font(SANS_B, 16), fill=NAVY)
    d.text((x0 + 238, y0 + 76), "YES VOTES", font=font(SANS_B, 7), fill=(60, 60, 60))


def ill_itlos(d, x0, y0, x1, y1):
    # v3: offshore oil rig (legs, deck, striped derrick, crane) on a
    # wavy sea, oil drop, oil barrel, courthouse, sun glint, "1.7B".
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 46], fill=(224, 235, 245))
    d.rectangle([x0, y0 + 46, x1, y1], fill=(58, 110, 150))
    d.ellipse([x0 + 30, y0 + 8, x0 + 46, y0 + 24], fill=(255, 236, 170))
    for yy in (y0 + 54, y0 + 64, y0 + 74):
        for xx in range(x0 + 4, x1 - 4, 24):
            d.arc([xx, yy - 5, xx + 22, yy + 5], 180, 360,
                  fill=(200, 225, 240), width=2)
    d.line([(x0 + 70, y0 + 40), (x0 + 60, y0 + 78)], fill=(40, 40, 45), width=4)
    d.line([(x0 + 140, y0 + 40), (x0 + 150, y0 + 78)], fill=(40, 40, 45), width=4)
    d.line([(x0 + 70, y0 + 58), (x0 + 140, y0 + 58)], fill=(40, 40, 45), width=3)
    d.rectangle([x0 + 58, y0 + 32, x0 + 152, y0 + 42], fill=(40, 40, 45))
    d.rectangle([x0 + 58, y0 + 32, x0 + 152, y0 + 36], fill=(70, 70, 78))
    d.polygon([(x0 + 96, y0 + 32), (x0 + 118, y0 + 32),
               (x0 + 112, y0 + 6), (x0 + 102, y0 + 6)], fill=(200, 60, 50))
    d.line([(x0 + 98, y0 + 26), (x0 + 116, y0 + 26)], fill=(255, 255, 255), width=2)
    d.line([(x0 + 100, y0 + 18), (x0 + 114, y0 + 18)], fill=(255, 255, 255), width=2)
    d.polygon([(x0 + 102, y0 + 6), (x0 + 112, y0 + 6), (x0 + 107, y0 + 0)],
              fill=GOLD)
    d.line([(x0 + 118, y0 + 32), (x0 + 150, y0 + 16)], fill=(40, 40, 45), width=3)
    d.line([(x0 + 150, y0 + 16), (x0 + 150, y0 + 26)], fill=(40, 40, 45), width=2)
    d.rectangle([x0 + 146, y0 + 26, x0 + 154, y0 + 32], fill=GOLD)
    ox, oy = x0 + 182, y0 + 22
    d.polygon([(ox, oy - 14), (ox + 11, oy + 5), (ox - 11, oy + 5)], fill=INK)
    d.ellipse([ox - 11, oy - 2, ox + 11, oy + 16], fill=INK)
    d.ellipse([ox - 4, oy + 3, ox - 1, oy + 9], fill=(255, 255, 255))
    d.rectangle([x0 + 200, y0 + 52, x0 + 226, y0 + 76], fill=(140, 24, 20))
    d.ellipse([x0 + 200, y0 + 48, x0 + 226, y0 + 56], fill=(178, 34, 28))
    d.line([(x0 + 200, y0 + 60), (x0 + 226, y0 + 60)], fill=(90, 15, 12), width=2)
    d.line([(x0 + 200, y0 + 68), (x0 + 226, y0 + 68)], fill=(90, 15, 12), width=2)
    d.polygon([(x0 + 262, y0 + 20), (x0 + 308, y0 + 20), (x0 + 285, y0 + 6)],
              fill=(255, 255, 255), outline=NAVY)
    for cx in (268, 280, 292, 302):
        d.rectangle([cx, y0 + 20, cx + 4, y0 + 32], fill=(255, 255, 255))
    d.rectangle([x0 + 262, y0 + 32, x0 + 308, y0 + 36], fill=(255, 255, 255))
    # key number in the sky, above its barrel (clean background)
    d.text((x0 + 200, y0 + 10), "1.7B", font=font(SANS_B, 16), fill=NAVY)
    d.text((x0 + 200, y0 + 26), "BARRELS", font=font(SANS_B, 7), fill=(60, 60, 60))


def ill_victoria(d, x0, y0, x1, y1):
    # v3: parliament (dome + flag + columns + door), ballot box + YES
    # ballot, sun, stars, "48/88" and a FIRST WOMAN PREMIER ribbon.
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 52], fill=(234, 238, 245))
    d.rectangle([x0, y0 + 52, x1, y1], fill=(196, 204, 188))
    d.ellipse([x0 + 44, y0 + 8, x0 + 60, y0 + 24], fill=GOLD)
    for sx, sy in ((x0 + 78, y0 + 10), (x0 + 96, y0 + 22), (x0 + 300, y0 + 28)):
        _star(d, sx, sy, 5, RED)
    d.rectangle([x0 + 104, y0 + 40, x0 + 208, y0 + 64], fill=NAVY_L)
    for cx in (114, 134, 154, 174, 194):
        d.rectangle([cx, y0 + 44, cx + 7, y0 + 60], fill=(255, 255, 255))
    d.rectangle([x0 + 104, y0 + 64, x0 + 208, y0 + 68], fill=NAVY)
    d.pieslice([x0 + 122, y0 + 6, x0 + 190, y0 + 44], 180, 360, fill=NAVY)
    d.rectangle([x0 + 154, y0 + 0, x0 + 158, y0 + 8], fill=GOLD)
    d.polygon([(x0 + 158, y0 + 0), (x0 + 170, y0 + 4), (x0 + 158, y0 + 8)],
              fill=RED)
    d.rectangle([x0 + 150, y0 + 54, x0 + 162, y0 + 64], fill=(20, 20, 26))
    d.rectangle([x0 + 228, y0 + 40, x0 + 276, y0 + 60], fill=NAVY, outline=INK, width=1)
    d.rectangle([x0 + 224, y0 + 34, x0 + 280, y0 + 41], fill=RED)
    d.rectangle([x0 + 242, y0 + 20, x0 + 262, y0 + 35], fill=(255, 255, 255),
                outline=INK, width=1)
    d.line([(x0 + 246, y0 + 26), (x0 + 250, y0 + 31), (x0 + 259, y0 + 21)],
           fill=GREEN, width=3)
    d.rectangle([x0 + 210, y0 + 4, x0 + 312, y0 + 17], fill=RED)
    d.text((x0 + 212, y0 + 6), "FIRST WOMAN PREMIER", font=font(SANS_B, 7),
           fill=(255, 255, 255))
    d.text((x0 + 264, y0 + 64), "48/88", font=font(SANS_B, 14), fill=NAVY)


def ill_quake(d, x0, y0, x1, y1):
    # v3: 3 cracked towers with lit windows, ground crack, seismograph
    # zigzag, big "M5.0". (Layer 100x108.)
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 70], fill=(230, 238, 245))
    d.rectangle([x0, y0 + 70, x1, y1], fill=(178, 172, 158))
    pts = [(x0 + 32, y0 + 10)]
    for i in range(9):
        pts.append((x0 + 32 + i * 7, y0 + 10 + (13 if i % 2 == 0 else -5)))
    d.line(pts, fill=RED, width=2)
    d.rectangle([x0 + 8, y0 + 32, x0 + 30, y0 + 70], fill=NAVY)
    d.polygon([(x0 + 38, y0 + 70), (x0 + 38, y0 + 24), (x0 + 60, y0 + 28),
               (x0 + 60, y0 + 70)], fill=NAVY_L)
    d.rectangle([x0 + 66, y0 + 44, x0 + 88, y0 + 70], fill=RED_D)
    for bx, by in ((12, 40), (20, 40), (12, 52), (20, 52),
                   (44, 34), (52, 34), (44, 48), (52, 48),
                   (70, 50), (78, 50), (70, 60), (78, 60)):
        d.rectangle([x0 + bx, y0 + by, x0 + bx + 6, y0 + by + 6],
                    fill=(255, 220, 120))
    d.line([(x0 + 46, y0 + 30), (x0 + 50, y0 + 44), (x0 + 46, y0 + 56),
            (x0 + 52, y0 + 70)], fill=INK, width=2)
    d.line([(x0 + 30, y0 + 70), (x0 + 42, y0 + 82), (x0 + 34, y0 + 92),
            (x0 + 48, y1 - 4)], fill=INK, width=2)
    d.text((x0 + 54, y0 + 88), "M5.0", font=font(SANS_B, 15), fill=INK)


def ill_kunar(d, x0, y0, x1, y1):
    # v3: schoolhouse (roof, door, windows, flag), explosion starburst
    # + debris, big "7" and "99" with caption. (Layer 100x108.)
    import math as _m
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 62], fill=(232, 240, 248))
    d.rectangle([x0, y0 + 62, x1, y1], fill=(190, 184, 158))
    d.rectangle([x0 + 14, y0 + 42, x0 + 56, y0 + 72], fill=NAVY_L)
    d.polygon([(x0 + 10, y0 + 42), (x0 + 60, y0 + 42), (x0 + 35, y0 + 24)],
              fill=RED_D)
    d.rectangle([x0 + 31, y0 + 56, x0 + 39, y0 + 72], fill=(255, 255, 255))
    d.rectangle([x0 + 18, y0 + 48, x0 + 26, y0 + 56], fill=(255, 220, 120))
    d.rectangle([x0 + 44, y0 + 48, x0 + 52, y0 + 56], fill=(255, 220, 120))
    d.line([(x0 + 35, y0 + 24), (x0 + 35, y0 + 12)], fill=INK, width=2)
    d.polygon([(x0 + 35, y0 + 12), (x0 + 47, y0 + 15), (x0 + 35, y0 + 18)],
              fill=RED)
    bx, by = x0 + 78, y0 + 28
    for ang in range(0, 360, 30):
        a = _m.radians(ang)
        d.line([(bx + 7 * _m.cos(a), by + 7 * _m.sin(a)),
                (bx + 22 * _m.cos(a), by + 22 * _m.sin(a))], fill=ORANGE, width=3)
    d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=GOLD)
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=RED)
    for px, py in ((x0 + 64, y0 + 52), (x0 + 92, y0 + 46),
                   (x0 + 70, y0 + 62), (x0 + 88, y0 + 64)):
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=INK)
    # v4: updated toll 10 dead / 110 hurt (AP/CNN; v3 said 7/99, the
    # early Reuters wire). Numbers stacked vertically so "10" and "110"
    # never collide with their captions in the 100px layer.
    d.text((x0 + 68, y0 + 58), "10", font=font(SANS_B, 20), fill=RED)
    d.text((x0 + 70, y0 + 78), "dead", font=font(SANS_B, 7), fill=INK)
    d.text((x0 + 66, y0 + 86), "110", font=font(SANS_B, 13), fill=ORANGE)
    d.text((x0 + 68, y0 + 99), "hurt", font=font(SANS_B, 7), fill=INK)


def ill_wedding(d, x0, y0, x1, y1):
    # v3: wedding hall (arched roof, door, windows), two interlocked
    # gold rings, flowers, explosion burst, "21" and "5 kids".
    import math as _m
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 64], fill=(238, 234, 226))
    d.rectangle([x0, y0 + 64, x1, y1], fill=(188, 182, 158))
    d.rectangle([x0 + 12, y0 + 44, x0 + 62, y0 + 72], fill=(250, 244, 228),
                outline=NAVY)
    d.pieslice([x0 + 12, y0 + 28, x0 + 62, y0 + 60], 180, 360, fill=NAVY)
    d.rectangle([x0 + 32, y0 + 58, x0 + 42, y0 + 72], fill=NAVY)
    d.rectangle([x0 + 18, y0 + 50, x0 + 24, y0 + 58], fill=(255, 220, 120))
    d.rectangle([x0 + 50, y0 + 50, x0 + 56, y0 + 58], fill=(255, 220, 120))
    d.ellipse([x0 + 24, y0 + 74, x0 + 46, y0 + 96], outline=GOLD, width=4)
    d.ellipse([x0 + 40, y0 + 74, x0 + 62, y0 + 96], outline=GOLD, width=4)
    for px, py, col in ((x0 + 14, y0 + 74, RED), (x0 + 60, y0 + 74, ROSE),
                        (x0 + 20, y0 + 78, GOLD), (x0 + 56, y0 + 78, PURPLE)):
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
    bx, by = x0 + 80, y0 + 26
    for ang in range(0, 360, 45):
        a = _m.radians(ang)
        d.line([(bx + 5 * _m.cos(a), by + 5 * _m.sin(a)),
                (bx + 17 * _m.cos(a), by + 17 * _m.sin(a))], fill=RED, width=3)
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=ORANGE)
    d.text((x0 + 64, y0 + 68), "21", font=font(SANS_B, 20), fill=RED)
    d.text((x0 + 64, y0 + 90), "5", font=font(SANS_B, 13), fill=ORANGE)
    d.text((x0 + 78, y0 + 94), "kids", font=font(SANS_B, 7), fill=INK)


def ill_saudi(d, x0, y0, x1, y1):
    # v3: night sky (stars, crescent moon), Riyadh skyline (Kingdom
    # Centre arch tower, Al Faisaliah globe, blocks, lit windows),
    # Patriot interceptor + smoke trail, 2 incoming missiles, shield.
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 64], fill=(16, 28, 52))
    d.rectangle([x0, y0 + 64, x1, y1], fill=(40, 44, 52))
    for px, py in ((x0 + 40, y0 + 8), (x0 + 58, y0 + 14),
                   (x0 + 88, y0 + 10), (x0 + 70, y0 + 6)):
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(255, 255, 255))
    d.ellipse([x0 + 78, y0 + 6, x0 + 92, y0 + 20], fill=GOLD)
    d.ellipse([x0 + 82, y0 + 4, x0 + 94, y0 + 18], fill=(16, 28, 52))
    d.rectangle([x0 + 10, y0 + 30, x0 + 26, y0 + 64], fill=(90, 100, 120))
    d.ellipse([x0 + 12, y0 + 32, x0 + 24, y0 + 44], fill=(16, 28, 52))
    d.rectangle([x0 + 30, y0 + 38, x0 + 42, y0 + 64], fill=(70, 80, 100))
    d.ellipse([x0 + 31, y0 + 32, x0 + 41, y0 + 42], fill=GOLD)
    d.rectangle([x0 + 46, y0 + 44, x0 + 60, y0 + 64], fill=(90, 100, 120))
    d.rectangle([x0 + 64, y0 + 40, x0 + 78, y0 + 64], fill=(70, 80, 100))
    for bx, by in ((14, 48), (20, 48), (14, 56), (34, 48), (50, 52), (68, 50)):
        d.rectangle([x0 + bx, y0 + by, x0 + bx + 4, y0 + by + 5],
                    fill=(255, 220, 120))
    mx, my = x0 + 58, y0 + 34
    d.line([(x0 + 30, y0 + 58), (mx - 8, my + 6)], fill=(220, 220, 220), width=2)
    for px, py, r in ((x0 + 36, y0 + 54, 3), (x0 + 44, y0 + 48, 4),
                      (x0 + 50, y0 + 42, 3)):
        d.ellipse([px - r, py - r, px + r, py + r], fill=(200, 200, 200))
    d.polygon([(mx, my - 10), (mx + 7, my + 2), (mx + 3, my + 12),
               (mx - 3, my + 12), (mx - 7, my + 2)], fill=(255, 255, 255))
    d.polygon([(mx - 7, my + 2), (mx - 12, my + 8), (mx - 7, my + 6)], fill=RED)
    d.polygon([(mx + 7, my + 2), (mx + 12, my + 8), (mx + 7, my + 6)], fill=RED)
    d.line([(mx - 2, my + 12), (mx - 4, my + 18)], fill=ORANGE, width=2)
    d.line([(mx + 2, my + 12), (mx + 4, my + 18)], fill=ORANGE, width=2)
    d.ellipse([x0 + 88, y0 + 30, x0 + 92, y0 + 34], fill=RED)
    d.line([(x0 + 90, y0 + 34), (x0 + 84, y0 + 42)], fill=RED, width=2)
    d.ellipse([x0 + 94, y0 + 44, x0 + 97, y0 + 47], fill=RED)
    d.line([(x0 + 95, y0 + 47), (x0 + 90, y0 + 54)], fill=RED, width=2)
    sx, sy = x0 + 84, y0 + 84
    d.polygon([(sx - 12, sy - 10), (sx + 12, sy - 10), (sx + 12, sy + 2),
               (sx, sy + 12), (sx - 12, sy + 2)], fill=BLUE)
    d.polygon([(sx - 8, sy - 6), (sx + 8, sy - 6), (sx + 8, sy + 0),
               (sx, sy + 7), (sx - 8, sy + 0)], fill=(255, 255, 255))
    d.line([(sx - 4, sy), (sx, sy + 4), (sx + 6, sy - 4)], fill=GREEN, width=2)


def ill_netanyahu(d, x0, y0, x1, y1):
    # v3: Knesset (dome, flag, columns), Israeli flag (Star of David),
    # two figures (navy + red) shaking hands over a podium.
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 60], fill=(232, 238, 246))
    d.rectangle([x0, y0 + 60, x1, y1], fill=(198, 196, 182))
    d.rectangle([x0 + 18, y0 + 24, x0 + 72, y0 + 48], fill=NAVY_L)
    d.pieslice([x0 + 36, y0 + 10, x0 + 56, y0 + 28], 180, 360, fill=NAVY)
    for cx in (24, 36, 48, 60):
        d.rectangle([cx, y0 + 28, cx + 5, y0 + 44], fill=(255, 255, 255))
    d.rectangle([x0 + 18, y0 + 48, x0 + 72, y0 + 52], fill=NAVY)
    d.line([(x0 + 90, y0 + 8), (x0 + 90, y0 + 32)], fill=INK, width=2)
    d.rectangle([x0 + 64, y0 + 8, x0 + 90, y0 + 22], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([x0 + 64, y0 + 10, x0 + 90, y0 + 13], fill=BLUE)
    d.rectangle([x0 + 64, y0 + 17, x0 + 90, y0 + 20], fill=BLUE)
    d.polygon([(x0 + 77, y0 + 11), (x0 + 81, y0 + 19), (x0 + 73, y0 + 19)],
              fill=BLUE)
    d.polygon([(x0 + 77, y0 + 19), (x0 + 81, y0 + 11), (x0 + 73, y0 + 11)],
              fill=BLUE)
    for fx, col in ((x0 + 34, NAVY), (x0 + 66, RED_D)):
        d.ellipse([fx - 8, y0 + 56, fx + 8, y0 + 72], fill=col)
        d.polygon([(fx - 11, y0 + 92), (fx + 11, y0 + 92),
                   (fx + 8, y0 + 72), (fx - 8, y0 + 72)], fill=col)
    d.line([(x0 + 44, y0 + 82), (x0 + 56, y0 + 82)], fill=GOLD, width=3)
    d.ellipse([x0 + 48, y0 + 80, x0 + 52, y0 + 84], fill=GOLD)
    d.rectangle([x0 + 38, y0 + 92, x0 + 62, y1 - 4], fill=NAVY_L)
    d.rectangle([x0 + 38, y0 + 92, x0 + 62, y0 + 96], fill=NAVY)
    d.line([(x0 + 44, y0 + 92), (x0 + 40, y0 + 84)], fill=INK, width=2)
    d.ellipse([x0 + 38, y0 + 82, x0 + 42, y0 + 86], fill=INK)


def ill_france(d, x0, y0, x1, y1):
    # v3: Eiffel tower (right, spire + crossbars), crowd (left, two
    # rows, placards), red "44,500" banner + "Paris 12,500" caption.
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 66], fill=(235, 240, 248))
    d.rectangle([x0, y0 + 66, x1, y1], fill=(188, 186, 172))
    cx = x0 + 76
    d.polygon([(cx - 18, y0 + 66), (cx - 6, y0 + 14), (cx + 6, y0 + 14),
               (cx + 18, y0 + 66)], fill=NAVY)
    d.line([(cx - 13, y0 + 46), (cx + 13, y0 + 46)], fill=(200, 210, 225), width=3)
    d.line([(cx - 9, y0 + 30), (cx + 9, y0 + 30)], fill=(200, 210, 225), width=3)
    d.line([(cx - 2, y0 + 14), (cx + 2, y0 + 6)], fill=NAVY, width=3)
    d.ellipse([cx - 3, y0 + 4, cx + 3, y0 + 10], fill=GOLD)
    d.rectangle([x0 + 28, y0 + 8, x0 + 72, y0 + 22], fill=RED)
    d.text((x0 + 30, y0 + 11), "44,500", font=font(SANS_B, 10),
           fill=(255, 255, 255))
    d.text((x0 + 8, y0 + 100), "Paris 12,500", font=font(SANS, 7),
           fill=(80, 80, 80))
    for i, (px, col) in enumerate(((8, RED), (20, BLUE), (32, GOLD),
                                   (44, ORANGE), (14, GREEN), (26, PURPLE),
                                   (38, TEAL))):
        py = y0 + 62 if i < 4 else y0 + 70
        d.ellipse([x0 + px, py, x0 + px + 10, py + 10], fill=col)
        d.pieslice([x0 + px - 2, py + 10, x0 + px + 12, py + 24], 180, 360,
                   fill=col)
    d.line([(x0 + 20, y0 + 62), (x0 + 20, y0 + 50)], fill=INK, width=2)
    d.rectangle([x0 + 12, y0 + 42, x0 + 28, y0 + 50], fill=(255, 255, 255),
                outline=INK, width=1)
    d.line([(x0 + 42, y0 + 64), (x0 + 42, y0 + 54)], fill=INK, width=2)
    d.rectangle([x0 + 34, y0 + 46, x0 + 50, y0 + 54], fill=(255, 255, 255),
                outline=INK, width=1)


def ill_blackfriday(d, x0, y0, x1, y1):
    # v3: laptop with cart on screen, 2 shopping bags, rising bar
    # chart, "$13.1B". (Layer 74x80.)
    w, h = x1 - x0, y1 - y0
    bx0, by1 = x0 + 6, y0 + 62
    for dx, bh, col in ((0, 14, NAVY_L), (12, 22, NAVY_L),
                        (24, 32, NAVY_L), (36, 44, RED)):
        d.rectangle([bx0 + dx, by1 - bh, bx0 + dx + 9, by1], fill=col)
    d.rectangle([x0 + 34, y0 + 10, x0 + 68, y0 + 32], fill=NAVY)
    d.rectangle([x0 + 36, y0 + 12, x0 + 66, y0 + 30], fill=(255, 255, 255))
    d.rectangle([x0 + 42, y0 + 18, x0 + 60, y0 + 26], fill=NAVY_L)
    d.line([(x0 + 44, y0 + 18), (x0 + 42, y0 + 14)], fill=NAVY_L, width=2)
    d.ellipse([x0 + 46, y0 + 27, x0 + 49, y0 + 30], fill=NAVY)
    d.ellipse([x0 + 55, y0 + 27, x0 + 58, y0 + 30], fill=NAVY)
    d.rectangle([x0 + 30, y0 + 32, x0 + 72, y0 + 36], fill=(60, 60, 66))
    d.polygon([(x0 + 8, y0 + 44), (x0 + 26, y0 + 44),
               (x0 + 23, y0 + 64), (x0 + 11, y0 + 64)], fill=GOLD)
    d.arc([x0 + 13, y0 + 36, x0 + 21, y0 + 48], 180, 360, fill=INK, width=2)
    d.polygon([(x0 + 30, y0 + 48), (x0 + 46, y0 + 48),
               (x0 + 43, y0 + 66), (x0 + 33, y0 + 66)], fill=RED)
    d.arc([x0 + 34, y0 + 41, x0 + 42, y0 + 51], 180, 360, fill=INK, width=2)
    d.text((x0 + 34, y0 + 67), "$13.1B", font=font(SANS_B, 10), fill=RED)


def ill_macys(d, x0, y0, x1, y1):
    # v3: big round balloon + star balloon + small balloon, strings,
    # confetti, crowd dots on the street, "100th". (Layer 74x80.)
    import math as _m
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 56], fill=(235, 240, 250))
    d.rectangle([x0, y0 + 56, x1, y1], fill=(150, 148, 140))
    cx, cy = x0 + 40, y0 + 30
    d.ellipse([cx - 18, cy - 20, cx + 18, cy + 14], fill=RED)
    d.ellipse([cx - 8, cy - 12, cx + 1, cy - 1], fill=(255, 150, 150))
    d.line([(cx - 4, cy + 14), (cx - 8, cy + 30)], fill=INK, width=2)
    d.line([(cx + 4, cy + 14), (cx + 8, cy + 30)], fill=INK, width=2)
    sx, sy = x0 + 60, y0 + 16
    star = []
    for i in range(10):
        ang = _m.radians(i * 36 - 90)
        r = 11 if i % 2 == 0 else 5
        star.append((sx + r * _m.cos(ang), sy + r * _m.sin(ang)))
    d.polygon(star, fill=GOLD)
    d.line([(sx, sy + 11), (sx, sy + 26)], fill=INK, width=2)
    d.ellipse([x0 + 8, y0 + 42, x0 + 20, y0 + 56], fill=BLUE)
    d.line([(x0 + 14, y0 + 56), (x0 + 14, y0 + 62)], fill=INK, width=2)
    for px, py, col in ((x0 + 6, y0 + 38, GREEN), (x0 + 26, y0 + 8, PURPLE),
                        (x0 + 66, y0 + 40, ORANGE), (x0 + 28, y0 + 52, BLUE),
                        (x0 + 58, y0 + 50, GREEN)):
        d.rectangle([px, py, px + 5, py + 3], fill=col)
    for px, col in ((x0 + 12, NAVY), (x0 + 24, RED_D),
                    (x0 + 48, NAVY), (x0 + 60, BLUE)):
        d.ellipse([px, y0 + 58, px + 6, y0 + 64], fill=col)
    d.text((x0 + 8, y0 + 66), "100th", font=font(SANS_B, 12), fill=NAVY)


def ill_daviscup(d, x0, y0, x1, y1):
    # v3: perspective tennis court + net, player with racket, gold
    # trophy, ball, "2-0". (Layer 74x80.)
    w, h = x1 - x0, y1 - y0
    cx = x0 + 37
    d.polygon([(cx - 30, y0 + 58), (cx + 30, y0 + 58),
               (cx + 18, y0 + 26), (cx - 18, y0 + 26)], fill=TEAL)
    d.line([(cx - 30, y0 + 58), (cx + 30, y0 + 58)], fill=(255, 255, 255), width=2)
    d.line([(cx - 18, y0 + 26), (cx + 18, y0 + 26)], fill=(255, 255, 255), width=2)
    d.line([(cx, y0 + 26), (cx, y0 + 58)], fill=(255, 255, 255), width=2)
    d.rectangle([cx - 24, y0 + 40, cx + 24, y0 + 43], fill=INK)
    d.ellipse([x0 + 10, y0 + 30, x0 + 20, y0 + 40], fill=NAVY)
    d.polygon([(x0 + 8, y0 + 58), (x0 + 22, y0 + 58),
               (x0 + 19, y0 + 40), (x0 + 11, y0 + 40)], fill=RED_D)
    d.ellipse([x0 + 2, y0 + 34, x0 + 16, y0 + 48], outline=RED, width=3)
    d.line([(x0 + 14, y0 + 48), (x0 + 20, y0 + 58)], fill=RED, width=3)
    tx, ty = x0 + 60, y0 + 12
    d.polygon([(tx - 8, ty), (tx + 8, ty), (tx + 5, ty + 12), (tx - 5, ty + 12)],
              fill=GOLD)
    d.rectangle([tx - 2, ty + 12, tx + 2, ty + 18], fill=GOLD)
    d.rectangle([tx - 7, ty + 18, tx + 7, ty + 22], fill=GOLD)
    d.arc([tx - 12, ty - 2, tx - 6, ty + 8], 90, 270, fill=GOLD, width=2)
    d.arc([tx + 6, ty - 2, tx + 12, ty + 8], 270, 90, fill=GOLD, width=2)
    bx, by = x0 + 62, y0 + 34
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(190, 220, 60))
    d.arc([bx - 7, by - 7, bx + 7, by + 7], 300, 60, fill=(255, 255, 255), width=2)
    d.text((x0 + 8, y0 + 62), "2-0", font=font(SANS_B, 13), fill=INK)


def ill_qatar(d, x0, y0, x1, y1):
    # v3: F1 car (rear wing, sidepod, halo, helmet, wheels with hubs),
    # chequered flag, speed lines, track, "1:21.695". (Layer 74x80.)
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + 40], fill=(240, 242, 248))
    d.rectangle([x0, y0 + 40, x1, y1], fill=(58, 58, 64))
    d.line([(x0 + 4, y0 + 42), (x1 - 4, y0 + 42)], fill=(255, 255, 255), width=2)
    fx, fy = x0 + 56, y0 + 6
    for i in range(3):
        for j in range(3):
            col = INK if (i + j) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + i * 6, fy + j * 6, fx + i * 6 + 6, fy + j * 6 + 6],
                        fill=col, outline=INK, width=1)
    d.line([(fx, fy + 18), (fx, fy + 34)], fill=INK, width=2)
    for yy in (y0 + 30, y0 + 36):
        d.line([(x0 + 4, yy), (x0 + 20, yy)], fill=SEA, width=3)
    cx, cy = x0 + 40, y0 + 48
    d.rectangle([cx - 30, cy - 14, cx - 20, cy + 2], fill=RED)
    d.rectangle([cx - 30, cy - 14, cx - 20, cy - 11], fill=(255, 255, 255))
    d.polygon([(cx - 20, cy - 2), (cx + 16, cy - 8), (cx + 28, cy - 2),
               (cx + 16, cy + 2), (cx - 20, cy + 2)], fill=NAVY)
    d.rectangle([cx + 28, cy - 2, cx + 34, cy + 4], fill=RED)
    d.rectangle([cx + 30, cy + 4, cx + 36, cy + 6], fill=RED)
    d.arc([cx - 4, cy - 12, cx + 10, cy - 2], 180, 360, fill=INK, width=2)
    d.ellipse([cx - 2, cy - 12, cx + 8, cy - 4], fill=GOLD)
    for wx in (cx - 14, cx + 20):
        d.ellipse([wx - 8, cy - 2, wx + 8, cy + 12], fill=INK)
        d.ellipse([wx - 3, cy + 2, wx + 3, cy + 8], fill=GREY)
        d.line([(wx - 6, cy + 5), (wx + 6, cy + 5)], fill=GREY, width=1)
    d.text((x0 + 6, y0 + 68), "1:21.695", font=font(SANS_B, 10),
           fill=(255, 255, 255))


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
# with _proj. 15 dots: all 9 heroes + 6 more, covering all 10 regions.
# The other 8 supplied coordinates (Toronto, Madrid, London, Manchester,
# Bologna, Twickenham, Gaza, Lusail) sit within 5 px of another dot on
# this map scale, so dotting them would make the numbers unreadable;
# those stories are in the ALSO ON list and their cities sit under the
# neighbouring dot (e.g. Gaza under Tel Aviv, Lusail under Riyadh).
# NOTE: dot 42 (Mrauk-U, Rakhine) sits ~3 px from dot 6 (Moe Bye) — both
# in Myanmar, both SE Asia. It is drawn BEFORE dot 6 so dot 6 stays on
# top with a readable "6", and its own number is drawn below the merged
# blob in the region colour (see draw_map).
MAP_DOTS = [
    (1, 121.56, 25.03, "E. Asia"),      # Taipei
    (2, -57.85, -51.69, "S. America"),  # Falklands
    (3, 144.96, -37.81, "Oceania"),     # Melbourne
    (4, -118.24, 34.05, "N. America"),  # Los Angeles
    (5, 70.90, 34.85, "S. Asia"),       # Kunar
    (42, 93.20, 20.60, "SE Asia"),      # Mrauk-U, Rakhine (drawn before 6)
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
        if n == 42:
            # Mrauk-U sits ~3 px from Moe Bye (dot 6); dot 6 is drawn
            # after it, so this number sits below the merged blob in the
            # region colour (white would vanish on the pale land).
            d.text((cx - 8 - w_ / 2, cy + 9), s, font=f, fill=col)
        else:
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
                ("SE Asia", 3), ("Oceania", 2)]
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
    # ALSO ON list (right of map) — stories 14-42, 2 columns.
    # v4: 29 items, so col 0 takes 15 rows and col 1 takes 14; leading
    # tightened to 11 px so the 15th row still ends inside the map band.
    ax0 = M + map_w + 12
    ax1 = W - M
    af = font(SANS_B, 13)
    d.text((ax0, map_y0 + 2), "ALSO ON 28 NOVEMBER", font=af, fill=NAVY)
    hline(d, map_y0 + 22, ax0, ax1, fill=LINE, width=1)
    col_w = (ax1 - ax0 - 12) // 2
    itf = font(SANS, 10)
    itf_b = font(SANS_B, 10)
    line_h = 11
    cols = [ALSO[:15], ALSO[15:]]
    for ci in range(2):
        cx0 = ax0 + ci * (col_w + 12)
        for ri, (n, txt, reg) in enumerate(cols[ci]):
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
