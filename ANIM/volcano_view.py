"""ROUGE VOLCANO: the walk up it, seen in perspective.

ROUGE_VOLCANO.tmx is an ordinary flat map: walking, collision, saving and
exits all work on tiles as usual. Only the picture is different. At the foot
it looks like every other map; over the first stretch of trail the camera
tips down behind the player until they're looking up the mountain at the
crater, and at the summit it tips forward again to look into the lava.

How: each line of the screen shows one line of the map, squeezed the further
away it is. Anything that stands up (the player, their dino, and the points in
the map's `props` object layer) is drawn upright at the size its distance calls
for, far to near, so gates and rocks grow as you walk up to them.

The art comes from tools/make_volcano.py. The egg scene is ANIM/egg_hatch.py.
Everything else is a few lines tagged `# VOLCANO` in game.py.
"""
import math
import os
import random

import pygame

import config

WORLD = 'ROUGE_VOLCANO.tmx'
TOWN = 'LOST_REGION.world'
TOWN_CRATER = (-96.5, -161.9)             # the crater seen from town, in tiles
STAIRS = (-97, -97, -148, -153)            # x from, x to, bottom row, top row
_TILES = os.path.join('assets', 'TILESET')

# Camera by map row: (row, tilt 0-1, player's height on screen 0-1)
CAMERA = ((60, 0.0, 0.533), (49, 1.0, 0.66), (20, 1.0, 0.68), (12.5, 0.62, 0.72), (8, 0.55, 0.76))
FOCAL = 400                               # smaller = things shrink faster with distance
SQUASH = 0.60                             # height of a ground tile at full tilt
STRIP = 2                                 # px of screen per line of ground
LAVA = (20.5, 5.6, 9.4, 4.5)              # crater centre and radii, in tiles
LAVA_ROWS = 11                            # rows the lava frames cover
SUMMIT_ROW, FOOT_ROW = 12, 62

DAY = {'low': ((92, 130, 190), (250, 206, 160)), 'high': ((58, 44, 104), (255, 146, 92)),
       'land': ((206, 160, 140), (150, 108, 122)), 'cloud': (255, 226, 206), 'sun': (255, 236, 170)}
NIGHT = {'low': ((20, 24, 60), (84, 74, 122)), 'high': ((12, 10, 36), (122, 60, 84)),
         'land': ((62, 54, 92), (34, 30, 60)), 'cloud': (116, 108, 156), 'sun': (226, 232, 255)}


