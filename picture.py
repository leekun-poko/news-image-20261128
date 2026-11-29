"""Draw the one-image summary of Saturday 28 November 2026.

Layout, top to bottom: masthead, a big-numbers strip, a region band
with story counts, a UTC timeline of report times, three large scene
cards, twelve mid scene cards, twenty-one compact numbered briefs,
then a world map with a numbered pin for every story beside a
date-check box listing what was deliberately left out.
"""
import math

from PIL import Image, ImageDraw, ImageFont

from day_data import BIG_NUMBERS, EXCLUDED, REGIONS, STORIES, TIMELINE

W = H = 1024
BG = (247, 243, 235)
INK = (18, 24, 38)
PAPER = (255, 253, 248)
GREY = (96, 100, 110)
RED = (178, 32, 44)

FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)

F_TITLE = font("DejaVuSerif-Bold.ttf", 30)
F_SUB = font("DejaVuSans.ttf", 13)
F_BIG = font("DejaVuSans-Bold.ttf", 25)
F_BIGCAP = font("DejaVuSans.ttf", 9)
F_BAND = font("DejaVuSans-Bold.ttf", 11)
F_TIME = font("DejaVuSans.ttf", 10)
F_H1 = font("DejaVuSans-Bold.ttf", 16)
F_B1 = font("DejaVuSans.ttf", 11)
F_H2 = font("DejaVuSans-Bold.ttf", 11)
F_B2 = font("DejaVuSans.ttf", 9)
F_LIST = font("DejaVuSans.ttf", 10)
F_LISTB = font("DejaVuSans-Bold.ttf", 10)
F_SMALL = font("DejaVuSans.ttf", 9)
F_PIN = font("DejaVuSans-Bold.ttf", 8)

def _rgb(hexcode):
    return tuple(int(hexcode[i:i + 2], 16) for i in (1, 3, 5))


REGION_COLOUR = {name: _rgb(code) for name, code in REGIONS}


