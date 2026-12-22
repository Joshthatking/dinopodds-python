"""The Iridescent Egg goes into the Rouge Volcano, and Drafy comes out.

Drawn over ANIM/volcano_view.py, which supplies the camera (so it looks right
at any zoom) and darkens its sun as `view.dim` rises. Timeline, in seconds:

    0       the player holds the egg up
    TOSS    it spins out over the lava
    SINK    in it goes; light in every colour builds up underneath, the ground
            shakes and the sun goes dark
    BURST   a pillar of light, and Drafy flies up out of it
    SHOW    it hangs in the sky under curtains of light
    LAND    it glides down next to the player as the sun comes back
    END
"""
import colorsys
import math
import random

import pygame

import config
from ANIM.volcano_view import LAVA, ease, lerp, mix

TOSS, SINK, BURST, SHOW, LAND, END = 0.7, 1.9, 4.5, 6.1, 9.4, 11.2
ADD = pygame.BLEND_RGB_ADD
BLACK = (0, 0, 0)


def hue(h, s=0.55):
    return tuple(int(255 * c) for c in colorsys.hsv_to_rgb(h % 1, s, 1.0))


class EggHatch:
    SOUNDS = ((TOSS, 'select'), (SINK, 'lava_pop'), (SINK + 0.5, 'boulder_rumble'), (SINK + 1.0, 'zenith_rise'),
              (BURST, 'zenith_boom'), (BURST + 0.25, 'celes_awaken'), (END - 0.15, 'shard_land'))

    def __init__(self, game, shiny=False):
        self.game = game
        self.t = 0.0
        self._sounds = list(self.SOUNDS)
        self.egg = game.item_icons['Iridescent Egg']
        back, front, frames = game.dino_sprites('Drafy', shiny)
        self.drafy = frames[0] if frames else front
        rng = random.Random(3)
        self.sparks = [(rng.uniform(0, math.tau), rng.uniform(0.3, 1.0), rng.random()) for _ in range(90)]
        # lands beside the player, on the side with more ledge
        self.side = -1 if game.player.rect.centerx > LAVA[0] * config.TILE_SIZE else 1
        self._light = None       # half-size picture of all the lights, added on top
        self._tmp = None

    @property
    def done(self):
        return self.t >= END

    def update(self, dt):
        self.t += dt
        t = self.t
        while self._sounds and t >= self._sounds[0][0]:
            self.game.sfx.play(self._sounds.pop(0)[1])
        view = self.game.volcano
        view.dim = ease((t - SINK - 0.3) / 1.8) * (1 - ease((t - LAND) / (END - LAND)))
        rough = 0
        if SINK + 0.4 < t < BURST:
            rough = int(1 + 4 * (t - SINK) / (BURST - SINK))
        elif BURST <= t < BURST + 0.7:
            rough = int(9 * (1 - (t - BURST) / 0.7))
        view.offset = (random.randint(-rough, rough), random.randint(-rough, rough))

    def finish(self):
        self.game.volcano.dim = 0.0
        self.game.volcano.offset = (0, 0)

    # ── pieces ───────────────────────────────────────────────────────────

    def _shimmer(self, img, strength):
        """`img` with bands of colour sliding across it, brighter than life."""
        w, h = img.get_size()
        bands = pygame.Surface((w, h), pygame.SRCALPHA)
        step = max(2, w // 22)
        for i in range(-h // step, w // step + 1):
            x = i * step
            pygame.draw.polygon(bands, hue(x / w * 0.9 + self.t * 0.45) + (255,),
                                ((x, h), (x + step + 1, h), (x + step + 1 + h // 2, 0), (x + h // 2, 0)))
        k = int(255 * strength)
        bands.fill((k, k, k, 255), special_flags=pygame.BLEND_RGBA_MULT)
        # keep the bands inside the sprite's outline
        mask = pygame.mask.from_surface(img).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
        bands.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        out = img.copy()
        out.blit(bands, (0, 0), special_flags=ADD)
        return out

    def _aurora(self, light, w, h, power):
        """Curtains of light hung across the sky."""
        t = self.t
        for n in range(3):
            for x in range(0, w, 4):
                a = x / w * 5 + n * 1.9
                y = h * (0.14 + 0.11 * n + 0.05 * math.sin(a + t * (0.9 + 0.2 * n)) + 0.02 * math.sin(a * 2.7 - t * 1.6))
                tall = h * (0.19 + 0.06 * math.sin(a * 1.6 + t * 1.1))
                fold = 0.55 + 0.45 * math.sin(a * 3.1 + t * 1.7 + n)
                c = hue(x / w * 0.8 + n * 0.23 + t * 0.07)
                for i in range(6):
                    k = power * fold * (1 - i / 6) ** 1.6 * 0.5
                    light.fill(mix(BLACK, c, k), (x, int(y - tall * (i + 1) / 6), 4, int(tall / 6) + 1),
                               special_flags=ADD)

    def _rays(self, light, x, y, reach, power, n=14):
        t = self.t
        for part in (1.0, 0.62):
            self._tmp.fill(BLACK)
            for i in range(n):
                a = math.tau * i / n + t * 0.3
                spread = 0.07 + 0.04 * math.sin(t * 2 + i)
                c = mix(BLACK, hue(i / n + t * 0.12, 0.7), power * (0.22 + 0.10 * math.sin(t * 3 + i * 2)))
                r = reach * part
                pygame.draw.polygon(self._tmp, c, [
                    (x, y), (x + math.cos(a - spread) * r, y + math.sin(a - spread) * r),
                    (x + math.cos(a + spread) * r, y + math.sin(a + spread) * r)])
            light.blit(self._tmp, (0, 0), special_flags=ADD)

    def _path(self, w, h, start, land):
        """Where Drafy is: (x, y, size)."""
        t, u = self.t, h / 480
        sky = (w * 0.5, h * 0.27)
        if t < SHOW:
            k = ease((t - BURST) / (SHOW - BURST))
            swirl = math.sin(k * math.pi) * 92 * u
            return (lerp(start[0], sky[0], k) + swirl * math.sin(k * 9), lerp(start[1], sky[1], k ** 0.8),
                    lerp(0.15, 1.0, k))
        bob = (8 * u * math.sin((t - SHOW) * 1.3), -7 * u * math.sin((t - SHOW) * 2.2))
        if t < LAND:
            return sky[0] + bob[0], sky[1] + bob[1], 1.0
        k = ease((t - LAND) / (END - LAND))
        return (lerp(sky[0] + bob[0], land[0], k) + math.sin(k * math.pi) * 74 * u,
                lerp(sky[1] + bob[1], land[1], k ** 1.4), lerp(1.0, 0.36, k))

    # ── draw ─────────────────────────────────────────────────────────────

    def draw(self, surface):
        view, t = self.game.volcano, self.t
        w, h = surface.get_size()
        u = h / 480
        px, py = view.cam['w'] / 2, view.cam['py']
        lx, ly = view.lava_point(LAVA[0], LAVA[1] - 1.0)[:2]
        if self._light is None or self._light.get_size() != (w // 2, h // 2):
            self._light = pygame.Surface((w // 2, h // 2))
            self._tmp = pygame.Surface((w // 2, h // 2))

        if view.dim > 0.01:                       # the sun's gone: dark, but the lava still shines
            shade = pygame.Surface((w, h), pygame.SRCALPHA)
            shade.fill((8, 4, 30, int(128 * view.dim)))
            surface.blit(shade, (0, 0))
            view.add_glow(surface, lx, ly, 190 * u, mix(BLACK, (110, 36, 14), view.dim))

        if t < SINK:                              # held up, then thrown
            self._draw_egg(surface, t, px, py, lx, ly, u)
            return

        light = self._light
        light.fill(BLACK)
        hx, hy = lx / 2, ly / 2
        if t < BURST:
            self._draw_sinking(surface, light, lx, ly, u)
        else:
            self._draw_pillar(light, hx, hy, u)
            x, y, size = self._path(w, h, (lx, ly), (px + self.side * 36, py - 24))
            power = ease((t - BURST) / 1.2) * (1 - ease((t - LAND) / (END - LAND - 0.3)))
            self._aurora(light, w // 2, h // 2, power)
            self._rays(light, x / 2, y / 2, 210 * u * max(0.4, size), power)
            view.add_glow(light, x / 2, y / 2, 70 * u * size,
                          mix(BLACK, hue(t * 0.3, 0.3), 0.75 * max(power, 0.35)))
            self._draw_sparks(light, x / 2, y / 2, power, u)
        surface.blit(pygame.transform.scale(light, (w, h)), (0, 0), special_flags=ADD)

        if t >= BURST:
            side = max(8, int(self.drafy.get_width() * size * 1.15 * lerp(1, u, size)))
            img = self._shimmer(self.drafy, 0.26 + 0.12 * math.sin(pygame.time.get_ticks() / 250))
            img = pygame.transform.scale(img, (side, side))
            if t < SHOW:
                img = pygame.transform.rotate(img, 16 * math.sin((t - BURST) * 5) * (1 - (t - BURST) / (SHOW - BURST)))
            surface.blit(img, img.get_rect(center=(int(x), int(y))))
            white = 1 - (t - BURST) / 0.55
            if white > 0:
                flash = pygame.Surface((w, h))
                flash.fill(mix(BLACK, (255, 250, 240), white))
                surface.blit(flash, (0, 0), special_flags=ADD)

    def _draw_egg(self, surface, t, px, py, lx, ly, u):
        x, y, size, turn = px, py - 44 - 3 * math.sin(t * 6), 28, 0
        if t >= TOSS:
            k = (t - TOSS) / (SINK - TOSS)
            x, y = lerp(px, lx, k), lerp(py - 44, ly, k) - math.sin(k * math.pi) * 92 * u
            size, turn = lerp(28, 16, k), -520 * k
        self.game.volcano.add_glow(surface, x, y, 32, mix(BLACK, hue(t * 0.6), 0.45))
        img = pygame.transform.scale(self._shimmer(self.egg, 0.2), (int(size), int(size)))
        img = pygame.transform.rotate(img, turn)
        surface.blit(img, img.get_rect(center=(int(x), int(y))))

    def _draw_sinking(self, surface, light, lx, ly, u):
        """Splash, then colour spreading over the lake and breaking through."""
        t = self.t
        build = ease((t - SINK) / (BURST - SINK))
        hx, hy = lx / 2, ly / 2
        if t < SINK + 0.6:
            k = (t - SINK) / 0.6
            for i in range(12):
                a = -math.pi * (i + 0.5) / 12
                q = max(1, int(5 * u * (1 - k)))
                surface.fill(hue(i / 12, 0.35) if i % 2 else (255, 170, 60),
                             (int(lx + math.cos(a) * 60 * k * u),
                              int(ly + (math.sin(a) * 84 * k + 90 * k * k) * u), q * 2, q * 2))
        for i in range(6):
            k = ((t - SINK) * 0.8 + i / 6) % 1
            if t - SINK > i * 0.2:
                r = k * 130 * u
                pygame.draw.ellipse(light, mix(BLACK, hue(i / 6 + t * 0.2), build * (1 - k) * 0.9),
                                    (hx - r, hy - r * 0.38, r * 2, r * 0.76), 2)
        for i in range(9):
            k = build * (0.5 + 0.5 * math.sin(t * 7 + i * 2.1))
            a = -math.pi * (i + 0.5) / 9
            pygame.draw.line(light, mix(BLACK, hue(i / 9 + t * 0.3), 0.75 * build), (hx, hy),
                             (hx + math.cos(a) * 150 * u * k, hy + math.sin(a) * 190 * u * k), max(1, int(3 * u)))
        self.game.volcano.add_glow(light, hx, hy, (14 + 62 * build) * u,
                                   mix(BLACK, hue(t * 0.5, 0.35), 0.35 + 0.65 * build))

    def _draw_pillar(self, light, hx, hy, u):
        t = self.t - BURST
        k = 1 - ease(t / 1.5)
        if k > 0:
            for i in range(7):
                ww = (58 - i * 7) * u * k
                light.fill(mix(BLACK, hue(i / 7 + self.t * 0.6, 0.45), 0.34),
                           (int(hx - ww / 2), 0, max(1, int(ww)), max(1, int(hy))), special_flags=ADD)
            self.game.volcano.add_glow(light, hx, hy, 84 * u, mix(BLACK, (255, 240, 220), k))
        for i in range(3):
            q = (t - i * 0.16) / 1.1
            if 0 < q < 1:
                r = q * 250 * u
                pygame.draw.ellipse(light, mix(BLACK, hue(i / 3 + q), 1 - q), (hx - r, hy - r * 0.4, r * 2, r * 0.8), 3)

    def _draw_sparks(self, light, x, y, power, u):
        """Glitter raining off it."""
        t = self.t
        for i, (a, r, seed) in enumerate(self.sparks):
            if t - BURST < seed * 1.2:
                continue
            k = ((t - BURST) * (0.35 + 0.3 * seed) + seed) % 1
            sx = x + math.cos(a + t * 0.5) * 120 * r * u * (0.25 + k)
            sy = y + math.sin(a + t * 0.5) * 60 * r * u + 95 * u * k * k
            c = mix(BLACK, hue(seed * 3 + t * 0.2, 0.45), (1 - k) * max(power, 0.3) * (0.6 + 0.4 * math.sin(t * 9 + i)))
            q = 2 if i % 4 else 3
            light.fill(c, (int(sx), int(sy), q, q), special_flags=ADD)
