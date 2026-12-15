"""Rebindable keys (i menu -> Options -> Key Bindings).

The game code checks the *default* keys everywhere (pygame.K_w, K_j, K_SPACE...).
Rather than touching every one of those checks, this module translates the
player's chosen physical keys into those defaults at the source:

  * translate_event(event) — used in Game.events() on every KEYDOWN/KEYUP.
    A bound key is rewritten to its action's default key; a default key that
    is no longer bound to anything is rewritten to K_UNKNOWN so it does
    nothing (e.g. move Interact to E and J stops interacting). The physical
    key is kept on the event as `raw_key`.
  * pressed() — drop-in for pygame.key.get_pressed() with the same mapping,
    for held keys (walking, holding Run).

Bindings are saved in settings.json next to the audio settings (see sfx.py).
"""
import pygame

# (action id, label, default key) — order is the order shown on screen
ACTIONS = [
    ('up',       'Up',                 pygame.K_w),
    ('down',     'Down',               pygame.K_s),
    ('left',     'Left',               pygame.K_a),
    ('right',    'Right',              pygame.K_d),
    ('interact', 'Interact / Confirm', pygame.K_j),
    ('run',      'Run / Back',         pygame.K_SPACE),
    ('menu',     'Menu',               pygame.K_i),
]
DEFAULTS = {a: k for a, _, k in ACTIONS}
LABELS = {a: label for a, label, _ in ACTIONS}
_DEFAULT_KEYS = set(DEFAULTS.values())

# Keys with a fixed job of their own that can't be taken by an action
RESERVED = {
    pygame.K_ESCAPE, pygame.K_F11, pygame.K_BACKSPACE,
    pygame.K_EQUALS, pygame.K_PLUS, pygame.K_MINUS,   # zoom
    pygame.K_KP_PLUS, pygame.K_KP_MINUS,
    pygame.K_o, pygame.K_l,                           # send to box, move list
}

_bindings = dict(DEFAULTS)    # action -> physical key
_phys_to_default = {}         # physical key -> the default key it stands in for


def _rebuild():
    _phys_to_default.clear()
    for action, phys in _bindings.items():
        _phys_to_default[phys] = DEFAULTS[action]


def load(saved):
    """Apply a {action: key} dict from settings.json, ignoring anything bad."""
    _bindings.clear()
    _bindings.update(DEFAULTS)
    if isinstance(saved, dict):
        used = set()
        for action in DEFAULTS:
            try:
                k = int(saved.get(action, DEFAULTS[action]))
            except (TypeError, ValueError):
                continue
            if k in RESERVED or k in used:
                continue
            _bindings[action] = k
            used.add(k)
        # a clash left over from a hand-edited file falls back to defaults
        if len(set(_bindings.values())) != len(_bindings):
            _bindings.clear()
            _bindings.update(DEFAULTS)
    _rebuild()


def as_dict():
    return dict(_bindings)


def key_for(action):
    return _bindings[action]


# Long key names shortened so on-screen hints still fit
_SHORT_NAMES = {
    'LEFT SHIFT': 'LSHIFT', 'RIGHT SHIFT': 'RSHIFT', 'LEFT CTRL': 'LCTRL', 'RIGHT CTRL': 'RCTRL',
    'LEFT ALT': 'LALT', 'RIGHT ALT': 'RALT', 'LEFT META': 'LMETA', 'RIGHT META': 'RMETA',
    'RETURN': 'ENTER', 'CAPS LOCK': 'CAPS', 'PAGE UP': 'PGUP', 'PAGE DOWN': 'PGDN',
    'PRINT SCREEN': 'PRTSC', 'SCROLL LOCK': 'SCRLK',
}


def name_of(key):
    """Display name of a physical key, e.g. 'J', 'SPACE', 'LSHIFT'."""
    name = pygame.key.name(key).upper()
    return _SHORT_NAMES.get(name, name) or '?'


def key_name(action):
    """Display name of the key bound to `action`."""
    return name_of(_bindings[action])


def action_for(key):
    """The action a physical key is bound to, or None."""
    return next((a for a, k in _bindings.items() if k == key), None)


def bind(action, key):
    """Bind `key` to `action`. If another action already had it, the two
    swap keys. Returns False for a reserved key."""
    if key in RESERVED:
        return False
    other = action_for(key)
    if other and other != action:
        _bindings[other] = _bindings[action]
    _bindings[action] = key
    _rebuild()
    return True


def reset():
    _bindings.clear()
    _bindings.update(DEFAULTS)
    _rebuild()


def is_default():
    return _bindings == DEFAULTS


def _map_key(phys):
    if phys in _phys_to_default:
        return _phys_to_default[phys]
    if phys in _DEFAULT_KEYS:
        return pygame.K_UNKNOWN   # a default key nothing is bound to any more
    return phys


def translate_event(event):
    """Return `event` with its key remapped (a new Event when it changes).
    Ctrl combos (sandbox debug keys, the title unlock chord) pass through."""
    if event.type not in (pygame.KEYDOWN, pygame.KEYUP):
        return event
    if getattr(event, 'mod', 0) & pygame.KMOD_CTRL:
        return event
    new_key = _map_key(event.key)
    data = dict(event.dict)
    data['raw_key'] = event.key
    data['key'] = new_key
    return pygame.event.Event(event.type, data)


class _Pressed:
    """Indexes like pygame.key.get_pressed(), but by default key."""
    def __init__(self, raw):
        self._raw = raw

    def __getitem__(self, key):
        if key in _DEFAULT_KEYS:
            action = next(a for a, k in DEFAULTS.items() if k == key)
            return self._raw[_bindings[action]]
        if key in _phys_to_default:
            return False          # this physical key now belongs to an action
        return self._raw[key]

    def __len__(self):
        return len(self._raw)


def pressed():
    return _Pressed(pygame.key.get_pressed())


_rebuild()
