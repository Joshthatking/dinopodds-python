"""Draws the Rouge Volcano (needs numpy + Pillow):

    assets/TILESET/rouge_volcano_outside.png/.tsx   the mountain in ROUGE_TOWN4
    assets/TILESET/rouge_volcano_climb.png/.tsx     ground of the walk up it
    assets/TILESET/rouge_volcano_lava.png           crater lava, 6 frames
    assets/TILESET/rouge_volcano_props.png          things standing on the slope
    assets/WORLD/ROUGE_VOLCANO.tmx                  only if it's missing (or --map)

    dino\\Scripts\\python.exe tools/make_volcano.py [--map]

Drawn at half size and doubled, like the other tilesets. The climb is shown in
perspective by ANIM/volcano_view.py, which reads the map and its `props`
objects, so both can be edited in Tiled.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

T = 16
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
TILES, WORLD = os.path.join(ROOT, 'TILESET'), os.path.join(ROOT, 'WORLD')

ROCK = np.array([(40, 30, 38), (58, 44, 50), (80, 62, 64), (104, 82, 78), (130, 104, 94), (158, 130, 114)])
ASH = np.array([(128, 106, 94), (152, 130, 114), (174, 152, 132), (192, 171, 148), (208, 190, 166)])
LAVA = np.array([(96, 20, 22), (150, 34, 22), (204, 62, 24), (240, 112, 32), (255, 168, 52), (255, 224, 124)])


def noise(x, y, seed):
    """Smooth value noise, -1..1."""
    rng = np.random.RandomState(seed)
    table = rng.uniform(-1, 1, (256, 256))
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    g = lambda a, b: table[(yi + b) % 256, (xi + a) % 256]
    return (g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy


def fbm(x, y, seed, octaves=4):
    out, amp, tot = 0, 1.0, 0
    for i in range(octaves):
        out = out + noise(x * 2 ** i, y * 2 ** i, seed + i) * amp
        tot += amp
        amp *= 0.5
    return out / tot


def pick(palette, v):
    return palette[np.clip(np.floor(v), 0, len(palette) - 1).astype(int)]


def smooth(a, b, v):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def to_image(rgb, alpha):
    return Image.fromarray(np.dstack([rgb, np.where(alpha, 255, 0)]).astype(np.uint8), 'RGBA')


def save_tileset(im, name, props):
    """props: {(col, row): [(name, type, value)]}"""
    big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    big.save(os.path.join(TILES, name + '.png'))
    cols, rows = im.width // T, im.height // T
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<tileset version="1.10" tiledversion="1.12.2" name="{name}" tilewidth="32" tileheight="32" '
           f'tilecount="{cols * rows}" columns="{cols}">',
           f' <image source="{name}.png" width="{big.width}" height="{big.height}"/>']
    for (x, y), ps in sorted(props.items(), key=lambda i: (i[0][1], i[0][0])):
        out += [f' <tile id="{y * cols + x}">', '  <properties>']
        out += [f'   <property name="{n}" type="{t}" value="{v}"/>' for n, t, v in ps]
        out += ['  </properties>', ' </tile>']
    with open(os.path.join(TILES, name + '.tsx'), 'w', newline='\n') as f:
        f.write('\n'.join(out + ['</tileset>', '']))


# ── torii gate, shared by both ───────────────────────────────────────────

def torii(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    red, hi, lo, ink = (206, 58, 44), (240, 108, 76), (138, 32, 38), (44, 26, 34)
    pw = max(2, w // 13)
    lx, rx = round(w * 0.14), round(w * 0.86) - pw
    top = round(h * 0.17)
    for x in (lx, rx):
        d.rectangle((x - 1, top, x + pw, h - 1), fill=ink)
        d.rectangle((x, top, x + pw - 1, h - 2), fill=red)
        d.line((x, top, x, h - 2), fill=hi)
        d.line((x + pw - 1, top, x + pw - 1, h - 2), fill=lo)
        if w > 40:
            d.rectangle((x - 2, h - 8, x + pw + 1, h - 1), fill=ink)
            d.rectangle((x - 1, h - 7, x + pw, h - 2), fill=(84, 74, 84))
    y2 = round(h * 0.33)
    th = max(2, h // 16)
    d.rectangle((round(w * 0.07), y2 - 1, round(w * 0.93), y2 + th), fill=ink)
    d.rectangle((round(w * 0.07) + 1, y2, round(w * 0.93) - 1, y2 + th - 1), fill=red)
    if w > 40:
        d.rectangle((w // 2 - 4, round(h * 0.14), w // 2 + 3, y2), fill=ink)
        d.rectangle((w // 2 - 3, round(h * 0.15), w // 2 + 2, y2 - 1), fill=(236, 196, 96))
        for x in range(round(w * 0.22), round(w * 0.8), 9):        # rope and paper streamers
            sag = round(3 * math.sin(math.pi * (x - w * 0.2) / (w * 0.6)))
            d.line((x, y2 + th + 1 + sag, x + 8, y2 + th + 1 + sag), fill=(222, 198, 140), width=2)
            d.rectangle((x + 3, y2 + th + 3 + sag, x + 5, y2 + th + 9 + sag), fill=(250, 246, 236))
    for x in range(w):                                              # curved top beam
        u = abs(x - (w - 1) / 2) / ((w - 1) / 2)
        y = round(h * 0.07 - h * 0.07 * u ** 2.4)
        t2 = max(3, round(h * 0.11))
        d.line((x, y, x, y + t2), fill=ink)
        d.line((x, y + 1, x, y + t2 - 1), fill=red)
        im.putpixel((x, y + 1), hi + (255,))
    return im


# ── the mountain seen from town ──────────────────────────────────────────
FOOT_LAVA = (136 - 13 - 0.54 * 124, 136 + 15 + 0.60 * 124)   # px where the two streams leave the foot

def outside():
    W, H = 17 * T, 9 * T
    y, x = np.mgrid[0:H, 0:W].astype(float)
    cx = W / 2
    u = x - cx
    half = 25 + 111 * np.clip((y - 14) / (H - 16), 0, 1) ** 1.45       # concave sides
    jag = 3.2 * noise(y / 5, np.sign(u) * 9 + 40, 3) + 1.5 * noise(y / 2, np.sign(u) * 5 + 90, 4)
    body = (np.abs(u) < half + jag) & (y > 13)
    a = u / half
    ridge = fbm(a * 7 + 30, y / 26, 11, 4)
    rgb = pick(ROCK, 2.9 - a * 1.5 + ridge * 2.6 + fbm(x / 5, y / 5, 21, 3) * 1.2
               - 0.9 * smooth(H - 26, H, y) + 0.5 * smooth(50, 10, y))
    # crater mouth
    rim = (u / 27) ** 2 + ((y - 17) / 7.5) ** 2
    rgb = np.where((rim < 1.25)[..., None], ROCK[5], rgb)
    rgb = np.where((rim < 0.95)[..., None], ROCK[1], rgb)
    v = 3.0 + 2.2 * fbm(x / 6, y / 3, 31, 3) + (1 - rim) * 1.6
    rgb = np.where(((rim < 0.72) & (y > 14))[..., None], pick(LAVA, v), rgb)
    body |= (rim < 1.25)
    # lava running down; the two big streams run off the foot onto the ground
    # (into the pools tools/make_lava_pools.py puts in ROUGE_TOWN4 below them)
    for x0, drift, y1, seed in ((-13, -0.54, H, 5), (15, 0.60, H, 6), (2, 0.1, 58, 7), (24, 0.95, 84, 8)):
        mid = x0 + drift * (y - 20) + 5 * noise(y / 13, y * 0 + seed, 50 + seed) * np.clip((H - 6 - y) / 20, 0, 1)
        wide = 2.4 * (1 - (y - 18) / (y1 - 18)) + 1.0 if y1 < H else 1.7 + 0.9 * smooth(H - 30, H, y)
        dist = np.abs(u - mid) / np.maximum(wide, 0.1)
        on = (y > 18) & (y < y1) & (body | (y1 == H) & (y > H - 12))
        rgb = np.where((on & (dist < 1.8))[..., None], LAVA[0], rgb)
        rgb = np.where((on & (dist < 1.1))[..., None], LAVA[3], rgb)
        rgb = np.where((on & (dist < 0.5))[..., None], LAVA[5], rgb)
    im = to_image(rgb, body)
    d = ImageDraw.Draw(im)
    # the trail, switching back and forth up to the crater
    pts = [(136, 144), (136, 131), (92, 112), (178, 91), (103, 72), (163, 56), (116, 43), (146, 33), (133, 25)]
    for shade, off in ((tuple(ROCK[0]), 2), (tuple(ASH[2]), 0)):
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2
            for k in range(n + 1):
                px, py = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
                r = 1.1 + 4.6 * ((py - 20) / 124) ** 1.5
                d.ellipse((px - r * 1.35, py - r * 0.6 + off, px + r * 1.35, py + r * 0.6 + off), fill=shade)
    rng = random.Random(4)
    for _ in range(90):                                    # grit on the trail
        px, py = rng.randrange(W), rng.randrange(30, H)
        if im.getpixel((px, py))[:3] == tuple(ASH[2]):
            im.putpixel((px, py), tuple(int(c) for c in ASH[rng.choice((1, 3, 4))]) + (255,))
    # boulders along the foot
    spots, px = [], 4
    while px < 270:
        if not 114 < px < 158 and min(abs(px - FOOT_LAVA[0]), abs(px - FOOT_LAVA[1])) > 9:
            spots.append((H - 5 - rng.randint(0, 5), px, rng.choice((3, 4, 5, 6, 8, 9))))
        px += rng.randint(7, 17)
    for py, px, r in sorted(spots):
        d.ellipse((px - r, py - r * 0.8, px + r, py + r * 0.7), fill=tuple(ROCK[0]))
        d.ellipse((px - r + 1, py - r * 0.8 + 1, px + r - 1, py + r * 0.7 - 1), fill=tuple(ROCK[2]))
        d.ellipse((px - r + 2, py - r * 0.8 + 1, px + r * 0.3, py), fill=tuple(ROCK[4]))
    gate = torii(34, 30)
    im.alpha_composite(gate, (136 - 17, H - 31))
    arr = np.array(im)[..., 3] > 0
    props = {}
    for ty in range(9):
        for tx in range(17):
            if arr[ty * T:ty * T + T, tx * T:tx * T + T].mean() > 0.25 and (tx, ty) != (8, 8):
                props[(tx, ty)] = [('collision', 'bool', 'true')]
    save_tileset(im, 'rouge_volcano_outside', props)


# ── the climb ────────────────────────────────────────────────────────────
COLS, ROWS = 41, 72
CX = 20.5                    # middle of the mountain, in tiles
EXIT_ROW = 64                # stepping on this row leaves
TOP = 15                     # row where the winding trail meets the summit
PATH = 2.4                   # half the trail's width
CRATER = (CX, 5.6, 9.4, 4.5)  # centre and radii
LEDGE_TIP = 7.2


def trail(r):
    k = np.clip((r - TOP) / (EXIT_ROW - 1 - TOP), 0, 1)
    return CX + 5.2 * np.sin(k * 3 * math.pi) * np.sin(np.pi * np.clip(k * 1.15, 0, 1)) ** 0.5


def flank(r):
    """Half the mountain's width at a row."""
    return np.where(r > 56, 24, 12.2 + 8.3 * np.clip((r - 14) / 42, 0, 1) ** 1.25)


