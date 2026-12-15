import pygame
import config
import random
from data import ENCOUNTER_ZONES, ALL_TILE_ENCOUNTER_WORLDS


class Player(pygame.sprite.Sprite):
    def __init__(self, spawn_point='home'):
        super().__init__()
        self.animations = {
            'down':  [pygame.image.load(f'assets/Jet/Jet_Front{i}.png').convert_alpha() for i in range(1, 5)],
            'up':    [pygame.image.load(f'assets/Jet/Jet_Back{i}.png').convert_alpha() for i in range(1, 5)],
            'right': [pygame.image.load(f'assets/Jet/Jet_Side{i}.png').convert_alpha() for i in range(1, 5)],
            'left':  [pygame.image.load(f'assets/Jet/Jet_SideL{i}.png').convert_alpha() for i in range(1, 5)],
        }
        self.direction = 'down'
        self.facing = 'down'
        self.image = self.animations['down'][0]
        self.rect = self.image.get_rect()

        px, py = config.SPAWN_POINTS.get(spawn_point, (0, 0))
        self.rect.topleft = (px, py)

        self.tile_size = config.TILE_SIZE
        self.moving = False
        self.target_x = self.rect.x
        self.target_y = self.rect.y
        self.move_speed = 128
        self.sprint_speed = int(self.move_speed * 1.5)
        self.current_move_speed = self.move_speed

        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        self.anim_index = 0
        self.anim_timer = 0
        self.turn_timer = 0.0
        self.turn_delay = 0.08
        self.forced_move = False
        self._was_frozen = False

    def freeze_in_place(self):
        """Stop any in-progress slide and snap cleanly onto the nearest
        tile. Used by every scripted cutscene/trigger that seizes control
        of the player. Many of those triggers fire the instant the player
        crosses into a tile (via rect.x // TILE_SIZE), which can happen
        mid-slide, before that step has actually finished — freezing at
        the exact current pixel position in that case leaves the player
        visually off-tile for the whole cutscene, and every
        facing-plus-one-tile check afterward (pickup_item, interact_with_npc,
        entrance/exit tiles) computes the wrong tile relative to where the
        sprite is actually drawn."""
        ts = self.tile_size
        self.rect.x = round(self.rect.x / ts) * ts
        self.rect.y = round(self.rect.y / ts) * ts
        self.target_x = self.rect.x
        self.target_y = self.rect.y
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.moving = False

    def _snap_to_tile(self):
        """Instantly finish the current slide onto its destination tile.
        Something outside the player's own movement (a cutscene, dialogue,
        a guard/NPC seizing control, a forced walk) is about to freeze
        input for possibly a long time — if that happens mid-step, the
        player is otherwise left stuck at a fractional pixel position for
        as long as the freeze lasts. Every facing-plus-one-tile check
        (pickup_item, interact_with_npc, entrance/exit tiles) then computes
        the wrong tile from that point on, until the player happens to
        complete another full tile-step normally. Snapping here keeps the
        player always tile-aligned the moment control is taken away."""
        if not self.moving:
            return
        self.rect.x = round(self.target_x)
        self.rect.y = round(self.target_y)
        self.pos_x  = self.target_x
        self.pos_y  = self.target_y
        self.moving = False
        self.anim_index = 0
        self.image = self.animations[self.direction][0]

    def update(self, keys, game, dt):
        frozen = (
            getattr(game, 'cutscene', None) is not None
            or any(getattr(n, 'npc_type', '') == 'guard' and n.state in ('approaching', 'returning')
                   for n in getattr(game, 'npcs', []))
            or game.state_stack[-1] != 'world'
            or (game.message_box and game.message_box.visible)
            or getattr(game, 'heal_anim', None)
            or getattr(game, 'yes_no_prompt', None)
            or any(npc.state in ('spotted', 'walking') for npc in getattr(game, 'npcs', []))
            or getattr(game, 'forced_walk_npc', None)
            or (getattr(game, 'surf', None) and game.surf.hop)  # SURF (testing)
        )
        if frozen:
            # Only snap on the frame something *newly* freezes control, not
            # every frame it stays frozen — a cutscene (a guided walk like
            # Abby's or Skyy's escort, in particular) can keep game.cutscene
            # set for many seconds while it deliberately slides the player
            # itself, frame by frame, via its own code. Snapping every one
            # of those frames would instantly finish each step the moment
            # it starts, before it can visibly slide at all — the player
            # would look like it's teleporting tile-to-tile instead of
            # walking. Snapping only on the transition still fixes the
            # original problem (control seized away mid-step from normal
            # WASD movement) without fighting a cutscene's own animation.
            if not self._was_frozen:
                self._snap_to_tile()
            self._was_frozen = True
            return
        self._was_frozen = False

        if self.moving:
            step = self.current_move_speed * dt
            if self.pos_x < self.target_x:
                self.pos_x = min(self.pos_x + step, self.target_x)
            elif self.pos_x > self.target_x:
                self.pos_x = max(self.pos_x - step, self.target_x)
            if self.pos_y < self.target_y:
                self.pos_y = min(self.pos_y + step, self.target_y)
            elif self.pos_y > self.target_y:
                self.pos_y = max(self.pos_y - step, self.target_y)

            self.rect.x = round(self.pos_x)
            self.rect.y = round(self.pos_y)

            self.anim_timer += dt
            if self.anim_timer >= 0.08:
                self.anim_timer = 0
                self.anim_index = (self.anim_index + 1) % 4
            self.image = self.animations[self.direction][self.anim_index]

            if self.rect.x == self.target_x and self.rect.y == self.target_y:
                self.moving = False
                self.anim_index = 0
                self.image = self.animations[self.direction][0]
                if self.forced_move:
                    self.forced_move = False
                    self.turn_timer = 0.3
                self.check_for_encounter(game)
                self.check_for_entrance(game)
                self.check_for_zone_banner(game)
                if (getattr(game, 'pending_pp_exit_reveal', False)
                        and game.state_stack[-1] == 'world' and not game.cutscene):
                    game.pending_pp_exit_reveal = False
                    game._start_pp_exit_reveal_cutscene()
            return

        if self.turn_timer > 0:
            self.turn_timer = max(0.0, self.turn_timer - dt)
            return

        new_x, new_y = self.rect.x, self.rect.y
        input_detected = False
        facing_changed = False

        if keys[pygame.K_a]:
            if self.direction != 'left':
                self.facing = self.direction = 'left'
                facing_changed = True
            else:
                new_x -= self.tile_size
                input_detected = True
        elif keys[pygame.K_d]:
            if self.direction != 'right':
                self.facing = self.direction = 'right'
                facing_changed = True
            else:
                new_x += self.tile_size
                input_detected = True
        elif keys[pygame.K_w]:
            if self.direction != 'up':
                self.facing = self.direction = 'up'
                facing_changed = True
            else:
                new_y -= self.tile_size
                input_detected = True
        elif keys[pygame.K_s]:
            if self.direction != 'down':
                self.facing = self.direction = 'down'
                facing_changed = True
            else:
                new_y += self.tile_size
                input_detected = True

        if facing_changed:
            self.turn_timer = self.turn_delay
            self.anim_index = 0
            self.image = self.animations[self.direction][0]
            return

        if not input_detected:
            return

        tile_x = (new_x + self.rect.width // 2) // self.tile_size
        tile_y = (new_y + self.rect.height // 2) // self.tile_size
        blocked = (tile_x, tile_y) in game.solid_tiles or \
                  (tile_x, tile_y) in game.solid_tile_coords or \
                  any((tile_x, tile_y) == pos for pos in game.items_on_map)

        if (not blocked and
                not game.story_flags.get('encounters_unlocked') and
                (tile_x, tile_y) in game.encounter_tile_coords):
            blocked = True

        surf = getattr(game, 'surf', None)  # SURF (testing)
        if surf and surf.active:  # SURF (testing)
            verdict = surf.movement_verdict((tile_x, tile_y))  # SURF (testing)
            if verdict == 'dismount':  # SURF (testing)
                surf.start_hop((tile_x, tile_y), mount=False)  # SURF (testing)
                return  # SURF (testing)
            blocked = verdict == 'blocked'  # SURF (testing)

        min_tx, min_ty, max_tx, max_ty = game.world_bounds
        if (min_tx <= tile_x < max_tx and
                min_ty <= tile_y < max_ty and
                not blocked):
            self.target_x = new_x
            self.target_y = new_y
            self.current_move_speed = self.sprint_speed if keys[pygame.K_SPACE] else self.move_speed
            self.moving = True
            self.anim_index = 1
            self.anim_timer = 0
            self.image = self.animations[self.direction][1]
            # same "is this grass" test the grass-sway animation uses (environment_fx)
            if ((tile_x, tile_y) in game.encounter_tile_coords
                    and game.tile_types.get((tile_x, tile_y)) == 'grass'):
                game.sfx.play('grass')
        else:
            self.moving = False
            self.anim_index = 0
            self.image = self.animations[self.direction][0]
            game.sfx.play('bump', cooldown=0.35)   # repeats steadily while walking into a wall


    def check_for_encounter(self, game):
        if game.state_stack[-1] != 'world':
            return
        if not game.story_flags.get('encounters_unlocked'):
            return
        tile_x = self.rect.x // config.TILE_SIZE
        tile_y = self.rect.y // config.TILE_SIZE
        on_enc = (tile_x, tile_y) in game.encounter_tile_coords
        if game.current_world_file in ALL_TILE_ENCOUNTER_WORLDS:
            # whole-cave encounters (e.g. Rouge Cave): every tile but the doorways
            on_enc = ((tile_x, tile_y) not in game.entrance_tile_coords
                      and (tile_x, tile_y) not in game.exit_tile_coords)

        # Only count as an encounter tile if a zone with actual dinos is configured.
        # This prevents rogue encounter=True properties on non-grass tiles from
        # triggering the Anemamace fallback.
        zone = None
        if on_enc:
            zone = game.get_player_zone(tile_x, tile_y)
            if zone not in ENCOUNTER_ZONES:
                on_enc = False

        if getattr(game, 'repel_steps', 0) > 0:
            game.repel_steps -= 1
            if game.repel_steps == 0:
                game.message_box.queue_messages(["Repel wore off!"], wait_for_input=True)
                return
            if on_enc:
                lead = game.player_dinos[game.active_dino_index] if game.player_dinos else None
                lead_level = lead['level'] if lead else 1
                zone_data = ENCOUNTER_ZONES.get(zone, {})
                if zone_data.get('level_range', (99, 99))[1] < lead_level:
                    return  # all dinos here are lower level, repel blocks them
            else:
                return

        if on_enc:
            rate = ENCOUNTER_ZONES.get(zone, {}).get('encounter_rate', 0.10)
            if random.random() < rate:
                game.trigger_encounter()

    def check_for_entrance(self, game):
        if game.state_stack[-1] != 'world':
            return
        tile_x = self.rect.x // config.TILE_SIZE
        tile_y = self.rect.y // config.TILE_SIZE
        # print(f"[DEBUG] player tile=({tile_x},{tile_y})  entrances={list(game.entrance_tile_coords.keys())}  exits={list(game.exit_tile_coords)}")
        if (tile_x, tile_y) in game.entrance_tile_coords:
            game.trigger_entrance(game.entrance_tile_coords[(tile_x, tile_y)], tile_x, tile_y)
        elif (tile_x, tile_y) in game.exit_tile_coords:
            game.trigger_exit()

    def check_for_zone_banner(self, game):
        if game.state_stack[-1] != 'world':
            return
        tile_x = self.rect.x // config.TILE_SIZE
        tile_y = self.rect.y // config.TILE_SIZE
        game.check_zone_banner(tile_x, tile_y, self.direction)
