"""LAVA POOLS: the north of Rouge Town and the Lava Pools round the volcano,
seen from low down.

Rouge Town 3/4 and LAVA_POOLS1-4 are ordinary maps in LOST_REGION.world:
walking, collision, encounters and saving all work on tiles as usual. Only the
picture changes. Walking north out of the plaza (or up the stairs from Rouge
Town 1) the camera sinks behind the player over a few tiles, and from then on
the ground runs off towards a smoky horizon, the volcano stands up out of it,
lava pools glow, bubble and steam.

Uses the same trick as the walk up the volcano (ANIM/volcano_view.py): every
line of the screen shows one line of the map, squeezed by its distance, and
anything that stands up is drawn upright, far to near. What stands up:
  * the volcano in ROUGE_TOWN4 (its rouge_volcano_outside tiles),
  * tiles from STAND_SETS on layer 3 and up (trees, rocks, the DinoCenter),
    each joined-up group as one piece,
  * the named points in each map's `props` object layer (tools/make_lava_pools.py),
  * people, item balls, the player and their dino.
Lava tiles with a Tiled animation are animated.

Everything else is a few lines tagged `# LAVA POOLS` in game.py.
"""
import math
import os
import random

import pygame
import pytmx

import config
from ANIM.volcano_view import VolcanoView, TOWN, TOWN_CRATER, mix, ease, lerp

TILT_MAPS = {'ROUGE_TOWN3.tmx', 'ROUGE_TOWN4.tmx',
             'LAVA_POOLS1.tmx', 'LAVA_POOLS2.tmx', 'LAVA_POOLS3.tmx', 'LAVA_POOLS4.tmx'}
AROUND = (-141, -194, -50, -132)          # tiles kept in the picture: x0, y0, x1, y1
STAND_SETS = {'biomes', 'PC_GYM2'}
VOLCANO_SET = 'rouge_volcano_outside'
RAMP = 4.0                                # tiles over which the camera sinks
TILT, SQUASH, FOCAL, PLAYER_Y = 0.9, 0.62, 360, 0.68
STRIP = 2
_TILES = os.path.join('assets', 'TILESET')
SHEETS = ('rouge_volcano_props', 'rouge_lava_props')

SKY = {'top': (52, 26, 44), 'low': (224, 124, 84), 'fog': (170, 104, 92), 'ridge': (92, 54, 66)}
SKY_NIGHT = {'top': (12, 10, 30), 'low': (110, 52, 60), 'fog': (84, 52, 66), 'ridge': (36, 24, 44)}


