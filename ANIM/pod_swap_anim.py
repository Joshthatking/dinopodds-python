"""Battle pod animation for a dino swap: one is recalled, the next sent out.

Phases of each swap:
    call    an empty pod arcs in from its trainer's side
    absorb  it opens, the dino turns to white light and shrinks into it
    back    the pod flies back to the trainer
    send    the next dino's pod is thrown and it grows out of it (the same
            throw as the battle intro, see send_out_anim.py)

The first three are skipped when there's nothing left to recall: in double
battles a fainted dino has already vanished from the field.

Usage (see Game._start_pod_swap in game.py):
    anim = PodSwap([swap, ...], on_send=f, on_finish=g)   # played in order
    anim.update(dt)            # calls on_send(slot) as each new pod is thrown,
                               # on_finish() once at the end
    anim.text                  # line for the battle text box
    anim.hides(slot)           # True while the scene shouldn't draw that dino
    anim.outgoing(slot)        # dino the HP card should still show, or None
    anim.draw(screen)          # after the battle UI is drawn

A swap is a dict: slot, old (dino), old_sprite / new_sprite (image, rect; None
for old_sprite = no recall), old_pod / new_pod (icons), recall_text, send_text.
"""
from ANIM.send_out_anim import SendOutAnimation, SEND_START, TOTAL_T
from moves import lerp, ease_in, ease_out, hump

CALL_T   = 0.28
ABSORB_T = 0.36
BACK_T   = 0.28
SEND_T   = TOTAL_T - SEND_START


class PodSwap:
    def __init__(self, swaps, on_send=None, on_finish=None):
        self.swaps = swaps
        self.on_send = on_send
        self.on_finish = on_finish
        self.idx = -1
        self.done = False
        self._next_swap()

    def _next_swap(self):
        self.idx += 1
        if self.idx >= len(self.swaps):
            self.done = True
            if self.on_finish:
                cb, self.on_finish = self.on_finish, None
                cb()
            return
        self._enter('call' if self.swaps[self.idx]['old_sprite'] else 'send')

    def _enter(self, phase):
        s = self.swaps[self.idx]
        self.phase, self.t = phase, 0.0
        if phase in ('call', 'send'):
            which = 'old' if phase == 'call' else 'new'
            img, rect = s[which + '_sprite']
            self._fx = SendOutAnimation(s[which + '_pod'], img, rect, start_pos=s['start_pos'])
        if phase == 'send' and self.on_send:
            self.on_send(s['slot'])

    def update(self, dt):
        if self.done:
            return
        self.t += dt
        length = {'call': CALL_T, 'absorb': ABSORB_T, 'back': BACK_T, 'send': SEND_T}[self.phase]
        if self.t < length:
            return
        if self.phase == 'send':
            self._next_swap()
        else:
            self._enter({'call': 'absorb', 'absorb': 'back', 'back': 'send'}[self.phase])

    # ── queries for the battle scene ──────────────────────────────────────

    @property
    def text(self):
        s = self.swaps[min(self.idx, len(self.swaps) - 1)]
        return s['send_text'] if self.phase == 'send' else s['recall_text']

    def _find(self, slot):
        return next((i for i in range(max(0, self.idx), len(self.swaps))
                     if self.swaps[i]['slot'] == slot), None)

    def hides(self, slot):
        return not self.done and self._find(slot) is not None

    def outgoing(self, slot):
        i = None if self.done else self._find(slot)
        if i is None or (i == self.idx and self.phase == 'send'):
            return None
        return self.swaps[i]['old']

    # ── drawing ───────────────────────────────────────────────────────────

    def draw(self, screen):
        if self.done:
            return
        fx = self._fx
        if self.phase == 'send':
            fx.draw(screen, SEND_START + self.t)
        elif self.phase == 'call':
            p = min(1.0, self.t / CALL_T)
            fx._blit_dino(screen, 1.0, 0.0)
            fx._blit_pod(screen, lerp(fx.sx, fx.ox, p),
                         lerp(fx.sy, fx.oy, ease_out(p)) - 70 * hump(p), angle=-540 * p)
        elif self.phase == 'absorb':
            p = min(1.0, self.t / ABSORB_T)
            fx._flash(screen, fx.ox, fx.oy, 0.4 + 0.5 * hump(p), 30 + 50 * (1 - p))
            fx._blit_dino(screen, 1 - ease_in(p), min(1.0, p * 3))
            fx._blit_pod(screen, fx.ox, fx.oy)
        else:
            p = min(1.0, self.t / BACK_T)
            fx._blit_pod(screen, lerp(fx.ox, fx.sx, p),
                         lerp(fx.oy, fx.sy, ease_in(p)) - 50 * hump(p), angle=540 * p)