def wrap(d, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def scene(d, box, tag, colour):
    """A small flat scene for a story, drawn from simple shapes."""
    x0, y0, x1, y1 = box
    sky = tuple(min(255, c + 70) for c in colour)
    d.rectangle(box, fill=sky)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    w, h = x1 - x0, y1 - y0
    dark = (30, 34, 44)
    if tag == "balloon":
        d.ellipse([cx - 16, y0 + 6, cx + 16, y0 + 44], fill=(220, 60, 60))
        d.polygon([(cx - 8, y0 + 42), (cx + 8, y0 + 42), (cx + 5, y1 - 8), (cx - 5, y1 - 8)], fill=dark)
        d.ellipse([cx + 24, y0 + 14, cx + 44, y0 + 40], fill=(240, 170, 40))
    elif tag in ("ballot", "parliament"):
        d.rectangle([x0 + 14, cy - 4, x1 - 14, y1 - 8], fill=PAPER, outline=dark, width=2)
        d.polygon([(x0 + 10, cy - 4), (x1 - 10, cy - 4), (cx, y0 + 8)], fill=dark)
        # columns on the facade, a flag over the roof, and a ballot
        # box with a paper slip going into its slot in front
        for i in range(4):
            px = x0 + 22 + i * (w - 44) // 3
            d.line([px, cy - 1, px, y1 - 11], fill=(150, 150, 158), width=2)
        d.line([cx, y0 + 8, cx, y0 + 3], fill=dark, width=2)
        d.polygon([(cx, y0 + 3), (cx + 13, y0 + 6), (cx, y0 + 9)], fill=(198, 44, 52))
        d.rectangle([cx - 22, cy + 3, cx - 2, cy + 13], fill=(240, 240, 244), outline=dark, width=2)
        d.line([cx - 20, cy + 5, cx - 4, cy + 5], fill=dark, width=2)
        d.polygon([(cx - 16, cy - 6), (cx - 6, cy - 6), (cx - 8, cy + 4), (cx - 14, cy + 4)], fill=(255, 255, 255), outline=dark)
        d.rectangle([cx - 10, cy + 4, cx + 14, cy + 12], fill=(255, 255, 255), outline=RED, width=2)
        d.line([cx - 4, cy + 8, cx + 1, cy + 11], fill=RED, width=2)
        d.line([cx + 1, cy + 11, cx + 10, cy + 5], fill=RED, width=2)
        # two voters as simple silhouettes at the door: a round head
        # over a filled trapezoid of shoulders and coat
        for vx in (x0 + 30, x1 - 34):
            d.ellipse([vx - 4, cy + 0, vx + 4, cy + 8], fill=dark)
            d.polygon([(vx - 8, y1 - 9), (vx + 8, y1 - 9), (vx + 4, cy + 7), (vx - 4, cy + 7)], fill=dark)
    elif tag == "burst":
        # a depot building on the left, a ground line, then the blast
        # itself with smoke above it and debris flying out of it
        d.rectangle([x0 + 8, cy - 2, x0 + 34, y1 - 10], fill=(120, 96, 74), outline=dark, width=2)
        d.polygon([(x0 + 6, cy - 2), (x0 + 36, cy - 2), (x0 + 21, cy - 14)], fill=(90, 70, 54))
        d.rectangle([x0 + 17, cy + 4, x0 + 25, y1 - 10], fill=dark)
        d.line([x0 + 6, y1 - 9, x1 - 6, y1 - 9], fill=dark, width=2)
        for dx, dy, r in ((-22, 8, 12), (0, -6, 17), (24, 6, 13), (0, 14, 10)):
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(232, 120, 40))
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(250, 200, 60))
        for sx, sy, sr in ((-6, -26, 7), (10, -30, 9), (24, -24, 6)):
            d.ellipse([cx + sx - sr, cy + sy - sr, cx + sx + sr, cy + sy + sr], fill=(105, 105, 112))
        for ang in (-30, -8, 18, 42):
            ex = cx + int(34 * math.cos(math.radians(ang)))
            ey = cy + int(26 * math.sin(math.radians(ang)))
            d.line([cx, cy, ex, ey], fill=(90, 60, 30), width=2)
            d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=(90, 60, 30))
    elif tag == "boat":
        d.rectangle([x0, cy + 12, x1, y1], fill=(60, 110, 170))
        d.polygon([(x0 + 18, cy + 12), (x1 - 18, cy + 12), (x1 - 30, cy + 26), (x0 + 30, cy + 26)], fill=dark)
        d.line([cx, y0 + 8, cx, cy + 12], fill=dark, width=3)
        d.polygon([(cx, y0 + 8), (cx, cy + 10), (cx + 16, cy + 10)], fill=(250, 240, 200))
    elif tag == "submarine":
        d.rectangle([x0, cy + 6, x1, y1], fill=(50, 90, 150))
        d.ellipse([x0 + 14, cy - 2, x1 - 14, cy + 16], fill=dark)
        d.rectangle([cx - 4, y0 + 10, cx + 8, cy], fill=dark)
    elif tag == "jet":
        d.polygon([(x0 + 14, cy + 8), (cx + 6, y0 + 10), (x1 - 12, cy - 2), (cx, cy + 4), (cx - 16, cy + 14)], fill=dark)
        d.line([x0 + 10, y1 - 10, cx - 10, cy + 12], fill=(255, 255, 255), width=2)
    elif tag == "bank":
        d.polygon([(x0 + 12, cy - 16), (x1 - 12, cy - 16), (cx, y0 + 6)], fill=dark)
        for i in range(4):
            px = x0 + 18 + i * (w - 36) // 3
            d.rectangle([px - 3, cy - 12, px + 3, cy + 12], fill=dark)
        d.rectangle([x0 + 12, cy + 14, x1 - 12, cy + 19], fill=dark)
    elif tag == "cloud":
        d.ellipse([cx - 30, cy - 12, cx + 4, cy + 12], fill=(255, 255, 255))
        d.ellipse([cx - 6, cy - 20, cx + 32, cy + 12], fill=(255, 255, 255))
        d.polygon([(cx + 2, cy - 2), (cx - 8, cy + 12), (cx + 2, cy + 12), (cx - 4, cy + 24)], fill=(240, 180, 30))
    elif tag == "vial":
        d.rectangle([cx - 8, y0 + 12, cx + 8, y1 - 10], fill=(230, 245, 240), outline=dark, width=2)
        d.rectangle([cx - 8, cy, cx + 8, y1 - 10], fill=(60, 170, 90))
        d.rectangle([cx - 11, y0 + 6, cx + 11, y0 + 13], fill=dark)
    elif tag == "school":
        d.rectangle([x0 + 16, cy - 6, x1 - 16, y1 - 8], fill=(250, 235, 200), outline=dark, width=2)
        d.polygon([(x0 + 12, cy - 6), (x1 - 12, cy - 6), (cx, y0 + 6)], fill=(170, 50, 40))
        d.rectangle([cx - 6, cy + 8, cx + 6, y1 - 8], fill=dark)
        # windows in two rows, a flag on the roof peak, a path to the
        # door and bushes along the front wall
        for wy in (cy + 1, cy + 13):
            for wx in (x0 + 24, x0 + 44, x1 - 52, x1 - 32):
                d.rectangle([wx, wy, wx + 11, wy + 8], fill=(140, 180, 210), outline=dark)
        d.line([cx, y0 + 6, cx, y0 - 1], fill=dark, width=2)
        d.polygon([(cx, y0 - 1), (cx + 14, y0 + 2), (cx, y0 + 5)], fill=(40, 110, 70))
        d.polygon([(cx - 5, y1 - 8), (cx + 5, y1 - 8), (cx + 9, y1 - 1), (cx - 9, y1 - 1)], fill=(196, 178, 150))
        for bx in (x0 + 20, x0 + 38, x1 - 48, x1 - 30):
            d.ellipse([bx, y1 - 13, bx + 13, y1 - 5], fill=(74, 138, 84))
    elif tag == "pitch":
        d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], fill=(50, 140, 70))
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=(255, 255, 255), width=2)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 255, 255))
    elif tag == "scale":
        d.line([cx, y0 + 8, cx, y1 - 12], fill=dark, width=3)
        d.line([cx - 26, y0 + 14, cx + 26, y0 + 14], fill=dark, width=3)
        d.polygon([(cx - 26, y0 + 14), (cx - 36, y0 + 30), (cx - 16, y0 + 30)], fill=dark)
        d.polygon([(cx + 26, y0 + 14), (cx + 16, y0 + 30), (cx + 36, y0 + 30)], fill=dark)
    else:  # generic: sun over a horizon with a marker flag
        d.ellipse([x1 - 34, y0 + 6, x1 - 12, y0 + 28], fill=(245, 190, 60))
        d.line([x0, y1 - 12, x1, y1 - 12], fill=dark, width=2)
        d.line([cx - 14, y1 - 12, cx - 14, cy - 8], fill=dark, width=3)
        d.polygon([(cx - 14, cy - 8), (cx + 8, cy - 2), (cx - 14, cy + 4)], fill=RED)


