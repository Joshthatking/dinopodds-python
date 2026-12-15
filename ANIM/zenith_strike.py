"""Dragon Zenith unleashed in the overworld (Xander Cave event).

Wraps the battle move's own animation (moves.anim_dragon_zenith) and stretches
it into a scene: the cave's light dims and bends, aurora colours wash over the
ground, the dragon rises from Drafyton and plunges onto the target, and the
blast whites everything out before the light settles.

Drawn in screen space over the world:
    fx = ZenithStrike(target_xy, source_xy)
    fx.update(dt); fx.draw(screen)
    fx.impact  -> True once the blast lands (remove the targets then)
    fx.done
"""
import math
import pygame
import config
from moves import MoveAnimation, DZ_NIGHT, DZ_WHITE, _dz_iri


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class ZenithStrike:
    GATHER = 1.0               # the cave dims and starts to warp
    STRIKE = 4.2               # the move itself (2.6s in battle)
    SETTLE = 1.4               # aurora light fading away
    IMPACT = GATHER + STRIKE * 0.805
    DURATION = GATHER + STRIKE + SETTLE
    CELLS = (32, 24)           # resolution of the aurora light on the ground

    def __init__(self, target, source, scale=0.9):
        self.t = 0.0
        self.move = MoveAnimation('Dragon Zenith', target, source, scale)
        self.move.duration = self.STRIKE
        size = (config.WIDTH, config.HEIGHT)
        self._snap = pygame.Surface(size)
        self._cover = pygame.Surface(size)
        self._light = pygame.Surface(self.CELLS)

    @property
    def impact(self):
        return self.t >= self.IMPACT

    @property
    def done(self):
        return self.t >= self.DURATION

    def update(self, dt):
        self.t += dt

    def draw(self, screen):
        t = self.t
        since = t - self.IMPACT                        # < 0 until the blast lands
        fade = 1 - _smooth((t - (self.DURATION - self.SETTLE)) / self.SETTLE)
        build = _smooth(t / (self.GATHER + self.STRIKE * 0.5))

        # 1. The air itself bends, hardest right as the blast lands
        amp = 5 * build if since < 0 else 5 * fade + 20 * max(0.0, 1 - since / 1.1) ** 2
        self._ripple(screen, amp)

        # 2. Darkness while the power gathers (the move brings its own after that)
        strike = t - self.GATHER
        dim = _smooth(t / self.GATHER) * (1 - max(0.0, min(1.0, strike / (self.STRIKE * 0.12))))
        if dim > 0.01:
            self._cover.fill(DZ_NIGHT)
            self._cover.set_alpha(int(185 * dim))
            screen.blit(self._cover, (0, 0))

        # 3. The move
        if 0 <= strike < self.STRIKE:
            self.move.timer = strike
            self.move.draw(screen)

        # 4. Aurora light washing over the whole cave
        burst = 1.6 * max(0.0, 1 - since / 1.2) if since >= 0 else 0.0
        self._aurora_light(screen, (0.45 * build + burst) * fade)

        # 5. The blast whites everything out, then clears
        if since >= -0.12:
            k = 1 + since / 0.12 if since < 0 else 1 - _smooth((since - 0.15) / 0.9)
            if k > 0.01:
                self._cover.fill(DZ_WHITE)
                self._cover.set_alpha(int(255 * min(1.0, k)))
                screen.blit(self._cover, (0, 0))

    def _ripple(self, screen, amp):
        if amp < 0.6:
            return
        W, H = screen.get_size()
        self._snap.blit(screen, (0, 0))
        for y in range(0, H, 4):
            dx = int(math.sin(y * 0.045 + self.t * 7) * amp + math.sin(y * 0.013 - self.t * 4) * amp * 0.6)
            if dx:
                screen.blit(self._snap, (dx, y), (0, y, W, 4))

    def _aurora_light(self, screen, k):
        if k <= 0.02:
            return
        cw, ch = self.CELLS
        for x in range(cw):
            for y in range(ch):
                band = 0.5 + 0.5 * math.sin(x * 0.42 + math.sin(y * 0.3 + self.t * 1.7) * 1.6 + self.t * 2.6)
                c = _dz_iri(x / cw * 0.9 + y / ch * 0.35 + self.t * 0.35)
                v = min(1.0, k * (0.18 + 0.55 * band * band))
                self._light.set_at((x, y), (int(c[0] * v), int(c[1] * v), int(c[2] * v)))
        screen.blit(pygame.transform.smoothscale(self._light, screen.get_size()), (0, 0),
                    special_flags=pygame.BLEND_RGB_ADD)
