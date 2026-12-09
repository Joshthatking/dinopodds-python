"""Game-time clock that runs faster when 2x speed is on (i menu -> Options).

Game.run() advances it every frame by the real frame time multiplied by the
current speed. Gameplay timers that used pygame.time.get_ticks() (battle
transition, encounter intro) read ticks() instead, so they speed up together
with everything driven by dt. Purely cosmetic UI pulses, music fades and SFX
cooldowns keep using real time.
"""

_ms = 0.0


def advance(ms):
    global _ms
    _ms += ms


def ticks():
    """Milliseconds of game time, like pygame.time.get_ticks()."""
    return int(_ms)