def crater(x, r, grow=1.0):
    cx, cy, rx, ry = CRATER
    return np.sqrt(((x - cx) / (rx * grow)) ** 2 + ((r - cy) / (ry * grow)) ** 2)


def ledge(x, r, pad=0.0):
    return (np.abs(x - CX) < 1.95 + pad + 0.12 * (r - 9)) & (r > LEDGE_TIP - pad) & (r < 12)


def walkable(tx, ty):
    if ty > EXIT_ROW:
        return False
    x, r = tx + 0.5, ty + 0.5
    if ledge(x, r) and abs(x - CX) < 1.6 and r > LEDGE_TIP + 0.8:
        return True
    if 11 <= ty < TOP:
        return abs(x - CX) < 5.6 and crater(x, r) > 1.3
    return ty >= TOP and abs(x - trail(r)) < PATH


def lava_colour(px, py, phase):
    """Crust plates with bright seams that drift round in a loop."""
    ox, oy = 0.55 * math.cos(phase), 0.55 * math.sin(phase)
    wx = fbm(px / 2.1 + ox, py / 1.5 + oy, 61, 3)
    wy = fbm(px / 2.1 - oy, py / 1.5 + ox, 71, 3)
    n = noise(px / 1.15 + wx * 1.5, py / 0.8 + wy * 1.5, 81)
    seam = 1 - np.abs(n) * 2.6
    return pick(LAVA, 1.6 + 3.2 * np.clip(seam, 0, 1) + 1.3 * wx)


