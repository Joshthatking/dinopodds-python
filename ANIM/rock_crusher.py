"""Rouge Cave: Drafyton's Crusher destroys the fallen boulder.

A glowing crack races along the ground from Drafyton to the boulder, two
jagged stone slabs erupt either side of it and slam shut twice: the first hit
cracks the boulder, the second one shatters it. The pieces are cut out of the
real boulder sprite, along the same lines the cracks followed.

Drawn in world pixels on the map surface like boulder_crash.py. `hits` counts
the slams (1 = cracked, 2 = shattered: the path is open); `done` once the dust
has settled.
"""
import math
import random

import pygame

from ANIM.boulder_crash import ROCK_COLORS, SMOKE_COLORS, _puff, boulder_image, boulder_pos

FISSURE = 0.75        # the crack runs along the ground
RISE = 0.45           # slabs push up
WIND = 0.28           # pull back
SLAM = 0.10
HOLD = 0.42           # pressed against the cracked boulder
WIND2 = 0.38
SETTLE = 2.3
T_RISE = FISSURE
T_WIND = T_RISE + RISE
T_HIT1 = T_WIND + WIND + SLAM
T_WIND2 = T_HIT1 + HOLD
T_HIT2 = T_WIND2 + WIND2 + SLAM
TOTAL = T_HIT2 + SETTLE

CELL = 2              # size of a "pixel" when cutting up the boulder
PIECES = 24
SLAB_W, SLAB_H = 46, 150
GLOW = (255, 150, 60)
HOT = (255, 226, 150)
DARK = (30, 14, 14)


def _ease_out(p):
    return 1 - (1 - p) ** 3


def _slab_image():
    """The left slab: teeth on its right edge. Drawn half size for chunky pixels."""
    w, h = SLAB_W // 2, SLAB_H // 2
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    outline = [(3, h), (1, int(h * 0.55)), (4, int(h * 0.2)), (9, 2), (13, 0), (w - 7, 8)]
    for k in range(1, 8):
        outline.append((w - 1 if k % 2 else w - 7, int(8 + (h - 8) * k / 8)))
    outline.append((w - 5, h))
    pygame.draw.polygon(s, ROCK_COLORS[1], outline)
    pygame.draw.polygon(s, ROCK_COLORS[3], [(4, int(h * 0.2)), (9, 2), (13, 0), (12, int(h * 0.5)),
                                            (7, h), (3, h), (1, int(h * 0.55))])
    pygame.draw.polygon(s, ROCK_COLORS[2], [(13, 0), (w - 7, 8), (w - 9, int(h * 0.6)), (12, int(h * 0.5))])
    for y0, y1 in ((0.3, 0.42), (0.62, 0.7), (0.8, 0.95)):
        pygame.draw.line(s, ROCK_COLORS[0], (6, int(h * y0)), (w - 9, int(h * y1)))
    pygame.draw.polygon(s, DARK, outline, 1)
    return pygame.transform.scale(s, (SLAB_W, SLAB_H))


