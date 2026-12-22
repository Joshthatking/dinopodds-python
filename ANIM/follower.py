"""WALKING DINO: the lead dino walks behind the player.

The dino in the first party slot follows while it's healthy, if it has a walk
sheet in config.DINO_OVERWORLD_DIR. It stays in its pod inside buildings
(config.DINO_FOLLOW_TMX / DINO_NO_FOLLOW_WORLDS). Those in config.DINO_FLOATS fly, hover or
swim: they cast a shadow and keep moving while the player stands still.

How it stays in step: every tile the player leaves is added to a trail. The
dino walks that same trail, and how far it moves each frame comes from the
player's own progress through the current step, so it's always exactly one
tile behind whether the player walks or sprints. Other characters never block
the player's trail at the time, but they can step onto it afterwards; then
the dino waits, jogs to catch up once it's clear, and if it ends up more than
MAX_BEHIND tiles back it's recalled into its pod and thrown out again behind
the player.

States:
    off      no dino that can follow
    tucked   standing in the same spot as the player, not drawn (just after a
             door, a teleport or a load); walks out on the player's next step
    follow   walking the trail
    recall   being pulled back into its pod
    pod      in the pod, waiting for a free tile behind the player
    throw    pod thrown, dino growing out of it

Everything else is a few lines tagged `# FOLLOWER` in game.py.
"""
import math
import os

import pygame

import config

DIRS = {(1, 0): 'right', (-1, 0): 'left', (0, 1): 'down', (0, -1): 'up'}


def load_walk_sheet(name, shiny=False):
    """{direction: [4 frames]} for a dino, or None if it has no sheet. A
    shiny without its own sheet walks with the normal one."""
    path = os.path.join(config.DINO_OVERWORLD_DIR, f'{name}_overworld.png')
    shiny_path = os.path.join(config.DINOS_SHINY, 'OVERWORLD', f'{name}_overworld.png')
    if shiny and os.path.exists(shiny_path):
        path = shiny_path
    if not os.path.exists(path):
        return None
    sheet = pygame.image.load(path).convert_alpha()
    size = sheet.get_width() // 4
    return {d: [sheet.subsurface((col * size, row * size, size, size)).copy() for col in range(4)]
            for row, d in enumerate(('down', 'left', 'right', 'up'))}


