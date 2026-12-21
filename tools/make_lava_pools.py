"""Draws Lava Pools, the volcanic field around the Rouge Volcano (needs numpy + Pillow):

    assets/TILESET/rouge_lava_pools.png/.tsx    ground: pools, lava streams, cliffs, ash paths
    assets/TILESET/rouge_lava_props.png/.txt    things standing about (with rouge_volcano_props)
    assets/SCREENS/lava_encounter.png           battle background
    assets/MAPS/LAVA_POOLS1-4.tmx               only if missing (or --map)
    assets/TILESET/rouge_town4_lava.png/.tsx    the pools at the volcano's foot,
                                                put into ROUGE_TOWN4's Tile Layer 2

    dino\\Scripts\\python.exe tools/make_lava_pools.py [--map] [--preview out.png]

The four maps sit round ROUGE_TOWN4 in LOST_REGION.world:
    LAVA_POOLS1 north-west  LAVA_POOLS2 north  LAVA_POOLS3 north-east (above ROUGE_TOWN3)
    LAVA_POOLS4 west
Layer 1 is Volcano1's floor except on the ash paths; both are encounter tiles,
so the whole walkable area has encounters. Layer 2 is everything else. Lava tiles are animated (Tiled shows it;
the game animates them in ANIM/lava_pools.py). The `props` object layer holds
named points for the rocks, vents and trees that stand up in the tilted view;
each one's tile is solid. Edit all of it in Tiled once the maps exist.
"""
import math
import os
import random
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_volcano import (T, TILES, ROCK, ASH, LAVA, noise, fbm, pick, smooth,      # noqa: E402
                          lava_colour, boulder, tree, to_image)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
MAPS, SCREENS = os.path.join(ROOT, 'MAPS'), os.path.join(ROOT, 'SCREENS')
NAME = 'rouge_lava_pools'
FIRSTGID = 209                       # after Volcano1 (208 tiles)
FLOOR_GID = 16                       # Volcano1's cracked floor (encounter, type lava)
COLS, ROWS = 60, 30                  # local tiles; (0, 0) is world tile (-125, -178)
ORIGIN = (-125, -178)
CHUNKS = (('LAVA_POOLS1.tmx', 0, 0), ('LAVA_POOLS2.tmx', 20, 0),
          ('LAVA_POOLS3.tmx', 40, 0), ('LAVA_POOLS4.tmx', 0, 15))
FRAMES, FRAME_MS = 4, 260

# ── layout (local tiles) ─────────────────────────────────────────────────
# cliff lines round the outside; the gaps are the ways in
WALLS = ((0, 0, 60, 0), (0, 0, 0, 30), (60, 0, 60, 15), (47, 15, 60, 15), (20, 15, 37, 15),
         (20, 15, 20, 24), (20, 29, 20, 30), (0, 30, 20, 30))
PATHS = (
    [(38.5, 16), (38.4, 12.6), (35, 10.7), (30, 10.4), (25.5, 11.9), (21, 10.6), (16, 8.9),
     (11, 10.0), (6.6, 12.3), (5.3, 16.5), (6.9, 20.5), (10.5, 23.5), (14.5, 26.2), (21, 26.3)],
    [(43.5, 16), (43.8, 13.0), (38.4, 12.6)],
    [(43.8, 13.0), (48.0, 11.3), (51.0, 10.9)],
)
POOLS = ((9.6, 4.4, 4.9, 2.3, 1), (3.4, 9.0, 1.6, 1.2, 2), (16.2, 13.0, 1.5, 0.9, 3),
         (27.5, 4.6, 3.3, 2.0, 4), (34.6, 6.6, 2.0, 1.3, 5), (22.6, 6.4, 1.3, 0.9, 6),
         (52.4, 5.4, 5.4, 2.8, 7), (56.6, 11.6, 1.9, 1.2, 8), (45.6, 6.6, 1.5, 1.0, 9),
         (14.6, 18.6, 2.5, 1.5, 10), (3.6, 24.6, 1.5, 1.1, 11), (9.8, 27.4, 1.3, 0.8, 12))
