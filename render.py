#!/usr/bin/env python3
"""Render the one-page world news broadsheet for 5 December 2026.

Reads sources.json in this folder and paints entry.png, a single
1024 by 1024 page on cream paper. Every scene is a small vector
drawing made here by the program; nothing is a photograph. The
layout follows the locked format: black masthead, region strip,
markets ticker, UTC timeline, three numbered features, a ten-card
grid, the numbers strip, a real landmass map with red pins, two
columns of briefs, and a red-framed DATE CHECK footer.

Usage:
    python3 render.py            # paint entry.png
    python3 render.py --report   # paint, then print an audit report
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
PAPER = (250, 244, 224)
PAPER_EDGE = (214, 200, 160)
INK = (26, 22, 18)
BLACK = (12, 12, 12)
WHITE = (255, 255, 255)
RED = (200, 30, 30)
RED_DARK = (150, 20, 20)
GOLD = (212, 175, 55)
NAVY = (18, 32, 62)
TEAL = (14, 116, 144)
GREY = (110, 104, 92)
LIGHT_GREY = (228, 220, 196)
GREEN = (22, 120, 60)
SEA = (168, 208, 224)
SKY = (190, 220, 240)
SAND = (232, 214, 170)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    """Load a TrueType font at the requested size."""
    return ImageFont.truetype(path, size)


def hexcol(h):
    """Turn a #rrggbb string into an RGB tuple."""
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def load_data():
    """Load the edition data from sources.json next to this file."""
    with open(os.path.join(HERE, "sources.json"), encoding="utf-8") as fh:
        return json.load(fh)