class Follower:
    MAX_BEHIND   = 3       # tiles; further back than this and it's recalled
    CATCH_UP     = 1.6     # jog speed after being held up, x the player's speed
    OVERLAP_TIME = 0.25    # seconds an NPC can share its tile before it's recalled
    ZAP_T, RETURN_T = 0.16, 0.22          # recall: shrink into the pod, pod flies back
    THROW_T, GROW_T = 0.28, 0.20          # throw: pod arcs out, dino grows out of it
    POD_SIZE = 14

    def __init__(self, game):
        self.game = game
        self.state = 'off'
        self.t = 0.0             # time in the current state
        self.x = self.y = 0.0    # world pixels, top left of its tile
        self.facing = 'down'
        self.trail = []          # last few tiles the player left, newest last
        self.pending = []        # trail tiles the dino hasn't reached yet
        self._world = None
        self._tile = None        # the tile the player is on, or stepping to
        self._frames = {}
        self._dino = None        # party dict of the dino that's out
        self._frame = 0
        self._frame_t = 0.0
        self._still_t = 1.0
        self._overlap_t = 0.0
        self.hold = False        # a scene can set this to keep it in its pod

    # ── queries ──────────────────────────────────────────────────────────

    def _lead(self):
        """The dino that should be walking, or None."""
        g = self.game
        lead = g.player_dinos[0] if g.player_dinos else None
        if not lead or lead.get('hp', 0) <= 0 or not self._sheet(lead):
            return None
        if self._indoors():
            return None
        if g.abby_follower:      # Abby already walks in the spot behind the player
            return None
        return lead

    def _indoors(self):
        world = self.game.current_world_file or ''
        return (world in config.DINO_NO_FOLLOW_WORLDS
                or world.endswith('.tmx') and world not in config.DINO_FOLLOW_TMX)

    def _sheet(self, dino):
        key = (dino['name'], bool(dino.get('shiny')))
        if key not in self._frames:
            self._frames[key] = load_walk_sheet(*key)
        return self._frames[key]

    def _must_wait(self):
        """Stay in the pod: it can't swim, or a scene needs the space."""
        return bool(self.hold or self.game.surf.active or self.game.surf.hop)

    def _blocked(self, tile):
        g = self.game
        return (tile in g.solid_tile_coords or tile in g.solid_tiles or tile in g.items_on_map
                or self._npc_on(tile))

    def _npc_on(self, tile):
        return any((n.tile_x, n.tile_y) == tile for n in self.game.npcs)

    def _progress(self):
        """0..1 through the player's current step (1 when standing still)."""
        p, ts = self.game.player, config.TILE_SIZE
        if not p.moving:
            return 1.0
        left = abs(p.target_x - p.pos_x) + abs(p.target_y - p.pos_y)
        return max(0.0, min(1.0, 1.0 - left / ts))

    def _spot(self):
        """Where a dino in perfect step would be right now (world pixels)."""
        ts = config.TILE_SIZE
        bx, by = self.trail[-1]
        ax, ay = self.trail[-2] if len(self.trail) > 1 else (bx, by)
        k = self._progress()
        return (ax + (bx - ax) * k) * ts, (ay + (by - ay) * k) * ts

    @property
    def visible(self):
        return self.state in ('follow', 'recall', 'throw')

    def tiles_behind(self):
        """How far behind the player it is along the trail; 1 = in step."""
        return 1 + max(0.0, self._left_to_walk() - (1 - self._progress()) * config.TILE_SIZE) / config.TILE_SIZE

    def _left_to_walk(self):
        if not self.pending:
            return 0.0
        ts = config.TILE_SIZE
        nx, ny = self.pending[0]
        return abs(nx * ts - self.x) + abs(ny * ts - self.y) + ts * (len(self.pending) - 1)

    # ── following the player's steps ─────────────────────────────────────

    def _track_player(self):
        """Keep the trail up to date. Returns 'step' when the player just set
        off from a tile, 'warp' when they moved any other way, else None."""
        g, ts = self.game, config.TILE_SIZE
        p = g.player
        if p.moving:
            tile = (round(p.target_x / ts), round(p.target_y / ts))
        else:
            tile = (round(p.rect.x / ts), round(p.rect.y / ts))
        old, self._tile = self._tile, tile
        if old is None or g.current_world_file != self._world:
            self._world = g.current_world_file
            self.trail, self.pending = [], []
            return 'warp'
        if tile == old:
            return None
        if p.moving and abs(tile[0] - old[0]) + abs(tile[1] - old[1]) == 1:
            self.trail = self.trail[-3:] + [old]
            return 'step'
        if not p.moving and self.trail and tile == self.trail[-1]:
            # A scene froze the player early in a step and set them back on
            # the tile they were leaving: take that step back too.
            self.trail.pop()
            if self.pending and self.pending[-1] == tile:
                self.pending.pop()
                if not self.pending and self.trail:
                    self.x, self.y = self.trail[-1][0] * ts, self.trail[-1][1] * ts
                    return None
        self.trail, self.pending = [], []
        return 'warp'

    def _set_state(self, state):
        self.state, self.t = state, 0.0
        self._overlap_t = 0.0

    def _tuck(self):
        self.pending = []
        self._set_state('tucked')

    def step_aside(self):
        """For scenes that need its tile: gone until the player's next step."""
        self._tuck()

    # ── per frame ────────────────────────────────────────────────────────

    def update(self, dt):
        self.t += dt
        moved = self._track_player()
        lead = self._lead()
        ts = config.TILE_SIZE

        if self._must_wait():
            self.trail = []
            if self.state == 'follow':
                self._set_state('recall')
            elif self.state in ('tucked', 'throw'):
                self._set_state('pod')
        elif moved == 'warp' and self.state != 'off':
            self._tuck()

        if self.state == 'off':
            if lead:
                self._dino = lead
                self._set_state('pod' if self.trail else 'tucked')
            return
        if not lead:
            if self.state == 'follow':
                self._set_state('recall')
            elif self.state != 'recall':
                self._set_state('off')
                return
        elif self.state != 'recall':
            self._dino = lead

        if self.state == 'tucked':
            if moved == 'step':
                self.x, self.y = self.trail[-1][0] * ts, self.trail[-1][1] * ts
                self.facing = self.game.player.facing
                self.pending = []
                self._set_state('follow')
        elif self.state == 'follow':
            if moved == 'step':
                self.pending.append(self.trail[-1])
            self._walk(dt)
            self._check_stuck(dt)
        elif self.state == 'recall':
            if self.t >= self.ZAP_T + self.RETURN_T:
                self._set_state('pod' if lead else 'off')
        elif self.state == 'pod':
            if self.trail and not self._must_wait() and not self._blocked(self.trail[-1]):
                self._set_state('throw')
        elif self.state == 'throw':
            if not self.trail:
                self._tuck()
                return
            self.x, self.y = self._spot()     # keeps pace if the player walks on
            self._face_player()
            if self.t >= self.THROW_T + self.GROW_T:
                self.pending = [self.trail[-1]] if self.game.player.moving and len(self.trail) > 1 else []
                self._set_state('follow')

    def _walk(self, dt):
        ts = config.TILE_SIZE
        # The distance that puts it exactly one tile behind. In step this is
        # precisely what the player moved this frame; the cap only matters
        # when it's been held up and has ground to make up.
        go = self._left_to_walk() - (1 - self._progress()) * ts
        go = min(go, self.CATCH_UP * self.game.player.current_move_speed * dt)
        walked = False
        while go > 0.001 and self.pending:
            nx, ny = self.pending[0]
            dx, dy = nx * ts - self.x, ny * ts - self.y
            dist = abs(dx) + abs(dy)
            if dist >= ts - 0.001 and self._blocked((nx, ny)):
                break                         # someone stepped onto the trail
            if dist > 0:
                self.facing = DIRS[((dx > 0) - (dx < 0), 0 if dx else (dy > 0) - (dy < 0))]
            step = min(go, dist)
            if step > 0:
                self.x += step * ((dx > 0) - (dx < 0))
                self.y += step * ((dy > 0) - (dy < 0)) if not dx else 0
                walked = True
            go -= step
            if dist - step <= 0.001:
                self.x, self.y = float(nx * ts), float(ny * ts)
                self.pending.pop(0)
        if not self.pending or self._left_to_walk() < 0.001:
            self.pending = []

        # Same 4-frame walk cycle as the player. The player pauses for a frame
        # between tiles, so only stop animating after a real stop.
        self._still_t = 0.0 if walked else self._still_t + dt
        floats = config.DINO_FLOATS.get(self._dino['name'])
        if self._still_t > 0.07 and not floats:
            self._frame, self._frame_t = 0, 0.0
        else:
            self._frame_t += dt
            if self._frame_t >= (floats or 0.08):
                self._frame_t = 0.0
                self._frame = (self._frame + 1) % 4

    def _check_stuck(self, dt):
        ts = config.TILE_SIZE
        on = self._npc_on((round(self.x / ts), round(self.y / ts)))
        self._overlap_t = self._overlap_t + dt if on else 0.0
        if self.tiles_behind() > self.MAX_BEHIND + 0.001 or self._overlap_t > self.OVERLAP_TIME:
            self.pending = []
            self._set_state('recall')

    def _face_player(self):
        p = self.game.player
        dx, dy = p.rect.x - self.x, p.rect.y - self.y
        if dx or dy:
            self.facing = (('right' if dx > 0 else 'left') if abs(dx) >= abs(dy)
                           else ('down' if dy > 0 else 'up'))

    # ── drawing ──────────────────────────────────────────────────────────

    def draw(self, surface, cam_x, cam_y, in_front):
        """Called before (in_front=False) and after the player is drawn, so
        whichever of the two is lower on the screen overlaps the other."""
        if not self.visible or not self._dino:
            return
        if in_front != (self.y > self.game.player.rect.y):
            return
        ts, half = config.TILE_SIZE, config.TILE_SIZE // 2
        img = self._image()
        # Sheets can have frames bigger than a tile: centred, standing on the
        # bottom of it. (cx, cy) is the middle of the frame.
        cx, cy = self.x + half - cam_x, self.y + ts - img.get_height() / 2 - cam_y
        px = self.game.player.rect.centerx - cam_x
        py = self.game.player.rect.centery - cam_y
        if self.state == 'follow':
            if self._dino['name'] in config.DINO_FLOATS:
                self._blit_shadow(surface, cx, self.y + ts - 4 - cam_y)
            surface.blit(img, (round(self.x) - (img.get_width() - ts) // 2 - cam_x,
                               round(self.y) - (img.get_height() - ts) - cam_y))
            if self._dino['name'] not in config.DINO_FLOATS:
                self.game.onsen.cover(surface, self.x, self.y, img.get_width())  # ONSEN: wades in too
        elif self.state == 'recall':
            if self.t < self.ZAP_T:
                self._blit_glow(surface, img, cx, cy, 1 - self.t / self.ZAP_T)
            else:
                k = min(1.0, (self.t - self.ZAP_T) / self.RETURN_T)
                self._blit_pod(surface, cx + (px - cx) * k, cy + (py - cy) * k - 18 * math.sin(math.pi * k), k)
        elif self.state == 'throw':
            if self.t < self.THROW_T:
                k = self.t / self.THROW_T
                self._blit_pod(surface, px + (cx - px) * k, py + (cy - py) * k - 22 * math.sin(math.pi * k), k)
            else:
                self._blit_glow(surface, img, cx, cy, min(1.0, (self.t - self.THROW_T) / self.GROW_T))

    def _image(self):
        return self._sheet(self._dino)[self.facing][self._frame if self.state == 'follow' else 0]

    @staticmethod
    def _blit_shadow(surface, x, y):
        shadow = pygame.Surface((22, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 70), shadow.get_rect())
        surface.blit(shadow, shadow.get_rect(center=(round(x), round(y))))

    def _blit_pod(self, surface, x, y, k):
        g = self.game
        icon = g.ball_icons.get(self._dino.get('caught_ball', 'DinoPod'), g.ball_icons['DinoPod'])
        r = icon.get_bounding_rect()
        pod = pygame.transform.scale(icon.subsurface(r), (self.POD_SIZE, self.POD_SIZE))
        pod = pygame.transform.rotate(pod, -540 * k)
        surface.blit(pod, pod.get_rect(center=(round(x), round(y))))

    def _blit_glow(self, surface, img, x, y, size):
        """The dino at `size` (0..1), whiter the smaller it is, in a flash."""
        r = int(6 + 14 * math.sin(math.pi * size))
        flash = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        for i in (3, 2, 1):
            pygame.draw.circle(flash, (255, 255, 255, 60 * (4 - i)), (r, r), r * i // 3)
        surface.blit(flash, (round(x) - r, round(y) - r))
        w, h = int(img.get_width() * size), int(img.get_height() * size)
        if w < 2 or h < 2:
            return
        small = pygame.transform.scale(img, (w, h))
        v = int(255 * (1 - size))
        small.fill((v, v, v, 0), special_flags=pygame.BLEND_RGBA_ADD)
        surface.blit(small, small.get_rect(center=(round(x), round(y))))