STREAMS = (([(27.2, 0.6), (27.0, 1.8), (27.4, 3.0)], 0.55), ([(30.3, 5.2), (32.0, 6.2), (33.0, 6.4)], 0.40),
           ([(52.0, 8.0), (54.6, 9.6), (56.0, 11.0)], 0.45), ([(16.9, 19.5), (18.0, 20.6), (19.6, 21.0)], 0.40),
           ([(11.0, 0.6), (10.6, 1.6), (10.2, 2.6)], 0.45))
VENTS = ((24.3, 13.4), (31.5, 13.6), (2.6, 14.0), (17.4, 23.4), (55.2, 13.5), (47.2, 13.9),
         (13.0, 13.8), (8.5, 16.3), (36.0, 3.6), (19.5, 3.2), (2.5, 19.8))
OPENINGS = ((38, 14), (43, 14), (19, 26))      # tiles that must all join up
SOUTH_WALLS = ((20, 15, 37, 15), (47, 15, 60, 15), (0, 30, 20, 30))   # between the camera and you


def seg_dist(x, y, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    k = np.clip(((x - ax) * dx + (y - ay) * dy) / max(1e-9, dx * dx + dy * dy), 0, 1)
    return np.hypot(x - ax - k * dx, y - ay - k * dy)


def line_dist(x, y, pts):
    return np.min([seg_dist(x, y, *a, *b) for a, b in zip(pts, pts[1:])], axis=0)


def inside(x, y):
    return (x >= 0) & (x < COLS) & (y >= 0) & (y < ROWS) & ((y < 15) | (x < 20))


def floor_tile():
    im = Image.open(os.path.join(TILES, 'Volcano1.png')).convert('RGB')
    t = np.array(im.crop((224, 32, 256, 64)))[::2, ::2]
    return np.tile(t, (ROWS, COLS, 1)).astype(float)


def fields(x, y):
    """Distances that everything else is drawn from, in tiles."""
    wall = np.min([seg_dist(x, y, *w) for w in WALLS], axis=0)
    wall -= 1.25 + 0.5 * fbm(x / 2.2, y / 2.2, 401, 3) + 0.2 * noise(x * 1.7, y * 1.7, 402)
    pool = np.full(x.shape, 9.0)
    for cx, cy, rx, ry, s in POOLS:
        wob = 0.22 * fbm(x / 1.6 + s * 7, y / 1.6, 410 + s, 3)
        pool = np.minimum(pool, np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) + wob)
    for pts, w in STREAMS:
        d = line_dist(x, y, pts) / w + 0.15 * noise(x * 2, y * 2, 430)
        pool = np.minimum(pool, d)
    path = np.min([line_dist(x, y, p) for p in PATHS], axis=0) - 1.05 - 0.14 * noise(x * 1.9, y * 1.9, 440)
    return wall, pool, path


