"""ONSEN: hot springs the player can wade into.

Any walkable tile with the Tiled properties `interact: true` and
`type: onsen` (see assets/TILESET/rouge_japan.tsx) is hot water: whoever walks
in sinks to the waist, and steam drifts up off it. Standing still in it for
SOAK_TIME heals the whole party, like a DinoCenter. Nothing to register per map.

Everything else is a few lines tagged `# ONSEN` in game.py.
"""
import math

import pygame

import config

DEPTH = 13              # px of the sprite under water
PUFFS = 3               # per tile of water
SOAK_TIME = 1.5         # seconds standing still before it heals
SPARKLE_MS = 1600       # how long the healing sparkles rise
RISE = 46               # px a puff climbs before it's gone


def _puff(r):
    """A soft, chunky white puff."""
    s = pygame.Surface((r, r), pygame.SRCALPHA)
    c = (r - 1) / 2
    for y in range(r):
        for x in range(r):
            d = math.hypot(x - c, y - c) / (r / 2)
            if d < 1:
                s.set_at((x, y), (255, 255, 255, int(215 * (1 - d) ** 0.7)))
    return pygame.transform.scale(s, (r * 2, r * 2))


class Onsen:
    def __init__(self, game):
        self.game = game
        self._types = None       # the tile_types dict the water was read from
        self.water = set()
        self._bg = None
        self._puffs = None
        self._soak = 0.0
        self._healed_at = None   # ticks when it last healed

    def _refresh(self):
        types = self.game.tile_types
        if types is not self._types:
            self._types = types
            self.water = {t for t, kind in types.items() if kind == 'onsen'}

    def update(self, dt):
        """Heal the party once the player has soaked for a moment."""
        g, ts = self.game, config.TILE_SIZE
        self._refresh()
        p = g.player
        if (p.moving or (p.rect.x // ts, p.rect.y // ts) not in self.water
                or g.state != 'world' or g.message_box.visible or g.cutscene or g.fading
                or g.entrance_fade_state is not None or g.yes_no_prompt):
            self._soak = 0.0
            return
        hurt = [d for d in g.player_dinos if d['hp'] < d['max_hp']]
        if not hurt:
            self._soak = 0.0
            return
        self._soak += dt
        if self._soak < SOAK_TIME:
            return
        self._soak = 0.0
        for dino in hurt:
            dino['hp'] = dino['max_hp']
        self._healed_at = pygame.time.get_ticks()
        g.message_box.queue_messages(
            ["The hot spring soaks your worries away... Your dinos are fully healed!"], wait_for_input=True)

    def _draw_sparkles(self, surface):
        if self._healed_at is None:
            return
        t = (pygame.time.get_ticks() - self._healed_at) / SPARKLE_MS
        if t >= 1:
            self._healed_at = None
            return
        g = self.game
        cx = g.player.rect.centerx - g.camera_x
        foot = g.player.rect.bottom - g.camera_y
        for i in range(14):
            k = t * 1.6 - (i % 7) * 0.09
            if not 0 < k < 1:
                continue
            x = round(cx + ((i * 37) % 53 - 26) + 3 * math.sin(k * 7 + i))
            y = round(foot - 8 - 44 * k)
            r = 4 if 0.2 < k < 0.7 else 2
            colour = (255, 244, 170) if i % 2 else (190, 255, 200)
            pygame.draw.rect(surface, colour, (x - r, y - 1, r * 2, 2))
            pygame.draw.rect(surface, colour, (x - 1, y - r, 2, r * 2))

    def _depth(self, x, y):
        """How deep someone with their tile at world px (x, y) stands."""
        ts = config.TILE_SIZE
        tx, ty = int(x // ts), int(y // ts)
        wet = 0
        for cx in (tx, tx + 1):
            for cy in (ty, ty + 1):
                if (cx, cy) in self.water:
                    wet += (max(0, ts - abs(cx * ts - x)) * max(0, ts - abs(cy * ts - y)))
        return round(DEPTH * wet / (ts * ts))

    def before(self, surface):
        """Call with the map drawn but nobody on it yet."""
        self._refresh()
        self._bg = surface.copy() if self.water and self._near(surface) else None

    def _near(self, surface):
        """Is any of the water on screen (with room for its steam)?"""
        ts = config.TILE_SIZE
        g = self.game
        view = pygame.Rect(g.camera_x - ts, g.camera_y - ts,
                           surface.get_width() + 2 * ts, surface.get_height() + 2 * ts + RISE)
        return any(view.collidepoint(tx * ts, ty * ts) for tx, ty in self.water)

    def cover(self, surface, x, y, width=32):
        """Call right after drawing someone: puts the water back over their
        legs. (x, y) is the top left of their tile in world px."""
        if not self._bg:
            return
        depth = self._depth(x, y)
        if depth <= 0:
            return
        ts = config.TILE_SIZE
        g = self.game
        left = round(x) + (ts - width) // 2 - g.camera_x
        top = round(y) + ts - depth - g.camera_y
        area = pygame.Rect(left, top, width, depth).clip(surface.get_rect())
        if not area.w or not area.h:
            return
        legs = self._bg.subsurface(area).copy()
        legs.set_alpha(205)              # the legs still show through a little
        surface.blit(legs, area)
        # ripple round the waist
        wide = 22 + 2 * round(1.5 * math.sin(pygame.time.get_ticks() / 260))
        ring = pygame.Surface((wide, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(ring, (236, 255, 250, 190), ring.get_rect(), 2)
        ring.fill((0, 0, 0, 0), (4, 0, wide - 8, 2))     # open at the back, behind the body
        surface.blit(ring, ring.get_rect(center=(round(x) + ts // 2 - g.camera_x, top + 1)))

    def draw_steam(self, surface):
        if not self._bg:
            return
        if self._puffs is None:
            self._puffs = [_puff(r) for r in (11, 15, 19)]
        ts = config.TILE_SIZE
        now = pygame.time.get_ticks() / 1000.0
        for tx, ty in self.water:
            for i in range(PUFFS):
                seed = (tx * 73 + ty * 151 + i * 97) % 101 / 101
                k = (now / (2.8 + seed * 1.4) + seed * 7 + i / PUFFS) % 1
                x = tx * ts + ts * ((seed * 5 + i * 0.5) % 1) + 7 * math.sin(now * 0.9 + seed * 20)
                y = ty * ts + ts * 0.6 - RISE * k
                img = self._puffs[(tx + ty + i) % 3]
                img.set_alpha(int(225 * math.sin(math.pi * k)))
                surface.blit(img, img.get_rect(center=(round(x) - self.game.camera_x,
                                                       round(y) - self.game.camera_y)))
        self._draw_sparkles(surface)
        self._bg = None
