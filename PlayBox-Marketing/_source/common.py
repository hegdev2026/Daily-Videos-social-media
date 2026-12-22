import math
import random

from lib import *


class Lay:
    def __init__(self, W, H, kind):
        self.W, self.H, self.kind = W, H, kind
        self.port = H >= W * .9
        self.u = min(W, H) / 1000.0
        self.big = self.u * (98 if self.port else 76)
        self.small = self.u * (40 if self.port else 31)
        self._dev = {}
        # where the title block sits when the device is on screen
        self.tx = W / 2 if self.port else W * .27
        self.ty = H * .13 if self.port else H * .42
        self.dx = W / 2 if self.port else W * .68
        self.dy = H * .57 if self.port else H * .5

    def device(self, frac=None):
        frac = frac or ((.56 if self.kind == 'phone' else .50) if self.port else .80)
        h = int(self.H * frac)
        key = (self.kind, h)
        if key not in self._dev:
            self._dev[key] = Device(self.kind, h)
        return self._dev[key]

    def caption(self, f, s, sub, a, color=WHITE, subcolor=MIST, scale=1.0):
        """Title block next to / above the device."""
        lines = s.count('\n') + 1
        size = self.big * (.8 if self.port else 1.0) * scale
        f.text(s, self.tx, self.ty, size, color, a, dy=(1 - a) * 22, spacing=.1)
        if sub:
            f.text(sub, self.tx, self.ty + lines * size * .56 + self.small * 1.1, self.small * (.8 if self.port else 1), subcolor, a, 'Medium', dy=(1 - a) * 22)


def end_card(f, t, L, dark=True, accent=CORAL, cta=True, name='PlayBox', tag='30 games. One box.', foot='Offline  ·  No sign-up  ·  Play with friends nearby'):
    W, H = L.W, L.H
    a = out_cubic(t / 0.8)
    size = min(W, H) * (.2 if L.port else .24)
    cy = H * (.40 if L.port else .38)
    f.glow(W / 2, cy, int(size * 1.7), accent, .4 * a)
    f.over(icon(size), W / 2, cy - (1 - a) * 30 - 14 * math.sin(t * 2.5) * a, a, scale=lerp(.8, 1, out_back(t / .9)), rot=math.sin(t * 2) * 4)
    fg = WHITE if dark else INK
    sub = MIST if dark else MUTED
    m = min(W, H)
    f.text(name, W / 2, cy + size * .86, m * (.11 if L.port else .095), fg, a, 'Boogaloo', dy=(1 - a) * 24)
    f.text(tag, W / 2, cy + size * .86 + m * .09, m * (.046 if L.port else .04), sub, clamp(a * 1.2 - .2), 'Medium', dy=(1 - a) * 24)
    if cta:
        pa = clamp((t - .9) / .5)
        pw, ph = m * (.62 if L.port else .5), m * .1
        py = H * (.80 if L.port else .83)
        f.rrect(W / 2, py + ph * .06, pw, ph, ph / 2, (150, 20, 70), pa * .8, scale=lerp(.9, 1, out_back((t - .9) / .6)))
        f.rrect(W / 2, py, pw, ph, ph / 2, accent, pa, scale=lerp(.9, 1, out_back((t - .9) / .6)))
        f.text('Free on Android', W / 2, py, m * .044, WHITE, pa, 'Rubik')
    f.text(foot, W / 2, H * (.92 if L.port else .94), m * .028, sub, clamp((t - 1.2) / .6) * .9, 'Medium')


def stars(n, W, H, seed=3):
    r = random.Random(seed)
    return [(r.uniform(0, W), r.uniform(0, H * .8), r.uniform(.6, 2.6), r.uniform(0, 6.28), r.uniform(.6, 2.2)) for _ in range(n)]


def vignette(W, H, strength=.55):
    m = radial_mask(max(W, H) * 1.6).convert('L')
    m = m.resize((W, H), Image.BILINEAR)
    inv = m.point(lambda v: int((255 - v) * strength))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    lay.putalpha(inv)
    return lay