def paint(phase_list):
    """Floor-with-paths (opaque) and the overlay, one overlay per lava frame."""
    W, H = COLS * T, ROWS * T
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    x, y = (xx + 0.5) / T, (yy + 0.5) / T
    wall, pool, path = fields(x, y)
    hgt = fbm(x / 2.4, y / 2.4, 451, 5) * 2.2 + (1 - np.abs(noise(x / 3, y / 4.4, 452))) * 1.4
    gy, gx = np.gradient(hgt)
    light = -(gx + gy) * 9

    # the paths: packed ash on the floor, edged with stones
    base = floor_tile()
    ash = pick(ASH, 2.2 + fbm(x * 1.4, y * 1.4, 461, 3) * 2.0 + light * 0.3)
    on_path = (path < 0) & inside(x, y)
    base = np.where((path < 0.2)[..., None] & inside(x, y)[..., None], ROCK[1], base)
    base = np.where(on_path[..., None], ash, base)
    kerb = (path > -0.08) & (path < 0.24) & (noise(x * 2.4, y * 2.4, 462) > -0.2) & inside(x, y)
    base = np.where(kerb[..., None], pick(ROCK, 4.1 + noise(x * 5, y * 5, 463)), base)
    path_px = (path < 0.24) & inside(x, y)

    rgb = np.zeros((H, W, 3))
    alpha = np.zeros((H, W))
    # scorched patches and glowing cracks (on the rough ground only)
    scorch = fbm(x / 3.5, y / 3.5, 471, 3)
    sc = (scorch > 0.18) & ~path_px
    rgb = np.where(sc[..., None], np.array((58, 40, 44)), rgb)
    alpha = np.where(sc, np.clip((scorch - 0.18) * 2.6, 0, 0.55), alpha)
    crack = np.abs(fbm(x / 3.0, y / 3.0, 481, 4))
    far = (path > 0.6) & (wall > 0.5) & (pool > 1.6)
    for lim, col in ((0.022, ROCK[0]), (0.013, LAVA[1]), (0.008, LAVA[3]), (0.0035, LAVA[5])):
        m = (crack < lim) & far
        rgb = np.where(m[..., None], col, rgb)
        alpha = np.where(m, 1.0, alpha)
    # shadow along the foot of the cliffs
    sh = (wall > 0) & (wall < 0.5) & ~path_px
    rgb = np.where(sh[..., None], np.array((40, 26, 34)), rgb)
    alpha = np.where(sh, np.maximum(alpha, 0.5 * (1 - wall / 0.5)), alpha)
    # cliffs: lit rock, rim catching the light, dark seams
    cliff = wall < 0
    crag = pick(ROCK, 2.2 + light * 1.2 + fbm(x / 1.5, y / 1.5, 491, 3) * 1.6 + np.clip(-wall, 0, 2) * 0.35)
    rgb = np.where(cliff[..., None], crag, rgb)
    rgb = np.where((cliff & (wall > -0.16))[..., None], ROCK[4], rgb)
    seam = cliff & (np.abs(noise(x * 1.2, y * 3.2, 495)) < 0.05)
    rgb = np.where(seam[..., None], ROCK[0], rgb)
    alpha = np.where(cliff, 1.0, alpha)
    # pools: rock lip, dark crust, then the lava
    lip = (pool < 1.32) & ~cliff
    rgb = np.where(lip[..., None], pick(ROCK, 2.4 + light * 0.8 + noise(x * 3, y * 3, 501) * 0.9), rgb)
    rgb = np.where((lip & (pool > 1.22))[..., None], ROCK[0], rgb)
    rgb = np.where((lip & (pool < 1.1))[..., None], np.array((122, 40, 30)), rgb)
    alpha = np.where(lip, 1.0, alpha)
    lava = (pool < 1.0) & ~cliff
    frames = []
    for ph in phase_list:
        f = rgb.copy()
        f = np.where(lava[..., None], lava_colour(x * 0.9, y * 0.9, ph), f)
        f = np.where((lava & (pool > 0.86))[..., None], LAVA[4], f)
        frames.append(f)
    alpha = np.where(path_px & ~cliff & ~lip, 0, alpha)
    alpha = np.where(inside(x, y), alpha, 0)
    return base, path_px, frames, alpha, lava, cliff | lip


# ── props ────────────────────────────────────────────────────────────────