class LavaPoolsView(VolcanoView):
    def __init__(self, game):
        super().__init__(game)
        self._index_of = None             # world_maps the zone tables came from
        self._zone = []                   # tilted maps, as px rects
        self._gates = []                  # px centres of the tiles you come in from
        self._built_of = None             # world_maps the picture came from
        self._stand = []                  # (base y, left x, image, key)
        self._volcano = None              # (base y, left x, image)
        self._anim = []                   # (mip-level offsets, frames by level)
        self._pools = []                  # (x, y, size) in px: the middle of each pool
        self._steam = []                  # (x, y, strength) in px
        self._fogged = {}
        self._strip = None
        self._glows_drawn = []

    # ── where it applies ─────────────────────────────────────────────────

    def _index(self):
        maps = self.game.world_maps
        if maps is self._index_of:
            return
        self._index_of = maps
        ts = config.TILE_SIZE
        self._zone = [pygame.Rect(m['x'], m['y'], m['width'], m['height'])
                      for m in maps if m['name'] in TILT_MAPS]
        other = [pygame.Rect(m['x'], m['y'], m['width'], m['height'])
                 for m in maps if m['name'] not in TILT_MAPS]
        solid = self.game.solid_tile_coords
        gates = set()
        for r in self._zone:
            for tx in range(r.left // ts, r.right // ts):
                for ty in range(r.top // ts, r.bottom // ts):
                    if (tx, ty) in solid:
                        continue
                    for n in ((tx + 1, ty), (tx - 1, ty), (tx, ty + 1), (tx, ty - 1)):
                        px, py = n[0] * ts, n[1] * ts
                        if (n not in solid and not any(z.collidepoint(px, py) for z in self._zone)
                                and any(o.collidepoint(px, py) for o in other)):
                            gates.add(n)
        self._gates = [((x + 0.5) * ts, (y + 0.5) * ts) for x, y in gates]

    def amount(self):
        """0 = the usual view from above, 1 = all the way down."""
        g = self.game
        if g.current_world_file != TOWN or not hasattr(g, 'world_maps'):
            return 0.0
        self._index()
        p = g.player.rect
        if not any(z.collidepoint(p.centerx, p.centery) for z in self._zone):
            return 0.0
        if not self._gates:
            return 1.0
        d = min(math.hypot(p.centerx - x, p.centery - y) for x, y in self._gates)
        return ease((d / config.TILE_SIZE - 0.5) / RAMP)

    @property
    def active(self):
        g = self.game
        if g.heal_anim or g.orb_fx or (g.cutscene and 'fx' in g.cutscene):
            return False
        return self.amount() > 0.02

    # ── building the picture ─────────────────────────────────────────────

    def _load(self):
        maps = self.game.world_maps
        if maps is self._built_of:
            return
        self._built_of = maps
        ts = config.TILE_SIZE
        x0, y0, x1, y1 = AROUND
        self._origin = (x0 * ts, y0 * ts)
        ground = pygame.Surface(((x1 - x0) * ts, (y1 - y0) * ts))
        floor = None
        for m in maps:
            if m['name'] == 'ROUGE_TOWN4.tmx':
                floor = m['tmx'].get_tile_image(0, m['tmx'].height - 1, 0)     # the plain cracked floor
        if floor:
            pad = floor.copy()
            pad.fill((150, 132, 140), special_flags=pygame.BLEND_RGB_MULT)
            for x in range(0, ground.get_width(), ts):
                for y in range(0, ground.get_height(), ts):
                    ground.blit(pad, (x, y))
        else:
            ground.fill((90, 70, 74))
        stand, volcano, anim, props = {}, {}, [], []
        for m in maps:
            mx, my = m['x'] // ts, m['y'] // ts
            if mx + m['width'] // ts <= x0 or mx >= x1 or my + m['height'] // ts <= y0 or my >= y1:
                continue
            tmx = m['tmx']
            for layer in tmx.visible_layers:
                if isinstance(layer, pytmx.TiledObjectGroup):
                    if layer.name == 'props':
                        props += [(o.name, m['x'] + o.x, m['y'] + o.y) for o in layer if o.name]
                    continue
                if not isinstance(layer, pytmx.TiledTileLayer):
                    continue
                num = self.game._layer_num(layer)
                for x, y, gid in layer:
                    if not gid:
                        continue
                    img = tmx.get_tile_image_by_gid(gid)
                    if not img:
                        continue
                    wx, wy = mx + x, my + y
                    if not (x0 <= wx < x1 and y0 <= wy < y1):
                        continue
                    kind = getattr(tmx.get_tileset_from_gid(gid), 'name', '')
                    if kind == VOLCANO_SET:
                        volcano[(wx, wy)] = img
                        continue
                    if kind in STAND_SETS and num >= 3:
                        ts_ = tmx.get_tileset_from_gid(gid)
                        local = tmx.tiledgidmap.get(gid, gid) - ts_.firstgid
                        stand.setdefault((wx, wy), []).append((num, img, kind, local, ts_.columns or 1))
                        continue
                    ground.blit(img, ((wx - x0) * ts, (wy - y0) * ts))
                    frames = (tmx.get_tile_properties_by_gid(gid) or {}).get('frames')
                    if frames and len(frames) > 1:
                        anim.append((wx, wy, [tmx.get_tile_image_by_gid(f.gid) for f in frames]))
        ground = ground.convert() if pygame.display.get_surface() else ground
        self._mips = [ground]
        for _ in range(3):
            w, h = self._mips[-1].get_size()
            self._mips.append(pygame.transform.smoothscale(self._mips[-1], (max(1, w // 2), max(1, h // 2))))
        # lava: each tile's frames at each mip size
        self._anim = []
        for wx, wy, frames in anim:
            gx, gy = (wx - x0) * ts, (wy - y0) * ts
            by_level = []
            for lvl in range(4):
                s = ts >> lvl
                by_level.append([pygame.transform.smoothscale(f, (s, s)) if lvl else f for f in frames])
            self._anim.append((gx, gy, by_level))
        self._frame = -1
        self._pools = self._clusters({(wx, wy) for wx, wy, _ in anim})
        # things that stand up
        self._stand = self._strips(stand)
        self._volcano = None
        if volcano:
            xs, ys = [p[0] for p in volcano], [p[1] for p in volcano]
            img = pygame.Surface(((max(xs) - min(xs) + 1) * ts, (max(ys) - min(ys) + 1) * ts), pygame.SRCALPHA)
            for (wx, wy), tile in volcano.items():
                img.blit(tile, ((wx - min(xs)) * ts, (wy - min(ys)) * ts))
            self._volcano = ((max(ys) + 1) * ts, min(xs) * ts, min(ys) * ts, img)
        self._cells = {}
        for sheet in SHEETS:
            art = pygame.image.load(os.path.join(_TILES, sheet + '.png')).convert_alpha()
            with open(os.path.join(_TILES, sheet + '.txt')) as f:
                for line in f:
                    name, *box = line.split()
                    self._cells[name] = art.subsurface(tuple(map(int, box))).copy()
        self._props = [(n, x, y) for n, x, y in props if n in self._cells]
        self._steam = [(x, y - 10, 1.0) for n, x, y in self._props if n == 'vent']
        rng = random.Random(3)
        for x, y, size in self._pools:
            for _ in range(1 + int(size > 3)):
                a = rng.uniform(0, math.tau)
                self._steam.append((x + math.cos(a) * size * 9, y + math.sin(a) * size * 6, 0.55))
        self._scaled, self._fogged = {}, {}

    @staticmethod
    def _strips(tiles):
        """Standing tiles as one-tile-wide strips, each stood up at its own
        foot. A tile joins the one above it when they also sit one above the
        other in their tileset (the two halves of a tree, a building's wall
        under its roof); otherwise it starts a new thing. Strips side by side
        at the same foot line up into the whole thing again."""
        ts = config.TILE_SIZE
        out = []
        for wx in sorted({t[0] for t in tiles}):
            ys = sorted(t[1] for t in tiles if t[0] == wx)
            runs, run = [], [ys[0]]
            for y in ys[1:]:
                if y == run[-1] + 1:
                    run.append(y)
                else:
                    runs.append(run)
                    run = [y]
            runs.append(run)
            for run in runs:
                cut = [[run[0]]]
                for y in run[1:]:
                    joined = any(a[2] == b[2] and a[3] + a[4] == b[3]
                                 for a in tiles[(wx, y - 1)] for b in tiles[(wx, y)])
                    if joined:
                        cut[-1].append(y)
                    else:
                        cut.append([y])
                for part in cut:
                    img = pygame.Surface((ts, len(part) * ts), pygame.SRCALPHA)
                    for i, y in enumerate(part):
                        for _, tile, *_ in sorted(tiles[(wx, y)], key=lambda l: l[0]):
                            img.blit(tile, (0, i * ts))
                    out.append(((part[-1] + 1) * ts, wx * ts, img, ('strip', wx, part[0])))
        return out

    @staticmethod
    def _clusters(tiles):
        ts = config.TILE_SIZE
        out, left = [], set(tiles)
        while left:
            todo, group = [left.pop()], []
            while todo:
                t = todo.pop()
                group.append(t)
                for n in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)):
                    if n in left:
                        left.discard(n)
                        todo.append(n)
            cx = sum(t[0] for t in group) / len(group) + 0.5
            cy = sum(t[1] for t in group) / len(group) + 0.5
            out.append((cx * ts, cy * ts, math.sqrt(len(group))))
        return out

    # ── camera ───────────────────────────────────────────────────────────

    def _aim(self, surface):
        w, h = surface.get_size()
        p = self.game.player.rect
        r = self.amount()
        self.cam = {'w': w, 'h': h, 'x': p.centerx, 'y': p.bottom, 'tilt': TILT * r,
                    'py': lerp(h / 2 + config.TILE_SIZE / 2, PLAYER_Y * h, r),
                    'k': lerp(1.0, SQUASH, r), 'f': FOCAL * h / config.HEIGHT, 'high': 0.3 * r, 'r': r}

    def _fog(self, s):
        """How far into the haze something at scale s is, 0-0.85."""
        return max(0.0, min(1.0, (0.62 - s) / 0.36)) * self.cam['r']

    def _pal(self):
        return SKY_NIGHT if self.game.night_active else SKY

    # ── the picture ──────────────────────────────────────────────────────

    def draw(self, surface):
        self._load()
        self._aim(surface)
        now = pygame.time.get_ticks() / 1000.0
        surface.fill(self._pal()['fog'])
        self._draw_sky(surface, now)
        self._draw_ground(surface, now)
        self._draw_glows(surface, now)
        self._draw_pops(surface, now)
        self._draw_standing(surface, now)
        self._draw_embers(surface, now)

    def _horizon(self):
        c = self.cam
        if c['tilt'] < 0.01:
            return -10 ** 6
        return c['py'] + self.offset[1] - c['k'] * c['f'] / c['tilt']

    def _draw_sky(self, surface, now):
        c = self.cam
        horizon = int(self._horizon())
        if horizon <= 0:
            return
        pal = self._pal()
        w, u = c['w'], c['h'] / 480
        for y in range(0, horizon + 4, 4):
            surface.fill(mix(pal['top'], pal['low'], min(1.0, y / max(1, horizon)) ** 1.6), (0, y, w, 4))
        # a hazy sun low in the smoke
        sx, sy = w * 0.22 - c['x'] * 0.01 % w, horizon - 40 * u
        if not self.game.night_active:
            self.add_glow(surface, sx, sy, 70 * u, (120, 70, 40))
            pygame.draw.circle(surface, (255, 214, 160), (int(sx), int(sy)), int(12 * u))
        # far ridges, sliding past slowly as you walk
        for depth, (height, shade) in enumerate(((30, 0.35), (19, 0.6), (10, 0.85))):
            col = mix(pal['low'], pal['ridge'], shade)
            shift = c['x'] * (0.015 + 0.02 * depth)
            pts = [(0, horizon + 2)]
            for x in range(-8, w + 16, 8):
                t = (x + shift) / (60 + 30 * depth)
                y = horizon - (height + 7 * math.sin(t * 1.7 + depth) + 5 * math.sin(t * 4.3 + depth * 2)
                               + 3 * math.sin(t * 9.1)) * u
                pts.append((x, y))
            pts.append((w, horizon + 2))
            pygame.draw.polygon(surface, col, pts)
        # drifting ash clouds
        rng = random.Random(9)
        for i in range(10):
            y = horizon * rng.uniform(0.08, 0.7)
            size = rng.uniform(50, 120) * u
            x = (rng.uniform(0, w + 300) + now * rng.uniform(3, 8) - c['x'] * 0.05) % (w + 300) - 150
            col = mix(pal['top'], pal['low'], min(1.0, y / max(1, horizon) + 0.2))
            pygame.draw.ellipse(surface, col, (x - size, y - size * 0.18, size * 2, size * 0.36))

    def _draw_ground(self, surface, now):
        c = self.cam
        frame = int(now * 1000 / 260)
        if self._anim and frame != self._frame:
            self._frame = frame
            for gx, gy, by_level in self._anim:
                for lvl, frames in enumerate(by_level):
                    self._mips[lvl].blit(frames[frame % len(frames)], (gx >> lvl, gy >> lvl))
        w, h, tilt, k, f = c['w'], c['h'], c['tilt'], c['k'], c['f']
        ox, oy = self._origin
        full_w, full_h = self._mips[0].get_size()
        cx = w / 2 + self.offset[0]
        fog = self._pal()['fog']
        if self._strip is None or self._strip.get_width() != w or self._strip.get_at((0, 0))[:3] != fog:
            self._strip = pygame.Surface((w, STRIP))
            self._strip.fill(fog)
        for sy in range(0, h + STRIP, STRIP):
            v = c['py'] + self.offset[1] - (sy + STRIP / 2)
            den = k - v * tilt / f
            if den <= 0.004:
                continue
            d = v / den
            gy = c['y'] - d - oy
            if not 0 <= gy < full_h:
                continue
            s = 1 / (1 + d * tilt / f)
            level = 0 if s > 0.7 else 1 if s > 0.38 else 2 if s > 0.2 else 3
            src = self._mips[level]
            step = 1 << level
            x0, x1 = c['x'] - ox - cx / s, c['x'] - ox + (w - cx) / s
            a, b = max(0.0, x0), min(float(full_w), x1)
            if b - a < step:
                continue
            ix = int(a / step)
            iw = min(max(1, int(math.ceil((b - a) / step)) + 1), src.get_width() - ix)
            iy = min(src.get_height() - 1, int(gy / step))
            left = cx + (ix * step - (c['x'] - ox)) * s
            line = pygame.transform.scale(src.subsurface((ix, iy, iw, 1)),
                                          (max(1, int(round(iw * step * s))), STRIP))
            surface.blit(line, (round(left), sy))
            haze = self._fog(s)
            if haze > 0.02:
                self._strip.set_alpha(int(255 * haze))
                surface.blit(self._strip, (0, sy))

    def after_night(self, screen):
        """Lava still glows through the night overlay."""
        if not self._glows_drawn or not self.game.night_active or not self.active:
            return
        k = screen.get_width() / self.cam['w']
        for sx, sy, rad, col in self._glows_drawn:
            self.add_glow(screen, sx * k, sy * k, rad * k * 0.8, mix((0, 0, 0), col, 0.75))

    def _draw_glows(self, surface, now):
        self._glows_drawn = []
        for i, (x, y, size) in enumerate(self._pools):
            at = self.project(x, y)
            if not at or at[2] < 0.15:
                continue
            sx, sy, s = at
            if not (-200 < sx < self.cam['w'] + 200 and -100 < sy < self.cam['h'] + 200):
                continue
            beat = 0.8 + 0.2 * math.sin(now * 2.3 + i * 1.7)
            col = mix((0, 0, 0), (120, 48, 18), beat * (1 - self._fog(s)))
            self.add_glow(surface, sx, sy, (26 + 22 * size) * s, col)
            self._glows_drawn.append((sx, sy, (26 + 22 * size) * s, col))

    def _draw_pops(self, surface, now):
        """Lava bubbles swelling and bursting in the pools nearby."""
        ts = config.TILE_SIZE
        if now > self._next_pop and self._anim:
            self._next_pop = now + random.uniform(0.12, 0.4)
            c = self.cam
            ox, oy = self._origin
            near = [(gx + ox, gy + oy) for gx, gy, _ in random.sample(self._anim, min(40, len(self._anim)))
                    if 0 < c['y'] - (gy + oy) < 22 * ts and abs(gx + ox - c['x']) < 16 * ts]
            if near and len(self._pops) < 14:
                x, y = random.choice(near)
                self._pops.append([x + random.uniform(4, 28), y + random.uniform(4, 28), now,
                                   random.uniform(0.35, 0.7)])
        self._pops = [p for p in self._pops if now - p[2] < 1.1]
        for x, y, t0, big in self._pops:
            t = now - t0
            at = self.project(x, y)
            if t < 0 or not at or at[2] < 0.18:
                continue
            sx, sy, s = at
            s *= big
            if t < 0.4:
                r = 11 * s * (t / 0.4) ** 0.6
                pygame.draw.ellipse(surface, (120, 26, 22), (sx - r - 2, sy - r * 1.1 - 2, r * 2 + 4, r * 1.7 + 4))
                pygame.draw.ellipse(surface, (240, 112, 32), (sx - r, sy - r * 1.1, r * 2, r * 1.7))
                pygame.draw.ellipse(surface, (255, 224, 124), (sx - r * 0.6, sy - r * 0.9, r * 0.7, r * 0.5))
                continue
            k = (t - 0.4) / 0.7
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

    # ── things standing up ───────────────────────────────────────────────

    def _scaled_img(self, key, img, s, fade):
        size = (max(1, int(img.get_width() * s) // 2 * 2), max(1, int(img.get_height() * s) // 2 * 2))
        fog = round(fade * 12) / 12
        ck = (key, size, fog)
        if ck not in self._fogged:
            if len(self._fogged) > 500:
                self._fogged.clear()
            out = img if size == img.get_size() else (
                pygame.transform.smoothscale(img, size) if s < 0.75 else pygame.transform.scale(img, size))
            if fog > 0:
                out = out.copy()
                keep = int(255 * (1 - fog))
                out.fill((keep, keep, keep, 255), special_flags=pygame.BLEND_RGBA_MULT)
                out.fill(tuple(int(v * fog) for v in self._pal()['fog']) + (0,), special_flags=pygame.BLEND_RGBA_ADD)
            self._fogged[ck] = out
        return self._fogged[ck]

    def _draw_standing(self, surface, now):
        g = self.game
        c = self.cam
        ts = config.TILE_SIZE
        x0, y0, x1, y1 = (v * ts for v in AROUND)
        things = [(base, 'piece', (left, img, key)) for base, left, img, key in self._stand]
        things += [(y, 'prop', (name, x)) for name, x, y in self._props]
        if self._volcano:
            things.append((self._volcano[0], 'volcano', None))
        things += [(y, 'steam', (x, k, i)) for i, (x, y, k) in enumerate(self._steam)]
        for npc in g.npcs:
            if x0 <= npc.rect.x < x1 and y0 <= npc.rect.y < y1:
                things.append((npc.rect.bottom, 'npc', npc))
        for (tx, ty), img in g.map_ball_images.items():
            if (tx, ty) in g.items_on_map:
                things.append(((ty + 1) * ts, 'img', (img, tx * ts + ts / 2, ('ball', tx, ty))))
        for (tx, ty), name in g.items_on_map.items():
            if (tx, ty) not in g.map_ball_items and name in g.item_icons:
                things.append(((ty + 1) * ts, 'img', (g.item_icons[name], tx * ts + ts / 2, ('item', name))))
        for ent in g.map_entities:
            things.append((ent['rect'].bottom, 'img', (ent['image'], ent['rect'].centerx, ('ent', ent['name']))))
        things.append((g.player.rect.bottom, 'player', None))
        if g.follower.visible:
            things.append((g.follower.y + ts - 0.5, 'dino', None))
        things.sort(key=lambda t: t[0])
        for y, kind, data in things:
            if kind == 'player':
                px, py = round(c['w'] / 2 + self.offset[0]), round(c['py'] + self.offset[1])
                self._shadow(surface, px, py - 3, 1)
                img = g.player.image
                surface.blit(img, (px - img.get_width() // 2, py - img.get_height()))
            elif kind == 'dino':
                self._draw_follower(surface, g.follower)
            elif kind == 'npc':
                self._draw_card(surface, data)
            elif kind == 'steam':
                self._draw_steam(surface, now, data[0], y, data[1], data[2])
            elif kind == 'volcano':
                self._draw_volcano(surface, now)
            else:
                if kind == 'piece':
                    left, img, key = data
                    a, b = self.project(left, y), self.project(left + img.get_width(), y)
                    if not a or not b or a[2] < 0.12 or a[2] > 3:
                        continue
                    wpx = round(b[0]) - round(a[0])
                    hpx = round(img.get_height() * a[2])
                    if wpx < 1 or hpx < 1:
                        continue
                    r = pygame.Rect(round(a[0]), round(a[1]) - hpx, wpx, hpx)
                    if not r.colliderect((0, 0, c['w'], c['h'])):
                        continue
                    out = self._sized(key, img, (wpx, hpx), a[2])
                    surface.blit(self._in_front(out, r, y), r)
                    continue
                elif kind == 'prop':
                    img, x, key = self._cells[data[0]], data[1], data[0]
                else:
                    img, x, key = data
                at = self.project(x, y)
                if not at:
                    continue
                sx, sy, s = at
                if s < 0.12 or s > 3:
                    continue
                out = self._scaled_img(key, img, s, self._fog(s))
                r = out.get_rect(midbottom=(round(sx), round(sy)))
                if not r.colliderect((0, 0, c['w'], c['h'])):
                    continue
                surface.blit(self._in_front(out, r, y), r)
                if kind == 'prop' and data[0] == 'vent':
                    self.add_glow(surface, sx, sy - out.get_height() * 0.7, 22 * s, (90, 40, 14))

    def _sized(self, key, img, size, s):
        fog = round(self._fog(s) * 12) / 12
        ck = (key, size, fog)
        if ck not in self._fogged:
            if len(self._fogged) > 900:
                self._fogged.clear()
            out = img if size == img.get_size() else (
                pygame.transform.smoothscale(img, size) if s < 0.75 else pygame.transform.scale(img, size))
            if fog > 0:
                out = out.copy()
                keep = int(255 * (1 - fog))
                out.fill((keep, keep, keep, 255), special_flags=pygame.BLEND_RGBA_MULT)
                out.fill(tuple(int(v * fog) for v in self._pal()['fog']) + (0,), special_flags=pygame.BLEND_RGBA_ADD)
            self._fogged[ck] = out
        return self._fogged[ck]

    def _in_front(self, img, rect, base):
        """Something between the camera and the player that would hide them
        is see-through."""
        g = self.game
        if base <= g.player.rect.bottom + 2:
            return img
        c = self.cam
        me = pygame.Rect(0, 0, 70, 90)
        me.midbottom = (round(c['w'] / 2 + self.offset[0]), round(c['py'] + self.offset[1]))
        if not rect.colliderect(me):
            return img
        img = img.copy()
        img.set_alpha(110)
        return img

    def _draw_follower(self, surface, f):
        """As on the volcano, but see-through while it's right behind the
        player (between them and the camera)."""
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
        r = card.get_rect(topleft=(round(sx - size / 2 * s), round(sy - 128 * s)))
        box = card.get_bounding_rect().move(r.topleft)
        surface.blit(self._in_front(card, box, f.y + ts - 0.5), r)

    def _draw_card(self, surface, npc):
        """A person draws themselves as on the flat map, onto a card that is
        then stood up where they are."""
        at = self.project(npc.rect.centerx, npc.rect.bottom)
        if not at:
            return
        sx, sy, s = at
        size = 128
        card = pygame.Surface((size, size), pygame.SRCALPHA)
        npc.draw(card, npc.rect.centerx - size // 2, npc.rect.bottom - 112)
        if abs(s - 1) > 0.02:
            card = pygame.transform.scale(card, (int(size * s), int(size * s)))
        self._shadow(surface, sx, sy - 3, s)
        surface.blit(card, (round(sx - size / 2 * s), round(sy - 112 * s)))

    def _draw_steam(self, surface, now, x, y, strength, seed):
        at = self.project(x, y)
        if not at or at[2] < 0.16:
            return
        sx, sy, s = at
        if not (-120 < sx < self.cam['w'] + 120 and -40 < sy < self.cam['h'] + 200):
            return
        fog = self._fog(s)
        for i in range(6):
            k = (now * (0.22 + 0.05 * strength) + i / 6 + seed * 0.37) % 1
            size = (14 + 46 * k) * s * (0.6 + 0.4 * strength)
            col = mix((236, 226, 222), self._pal()['fog'], fog)
            img = self._puff((i + seed) % 3, col, size)
            img.set_alpha(int(150 * strength * (1 - k) * min(1.0, k * 6)))
            drift = (math.sin(now * 0.7 + seed + i) * 10 + 26 * k * k) * s
            surface.blit(img, img.get_rect(center=(int(sx + drift), int(sy - (8 + 96 * k) * s))))

    def _draw_volcano(self, surface, now):
        base, left, top, img = self._volcano
        c = self.cam
        at = self.project(left, base)
        if not at:
            return
        sx, sy, s = at
        if s > 2.2:
            return
        out = self._scaled_img('volcano', img, s, self._fog(s))
        r = out.get_rect(bottomleft=(round(sx), round(sy)))
        if not r.colliderect((0, 0, c['w'], c['h'])):
            return
        if s > 1.04:                                  # walking past its foot
            out = out.copy()
            out.set_alpha(int(255 * max(0.0, 1 - (s - 1.04) / 0.18)))
        surface.blit(out, r)
        # firelight and smoke from the crater
        ts = config.TILE_SIZE
        kx, ky = (TOWN_CRATER[0] * ts - left) * s + r.left, (TOWN_CRATER[1] * ts - top) * s + r.top
        self.add_glow(surface, kx, ky, (80 + 6 * math.sin(now * 2.1)) * s, (130, 50, 20))
        for i in range(16):
            k = (now * 0.06 + i / 16) % 1
            size = (26 + 150 * k) * s
            img2 = self._puff(i % 3, mix((206, 108, 70), (98, 84, 98), min(1.0, k * 3)), size)
            img2.set_alpha(int(200 * (1 - k) * min(1.0, k * 8)))
            surface.blit(img2, img2.get_rect(center=(int(kx + (math.sin(i * 2.4) * 14 + 110 * k * k) * s),
                                                     int(ky - (4 + 260 * k) * s))))
