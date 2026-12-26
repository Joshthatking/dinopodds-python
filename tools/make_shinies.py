"""Shiny recolors of every dino -> assets/DINOS/SHINY/{FRONT,BACK,OVERWORLD}/

    python tools/make_shinies.py                  remakes every shiny (overwrites them!)
    python tools/make_shinies.py Luna Creuw       remakes only these
    python tools/make_shinies.py --preview        also writes shiny_preview.png
                                                  (normal above, shiny below)

Each shiny is the dino's own art with some colors swapped, like a Pokemon
shiny. The swap is a list of RULES per dino (RECIPES below). A rule picks the
pixels whose hue / saturation / brightness fall inside its ranges, then
changes them. Every rule looks at the ORIGINAL colors and the first rule that
matches a pixel wins, so rules never undo each other.

  pick:   h=(lo, hi)  hue in degrees, 0 red, 30 orange, 60 yellow, 120 green,
                      200 blue, 270 purple, 320 pink. lo > hi wraps past red.
          s=(lo, hi)  saturation 0..1  (0 = grey / white / black)
          v=(lo, hi)  brightness 0..1  (0 = black)
  change: dh=deg      turn the hue by this much
          H=deg       set the hue
          sm=x  S=x   multiply / set saturation
          vm=x  va=x  multiply / add to brightness
          vr=(a, b)   stretch brightness so 0 -> a and 1 -> b (b < a flips it,
                      e.g. white body -> black body)

A hand-drawn shiny can replace any file: drop it in the SHINY folder with the
same name and don't run this script for that dino again.
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import config                                    # noqa: E402

SRC = config.DINOS_PATH
OUT = config.DINOS_SHINY

# Shared colour moves
_WHITE = dict(s=(0, 0.28), v=(0.55, 1))          # white / light grey body
_CREAM = dict(h=(15, 75), s=(0, 0.55), v=(0.4, 1))   # bone / cream body
_DARK = dict(s=(0, 0.6), v=(0.07, 0.45))         # black / charcoal body (not the outline)
_FIRE_ORANGE = dict(h=(345, 62), s=(0.35, 1), v=(0.3, 1))
_FIRE_BLUE = dict(h=(185, 255), s=(0.3, 1), v=(0.36, 1))   # bright = fire, dark = body

RECIPES = {
    # ── asked for ──────────────────────────────────────────────────────
    # white body -> a lighter shade of black, crystals stay
    'Drafy':      [dict(**_WHITE, S=0.08, H=230, vr=(0.12, 0.42)), dict(**_CREAM, S=0.08, H=230, vr=(0.12, 0.42))],
    'Drafyton':   [dict(**_WHITE, S=0.08, H=230, vr=(0.12, 0.42)), dict(**_CREAM, S=0.08, H=230, vr=(0.12, 0.42))],
    # blue fire -> orange fire
    'Ghoulflame': [dict(**_FIRE_BLUE, dh=-195, sm=1.1, vm=1.05)],
    'Ghoulmage':  [dict(h=(185, 238), s=(0.3, 1), v=(0.42, 1), dh=-195, sm=1.1, vm=1.05)],   # its body is violet-blue: keep it
    # orange lava / fire -> blue
    'Volem':      [dict(**_FIRE_ORANGE, dh=190)],
    'Bouldava':   [dict(**_FIRE_ORANGE, dh=190)],
    # red lava -> purple
    'Lavaleo':    [dict(**_FIRE_ORANGE, dh=-95, sm=0.9)],
    'Laviathan':  [dict(**_FIRE_ORANGE, dh=-95, sm=0.9)],
    # red-orange body -> black, yellow flame and fur stay
    'Volkit':     [dict(h=(345, 27), s=(0.45, 1), S=0.12, H=250, vr=(0.04, 0.33))],
    'Tygraflare': [dict(h=(345, 27), s=(0.45, 1), S=0.12, H=250, vr=(0.04, 0.33))],
    # brown spikes -> white spikes
    'Anemamace':  [dict(h=(0, 60), s=(0.15, 1), v=(0, 0.8), S=0.04, vr=(0.55, 1))],
    # brown armor -> silver armor
    'Palidian':   [dict(h=(5, 55), s=(0.12, 1), v=(0, 0.75), S=0.07, H=215, vr=(0.28, 1))],
    # purple accents -> deep blue
    'Vusion':     [dict(h=(250, 320), s=(0.25, 1), H=222, sm=1.05, vm=0.9)],
    # black body -> greyish white
    'Creuw':      [dict(**_DARK, S=0.06, H=220, vr=(0.5, 1.6))],
    'Luna':       [dict(**_DARK, S=0.06, H=220, vr=(0.5, 1.6))],

    # ── the rest ───────────────────────────────────────────────────────
    # brown bark -> silver, to match Palidian
    'Floravel':   [dict(h=(5, 55), s=(0.12, 1), v=(0, 0.75), S=0.07, H=215, vr=(0.28, 1)),
                   dict(h=(60, 170), s=(0.15, 1), dh=35)],   # + leaves -> mint
    # blue -> bubblegum pink
    'Corlave':    [dict(h=(180, 260), s=(0.2, 1), H=325, sm=0.9)],
    # white coat -> chocolate
    'Bullu':      [dict(**_WHITE, H=25, S=0.45, vm=0.62)],
    'Bullicorn':  [dict(**_WHITE, H=25, S=0.45, vm=0.62)],
    # yellow -> pink
    'Voltzbee':   [dict(h=(30, 70), s=(0.3, 1), H=320, sm=0.85)],
    'Voltzqueen': [dict(h=(30, 70), s=(0.3, 1), H=320, sm=0.85)],
    # wood -> cherry blossom
    'Teamtwood':  [dict(h=(0, 50), s=(0.1, 1), dh=-35, sm=0.8, vm=1.08)],
    'Forestwood': [dict(h=(0, 50), s=(0.1, 1), dh=-35, sm=0.8, vm=1.08),
                   dict(h=(70, 170), s=(0.15, 1), H=330, sm=0.7, vm=1.1)],
    # red / orange fire -> green fire
    'Pectura':    [dict(h=(345, 62), s=(0.3, 1), dh=115, sm=0.75, vm=0.85)],
    'Browler':    [dict(h=(345, 62), s=(0.3, 1), dh=115, sm=0.75, vm=0.85)],
    # white -> gold
    'Netaslam':   [dict(**_WHITE, H=45, S=0.45)],
    'Netyrant':   [dict(**_WHITE, H=45, S=0.45)],
    # brown -> panda grey
    'Chomper':    [dict(h=(0, 50), s=(0.15, 1), H=215, sm=0.25)],
    # gold shell -> jade
    'Sortle':     [dict(h=(20, 65), s=(0.2, 1), H=150, sm=0.85)],
    # ice blue -> rose crystal
    'Frostle':    [dict(h=(170, 240), s=(0.1, 1), H=325, sm=0.8)],
    # green cactus -> purple cactus, fire stays
    'Prickly':    [dict(h=(65, 170), s=(0.15, 1), dh=170)],
    'Cyflactus':  [dict(h=(65, 170), s=(0.15, 1), dh=170)],
    # lavender ghost -> mint ghost
    'Ghoslink':   [dict(h=(200, 330), s=(0.03, 1), H=150)],
    # purple -> crimson
    'Prowscar':   [dict(h=(220, 320), s=(0.1, 1), H=352, sm=1.1)],
    'Scarlust':   [dict(h=(220, 320), s=(0.1, 1), H=352, sm=1.1)],
    # sand -> stormy blue-grey
    'Typhoonray': [dict(h=(15, 60), s=(0.1, 1), H=205, sm=0.7)],
    'Typhantom':  [dict(h=(15, 60), s=(0.1, 1), H=205, sm=0.7)],
    # grey clouds -> sunset pink, yellow bolts -> cyan
    'Stormulus':  [dict(h=(40, 70), s=(0.35, 1), H=185),
                   dict(s=(0, 0.35), v=(0.2, 1), H=330, S=0.28)],
    'Tempestulos': [dict(h=(40, 70), s=(0.35, 1), H=185),
                    dict(s=(0, 0.35), v=(0.2, 1), H=280, S=0.3)],
    # yellow -> electric cyan
    'Skolt':      [dict(h=(35, 70), s=(0.3, 1), H=190)],
    # gold rock -> rose quartz
    'Roxer':      [dict(h=(10, 65), s=(0.15, 1), H=335, sm=0.65)],
    'Rockull':    [dict(h=(10, 65), s=(0.15, 1), H=335, sm=0.65)],
    # blue -> crimson
    'Gartunis':   [dict(h=(180, 260), s=(0.15, 1), H=350)],
    'Relucturen': [dict(h=(180, 300), s=(0.08, 1), H=350, sm=1.4)],
    # white / grey -> gold
    'Magnecrab':  [dict(**_WHITE, H=45, S=0.5)],
    'Tridacian':  [dict(**_WHITE, H=45, S=0.5)],
    # tropical -> sunset
    'Seasoo':     [dict(h=(60, 260), s=(0.15, 1), dh=-110)],
    # blue -> bronze
    'Sharka':     [dict(h=(180, 250), s=(0.15, 1), H=28, sm=0.9)],
    'Sharktastrophe': [dict(h=(180, 250), s=(0.15, 1), H=28, sm=0.9)],
    # blue -> gold
    'Draxolotyl': [dict(h=(190, 260), s=(0.2, 1), H=45, vm=1.1)],
    # marshmallow -> toasted, fire -> blue
    'Malmallow':  [dict(**_FIRE_ORANGE, dh=190), dict(**_WHITE, H=30, S=0.4, vm=0.85)],
    'Mallowking': [dict(**_FIRE_ORANGE, dh=190), dict(**_WHITE, H=30, S=0.4, vm=0.85)],
    # ice blue -> mint ice
    'Rhysnow':    [dict(h=(170, 250), s=(0.1, 1), H=150)],
    'Rhinecicle': [dict(h=(170, 250), s=(0.1, 1), H=150)],
    # ice blue -> lilac
    'Auraliz':    [dict(h=(170, 250), s=(0.1, 1), H=285)],
    'Auralizer':  [dict(h=(170, 250), s=(0.1, 1), H=285)],
    # blue -> gold
    'Frynx':      [dict(h=(180, 260), s=(0.1, 1), H=42, sm=1.2)],
    'Crystalynx': [dict(h=(180, 260), s=(0.1, 1), H=42, sm=1.2)],
    # pumpkin -> ghost pumpkin, dark cloak -> deep green
    'Scarecrux':  [dict(h=(10, 60), s=(0.35, 1), H=195, sm=0.5, vm=1.1),
                   dict(s=(0, 0.6), v=(0.05, 0.45), H=140, S=0.4)],
    'Gourdecrux': [dict(h=(10, 60), s=(0.35, 1), H=195, sm=0.5, vm=1.1),
                   dict(s=(0, 0.6), v=(0.05, 0.45), H=140, S=0.4)],
    # dark crystal -> gold
    'Cobaltion':  [dict(s=(0, 0.5), H=45, S=0.5)],
    # night bloom -> cherry blossom
    'Celestreeyl': [dict(h=(190, 310), s=(0.15, 1), H=330, sm=0.85, vm=1.1)],
    # purple -> teal
    'Deimo':      [dict(h=(220, 320), s=(0.05, 1), H=178)],
    # gold -> rose gold
    'VY':         [dict(h=(20, 65), s=(0.2, 1), H=350, sm=0.65)],
    # violet -> crimson
    'Mayvoid':    [dict(h=(200, 320), s=(0.1, 1), H=352)],
    # blue water / ice -> pink
    'Tsunami':    [dict(h=(180, 260), s=(0.1, 1), H=320, sm=0.8)],
    'Tsukito':    [dict(h=(180, 260), s=(0.1, 1), H=320, sm=0.8)],
    # ice blue -> violet, white fur stays
    'Yetiwoo':    [dict(h=(180, 260), s=(0.1, 1), H=275)],
}


# ── colour maths ───────────────────────────────────────────────────────

def _rgb_to_hsv(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    d = mx - mn
    safe = np.where(d == 0, 1, d)
    h = np.where(mx == r, ((g - b) / safe) % 6,
        np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4)) * 60
    h = np.where(d == 0, 0, h)
    s = np.where(mx == 0, 0, d / np.where(mx == 0, 1, mx))
    return h, s, mx


def _hsv_to_rgb(h, s, v):
    h = (h % 360) / 60
    i = np.floor(h).astype(int) % 6
    f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1)


def _in(x, rng):
    lo, hi = rng
    return (x >= lo) & (x <= hi)


def _hue_in(h, rng):
    lo, hi = rng
    return (h >= lo) & (h <= hi) if lo <= hi else (h >= lo) | (h <= hi)


def recolor(img, rules):
    a = np.asarray(img.convert('RGBA')).astype(np.float64) / 255
    h, s, v = _rgb_to_hsv(a[..., :3])
    nh, ns, nv = h.copy(), s.copy(), v.copy()
    taken = a[..., 3] == 0
    for r in rules:
        m = ~taken
        if 'h' in r:
            m &= _hue_in(h, r['h'])
        if 's' in r:
            m &= _in(s, r['s'])
        if 'v' in r:
            m &= _in(v, r['v'])
        taken |= m
        th, ts, tv = h[m], s[m], v[m]
        if 'dh' in r:
            th = th + r['dh']
        if 'H' in r:
            th = np.full_like(th, r['H'])
        if 'sm' in r:
            ts = ts * r['sm']
        if 'S' in r:
            ts = np.full_like(ts, r['S'])
        if 'vr' in r:
            lo, hi = r['vr']
            tv = lo + tv * (hi - lo)
        if 'vm' in r:
            tv = tv * r['vm']
        if 'va' in r:
            tv = tv + r['va']
        nh[m], ns[m], nv[m] = th, np.clip(ts, 0, 1), np.clip(tv, 0, 1)
    rgb = _hsv_to_rgb(nh, ns, nv)
    out = np.concatenate([rgb, a[..., 3:]], -1)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


# ── which files belong to a dino ───────────────────────────────────────

def _real(path):
    """The file on disk for path, matching the name without caring about
    case (Floravel.PNG vs Floravel.png), or None."""
    folder, base = os.path.split(path)
    if not os.path.isdir(folder):
        return None
    for f in os.listdir(folder):
        if f.lower() == base.lower():
            return os.path.join(folder, f)
    return None


def sources(name):
    paths = [config.ENCOUNTER_DINOS_PATHS.get(name), config.ENCOUNTER_DINOS_PATHS.get(name + '2'),
             os.path.join(config.DINOS_FRONT, f'{name}.png'),
             os.path.join(config.DINOS_BACK, f'{name}_back.png'),
             os.path.join(config.DINO_OVERWORLD_DIR, f'{name}_overworld.png')]
    found = []
    for p in paths:
        real = p and _real(p)
        if real and real not in found:
            found.append(real)
    return found


def make(name):
    for src in sources(name):
        rel = os.path.relpath(src, SRC)
        dst = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        recolor(Image.open(src), RECIPES[name]).save(dst)
        print('  ', dst)


def preview(names, path='shiny_preview.png', cell=150, cols=10):
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cell, rows * cell * 2), (90, 90, 110, 255))
    for i, n in enumerate(names):
        src = _real(config.ENCOUNTER_DINOS_PATHS.get(n, os.path.join(config.DINOS_FRONT, f'{n}.png')))
        if not src:
            continue
        x, y = (i % cols) * cell, (i // cols) * cell * 2
        for k, im in enumerate((Image.open(src).convert('RGBA'), recolor(Image.open(src), RECIPES[n]))):
            im.thumbnail((cell - 4, cell - 4), Image.NEAREST)
            sheet.alpha_composite(im, (x + 2, y + 2 + k * cell))
    sheet.save(path)
    print('preview ->', path)


if __name__ == '__main__':
    from data import DINO_DATA
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    names = args or list(DINO_DATA)
    missing = [n for n in names if n not in RECIPES]
    if missing:
        sys.exit(f'no recipe for: {", ".join(missing)}')
    for n in names:
        print(n)
        make(n)
    if '--preview' in sys.argv:
        preview(names)
