"""Draws Rouge Town's Japanese tilesets:
    assets/TILESET/rouge_japan.png + .tsx    onsen, house, and the tatami room inside it
    assets/TILESET/rouge_japan2.png + .tsx   the big house, cherry trees, stone lanterns
    assets/MAPS/ROUGE_TOWN5.tmx              east of Rouge Town 2; only if missing (or --town5)

    dino\\Scripts\\python.exe tools/make_rouge_art.py [--town5]

Drawn at half size and doubled, so its pixels are as chunky as the other
tilesets'. Re-running it overwrites the tilesets; maps are only written when
missing (or with --town5), so edits made in Tiled stay.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

T = 16                       # half-size tile
COLS, ROWS = 16, 11
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'TILESET')

INK = (44, 34, 40)
WOOD_D, WOOD, WOOD_L = (74, 46, 40), (118, 76, 54), (166, 114, 76)
PAPER, PAPER_D = (252, 240, 208), (226, 206, 164)
PLASTER, PLASTER_D = (236, 226, 204), (204, 190, 166)


def canvas(tw, th):
    im = Image.new('RGBA', (tw * T, th * T), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def box(d, x, y, w, h, fill, outline=None):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=fill, outline=outline)


# ── outside ──────────────────────────────────────────────────────────────

def house():
    im, d = canvas(6, 3)
    # walls
    box(d, 7, 24, 82, 21, PLASTER)
    box(d, 7, 24, 82, 6, PLASTER_D)
    box(d, 7, 39, 82, 6, WOOD)
    for x in range(7, 89, 4):
        d.line((x, 39, x, 44), fill=WOOD_D)
    d.line((7, 38, 88, 38), fill=WOOD_D)
    # shoji windows, lit from inside
    for x in (12, 69):
        box(d, x, 29, 15, 10, PAPER, WOOD_D)
        for i in (4, 7, 10):
            d.line((x + i, 30, x + i, 37), fill=PAPER_D)
        d.line((x + 1, 33, x + 13, 33), fill=PAPER_D)
    # posts
    for x in (7, 28, 65, 86):
        box(d, x, 24, 3, 21, WOOD_D)
        d.line((x + 1, 28, x + 1, 44), fill=WOOD)
    # sliding doors
    box(d, 31, 28, 34, 17, WOOD_D)
    for x in (32, 40, 48, 56):
        box(d, x, 30, 8, 15, WOOD)
        box(d, x + 1, 31, 6, 9, PAPER)
        d.line((x + 4, 31, x + 4, 39), fill=PAPER_D)
        d.line((x + 1, 36, x + 6, 36), fill=PAPER_D)
    d.line((47, 30, 47, 44), fill=INK)
    d.line((48, 30, 48, 44), fill=INK)
    # noren curtain
    for x in (33, 41, 49, 57):
        box(d, x - 1, 28, 8, 8, (50, 66, 122))
        d.line((x - 1, 28, x + 6, 28), fill=(84, 104, 166))
        d.line((x + 6, 29, x + 6, 35), fill=(34, 44, 88))
    for x, y in ((46, 30), (47, 30), (48, 30), (49, 30), (45, 31), (50, 31), (45, 32), (50, 32),
                 (46, 33), (47, 33), (48, 33), (49, 33)):
        im.putpixel((x, y), (240, 236, 226, 255))
    # stone footing and step
    box(d, 6, 45, 84, 2, (132, 124, 124))
    d.line((6, 47, 89, 47), fill=(88, 80, 86))
    for x in range(11, 90, 9):
        d.line((x, 45, x, 46), fill=(100, 92, 98))
    box(d, 30, 44, 36, 3, (186, 178, 170))
    d.line((30, 47, 65, 47), fill=(104, 96, 100))
    # roof: hipped, curving out to turned-up corners
    for y in range(0, 28):
        k = max(0.0, (y - 2) / 24)
        half = 27 + 20.5 * k ** 1.7
        for x in range(96):
            u = (x - 47.5) / half
            eave = 26 - 4 * abs(u) ** 5
            if abs(u) > 1 or y > eave:
                continue
            if y < 1:
                continue
            rib = (u * 13 + 100) % 1
            c = (84, 98, 128)
            if rib < 0.3:
                c = (118, 134, 166)
            elif rib > 0.72:
                c = (58, 68, 94)
            if y % 5 == 4:
                c = tuple(v * 3 // 4 for v in c)
            if abs(u) > 0.94:
                c = (136, 150, 180) if u < 0 else (70, 82, 110)
            if y > eave - 2:
                c = (46, 52, 74) if y > eave - 1 else (128, 142, 172)
            im.putpixel((x, y), c + (255,))
    # ridge
    box(d, 19, 1, 58, 4, (70, 82, 110), (38, 42, 60))
    d.line((20, 2, 75, 2), fill=(140, 154, 184))
    for x in (17, 75):
        box(d, x, 0, 4, 6, (58, 68, 94), (38, 42, 60))
    # shadow the eaves cast on the wall
    for y in (27, 28):
        for x in range(8, 88):
            r, g, b, a = im.getpixel((x, y))
            if y == 27 or a:
                im.putpixel((x, y), (r * 3 // 5, g * 3 // 5, b * 3 // 5, 255))
    # paper lanterns
    for x in (26, 65):
        d.line((x + 2, 26, x + 2, 28), fill=INK)
        box(d, x, 29, 5, 7, (214, 66, 50))
        box(d, x + 1, 28, 3, 9, (214, 66, 50))
        d.line((x + 1, 30, x + 1, 34), fill=(250, 148, 96))
        d.line((x + 1, 28, x + 3, 28), fill=INK)
        d.line((x + 1, 36, x + 3, 36), fill=INK)
    return im


def rock(im, cx, cy, r, rng):
    """One rounded volcanic boulder with a lit top left."""
    ry = r * 0.82
    wob = [rng.uniform(0.88, 1.08) for _ in range(8)]
    tint = rng.randint(-8, 8)
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if not (0 <= x < im.width and 0 <= y < im.height):
                continue
            dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / ry
            a = (math.atan2(dy, dx) / math.tau * 8) % 8
            i = int(a)
            lim = wob[i] * (1 - a + i) + wob[(i + 1) % 8] * (a - i)
            dist = math.hypot(dx, dy) / lim
            if dist > 1:
                continue
            light = -dx * 0.5 - dy * 0.85
            if dist > 0.84:
                c = (58, 50, 60)
            elif light > 0.38:
                c = (176, 164, 160)
            elif light > -0.12:
                c = (138, 126, 128)
            else:
                c = (98, 88, 96)
            im.putpixel((x, y), tuple(max(0, min(255, v + tint)) for v in c) + (255,))


def onsen():
    """5x5 tiles: rim of rocks, 3x3 of water to wade in, a boardwalk step in
    from the top and the bottom."""
    im, d = canvas(5, 5)
    rng = random.Random(11)
    sup = lambda x, y, h: (abs(x - 39.5) / h) ** 4 + (abs(y - 39.5) / h) ** 4
    for y in range(80):
        for x in range(80):
            s = sup(x, y, 31)
            if s > 1:
                continue
            c = (132, 208, 206)
            if s > 0.72:
                c = (84, 158, 170)
            elif s > 0.45:
                c = (106, 186, 190)
            elif s < 0.06:
                c = (150, 220, 214)
            im.putpixel((x, y), c + (255,))
    for _ in range(26):          # ripples
        x, y = rng.randint(15, 58), rng.randint(16, 62)
        n = rng.randint(3, 7)
        if sup(x, y, 27) < 1 and sup(x + n, y, 27) < 1:
            d.line((x, y, x + n, y), fill=(186, 238, 230))
            d.line((x + 1, y + 1, x + n - 1, y + 1), fill=(112, 192, 194))
    # bamboo spout on the right, pouring in
    # rim
    spots = []
    n = 34
    for i in range(n):
        a = math.tau * i / n
        c, s = math.cos(a), math.sin(a)
        k = 32.5 / (abs(c) ** 4 + abs(s) ** 4) ** 0.25
        x, y = 39.5 + c * k, 39.5 + s * k
        if abs(x - 39.5) < 14 and abs(y - 39.5) > 20:
            continue                                  # the two ways in
        spots.append((y, x, rng.uniform(5.2, 7.2)))
    for x, y in ((27.5, 7.5), (51.5, 7.5), (27.5, 72), (51.5, 72)):
        spots.append((y, x, 5.4))
    for y, x, r in sorted(spots):
        rock(im, x, y, r, rng)
    # boardwalks
    for y0, y1 in ((1, 16), (63, 78)):
        box(d, 32, y0, 16, y1 - y0 + 1, WOOD_D)
        for y in range(y0, y1, 4):
            box(d, 33, y, 14, 3, WOOD_L)
            d.line((33, y, 46, y), fill=(196, 146, 102))
            d.line((33, y + 2, 46, y + 2), fill=WOOD)
    # bamboo spout on the right, pouring in
    box(d, 60, 22, 18, 4, (150, 168, 84), (70, 84, 44))
    d.line((61, 23, 76, 23), fill=(198, 212, 124))
    for x in (66, 72):
        d.line((x, 22, x, 25), fill=(96, 112, 54))
    box(d, 69, 20, 3, 12, (120, 138, 66), (70, 84, 44))
    box(d, 57, 24, 3, 9, (206, 242, 238))
    d.line((57, 24, 57, 32), fill=(150, 212, 212))
    d.ellipse((53, 31, 63, 35), fill=(222, 248, 242), outline=(186, 238, 230))
    # stone lantern, top left corner
    g1, g2, g3 = (166, 162, 156), (124, 118, 120), (66, 60, 68)
    box(d, 4, 17, 9, 3, g2, g3)
    box(d, 7, 12, 3, 5, g1, g3)
    box(d, 4, 6, 9, 7, g1, g3)
    box(d, 6, 8, 5, 3, (255, 214, 110))
    d.polygon(((2, 6), (14, 6), (11, 2), (5, 2)), fill=g2, outline=g3)
    d.line((5, 3, 11, 3), fill=g1)
    box(d, 7, 0, 3, 2, g2, g3)
    # wash bucket and towel, bottom right corner
    d.ellipse((65, 64, 77, 70), fill=(206, 160, 108), outline=WOOD_D)
    d.ellipse((67, 65, 75, 68), fill=(150, 220, 214))
    d.polygon(((65, 68), (77, 68), (75, 76), (67, 76)), fill=WOOD_L, outline=WOOD_D)
    d.line((66, 72, 76, 72), fill=(220, 178, 92))
    return im


# ── inside ───────────────────────────────────────────────────────────────

def wall(tw, kind):
    """Back wall, 2 tiles high."""
    im, d = canvas(tw, 2)
    W = tw * T
    box(d, 0, 0, W, 32, PLASTER)
    box(d, 0, 0, W, 4, WOOD_D)
    d.line((0, 1, W, 1), fill=WOOD)
    d.line((0, 4, W, 4), fill=PLASTER_D)
    box(d, 0, 27, W, 5, WOOD)
    d.line((0, 27, W, 27), fill=WOOD_D)
    d.line((0, 28, W, 28), fill=WOOD_L)
    d.line((0, 31, W, 31), fill=INK)
    if kind == 'shoji':
        box(d, 0, 5, W, 25, WOOD_D)
        for x in (1, 17):
            box(d, x, 6, 14, 22, WOOD)
            box(d, x + 1, 7, 12, 20, PAPER)
            for i in (4, 8):
                d.line((x + i + 1, 7, x + i + 1, 26), fill=PAPER_D)
            for y in (12, 17, 22):
                d.line((x + 1, y, x + 12, y), fill=PAPER_D)
    elif kind == 'round':
        d.ellipse((3, 5, 28, 26), fill=WOOD_D)
        d.ellipse((5, 7, 26, 24), fill=(214, 232, 236))
        mask = Image.new('L', im.size, 0)
        ImageDraw.Draw(mask).ellipse((5, 7, 26, 24), fill=255)
        view, v = canvas(tw, 2)
        box(v, 0, 0, W, 32, (196, 224, 236))          # a far-off volcano
        v.polygon(((6, 25), (14, 13), (18, 13), (27, 25)), fill=(120, 110, 128))
        v.polygon(((12, 16), (14, 13), (18, 13), (20, 16), (17, 15), (15, 17)), fill=(244, 244, 248))
        im.paste(view, (0, 0), mask)
        d.line((15, 7, 15, 24), fill=WOOD_D)
        d.line((6, 15, 26, 15), fill=WOOD_D)
    elif kind == 'alcove':            # tokonoma: scroll and flowers
        box(d, 0, 4, W, 28, WOOD_D)
        box(d, 3, 6, W - 6, 20, (188, 168, 128))
        box(d, 3, 6, W - 6, 3, (144, 124, 94))
        box(d, 2, 24, W - 4, 7, WOOD_L)
        d.line((2, 24, W - 3, 24), fill=(206, 158, 112))
        d.line((2, 30, W - 3, 30), fill=WOOD)
        box(d, 8, 7, 9, 17, (92, 112, 96))
        box(d, 9, 9, 7, 12, (248, 242, 224))
        d.line((7, 7, 17, 7), fill=INK)
        d.line((7, 23, 17, 23), fill=INK)
        for y, row in enumerate(('..#..', '#.#.#', '..#..', '.#.#.', '#...#', '.....',      # "volcano"
                                 '..#..', '#.#.#', '#.#.#', '#####')):
            for x, dot in enumerate(row):
                if dot == '#':
                    im.putpixel((10 + x, 10 + y), INK + (255,))
        box(d, 21, 23, 5, 5, (70, 96, 140), INK)
        d.line((23, 22, 22, 14), fill=(86, 66, 48))
        d.line((23, 20, 27, 15), fill=(86, 66, 48))
        for x, y in ((21, 13), (23, 15), (26, 14), (27, 16), (22, 17), (25, 18)):
            box(d, x, y, 2, 2, (242, 150, 172))
    return im


def mat(tw, th):
    """A tatami mat with its cloth edging along the long sides."""
    im, d = canvas(tw, th)
    W, H = tw * T, th * T
    flat = tw >= th
    for y in range(H):
        for x in range(W):
            i = y if flat else x
            c = (204, 198, 130) if i % 2 else (192, 186, 118)
            if (x * 7 + y * 13) % 29 == 0:
                c = (180, 174, 106)
            im.putpixel((x, y), c + (255,))
    e, e2 = (76, 92, 66), (102, 120, 84)
    if flat:
        for y in (0, H - 1):
            d.line((0, y, W, y), fill=e)
        d.line((0, 1, W, 1), fill=e2)
        d.line((0, 0, 0, H), fill=(150, 144, 88))
    else:
        for x in (0, W - 1):
            d.line((x, 0, x, H), fill=e)
        d.line((1, 0, 1, H), fill=e2)
        d.line((0, 0, W, 0), fill=(150, 144, 88))
    return im


def planks():
    im, d = canvas(1, 1)
    box(d, 0, 0, 16, 16, (150, 100, 66))
    for y in (0, 5, 10):
        d.line((0, y, 15, y), fill=(178, 126, 86))
        d.line((0, y + 4, 15, y + 4), fill=(112, 72, 50))
    d.line((0, 15, 15, 15), fill=WOOD_D)
    d.line((5, 1, 5, 4), fill=(112, 72, 50))
    d.line((11, 6, 11, 9), fill=(112, 72, 50))
    return im


def genkan(door=False):
    """Stone entrance floor; `door` = the doorway itself with daylight in it."""
    im, d = canvas(1, 1)
    box(d, 0, 0, 16, 16, (128, 124, 128))
    for x, y, w, h in ((0, 0, 9, 7), (10, 0, 6, 7), (0, 8, 5, 8), (6, 8, 10, 8)):
        box(d, x, y, w, h, (156, 152, 152))
        d.line((x, y, x + w - 1, y), fill=(180, 176, 172))
    if door:
        for y in range(16):
            k = (y + 2) / 18
            for x in range(16):
                r, g, b, a = im.getpixel((x, y))
                im.putpixel((x, y), tuple(int(v + (t - v) * k * 0.8) for v, t in
                                          zip((r, g, b), (255, 246, 214))) + (255,))
    else:
        box(d, 0, 0, 16, 3, WOOD_L)         # the step up into the room
        d.line((0, 3, 15, 3), fill=WOOD_D)
    return im


def side(right):
    """Side wall seen from above: a beam with the dark beyond it."""
    im, d = canvas(1, 1)
    box(d, 0, 0, 16, 16, (0, 0, 0))
    x = 0 if right else 11
    box(d, x, 0, 5, 16, WOOD_D)
    d.line((x + 2, 0, x + 2, 15), fill=WOOD)
    return im


def front():
    im, d = canvas(1, 1)
    box(d, 0, 0, 16, 16, (0, 0, 0))
    box(d, 0, 0, 16, 5, WOOD_D)
    d.line((0, 2, 15, 2), fill=WOOD)
    return im


def black():
    im, d = canvas(1, 1)
    box(d, 0, 0, 16, 16, (0, 0, 0))
    return im


def table():
    im, d = canvas(2, 2)
    box(d, 2, 10, 28, 17, (0, 0, 0, 60))
    for x in (3, 26):
        box(d, x, 20, 3, 7, WOOD_D)
    box(d, 1, 4, 30, 18, (140, 78, 52), INK)
    box(d, 2, 5, 28, 12, (172, 102, 66))
    d.line((2, 5, 29, 5), fill=(206, 138, 94))
    d.line((2, 17, 29, 17), fill=(100, 54, 42))
    d.line((6, 9, 18, 9), fill=(156, 90, 60))
    d.line((12, 13, 26, 13), fill=(156, 90, 60))
    d.ellipse((12, 6, 20, 13), fill=(74, 96, 92), outline=INK)      # teapot
    d.line((20, 9, 22, 7), fill=INK)
    d.line((14, 7, 16, 7), fill=(132, 160, 150))
    for x, y in ((5, 8), (24, 11)):                                 # cups
        box(d, x, y, 4, 4, (236, 232, 220), INK)
        d.line((x + 1, y + 1, x + 2, y + 1), fill=(150, 180, 92))
    return im


def zabuton(c, hi, lo):
    im, d = canvas(1, 1)
    d.rounded_rectangle((1, 3, 14, 14), 2, fill=c, outline=lo)
    d.line((3, 4, 12, 4), fill=hi)
    d.line((7, 8, 8, 9), fill=lo)
    for x, y in ((1, 3), (14, 3), (1, 14), (14, 14)):
        im.putpixel((x, y), hi + (255,))
    return im


def tansu():
    im, d = canvas(2, 2)
    box(d, 1, 2, 30, 29, (126, 70, 48), INK)
    box(d, 2, 3, 28, 4, (170, 106, 72))
    d.line((2, 7, 29, 7), fill=WOOD_D)
    for y, cells in ((9, ((3, 12), (17, 12))), (16, ((3, 26),)), (23, ((3, 12), (17, 12)))):
        for x, w in cells:
            box(d, x, y, w, 6, (148, 86, 58), WOOD_D)
            d.line((x + 1, y + 1, x + w - 2, y + 1), fill=(178, 112, 76))
            box(d, x + w // 2 - 1, y + 2, 3, 2, (222, 186, 96))
    for x in (1, 28):
        for y in (8, 28):
            box(d, x, y, 3, 2, (60, 56, 62))
    return im


def futon(c, hi, lo):
    im, d = canvas(1, 2)
    d.rounded_rectangle((1, 2, 14, 29), 2, fill=(240, 236, 228), outline=(130, 120, 124))
    d.rounded_rectangle((3, 4, 12, 9), 2, fill=(255, 255, 255), outline=(176, 168, 170))
    d.rounded_rectangle((1, 12, 14, 29), 2, fill=c, outline=lo)
    box(d, 2, 12, 12, 3, (250, 246, 238))
    d.line((2, 15, 13, 15), fill=lo)
    for x, y in ((4, 18), (9, 19), (6, 23), (11, 24), (3, 26)):
        box(d, x, y, 2, 2, hi)
    return im


def andon():
    im, d = canvas(1, 2)
    for r, a in ((8, 34), (6, 44)):
        glow, g = canvas(1, 2)
        g.ellipse((8 - r, 16 - r * 1.4, 7 + r, 15 + r * 1.4), fill=(255, 214, 120, a))
        im.alpha_composite(glow)
    box(d, 3, 8, 10, 17, (255, 232, 168), WOOD_D)
    box(d, 6, 12, 4, 8, (255, 250, 222))
    d.line((3, 13, 12, 13), fill=WOOD)
    d.line((3, 19, 12, 19), fill=WOOD)
    box(d, 2, 25, 12, 3, WOOD_D)
    box(d, 3, 28, 2, 2, INK)
    box(d, 11, 28, 2, 2, INK)
    return im


def bonsai():
    im, d = canvas(1, 2)
    box(d, 2, 23, 12, 2, WOOD_L, None)
    box(d, 3, 25, 2, 6, WOOD_D)
    box(d, 11, 25, 2, 6, WOOD_D)
    d.line((2, 25, 13, 25), fill=WOOD_D)
    box(d, 3, 19, 10, 4, (64, 92, 128), INK)
    d.line((8, 18, 7, 14), fill=(104, 70, 50), width=2)
    d.line((7, 14, 10, 10), fill=(104, 70, 50), width=2)
    for x, y, w in ((1, 11, 8), (6, 5, 9), (9, 11, 6)):
        d.ellipse((x, y, x + w, y + 5), fill=(64, 124, 72), outline=(34, 70, 50))
        d.line((x + 2, y + 1, x + w - 3, y + 1), fill=(118, 172, 98))
    return im


def irori():
    """Sunken hearth with a kettle hung over the coals."""
    im, d = canvas(2, 2)
    box(d, 1, 3, 30, 27, WOOD_L, INK)
    d.line((2, 4, 29, 4), fill=(204, 154, 108))
    box(d, 5, 7, 22, 19, (62, 54, 58), INK)
    box(d, 6, 10, 20, 15, (170, 162, 156))
    for x, y in ((8, 12), (21, 13), (9, 21), (22, 21), (15, 23)):
        d.line((x, y, x + 2, y), fill=(142, 134, 130))
    d.ellipse((10, 15, 21, 23), fill=(86, 44, 40))
    for x, y in ((11, 18), (14, 20), (18, 19), (16, 21), (19, 17)):
        box(d, x, y, 2, 2, (250, 132, 52))
        im.putpixel((x, y), (255, 214, 110, 255))
    d.line((16, 0, 16, 9), fill=INK)
    d.ellipse((10, 9, 21, 18), fill=(58, 58, 68), outline=(28, 26, 34))
    d.line((13, 11, 16, 11), fill=(128, 130, 144))
    d.line((21, 13, 23, 11), fill=(28, 26, 34))
    box(d, 14, 8, 4, 2, (94, 96, 108))
    return im


def shoes():
    im, d = canvas(1, 1)
    for x in (4, 9):
        box(d, x, 7, 3, 7, (186, 132, 84), WOOD_D)
        d.line((x, 9, x + 2, 9), fill=(196, 60, 52))
    return im


# (image, column, row) in the tileset, and tile properties by position
def layout():
    return [
        (house(), 0, 0), (onsen(), 6, 0),
        (wall(1, 'plain'), 0, 5), (wall(2, 'shoji'), 1, 5), (wall(2, 'alcove'), 3, 5), (wall(2, 'round'), 5, 5),
        (mat(2, 1), 0, 7), (mat(1, 2), 2, 7), (planks(), 3, 7), (genkan(), 4, 7), (genkan(True), 5, 7),
        (side(False), 6, 7), (side(True), 7, 7), (front(), 8, 7), (black(), 9, 7), (shoes(), 10, 7),
        (zabuton((180, 62, 58), (224, 118, 98), (112, 36, 44)), 0, 8),
        (zabuton((66, 88, 142), (116, 140, 190), (40, 52, 92)), 1, 8),
        (table(), 0, 9), (tansu(), 2, 9), (irori(), 4, 9), (andon(), 6, 9), (bonsai(), 7, 9),
        (futon((176, 72, 84), (236, 170, 160), (112, 42, 56)), 8, 9),
        (futon((70, 98, 150), (160, 186, 218), (42, 58, 98)), 9, 9),
    ]


def properties():
    solid = {(x, y) for x in range(6) for y in range(3)} - {(2, 2), (3, 2)}       # house but its door
    water = {(7 + x, 1 + y) for x in range(3) for y in range(3)}
    solid |= {(6 + x, y) for x in range(5) for y in range(5)} - water - {(8, 0), (8, 4)}
    solid |= {(x, y) for x in range(7) for y in (5, 6)}
    solid |= {(x, 7) for x in (6, 7, 8, 9)}
    solid |= {(x, y) for x in range(10) for y in (9, 10)}
    out = {p: [('collision', 'bool', 'true')] for p in solid}
    for p in water:
        out[p] = [('interact', 'bool', 'true'), ('type', None, 'onsen')]         # see ANIM/onsen.py
    out[(5, 7)] = [('exit', 'bool', 'true')]
    return out


# ── the big house and its garden (rouge_japan2) ──────────────────────────
COLS2, ROWS2 = 16, 5
ROOF = ((84, 98, 128), (118, 134, 166), (58, 68, 94), (136, 150, 180), (70, 82, 110), (46, 52, 74), (128, 142, 172))
PINK = ((255, 226, 234), (250, 186, 206), (232, 140, 174), (190, 92, 132), (132, 58, 92))


def roof(im, cx, top, eave, half_top, half_bot, ribs=13):
    """A hipped roof of blue tiles curving out to turned-up corners."""
    base, hi, lo, edge_l, edge_r, lip, lip_hi = ROOF
    for y in range(top, eave + 1):
        k = (y - top) / max(1, eave - top)
        half = half_top + (half_bot - half_top) * k ** 1.6
        for x in range(im.width):
            u = (x + 0.5 - cx) / half
            if abs(u) > 1 or y > eave - 4 * abs(u) ** 5:
                continue
            rib = (u * ribs + 100) % 1
            c = hi if rib < 0.3 else lo if rib > 0.72 else base
            if (y - top) % 5 == 4:
                c = tuple(v * 3 // 4 for v in c)
            if abs(u) > 0.95:
                c = edge_l if u < 0 else edge_r
            if y > eave - 4 * abs(u) ** 5 - 2:
                c = lip if y > eave - 4 * abs(u) ** 5 - 1 else lip_hi
            im.putpixel((x, y), c + (255,))


def big_house():
    """8x5 tiles: two storeys, a wide lower roof wrapping round the upper
    one, and a double sliding door at the bottom middle (columns 3-4)."""
    im, d = canvas(8, 5)
    W = 128
    # lower storey
    box(d, 6, 50, 116, 26, PLASTER)
    box(d, 6, 50, 116, 5, PLASTER_D)
    box(d, 6, 66, 116, 10, WOOD)
    for x in range(6, 122, 4):
        d.line((x, 66, x, 75), fill=WOOD_D)
    d.line((6, 65, 121, 65), fill=WOOD_D)
    for x in (12, 30, 84, 102):                          # shoji windows
        box(d, x, 55, 15, 10, PAPER, WOOD_D)
        for i in (4, 7, 10):
            d.line((x + i, 56, x + i, 63), fill=PAPER_D)
        d.line((x + 1, 59, x + 13, 59), fill=PAPER_D)
    for x in (6, 27, 46, 79, 98, 119):                   # posts
        box(d, x, 50, 3, 26, WOOD_D)
        d.line((x + 1, 54, x + 1, 75), fill=WOOD)
    box(d, 48, 54, 32, 22, WOOD_D)                       # double sliding door
    for x in (49, 57, 65, 73):
        box(d, x, 57, 7, 19, WOOD)
        box(d, x + 1, 58, 5, 11, PAPER)
        d.line((x + 3, 58, x + 3, 68), fill=PAPER_D)
        d.line((x + 1, 63, x + 5, 63), fill=PAPER_D)
    d.line((63, 57, 63, 75), fill=INK)
    d.line((64, 57, 64, 75), fill=INK)
    for x in range(50, 78, 7):                           # noren curtain with a crest
        box(d, x, 54, 6, 9, (160, 40, 44))
        d.line((x, 54, x + 5, 54), fill=(210, 80, 72))
        d.line((x + 5, 55, x + 5, 62), fill=(106, 24, 34))
    for x, y in ((62, 56), (63, 56), (64, 56), (65, 56), (61, 57), (66, 57), (61, 58), (66, 58),
                 (62, 59), (63, 59), (64, 59), (65, 59), (63, 57), (64, 58)):
        im.putpixel((x, y), (250, 236, 210, 255))
    box(d, 5, 76, 118, 3, (132, 124, 124))               # stone footing and step
    d.line((5, 79, 122, 79), fill=(88, 80, 86))
    for x in range(10, 122, 9):
        d.line((x, 76, x, 78), fill=(100, 92, 98))
    box(d, 46, 75, 36, 4, (186, 178, 170))
    d.line((46, 79, 81, 79), fill=(104, 96, 100))
    # lower roof, then the upper storey standing up out of it
    roof(im, W / 2, 34, 53, 46, 64, ribs=17)
    for y in (53, 54):
        for x in range(7, 121):
            r, g, b, a = im.getpixel((x, y))
            if a and (r, g, b) in (PLASTER, PLASTER_D):
                im.putpixel((x, y), (r * 3 // 5, g * 3 // 5, b * 3 // 5, 255))
    box(d, 28, 18, 72, 22, PLASTER)
    box(d, 28, 18, 72, 4, PLASTER_D)
    box(d, 28, 34, 72, 4, WOOD)
    d.line((28, 33, 99, 33), fill=WOOD_D)
    for x in (34, 50, 66, 82):
        box(d, x, 23, 12, 9, PAPER, WOOD_D)
        for i in (3, 6, 9):
            d.line((x + i, 24, x + i, 30), fill=PAPER_D)
    for x in (28, 47, 63, 80, 97):
        box(d, x, 18, 3, 20, WOOD_D)
    box(d, 26, 38, 76, 3, (58, 68, 94))                  # the line where it meets the lower roof
    # upper roof and ridge, with golden fish at the ends
    roof(im, W / 2, 1, 21, 22, 46)
    box(d, 40, 1, 48, 4, (70, 82, 110), (38, 42, 60))
    d.line((41, 2, 86, 2), fill=(140, 154, 184))
    for x, s in ((37, 1), (88, -1)):
        box(d, x, 0, 4, 6, (214, 170, 64), (120, 84, 30))
        d.line((x + 1, 1, x + 1, 4), fill=(255, 226, 120))
        im.putpixel((x + (3 if s > 0 else 0), 0), (214, 170, 64, 255))
    # paper lanterns by the door
    for x in (42, 81):
        d.line((x + 2, 52, x + 2, 55), fill=INK)
        box(d, x, 56, 5, 7, (214, 66, 50))
        box(d, x + 1, 55, 3, 9, (214, 66, 50))
        d.line((x + 1, 57, x + 1, 61), fill=(250, 148, 96))
        d.line((x + 1, 55, x + 3, 55), fill=INK)
        d.line((x + 1, 63, x + 3, 63), fill=INK)
    return im


def sakura(tw, seed):
    """A cherry tree in full bloom, tw x tw tiles, trunk in the bottom row."""
    im, d = canvas(tw, tw)
    s = tw * T
    rng = random.Random(seed)
    cx = s / 2
    d.ellipse((cx - s * 0.3, s - 7, cx + s * 0.3, s - 1), fill=(40, 28, 36, 110))           # shadow
    trunk, bark_hi = (78, 48, 52), (122, 80, 72)

    def branch(x, y, a, n, w):
        x2, y2 = x + math.cos(a) * n, y + math.sin(a) * n
        d.line((x, y, x2, y2), fill=INK, width=w + 2)
        d.line((x, y, x2, y2), fill=trunk, width=w)
        if w > 2:
            d.line((x - 1, y, x2 - 1, y2), fill=bark_hi, width=1)
        if n > s * 0.12:
            branch(x2, y2, a - rng.uniform(0.35, 0.7), n * 0.7, max(1, w - 1))
            branch(x2, y2, a + rng.uniform(0.35, 0.7), n * 0.7, max(1, w - 1))
    branch(cx, s - 4, -math.pi / 2, s * 0.3, max(3, tw + 1))
    # blossom: clumps, darker underneath, lit from the top left
    ccx, ccy, rx, ry = cx, s * 0.36, s * 0.45, s * 0.31
    clumps = []
    for _ in range(14 * tw):
        a, r = rng.uniform(0, math.tau), rng.uniform(0, 1) ** 0.6
        clumps.append((ccx + math.cos(a) * rx * r, ccy + math.sin(a) * ry * r, rng.uniform(2.6, 4.2) * tw / 2 + 1.5))
    clumps.sort(key=lambda c: c[1])
    for x, y, r in clumps:
        d.ellipse((x - r, y - r * 0.85 + 1.5, x + r, y + r * 0.85 + 1.5), fill=PINK[4])
    for x, y, r in clumps:
        shade = PINK[3] if y > ccy + ry * 0.35 else PINK[2]
        d.ellipse((x - r, y - r * 0.85, x + r, y + r * 0.85), fill=shade)
    for x, y, r in clumps:
        if (x - ccx) + (y - ccy) * 1.4 < rx * 0.2:
            d.ellipse((x - r * 0.65, y - r * 0.7, x + r * 0.3, y + r * 0.1), fill=PINK[1])
    for _ in range(10 * tw):                             # flecks of white blossom
        x, y = rng.uniform(ccx - rx, ccx + rx), rng.uniform(ccy - ry, ccy + ry)
        if im.getpixel((int(x), int(y)))[3]:
            im.putpixel((int(x), int(y)), PINK[0] + (255,))
    for _ in range(5 * tw):                              # petals already fallen
        x, y = rng.uniform(cx - s * 0.42, cx + s * 0.42), rng.uniform(s - 9, s - 2)
        if not im.getpixel((int(x), int(y)))[3] or im.getpixel((int(x), int(y)))[:3] == (40, 28, 36):
            im.putpixel((int(x), int(y)), PINK[rng.choice((1, 2))] + (255,))
    return im


def toro():
    """Stone lantern, 1x2 tiles."""
    im, d = canvas(1, 2)
    st, st_hi, st_lo = (150, 142, 140), (192, 186, 180), (98, 90, 96)
    box(d, 3, 28, 10, 4, st, INK)
    box(d, 6, 19, 4, 9, st, INK)
    d.line((6, 20, 6, 27), fill=st_hi)
    box(d, 3, 17, 10, 3, st, INK)
    box(d, 4, 10, 8, 7, st_lo, INK)
    box(d, 6, 11, 4, 5, (255, 196, 92))
    d.line((7, 12, 7, 14), fill=(255, 240, 180))
    d.polygon(((1, 10), (14, 10), (11, 5), (4, 5)), fill=st, outline=INK)
    d.line((4, 6, 11, 6), fill=st_hi)
    box(d, 6, 2, 4, 3, st, INK)
    return im


def petals(seed):
    im, d = canvas(1, 1)
    rng = random.Random(seed)
    for _ in range(9):
        x, y = rng.randrange(1, 14), rng.randrange(1, 15)
        c = PINK[rng.choice((0, 1, 1, 2))]
        im.putpixel((x, y), c + (255,))
        if rng.random() < 0.6:
            im.putpixel((x + 1, y), PINK[2] + (255,))
    return im


def stepping_stone(seed):
    im, d = canvas(1, 1)
    rng = random.Random(seed)
    w, h = rng.randint(10, 13), rng.randint(7, 9)
    x0, y0 = (16 - w) // 2, (16 - h) // 2
    d.ellipse((x0, y0 + 2, x0 + w, y0 + h + 2), fill=(70, 60, 66))
    d.ellipse((x0, y0, x0 + w, y0 + h), fill=(156, 148, 144), outline=(88, 80, 86))
    d.ellipse((x0 + 2, y0 + 1, x0 + w - 4, y0 + h // 2), fill=(190, 184, 178))
    return im


def layout2():
    return [(big_house(), 0, 0), (sakura(3, 31), 8, 0), (sakura(2, 33), 11, 0), (toro(), 13, 0),
            (petals(41), 14, 0), (petals(42), 15, 0), (petals(43), 14, 1),
            (stepping_stone(51), 15, 1), (stepping_stone(52), 13, 2)]


def properties2():
    solid = {(x, y) for x in range(8) for y in range(5)} - {(3, 4), (4, 4)}       # house but its door
    solid |= {(8, 2), (9, 2), (10, 2), (11, 1), (12, 1), (13, 1)}               # tree and lantern feet
    return {p: [('collision', 'bool', 'true')] for p in solid}


def write_tileset(name, cols, rows, layout_fn, props):
    sheet = Image.new('RGBA', (cols * T, rows * T), (0, 0, 0, 0))
    for im, cx, cy in layout_fn():
        sheet.paste(im, (cx * T, cy * T))
    sheet = sheet.resize((cols * T * 2, rows * T * 2), Image.NEAREST)
    sheet.save(os.path.join(OUT, name + '.png'))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             f'<tileset version="1.10" tiledversion="1.12.2" name="{name}" tilewidth="32" '
             f'tileheight="32" tilecount="{cols * rows}" columns="{cols}">',
             f' <image source="{name}.png" width="{cols * 32}" height="{rows * 32}"/>']
    for (x, y), ps in sorted(props.items(), key=lambda i: (i[0][1], i[0][0])):
        lines += [f' <tile id="{y * cols + x}">', '  <properties>']
        lines += ['   <property name="%s"%s value="%s"/>' % (n, f' type="{t}"' if t else '', v)
                  for n, t, v in ps]
        lines += ['  </properties>', ' </tile>']
    with open(os.path.join(OUT, name + '.tsx'), 'w', newline='\n') as f:
        f.write('\n'.join(lines + ['</tileset>', '']))


# ── ROUGE_TOWN5: east of Rouge Town 2 ────────────────────────────────────
# Same tilesets (and first gids) as ROUGE_TOWN2, then rouge_japan2.
TOWN5 = os.path.join(OUT, '..', 'MAPS', 'ROUGE_TOWN5.tmx')
G_BIOMES, G_BASE1, G_J2 = 209, 5821, 6093
PLAZA, FLOOR = 175, 16
TREE = ((2700, 2701), (2750, 2751))             # biomes 2x2 red tree: top row, bottom row


def town5_map():
    j2 = lambda x, y: G_J2 + y * COLS2 + x
    L = [[[0] * 20 for _ in range(15)] for _ in range(4)]
    for y in range(14):
        for x in range(20):
            L[0][y][x] = PLAZA
    for x in range(20):                         # the ledge along the bottom, as in Rouge Town 2
        L[0][14][x] = G_BASE1 + 109
        L[2][14][x] = G_BIOMES + 2511
        if x in (0, 1, 2, 7, 12, 17, 18, 19):
            L[3][14][x] = G_BIOMES + 2504

    def tree(x, y):
        for dy in (0, 1):
            for dx in (0, 1):
                L[2][y + dy][x + dx] = G_BIOMES + TREE[dy][dx]
    for x in range(0, 20, 2):                   # red trees round the north and east
        tree(x, 0)
    for y in range(2, 14, 2):
        tree(18, y)
    # garden beds of volcanic ground under the cherry trees
    beds = ((1, 2, 5, 5), (13, 2, 17, 5), (1, 9, 6, 13), (11, 10, 17, 13))
    for x0, y0, x1, y1 in beds:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if L[2][y][x] == 0:
                    L[0][y][x] = FLOOR
    # the house, door at (9, 6)-(10, 6)
    for y in range(5):
        for x in range(8):
            L[2][2 + y][6 + x] = j2(x, y)

    def cherry(x, y, big):
        n, ox = (3, 8) if big else (2, 11)
        for dy in range(n):
            for dx in range(n):
                layer = 2 if dy == n - 1 else 3
                L[layer][y + dy][x + dx] = j2(ox + dx, dy)
    cherry(2, 2, True)
    cherry(14, 2, True)
    cherry(2, 10, True)
    cherry(15, 10, False)
    cherry(12, 11, False)
    for x in (8, 11):                           # stone lanterns either side of the path
        L[3][7][x] = j2(13, 0)
        L[2][8][x] = j2(13, 1)
    for x, y, k in ((9, 7, 0), (10, 8, 1), (9, 9, 0), (7, 9, 1), (5, 9, 0), (3, 8, 1), (1, 9, 0)):
        L[1][y][x] = j2(15, 1) if k else j2(13, 2)
    rng = random.Random(61)
    for _ in range(26):                         # fallen petals round the trees
        x, y = rng.randrange(0, 18), rng.randrange(2, 14)
        if not L[1][y][x] and not L[2][y][x] and not L[3][y][x]:
            L[1][y][x] = rng.choice((j2(14, 0), j2(15, 0), j2(14, 1)))
    csv = lambda layer: '\n' + ',\n'.join(','.join(map(str, r)) for r in layer) + '\n'
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<map version="1.10" tiledversion="1.12.2" orientation="orthogonal" renderorder="right-down" '
           'width="20" height="15" tilewidth="32" tileheight="32" infinite="0" nextlayerid="6" nextobjectid="2">',
           ' <tileset firstgid="1" source="../TILESET/Volcano1.tsx"/>',
           f' <tileset firstgid="{G_BIOMES}" source="../TILESET/biomes.tsx"/>',
           ' <tileset firstgid="4109" source="../TILESET/PC_GYM2.tsx"/>',
           ' <tileset firstgid="5645" source="../TILESET/rouge_japan.tsx"/>',
           f' <tileset firstgid="{G_BASE1}" source="../TILESET/Base1.tsx"/>',
           f' <tileset firstgid="{G_J2}" source="../TILESET/rouge_japan2.tsx"/>']
    for i in range(4):
        out += [f' <layer id="{i + 1}" name="Tile Layer {i + 1}" width="20" height="15">',
                '  <data encoding="csv">' + csv(L[i]) + '</data>', ' </layer>']
    out += [' <objectgroup id="5" name="Object Layer 1">',
            '  <object id="1" x="288" y="192" width="64" height="32">',
            '   <properties>', '    <property name="entrance_id" value="rouge_house1"/>', '   </properties>',
            '  </object>', ' </objectgroup>', '</map>', '']
    with open(TOWN5, 'w', newline='\n') as f:
        f.write('\n'.join(out))
    print('wrote ROUGE_TOWN5.tmx')


def main():
    sheet = Image.new('RGBA', (COLS * T, ROWS * T), (0, 0, 0, 0))
    for im, cx, cy in layout():
        sheet.paste(im, (cx * T, cy * T))
    sheet = sheet.resize((COLS * T * 2, ROWS * T * 2), Image.NEAREST)
    sheet.save(os.path.join(OUT, 'rouge_japan.png'))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             f'<tileset version="1.10" tiledversion="1.12.2" name="rouge_japan" tilewidth="32" '
             f'tileheight="32" tilecount="{COLS * ROWS}" columns="{COLS}">',
             f' <image source="rouge_japan.png" width="{COLS * 32}" height="{ROWS * 32}"/>']
    for (x, y), props in sorted(properties().items(), key=lambda i: (i[0][1], i[0][0])):
        lines += [f' <tile id="{y * COLS + x}">', '  <properties>']
        lines += ['   <property name="%s"%s value="%s"/>' % (n, f' type="{t}"' if t else '', v)
                  for n, t, v in props]
        lines += ['  </properties>', ' </tile>']
    with open(os.path.join(OUT, 'rouge_japan.tsx'), 'w', newline='\n') as f:
        f.write('\n'.join(lines + ['</tileset>', '']))
    print('wrote rouge_japan.png and rouge_japan.tsx')
    write_tileset('rouge_japan2', COLS2, ROWS2, layout2, properties2())
    print('wrote rouge_japan2.png and rouge_japan2.tsx')
    if '--town5' in sys.argv or not os.path.exists(TOWN5):
        town5_map()


if __name__ == '__main__':
    main()