class RockCrusher:
    def __init__(self, area, source, puffs=()):
        """`area`: the boulder's tiles (world-pixel Rect). `source`: where the
        ground crack starts. `puffs`: centres of small rocks that go with it."""
        self.area = area
        self.t = 0.0
        self.hits = 0
        self.done = False
        self.rng = random.Random(11)
        self.puffs = puffs
        self.smoke, self.chips, self.pieces = [], [], []
        left = _slab_image()
        self._slabs = (left, pygame.transform.flip(left, True, False))
        self._cut_up()
        r = self.rng
        # ground crack: jagged, from Drafyton's feet to under the boulder
        x0, y0 = source
        x1, y1 = area.centerx, area.bottom - 14
        self._fissure = [(x0 + (x1 - x0) * k / 11,
                          y0 + (y1 - y0) * k / 11 + (r.randint(-9, 9) if 0 < k < 11 else 0))
                         for k in range(12)]

    def _cut_up(self):
        """Split the boulder sprite into pieces, and the lines between them
        into two crack overlays (after the first slam / about to burst)."""
        img = boulder_image()
        w, h = img.get_size()
        r = self.rng
        seeds = []
        while len(seeds) < PIECES:            # spread out, so no slivers
            seeds.append(max(
                ((r.uniform(4, w - 4), r.uniform(10, h - 4)) for _ in range(8)),
                key=lambda p: min([math.hypot(p[0] - q[0], p[1] - q[1]) for q in seeds] or [0])))
        cols, rows = w // CELL, h // CELL
        owner = [[-1] * cols for _ in range(rows)]
        cells = [[] for _ in seeds]
        for cy in range(rows):
            y = cy * CELL
            for cx in range(cols):
                x = cx * CELL
                if img.get_at((x, y))[3] < 128:
                    continue
                i = min(range(PIECES), key=lambda n: (seeds[n][0] - x) ** 2 + (seeds[n][1] - y) ** 2)
                owner[cy][cx] = i
                cells[i].append((x, y))
        self._crack1 = pygame.Surface((w, h), pygame.SRCALPHA)
        self._crack2 = pygame.Surface((w, h), pygame.SRCALPHA)
        for cy in range(rows - 1):
            for cx in range(cols - 1):
                o = owner[cy][cx]
                if o < 0 or not any(n not in (o, -1) for n in (owner[cy][cx + 1], owner[cy + 1][cx])):
                    continue
                x, y = cx * CELL, cy * CELL
                # the slabs bite in from both sides, so cracks start there
                from_side = min(x, w - x) / (w / 2)
                if from_side < 0.62:
                    self._crack1.fill(DARK, (x, y, CELL, CELL))
                self._crack2.fill(GLOW if from_side < 0.8 else HOT, (x, y, CELL, CELL))
        bx, by = boulder_pos(self.area)
        for own in cells:
            if not own:
                continue
            x0, y0 = min(c[0] for c in own), min(c[1] for c in own)
            x1, y1 = max(c[0] for c in own) + CELL, max(c[1] for c in own) + CELL
            piece = pygame.Surface((x1 - x0, y1 - y0), pygame.SRCALPHA)
            for x, y in own:
                piece.blit(img, (x - x0, y - y0), (x, y, CELL, CELL))
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            away = (cx - w / 2) / (w / 2)
            self.pieces.append({
                'img': piece, 'x': bx + cx, 'y': by + cy,
                'vx': away * r.uniform(110, 230) + r.uniform(-40, 40),
                'vy': -r.uniform(120, 250) - (h - cy) * 1.3,
                'ang': 0.0, 'spin': r.uniform(-420, 420),
                'floor': self.area.bottom - r.uniform(-6, 52), 'gone': r.uniform(1.0, 1.6)})

    # ── per frame ─────────────────────────────────────────────────────────

    def update(self, dt):
        self.t += dt
        if self.hits == 0 and self.t >= T_HIT1:
            self.hits = 1
            for side in (self.area.left, self.area.right):
                self._dust(side, 9, 90)
            self._chip(16)
        if self.hits == 1 and self.t >= T_HIT2:
            self.hits = 2
            self._dust(self.area.centerx, 46, 290)
            self._chip(44)
            for x, y in self.puffs:
                self._dust(x, 7, 60, y)
        if self.t < T_WIND and self.rng.random() < dt * 26:
            # grit shaken loose: along the crack first, then by the slabs
            if self.t >= T_RISE:
                self._dust(self.rng.choice((self.area.left - 30, self.area.right + 30)), 1, 45)
            else:
                x, y = self._fissure[min(11, int(12 * self.t / FISSURE))]
                self._dust(x, 1, 45, y)
        for p in self.smoke:
            p['age'] += dt
            drag = math.exp(-2.6 * dt)
            p['vx'] *= drag
            p['vy'] = p['vy'] * drag - 14 * dt
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
        for c in self.chips + (self.pieces if self.hits == 2 else []):
            c['vy'] += 640 * dt
            c['x'] += c['vx'] * dt
            c['y'] += c['vy'] * dt
            if 'spin' in c:
                c['ang'] += c['spin'] * dt
            if c['y'] > c['floor'] and c['vy'] > 0:     # one small bounce, then rest
                c['y'] = c['floor']
                c['vy'] = -c['vy'] * 0.32 if c['vy'] > 90 else 0
                c['vx'] *= 0.45
                if 'spin' in c:
                    c['spin'] *= 0.35 if c['vy'] else 0
        self.done = self.t >= TOTAL

    def _dust(self, x, count, speed, y=None):
        r, a = self.rng, self.area
        big = count > 20
        for _ in range(count):
            ang, v = r.uniform(0, math.tau), r.uniform(0.25, 1.0) * speed
            self.smoke.append({
                'x': x + r.uniform(-12, 12),
                'y': a.bottom - r.uniform(8, 60 if big else 20) if y is None else y,
                'vx': math.cos(ang) * v, 'vy': math.sin(ang) * v * 0.5 - 22,
                'age': -r.uniform(0, 0.08), 'life': r.uniform(0.7, 1.6),
                'r': r.randint(12, 27) if big else r.randint(8, 15), 'color': r.choice(SMOKE_COLORS)})

    def _chip(self, count):
        r, a = self.rng, self.area
        for _ in range(count):
            self.chips.append({
                'x': r.uniform(a.left, a.right), 'y': r.uniform(a.top, a.bottom),
                'vx': r.uniform(-260, 260), 'vy': r.uniform(-340, -60),
                'floor': a.bottom + r.uniform(-60, 14), 'size': r.choice((3, 4, 4, 6)),
                'color': r.choice(ROCK_COLORS), 'born': self.t})

    # ── drawing ───────────────────────────────────────────────────────────

    def _gap(self):
        """Distance between each slab and the side of the boulder."""
        t = self.t
        if t < T_WIND:
            return 10
        if t < T_HIT1 - SLAM:
            return 10 + 14 * _ease_out((t - T_WIND) / WIND)
        if t < T_HIT1:
            return 24 - 34 * ((t - T_HIT1 + SLAM) / SLAM) ** 2
        if t < T_WIND2:
            return -10
        if t < T_HIT2 - SLAM:
            return -10 + 40 * _ease_out((t - T_WIND2) / WIND2)
        if t < T_HIT2:
            return 30 - 74 * ((t - T_HIT2 + SLAM) / SLAM) ** 2
        return -44                                  # nothing left in between

    def draw_under(self, surface, cam_x, cam_y):
        """Ground crack, boulder and slabs (behind the characters)."""
        a, t = self.area, self.t
        fade = 1.0 if t < T_HIT2 else max(0.0, 1 - (t - T_HIT2))
        if fade > 0:
            n = max(2, min(12, 1 + int(12 * t / FISSURE)))
            pts = [(x - cam_x, y - cam_y) for x, y in self._fissure[:n]]
            pygame.draw.lines(surface, DARK, False, pts, 7 if fade > 0.5 else 3)
            if fade > 0.35:
                pygame.draw.lines(surface, GLOW, False, pts, 3)
                pygame.draw.lines(surface, HOT, False, pts, 1)
        if self.hits < 2:
            x, y = boulder_pos(a)
            if self.hits:
                x += int(3 * math.sin(t * 80) * max(0.25, 1 - (t - T_HIT1) / 0.3))
            surface.blit(boulder_image(), (x - cam_x, y - cam_y))
            if self.hits:
                surface.blit(self._crack1, (x - cam_x, y - cam_y))
                if t >= T_WIND2:                    # about to burst: light leaks out
                    self._crack2.set_alpha(int(255 * min(1.0, (t - T_WIND2) / WIND2)))
                    surface.blit(self._crack2, (x - cam_x, y - cam_y))
        if t < T_RISE:
            return
        up = _ease_out(min(1.0, (t - T_RISE) / RISE))
        if t > T_HIT2 + 0.25:                       # sink back into the ground
            up = max(0.0, 1 - ((t - T_HIT2 - 0.25) / 0.45) ** 2)
        h = int(SLAB_H * up)
        if h < 2:
            return
        gap, jitter = self._gap(), (int(math.sin(t * 90) * 1.5) if up < 1 else 0)
        top = a.bottom + 4 - h - cam_y
        surface.blit(self._slabs[0], (a.left - gap - SLAB_W + jitter - cam_x, top), (0, 0, SLAB_W, h))
        surface.blit(self._slabs[1], (a.right + gap + jitter - cam_x, top), (0, 0, SLAB_W, h))

    def draw_over(self, surface, cam_x, cam_y):
        """Boulder pieces, chips, dust and the flash (in front of everything)."""
        a, after = self.area, self.t - T_HIT2
        if after >= 0:
            if after < 0.45:                        # shockwave along the ground
                k = _ease_out(after / 0.45)
                ring = pygame.Rect(0, 0, int(60 + 330 * k), int(24 + 120 * k))
                ring.center = (a.centerx - cam_x, a.bottom - 20 - cam_y)
                pygame.draw.ellipse(surface, HOT if k < 0.6 else GLOW, ring, max(1, int(7 * (1 - k))))
            for p in self.pieces:
                if after > p['gone'] + 0.5 or (after > p['gone'] and int(after * 16) % 2):
                    continue
                img = pygame.transform.rotate(p['img'], p['ang'])
                surface.blit(img, img.get_rect(center=(int(p['x'] - cam_x), int(p['y'] - cam_y))))
        for c in self.chips:
            age = self.t - c['born']
            if age < 0.9 or (age < 1.4 and int(age * 16) % 2):
                pygame.draw.rect(surface, c['color'],
                                 (c['x'] - cam_x, c['y'] - cam_y, c['size'], c['size']))
        for p in self.smoke:
            if not 0 <= p['age'] < p['life']:
                continue
            k = p['age'] / p['life']
            radius = int(p['r'] * (0.55 + 0.95 * math.sqrt(k))) // 2 * 2
            img = _puff(radius, p['color'], int(190 * (1 - k) ** 1.2) // 12 * 12)
            surface.blit(img, (p['x'] - img.get_width() // 2 - cam_x,
                               p['y'] - img.get_height() // 2 - cam_y))
        for hit, strength in ((T_HIT1, 70), (T_HIT2, 215)):
            k = (self.t - hit) / 0.22
            if 0 <= k < 1:
                flash = pygame.Surface(surface.get_size())
                flash.fill((255, 240, 214))
                flash.set_alpha(int(strength * (1 - k)))
                surface.blit(flash, (0, 0))