def text_w(draw, text, fnt):
    """Pixel width of a string in a font."""
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, width):
    """Wrap text to a pixel width, returning a list of lines."""
    words = text.split()
    if not words:
        return [""]
    lines = []
    cur = words[0]
    for word in words[1:]:
        trial = cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def fit_line(draw, text, fnt, width):
    """Shorten text at a word boundary with an ellipsis to fit width."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    words = text.split()
    out = ""
    for word in words:
        trial = (out + " " + word).strip()
        if draw.textlength(trial + "...", font=fnt) <= width:
            out = trial
        else:
            break
    return (out + "...") if out else "..."


def draw_text(draw, xy, text, fnt, fill=INK, anchor="la"):
    """Draw text with a font, defaulting to left-top anchoring."""
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


# ------------------------------------------------------- landmass dataset
# Coarse lon/lat outlines for the filled continents, hand-plotted for
# this page. Equirectangular projection; land is filled, never traced
# from a photograph or a tile.
LAND = {
    "north_america": [
        (-168, 66), (-165, 60), (-158, 58), (-152, 60), (-145, 60),
        (-140, 60), (-135, 58), (-130, 54), (-125, 49), (-124, 42),
        (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16),
        (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-77, 7),
        (-79, 9), (-82, 10), (-84, 13), (-87, 15), (-88, 18), (-90, 21),
        (-91, 19), (-94, 19), (-97, 22), (-97, 26), (-93, 30),
        (-89, 30), (-84, 30), (-81, 26), (-80, 32), (-76, 35),
        (-74, 40), (-70, 42), (-68, 44), (-66, 45), (-60, 47),
        (-55, 47), (-53, 50), (-56, 52), (-60, 55), (-65, 58),
        (-68, 58), (-72, 62), (-78, 62), (-82, 66), (-85, 66),
        (-90, 68), (-95, 69), (-100, 68), (-110, 68), (-120, 69),
        (-130, 70), (-140, 70), (-150, 70), (-158, 71), (-165, 68),
    ],
    "greenland": [
        (-58, 64), (-52, 60), (-45, 60), (-40, 65), (-32, 68),
        (-25, 70), (-20, 74), (-22, 76), (-30, 78), (-45, 80),
        (-58, 80), (-62, 76), (-65, 72), (-60, 68),
    ],
    "south_america": [
        (-80, 8), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
        (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
        (-74, -50), (-70, -54), (-66, -55), (-68, -50), (-65, -45),
        (-62, -40), (-58, -35), (-52, -32), (-48, -28), (-42, -23),
        (-38, -18), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
        (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
        (-76, 10), (-78, 8),
    ],
    "africa": [
        (-17, 15), (-17, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36),
        (10, 37), (11, 34), (15, 32), (20, 32), (25, 32), (30, 31),
        (32, 31), (34, 28), (35, 24), (37, 20), (39, 18), (41, 15),
        (43, 12), (46, 11), (51, 12), (51, 10), (48, 5), (42, 0),
        (40, -5), (40, -10), (38, -15), (36, -20), (33, -26),
        (30, -30), (28, -33), (25, -34), (20, -35), (17, -32),
        (15, -27), (13, -20), (12, -15), (13, -10), (12, -5), (9, -1),
        (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12),
    ],
    "madagascar": [
        (44, -16), (47, -15), (50, -16), (50, -20), (47, -24),
        (45, -25), (44, -21),
    ],
    "eurasia": [
        (-10, 36), (-9, 38), (-9, 43), (-2, 44), (0, 46), (-4, 48),
        (-1, 50), (2, 51), (5, 53), (8, 55), (8, 57), (10, 59),
        (12, 56), (18, 56), (21, 55), (24, 58), (21, 60), (25, 60),
        (28, 62), (30, 65), (35, 66), (40, 68), (45, 68), (50, 69),
        (55, 68), (60, 69), (65, 69), (70, 72), (75, 73), (80, 73),
        (85, 74), (90, 75), (95, 76), (100, 77), (105, 77),
        (110, 74), (115, 73), (120, 73), (125, 72), (130, 72),
        (135, 71), (140, 72), (145, 72), (150, 70), (155, 69),
        (160, 66), (162, 62), (160, 58), (158, 54), (156, 51),
        (150, 59), (142, 55), (140, 50), (138, 46), (135, 43),
        (132, 43), (128, 38), (127, 35), (122, 38), (120, 32),
        (118, 28), (114, 24), (110, 20), (108, 18), (106, 10),
        (104, 8), (100, 8), (98, 10), (97, 15), (94, 17), (92, 20),
        (90, 22), (88, 22), (86, 20), (83, 18), (80, 15), (77, 8),
        (75, 10), (72, 20), (70, 22), (66, 25), (62, 25), (58, 26),
        (56, 27), (54, 26), (52, 26), (50, 29), (48, 30), (44, 29),
        (42, 28), (40, 28), (38, 24), (36, 22), (35, 28), (34, 31),
        (33, 36), (30, 36), (27, 37), (26, 38), (23, 36), (22, 37),
        (19, 40), (16, 40), (14, 42), (12, 44), (8, 44), (5, 43),
        (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37),
    ],
    "britain": [
        (-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
        (-1, 51),
    ],
    "japan": [
        (130, 31), (132, 33), (135, 34), (137, 35), (139, 37),
        (141, 39), (142, 42), (144, 44), (143, 45), (141, 42),
        (140, 39), (137, 37), (134, 35), (131, 33),
    ],
    "sumatra": [
        (95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (104, -6),
        (100, -2), (97, 3),
    ],
    "borneo": [
        (109, 1), (112, 3), (116, 6), (118, 2), (117, -2), (114, -3),
        (110, -2),
    ],
    "java": [
        (105, -6), (108, -7), (112, -7), (114, -8), (110, -8),
        (106, -7),
    ],
    "new_guinea": [
        (131, -1), (135, -2), (138, -4), (141, -6), (144, -7),
        (147, -8), (150, -9), (147, -9), (143, -8), (140, -8),
        (136, -4), (132, -1),
    ],
    "sulawesi": [
        (119, 0), (121, 1), (123, 0), (121, -2), (120, -4), (119, -2),
    ],
    "australia": [
        (114, -22), (114, -30), (115, -35), (118, -35), (124, -33),
        (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
        (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
        (146, -19), (142, -15), (142, -11), (140, -17), (136, -15),
        (135, -12), (132, -12), (130, -13), (126, -14), (122, -17),
        (118, -20),
    ],
    "new_zealand": [
        (167, -45), (170, -43), (174, -41), (176, -38), (178, -37),
        (176, -40), (173, -42), (169, -46),
    ],
    "iceland": [
        (-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66),
        (-24, 65),
    ],
}

# Map projection window: lon -180..180, lat -58..84.
MAP_LON0, MAP_LON1 = -180.0, 180.0
MAP_LAT0, MAP_LAT1 = -58.0, 84.0


def project(lon, lat, box):
    """Equirectangular projection of lon/lat into a pixel box."""
    x0, y0, x1, y1 = box
    fx = (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0)
    fy = (MAP_LAT1 - lat) / (MAP_LAT1 - MAP_LAT0)
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))


# Pins whose true spots crowd together get a small nudge with a thin
# leader line back to the true spot. Offsets are in pixels.
PIN_NUDGE = {
    3: (10, -8),    # New York, away from Washington
    5: (-10, 8),    # Washington, away from New York
    9: (-8, 10),    # Doha, away from the Strait of Hormuz
    1: (10, -10),   # Strait of Hormuz, away from Doha
}


# ------------------------------------------------------------- flag chips
# Small three-band flag chips drawn from the country's own colours.
# The colour emoji font cannot be loaded by the system Pillow, so the
# briefs use these painted chips instead of emoji flags.
FLAG_BANDS = {
    "United States": ["#B22234", "#FFFFFF", "#3C3B6E"],
    "Iran": ["#239F40", "#FFFFFF", "#DA0001"],
    "Indonesia": ["#FF0000", "#FFFFFF"],
    "Russia": ["#FFFFFF", "#0039A6", "#D52B1E"],
    "India": ["#FF9933", "#FFFFFF", "#138808"],
    "United Kingdom": ["#012169", "#FFFFFF", "#C8102E"],
    "Qatar": ["#8A1538", "#FFFFFF"],
    "Lebanon": ["#ED1C24", "#FFFFFF", "#ED1C24"],
    "China": ["#DE2910", "#FFDE00"],
    "Jamaica": ["#009B3A", "#000000", "#FED100"],
    "North Korea": ["#024FA2", "#FFFFFF", "#ED1C27"],
    "Ethiopia": ["#078930", "#FCDD09", "#DA121A"],
    "France": ["#0055A4", "#FFFFFF", "#EF4135"],
    "Syria": ["#CE1126", "#FFFFFF", "#000000"],
    "Hong Kong": ["#DE2910", "#FFFFFF"],
    "Vatican": ["#FFFFFF", "#FFE000"],
    "Bangladesh": ["#006A4E", "#F42A41"],
    "Palestine": ["#000000", "#FFFFFF", "#007A3D"],
    "Switzerland": ["#FF0000", "#FFFFFF"],
    "Horn of Africa": ["#009EDB", "#FFFFFF"],
}


def mini_flag(draw, x, y, country, w=20, h=13):
    """Paint a small flag chip for a country at (x, y)."""
    bands = FLAG_BANDS.get(country, ["#888888", "#FFFFFF", "#444444"])
    n = len(bands)
    for i, band in enumerate(bands):
        bx0 = x + int(i * w / n)
        bx1 = x + int((i + 1) * w / n)
        draw.rectangle([bx0, y, bx1 - 1, y + h - 1], fill=hexcol(band))
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(90, 80, 60), width=1)


# ----------------------------------------------------------------- scenes
def callout(draw, x, y, text, fnt, fg=WHITE, bg=RED):
    """A small coloured label with text, returning its width."""
    w = int(draw.textlength(text, font=fnt)) + 12
    h = fnt.size + 8
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=bg)
    draw.text((x + 6, y + 4), text, font=fnt, fill=fg)
    return w


def certainty_chip(draw, x, y, label, small=False):
    """A small outline chip carrying the certainty label."""
    fnt = font(SANS_BOLD, 8) if small else font(SANS_BOLD, 10)
    pad = 8 if small else 12
    w = int(draw.textlength(label, font=fnt)) + pad
    h = 13 if small else 16
    palette = {
        "CONFIRMED": (22, 120, 60),
        "OFFICIAL": (18, 60, 140),
        "REPORTED": (160, 90, 0),
        "CLAIM": (160, 30, 30),
    }
    col = palette.get(label, GREY)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=PAPER,
                           outline=col, width=1)
    draw.text((x + pad // 2, y + (2 if small else 3)), label, font=fnt,
              fill=col)
    return w


def _jet(draw, cx, cy, s, col):
    """A simple fighter-jet silhouette centred at (cx, cy)."""
    pts = [
        (cx - 3 * s, cy), (cx - s, cy - 0.4 * s), (cx + 2 * s, cy - 0.2 * s),
        (cx + 4 * s, cy), (cx + 2 * s, cy + 0.2 * s), (cx - s, cy + 0.4 * s),
    ]
    draw.polygon(pts, fill=col)
    draw.polygon([(cx - s, cy - 0.4 * s), (cx - 0.2 * s, cy - 1.6 * s),
                  (cx + 0.4 * s, cy - 0.4 * s)], fill=col)
    draw.polygon([(cx - s, cy + 0.4 * s), (cx - 0.2 * s, cy + 1.6 * s),
                  (cx + 0.4 * s, cy + 0.4 * s)], fill=col)


def _car(draw, x, y, w, h, col):
    """A simple side-profile car."""
    draw.rounded_rectangle([x, y + h * 0.35, x + w, y + h * 0.8],
                           radius=6, fill=col)
    draw.polygon([(x + w * 0.18, y + h * 0.38), (x + w * 0.32, y + h * 0.08),
                  (x + w * 0.68, y + h * 0.08), (x + w * 0.84, y + h * 0.38)],
                 fill=col)
    draw.ellipse([x + w * 0.14, y + h * 0.62, x + w * 0.32, y + h * 0.86],
                 fill=BLACK)
    draw.ellipse([x + w * 0.68, y + h * 0.62, x + w * 0.86, y + h * 0.86],
                 fill=BLACK)
    draw.ellipse([x + w * 0.19, y + h * 0.68, x + w * 0.27, y + h * 0.80],
                 fill=(180, 180, 180))
    draw.ellipse([x + w * 0.73, y + h * 0.68, x + w * 0.81, y + h * 0.80],
                 fill=(180, 180, 180))


def paint_scene(draw, n, box):
    """Paint the drawn scene for story n inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    w = x1 - x0
    h = y1 - y0
    compact = h <= 50
    big = font(SANS_BOLD, 11) if compact else font(SANS_BOLD, 15)
    small = font(SANS_BOLD, 10) if compact else font(SANS_BOLD, 11)
    if n == 1:
        # F-16 over the strait, drone boat below.
        draw.rectangle(box, fill=SKY)
        draw.rectangle([x0, y0 + h * 0.62, x1, y1], fill=SEA)
        for i in range(5):
            lx = x0 + 20 + i * (w - 40) / 4
            draw.line([lx, y0 + h * 0.70, lx + 14, y0 + h * 0.70],
                      fill=(120, 170, 200), width=2)
        _jet(draw, x0 + w * 0.45, y0 + h * 0.34, 14, (60, 70, 90))
        draw.line([x0 + w * 0.45, y0 + h * 0.34, x0 + w * 0.62,
                   y0 + h * 0.58], fill=(120, 120, 120), width=1)
        draw.rounded_rectangle([x0 + w * 0.58, y0 + h * 0.58,
                                x0 + w * 0.78, y0 + h * 0.70],
                               radius=4, fill=(240, 240, 240),
                               outline=(80, 80, 80))
        draw.polygon([(x0 + w * 0.62, y0 + h * 0.58),
                      (x0 + w * 0.68, y0 + h * 0.50),
                      (x0 + w * 0.72, y0 + h * 0.58)], fill=(200, 200, 200))
        callout(draw, x0 + 8, y0 + 8, "PILOT SAFE", big)
        callout(draw, x0 + 8, y0 + h - 30, "DRONE BOAT RESCUE", small,
                bg=NAVY)
    elif n == 2:
        # Papua highlands: hills, houses, smoke, toll board.
        draw.rectangle(box, fill=(222, 226, 200))
        draw.polygon([(x0, y1), (x0 + w * 0.3, y0 + h * 0.3),
                      (x0 + w * 0.6, y1)], fill=(120, 150, 90))
        draw.polygon([(x0 + w * 0.4, y1), (x0 + w * 0.7, y0 + h * 0.45),
                      (x1, y1)], fill=(100, 135, 80))
        for i, hx in enumerate((0.12, 0.38, 0.66)):
            hx0 = x0 + w * hx
            hy = y0 + h * (0.62 + 0.06 * (i % 2))
            draw.rectangle([hx0, hy, hx0 + 34, hy + 20], fill=(150, 90, 60))
            draw.polygon([(hx0 - 3, hy), (hx0 + 17, hy - 12),
                          (hx0 + 37, hy)], fill=(110, 60, 40))
            draw.ellipse([hx0 + 26, hy - 26, hx0 + 34, hy - 18],
                         fill=(150, 150, 150))
            draw.ellipse([hx0 + 30, hy - 34, hx0 + 40, hy - 24],
                         fill=(170, 170, 170))
        callout(draw, x0 + 8, y0 + 8, "62 DEAD", big)
        callout(draw, x0 + 8, y0 + h - 30, "39 IN WAMENA", small, bg=NAVY)
    elif n == 3:
        # Bitcoin: plunging chart with the snapshot price.
        draw.rectangle(box, fill=(24, 28, 44))
        draw.line([x0 + 10, y0 + h - 18, x1 - 10, y0 + h - 18],
                  fill=(90, 100, 130), width=1)
        pts = []
        for i in range(9):
            px = x0 + 14 + i * (w - 28) / 8
            py = y0 + 22 + (i * i) * (h - 60) / 64
            pts.append((px, py))
        draw.line(pts, fill=(240, 120, 60), width=3, joint="curve")
        draw.ellipse([pts[-1][0] - 5, pts[-1][1] - 5,
                      pts[-1][0] + 5, pts[-1][1] + 5], fill=RED)
        callout(draw, x0 + 8, y0 + 8, "$44,059", big)
        callout(draw, x0 + 8, y0 + h - 30, "▼ 16.9% IN A DAY", small,
                bg=RED)
    elif n == 4:
        # Sarov: fenced complex, blast star, toll.
        draw.rectangle(box, fill=(210, 205, 190))
        draw.rectangle([x0 + w * 0.12, y0 + h * 0.42, x0 + w * 0.88,
                        y0 + h * 0.78], fill=(170, 160, 140))
        draw.rectangle([x0 + w * 0.12, y0 + h * 0.42, x0 + w * 0.88,
                        y0 + h * 0.52], fill=(120, 110, 95))
        for i in range(6):
            fx = x0 + w * (0.15 + i * 0.13)
            draw.line([fx, y0 + h * 0.30, fx, y0 + h * 0.78],
                      fill=(90, 85, 75), width=2)
        cx, cy = x0 + w * 0.5, y0 + h * (0.35 if compact else 0.28)
        rr = 10 if compact else 16
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            draw.line([cx, cy, cx + rr * math.cos(a), cy + rr * math.sin(a)],
                      fill=(220, 140, 20), width=3)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(240, 170, 40))
        callout(draw, x0 + 8, y0 + 8, "5 DEAD", big)
    elif n == 5:
        # Jobs: payroll bars, November below zero.
        draw.rectangle(box, fill=(238, 236, 224))
        if compact:
            # Small card: one big red figure, no cramped bars.
            draw.text((x0 + w / 2, y0 + 4), "-6,000", font=font(SANS_BOLD, 16),
                      fill=RED, anchor="ma")
            draw.text((x0 + w / 2, y0 + h - 14), "PAYROLLS  ▼",
                      font=font(SANS_BOLD, 10), fill=INK, anchor="ma")
            return
        base = y0 + h * 0.55
        draw.line([x0 + 12, base, x1 - 12, base], fill=INK, width=2)
        vals = [("OCT", 144, GREEN), ("NOV", -6, RED), ("EXP", 90, GREY)]
        bw = (w - 60) / 3
        for i, (lab, val, col) in enumerate(vals):
            bx = x0 + 24 + i * bw
            bh = abs(val) * (h * 0.42) / 150
            if val >= 0:
                draw.rectangle([bx, base - bh, bx + bw - 12, base], fill=col)
            else:
                draw.rectangle([bx, base, bx + bw - 12, base + bh], fill=col)
            draw.text((bx + (bw - 12) / 2, base + (h * 0.42) / 150 + 4),
                      lab, font=small, fill=INK, anchor="ma")
        callout(draw, x0 + 8, y0 + 6, "-6,000 JOBS", big)
    elif n == 6:
        # RBI: bank building with columns and a rising rate.
        draw.rectangle(box, fill=(232, 224, 200))
        draw.polygon([(x0 + w * 0.1, y0 + h * 0.34), (x0 + w * 0.5, y0 + h * 0.12),
                      (x0 + w * 0.9, y0 + h * 0.34)], fill=(150, 120, 70))
        for i in range(4):
            cx = x0 + w * (0.2 + i * 0.2)
            draw.rectangle([cx - 5, y0 + h * 0.36, cx + 5, y0 + h * 0.78],
                           fill=(190, 170, 120))
        draw.rectangle([x0 + w * 0.1, y0 + h * 0.78, x0 + w * 0.9,
                        y0 + h * 0.86], fill=(150, 120, 70))
        draw.line([x0 + w * 0.62, y0 + h * 0.30, x0 + w * 0.82,
                   y0 + h * 0.10], fill=GREEN, width=3)
        draw.polygon([(x0 + w * 0.82, y0 + h * 0.10), (x0 + w * 0.74,
                      y0 + h * 0.10), (x0 + w * 0.82, y0 + h * 0.20)],
                     fill=GREEN)
        callout(draw, x0 + 8, y0 + 6, "RATE 6%", big)
    elif n == 7:
        # Nvidia: chip with pins and a falling line.
        draw.rectangle(box, fill=(22, 26, 40))
        draw.rectangle([x0 + w * 0.3, y0 + h * 0.25, x0 + w * 0.7,
                        y0 + h * 0.75], fill=(40, 90, 50))
        draw.rectangle([x0 + w * 0.4, y0 + h * 0.38, x0 + w * 0.6,
                        y0 + h * 0.62], fill=(20, 60, 30))
        for i in range(4):
            px = x0 + w * (0.34 + i * 0.1)
            draw.line([px, y0 + h * 0.16, px, y0 + h * 0.25],
                      fill=(120, 120, 120), width=2)
            draw.line([px, y0 + h * 0.75, px, y0 + h * 0.84],
                      fill=(120, 120, 120), width=2)
        draw.line([(x0 + 10, y0 + h * 0.2), (x0 + w * 0.5, y0 + h * 0.35),
                   (x1 - 10, y0 + h * 0.8)], fill=(240, 90, 60), width=3)
        callout(draw, x0 + 8, y0 + 6, "-7.8%", big)
    elif n == 8:
        # King and AI: crown above circuit nodes.
        draw.rectangle(box, fill=(30, 30, 52))
        draw.polygon([(x0 + w * 0.2, y0 + h * 0.42), (x0 + w * 0.2, y0 + h * 0.22),
                      (x0 + w * 0.35, y0 + h * 0.34), (x0 + w * 0.5, y0 + h * 0.16),
                      (x0 + w * 0.65, y0 + h * 0.34), (x0 + w * 0.8, y0 + h * 0.22),
                      (x0 + w * 0.8, y0 + h * 0.42)], fill=GOLD)
        draw.rectangle([x0 + w * 0.2, y0 + h * 0.42, x0 + w * 0.8,
                        y0 + h * 0.48], fill=GOLD)
        for i, (nx, ny) in enumerate(((0.25, 0.68), (0.5, 0.6), (0.75, 0.68))):
            px, py = x0 + w * nx, y0 + h * ny
            draw.ellipse([px - 5, py - 5, px + 5, py + 5],
                         fill=(120, 200, 240))
            if i:
                qx, qy = x0 + w * (0.25 + (i - 1) * 0.25), y0 + h * 0.68
                draw.line([qx, qy, px, py], fill=(120, 200, 240), width=2)
        callout(draw, x0 + 8, y0 + 6, "AI RULES", big)
    elif n == 9:
        # Vance: meeting table with two flags.
        draw.rectangle(box, fill=(226, 222, 205))
        draw.rectangle([x0 + w * 0.15, y0 + h * 0.55, x0 + w * 0.85,
                        y0 + h * 0.62], fill=(120, 90, 60))
        for fx, cols in ((0.22, ["#8A1538", "#FFFFFF"]),
                         (0.68, ["#00732F", "#FFFFFF", "#CE1126"])):
            bx = x0 + w * fx
            for i, c in enumerate(cols):
                draw.rectangle([bx, y0 + h * (0.18 + i * 0.09), bx + 26,
                                y0 + h * (0.27 + i * 0.09)], fill=hexcol(c))
            draw.line([bx + 1, y0 + h * 0.18, bx + 1, y0 + h * 0.55],
                      fill=(90, 80, 60), width=2)
        callout(draw, x0 + 8, y0 + 6, "GULF TALKS", big)
    elif n == 10:
        # ICE: street with a badge marker and a hospital cross.
        draw.rectangle(box, fill=(215, 210, 195))
        draw.rectangle([x0, y0 + h * 0.66, x1, y1], fill=(120, 118, 112))
        draw.line([x0 + w * 0.5, y0 + h * 0.66, x0 + w * 0.5, y1],
                  fill=(240, 220, 80), width=3)
        draw.ellipse([x0 + w * 0.2, y0 + h * 0.2, x0 + w * 0.38,
                      y0 + h * 0.5], fill=(40, 60, 120))
        draw.text((x0 + w * 0.29, y0 + h * 0.27), "★", font=font(SANS, 18),
                  fill=GOLD, anchor="mm")
        draw.rectangle([x0 + w * 0.66, y0 + h * 0.16, x0 + w * 0.86,
                        y0 + h * 0.44], fill=WHITE, outline=RED, width=2)
        draw.rectangle([x0 + w * 0.74, y0 + h * 0.22, x0 + w * 0.78,
                        y0 + h * 0.38], fill=RED)
        draw.rectangle([x0 + w * 0.70, y0 + h * 0.28, x0 + w * 0.82,
                        y0 + h * 0.32], fill=RED)
        callout(draw, x0 + 8, y0 + 6, "1 WOUNDED", small, bg=NAVY)
    elif n == 11:
        # USWNT: goal, ball, scoreboard.
        draw.rectangle(box, fill=(40, 110, 60))
        for i in range(4):
            draw.line([x0 + 8, y0 + h * (0.3 + i * 0.12),
                       x1 - 8, y0 + h * (0.3 + i * 0.12)],
                      fill=(70, 150, 90), width=1)
        draw.rectangle([x0 + w * 0.14, y0 + h * 0.22, x0 + w * 0.62,
                        y0 + h * 0.62], outline=WHITE, width=3)
        for i in range(4):
            gx = x0 + w * (0.14 + i * 0.12)
            draw.line([gx, y0 + h * 0.22, gx, y0 + h * 0.62],
                      fill=WHITE, width=1)
        draw.ellipse([x0 + w * 0.68, y0 + h * 0.68, x0 + w * 0.82,
                      y0 + h * 0.86], fill=WHITE, outline=INK)
        callout(draw, x0 + 8, y0 + 6, "1-0 JAMAICA", big)
    elif n == 12:
        # Lebanon: airport road with a patrol marker.
        draw.rectangle(box, fill=(220, 214, 196))
        draw.rectangle([x0, y0 + h * 0.55, x1, y0 + h * 0.75],
                       fill=(90, 88, 84))
        draw.line([x0, y0 + h * 0.65, x1, y0 + h * 0.65],
                  fill=(240, 220, 90), width=2)
        draw.rectangle([x0 + w * 0.12, y0 + h * 0.3, x0 + w * 0.4,
                        y0 + h * 0.52], fill=(150, 140, 120))
        draw.polygon([(x0 + w * 0.1, y0 + h * 0.3), (x0 + w * 0.26, y0 + h * 0.18),
                      (x0 + w * 0.42, y0 + h * 0.3)], fill=(120, 110, 95))
        draw.ellipse([x0 + w * 0.6, y0 + h * 0.3, x0 + w * 0.72,
                      y0 + h * 0.5], fill=(230, 180, 60))
        callout(draw, x0 + 8, y0 + 6, "3 WOUNDED", big)
    elif n == 13:
        # Tesla: car with sensor arcs.
        draw.rectangle(box, fill=(235, 235, 240))
        _car(draw, x0 + w * 0.12, y0 + h * 0.3, w * 0.76, h * 0.42,
             (200, 30, 30))
        for r in (26, 40, 54):
            draw.arc([x0 + w * 0.88 - r, y0 + h * 0.5 - r,
                      x0 + w * 0.88 + r, y0 + h * 0.5 + r],
                     start=-60, end=60, fill=(40, 120, 200), width=2)
        if compact:
            callout(draw, x0 + 8, y0 + 6, "LEVEL 2 • ¥64,000", big)
        else:
            callout(draw, x0 + 8, y0 + 6, "LEVEL 2", big)
            callout(draw, x0 + 8, y0 + h - 28, "¥64,000", small, bg=NAVY)
    else:
        draw.rectangle(box, fill=LIGHT_GREY)


