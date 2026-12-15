"""Rouge Cave: a giant boulder crashes down and blocks the path.

Drawn in world pixels on the map surface, so it zooms and shakes with the
map. Game owns the timing hooks: `impact` turns True on the frame the boulder
lands (screen shake + thud), `done` once the dust has settled.
"""
import math
import random

import pygame

BOULDER_PATH = 'assets/WORLD/rouge_boulder.png'

RUMBLE = 0.9          # shadow grows, pebbles rain from the ceiling
FALL = 0.45
SETTLE = 2.1          # smoke clears
FALL_HEIGHT = 460
ROCK_COLORS = ((69, 44, 39), (89, 59, 53), (111, 70, 63), (143, 81, 71))
SMOKE_COLORS = ((118, 104, 100), (144, 128, 122), (172, 157, 149), (98, 85, 82))

_boulder = None
_puffs = {}


def boulder_image():
    global _boulder
    if _boulder is None:
        _boulder = pygame.image.load(BOULDER_PATH).convert_alpha()
    return _boulder


def boulder_pos(area):
    """Top left of the sprite so its base fills `area` (world-pixel Rect)."""
    img = boulder_image()
    return area.centerx - img.get_width() // 2, area.bottom + 4 - img.get_height()


def draw_boulder(surface, camera_x, camera_y, area, lift=0):
    x, y = boulder_pos(area)
    surface.blit(boulder_image(), (x - camera_x, y - camera_y - lift))


def _puff(radius, color, alpha):
    """A chunky smoke ball: lit on top, see-through, cached by size and fade."""
    key = (radius, color, alpha)
    img = _puffs.get(key)
    if img is None:
        small = max(3, radius // 2)          # drawn half size -> 2px "pixels"
        s = pygame.Surface((small * 2 + 1, small * 2 + 1), pygame.SRCALPHA)
        pygame.draw.circle(s, color + (alpha,), (small, small), small)
        light = tuple(min(255, c + 22) for c in color)
        pygame.draw.circle(s, light + (alpha,), (int(small * 0.85), int(small * 0.75)), int(small * 0.62))
        img = pygame.transform.scale(s, (s.get_width() * 2, s.get_height() * 2))
        if len(_puffs) > 600:
            _puffs.clear()
        _puffs[key] = img
    return img


class BoulderCrash:
    def __init__(self, area):
        self.area = area                     # pygame.Rect in world pixels
        self.t = 0.0
        self.impact = False
        self.done = False
        self.smoke = []
        self.chips = []
        self.rng = random.Random(7)
        r = self.rng
        # grit falling ahead of the boulder: (x, start time, fall height, size)
        self.grit = [(r.uniform(area.left - 50, area.right + 50), r.uniform(0.0, RUMBLE),
                      r.randint(area.top + 10, area.bottom), r.choice((2, 2, 3, 4)))
                     for _ in range(34)]

    def update(self, dt):
        self.t += dt
        if not self.impact and self.t >= RUMBLE + FALL:
            self.impact = True
            self._burst()
        for p in self.smoke:
            p['age'] += dt
            drag = math.exp(-2.6 * dt)
            p['vx'] *= drag
            p['vy'] = p['vy'] * drag - 14 * dt
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
        for c in self.chips:
            c['vy'] += 620 * dt
            c['x'] += c['vx'] * dt
            c['y'] += c['vy'] * dt
            if c['y'] > c['floor'] and c['vy'] > 0:     # one small bounce, then rest
                c['y'] = c['floor']
                c['vy'] = -c['vy'] * 0.3 if c['vy'] > 90 else 0
                c['vx'] *= 0.45
        self.done = self.t >= RUMBLE + FALL + SETTLE

    def _burst(self):
        r, a = self.rng, self.area
        for i in range(58):
            # a ring of smoke rolling out from the base, plus a taller cloud
            ring = i < 38
            ang = r.uniform(0, math.tau)
            speed = r.uniform(90, 330) if ring else r.uniform(20, 110)
            self.smoke.append({
                'x': a.centerx + math.cos(ang) * a.width * 0.45,
                'y': (a.bottom - 18 + math.sin(ang) * 16) if ring else r.uniform(a.top, a.bottom),
                'vx': math.cos(ang) * speed,
                'vy': math.sin(ang) * speed * 0.42 - (10 if ring else 45),
                'age': -r.uniform(0, 0.12), 'life': r.uniform(0.9, 1.9),
                'r': r.randint(14, 30), 'color': r.choice(SMOKE_COLORS)})
        for _ in range(30):
            self.chips.append({
                'x': r.uniform(a.left, a.right), 'y': a.bottom - r.uniform(4, 30),
                'vx': r.uniform(-210, 210), 'vy': r.uniform(-330, -120),
                'floor': a.bottom + r.uniform(-60, 14), 'size': r.choice((3, 4, 4, 6)),
                'color': r.choice(ROCK_COLORS)})

    def draw_under(self, surface, cam_x, cam_y):
        """The shadow and the boulder itself (behind the player)."""
        a = self.area
        if not self.impact:
            k = min(1.0, self.t / (RUMBLE + FALL))
            w, h = int(a.width * (0.35 + 0.75 * k)), int(a.height * (0.2 + 0.4 * k))
            shade = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.ellipse(shade, (12, 6, 8, int(40 + 120 * k)), shade.get_rect())
            surface.blit(shade, (a.centerx - w // 2 - cam_x, a.bottom - 34 - h // 2 - cam_y))
        if self.t >= RUMBLE:
            f = min(1.0, (self.t - RUMBLE) / FALL)
            draw_boulder(surface, cam_x, cam_y, a, lift=int(FALL_HEIGHT * (1 - f * f)))

    def draw_over(self, surface, cam_x, cam_y):
        """Grit, rock chips and smoke (in front of everything)."""
        for x, start, floor, size in self.grit:
            y = floor - 420 + 900 * max(0.0, self.t - start) ** 2
            if self.t >= start and y < floor:
                pygame.draw.rect(surface, ROCK_COLORS[size % 4], (x - cam_x, y - cam_y, size, size))
        after = self.t - RUMBLE - FALL
        for c in self.chips:
            if after < SETTLE - 0.5 or int(after * 16) % 2:      # blink out at the end
                pygame.draw.rect(surface, c['color'],
                                 (c['x'] - cam_x, c['y'] - cam_y, c['size'], c['size']))
        for p in self.smoke:
            if not 0 <= p['age'] < p['life']:
                continue
            k = p['age'] / p['life']
            radius = int(p['r'] * (0.55 + 0.95 * math.sqrt(k))) // 2 * 2
            img = _puff(radius, p['color'], int(200 * (1 - k) ** 1.2) // 12 * 12)
            surface.blit(img, (p['x'] - img.get_width() // 2 - cam_x,
                               p['y'] - img.get_height() // 2 - cam_y))