def climb():
    W, H = COLS * T, ROWS * T
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    x, r = (xx + 0.5) / T, (yy + 0.5) / T
    # relief: light falls from the top left onto a noise height field
    hgt = fbm(x / 2.6, r / 2.6, 101, 5) * 2.4 + (1 - np.abs(noise(x / 3.2, r / 5.5, 131))) * 1.5
    gy, gx = np.gradient(hgt)
    light = -(gx + gy) * 9
    up = smooth(60, 12, r)
    rgb = pick(ROCK, 2.6 + light + fbm(x / 6, r / 6, 141, 3) * 1.1 - up * 0.45)
    edge = flank(r) + 0.55 * noise(r * 1.1, np.sign(x - CX) * 7 + 60, 151) + 0.25 * noise(r * 3.1, np.sign(x - CX) * 3 + 20, 152)
    off = edge - np.abs(x - CX)
    rim_out = crater(x, r, 1.36) + 0.05 * noise(x * 1.3, r * 1.3, 155)
    solid = np.where(r < 8, rim_out < 1, off > 0)
    border = np.where(r < 8, (1 - rim_out) * 9, off)
    rgb = np.where((border < 0.4)[..., None], ROCK[1], rgb)
    rgb = np.where((border < 0.16)[..., None], ROCK[4], rgb)

    path_off = np.abs(x - trail(r)) - (PATH + 0.12 * noise(r * 2.2, np.sign(x - trail(r)) * 5 + 30, 161))
    plaza = (r < TOP + 0.8) & (r > 10.4) & (np.abs(x - CX) < 6.0 + 0.3 * noise(r * 2, x * 0, 163))
    path_off = np.where(plaza, np.minimum(path_off, -0.5), np.where(r < TOP, 5.0, path_off))
    # glowing cracks, more of them towards the top
    crack = np.abs(fbm(x / 3.4, r / 3.4, 171, 4))
    wide = 0.012 + 0.030 * up
    far = path_off > 0.75
    for lim, col in ((2.2, ROCK[0]), (1.35, LAVA[1]), (0.85, LAVA[3]), (0.38, LAVA[5])):
        rgb = np.where(((crack < wide * lim) & far & (border > 0.5))[..., None], col, rgb)
    # two lava streams from the crater down the sides
    for s, reach, seed in ((-1, 50, 181), (1, 44, 187)):
        mid = CX + s * (8.0 + 2.6 * smooth(12, 46, r)) + 1.0 * noise(r / 3.6, r * 0 + 9, seed)
        w2 = 0.95 * np.clip((reach - r) / 26, 0, 1) + 0.12
        dist = np.abs(x - mid) / w2
        on = (r > 9) & (r < reach) & (path_off > 0.4)
        flow = lava_colour(x * 1.5, r * 0.8, 0)
        rgb = np.where((on & (dist < 1.35))[..., None], ROCK[0], rgb)
        rgb = np.where((on & (dist < 1.0))[..., None], flow, rgb)
        rgb = np.where((on & (dist > 0.82) & (dist < 1.0))[..., None], LAVA[4], rgb)
    # trail of packed ash, edged with stones
    ash = pick(ASH, 2.4 + fbm(x * 1.4, r * 1.4, 201, 3) * 2.0 + light * 0.35)
    rgb = np.where((path_off < 0.22)[..., None], ROCK[1], rgb)
    rgb = np.where((path_off < 0)[..., None], ash, rgb)
    kerb = (path_off > -0.06) & (path_off < 0.3) & (noise(r * 2.3, x * 2.3, 211) > -0.25)
    rgb = np.where(kerb[..., None], pick(ROCK, 4.2 + noise(r * 5, x * 5, 212)), rgb)
    # worn log steps across it
    step = np.mod(r - 0.4, 3.0)
    onpath = (path_off < -0.02) & (r > TOP + 1.2)
    for lo, hi, col in ((0, 0.07, (222, 178, 128)), (0.07, 0.19, (160, 108, 74)), (0.19, 0.27, (84, 54, 48))):
        rgb = np.where((onpath & (step >= lo) & (step < hi))[..., None], np.array(col), rgb)
    # crater: inner wall, lava, and the ledge out over it
    c = crater(x, r)
    rgb = np.where((c < 1.3)[..., None], pick(ROCK, 3.6 + light), rgb)
    rgb = np.where((c < 1.17)[..., None], pick(ROCK, 1.2 + light * 0.6 + noise(np.arctan2(r - 5.6, x - CX) * 14, c * 3, 221)), rgb)
    rgb = np.where((c < 1.045)[..., None], np.array((150, 44, 28)), rgb)
    lake = (c < 1.0) & ~ledge(x, r, 0.24)
    rgb = np.where(lake[..., None], lava_colour(x, r, 0), rgb)
    lit = ledge(x, r, 0.24) & (r < 11)
    rgb = np.where(lit[..., None], np.array((122, 40, 30)), rgb)
    rgb = np.where((ledge(x, r, 0.1) & (r < 11.3))[..., None], ROCK[1], rgb)
    rgb = np.where((ledge(x, r) & (r < 11.6))[..., None], pick(ASH, 1.5 + fbm(x * 1.4, r * 1.4, 201, 3) * 2 + light * 0.4), rgb)
    im = to_image(rgb, solid)
    props = {}
    for ty in range(ROWS):
        for tx in range(COLS):
            if not walkable(tx, ty):
                props[(tx, ty)] = [('collision', 'bool', 'true')]
            elif ty == EXIT_ROW:
                props[(tx, ty)] = [('exit', 'bool', 'true')]
    save_tileset(im, 'rouge_volcano_climb', props)
    # lava frames: rows 0..10 of the map, only the lake itself opaque
    h2 = 11 * T
    frames = [to_image(lava_colour(x[:h2], r[:h2], math.tau * i / 6), lake[:h2]) for i in range(6)]
    sheet = Image.new('RGBA', (W, h2 * 6))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * h2))
    sheet.resize((W * 2, h2 * 12), Image.NEAREST).save(os.path.join(TILES, 'rouge_volcano_lava.png'))


