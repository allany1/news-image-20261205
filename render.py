#!/usr/bin/env python3
"""Render the 5 December 2026 world-news front page (1024x1024 PNG).

Reads stories.json next to this file and draws the whole page with Pillow:
navy masthead, date headline, UTC timeline, numbers band, eleven numbered
story cards with flat vector art strips, a pinned world map, brief columns
and a date-check footer. No network, no clock, no randomness: the same
input always yields the same bytes.
"""

import json
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
NAVY = (10, 30, 60)
RED = (192, 45, 38)
INK = (24, 30, 40)
GREY = (105, 116, 130)
LIGHT = (237, 241, 246)
CARD_BG = (255, 255, 255)
CHIP = {"CONFIRMED": (46, 125, 50), "OFFICIAL": (21, 101, 192), "TODAY": (198, 40, 40)}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F = {
    "mast": font("DejaVuSans-Bold.ttf", 25),
    "mast_small": font("DejaVuSans.ttf", 10),
    "date": font("DejaVuSans-Bold.ttf", 38),
    "kicker": font("DejaVuSans-Bold.ttf", 13),
    "band": font("DejaVuSans-Bold.ttf", 11),
    "time": font("DejaVuSans-Bold.ttf", 11),
    "tl": font("DejaVuSans.ttf", 9),
    "num": font("DejaVuSans-Bold.ttf", 23),
    "num_sup": font("DejaVuSans-Bold.ttf", 11),
    "cap": font("DejaVuSans.ttf", 9),
    "cat": font("DejaVuSans-Bold.ttf", 9),
    "title": font("DejaVuSans-Bold.ttf", 13),
    "sum": font("DejaVuSans.ttf", 10),
    "why": font("DejaVuSans.ttf", 9),
    "src": font("DejaVuSans.ttf", 8),
    "chip": font("DejaVuSans-Bold.ttf", 8),
    "map_title": font("DejaVuSans-Bold.ttf", 12),
    "brief": font("DejaVuSans.ttf", 9),
    "foot": font("DejaVuSans.ttf", 9),
    "foot_b": font("DejaVuSans-Bold.ttf", 10),
    "pin": font("DejaVuSans-Bold.ttf", 9),
    "card_no": font("DejaVuSans-Bold.ttf", 11),
}