def card(d, box, n, story, big=False):
    region, lat, lon, head, body, source, tag = story
    colour = REGION_COLOUR[region]
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=PAPER, outline=(210, 204, 190))
    d.rectangle([x0, y0, x0 + 5, y1], fill=colour)
    hf, bf = (F_H1, F_B1) if big else (F_H2, F_B2)
    scene_h = 60 if big else 28
    scene(d, (x0 + 9, y0 + 6, x1 - 6, y0 + 6 + scene_h), tag, colour)
    # Layout guard: some scene shapes (a boat's hull, a lightning bolt)
    # are drawn a few pixels below their box. Repaint the card body in
    # paper colour before any text goes down, so a scene can never
    # strike through a headline or a body line again.
    d.rectangle([x0 + 6, y0 + 6 + scene_h, x1 - 1, y1 - 1], fill=PAPER)
    ty = y0 + 12 + scene_h
    d.ellipse([x0 + 9, ty, x0 + 29, ty + 20], fill=colour)
    d.text((x0 + 19, ty + 10), str(n), font=F_PIN, fill=(255, 255, 255), anchor="mm")
    lines = wrap(d, head, hf, x1 - x0 - 42)
    for ln in lines[:2]:
        d.text((x0 + 34, ty), ln, font=hf, fill=INK)
        ty += 19 if big else 14
    ty = max(ty + 2, y0 + 12 + scene_h + 23)
    for ln in wrap(d, body, bf, x1 - x0 - 16)[:3 if big else 2]:
        d.text((x0 + 10, ty), ln, font=bf, fill=(45, 48, 58))
        ty += 15 if big else 12
    sw = d.textlength(source, font=F_SMALL)
    d.rectangle([x1 - 12 - sw, y0 + 8, x1 - 6, y0 + 20], fill=PAPER)
    d.text((x1 - 9 - sw, y0 + 10), source, font=F_SMALL, fill=GREY)