# -------------------------------------------------------------------- map
def paint_map(draw, stories, box):
    """Paint the filled landmass map and the red pins 1-13."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(196, 222, 235), outline=(120, 140, 160))
    for name, pts in LAND.items():
        poly = [project(lon, lat, box) for lon, lat in pts]
        draw.polygon(poly, fill=(222, 208, 170), outline=(150, 135, 100))
    # Light graticule for orientation.
    for lon in range(-150, 181, 30):
        px, _ = project(lon, 0, box)
        draw.line([px, y0, px, y1], fill=(175, 205, 220), width=1)
    for lat in (-30, 0, 30, 60):
        _, py = project(0, lat, box)
        draw.line([x0, py, x1, py], fill=(175, 205, 220), width=1)
    pin_font = font(SANS_BOLD, 11)
    for s in stories:
        if not s.get("pin"):
            continue
        num = s["number"]
        tx, ty = project(s["pin"]["lon"], s["pin"]["lat"], box)
        dx, dy = PIN_NUDGE.get(num, (0, 0))
        px, py = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            draw.line([tx, ty, px, py], fill=INK, width=1)
            draw.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=INK)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=WHITE, width=2)
        draw.text((px, py), str(num), font=pin_font, fill=WHITE,
                  anchor="mm")


def paint_legend(draw, stories, box):
    """Paint the pin legend in two columns near the map."""
    x0, y0, x1, y1 = box
    note_font = font(SANS, 11)
    entry_font = font(SANS_BOLD, 11)
    place_font = font(SANS, 11)
    draw.text((x0, y0), "Pins are numbered 1-13 in story order",
              font=note_font, fill=GREY)
    pinned = [s for s in stories if s.get("pin")]
    col_w = (x1 - x0) // 2
    for i, s in enumerate(pinned):
        col = 0 if i < 7 else 1
        row = i if i < 7 else i - 7
        lx = x0 + col * col_w
        ly = y0 + 18 + row * 15
        draw.text((lx, ly), str(s["number"]), font=entry_font, fill=RED)
        cx = lx + 16
        draw.text((cx, ly), s["country"], font=entry_font,
                  fill=hexcol(s["color"]))
        px = cx + draw.textlength(s["country"], font=entry_font) + 5
        draw.text((px, ly), s["place"], font=place_font, fill=INK)


def paint_howsure(draw, y):
    """One-line certainty key under the map."""
    fnt = font(SANS_BOLD, 10)
    txt_f = font(SANS, 10)
    draw.text((16, y), "HOW SURE:", font=fnt, fill=INK)
    x = 16 + draw.textlength("HOW SURE: ", font=fnt)
    for label, meaning in (
        ("CONFIRMED", "two or more outlets"),
        ("OFFICIAL", "on record"),
        ("REPORTED", "one wire or local outlet"),
        ("CLAIM", "one side's claim"),
    ):
        x += certainty_chip(draw, int(x), y, label) + 4
        draw.text((x, y + 2), meaning, font=txt_f, fill=GREY)
        x += int(draw.textlength(meaning, font=txt_f)) + 14


# -------------------------------------------------------------- page bands
def paint_masthead(draw, data):
    """Black ribbon with the title and the edition date in gold."""
    draw.rectangle([8, 8, W - 8, 64], fill=BLACK)
    title_f = font(SERIF, 27)
    draw.text((W // 2, 16), "THE WORLD IN ONE DAY", font=title_f,
              fill=WHITE, anchor="ma")
    date_f = font(SERIF, 17)
    draw.text((W // 2, 46), "SATURDAY 5 DECEMBER 2026", font=date_f,
              fill=GOLD, anchor="ma")


def paint_regions(draw, data, y):
    """Coloured region chips with story counts."""
    x = 16
    fnt = font(SANS_BOLD, 12)
    for r in data["regions"]:
        label = "%s %d" % (r["name"], r["count"])
        w = int(draw.textlength(label, font=fnt)) + 24
        draw.rounded_rectangle([x, y, x + w, y + 20], radius=10,
                               fill=hexcol(r["color"]))
        draw.text((x + 12, y + 4), label, font=fnt, fill=WHITE)
        x += w + 8
    total_f = font(SANS, 12)
    draw.text((x + 4, y + 4), "37 dated stories", font=total_f, fill=INK)


def paint_markets(draw, data, y):
    """Two rows of four tickers under the masthead."""
    draw.rectangle([8, y, W - 8, y + 36], fill=NAVY)
    label_f = font(SANS_BOLD, 11)
    draw.text((16, y + 3), "MARKETS", font=label_f, fill=GOLD)
    note_f = font(SANS, 9)
    draw.text((16, y + 19), "4 Dec closes - crypto 01:00 UTC",
              font=note_f, fill=(170, 180, 205))
    tickers = data["markets"]["tickers"]
    cell_w = 202
    name_f = font(SANS_BOLD, 11)
    price_f = font(SANS, 11)
    for i, t in enumerate(tickers):
        col = i % 4
        row = i // 4
        cx = 200 + col * cell_w
        cy = y + 4 + row * 18
        down = t["change"].startswith("-")
        arrow = "▼" if down else "▲"
        colr = (255, 120, 110) if down else (110, 230, 140)
        draw.text((cx, cy), t["name"], font=name_f, fill=WHITE)
        px = cx + draw.textlength(t["name"], font=name_f) + 6
        draw.text((px, cy), t["price"], font=price_f,
                  fill=(220, 225, 235))
        qx = px + draw.textlength(t["price"], font=price_f) + 6
        draw.text((qx, cy), "%s %s" % (arrow, t["change"]), font=price_f,
                  fill=colr)


def paint_timeline(draw, data, y):
    """The day in UTC: six time stamps in a row."""
    fnt = font(SANS_BOLD, 10)
    txt_f = font(SANS, 10)
    draw.text((16, y), "THE DAY IN UTC", font=fnt, fill=INK)
    x = 118
    for item in data["timeline"]:
        stamp = "%s  %s" % (item["utc"], item["text"])
        draw.text((x, y), item["utc"], font=fnt, fill=RED)
        tx = x + draw.textlength(item["utc"] + " ", font=fnt)
        draw.text((tx, y), item["text"], font=txt_f, fill=INK)
        x += int(draw.textlength(stamp, font=fnt)) + 16


def paint_numbers(draw, data, y):
    """Big coloured figures with short labels underneath."""
    draw.text((16, y), "THE DAY IN NUMBERS", font=font(SANS_BOLD, 13),
              fill=INK)
    cols = [
        "#C2410C", "#1D4ED8", "#991B1B", "#15803D", "#6D28D9", "#0E7490",
    ]
    cell_w = (W - 32) // 6
    big_f = font(SANS_BOLD, 30)
    lab_f = font(SANS, 11)
    for i, item in enumerate(data["numbers"]):
        cx = 16 + i * cell_w + cell_w // 2
        draw.text((cx, y + 20), item["value"], font=big_f,
                  fill=hexcol(cols[i]), anchor="ma")
        draw.text((cx, y + 54), item["label"], font=lab_f, fill=GREY,
                  anchor="ma")


def paint_features(draw, data):
    """Three big numbered features with drawn scenes."""
    feats = [s for s in data["stories"] if s["tier"] == "feature"]
    col_w = 320
    for i, s in enumerate(feats):
        x = 16 + i * (col_w + 16)
        box = (x, 160, x + col_w, 262)
        draw.rectangle(box, outline=(150, 140, 110), width=1)
        paint_scene(draw, s["number"], box)
        certainty_chip(draw, x + col_w - 108, 166, s["certainty"])
        num_f = font(SERIF, 20)
        draw.text((x, 264), "%d" % s["number"], font=num_f, fill=RED)
        head_f = font(SANS_BOLD, 15)
        lines = wrap(draw, s["headline"], head_f, col_w - 28)
        hy = 266
        for ln in lines[:2]:
            draw.text((x + 28, hy), ln, font=head_f, fill=INK)
            hy += 18
        sum_f = font(SANS, 12)
        slines = wrap(draw, s["summary"], sum_f, col_w)
        sy = 298
        for ln in slines[:4]:
            draw.text((x, sy), ln, font=sum_f, fill=INK)
            sy += 13


def paint_grid(draw, data):
    """Ten smaller cards in two rows of five."""
    grid = [s for s in data["stories"] if s["tier"] == "grid"]
    col_w = 192
    for i, s in enumerate(grid):
        col = i % 5
        row = i // 5
        x = 16 + col * (col_w + 8)
        y = 418 + row * 88
        box = (x, y, x + col_w, y + 40)
        draw.rectangle(box, outline=(150, 140, 110), width=1)
        paint_scene(draw, s["number"], box)
        certainty_chip(draw, x + col_w - 60, y + 4, s["certainty"],
                       small=True)
        num_f = font(SERIF, 14)
        num_txt = "%d" % s["number"]
        draw.text((x, y + 44), num_txt, font=num_f, fill=RED)
        head_f = font(SANS_BOLD, 11)
        head_x = x + int(draw.textlength(num_txt, font=num_f)) + 8
        lines = wrap(draw, s["headline"], head_f, x + col_w - head_x - 2)
        hy = y + 44
        for ln in lines[:2]:
            draw.text((head_x, hy), ln, font=head_f, fill=INK)
            hy += 13
        sum_f = font(SANS, 10)
        draw.text((x, y + 72), fit_line(draw, s["summary"], sum_f, col_w),
                  font=sum_f, fill=GREY)


def paint_briefs(draw, data):
    """Two columns of one-line briefs, stories 14 and up."""
    briefs = [s for s in data["stories"] if s["tier"] == "brief"]
    head_f = font(SANS_BOLD, 13)
    draw.text((16, 772), "ALSO ON SATURDAY", font=head_f, fill=INK)
    num_f = font(SANS_BOLD, 13)
    country_f = font(SANS_BOLD, 13)
    text_f = font(SANS, 13)
    col_w = 488
    for i, s in enumerate(briefs):
        col = i % 2
        row = i // 2
        x = 16 + col * 504
        y = 792 + row * 14
        draw.text((x, y), "%d" % s["number"], font=num_f, fill=RED)
        fx = x + 26
        mini_flag(draw, fx, y + 1, s["country"])
        cx = fx + 24
        draw.text((cx, y), s["country"], font=country_f,
                  fill=hexcol(s["color"]))
        tx = cx + draw.textlength(s["country"], font=country_f) + 6
        rest = fit_line(draw, s["headline"], text_f, x + col_w - tx)
        draw.text((tx, y), rest, font=text_f, fill=INK)


def paint_datecheck(draw, data):
    """Red-framed footer naming what was left out and why."""
    dc = data["date_check"]
    draw.rectangle([8, 964, W - 8, 1016], outline=RED, width=2)
    head_f = font(SANS_BOLD, 12)
    body_f = font(SANS, 11)
    draw.text((16, 968), "DATE CHECK", font=head_f, fill=RED)
    draw.text((110, 968), dc["statement"], font=body_f, fill=INK)
    y = 984
    for item in dc["excluded"]:
        line = "LEFT OUT: %s — %s" % (item["item"], item["reason"])
        draw.text((16, y),
                  fit_line(draw, line, body_f, W - 32), font=body_f,
                  fill=INK)
        y += 12


# ------------------------------------------------------------------- page
def paint_page(data):
    """Paint the whole page and return the image."""
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W - 1, H - 1], outline=PAPER_EDGE, width=2)
    paint_masthead(draw, data)
    paint_regions(draw, data, 70)
    paint_markets(draw, data, 94)
    paint_timeline(draw, data, 136)
    paint_features(draw, data)
    paint_numbers(draw, data, 350)
    paint_grid(draw, data)
    draw.text((16, 598), "WHERE IT HAPPENED", font=font(SANS_BOLD, 13),
              fill=INK)
    paint_map(draw, data["stories"], (16, 614, 640, 748))
    paint_legend(draw, data["stories"], (656, 614, 1008, 748))
    paint_howsure(draw, 752)
    paint_briefs(draw, data)
    paint_datecheck(draw, data)
    return img


def audit(data):
    """Check the page data for layout risks; return a list of notes."""
    notes = []
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    feats = [s for s in data["stories"] if s["tier"] == "feature"]
    for s in feats:
        lines = wrap(draw, s["headline"], font(SANS_BOLD, 15), 320 - 28)
        if len(lines) > 2:
            notes.append("feature %d headline wraps to %d lines"
                         % (s["number"], len(lines)))
        slines = wrap(draw, s["summary"], font(SANS, 12), 320)
        if len(slines) > 4:
            notes.append("feature %d summary wraps to %d lines"
                         % (s["number"], len(slines)))
    grid = [s for s in data["stories"] if s["tier"] == "grid"]
    for s in grid:
        num_w = draw.textlength("%d" % s["number"],
                                font=font(SERIF, 14))
        head_w = 192 - int(num_w) - 8 - 2
        lines = wrap(draw, s["headline"], font(SANS_BOLD, 11), head_w)
        if len(lines) > 2:
            notes.append("grid %d headline wraps to %d lines"
                         % (s["number"], len(lines)))
        if draw.textlength(s["summary"], font=font(SANS, 10)) > 192:
            notes.append("grid %d summary overflows one line"
                         % s["number"])
    briefs = [s for s in data["stories"] if s["tier"] == "brief"]
    for s in briefs:
        w = (26 + 24 + draw.textlength(s["country"], font=font(SANS_BOLD, 13))
             + 6 + draw.textlength(s["headline"], font=font(SANS, 13)))
        if w > 488:
            notes.append("brief %d needs truncation (%d px)"
                         % (s["number"], int(w)))
    counts = {}
    for s in data["stories"]:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for r in data["regions"]:
        if counts.get(r["name"], 0) != r["count"]:
            notes.append("region %s count mismatch: data %d vs listed %d"
                         % (r["name"], counts.get(r["name"], 0), r["count"]))
    pins = [s for s in data["stories"] if s.get("pin")]
    if len(pins) != 13:
        notes.append("pin count is %d, expected 13" % len(pins))
    if len(data["stories"]) != 37:
        notes.append("story count is %d, expected 37"
                     % len(data["stories"]))
    return notes


def main(argv=None):
    """Entry point: paint entry.png, optionally with an audit report."""
    argv = list(sys.argv[1:] if argv is None else argv)
    report = "--report" in argv
    data = load_data()
    img = paint_page(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out)
    print("wrote %s (%dx%d)" % (out, W, H))
    if report:
        notes = audit(data)
        print("stories: %d  regions: %d  pins: %d"
              % (len(data["stories"]), len(data["regions"]),
                 sum(1 for s in data["stories"] if s.get("pin"))))
        print("certainty: " + ", ".join(
            "%s %d" % (k, sum(1 for s in data["stories"]
                              if s["certainty"] == k))
            for k in ("CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM")))
        print("audit notes: %d" % len(notes))
        for note in notes:
            print(" - " + note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