def obsidian():
    im = Image.new('RGBA', (26, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, h, w in ((5, 20, 6), (13, 34, 8), (20, 24, 6), (9, 14, 5)):
        top = 36 - h
        d.polygon(((x - w // 2, 35), (x, top), (x + w // 2, 35)), fill=(34, 24, 46), outline=(16, 10, 22))
        d.line((x, top + 2, x - w // 4, 33), fill=(118, 92, 150))
        d.line((x + 1, top + 4, x + 1, 30), fill=(70, 52, 92))
    d.ellipse((2, 31, 24, 36), fill=(58, 44, 50))
    return im


def vent():
    im = Image.new('RGBA', (34, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(((0, 19), (9, 5), (25, 5), (33, 19)), fill=tuple(ROCK[2]), outline=tuple(ROCK[0]))
    d.polygon(((2, 19), (10, 7), (16, 7), (12, 19)), fill=tuple(ROCK[3]))
    d.ellipse((9, 2, 25, 9), fill=tuple(ROCK[0]))
    d.ellipse((12, 4, 22, 8), fill=(178, 60, 30))
    d.ellipse((14, 5, 20, 7), fill=(255, 176, 70))
    return im


def charred():
    im = tree()
    a = np.array(im).astype(float)
    a[..., :3] *= np.array((0.55, 0.5, 0.55))
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


LAVA_PROPS = [('obsidian', obsidian), ('vent', vent), ('charred', charred),
              ('spire_tall', lambda: boulder(30, 66, 521)), ('magma_rock', lambda: boulder(40, 30, 531, True)),
              ('crag', lambda: boulder(54, 52, 541))]
SIZE = {'rock_big': 2, 'crag': 2, 'magma_rock': 2, 'rim': 2}       # footprint in tiles, default 1


def props_sheet():
    ims = [(n, f()) for n, f in LAVA_PROPS]
    W, H = sum(i.width + 2 for _, i in ims), max(i.height for _, i in ims)
    sheet = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x, lines = 0, []
    for n, i in ims:
        sheet.paste(i, (x, H - i.height))
        lines.append(f'{n} {x * 2} {(H - i.height) * 2} {i.width * 2} {i.height * 2}')
        x += i.width + 2
    sheet.resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(TILES, 'rouge_lava_props.png'))
    with open(os.path.join(TILES, 'rouge_lava_props.txt'), 'w', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def place_props():
    """[(name, x, y)] in local tiles: a crowd of rocks along the cliffs, a
    scatter over the rough ground, hot rocks by the pools, and the vents."""
    rng = random.Random(77)
    out = [('vent', x, y) for x, y in VENTS]
    taken = [(x, y) for x, y in VENTS]

    def free(x, y, gap):
        return all((x - a) ** 2 + (y - b) ** 2 > gap * gap for a, b in taken)

    gy, gx = np.mgrid[0:ROWS * 4, 0:COLS * 4].astype(float)
    grid = fields((gx + 0.5) / 4, (gy + 0.5) / 4)

    def fits(x, y):
        return tuple(float(g[int(y * 4), int(x * 4)]) for g in grid)
    for _ in range(4000):
        x, y = rng.uniform(0.5, COLS - 0.5), rng.uniform(0.5, ROWS - 0.5)
        if not inside(np.array(x), np.array(y)):
            continue
        wall, pool, path = fits(x, y)
        if path < 1.0 or pool < 1.45:
            continue
        south = min(float(seg_dist(np.array(x), np.array(y), *w)) for w in SOUTH_WALLS) < 2.4
        if south and -0.6 < wall < 0.9:                            # low rocks only, you look over them
            if not free(x, y, 2.4):
                continue
            out.append((rng.choice(('rock_small', 'rock', 'rock_small')), x, y))
        elif -0.6 < wall < 0.9 and free(x, y, 1.25):               # the cliff line
            out.append((rng.choice(('spire', 'spire_tall', 'crag', 'rock_big', 'spire', 'rock')), x, y))
        elif wall > 1.2 and pool < 2.4 and free(x, y, 2.2):         # by the pools
            out.append((rng.choice(('magma_rock', 'rim2', 'rock_small', 'obsidian')), x, y))
        elif wall > 1.2 and rng.random() < 0.11 and free(x, y, 2.6):
            out.append((rng.choice(('rock', 'rock_small', 'obsidian', 'charred', 'tree', 'spire', 'rock_big')), x, y))
        else:
            continue
        taken.append((x, y))
    return out


def footprint(name, x, y):
    """Solid tiles under a prop standing at (x, y): the tile its foot is on,
    and for wide ones the tile beside it."""
    w = SIZE.get(name, 1)
    start = int(math.floor(x)) if w == 1 else int(round(x - w / 2))
    return {(start + i, int(y)) for i in range(w)}


# ── tiles and maps ───────────────────────────────────────────────────────

def build(preview=None):
    phases = [math.tau * i / FRAMES for i in range(FRAMES)]
    base, path_px, frames, alpha, lava, block = paint(phases)
    props = place_props()
    solid_props = set()
    for n, x, y in props:
        solid_props |= footprint(n, x, y)

    H, W = alpha.shape
    over = [np.dstack([f, alpha * 255]).astype(np.uint8) for f in frames]
    floor = base.astype(np.uint8)
    tiles, frames_of, props_of = [], {}, {}
    index = {}

    def add(key, imgs, ps):
        if key in index:
            return index[key]
        i = len(tiles)
        tiles.append(imgs[0])
        index[key] = i
        if len(imgs) > 1:
            frames_of[i] = imgs
        if ps:
            props_of[i] = ps
        return i

    layer1, layer2 = {}, {}
    for ty in range(ROWS):
        for tx in range(COLS):
            if not inside(np.array(tx + 0.5), np.array(ty + 0.5)):
                continue
            sl = (slice(ty * T, ty * T + T), slice(tx * T, tx * T + T))
            # layer 1: the stock floor, or ash path drawn over it
            if path_px[sl].any():
                img = np.dstack([floor[sl], np.full((T, T), 255, np.uint8)])
                layer1[(tx, ty)] = FIRSTGID + add(('p', img.tobytes()), [img], [('encounter', 'bool', 'true'), ('type', 'string', 'ash')])
            else:
                layer1[(tx, ty)] = FLOOR_GID
            # layer 2: everything else
            solid = block[sl].mean() > 0.4 or (tx, ty) in solid_props
            a = alpha[sl]
            if not a.any() and not solid:
                continue
            imgs = [o[sl].copy() for o in over]
            animated = lava[sl].any()
            if not animated:
                imgs = imgs[:1]
            ps = [('collision', 'bool', 'true')] if solid else []
            key = ('o', solid) + tuple(i.tobytes() for i in imgs)
            layer2[(tx, ty)] = FIRSTGID + add(key, imgs, ps)
    # animation frames go after the tiles they belong to
    extra = {}
    for i, imgs in frames_of.items():
        extra[i] = []
        for img in imgs[1:]:
            extra[i].append(len(tiles))
            tiles.append(img)
    cols = 16
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.zeros((rows * T, cols * T, 4), np.uint8)
    for i, img in enumerate(tiles):
        sheet[(i // cols) * T:(i // cols) * T + T, (i % cols) * T:(i % cols) * T + T] = img
    big = Image.fromarray(sheet, 'RGBA').resize((cols * 32, rows * 32), Image.NEAREST)
    big.save(os.path.join(TILES, NAME + '.png'))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<tileset version="1.10" tiledversion="1.12.2" name="{NAME}" tilewidth="32" tileheight="32" '
           f'tilecount="{cols * rows}" columns="{cols}">',
           f' <image source="{NAME}.png" width="{big.width}" height="{big.height}"/>']
    for i in sorted(set(props_of) | set(extra)):
        out.append(f' <tile id="{i}">')
        if i in props_of:
            out.append('  <properties>')
            out += [f'   <property name="{n}" type="{t}" value="{v}"/>' if t != 'string' else
                    f'   <property name="{n}" value="{v}"/>' for n, t, v in props_of[i]]
            out.append('  </properties>')
        if i in extra:
            out.append('  <animation>')
            out += [f'   <frame tileid="{f}" duration="{FRAME_MS}"/>' for f in [i] + extra[i]]
            out.append('  </animation>')
        out.append(' </tile>')
    with open(os.path.join(TILES, NAME + '.tsx'), 'w', newline='\n') as f:
        f.write('\n'.join(out + ['</tileset>', '']))

    # every way in must join up, and no prop may sit on a path
    walk = {(tx, ty) for (tx, ty) in layer1
            if not (layer2.get((tx, ty), 0) - FIRSTGID in props_of
                    and ('collision', 'bool', 'true') in props_of[layer2[(tx, ty)] - FIRSTGID])}
    seen, todo = {OPENINGS[0]}, deque([OPENINGS[0]])
    while todo:
        tx, ty = todo.popleft()
        for n in ((tx + 1, ty), (tx - 1, ty), (tx, ty + 1), (tx, ty - 1)):
            if n in walk and n not in seen:
                seen.add(n)
                todo.append(n)
    cut = [o for o in OPENINGS if o not in seen]
    print(f'{len(tiles)} tiles, {len(frames_of)} animated, {len(walk)} walkable, '
          f'{len(seen)} reachable, cut off: {cut or "none"}')
    if preview:
        comp = Image.fromarray(np.dstack([floor, np.full(floor.shape[:2], 255, np.uint8)]), 'RGBA')
        comp.alpha_composite(Image.fromarray(over[0], 'RGBA'))
        d = ImageDraw.Draw(comp)
        for tx, ty in solid_props:
            d.rectangle((tx * T, ty * T, tx * T + T - 1, ty * T + T - 1), outline=(0, 255, 255))
        for n, x, y in props:
            d.ellipse((x * T - 2, y * T - 2, x * T + 2, y * T + 2), fill=(255, 255, 255))
        for tx, ty in walk - seen:
            d.rectangle((tx * T + 5, ty * T + 5, tx * T + 10, ty * T + 10), fill=(255, 0, 255))
        comp.resize((W * 2, H * 2), Image.NEAREST).save(preview)
    return layer1, layer2, props


def write_maps(layer1, layer2, props):
    for name, ox, oy in CHUNKS:
        def csv(layer):
            return ',\n'.join(','.join(str(layer.get((ox + x, oy + y), 0)) for x in range(20)) for y in range(15))
        objs = [(n, x - ox, y - oy) for n, x, y in props if ox <= x < ox + 20 and oy <= y < oy + 15]
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<map version="1.10" tiledversion="1.12.2" orientation="orthogonal" renderorder="right-down" '
               f'width="20" height="15" tilewidth="32" tileheight="32" infinite="0" nextlayerid="4" '
               f'nextobjectid="{len(objs) + 1}">',
               ' <tileset firstgid="1" source="../TILESET/Volcano1.tsx"/>',
               f' <tileset firstgid="{FIRSTGID}" source="../TILESET/{NAME}.tsx"/>',
               ' <layer id="1" name="Tile Layer 1" width="20" height="15">',
               '  <data encoding="csv">', csv(layer1), '</data>', ' </layer>',
               ' <layer id="2" name="Tile Layer 2" width="20" height="15">',
               '  <data encoding="csv">', csv(layer2), '</data>', ' </layer>',
               ' <objectgroup id="3" name="props">']
        for i, (n, x, y) in enumerate(objs, 1):
            out += [f'  <object id="{i}" name="{n}" x="{round(x * 32)}" y="{round(y * 32)}">', '   <point/>', '  </object>']
        with open(os.path.join(MAPS, name), 'w', newline='\n') as f:
            f.write('\n'.join(out + [' </objectgroup>', '</map>', '']))


# ── pools at the foot of the volcano, in ROUGE_TOWN4 ─────────────────────
# Fed by the two streams that run off the mountain (make_volcano.FOOT_LAVA).
FOOT_POOLS = ((3.4, 10.0, 1.6, 0.85, 21), (14.4, 10.1, 1.9, 0.9, 22))
FOOT_STREAMS = (([(3.7, 8.7), (3.6, 9.3), (3.5, 9.7)], 0.30), ([(14.1, 8.7), (14.2, 9.3), (14.3, 9.7)], 0.30))
TOWN4 = os.path.join(MAPS, 'ROUGE_TOWN4.tmx')
FOOT_NAME = 'rouge_town4_lava'


def foot_pools():
    W, H = 20 * T, 15 * T
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    x, y = (xx + 0.5) / T, (yy + 0.5) / T
    pool = np.full(x.shape, 9.0)
    for cx, cy, rx, ry, s in FOOT_POOLS:
        wob = 0.2 * fbm(x / 1.4 + s * 7, y / 1.4, 410 + s, 3)
        pool = np.minimum(pool, np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) + wob)
    for pts, w in FOOT_STREAMS:
        pool = np.minimum(pool, line_dist(x, y, pts) / w)
    hgt = fbm(x / 2.4, y / 2.4, 451, 5) * 2.2
    gy, gx = np.gradient(hgt)
    light = -(gx + gy) * 9
    rgb = np.zeros((H, W, 3))
    lip = pool < 1.32
    rgb = np.where(lip[..., None], pick(ROCK, 2.4 + light * 0.8 + noise(x * 3, y * 3, 501) * 0.9), rgb)
    rgb = np.where((lip & (pool > 1.22))[..., None], ROCK[0], rgb)
    rgb = np.where((lip & (pool < 1.1))[..., None], np.array((122, 40, 30)), rgb)
    lava = pool < 1.0
    alpha = np.where(lip, 255, 0)
    frames = []
    for i in range(FRAMES):
        f = np.where(lava[..., None], lava_colour(x * 0.9, y * 0.9, math.tau * i / FRAMES), rgb)
        f = np.where((lava & (pool > 0.86))[..., None], LAVA[4], f)
        frames.append(np.dstack([f, alpha]).astype(np.uint8))
    tiles, anim, solid, cells, index = [], {}, set(), {}, {}
    for ty in range(15):
        for tx in range(20):
            sl = (slice(ty * T, ty * T + T), slice(tx * T, tx * T + T))
            if not alpha[sl].any():
                continue
            imgs = [f[sl].copy() for f in frames] if lava[sl].any() else [frames[0][sl].copy()]
            hard = lip[sl].mean() > 0.4
            key = (hard,) + tuple(i.tobytes() for i in imgs)
            if key not in index:
                index[key] = len(tiles)
                tiles.append(imgs[0])
                if len(imgs) > 1:
                    anim[index[key]] = imgs
                if hard:
                    solid.add(index[key])
            cells[(tx, ty)] = index[key]
    extra = {}
    for i, imgs in anim.items():
        extra[i] = []
        for img in imgs[1:]:
            extra[i].append(len(tiles))
            tiles.append(img)
    cols = 8
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.zeros((rows * T, cols * T, 4), np.uint8)
    for i, img in enumerate(tiles):
        sheet[(i // cols) * T:(i // cols) * T + T, (i % cols) * T:(i % cols) * T + T] = img
    Image.fromarray(sheet, 'RGBA').resize((cols * 32, rows * 32), Image.NEAREST).save(
        os.path.join(TILES, FOOT_NAME + '.png'))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<tileset version="1.10" tiledversion="1.12.2" name="{FOOT_NAME}" tilewidth="32" tileheight="32" '
           f'tilecount="{cols * rows}" columns="{cols}">',
           f' <image source="{FOOT_NAME}.png" width="{cols * 32}" height="{rows * 32}"/>']
    for i in sorted(solid | set(extra)):
        out.append(f' <tile id="{i}">')
        if i in solid:
            out += ['  <properties>', '   <property name="collision" type="bool" value="true"/>', '  </properties>']
        if i in extra:
            out.append('  <animation>')
            out += [f'   <frame tileid="{f}" duration="{FRAME_MS}"/>' for f in [i] + extra[i]]
            out.append('  </animation>')
        out.append(' </tile>')
    with open(os.path.join(TILES, FOOT_NAME + '.tsx'), 'w', newline='\n') as f:
        f.write('\n'.join(out + ['</tileset>', '']))
    put_in_town4(cells, cols * rows)


def put_in_town4(cells, count):
    """Add the tileset to ROUGE_TOWN4.tmx (once) and the pools to its Tile
    Layer 2, on cells that layer has free (or already had pools on)."""
    import re
    with open(TOWN4, encoding='utf-8', newline='') as f:
        text = f.read()
    nl = '\r\n' if '\r\n' in text else '\n'
    ref = re.search(r'<tileset firstgid="(\d+)" source="\.\./TILESET/' + FOOT_NAME + r'\.tsx"/>', text)
    if ref:
        first = int(ref.group(1))
    else:
        first = 1
        for g, src in re.findall(r'<tileset firstgid="(\d+)" source="\.\./TILESET/([^"]+)"/>', text):
            with open(os.path.join(TILES, src), encoding='utf-8') as f:
                first = max(first, int(g) + int(re.search(r'tilecount="(\d+)"', f.read()).group(1)))
        last = list(re.finditer(r'<tileset [^>]*/>', text))[-1]
        text = text[:last.end()] + nl + f' <tileset firstgid="{first}" source="../TILESET/{FOOT_NAME}.tsx"/>' + text[last.end():]
    m = re.search(r'(<layer id="\d+" name="Tile Layer 2"[^>]*>\s*<data encoding="csv">)(.*?)(</data>)', text, re.S)
    rows = [[int(v) for v in r.split(',') if v.strip()] for r in m.group(2).strip().splitlines()]
    mine = range(first, first + max(count, 400))
    for row in rows:                                   # take out the old pools first
        for i, v in enumerate(row):
            if v in mine:
                row[i] = 0
    for (tx, ty), i in cells.items():
        if rows[ty][tx] == 0:
            rows[ty][tx] = first + i
    data = nl + (',' + nl).join(','.join(str(v) for v in r) for r in rows) + nl
    text = text[:m.start(2)] + data + text[m.end(2):]
    with open(TOWN4, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    print(f'{len(cells)} pool tiles in ROUGE_TOWN4 (tileset from gid {first})')


# ── battle background ────────────────────────────────────────────────────

def battle_bg():
    """Rouge Cave's background, recoloured to glowing volcanic ground."""
    im = np.array(Image.open(os.path.join(SCREENS, 'cave_encounter.png')).convert('RGB')).astype(float)
    H, W = im.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    lum = im.mean(axis=2) / 255
    sat = im.max(axis=2) - im.min(axis=2)
    panel = (yy > H * 0.70) & (sat < 22) & (lum > 0.55)            # the two text boxes stay as they are
    warm = pick(ROCK, lum * 9.5 - 0.4)
    warm = warm * 0.75 + np.array((66, 26, 18)) * (1 - yy / H)[..., None] * 0.6
    sky = smooth(H * 0.28, 0, yy)
    warm = warm * (1 - sky[..., None] * 0.55) + np.array((214, 86, 40)) * sky[..., None] * 0.55
    x, y = xx / 28, yy / 22
    crack = np.abs(fbm(x, y, 601, 4))
    rings = (((xx - 1070) / 340) ** 2 + ((yy - 345) / 118) ** 2 > 1) & (((xx - 420) / 400) ** 2 + ((yy - 655) / 125) ** 2 > 1)
    floor = (yy > H * 0.2) & (yy < H * 0.70) & rings & (lum < 0.42)
    for lim, col in ((0.03, LAVA[1]), (0.018, LAVA[3]), (0.007, LAVA[5])):
        warm = np.where((floor & (crack < lim))[..., None], col, warm)
    out = np.where(panel[..., None], im, warm)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB').save(os.path.join(SCREENS, 'lava_encounter.png'))


if __name__ == '__main__':
    pv = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
    l1, l2, pr = build(pv)
    props_sheet()
    battle_bg()
    foot_pools()
    if '--map' in sys.argv or not os.path.exists(os.path.join(MAPS, CHUNKS[0][0])):
        write_maps(l1, l2, pr)
        print('maps written')
    print('lava pools art written')
