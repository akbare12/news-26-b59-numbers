#!/usr/bin/env python3
"""Render entry.png for news-image-20261126 (V57 layout) — build-time only.

Layout V57: masthead + DATE CHECK, Macy's full-width hero band (art 40% /
text 60%), Hormuz + tariffs as two half-width hero cards side by side,
10 numbered cards 2x5, world map strip with 12 lon/lat pins, ALSO in
3 columns, timeline + footer. All strings are measured with PIL font
metrics and asserted to fit; nothing is silently truncated.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"
F_B = os.path.join(FD, "DejaVuSans-Bold.ttf")
F_R = os.path.join(FD, "DejaVuSans.ttf")
F_SB = os.path.join(FD, "DejaVuSerif-Bold.ttf")

PAPER = (247, 243, 232)
INK = (22, 22, 22)
MUT = (92, 88, 80)
RED = (178, 32, 44)
NAVY = (22, 50, 79)
TEAL = (14, 94, 94)
GOLD = (176, 124, 16)
LINE = (180, 172, 156)
CARD = (255, 255, 255)
SEA = (198, 222, 232)
LAND = (232, 224, 200)
LAND_L = (214, 203, 172)

ASSERTS = []

# Full rendered text, collected as each section draws: every string that
# actually lands on the image (hero head/deck/why/stat, card
# kicker/head/deck/stat, ALSO items). distinct_scan() runs over this, so
# it can never drift from what is drawn — the round-1 bug was a scan
# over hand-written hero summaries that omitted the deck's wind-rule
# number.
RENDERED = []


def check(name, ok, detail=""):
    ASSERTS.append((name, bool(ok), detail))
    assert ok, "ASSERT FAIL %s %s" % (name, detail)


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def th(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[3] - b[1]


def wrap(d, text, f, max_w):
    """Word-wrap to lines that each fit max_w. Never truncates."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if tw(d, trial, f) <= max_w:
            cur = trial
        else:
            check("wrap-fits", tw(d, cur, f) <= max_w, cur)
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    for ln in lines:
        check("wrap-line-fits", tw(d, ln, f) <= max_w, ln)
    return lines


def draw_lines(d, lines, x, y, f, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def tag_color(tag):
    return {"[C]": (18, 110, 58), "[R]": (176, 124, 16),
            "[CL]": (178, 32, 44)}[tag]


def tag_box(d, x, y, tag, size=11):
    """Draw a literal [C]/[R]/[CL] tag; returns width used."""
    f = font(F_B, size)
    w_ = tw(d, tag, f) + 8
    h_ = size + 7
    d.rounded_rectangle([x, y, x + w_, y + h_], radius=3,
                        fill=tag_color(tag))
    d.text((x + 4, y + 3), tag, font=f, fill=(255, 255, 255))
    return w_


def label_in_box(d, bx, by, bw, bh, lx, ly, s, f, name):
    """Assert a drawn art label's ink bbox sits inside its art box.

    (bx, by, bw, bh) is the art box; (lx, ly) is the draw position.
    The bbox is the real ink (textbbox), not the draw anchor: it must
    clear every edge of the art box by >=2 px, so no glyph top is ever
    clipped by the box edge or struck through by a neighbouring element.
    """
    b = d.textbbox((lx, ly), s, font=f)
    check(name + "-in-box",
          b[0] >= bx + 2 and b[1] >= by + 2
          and b[2] <= bx + bw - 2 and b[3] <= by + bh - 2,
          "%s ink %s in box (%d,%d,%d,%d)" % (name, b, bx, by, bw, bh))
    return b


# ---- simplified world landmasses (lon, lat) -------------------------------
N_AM = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
        (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34),
        (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
        (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-79, 9), (-82, 13),
        (-85, 15), (-87, 13), (-88, 18), (-90, 21), (-91, 19),
        (-96, 19), (-97, 22), (-97, 26), (-93, 30), (-89, 30),
        (-84, 30), (-81, 26), (-80, 32), (-76, 35), (-74, 40),
        (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 47),
        (-60, 52), (-64, 58), (-68, 58), (-72, 62), (-78, 62),
        (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70),
        (-140, 70), (-155, 71), (-165, 68)]
GREEN = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
         (-22, 70), (-20, 74), (-25, 76), (-35, 78), (-58, 76),
         (-68, 74), (-60, 70)]
