"""Overworld walk sheets for every dino -> assets/DINOS/OVERWORLD/<Name>_overworld.png

    python tools/make_overworld.py                 makes only the sheets that are missing
    python tools/make_overworld.py Luna Sharka     remakes these (overwrites them!)

Each sheet is 4x4 frames of CELL px. Rows: down, left, right, up. Columns: still,
step, still, other step. The front battle sprite makes the first three rows and
the back sprite the last; the art is then bent for each frame the way that dino
moves (MOTIONS below). A hand-drawn sheet can replace any of them as long as it
keeps the 4x4 layout with square frames; delete one to have it made again.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import config                                    # noqa: E402

OUT = os.path.join('assets', 'DINOS', 'OVERWORLD')
CELL = 48
K = 4                        # the bending happens at K x the final size
BIG = CELL * K

# name: (motion, size in px of the longest side, options)
#   front  the battle art faces the viewer, so the side rows get turned instead
#   right  the front art looks right, not left
#   heavy  slow, weighty steps    sway  tail / flame / leaves swing (px)
#   thin   wispy art: drop wisps narrower than this many px and keep gaps open
#   crop   cut this much off the bottom
#   dive   a long body: tilt it to point down / up the screen
DINOS = {
    'Floravel':       ('walk', 31, dict(sway=1.0)),
    'Palidian':       ('walk', 41, dict(heavy=True, sway=1.0)),
    'Volkit':         ('walk', 34, dict(sway=1.5)),
    'Tygraflare':     ('walk', 44, dict(sway=1.8)),
    'Corlave':        ('waddle', 31, dict(front=True)),
    'Anemamace':      ('waddle', 39, dict(front=True)),
    'Bullu':          ('walk', 31, {}),
    'Bullicorn':      ('walk', 42, {}),
    'Voltzbee':       ('fly', 33, dict(flap=2.5, top=True)),
    'Voltzqueen':     ('fly', 40, dict(flap=3.0, top=True)),
    'Teamtwood':      ('walk', 34, {}),
    'Forestwood':     ('walk', 42, {}),
    'Creuw':          ('hop', 28, dict(lift=4)),
    'Luna':           ('fly', 42, dict(flap=7.0)),
    'Pectura':        ('fly', 32, dict(flap=4.0, front=True)),
    'Browler':        ('fly', 41, dict(flap=5.0)),
    'Netaslam':       ('fly', 36, dict(flap=4.5, right=True)),
    'Netyrant':       ('fly', 42, dict(flap=4.5, front=True)),
    'Chomper':        ('waddle', 36, dict(front=True, legs=True)),
    'Sortle':         ('walk', 33, dict(heavy=True)),
    'Frostle':        ('walk', 35, dict(heavy=True)),
    'Prickly':        ('hop', 31, dict(lift=4, front=True, crop=0.06)),
    'Cyflactus':      ('waddle', 38, dict(front=True, sway=1.2, crop=0.06)),
    'Ghoslink':       ('hover', 37, dict(wave=2.2)),
    'Prowscar':       ('walk', 36, dict(sway=1.8)),
    'Scarlust':       ('walk', 41, dict(sway=1.8)),
    'Ghoulflame':     ('hover', 33, dict(wave=1.2, sway=1.0, front=True)),
    'Ghoulmage':      ('hover', 41, dict(wave=1.2, sway=1.4, front=True, thin=9)),
    'Typhoonray':     ('glide', 37, dict(right=True)),
    'Typhantom':      ('glide', 42, {}),
    'Stormulus':      ('hover', 37, dict(wave=1.6, front=True)),
    'Tempestulos':    ('hover', 44, dict(wave=1.8, sway=1.2, front=True)),
    'Skolt':          ('walk', 37, dict(sway=2.0)),
    'Roxer':          ('walk', 37, dict(front=True)),
    'Rockull':        ('walk', 42, dict(front=True, heavy=True)),
    'Gartunis':       ('slither', 36, {}),
    'Relucturen':     ('slither', 43, {}),
    'Magnecrab':      ('scuttle', 35, dict(front=True)),
    'Tridacian':      ('scuttle', 40, dict(front=True)),
    'Seasoo':         ('paddle', 41, {}),
    'Sharka':         ('swim', 38, dict(dive=True)),
    'Sharktastrophe': ('swim', 45, dict(dive=True)),
    'Draxolotyl':     ('walk', 41, dict(sway=2.2)),
    'Bouldava':       ('hop', 31, dict(lift=3, front=True, sway=1.2)),
    'Volem':          ('walk', 43, dict(front=True, heavy=True, sway=1.2)),
    'Mallowking':     ('walk', 40, dict(front=True, sway=1.2)),
    'Lavaleo':        ('hop', 35, dict(lift=6, front=True)),
    'Laviathan':      ('walk', 42, dict(front=True, heavy=True)),
    'Rhysnow':        ('walk', 33, {}),
    'Rhinecicle':     ('walk', 43, dict(heavy=True)),
    'Auraliz':        ('walk', 37, dict(sway=2.0)),
    'Auralizer':      ('walk', 43, dict(sway=1.5)),
    'Frynx':          ('walk', 34, dict(sway=1.0)),
    'Crystalynx':     ('walk', 42, dict(sway=1.0, thin=9)),
    'Scarecrux':      ('hover', 37, dict(wave=2.2, front=True)),
    'Gourdecrux':     ('hover', 40, dict(wave=1.8, sway=1.0, front=True)),
    'Vusion':         ('walk', 38, dict(front=True)),
    'Drafy':          ('hop', 30, dict(lift=5, legs=True, sway=1.5)),
    'Cobaltion':      ('hover', 41, dict(wave=0.0, spread=1.5, front=True)),
    'Celestreeyl':    ('walk', 44, dict(front=True, heavy=True, sway=1.6)),
    'Deimo':          ('walk', 41, dict(heavy=True)),
    'VY':             ('fly', 44, dict(flap=6.0)),
    'Mayvoid':        ('hover', 42, dict(wave=1.8, sway=1.0)),
    'Tsunami':        ('hop', 28, dict(lift=4, front=True)),
    'Tsukito':        ('walk', 40, dict(front=True, heavy=True)),
    'Yetiwoo':        ('walk', 42, dict(front=True, heavy=True)),
    # Drafyton and Malmallow have hand-made sheets
}
AIR = {'fly': 5, 'hover': 4, 'swim': 4, 'glide': 5, 'paddle': 3}    # px off the ground
STEP = (0, 1, 0, -1)         # which foot is out in each frame


def load(path, thin=0):
    """The sprite, trimmed, premultiplied, as floats 0..1."""
    im = Image.open(path).convert('RGBA')
    if thin:
        solid = im.getchannel('A').point(lambda v: 255 * (v > 100))
        thick = solid.filter(ImageFilter.MinFilter(thin)).filter(ImageFilter.MaxFilter(thin + 2))
        im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', im.size), thick))
    im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox())
    a = np.asarray(im).astype(float) / 255
    a[..., :3] *= a[..., 3:]
    return a


def resize(a, w, h):
    chans = [np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((w, h), Image.BOX if h < a.shape[0] else Image.BILINEAR))
             for c in range(4)]
    return np.clip(np.stack(chans, -1), 0, 1)


def sample(a, x, y):
    """Bilinear lookup; outside is empty."""
    h, w = a.shape[:2]
    p = np.zeros((h + 2, w + 2, 4))
    p[1:-1, 1:-1] = a
    x, y = np.clip(x + 1, 0, w + 0.999), np.clip(y + 1, 0, h + 0.999)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    return ((p[y0, x0] * (1 - fx) + p[y0, x0 + 1] * fx) * (1 - fy)
            + (p[y0 + 1, x0] * (1 - fx) + p[y0 + 1, x0 + 1] * fx) * fy)


def smooth(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def find_feet(a):
    """x positions (0..1) of the feet: where the outline reaches down furthest."""
    solid = a[..., 3] > 0.5
    h, w = solid.shape
    low = np.array([np.max(np.nonzero(col)[0]) if col.any() else 0 for col in solid.T]).astype(float)
    k = max(3, w // 25)
    low = np.convolve(np.pad(low, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    feet = []
    for x in np.argsort(-low):
        if low[x] < h * 0.72:
            break
        if all(abs(x - f) > w * 0.17 and low[min(x, f):max(x, f) + 1].min() < min(low[x], low[f]) - h * 0.02
               for f in feet):
            feet.append(x)
    feet = sorted(f / w for f in feet[:4])
    return feet if len(feet) > 1 else [0.3, 0.7]


def stepping(u, feet, sharp=0.07):
    """-1..1 over u: which way each foot goes, blending in between."""
    num = den = 1e-6
    for i, f in enumerate(feet):
        g = np.exp(-((u - f) / sharp) ** 2 / 2) + 1e-5
        num, den = num + g * (1 if i % 2 == 0 else -1), den + g
    return num / den


def frame(a, motion, opt, i, side):
    """One frame. `a` faces left (or away, for the back). Returns CELL x CELL."""
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:BIG, 0:BIG].astype(float)
    ground = BIG - K * 2
    left = (BIG - w) / 2
    s, c = STEP[i], (1, 0, -1, 0)[i]
    phase = math.pi / 2 * i
    X, Y = xx - left, yy - (ground - h)      # position inside the sprite
    Y = Y + AIR.get(motion, 0) * K
    sx, sy = np.zeros_like(X), np.zeros_like(Y)  # how far the art here has moved
    u, v = X / w, Y / h
    mid = (u - 0.5) * 2

    def rotate(deg, cy):
        nonlocal X, Y, u, v
        r = math.radians(deg)
        px, py = X - w / 2, Y - h * cy
        X, Y = px * math.cos(r) + py * math.sin(r) + w / 2, -px * math.sin(r) + py * math.cos(r) + h * cy
        u, v = X / w, Y / h

    def legs(swing, lift, top=0.70):
        wgt = smooth(v, top, 0.95)
        g = stepping(u, opt['feet']) * s
        return (swing * K * g * wgt * (1 if side else 0.35),
                -lift * K * np.maximum(0, -g) * wgt)

    if opt.get('dive') and not side:
        rotate(-32, 0.5)

    if motion == 'walk':
        heavy = opt.get('heavy')
        lx, ly = legs(2.2 if heavy else 2.8, 2.4 if heavy else 3.0)
        sx += lx
        sy += ly + abs(s) * K * (1 - smooth(v, 0.6, 0.95))     # the body dips on each step
        if heavy:
            rotate(2.5 * s, 1.0)
    elif motion == 'scuttle':
        lx, ly = legs(2.0, 2.5, 0.72)
        sx += lx + s * K * 1.2 * (1 - v)
        sy += ly + s * K * 1.0 * mid * (1 - smooth(v, 0.5, 0.9))   # claws go up and down in turn
    elif motion == 'waddle':
        rotate(8 * s, 1.0)
        sy -= abs(s) * K * 1.2
        if opt.get('legs'):
            lx, ly = legs(1.5, 2.0)
            sx, sy = sx + lx, sy + ly
    elif motion == 'hop':
        if s:
            sy -= opt['lift'] * K * (1.0 if s > 0 else 0.8) + K * 1.0 * (1 - v)          # off the ground, stretched
            if opt.get('legs'):
                wgt = smooth(v, 0.7, 0.95)
                sx += K * 2.2 * wgt * np.where(u < 0.5, -1, 1) * (1 if side else 0.3)
        elif i == 2:
            sy += K * 1.8 * (1 - v)          # squashed on landing
    elif motion == 'fly':
        reach = np.abs(mid) ** 1.5
        if opt.get('top'):
            reach = reach * (1 - smooth(v, 0.35, 0.8)) + 0.25 * (1 - v)
        sy += -opt['flap'] * K * s * reach + K * 1.2 * s
        X = (X - w / 2) * (1 + 0.10 * abs(s)) + w / 2
        sx += K * 0.6 * c * smooth(v, 0.7, 1.0)                # feet trail
    elif motion == 'hover':
        sy += K * 1.2 * s
        sx += opt['wave'] * K * np.sin(v * 5.5 - phase) * smooth(v, 0.35, 1.0)
        if opt.get('spread'):
            X = X + opt['spread'] * K * s * mid * -1
    elif motion == 'swim':
        if side:
            sy += K * (0.5 + 2.2 * np.clip(u, 0, 1) ** 2) * np.sin(u * 4.5 - phase)
            X = np.where(u > 0.6, w * 0.6 + (X - w * 0.6) * (1 + 0.22 * (1 - c)), X)      # tail swings away
        else:
            sx += K * 2.0 * np.sin(v * 5.0 - phase) * 0.8
    elif motion == 'glide':
        sy += K * 2.4 * np.sin(np.abs(mid) * 2.2 - phase) * np.abs(mid) * smooth(v, 0.3, 0.7) + K * 0.8 * s
        sx += K * 2.6 * np.sin(v * 5 + phase) * (1 - smooth(v, 0.15, 0.55))              # the whirling tail
    elif motion == 'paddle':
        sy += -K * 3.0 * s * np.abs(mid) ** 1.6 * smooth(v, 0.35, 0.65) + K * 0.8 * s
        sx += K * 0.8 * c * mid * smooth(v, 0.4, 0.8)
    elif motion == 'slither':
        sx += K * 2.2 * np.sin(v * 5.5 - phase) * (0.35 + 0.65 * np.clip(v, 0, 1))
        sy += K * 0.6 * abs(s)

    if opt.get('sway'):
        sx += opt['sway'] * K * (s if motion != 'hover' else np.sin(phase + v * 4)) * np.clip(1 - v * 1.6, 0, 1)

    big = sample(a, X - sx, Y - sy)
    return big.reshape(CELL, K, CELL, K, 4).mean((1, 3))


def squeeze(a, kx, turn=0.0):
    """Narrower; `turn` > 0 also slides the middle (the face) to the left."""
    h, w = a.shape[:2]
    nw = max(1, int(round(w * kx)))
    u = (np.arange(nw) + 0.5) / nw
    u = u + turn * u * (1 - u)
    x, y = np.meshgrid(u * w - 0.5, np.arange(h, dtype=float))
    return sample(a, x, y)


def crisp(cell, thin=False):
    """Small soft frame -> hard-edged pixel art with a dark outline."""
    alpha = cell[..., 3]
    rgb = cell[..., :3] / np.maximum(alpha, 1e-6)[..., None]
    solid = alpha > (0.62 if thin else 0.42)
    pad = np.pad(rgb * solid[..., None], ((1, 1), (1, 1), (0, 0)), mode='edge')
    n = np.pad(solid.astype(float), 1, mode='edge')
    blur = sum(pad[1 + dy:pad.shape[0] - 1 + dy, 1 + dx:pad.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    cnt = sum(n[1 + dy:n.shape[0] - 1 + dy, 1 + dx:n.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    soft = blur / np.maximum(cnt, 1)[..., None]
    rgb = np.clip(rgb + 0.75 * (rgb - soft), 0, 1)              # bring back the detail
    grey = rgb.mean(-1, keepdims=True)
    rgb = np.clip(grey + (rgb - grey) * 1.12, 0, 1)
    out = np.zeros((CELL, CELL, 4))
    out[..., :3], out[..., 3] = rgb, 1
    out[~solid] = 0
    p = np.pad(solid, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    edge = near & ~solid
    if thin:        # only outline where there's open space beyond, not inside gaps
        edge &= cnt <= 4
    out[edge, :3] = np.clip(soft[edge] * 0.18, 0, 0.16)
    out[edge, 3] = 1
    return out


def fit(a, size):
    h, w = a.shape[:2]
    k = size * K / max(w, h)
    return resize(a, max(1, round(w * k)), max(1, round(h * k)))


def limit(a, air):
    """Keep room in the cell for the outline, the bounce and the flap."""
    h, w = a.shape[:2]
    k = min(1, (CELL - 4) * K / w, (CELL - 5 - air) * K / h)
    return resize(a, round(w * k), round(h * k)) if k < 1 else a


def make_sheet(name):
    motion, size, opt = DINOS[name]
    opt = dict(opt)
    air = AIR.get(motion, 0) + opt.get('lift', 0)
    front = load(config.ENCOUNTER_DINOS_PATHS[name], opt.get('thin', 0))
    back = load(os.path.join(config.DINOS_BACK, f'{name}_back.png'), opt.get('thin', 0))
    if opt.get('crop'):
        front, back = (a[:int(a.shape[0] * (1 - opt['crop']))] for a in (front, back))
    if opt.get('right'):
        front = front[:, ::-1]
    front = limit(fit(front, size - 2), air)
    # the back art has its own scale: give both the same amount of body
    k = math.sqrt((front[..., 3] > 0.5).sum() / (back[..., 3] > 0.5).sum())
    back = limit(resize(back, round(back.shape[1] * k), round(back.shape[0] * k)), air)
    if opt.get('front'):
        down, side, up = front, squeeze(front, 0.84, 0.55), back
    else:
        down, side, up = squeeze(front, 0.82), front, squeeze(back, 0.86)
    rows = []
    for art, is_side in ((down, False), (side, True), (None, True), (up, False)):
        if art is None:
            rows.append([f[:, ::-1] for f in rows[1]])
            continue
        opt['feet'] = find_feet(art)
        rows.append([crisp(frame(art, motion, opt, i, is_side), opt.get('thin')) for i in range(4)])
    sheet = np.concatenate([np.concatenate(r, 1) for r in rows], 0)
    im = Image.fromarray((sheet * 255).round().astype('u1'), 'RGBA')
    alpha = im.getchannel('A')
    im = im.convert('RGB').quantize(40, method=Image.MEDIANCUT, dither=Image.NONE).convert('RGB')
    im.putalpha(alpha)
    return im


if __name__ == '__main__':
    for dino in sys.argv[1:] or DINOS:
        path = os.path.join(OUT, f'{dino}_overworld.png')
        if sys.argv[1:] or not os.path.exists(path):
            make_sheet(dino).save(path)
            print('made', path)