# A rough world outline as (lon, lat) polylines, just detailed enough
# for the numbered pins to sit on recognisable continents.
COAST = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-80, 62), (-78, 58), (-85, 55), (-92, 57), (-95, 50), (-90, 48), (-84, 46), (-76, 44), (-70, 42), (-74, 38), (-76, 34), (-80, 30), (-81, 25), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 15), (-86, 12), (-83, 9), (-79, 9), (-77, 7), (-80, 9), (-85, 13), (-90, 14), (-95, 16), (-100, 18), (-105, 22), (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 42), (-124, 47), (-128, 52), (-133, 57), (-140, 60), (-152, 60), (-162, 62), (-168, 66)],
    [(-77, 7), (-75, 10), (-72, 12), (-64, 10), (-60, 8), (-52, 5), (-50, 0), (-44, -3), (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-57, -38), (-62, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-73, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -20), (-75, -15), (-79, -8), (-80, -4), (-80, 1), (-77, 4), (-77, 7)],
    [(-9, 43), (-2, 44), (0, 46), (-2, 49), (2, 51), (5, 53), (8, 55), (8, 57), (18, 56), (21, 60), (24, 59), (28, 60), (30, 62), (28, 66), (32, 70), (45, 68), (60, 69), (75, 68), (90, 67), (105, 66), (120, 67), (135, 66), (150, 65), (162, 64), (170, 66), (178, 65), (178, 62), (162, 60), (158, 55), (156, 51), (142, 50), (140, 44), (135, 40), (129, 36), (122, 32), (120, 26), (114, 23), (108, 18), (106, 10), (104, 6), (100, 8), (98, 14), (94, 17), (91, 22), (88, 22), (86, 20), (80, 15), (77, 8), (73, 16), (72, 20), (68, 23), (66, 25), (61, 25), (57, 26), (52, 26), (50, 29), (48, 30), (50, 26), (55, 26), (59, 23), (58, 20), (55, 17), (52, 15), (45, 12), (43, 12), (40, 15), (38, 20), (36, 28), (34, 31), (36, 36), (30, 36), (27, 37), (23, 36), (22, 38), (19, 40), (15, 40), (12, 42), (8, 44), (3, 43), (-2, 37), (-6, 36), (-9, 38), (-9, 43)],
    [(-6, 35), (-10, 31), (-15, 25), (-17, 20), (-17, 15), (-16, 12), (-13, 8), (-8, 5), (-3, 5), (2, 6), (6, 4), (9, -1), (10, -6), (12, -12), (13, -18), (14, -24), (16, -30), (18, -34), (20, -35), (26, -34), (30, -30), (32, -26), (35, -22), (36, -18), (38, -14), (40, -10), (41, -4), (42, 0), (48, 5), (51, 10), (48, 11), (44, 11), (40, 15), (38, 22), (35, 28), (33, 31), (32, 31), (30, 32), (25, 32), (20, 32), (15, 32), (11, 34), (10, 37), (8, 37), (0, 36), (-6, 35)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32), (133, -32), (136, -35), (138, -36), (140, -38), (144, -38), (147, -39), (150, -37), (152, -32), (153, -27), (152, -22), (150, -18), (146, -14), (143, -11), (142, -11), (141, -14), (140, -18), (139, -20), (136, -22), (135, -26), (134, -30), (132, -32), (130, -31), (129, -32), (124, -33), (118, -35), (115, -34), (114, -28), (113, -22)],
    [(167, -46), (170, -44), (173, -42), (174, -40), (176, -38), (178, -37), (176, -40), (174, -42), (171, -44), (168, -47), (167, -46)],
]