def wrap(draw, text, fnt, width):
    """Greedy word wrap using real text widths; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, limit):
    lines = wrap(draw, text, fnt, width)
    assert len(lines) <= limit, "overflow: %r -> %d lines" % (text, len(lines))
    return lines


SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def sup(n):
    return str(n).translate(SUP)


# ---------------------------------------------------------------- art strips

def art_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 50, 79))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(46, 90, 122))
    d.rectangle([x + 95, y + 12, x + 235, y + 22], fill=(18, 18, 18))
    for i, c in enumerate([(198, 40, 40), (232, 180, 40), (46, 125, 50)]):
        d.rectangle([x + 105 + i * 42, y + 4, x + 135 + i * 42, y + 12], fill=c)
    d.line([x + 250, y + 2, x + 290, y + 28], fill=(255, 255, 255), width=3)
    d.ellipse([x + 252, y + 2, x + 292, y + 28], outline=(255, 255, 255), width=3)


def art_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 208, 226))
    d.rectangle([x, y + h - 7, x + w, y + h], fill=(70, 120, 160))
    cx, cy = x + w // 2, y + 12
    d.ellipse([cx - 12, cy - 5, cx + 12, cy + 5], fill=(40, 40, 40))
    for dx in (-16, 16):
        d.line([cx + dx - 8, cy - 8, cx + dx + 8, cy - 8], fill=(40, 40, 40), width=2)
        d.line([cx + dx, cy - 5, cx + dx, cy + 2], fill=(40, 40, 40), width=2)
    d.line([cx, cy + 5, cx, cy + 12], fill=(40, 40, 40), width=2)


def art_talks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 226, 208))
    flags = [[(60, 90, 160), (255, 255, 255), (198, 40, 40)],
             [(255, 255, 255), (30, 90, 160), (198, 40, 40)],
             [(40, 110, 200), (240, 210, 40), (40, 110, 200)]]
    for i, bands in enumerate(flags):
        fx = x + 95 + i * 45
        for j, c in enumerate(bands):
            d.rectangle([fx, y + 4 + j * 6, fx + 34, y + 10 + j * 6], fill=c)
        d.line([fx, y + 4, fx, y + 26], fill=(90, 90, 90), width=2)
    d.line([x + 20, y + 26, x + w - 20, y + 26], fill=(120, 100, 70), width=2)


def art_crowd(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 227, 201))
    for i in range(7):
        cx = x + 45 + i * 38
        d.ellipse([cx - 8, y + 6, cx + 8, y + 20], fill=(90, 60, 40))
        d.pieslice([cx - 13, y + 18, cx + 13, y + 34], 180, 360, fill=(60, 90, 140))
    d.rectangle([x + 250, y + 2, x + 292, y + 16], fill=(198, 40, 40))
    d.line([x + 271, y + 16, x + 271, y + 26], fill=(90, 60, 40), width=2)


def art_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(122, 31, 13))
    d.pieslice([x + 120, y - 6, x + 220, y + 40], 180, 360, fill=(40, 20, 10))
    for pts, c in [([(165, 28), (150, 8), (160, 8), (168, 18)],
                    (240, 120, 30)),
                   ([(185, 28), (172, 12), (182, 12), (188, 20)],
                    (250, 200, 60))]:
        d.polygon([(x + px, y + py) for px, py in pts], fill=c)
    d.rectangle([x + 250, y + 16, x + 300, y + 28], fill=(240, 200, 90))


def art_atom(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 58, 95))
    cx, cy = x + 160, y + 15
    for rx, ry in [(52, 10), (40, 12), (52, 10)]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(150, 190, 230))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(250, 200, 60))
    d.ellipse([cx + 40, cy - 12, cx + 46, cy - 6], fill=(255, 255, 255))


def art_podium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 74, 107))
    d.polygon([(x + 145, y + 12), (x + 180, y + 12), (x + 175, y + 28),
               (x + 150, y + 28)], fill=(120, 90, 60))
    d.line([x + 185, y + 4, x + 185, y + 12], fill=(200, 200, 200), width=2)
    d.ellipse([x + 181, y + 1, x + 189, y + 7], fill=(30, 30, 30))
    d.rectangle([x + 240, y + 4, x + 268, y + 14], fill=(198, 40, 40))
    d.rectangle([x + 240, y + 14, x + 268, y + 24], fill=(255, 255, 255))


def art_growth(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 241, 228))
    bars = [8, 13, 18, 24]
    for i, bh in enumerate(bars):
        bx = x + 120 + i * 28
        d.rectangle([bx, y + 28 - bh, bx + 18, y + 28], fill=(46, 125, 50))
    d.line([x + 115, y + 4, x + 225, y + 2], fill=(198, 40, 40), width=2)
    d.polygon([(x + 225, y + 2), (x + 216, y - 1), (x + 216, y + 6)],
              fill=(198, 40, 40))


def art_virus(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(246, 232, 232))
    cx, cy = x + 160, y + 15
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        x1, y1 = cx + 10 * math.cos(a), cy + 10 * math.sin(a)
        x2, y2 = cx + 14 * math.cos(a), cy + 14 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=(140, 40, 40), width=2)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(180, 60, 60))


def art_press(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 237, 243))
    d.rounded_rectangle([x + 150, y + 3, x + 170, y + 17], 6, fill=(50, 50, 50))
    for yy in (7, 11):
        d.line([x + 152, y + yy, x + 168, y + yy], fill=(200, 200, 200), width=1)
    d.line([x + 160, y + 17, x + 160, y + 28], fill=(50, 50, 50), width=2)
    for cx in (210, 240, 270):
        d.ellipse([x + cx - 4, y + 6, x + cx + 4, y + 14], fill=(250, 200, 60))


def art_summit(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(227, 236, 245))
    d.ellipse([x + 240, y + 3, x + 258, y + 21], fill=(250, 200, 60))
    d.polygon([(x + 120, y + 28), (x + 150, y + 6), (x + 180, y + 28)],
              fill=(70, 100, 130))
    d.polygon([(x + 170, y + 28), (x + 195, y + 12), (x + 220, y + 28)],
              fill=(100, 130, 160))
    for fx, c in [(130, (198, 40, 40)), (215, (30, 90, 160))]:
        d.line([x + fx, y + 2, x + fx, y + 14], fill=(90, 90, 90), width=2)
        d.polygon([(x + fx, y + 2), (x + fx + 14, y + 5), (x + fx, y + 8)],
                  fill=c)


ART = {"tanker": art_tanker, "drone": art_drone, "talks": art_talks,
       "crowd": art_crowd, "fire": art_fire, "atom": art_atom,
       "podium": art_podium, "growth": art_growth, "virus": art_virus,
       "press": art_press, "summit": art_summit}

ART_BG = {"tanker": (22, 50, 79), "drone": (178, 208, 226),
          "talks": (233, 226, 208), "crowd": (242, 227, 201),
          "fire": (122, 31, 13), "atom": (30, 58, 95),
          "podium": (46, 74, 107), "growth": (232, 241, 228),
          "virus": (246, 232, 232), "press": (233, 237, 243),
          "summit": (227, 236, 245)}

# ---------------------------------------------------------------- world map

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 73),
     (-75, 72), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 16), (-100, 20), (-105, 22),
     (-110, 25), (-115, 30), (-125, 40), (-125, 48), (-135, 58),
     (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 70), (-20, 74), (-30, 80),
     (-55, 78), (-60, 72)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -15), (-40, -25), (-50, -30), (-60, -38), (-65, -45),
     (-70, -52), (-73, -45), (-73, -35), (-75, -20), (-80, -10)],
    [(-10, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 20), (43, 12), (48, 11), (51, 10), (46, 0), (40, -10),
     (35, -18), (30, -25), (25, -33), (18, -35), (12, -18), (10, -5),
     (5, 5), (-5, 5), (-10, 10), (-15, 25)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (20, 54), (24, 58), (28, 60), (30, 62), (30, 68),
     (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (160, 55), (150, 50),
     (140, 40), (130, 35), (122, 30), (115, 22), (108, 18), (105, 10),
     (100, 8), (95, 15), (90, 22), (85, 20), (80, 15), (75, 8),
     (72, 20), (65, 25), (58, 25), (52, 27), (48, 29), (44, 29),
     (40, 32), (35, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (125, -32), (135, -35),
     (142, -38), (150, -37), (153, -27), (146, -19), (142, -11),
     (136, -12), (132, -11), (126, -14), (122, -17), (118, -20)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -8),
     (142, -8), (138, -7), (134, -4)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (141, 40), (138, 36), (134, 34), (131, 33)],
]

PIN_SHIFT = {1: (12, -13), 2: (-20, 11), 3: (16, 12), 7: (-15, -12),
             8: (15, 11), 11: (17, -12)}


def project(lon, lat, mx, my, mw, mh):
    x = mx + (lon + 168) / 358.0 * mw
    y = my + (84 - lat) / 142.0 * mh
    return x, y


def draw_map(d, cards, mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=(226, 234, 242))
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=(190, 200, 214), outline=(255, 255, 255))
    for card in cards:
        tx, ty = project(card["lon"], card["lat"], mx, my, mw, mh)
        dx, dy = PIN_SHIFT.get(card["id"], (0, 0))
        px, py = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            d.line([tx, ty, px, py], fill=RED, width=1)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                  outline=(255, 255, 255), width=2)
        label = str(card["id"])
        tw = d.textlength(label, font=F["pin"])
        d.text((px - tw / 2, py - 6), label, font=F["pin"],
               fill=(255, 255, 255))


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    cards = data["cards"]
    total = data["total_stories"]

    # ---- masthead
    d.rectangle([0, 0, W, 58], fill=NAVY)
    d.text((16, 15), "THE WORLD IN ONE DAY", font=F["mast"], fill=(255, 255, 255))
    right = "%d SOURCED STORIES · 6 CONTINENTS · ALL 5 DEC 2026 · UTC" % total
    d.text((W - 16 - d.textlength(right, font=F["mast_small"]), 22), right,
           font=F["mast_small"], fill=(200, 212, 228))

    # ---- date headline + red kicker
    d.text((16, 66), data["date_label"], font=F["date"], fill=NAVY)
    d.text((16, 116), data["kicker"], font=F["kicker"], fill=RED)

    # ---- UTC timeline band
    d.rectangle([0, 146, W, 198], fill=LIGHT)
    d.text((16, 166), "THE DAY IN UTC", font=F["band"], fill=NAVY)
    col_w = (W - 32 - 150) / 6.0
    for i, item in enumerate(data["timeline"]):
        x = 178 + i * col_w
        d.text((x, 150), item["time"], font=F["time"], fill=RED)
        for j, line in enumerate(fit_lines(d, item["event"], F["tl"],
                                           col_w - 10, 3)):
            d.text((x, 166 + j * 11), line, font=F["tl"], fill=INK)

    # ---- numbers band
    d.text((16, 204), data["weekday"] + " IN NUMBERS", font=F["band"],
           fill=NAVY)
    col_w = (W - 32) / 6.0
    for i, num in enumerate(data["numbers"]):
        x = 16 + i * col_w
        ref = num["ref"]
        ref_txt = sup(ref) if isinstance(ref, int) else ""
        d.text((x, 220), num["value"], font=F["num"], fill=NAVY)
        if ref_txt:
            vx = x + d.textlength(num["value"], font=F["num"]) + 2
            d.text((vx, 220), ref_txt, font=F["num_sup"], fill=RED)
        for j, line in enumerate(fit_lines(d, num["caption"], F["cap"],
                                           col_w - 8, 2)):
            d.text((x, 248 + j * 11), line, font=F["cap"], fill=GREY)

    # ---- story cards: 3 + 3 + 3 + 2
    grid_top, row_h, gap = 272, 126, 6
    card_w = (W - 32 - 2 * 10) // 3
    for idx, card in enumerate(cards):
        row, col = divmod(idx, 3)
        if idx >= 9:
            col = idx - 9
            card_w2 = (W - 32 - 10) // 2
            x = 16 + col * (card_w2 + 10)
            cw = card_w2
        else:
            x = 16 + col * (card_w + 10)
            cw = card_w
        y = grid_top + row * (row_h + gap)
        d.rectangle([x, y, x + cw, y + row_h], outline=(205, 212, 222),
                    fill=CARD_BG)
        d.rectangle([x + 1, y + 1, x + cw - 1, y + 31],
                    fill=ART_BG[card["art"]])
        ax = x + 1 + max(0, (cw - 324) // 2)
        ART[card["art"]](d, ax, y + 1, 322, 30)
        d.rectangle([x + 1, y + 1, x + 27, y + 31], fill=RED)
        num = "%02d" % card["id"]
        d.text((x + 5, y + 9), num, font=F["card_no"], fill=(255, 255, 255))
        chip_txt = card["status"]
        chip_w = d.textlength(chip_txt, font=F["chip"]) + 12
        chip_x = x + cw - 8 - chip_w
        d.rounded_rectangle([chip_x, y + 33, x + cw - 8, y + 46], 3,
                            fill=CHIP[chip_txt])
        d.text((chip_x + 6, y + 35), chip_txt, font=F["chip"],
               fill=(255, 255, 255))
        d.text((x + 8, y + 36),
               card["category"] + " · " + card["place"].upper(),
               font=F["cat"], fill=RED)
        for j, line in enumerate(fit_lines(d, card["title"], F["title"],
                                           cw - 16, 2)):
            d.text((x + 8, y + 50 + j * 15), line, font=F["title"], fill=INK)
        for j, line in enumerate(fit_lines(d, card["summary"], F["sum"],
                                           cw - 16, 2)):
            d.text((x + 8, y + 82 + j * 12), line, font=F["sum"], fill=INK)
        why = fit_lines(d, "WHY IT MATTERS: " + card["why"], F["why"],
                        cw - 16, 1)
        d.text((x + 8, y + 106), why[0], font=F["why"], fill=(90, 60, 20))
        d.text((x + 8, y + 120), card["source"], font=F["src"],
               fill=GREY)

    # ---- bottom: map + briefs
    base = 800
    d.text((16, base + 6), "WHERE IT HAPPENED", font=F["map_title"], fill=NAVY)
    draw_map(d, cards, 20, base + 30, 480, 146)
    bx = 516
    d.text((bx, base + 6), "ALSO ON " + data["weekday"], font=F["map_title"],
           fill=NAVY)
    briefs = data["briefs"]
    half = (len(briefs) + 1) // 2
    for ci in range(2):
        cx = bx + ci * 252
        for ri, item in enumerate(briefs[ci * half:(ci + 1) * half]):
            yy = base + 32 + ri * 16
            main = "• " + item["text"]
            tail = "— " + item["source"]
            fnt = F["brief"]
            for size in (9, 8, 7):
                fnt = font("DejaVuSans.ttf", size)
                if d.textlength(main + " " + tail, font=fnt) <= 236:
                    break
            d.text((cx, yy), main, font=fnt, fill=INK)
            sx = cx + d.textlength(main, font=fnt) + 3
            d.text((sx, yy), tail, font=fnt, fill=GREY)

    # ---- footer: date check + legend
    d.line([16, 984, W - 16, 984], fill=(205, 212, 222), width=1)
    d.text((16, 992), "DATE CHECK", font=F["foot_b"], fill=RED)
    excl = "Excluded as prior-day news: " + " · ".join(data["date_check"])
    d.text((108, 993), excl, font=F["foot"], fill=GREY)
    d.text((16, 1008), "Status:  CONFIRMED = verified  ·  OFFICIAL = source statement  ·  TODAY = reported today",
           font=F["foot"], fill=GREY)
    tail = "All %d items dated 5 Dec 2026 · Sourced" % total
    d.text((W - 16 - d.textlength(tail, font=F["foot"]), 1008), tail,
           font=F["foot"], fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("saved", out, img.size, size, "bytes")
    assert img.size == (1024, 1024) and size <= 1024 * 1024


if __name__ == "__main__":
    main()