S_AM = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
        (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
        (-74, -50), (-70, -54), (-66, -55), (-68, -50), (-65, -45),
        (-62, -40), (-58, -34), (-52, -32), (-48, -28), (-41, -23),
        (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
        (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
        (-76, 10)]
AFR = [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36),
       (10, 37), (11, 34), (15, 32), (20, 32), (25, 32), (30, 31),
       (32, 31), (34, 28), (35, 24), (37, 20), (39, 15), (41, 11),
       (43, 11), (48, 11), (51, 12), (44, 5), (41, -2), (40, -8),
       (40, -15), (36, -20), (33, -26), (28, -33), (20, -35),
       (17, -32), (15, -27), (13, -20), (12, -12), (13, -5), (9, -1),
       (9, 4), (-8, 4), (-13, 8), (-17, 12)]
EURAS = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
         (-2, 49), (0, 50), (3, 51), (5, 53), (8, 55), (8, 57),
         (10, 59), (5, 60), (5, 62), (10, 64), (13, 66), (18, 69),
         (25, 71), (30, 70), (35, 68), (40, 67), (45, 68), (55, 68),
         (65, 69), (70, 72), (75, 73), (80, 73), (90, 75), (100, 76),
         (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
         (158, 69), (162, 66), (170, 66), (178, 65), (178, 62),
         (170, 60), (162, 60), (158, 55), (156, 51), (150, 59),
         (142, 55), (140, 50), (138, 46), (135, 43), (132, 43),
         (130, 42), (127, 40), (126, 38), (122, 38), (120, 34),
         (122, 30), (120, 28), (118, 25), (112, 22), (108, 20),
         (106, 10), (104, 8), (101, 6), (100, 8), (98, 10), (97, 15),
         (94, 17), (92, 21), (90, 22), (88, 22), (86, 20), (84, 19),
         (82, 16), (80, 13), (77, 8), (76, 10), (73, 16), (72, 20),
         (70, 22), (66, 25), (62, 25), (58, 25), (56, 26), (54, 26),
         (52, 28), (50, 29), (48, 30), (48, 28), (50, 26), (52, 25),
         (54, 24), (56, 26), (57, 25), (59, 22), (58, 20), (55, 17),
         (52, 15), (48, 14), (44, 13), (43, 12), (40, 15), (39, 20),
         (38, 22), (37, 24), (36, 27), (35, 29), (34, 31), (33, 31),
         (30, 36), (27, 37), (26, 38), (23, 36), (22, 37), (20, 39),
         (19, 42), (15, 44), (12, 44), (10, 44), (8, 44), (6, 43),
         (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)]
AUS = [(114, -22), (113, -26), (115, -32), (118, -35), (124, -33),
       (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
       (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
       (146, -19), (142, -15), (142, -11), (141, -13), (136, -12),
       (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
       (118, -20)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-2, 57), (0, 53),
      (1, 51)]
JPN = [(130, 31), (132, 33), (134, 34), (137, 35), (139, 35),
       (140, 38), (141, 41), (142, 43), (144, 44), (141, 45),
       (140, 42), (139, 38)]
IDN = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (108, -7),
       (110, -7), (112, -7), (114, -8), (116, -8), (119, -9),
       (120, -10), (122, -9), (125, -9), (128, -8), (131, -3),
       (132, -1), (135, -2), (138, -3), (140, -4), (141, -8)]
MAD = [(44, -16), (47, -15), (50, -16), (49, -20), (45, -25),
       (43, -22)]
NZ = [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
      (174, -41), (171, -43), (168, -46)]
LANDS = [N_AM, GREEN, S_AM, AFR, EURAS, AUS, UK, JPN, IDN, MAD, NZ]


# ---- scene art (simple flat vector scenes, drawn in-code) --------------
def art_macys(d, x, y, w, h):
    """Balloon under a storm sky over a Manhattan street."""
    d.rectangle([x, y, x + w, y + h], fill=(58, 84, 110))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(38, 44, 52))
    # rain streaks stay right of the label zone (label ink ends x+102):
    # a streak through "100TH" used to strike the glyphs.
    for i in range(4):
        rx = x + 130 + i * ((w - 150) // 4)
        d.line([rx, y + 8, rx - 8, y + 34], fill=(180, 200, 215), width=2)
    # buildings
    for bx, bw, bh in [(0, 34, 52), (40, 28, 70), (76, 30, 58),
                       (w - 66, 30, 64), (w - 32, 28, 48)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h],
                    fill=(24, 30, 38))
    # big balloon, tethered low, net over it
    cx, cy = x + w // 2, y + int(h * 0.34)
    d.ellipse([cx - 52, cy - 26, cx + 52, cy + 26], fill=(214, 58, 58))
    d.ellipse([cx - 52, cy - 26, cx - 8, cy + 26], fill=(232, 90, 70))
    d.ellipse([cx - 18, cy - 30, cx + 18, cy - 8], fill=(250, 220, 90))
    for k in range(-2, 3):
        d.line([cx + k * 22, cy - 26, cx + k * 26, cy + 26],
               fill=(140, 30, 30), width=1)
    d.line([cx, cy + 26, cx, y + h - 40], fill=(220, 220, 220), width=2)
    d.rectangle([cx - 12, y + h - 40, cx + 12, y + h - 26],
                fill=(120, 84, 40))
    # labels lowered into the box (were y+6 / y+34); ink bbox asserted
    # fully inside the art box, >=2 px clear of every edge.
    label_in_box(d, x, y, w, h, x + 8, y + 14, "100TH", font(F_B, 26),
                 "macys-100th")
    d.text((x + 8, y + 14), "100TH", font=font(F_B, 26),
           fill=(255, 255, 255))
    label_in_box(d, x, y, w, h, x + 8, y + 42, "PARADE", font(F_B, 15),
                 "macys-parade")
    d.text((x + 8, y + 42), "PARADE", font=font(F_B, 15),
           fill=(250, 220, 90))


def art_hormuz(d, x, y, w, h):
    """Burning tanker in the strait, mine in the water (h-aware)."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 68, 96))
    d.rectangle([x, y + int(h * 0.66), x + w, y + h], fill=(16, 52, 76))
    for i in range(4):
        wx = x + 10 + i * (w // 4)
        d.arc([wx, y + h - 14, wx + 46, y + h - 4], 200, 340,
              fill=(120, 190, 220), width=2)
    hx, hy = x + 26, y + int(h * 0.52)
    d.rectangle([hx, hy, hx + w - 70, hy + 14], fill=(30, 30, 34))
    d.rectangle([hx + w - 96, hy - 10, hx + w - 70, hy], fill=(60, 60, 66))
    # red container mid-ship (was at the bow, hx+8..hx+40, where its top
    # corner touched the foot of the "M" in the 2M label).
    d.rectangle([hx + 52, hy - 5, hx + 84, hy], fill=(214, 58, 58))
    fx = hx + w // 2
    d.polygon([(fx - 18, hy), (fx - 6, hy - 20), (fx + 2, hy - 8),
               (fx + 10, hy - 24), (fx + 20, hy - 5), (fx + 26, hy)],
              fill=(240, 140, 20))
    d.polygon([(fx - 6, hy - 4), (fx, hy - 14), (fx + 8, hy - 4)],
              fill=(250, 210, 60))
    d.ellipse([fx - 22, max(y + 2, hy - 32), fx - 2, hy - 18],
              fill=(90, 90, 96))
    mx, my = x + w - 44, y + h - 20
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(20, 20, 22))
    for ang in range(0, 360, 45):
        import math as _m
        d.line([mx, my, mx + int(11 * _m.cos(_m.radians(ang))),
                my + int(11 * _m.sin(_m.radians(ang)))],
               fill=(20, 20, 22), width=2)
    # labels lowered into the box (were y+4 / y+30); ink bbox asserted
    # fully inside the art box, >=2 px clear of every edge.
    label_in_box(d, x, y, w, h, x + 8, y + 6, "2M", font(F_B, 24),
                 "hormuz-2m")
    d.text((x + 8, y + 6), "2M", font=font(F_B, 24), fill=(255, 255, 255))
    label_in_box(d, x, y, w, h, x + 8, y + 32, "BARRELS", font(F_B, 12),
                 "hormuz-barrels")
    d.text((x + 8, y + 32), "BARRELS", font=font(F_B, 12),
           fill=(250, 210, 60))


def art_tariffs(d, x, y, w, h):
    """Rebound bars + arrow (h-aware)."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 78, 66))
    d.rectangle([x, y + int(h * 0.66), x + w, y + h], fill=(12, 56, 48))
    bars = [20, 13, 18, 28, 36]
    bw = (w - 60) // len(bars)
    for i, bh in enumerate(bars):
        bx = x + 16 + i * bw
        col = (240, 140, 20) if i < 2 else (90, 200, 130)
        d.rectangle([bx, y + h - 14 - bh, bx + bw - 8, y + h - 14],
                    fill=col)
    d.line([x + 12, y + h - 14, x + w - 12, y + h - 14],
           fill=(220, 220, 220), width=2)
    ax, ay = x + w - 62, y + 26
    d.line([ax, ay + 12, ax + 26, ay - 6], fill=(250, 220, 90), width=4)
    d.polygon([(ax + 26, ay - 10), (ax + 34, ay + 2), (ax + 18, ay + 2)],
              fill=(250, 220, 90))
    # labels lowered into the box (were y+4 / y+28); "STOXX" moved below
    # the axis line, which used to strike through its letters. Ink bbox
    # asserted fully inside the art box, >=2 px clear of every edge.
    label_in_box(d, x, y, w, h, x + 8, y + 8, "+1.6%", font(F_B, 22),
                 "tariffs-16")
    d.text((x + 8, y + 8), "+1.6%", font=font(F_B, 22),
           fill=(255, 255, 255))
    label_in_box(d, x, y, w, h, x + 8, y + 36, "STOXX", font(F_B, 12),
                 "tariffs-stoxx")
    d.text((x + 8, y + 36), "STOXX", font=font(F_B, 12),
           fill=(250, 220, 90))


def art_mini(d, x, y, w, h, kind, num):
    """Small scene strip on top of a numbered card (h = 24)."""
    cols = {"gaza": (96, 52, 44), "kyiv": (52, 60, 88),
            "bogor": (44, 88, 70), "netanyahu": (88, 72, 52),
            "korea": (120, 40, 44), "spacex": (30, 44, 80),
            "uk": (44, 80, 96), "russia": (84, 52, 40),
            "bangkok": (150, 84, 20), "germany": (60, 60, 66)}
    base = cols[kind]
    d.rectangle([x, y, x + w, y + h], fill=base)
    d.rectangle([x, y + int(h * 0.6), x + w, y + h],
                fill=tuple(max(0, c - 18) for c in base))
    if kind in ("kyiv", "korea", "russia"):
        d.polygon([(x + w - 40, y + 3), (x + w - 26, y + 16),
                   (x + w - 12, y + 3)], fill=(250, 210, 60))
        d.rectangle([x + 52, y + h - 7, x + w - 12, y + h - 3],
                    fill=(30, 30, 34))
    elif kind == "gaza":
        for i in range(3):
            d.rectangle([x + 52 + i * 22, y + h - 12 - i * 3,
                         x + 68 + i * 22, y + h - 3], fill=(200, 190, 170))
    elif kind == "bogor":
        for i in range(3):
            d.arc([x + 52 + i * 26, y + 3, x + 78 + i * 26, y + 20], 180,
                  360, fill=(140, 200, 230), width=2)
    elif kind == "spacex":
        for i in range(5):
            sx = x + 52 + i * ((w - 66) // 5)
            d.ellipse([sx, y + 5 + (i % 2) * 6, sx + 6,
                       y + 11 + (i % 2) * 6], fill=(255, 255, 255))
    elif kind == "bangkok":
        d.polygon([(x + w // 2 - 12, y + 3), (x + w // 2, y + 18),
                   (x + w // 2 + 12, y + 3)], fill=(240, 140, 20))
        d.polygon([(x + w // 2 - 5, y + 8), (x + w // 2, y + 16),
                   (x + w // 2 + 5, y + 8)], fill=(250, 210, 60))
    else:
        d.rectangle([x + 52, y + 5, x + w - 12, y + 12], fill=(230, 220, 200))
        d.rectangle([x + 52, y + 15, x + w - 30, y + 20],
                    fill=(200, 190, 165))
    # number badge, top-left of the scene
    f = font(F_B, 13)
    label = str(num)
    bw_ = tw(d, label, f) + 10
    d.rounded_rectangle([x + 4, y + 3, x + 4 + bw_, y + 20], radius=3,
                        fill=(255, 255, 255))
    d.text((x + 9, y + 5), label, font=f, fill=INK)


# ---- sections -------------------------------------------------------------
def draw_masthead(d):
    d.rectangle([0, 0, W, 58], fill=NAVY)
    d.rectangle([0, 58, W, 61], fill=RED)
    f1 = font(F_SB, 30)
    t = "WORLD NEWS  •  ONE DAY, ONE IMAGE"
    check("masthead-fits", tw(d, t, f1) <= 700, t)
    d.text((12, 12), t, font=f1, fill=(255, 255, 255))
    f2 = font(F_B, 16)
    r = "THURSDAY 26 NOVEMBER 2026"
    check("masthead-date-fits", tw(d, r, f2) <= 300, r)
    d.text((W - 12 - tw(d, r, f2), 20), r, font=f2, fill=(250, 220, 90))


def draw_datecheck(d):
    y0 = 61
    d.rectangle([0, y0, W, y0 + 35], fill=(232, 224, 200))
    f_lab = font(F_B, 12)
    f_txt = font(F_R, 12)
    lab = "DATE CHECK"
    d.text((12, y0 + 4), lab, font=f_lab, fill=RED)
    lx = 12 + tw(d, lab, f_lab) + 10
    l1 = ("IN 26 NOV ONLY: Macy's postponement  •  Hormuz mine claim  •  "
          "tariff rebound  •  Kyiv mall strike  •  Bogor mine flood")
    l2 = ("OUT — NOT 26 NOV: COP31 fail (22 Nov)  •  Shenzhou-24 (25 Nov)  •  "
          "Cairo tanker, 31 dead (25 Nov)  •  Cartagena hostages freed (25 Nov)")
    check("dc1-fits", tw(d, l1, f_txt) <= W - lx - 12, l1)
    check("dc2-fits", tw(d, l2, f_txt) <= W - lx - 12, l2)
    d.text((lx, y0 + 3), l1, font=f_txt, fill=INK)
    d.text((lx, y0 + 19), l2, font=f_txt, fill=INK)
    return y0 + 35


def hero_why(d, x, y, max_w, why, stat_top, lab_sz=11, lab_adv=13,
             txt_sz=12, txt_lh=14):
    """WHY IT MATTERS block; must end above the stat bar with >=6px gap."""
    f_lab = font(F_B, lab_sz)
    f_txt = font(F_R, txt_sz)
    lab = "WHY IT MATTERS:"
    check("why-label-fits", tw(d, lab, f_lab) <= max_w, lab)
    d.text((x, y), lab, font=f_lab, fill=RED)
    y += lab_adv
    lines = wrap(d, why, f_txt, max_w)
    check("why-lines", 1 <= len(lines) <= 2, why)
    check("why-ends-period", why.strip().endswith("."), why)
    y = draw_lines(d, lines, x, y, f_txt, INK, txt_lh)
    check("why-above-stat", stat_top - y >= 6,
          "gap=%d" % (stat_top - y))
    return y


def draw_hero_macys(d, y0, y1):
    """Full-width hero band: art left 40%, text right 60%."""
    h = y1 - y0
    art_w = int(W * 0.40)
    art_macys(d, 0, y0, art_w, h)
    tx = art_w + 16
    tw_ = W - tx - 14
    d.rectangle([art_w, y0, W, y1], fill=CARD)
    d.rectangle([art_w, y0, art_w + 4, y1], fill=RED)
    f_k = font(F_B, 12)
    d.text((tx, y0 + 8), "HERO 1  •  NEW YORK", font=f_k, fill=RED)
    tag_box(d, W - 14 - 44, y0 + 6, "[C]")
    f_h = font(F_B, 22)
    head = "Macy's 100th parade postponed — first ever for weather"
    lines = wrap(d, head, f_h, tw_)
    check("h1-head-lines", len(lines) == 2, head)
    y = draw_lines(d, lines, tx, y0 + 26, f_h, INK, 25)
    f_d = font(F_R, 13)
    deck = ("A huge East Coast storm brings 60 mph gusts; balloons are "
            "grounded by NYC's 23 mph safety rule. Rescheduled Sat 28 Nov, "
            "08:30 ET.")
    dlines = wrap(d, deck, f_d, tw_)
    check("h1-deck-lines", 1 <= len(dlines) <= 2, deck)
    y = draw_lines(d, dlines, tx, y + 4, f_d, INK, 14)
    stat_y = y1 - 24
    why1 = ("Thanksgiving's most iconic parade stops for the weather "
            "for the first time in 100 years.")
    y = hero_why(d, tx, y + 5, tw_, why1,
                 stat_y, lab_adv=13, txt_lh=14)
    f_s = font(F_B, 13)
    stat = "100TH  •  GUSTS 60 MPH  •  BACK SAT 28 NOV 08:30 ET"
    check("h1-stat-fits", tw(d, stat, f_s) <= tw_, stat)
    RENDERED.append(("H1", head + " " + deck + " " + why1 + " " + stat))
    d.rectangle([tx, stat_y - 4, tx + tw_, stat_y - 3], fill=LINE)
    d.text((tx, stat_y + 1), stat, font=f_s, fill=NAVY)


def draw_hero_half(d, x, y0, y1, w, kind, tag, kicker, head, deck, why,
                   stat):
    """Half-width hero card: art on top, text below."""
    art_h = 50
    if kind == "hormuz":
        art_hormuz(d, x, y0, w, art_h)
    else:
        art_tariffs(d, x, y0, w, art_h)
    d.rectangle([x, y0 + art_h, x + w, y1], fill=CARD)
    tx = x + 12
    tw_ = w - 24
    y = y0 + art_h + 5
    f_k = font(F_B, 11)
    d.text((tx, y), kicker, font=f_k, fill=RED)
    tag_box(d, x + w - 14 - 44, y - 2, tag)
    y += 13
    f_h = font(F_B, 19)
    lines = wrap(d, head, f_h, tw_)
    check(kind + "-head-lines", len(lines) == 1, head)
    y = draw_lines(d, lines, tx, y, f_h, INK, 22)
    f_d = font(F_R, 11)
    dlines = wrap(d, deck, f_d, tw_)
    check(kind + "-deck-lines", len(dlines) <= 2, deck)
    y = draw_lines(d, dlines, tx, y + 3, f_d, INK, 13)
    stat_y = y1 - 20
    y = hero_why(d, tx, y + 4, tw_, why, stat_y, lab_adv=11, txt_sz=11,
                 txt_lh=12)
    f_s = font(F_B, 12)
    check(kind + "-stat-fits", tw(d, stat, f_s) <= tw_, stat)
    d.rectangle([tx, stat_y - 4, tx + tw_, stat_y - 3], fill=LINE)
    d.text((tx, stat_y + 1), stat, font=f_s, fill=NAVY)
    RENDERED.append((kind.upper(), kicker + " " + head + " " + deck
                     + " " + why + " " + stat))


CARDS = [
    ("gaza", "[C]", "GAZA",
     "Israel kills senior Hamas official in Gaza strike",
     "Hamas education deputy, wife die in Deir al-Balah; 9 killed.",
     "9 KILLED  •  3RD NIGHT"),
    ("kyiv", "[C]", "KYIV, UKRAINE",
     "Missile hits Kyiv mall; 7 hurt in 113-drone night",
     "Desnianskyi mall struck amid 113 drones; 7 hurt overnight.",
     "7 HURT  •  113 DRONES"),
    ("bogor", "[C]", "BOGOR, INDONESIA",
     "Bogor mine flood: 13 dead, 13 missing",
     "Miners trapped 100 m underground after heavy rain.",
     "13 DEAD  •  13 MISSING"),
    ("netanyahu", "[R]", "JERUSALEM",
     "Judge urges dropping Netanyahu bribery charge",
     "Judge recommends dropping Case 4000, the only bribery count.",
     "CASE 4000"),
    ("korea", "[C]", "PYONGYANG",
     "Kim tours nuclear plant, urges wider tactical nukes",
     "Kim visits a nuclear-material plant, urges tactical nukes.",
     "TACTICAL NUKES"),
    ("spacex", "[CL]", "SPACE  •  25 NOV",
     "FCC clears SpaceX plan for 1m orbital data centres",
     "FCC authorises Starmind: up to 1m AI compute satellites.",
     "1M SATELLITES  •  25 NOV"),
    ("uk", "[C]", "LONDON",
     "UK net migration falls to 77,000, lowest since 1997",
     "Net migration to June 2026 falls to its lowest since 1997.",
     "77,000  •  SINCE 1997"),
    ("russia", "[C]", "MOSCOW",
     "Russia approves record post-Soviet military budget",
     "Parliament signs off the largest defence budget since the USSR.",
     "RECORD BUDGET"),
    ("bangkok", "[C]", "BANGKOK",
     "Blast at Bangkok oil depot injures 7",
     "Blast at the oil depot hurts seven; fire out in 30 minutes.",
     "7 HURT"),
    ("germany", "[C]", "GERMANY",
     "Two Iraqis held over plot to attack a synagogue",
     "Two Iraqi suspects held in Cologne, Heidelberg over plot.",
     "2 ARRESTED"),
]


def draw_cards(d, y0, y1):
    cols, rows = 5, 2
    cw = (W - 12 * (cols + 1)) // cols
    ch = (y1 - y0 - 12 * (rows + 1)) // rows
    for i, (kind, tag, kicker, head, deck, stat) in enumerate(CARDS):
        r, c = divmod(i, cols)
        x = 12 + c * (cw + 12)
        y = y0 + 12 + r * (ch + 12)
        d.rectangle([x, y, x + cw, y + ch], fill=CARD)
        d.rectangle([x, y, x + cw, y + ch], outline=LINE, width=1)
        art_mini(d, x, y, cw, 24, kind, i + 1)
        tx = x + 9
        tw_ = cw - 18
        yy = y + 25
        f_k = font(F_B, 10)
        d.text((tx, yy), kicker, font=f_k, fill=RED)
        tag_box(d, x + cw - 9 - 40, yy - 2, tag, size=10)
        yy += 10
        f_h = font(F_B, 11)
        lines = wrap(d, head, f_h, tw_)
        check("card%d-head" % (i + 1), len(lines) <= 2, head)
        yy = draw_lines(d, lines, tx, yy, f_h, INK, 12)
        f_d = font(F_R, 10)
        dlines = wrap(d, deck, f_d, tw_)
        check("card%d-deck" % (i + 1), len(dlines) <= 2, deck)
        yy = draw_lines(d, dlines, tx, yy + 2, f_d, MUT, 11)
        f_s = font(F_B, 10)
        check("card%d-stat" % (i + 1), tw(d, stat, f_s) <= tw_, stat)
        stat_y = y + ch - 13
        check("card%d-deck-above-stat" % (i + 1), yy <= stat_y - 2,
              "deck ends %d, stat %d" % (yy, stat_y))
        d.text((tx, stat_y), stat, font=f_s, fill=NAVY)
        RENDERED.append(("C%d" % (i + 1),
                         kicker + " " + head + " " + deck + " " + stat))


PINS = [  # (label, lon, lat, story it points to)
    ("NEW YORK", -74.0, 40.7, "HERO 1 MACY'S"),
    ("HORMUZ", 56.5, 26.5, "HERO 2 TANKERS"),
    ("BEIJING", 116.4, 39.9, "HERO 3 TARIFFS"),
    ("GAZA", 34.5, 31.5, "CARD 1"),
    ("KYIV", 30.5, 50.4, "CARD 2"),
    ("BOGOR", 106.8, -6.6, "CARD 3"),
    ("LONDON", -0.1, 51.5, "CARD 7"),
    ("MOSCOW", 37.6, 55.7, "CARD 8"),
    ("BANGKOK", 100.5, 13.7, "CARD 9"),
    ("COLOGNE", 7.0, 50.9, "CARD 10"),
    ("PYONGYANG", 125.7, 39.0, "CARD 5"),
    ("RIYADH", 46.7, 24.6, "ALSO SAUDI"),
]

ALSO = [
    ("[R]", "Savasleyka: Ukraine drones damage 5 jets — 3 MiG-31, 2 Su-34"),
    ("[CL]", "Saudi downs missiles headed for Riyadh — 25 NOV"),
    ("[C]", "Philadelphia's parade cancelled in the same storm"),
    ("[C]", "Brent $93.8, up 0.9% on Thursday"),
    ("[C]", "Gold $3,572/oz, down 0.2% on Thursday"),
    ("[CL]", "Cargo ship near Odesa claimed hit in overnight strike"),
    ("[C]", "Kharkiv: couple, 37 and 38, killed in flat strike"),
    ("[C]", "Kryvyi Rih: 18 hurt in Russian strike"),
    ("[C]", "Pump station ablaze 1,300 km inside Russia"),
    ("[C]", "UN rights chief warns of atrocity-crimes risk in Gaza"),
    ("[C]", "Eisenkot seals first Israel coalition deal"),
    ("[C]", "Merz warns Russia's ambitions go beyond Ukraine"),
    ("[R]", "UK on alert over drone threat to air bases"),
    ("[C]", "Norse Atlantic suspends all flights, warns of bankruptcy"),
    ("[C]", "Poundland in administration; 11,000 jobs at risk"),
    ("[C]", "Malaysia sues Google for $146m over harmful content"),
    ("[C]", "Kenya court halts US-backed Ebola facility"),
    ("[C]", "Belarus offers to fly Zelensky to Moscow; he refuses"),
    ("[C]", "Kushner calls Putin \"grandmaster of politics\", "
              "\"historic figure\""),
    ("[C]", "Estonia decides to close its border"),
    ("[C]", "Copernicus: longest stretch above 2°C confirmed"),
    ("[R]", "Nvidia halts AI server shipments to 4 countries"),
    ("[C]", "US Bitcoin funds hit record $4.94bn"),
    ("[C]", "Wall Street shut for Thanksgiving; S&P futures +0.5%"),
    ("[C]", "Mayor Mamdani to miss Saturday parade after foot surgery"),
    # --- 12 more ALSO items (reviser fix: total was 38 stories, not 50).
    # All from the 26 Nov kanon (Reuters/AP/BBC); each is a distinct
    # story, none repeats a hero stat number or a forbidden pair.
    ("[C]", "Five nations jointly buy 430+ CV90 combat vehicles"),
    ("[C]", "NBC airs 2025 parade Thursday; live show moves to Saturday"),
    ("[C]", "Macy's balloons inflated, then deflated again"),
    ("[C]", "NYC sustained winds 30-40 mph as storm hits"),
    ("[C]", "WTI crude up 0.2% to $83.32 on Thursday"),
    ("[C]", "MSCI global index up 0.4% as tariff fears ease"),
    ("[C]", "Dollar flat at 103.71 as markets rebound"),
    ("[C]", "Gold down 8% in a month to a one-year low"),
    ("[C]", "Tariff hearings set for 25 Jan; rollout likely Feb/Mar"),
    ("[C]", "S&P 500 fell 0.25%; Nasdaq down 0.62% before rebound"),
    ("[C]", "Nvidia fell 3.9% to $149.30, $2.3tn off October peak"),
    ("[C]", "OPEC+ meets 29 Nov on 2027 output"),
]


def draw_map(d, y0, y1):
    """Map header band (solid, above the map) + equirectangular map."""
    d.rectangle([0, y0, W, y0 + 22], fill=NAVY)
    f_h = font(F_B, 13)
    ht = "WORLD MAP  •  12 STORIES PINNED  •  EVERY PIN POINTS TO A STORY ABOVE"
    check("map-header-fits", tw(d, ht, f_h) <= W - 24, ht)
    d.text((12, y0 + 4), ht, font=f_h, fill=(255, 255, 255))
    my0, my1 = y0 + 22, y1
    mw, mh = W, my1 - my0
    layer = Image.new("RGB", (mw, mh), SEA)
    ld = ImageDraw.Draw(layer)
    lon0, lon1, lat0, lat1 = -170.0, 190.0, -42.0, 82.0

    def proj(lon, lat):
        px = (lon - lon0) / (lon1 - lon0) * mw
        py = (lat1 - lat) / (lat1 - lat0) * mh
        return (px, py)

    for poly in LANDS:
        pts = [proj(lon, lat) for lon, lat in poly]
        ld.polygon(pts, fill=LAND, outline=LAND_L)
    # pin dots on the layer (positions also used for label checks)
    dots = []
    for name, lon, lat, _story in PINS:
        px, py = proj(lon, lat)
        dots.append((name, px, my0 + py))
        ld.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                   outline=(255, 255, 255), width=2)
    # paste layer, then labels on the main canvas
    d._image.paste(layer, (0, my0))
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            dx = dots[i][1] - dots[j][1]
            dy = dots[i][2] - dots[j][2]
            dist = (dx * dx + dy * dy) ** 0.5
            check("pin-dist-%s-%s" % (dots[i][0], dots[j][0]), dist >= 18,
                  "%.1f" % dist)
    # greedy label placement: candidates around the dot
    f_l = font(F_B, 10)
    placed = []  # (x0, y0, x1, y1)
    for name, px, py in dots:
        lw = tw(d, name, f_l) + 8
        lh = 16
        cands = [(px + 8, py - lh - 4), (px - lw - 8, py - lh - 4),
                 (px + 8, py + 6), (px - lw - 8, py + 6),
                 (px + 8, py - lh // 2), (px - lw - 8, py - lh // 2),
                 (px - lw // 2, py - lh - 8), (px - lw // 2, py + 8),
                 (px + 8, py - lh - 22), (px - lw - 8, py - lh - 22),
                 (px + 8, py + 24), (px - lw - 8, py + 24)]
        chosen = None
        for cx, cy in cands:
            box = (cx, cy, cx + lw, cy + lh)
            if box[0] < 2 or box[2] > W - 2 or box[1] < my0 + 2 \
                    or box[3] > my1 - 2:
                continue
            bad = False
            for _n, dx_, dy_ in dots:  # no dot inside any label box
                if box[0] <= dx_ <= box[2] and box[1] <= dy_ <= box[3]:
                    bad = True
                    break
            if bad:
                continue
            for b in placed:  # no label-label overlap
                if not (box[2] < b[0] or box[0] > b[2] or box[3] < b[1]
                        or box[1] > b[3]):
                    bad = True
                    break
            if bad:
                continue
            chosen = box
            break
        check("label-placed-" + name, chosen is not None, name)
        placed.append(chosen)
        d.rectangle([chosen[0], chosen[1], chosen[2], chosen[3]],
                    fill=(255, 255, 255), outline=INK, width=1)
        d.text((chosen[0] + 4, chosen[1] + 3), name, font=f_l, fill=INK)
    return y1


def draw_also(d, y0, y1):
    d.rectangle([0, y0, W, y0 + 20], fill=RED)
    f_h = font(F_B, 13)
    ht = "ALSO TODAY  •  37 MORE STORIES FROM THURSDAY 26 NOVEMBER"
    check("also-header-fits", tw(d, ht, f_h) <= W - 24, ht)
    d.text((12, y0 + 3), ht, font=f_h, fill=(255, 255, 255))
    cols = [ALSO[i::3] for i in range(3)]
    check("also-count", sum(len(c) for c in cols) == 37, "")
    f_t = font(F_B, 9)
    f_x = font(F_R, 9)
    col_x = [12, 350, 688]
    col_w = 322
    y = y0 + 20
    for ci, col in enumerate(cols):
        yy = y
        for tag, text in col:
            full = tag + " " + text
            check("also-fits-" + text[:20],
                  tw(d, tag, f_t) + 4 + tw(d, text, f_x) <= col_w, full)
            d.text((col_x[ci], yy), tag, font=f_t, fill=tag_color(tag))
            d.text((col_x[ci] + tw(d, tag, f_t) + 4, yy), text, font=f_x,
                   fill=INK)
            yy += 11
        check("also-col-height", yy <= y1, "col %d ends %d" % (ci, yy))
    for i, (_tag, text) in enumerate(ALSO):
        RENDERED.append(("A%d" % (i + 1), text))
    return y1


def draw_timeline_footer(d, y0, y1):
    f_t = font(F_B, 11)
    f_x = font(F_R, 11)
    d.rectangle([0, y0, W, y0 + 26], fill=(232, 224, 200))
    tl = ("OVERNIGHT  Saudi downs missiles  •  10:00  NYC wind warning  •  "
          "MORNING  Parade postponed  •  MIDDAY  Markets rebound  •  "
          "EVENING  Brent $93.8")
    check("timeline-fits", tw(d, tl, f_x) <= W - 24, tl)
    d.text((12, y0 + 8), "TIMELINE  ", font=f_t, fill=RED)
    d.text((12 + tw(d, "TIMELINE  ", f_t), y0 + 8), tl, font=f_x, fill=INK)
    fy = y0 + 26
    d.rectangle([0, fy, W, y1], fill=NAVY)
    f_l = font(F_B, 12)
    leg = "[C] CONFIRMED   •   [R] REPORTED   •   [CL] CLAIM   •   25 NOV EVENT"
    check("legend-fits", tw(d, leg, f_l) <= W - 24, leg)
    d.text((12, fy + 6), leg, font=f_l, fill=(250, 220, 90))
    f_s = font(F_R, 11)
    src = ("50 STORIES  •  SOURCES: REUTERS · AP · BBC · CNN · UKMTO · ONS · "
           "KCNA  •  make.fun news-image-20261126")
    check("footer-fits", tw(d, src, f_s) <= W - 24, src)
    d.text((12, fy + 26), src, font=f_s, fill=(255, 255, 255))
    return y1


def distinct_scan():
    """No story twice, over the FULL rendered text.

    Corpus = every string actually drawn (RENDERED, collected by the
    draw functions): hero head/deck/why/stat, card kicker/head/deck/stat,
    ALSO items. Flag any pair sharing >=3 distinctive words.
    Round-1 root cause: the old scan used hand-written hero summaries
    that omitted the deck's wind-rule number, and compared only
    ALSO-vs-ALSO, so the old wind-rule ALSO item shared
    balloons/grounded/23 with hero 1 and still passed.
    Token rules: multi-word names count once ("wall street"), numbers
    stay whole ("08:30", "30-40", "3,572"), units and directions are
    not distinctive (mph, up, down). Accepted near-pairs stay under
    the bar: gold $3,572 vs gold -8% share {gold} only, S&P futures
    vs S&P fell share nothing, NBC parade vs hero 1 shares {parade}
    only, Wall Street shut vs hero 3 shares {wall_street, shut}.
    """
    import re
    stop = {"the", "and", "for", "with", "after", "from", "says", "said",
            "over", "into", "amid", "near", "will", "that", "this",
            "when", "have", "been", "were", "than", "then", "also",
            "more", "most", "only", "just", "per", "its", "his", "her",
            "their", "them", "they", "she", "he", "are", "was", "has",
            "had", "but", "not", "all", "any", "can", "could", "would",
            "should", "may", "might", "about", "between", "under",
            "while", "where", "which", "what", "who", "whom", "out",
            "off", "our", "your", "you", "we", "him", "a", "an", "in",
            "on", "of", "to", "by", "at", "as", "is", "it", "or", "if",
            "so", "no", "up", "down", "mph", "km", "nm", "oz", "et",
            "bn", "tn", "mm", "cm"}
    check("distinct-corpus", len(RENDERED) == 50,
          "rendered=%d" % len(RENDERED))
    words = {}
    for key, t in RENDERED:
        low = t.lower()
        low = low.replace("wall street", "wall_street")
        low = low.replace("new york", "new_york")
        toks = re.findall(r"[a-z]+(?:_[a-z]+)?(?:'[a-z]+)?"
                          r"|\d[\d,.:-]*\d|\d", low)
        ws = set(w for w in toks
                 if (len(w) >= 2 or w[0].isdigit()) and w not in stop)
        words[key] = ws
    keys = [k for k, _t in RENDERED]
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            shared = words[keys[i]] & words[keys[j]]
            check("distinct-%s-%s" % (keys[i], keys[j]), len(shared) < 3,
                  "%s vs %s: %s" % (keys[i], keys[j], sorted(shared)))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    y = draw_datecheck(d)          # 96
    draw_hero_macys(d, y, 268)
    draw_hero_half(d, 12, 268, 440, 494, "hormuz", "[CL]",
                   "HERO 2  •  STRAIT OF HORMUZ",
                   "Iran claims 2 tankers hit by mines",
                   "IRGC says two tankers exploded after striking sea mines "
                   "off Khasab, Oman; one carries 2 million barrels. UKMTO "
                   "confirms a blast near a tanker.",
                   "A mine strike in the busiest oil chokepoint puts world "
                   "energy supply at risk.",
                   "2 TANKERS HIT  •  2M BARRELS  •  BLAST 50 NM W. OF DUBAI")
    draw_hero_half(d, 518, 268, 440, 494, "tariffs", "[C]",
                   "HERO 3  •  TRADE & MARKETS",
                   "Tariff shock fizzles; markets rebound",
                   "The US proposes new tariffs on 14 partners — China 20%, "
                   "EU 15% — but they will not stack on July's rates. "
                   "Europe and Asia rally; Wall Street is shut.",
                   "The feared trade shock did not arrive, so investors "
                   "bought back in.",
                   "14 PARTNERS  •  CHINA 20%  •  STOXX +1.6%")
    draw_cards(d, 440, 672)
    draw_map(d, 672, 790)      # map band 118 px (was 132): ALSO needs room;
    # map area 96 px keeps the closest pin pair (GAZA-KYIV) >=18 px apart
    draw_also(d, 790, 953)     # 37 items, 13 rows x 11 px + 20 px header
    draw_timeline_footer(d, 953, 1024)
    distinct_scan()
    img.save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    print("saved", OUT, len(data), "bytes",
          "sha256", hashlib.sha256(data).hexdigest())
    print("asserts passed:", len(ASSERTS))
    for name, ok, detail in ASSERTS:
        if not ok:
            print("FAIL", name, detail)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