# ── props ────────────────────────────────────────────────────────────────

def boulder(w, h, seed, hot=False):
    """A craggy rock, lit from the left (from below by the lava if hot)."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    u, v = (x + 0.5 - w / 2) / (w / 2), (y + 0.5) / h
    top = 0.06 + 0.5 * np.abs(u) ** 2.2 + 0.16 * noise(x / 5, x * 0 + 3, seed)
    inside = (v > top) & (np.abs(u) < 0.97 - 0.12 * (v > 0.93))
    k = 3.0 - u * 1.5 + fbm(x / 7, y / 9, seed + 5, 3) * 2.4 - (v - top) * 1.6
    rgb = pick(ROCK, k)
    if hot:
        rgb = pick(ROCK, k - 1.2)
        glow = (v > 0.72 + 0.2 * noise(x / 4, x * 0, seed + 9))
        rgb = np.where(glow[..., None], np.array((150, 52, 34)), rgb)
        rgb = np.where((glow & (v > 0.88))[..., None], np.array((226, 96, 40)), rgb)
    pad = np.pad(inside, 1)
    core = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
    rgb = np.where((inside & ~core)[..., None], ROCK[0], rgb)
    return to_image(rgb, inside)


def lantern():
    im = Image.new('RGBA', (18, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a, b, c = (170, 160, 152), (124, 114, 116), (52, 42, 50)
    d.rectangle((3, 27, 14, 31), fill=b, outline=c)
    d.rectangle((6, 18, 11, 27), fill=a, outline=c)
    d.rectangle((3, 8, 14, 18), fill=a, outline=c)
    d.rectangle((5, 10, 12, 16), fill=(255, 206, 96))
    d.rectangle((7, 11, 10, 15), fill=(255, 244, 190))
    d.polygon(((0, 8), (17, 8), (13, 3), (4, 3)), fill=b, outline=c)
    d.line((5, 4, 12, 4), fill=a)
    d.rectangle((7, 0, 10, 3), fill=a, outline=c)
    return im


def tree():
    im = Image.new('RGBA', (40, 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = random.Random(8)

    def branch(x, y, a, n, w):
        x2, y2 = x + math.cos(a) * n, y + math.sin(a) * n
        d.line((x, y, x2, y2), fill=(44, 32, 38), width=w + 2)
        d.line((x, y, x2, y2), fill=(98, 72, 66), width=w)
        if n > 5:
            branch(x2, y2, a - rng.uniform(0.35, 0.75), n * 0.72, max(1, w - 1))
            branch(x2, y2, a + rng.uniform(0.35, 0.75), n * 0.72, max(1, w - 1))
    branch(20, 43, -math.pi / 2 - 0.1, 13, 4)
    return im


def shrine():
    im = Image.new('RGBA', (38, 46), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, red, wood, stone = (44, 28, 36), (190, 54, 44), (142, 94, 64), (128, 118, 118)
    d.rectangle((3, 37, 34, 45), fill=stone, outline=ink)
    d.line((4, 38, 33, 38), fill=(172, 162, 156))
    d.rectangle((8, 18, 29, 37), fill=wood, outline=ink)
    d.rectangle((12, 23, 25, 36), fill=(58, 34, 38), outline=ink)
    d.rectangle((15, 27, 22, 36), fill=(255, 208, 110))
    for x in (9, 27):
        d.rectangle((x, 18, x + 1, 36), fill=red)
    d.polygon(((0, 18), (37, 18), (27, 5), (10, 5)), fill=(76, 88, 116), outline=ink)
    for x in range(6, 34, 5):
        d.line((19 + (x - 19) * 0.5, 6, x, 17), fill=(112, 126, 156))
    d.rectangle((8, 2, 29, 5), fill=(58, 68, 94), outline=ink)
    d.line((11, 20, 26, 20), fill=(226, 202, 146), width=2)
    for x in (13, 18, 23):
        d.rectangle((x, 22, x + 1, 25), fill=(250, 246, 236))
    return im


PROPS = [('torii', lambda: torii(104, 92)), ('rock_big', lambda: boulder(46, 40, 301)),
         ('rock', lambda: boulder(32, 26, 321)), ('rock_small', lambda: boulder(18, 14, 341)),
         ('spire', lambda: boulder(26, 48, 361)), ('rim', lambda: boulder(56, 34, 381, True)),
         ('rim2', lambda: boulder(38, 44, 391, True)), ('lantern', lantern), ('tree', tree), ('shrine', shrine)]


def props_sheet():
    """One row, each prop at the bottom of its cell; sizes go in a side file."""
    ims = [(n, f()) for n, f in PROPS]
    W, H = sum(i.width + 2 for _, i in ims), max(i.height for _, i in ims)
    sheet = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x, lines = 0, []
    for n, i in ims:
        sheet.paste(i, (x, H - i.height))
        lines.append(f'{n} {x * 2} {(H - i.height) * 2} {i.width * 2} {i.height * 2}')
        x += i.width + 2
    sheet.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(TILES, 'rouge_volcano_props.png'))
    with open(os.path.join(TILES, 'rouge_volcano_props.txt'), 'w', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def place_props():
    """(name, x, y of its foot) in px."""
    rng = random.Random(12)
    out = []
    for row in (58, 41, 26.5):
        out.append(('torii', float(trail(np.array(row))), row))
    for r in range(17, 62, 5):
        side = 1 if (r // 5) % 2 else -1
        out.append(('lantern', float(trail(np.array(r + 0.5))) + side * (PATH + 0.65), r + 0.5))
    r = 16.0
    while r < 66:
        for s in (-1, 1):
            base = float(trail(np.array(r)))
            reach = float(flank(np.array(r)))
            x = base + s * rng.uniform(PATH + 1.5, PATH + 7.5)
            if abs(x - CX) < reach - 1.2:
                kind = rng.choice(('rock_big', 'rock', 'rock', 'rock_small', 'spire', 'tree'))
                out.append((kind, x, r + rng.uniform(-0.6, 0.6)))
        r += rng.uniform(0.9, 1.5)
    for i in range(17):                                    # teeth round the far rim
        a = math.pi + math.pi * i / 16
        out.append((('rim', 'rim2')[i % 2], CRATER[0] + CRATER[2] * 1.16 * math.cos(a),
                    CRATER[1] + CRATER[3] * 1.12 * math.sin(a) + 0.3))
    for s in (-1, 1):
        out.append(('lantern', CX + s * 2.75, 11.6))
        out.append(('rock', CX + s * 6.9, 13.4))
        out.append(('spire', CX + s * 8.4, 12.2))
    out.append(('shrine', CX - 5.3, 12.0))
    return [(n, round(x * 32), round(y * 32)) for n, x, y in out]


def climb_map():
    rows = [','.join(str(y * COLS + x + 1) for x in range(COLS)) for y in range(ROWS)]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<map version="1.10" tiledversion="1.12.2" orientation="orthogonal" renderorder="right-down" '
           f'width="{COLS}" height="{ROWS}" tilewidth="32" tileheight="32" infinite="0" nextlayerid="3" nextobjectid="999">',
           ' <tileset firstgid="1" source="../TILESET/rouge_volcano_climb.tsx"/>',
           f' <layer id="1" name="Tile Layer 1" width="{COLS}" height="{ROWS}">',
           '  <data encoding="csv">', ',\n'.join(rows), '</data>', ' </layer>',
           ' <objectgroup id="2" name="props">']
    for i, (n, x, y) in enumerate(place_props(), 1):
        out += [f'  <object id="{i}" name="{n}" x="{x}" y="{y}">', '   <point/>', '  </object>']
    with open(os.path.join(WORLD, 'ROUGE_VOLCANO.tmx'), 'w', newline='\n') as f:
        f.write('\n'.join(out + [' </objectgroup>', '</map>', '']))


if __name__ == '__main__':
    outside()
    climb()
    props_sheet()
    if '--map' in sys.argv or not os.path.exists(os.path.join(WORLD, 'ROUGE_VOLCANO.tmx')):
        climb_map()
    print('volcano art written')
