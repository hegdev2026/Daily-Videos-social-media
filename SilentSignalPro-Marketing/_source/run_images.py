import pathlib
import sys

import scenes_a as A
import scenes_b as B
from common import *

OUT = pathlib.Path.home() / 'Desktop/SilentSignalPro-Marketing/images'
SIZES = {'square-1080x1080': (1080, 1080), 'portrait-4x5-1080x1350': (1080, 1350), 'story-9x16-1080x1920': (1080, 1920),
         'landscape-16x9-1920x1080': (1920, 1080)}


def d_scale(L):
    W, H = L.W, L.H
    bg = gradient_angle(W, H, [(0, NAVY), (.55, NAVY_HIGH), (1, TEAL)], 20)
    rows = [('Whisper', 30), ('Library', 40), ('Home', 50), ('Conversation', 60), ('Busy street', 80), ('Concert', 100), ('Jet take-off', 120)]

    def draw(t=0):
        f = Frame(bg)
        f.rings(W * .85, H * .1, min(W, H) * .4, MINT, .3, 0)
        if L.port:
            f.text('Know your\ndecibels.', W / 2, H * .13, L.big * 1.0, WHITE, spacing=.1)
            x0, x1, y0, y1 = W * .08, W * .92, H * .27, H * .86
        else:
            f.text('Know your\ndecibels.', W * .22, H * .36, L.big * 1.2, WHITE, spacing=.1)
            f.text('See where your world sits\non the scale.', W * .22, H * .62, L.small, MIST, 1, 'Medium')
            x0, x1, y0, y1 = W * .47, W * .94, H * .1, H * .9
        n = len(rows)
        rh = (y1 - y0) / n
        lab = (x1 - x0) * .36
        for i, (nm, db) in enumerate(rows):
            y = y0 + rh * (i + .5)
            col = level_color(db * .85)
            f.text(nm, x0, y, rh * .30, WHITE, 1, 'SemiBold', anchor='l')
            bw = (x1 - x0 - lab - rh * 1.3) * db / 120
            f.rrect(x0 + lab + bw / 2, y, bw, rh * .52, rh * .26, col)
            f.text(f'{db} dB', x0 + lab + bw + rh * .15, y, rh * .28, WHITE, 1, 'Bold', anchor='l')
        f.text('SilentSignal Pro', W / 2 if L.port else W * .22, H * .94 if L.port else H * .88, L.small * .8, MIST, .9, 'Medium', spacing=.25)
        return f.rgb()
    return draw


def d_trio(L):
    W, H = L.W, L.H
    dev = L.device(.46 if L.port else .66)
    bg = gradient(W, H, [(0, (10, 18, 40)), (.6, (18, 60, 82)), (1, (10, 90, 86))])
    floor = H * (.50 if L.port else .53) + dev.h / 2 + dev.h * .02
    cy = H * (.50 if L.port else .53)
    sp = W * (.30 if L.port else .21)

    def draw(t=0):
        f = Frame(bg)
        f.glow(W / 2, cy, int(min(W, H) * .8), (40, 190, 160), .3)
        f.rings(W / 2, cy, min(W, H) * .4, MINT, .25, 3)
        for o, nm, yaw, sc in ((-1, 'home', 34, .86), (1, 'history', -34, .86), (0, 'meter', 0, 1.0)):
            put_device(f, dev, dev.face(nm), W / 2 + o * sp, cy, yaw=yaw, pitch=4, scale=sc, floor=floor, refl=True)
        f.text('Measure. Compare. Share.', W / 2, H * (.12 if L.port else .11), L.big * (.66 if L.port else .62), WHITE)
        f.text('The private noise meter for Android', W / 2, H * (.12 if L.port else .11) + L.big * .6, L.small * .85, MIST, 1, 'Medium')
        f.text('SilentSignal Pro', W / 2, H * .92, L.small, WHITE, .9, 'SemiBold', spacing=.25)
        return f.rgb()
    return draw


def d_cta(L):
    W, H = L.W, L.H
    bg = gradient_angle(W, H, [(0, NAVY), (.6, (14, 70, 100)), (1, TEAL)], 60)
    m = min(W, H)

    def draw(t=0):
        f = Frame(bg)
        f.rings(W / 2, H * .42, m * .45, MINT, .55, 1.3)
        f.glow(W / 2, H * .38, int(m * .7), EMERALD, .45)
        size = m * (.30 if L.port else .34)
        f.over(icon(size), W / 2 if L.port else W * .3, H * .30 if L.port else H * .5)
        cx = W / 2 if L.port else W * .68
        if L.port:
            f.text('SilentSignal Pro', cx, H * .50, m * .09, WHITE)
            f.text('See the noise around you.', cx, H * .50 + m * .09, m * .045, MIST, 1, 'Medium')
            y = H * .64
        else:
            f.text('SilentSignal Pro', cx, H * .3, m * .085, WHITE)
            f.text('See the noise around you.', cx, H * .3 + m * .09, m * .042, MIST, 1, 'Medium')
            y = H * .52
        for i, s in enumerate(['No account', 'Works offline', 'Private']):
            f.rrect(cx + (i - 1) * m * .30, y, m * .27, m * .075, m * .037, (255, 255, 255), .12, outline=MINT, ow=2)
            f.text(s, cx + (i - 1) * m * .30, y, m * .03, WHITE, 1, 'SemiBold')
        by = y + m * .17
        f.rrect(cx, by, m * .62, m * .105, m * .052, EMERALD)
        f.text('Free on Android', cx, by, m * .043, WHITE, 1, 'Bold')
        return f.rgb()
    return draw


# design: (slug, factory, t) ; scene factories return (dur, draw)
STILLS = [
    ('01_hero-3d-phone', A.v_hero, 9.0), ('02_neon-synthwave', A.v_neon, 4.9), ('03_isometric-city', A.v_iso, 8.2),
    ('04_3d-coverflow', A.v_flow, 7.2), ('05_calm-vs-loud', B.v_glitch, 8.8), ('06_light-speed-tunnel', B.v_tunnel, 9.6),
    ('07_privacy-padlock', B.v_lock, 4.9), ('08_night-sleep', B.v_sleep, 7.6), ('09_3d-map-quiet-spot', B.v_map, 6.9),
]
CUSTOM = [('10_decibel-scale', d_scale), ('11_trio-3d-fan', d_trio), ('12_download-card', d_cta)]

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for sizename, (W, H) in SIZES.items():
        d = OUT / sizename
        d.mkdir(exist_ok=True)
        for slug, fn, t in STILLS:
            L = Lay(W, H, 'phone')
            img = fn(L)[1](t)
            img.save(d / f'SilentSignalPro_{slug}_{sizename}.jpg', quality=88, optimize=True, subsampling=0)
        for slug, fn in CUSTOM:
            L = Lay(W, H, 'phone')
            fn(L)().save(d / f'SilentSignalPro_{slug}_{sizename}.jpg', quality=88, optimize=True, subsampling=0)
        print(sizename, 'done', flush=True)