def lerp(a, b, k):
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def ease(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def glow(radius, colour, steps=10):
    """A round light to blit with BLEND_RGB_ADD."""
    s = pygame.Surface((radius * 2, radius * 2))
    for i in range(steps):
        k = (i + 1) / steps
        pygame.draw.circle(s, mix((0, 0, 0), colour, k * k), (radius, radius), int(radius * (1 - i / steps)))
    return s


def smoke_puff(r):
    s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    rng = random.Random(r)
    for _ in range(7):
        a, d, q = rng.uniform(0, math.tau), rng.uniform(0, r * 0.42), rng.uniform(0.4, 0.6) * r
        pygame.draw.circle(s, (255, 255, 255, 255), (int(r + d * math.cos(a)), int(r + d * math.sin(a))), int(q))
    return s


class VolcanoView:
    def __init__(self, game):
        self.game = game
        self._map = None                  # the tmx the pictures were built from
        self._mips = []                   # ground at 1, 1/2, 1/4, 1/8 size
        self._lava = []                   # [frame][mip]
        self._frame = -1
        self._props = []
        self._cells = {}
        self._scaled = {}
        self._glows = {}
        self._puffs = [smoke_puff(r) for r in (10, 14, 19)]
        self._tinted = {}
        self._pops = []                   # lava bubbles: [x, y, start, size]
        self._next_pop = 0.0
        self.dim = 0.0                    # 0-1, the sun going out (egg scene)
        self.offset = (0, 0)              # shake
        self.cam = None

    @property
    def active(self):
        return self.game.current_world_file == WORLD

    # ── loading ──────────────────────────────────────────────────────────

    def _load(self):
        tmx = self.game.world_maps[0]['tmx']
        if tmx is self._map:
            return
        self._map = tmx
        ts = config.TILE_SIZE
        ground = pygame.Surface((tmx.width * ts, tmx.height * ts), pygame.SRCALPHA)
        for layer in tmx.visible_layers:
            if hasattr(layer, 'data'):
                for x, y, img in layer.tiles():
                    ground.blit(img, (x * ts, y * ts))

        def mips(surf):
            out = [surf]
            for _ in range(3):
                w, h = out[-1].get_size()
                out.append(pygame.transform.smoothscale(out[-1], (max(1, w // 2), max(1, h // 2))))
            return out
        self._mips = mips(ground)
        sheet = pygame.image.load(os.path.join(_TILES, 'rouge_volcano_lava.png')).convert_alpha()
        h = LAVA_ROWS * ts
        self._lava = [mips(sheet.subsurface((0, i * h, sheet.get_width(), h)).copy())
                      for i in range(sheet.get_height() // h)]
        self._frame = -1
        art = pygame.image.load(os.path.join(_TILES, 'rouge_volcano_props.png')).convert_alpha()
        with open(os.path.join(_TILES, 'rouge_volcano_props.txt')) as f:
            for line in f:
                name, *box = line.split()
                self._cells[name] = art.subsurface(tuple(map(int, box))).copy()
        self._props = [(o.name, o.x, o.y) for layer in tmx.layers if layer.name == 'props'
                       for o in layer if o.name in self._cells]
        self._scaled = {}

    def _glow(self, radius, colour):
        radius = max(4, int(radius) // 4 * 4)
        colour = tuple(c // 6 * 6 for c in colour)
        key = (radius, colour)
        if key not in self._glows:
            if len(self._glows) > 80:
                self._glows.clear()
            self._glows[key] = glow(radius, colour)
        return self._glows[key]

    def add_glow(self, surface, x, y, radius, colour):
        img = self._glow(radius, colour)
        surface.blit(img, img.get_rect(center=(int(x), int(y))), special_flags=pygame.BLEND_RGB_ADD)

    # ── camera ───────────────────────────────────────────────────────────

    def _aim(self, surface):
        """Work out this frame's camera from where the player's feet are."""
        w, h = surface.get_size()
        p = self.game.player.rect
        row = p.y / config.TILE_SIZE
        tilt, high = CAMERA[0][1:]
        for (r0, t0, h0), (r1, t1, h1) in zip(CAMERA, CAMERA[1:]):
            if row <= r0:
                k = ease((r0 - row) / (r0 - r1))
                tilt, high = lerp(t0, t1, k), lerp(h0, h1, k)
        self.cam = {'w': w, 'h': h, 'x': p.centerx, 'y': p.bottom, 'tilt': tilt, 'py': high * h,
                    'k': lerp(1.0, SQUASH, tilt), 'f': FOCAL * h / config.HEIGHT,
                    'high': max(0.0, min(1.0, (FOOT_ROW - row) / (FOOT_ROW - SUMMIT_ROW)))}

    def project(self, x, y):
        """Map px -> (screen x, screen y, size), or None behind the camera."""
        c = self.cam
        d = c['y'] - y
        q = 1 + d * c['tilt'] / c['f']
        if q < 0.3:
            return None
        s = 1 / q
        return (c['w'] / 2 + (x - c['x']) * s + self.offset[0],
                c['py'] - c['k'] * d * s + self.offset[1], s)

    def lava_point(self, x=LAVA[0], y=LAVA[1]):
        return self.project(x * config.TILE_SIZE, y * config.TILE_SIZE)

    # ── the picture ──────────────────────────────────────────────────────

    def draw(self, surface):
        self._load()
        self._aim(surface)
        now = pygame.time.get_ticks() / 1000.0
        self._draw_sky(surface, now)
        self._draw_plume(surface, now)
        self._draw_ground(surface, now)
        self._draw_pops(surface, now)
        self._draw_standing(surface)
        self._draw_embers(surface, now)

    def _draw_sky(self, surface, now):
        c = self.cam
        if c['tilt'] <= 0.02:
            surface.fill((40, 30, 38))
            return
        pal = NIGHT if self.game.night_active else DAY
        high, w, h = c['high'], c['w'], c['h']
        u = h / 480
        horizon = int(c['py'] - c['k'] * c['f'] / c['tilt'])
        top, low = (mix(a, b, high) for a, b in zip(pal['low'], pal['high']))
        top, low = mix(top, (10, 8, 34), self.dim * 0.92), mix(low, (40, 22, 70), self.dim * 0.85)
        land = [mix(v, (22, 16, 48), self.dim * 0.85) for v in pal['land']]
        # sky down to the horizon (it can be above the screen), haze below it
        for y in range(0, h, 4):
            if y < horizon:
                col = mix(top, low, (y / max(1, horizon)) ** 1.4)
            else:
                col = mix(mix(low, land[0], 0.5), land[1], min(1, (y - horizon) / (h * 0.7)))
            surface.fill(col, (0, y, w, 4))
        # the sun, off to the right
        sx, sy = w * 0.82, max(38 * u, horizon - 22 * u)
        bright = 1 - self.dim
        if bright > 0.03:
            self.add_glow(surface, sx, sy, 84 * u, mix((0, 0, 0), (150, 104, 60), bright))
        pygame.draw.circle(surface, mix((34, 26, 60), pal['sun'], bright), (int(sx), int(sy)), int(17 * u))
        if self.dim > 0.05:
            pygame.draw.circle(surface, mix((20, 14, 44), (190, 170, 255), self.dim * 0.5),
                               (int(sx), int(sy)), int(18 * u), 2)
        # a sea of clouds that sinks away as you climb
        cloud = mix(pal['cloud'], (44, 34, 84), self.dim * 0.85)
        rng = random.Random(5)
        for i in range(34):
            depth = (i / 33) ** 1.3
            y = horizon + (10 + 250 * depth + 90 * high * depth) * u
            size = (26 + 110 * depth) * u
            x = (rng.uniform(0, 1) * (w + 300) + now * (3 + 9 * depth) - c['x'] * 0.16 * depth) % (w + 300) - 150
            if y - size > h:
                continue
            col = mix(mix(low, cloud, 0.55), cloud, depth)
            for dx, dy, r in ((-0.5, 0.06, 0.42), (0, -0.05, 0.56), (0.55, 0.05, 0.4)):
                ww, hh = size * r * 2.2, size * r * 0.5
                pygame.draw.ellipse(surface, col, (x + dx * size - ww / 2, y + dy * size - hh / 2, ww, hh))

    def _puff(self, i, colour, size):
        size = max(4, int(size) // 4 * 4)
        colour = tuple(c // 8 * 8 for c in colour)
        key = (i, colour, size)
        if key not in self._tinted:
            if len(self._tinted) > 240:
                self._tinted.clear()
            s = pygame.transform.scale(self._puffs[i], (size, size))
            s.fill(colour + (255,), special_flags=pygame.BLEND_RGBA_MULT)
            self._tinted[key] = s
        return self._tinted[key]

    def _draw_plume(self, surface, now):
        """Smoke and firelight over the crater, from anywhere on the mountain."""
        at = self.lava_point(y=2.0)
        if not at or self.cam['tilt'] < 0.05:
            return
        x, y, s = at
        near = ease((s - 0.35) / 0.35)               # close up it would hide the lake
        beat = 0.85 + 0.15 * math.sin(now * 2.1)
        self.add_glow(surface, x, y, 250 * s, mix((0, 0, 0), (170, 64, 24), beat * (1 - 0.5 * near)))
        for i in range(18):
            k = (now * 0.055 + i / 18) % 1
            size = (80 + 300 * k) * s
            col = mix((214, 104, 60), (92, 78, 92), min(1, k * 3.2))
            img = self._puff(i % 3, mix(col, (40, 30, 62), self.dim * 0.8), size)
            img.set_alpha(int(210 * (1 - k) * min(1, k * 8) * (1 - 0.72 * near)))
            surface.blit(img, img.get_rect(center=(int(x + (math.sin(i * 2.4) * 46 + 190 * k * k) * s),
                                                   int(y - 520 * k * s))))

    def _draw_ground(self, surface, now):
        c = self.cam
        frame = int(now * 4) % len(self._lava)
        if frame != self._frame:
            self._frame = frame
            for ground, lava in zip(self._mips, self._lava[frame]):
                ground.blit(lava, (0, 0))
        w, h, tilt, k, f = c['w'], c['h'], c['tilt'], c['k'], c['f']
        full_w, full_h = self._mips[0].get_size()
        lake = LAVA_ROWS * config.TILE_SIZE
        cx = w / 2 + self.offset[0]
        for sy in range(0, h + STRIP, STRIP):
            v = c['py'] + self.offset[1] - (sy + STRIP / 2)
            den = k - v * tilt / f
            if den <= 0.004:
                continue                             # sky
            d = v / den
            my = c['y'] - d
            if not 0 <= my < full_h:
                continue
            s = 1 / (1 + d * tilt / f)
            level = 0 if s > 0.7 else 1 if s > 0.38 else 2 if s > 0.2 else 3
            src = self._mips[level]
            step = 1 << level
            wob = 2.2 * s * math.sin(now * 3.2 + sy * 0.16) if my < lake else 0     # heat haze
            x0, x1 = c['x'] - (cx + wob) / s, c['x'] + (w - cx - wob) / s
            a, b = max(0.0, x0), min(float(full_w), x1)
            if b - a < step:
                continue
            ix = int(a / step)
            iw = min(max(1, int(math.ceil((b - a) / step)) + 1), src.get_width() - ix)
            iy = min(src.get_height() - 1, int(my / step))
            left = cx + wob + (ix * step - c['x']) * s
            line = pygame.transform.scale(src.subsurface((ix, iy, iw, 1)),
                                          (max(1, int(round(iw * step * s))), STRIP))
            surface.blit(line, (round(left), sy))

    def _prop(self, name, s):
        img = self._cells[name]
        size = (max(1, int(img.get_width() * s) // 2 * 2), max(1, int(img.get_height() * s) // 2 * 2))
        key = (name, size)
        if key not in self._scaled:
            if len(self._scaled) > 400:
                self._scaled.clear()
            self._scaled[key] = img if size == img.get_size() else (
                pygame.transform.smoothscale(img, size) if s < 0.75 else pygame.transform.scale(img, size))
        return self._scaled[key]

    def _draw_standing(self, surface):
        """Everything upright, far to near, the player and dino among them."""
        g = self.game
        c = self.cam
        ts = config.TILE_SIZE
        f = g.follower
        things = [(y, name, x) for name, x, y in self._props]
        things.append((g.player.rect.bottom, 'player', 0))
        if f.visible:
            things.append((f.y + ts - 0.5, 'dino', 0))
        things.sort(key=lambda t: t[0])
        for y, name, x in things:
            if name == 'player':
                px, py = round(c['w'] / 2 + self.offset[0]), round(c['py'] + self.offset[1])
                self._shadow(surface, px, py - 3, 1)
                img = g.player.image
                surface.blit(img, (px - img.get_width() // 2, py - img.get_height()))
                continue
            if name == 'dino':
                self._draw_follower(surface, f)
                continue
            at = self.project(x, y)
            if not at:
                continue
            sx, sy, s = at
            if s < 0.1 or s > 3:
                continue
            img = self._prop(name, s)
            r = img.get_rect(midbottom=(round(sx), round(sy)))
            if not r.colliderect((0, 0, c['w'], c['h'])):
                continue
            if s > 1.12 and r.w > 60:            # passing the camera: don't hide the player
                img = img.copy()
                img.set_alpha(int(255 * max(0.25, 1 - (s - 1.12) / 0.3)))
            surface.blit(img, r)
            if name in ('lantern', 'shrine'):
                lift = 0.60 if name == 'lantern' else 0.3
                self.add_glow(surface, sx, sy - img.get_height() * lift, 46 * s, (96, 62, 22))

    @staticmethod
    def _shadow(surface, x, y, s):
        sh = pygame.Surface((max(1, int(26 * s)), max(1, int(9 * s))), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0, 0, 0, 80), sh.get_rect())
        surface.blit(sh, sh.get_rect(center=(round(x), round(y))))

    def _draw_follower(self, surface, f):
        """The follower draws itself as on any map, onto a small card that is
        then stood up in the right place."""
        ts = config.TILE_SIZE
        at = self.project(f.x + ts / 2, f.y + ts)
        if not at:
            return
        sx, sy, s = at
        if f.state == 'follow' and f._dino['name'] not in config.DINO_FLOATS:
            self._shadow(surface, sx, sy - 3, s)
        size = 192
        card = pygame.Surface((size, size), pygame.SRCALPHA)
        cam_x, cam_y = round(f.x) + ts // 2 - size // 2, round(f.y) + ts - 128
        for front in (False, True):
            f.draw(card, cam_x, cam_y, in_front=front)
        if abs(s - 1) > 0.02:
            card = pygame.transform.scale(card, (int(size * s), int(size * s)))
        surface.blit(card, (round(sx - size / 2 * s), round(sy - 128 * s)))

    # ── lava ─────────────────────────────────────────────────────────────

    def burst(self, n=9):
        """The lake boils over for a moment."""
        now = pygame.time.get_ticks() / 1000.0
        for i in range(n):
            a, r = random.uniform(0, math.tau), random.uniform(0.1, 0.8)
            self._pops.append([LAVA[0] + LAVA[2] * r * math.cos(a),
                               min(LAVA[1] - 0.7 + LAVA[3] * r * math.sin(a), 6.4),
                               now + i * 0.11, random.uniform(1.1, 2.1)])

    def _draw_pops(self, surface, now):
        if now > self._next_pop:
            self._next_pop = now + random.uniform(0.25, 0.7)
            if len(self._pops) < 12:
                a, r = random.uniform(0, math.tau), random.uniform(0.1, 0.85)
                self._pops.append([LAVA[0] + LAVA[2] * r * math.cos(a), LAVA[1] + LAVA[3] * r * math.sin(a),
                                   now, random.uniform(0.5, 1.0)])
        self._pops = [p for p in self._pops if now - p[2] < 1.1]
        for x, y, t0, big in self._pops:
            t = now - t0
            if t < 0 or (abs(x - LAVA[0]) < 2.8 and y > 6.6):      # not through the ledge
                continue
            at = self.lava_point(x, y)
            if not at or at[2] < 0.18:
                continue
            sx, sy, s = at
            s *= big
            if t < 0.4:                                             # swelling bubble
                r = 11 * s * (t / 0.4) ** 0.6
                pygame.draw.ellipse(surface, (120, 26, 22), (sx - r - 2, sy - r * 1.1 - 2, r * 2 + 4, r * 1.7 + 4))
                pygame.draw.ellipse(surface, (240, 112, 32), (sx - r, sy - r * 1.1, r * 2, r * 1.7))
                pygame.draw.ellipse(surface, (255, 224, 124), (sx - r * 0.6, sy - r * 0.9, r * 0.7, r * 0.5))
                continue
            k = (t - 0.4) / 0.7                                     # pop: ring and drops
            r = (11 + 16 * k) * s
            if k < 0.6:
                pygame.draw.ellipse(surface, mix((255, 200, 90), (190, 50, 24), k / 0.6),
                                    (sx - r, sy - r * 0.4, r * 2, r * 0.8), max(1, int(2 * s)))
            for i in range(7):
                a = -math.pi * (i + 0.5) / 7
                px = sx + math.cos(a) * 40 * s * k
                py = sy + math.sin(a) * 62 * s * k + 88 * s * k * k
                q = max(1, int(4 * s * (1 - k)))
                pygame.draw.rect(surface, (255, 190, 70) if i % 2 else (236, 100, 30), (px - q, py - q, q * 2, q * 2))

    def _draw_embers(self, surface, now):
        c = self.cam
        u = c['h'] / 480
        for i in range(int(6 + 34 * c['high'])):
            seed = (i * 0.618) % 1
            k = (now * (0.10 + 0.09 * seed) + seed * 5) % 1
            x = (seed * 7.3 % 1) * c['w'] + math.sin(now * 1.3 + i) * 16 * u + 40 * k * u
            y = c['h'] * (1.05 - 1.1 * k)
            q = 2 if i % 3 else 3
            if math.sin(now * 5 + i * 2) > -0.6:
                surface.fill(mix((255, 220, 120), (200, 60, 30), k), (int(x), int(y), q, q))

    # ── seen from town ───────────────────────────────────────────────────

    def town_lift(self):
        """Px to raise the camera by on the stairs up to the mountain, so that
        all of it comes into view."""
        if self.game.current_world_file != TOWN:
            return 0
        ts = config.TILE_SIZE
        p = self.game.player.rect
        x0, x1, bottom, top = STAIRS
        if not (x0 * ts <= p.x <= x1 * ts and p.y < bottom * ts):
            return 0
        return int(170 * ease((bottom * ts - p.y) / ((bottom - top) * ts)))

    def draw_town(self, surface, cam_x, cam_y):
        """Smoke and glow over the mountain in ROUGE_TOWN4."""
        if self.game.current_world_file != TOWN:
            return
        ts = config.TILE_SIZE
        x, y = TOWN_CRATER[0] * ts - cam_x, TOWN_CRATER[1] * ts - cam_y
        w, h = surface.get_size()
        if not (-260 < x < w + 260 and -120 < y < h + 160):
            return
        now = pygame.time.get_ticks() / 1000.0
        self.add_glow(surface, x, y, 76 + 6 * math.sin(now * 2.1), (120, 46, 18))
        for i in range(12):
            k = (now * 0.08 + i / 12) % 1
            img = self._puff(i % 3, mix((206, 108, 70), (98, 84, 98), min(1, k * 3)), 22 + 74 * k)
            img.set_alpha(int(190 * (1 - k) * min(1, k * 8)))
            surface.blit(img, img.get_rect(center=(int(x + math.sin(i * 2.4) * 12 + 66 * k * k), int(y - 4 - 120 * k))))

    # ── standing at the edge ─────────────────────────────────────────────

    def facing_lava(self):
        """Is the player on the ledge, with the lake right in front of them?"""
        if not self.active:
            return False
        ts = config.TILE_SIZE
        p = self.game.player
        dx, dy = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}[p.facing]
        tx, ty = p.rect.x // ts + dx, p.rect.y // ts + dy
        if (tx, ty) not in self.game.solid_tile_coords:
            return False
        x, y = tx + dx + 0.5, ty + dy + 0.5          # past the rock lip
        return ((x - LAVA[0]) / LAVA[2]) ** 2 + ((y - LAVA[1]) / LAVA[3]) ** 2 < 1