def draw_map(d, box, stories):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(225, 233, 240), outline=(180, 188, 198))
    def pt(lat, lon):
        return (x0 + (lon + 180) / 360 * (x1 - x0), y0 + (78 - lat) / 140 * (y1 - y0))
    for line in COAST:
        pts = [pt(lat, lon) for lon, lat in line]
        d.line(pts + [pts[0]], fill=(120, 140, 120), width=1)
    used = []
    for i, s in enumerate(stories, 1):
        region, lat, lon = s[0], s[1], s[2]
        ox, oy = pt(lat, lon)
        # Wider deterministic spiral spread (the approach the next
        # day's room also used, pushed further): pins in the dense
        # Europe / Middle East cluster move out along a spiral until
        # they sit at least 19px from every pin already placed, so
        # two-digit numbers stay readable even at thumbnail size.
        # The search is bounded and pins are clamped inside the box.
        px, py = ox, oy
        for step in range(120):
            if all((px - a) ** 2 + (py - b) ** 2 >= 361 for a, b in used):
                break
            ang = step * 2.39996  # golden angle, even spread
            rad = 4.2 * (step ** 0.5) * 2.2
            px = int(ox + rad * math.cos(ang))
            py = int(oy + rad * math.sin(ang))
            px = max(x0 + 9, min(x1 - 9, px))
            py = max(y0 + 16, min(y1 - 9, py))
        used.append((px, py))
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=REGION_COLOUR[region], outline=(255, 255, 255))
        d.text((px, py), str(i), font=F_PIN, fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 6, y0 + 5), "WHERE IT HAPPENED - one pin per story", font=F_BAND, fill=INK)


def build():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # masthead
    d.rectangle([0, 0, W, 62], fill=INK)
    d.text((16, 31), "THE WORLD ON SATURDAY", font=F_TITLE, fill=(255, 250, 238), anchor="lm")
    d.text((1008, 22), "28 NOVEMBER 2026", font=font("DejaVuSans-Bold.ttf", 21), fill=(250, 200, 90), anchor="ra")
    d.text((1008, 46), "36 stories - 7 regions - one day, in one image", font=F_SUB, fill=(220, 224, 232), anchor="ra")
    # big numbers
    y = 64
    cw = (W - 32) // 6
    for i, (num, cap) in enumerate(BIG_NUMBERS):
        x = 16 + i * cw
        d.text((x, y), num, font=F_BIG, fill=RED)
        for j, ln in enumerate(wrap(d, cap, F_BIGCAP, cw - 8)[:2]):
            d.text((x, y + 32 + j * 11), ln, font=F_BIGCAP, fill=GREY)
    # region band, two rows so the one-story regions stay readable
    counts = {}
    for s in STORIES:
        counts[s[0]] = counts.get(s[0], 0) + 1
    total_w = W - 32
    rows = [[n for n, _ in REGIONS[:5]], [n for n, _ in REGIONS[5:]]]
    y = 120
    for row in rows:
        row_total = sum(counts[n] for n in row)
        x = 16
        for name in row:
            colour = dict(REGIONS)[name]
            seg = total_w * counts[name] // row_total if len(row) > 2 else 240
            d.rectangle([x, y, x + seg - 3, y + 20], fill=colour)
            d.text((x + (seg - 3) // 2, y + 10), "%s %d" % (name.upper(), counts[name]), font=F_BAND, fill=(255, 255, 255), anchor="mm")
            x += seg
        y += 24
    # timeline, one short line per stop
    y = 176
    d.line([24, y + 8, W - 24, y + 8], fill=(170, 174, 184), width=2)
    short = ["OpenAI sues Apple", "Kunar blast", "Macy's parade, NYC", "Brentford kick-off", "Myanmar toll", "Falklands ruling"]
    for i, (t, label) in enumerate(TIMELINE):
        x = 40 + i * (W - 80) // (len(TIMELINE) - 1)
        d.ellipse([x - 4, y + 4, x + 4, y + 12], fill=RED)
        anchor = "lm" if i == 0 else ("rm" if i == len(TIMELINE) - 1 else "mm")
        d.text((x, y + 19), t + " UTC", font=F_TIME, fill=INK, anchor=anchor)
        d.text((x, y + 31), short[i], font=F_TIME, fill=GREY, anchor=anchor)
    # featured cards: stories 29, 9, 30 (indexes 28, 8, 29)
    featured = [29, 9, 30]
    rest = [i for i in range(1, 37) if i not in featured]
    mid = [1, 2, 10, 14, 17, 19, 24, 25, 32, 36, 18, 23]
    briefs = [i for i in rest if i not in mid]
    y = 224
    cw = (W - 32 - 16) // 3
    for k, n in enumerate(featured):
        card(d, (16 + k * (cw + 8), y, 16 + k * (cw + 8) + cw, y + 156), n, STORIES[n - 1], big=True)
    # mid cards, 4 across x 3 rows
    y = 386
    cw = (W - 32 - 24) // 4
    for k, n in enumerate(mid):
        r, c = divmod(k, 4)
        card(d, (16 + c * (cw + 8), y + r * 100, 16 + c * (cw + 8) + cw, y + r * 100 + 94), n, STORIES[n - 1])
    # briefs, 3 columns x 7 rows, up to two lines each
    y = 692
    cw = (W - 32 - 16) // 3
    for k, n in enumerate(briefs):
        c, r = divmod(k, 7)
        x = 16 + c * (cw + 8)
        yy = y + r * 19
        region, lat, lon, head, body, source, tag = STORIES[n - 1]
        colour = REGION_COLOUR[region]
        d.ellipse([x, yy, x + 15, yy + 15], fill=colour)
        d.text((x + 7.5, yy + 7.5), str(n), font=F_PIN, fill=(255, 255, 255), anchor="mm")
        txt = head + " - " + source
        lines = wrap(d, txt, F_LIST, cw - 20)
        d.text((x + 19, yy + 1), " ".join(lines), font=F_LIST, fill=INK)
    # bottom: map + date-check box
    y = 830
    draw_map(d, (16, y, 560, 986), STORIES)
    x = 572
    d.rectangle([x, y, W - 16, 986], fill=(238, 232, 218), outline=(190, 182, 160))
    d.text((x + 10, y + 8), "DATE CHECK - LOOKED AT, AND LEFT OUT ON PURPOSE", font=F_BAND, fill=INK)
    ty = y + 26
    for item in EXCLUDED:
        for ln in wrap(d, "- " + item, F_SMALL, W - 16 - x - 20):
            d.text((x + 10, ty), ln, font=F_SMALL, fill=(60, 60, 66))
            ty += 10
        ty += 1
    # a small note at the end of the date-check box, so nobody has to
    # guess what the timeline times mean; kept to one short line and
    # the tighter spacing above, so it stays inside the box
    ty += 3
    d.text((x + 10, ty), "Note: timeline times are report times (UTC), not event times.", font=F_SMALL, fill=(60, 60, 66))
    d.text((512, 1006), "Every story happened, or was first reported, on Saturday 28 November 2026. Sources named on each story.",
           font=F_SMALL, fill=GREY, anchor="mm")
    return img


if __name__ == "__main__":
    build().save("entry.png")
