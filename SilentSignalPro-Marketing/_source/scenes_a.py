"""Videos 1-5."""
from common import *
from audio import Track, hz

# ============================================================ 1. HERO ORBIT (cinematic)
def v_hero(L):
    W, H = L.W, L.H
    dev = L.device()
    bg = gradient(W, H, [(0, NAVY), (.55, NAVY_HIGH), (1, TEAL)])
    seq = [(4.4, 'home'), (7.4, 'meter'), (10.3, 'details_fit')]
    caps = [(4.4, 'Know your\nplace.', 'Noise level, at a glance.'), (7.4, 'Live. Clear.\nOffline.', 'Approximate readings from your phone.'),
            (10.3, 'Quiet Fit\nverdicts.', 'A score for sleep, focus and calls.')]
    floor = L.dy + dev.h / 2 + dev.h * .02

    def draw(t):
        f = Frame(bg)
        f.rings(W / 2, H * .5, min(W, H) * .5, MINT, .5 * win(t, 0, 4.9, .6) + .22, t)
        e = ease((t - 4.4) / 1.7)
        f.glow(L.dx, L.dy, int(dev.h * .75), MINT, .25 * e * (1 - ease((t - 12.6) / 1)))
        # floor sheen
        f.shadow_ellipse(L.dx, floor, dev.w * 1.7, dev.h * .06, .0)
        f.text('Every room\nhas a sound.', W / 2, H / 2, L.big * 1.25, WHITE, win(t, .3, 2.7), dy=lerp(18, -10, clamp((t - .3) / 2.4)))
        f.text('Now you\ncan see it.', W / 2, H / 2, L.big * 1.25, WHITE, win(t, 2.9, 5.0), dy=lerp(18, -10, clamp((t - 2.9) / 2.2)))
        if 4.3 <= t < 13.6:
            out = ease((t - 12.5) / 1.0)
            yaw = lerp(-85, 0, e) + 32 * math.sin((t - 4.4) * .62) * e
            dyy = (1 - e) * H * .35 + out * H * .5
            a = e * (1 - out)
            put_device(f, dev, dev.face_seq(seq, t), L.dx, L.dy + dyy, yaw=yaw, pitch=6 - 4 * math.sin((t - 4.4) * .5),
                       alpha=a, floor=floor + dyy, refl=True)
            idx = max([i for i, c in enumerate(caps) if t >= c[0]] or [0])
            t0 = caps[idx][0]
            ca = win(t, t0 + .2, (caps[idx + 1][0] if idx + 1 < len(caps) else 12.6) - .1, .45)
            L.caption(f, caps[idx][1], caps[idx][2], ca)
        if t >= 12.9:
            end_card(f, t - 12.9, L)
        return f.rgb()
    return 15.0, draw


def a_hero():
    tr = Track(15.0)
    ch = [(45, 57, 60, 64), (41, 53, 57, 60), (48, 60, 64, 67), (43, 55, 59, 62)]
    for i, c in enumerate(ch * 2):
        t = i * 1.8
        if t < 14:
            tr.pad(t, c[1:], 2.6, .5)
            tr.bass(t, c[0], 1.6, .3)
    tr.impact(0.15, .8)
    tr.whoosh(.2, 1.4, .3)
    for i in range(6):
        tr.pluck(2.2 + i * .3, [69, 72, 76, 81, 76, 72][i], 1.4, .12, pan=-.4 + i * .15)
    tr.riser(3.0, 1.7, .28)
    tr.impact(4.4, .95)
    tr.whoosh(4.2, .8, .4)
    for t0 in (7.4, 10.3):
        tr.whoosh(t0 - .2, .7, .3, up=False)
        tr.pop(t0, .3, 520)
    tr.beat(96, 5.0, 12.4, snare=False, g=.5)
    for i in range(14):
        tr.pluck(5.0 + i * .625, [69, 76, 72, 79][i % 4], 1.0, .1, pan=(-1) ** i * .4)
    tr.whoosh(12.7, .9, .3)
    tr.chime(13.0, .3)
    return tr


# ============================================================ 2. NEON SYNTHWAVE
def v_neon(L):
    W, H = L.W, L.H
    dev = L.device(.44 if L.port else .66)
    bg = gradient(W, H, [(0, (8, 4, 24)), (.5, (38, 8, 64)), (.62, (110, 20, 110)), (.621, (12, 4, 30)), (1, (6, 2, 18))])
    hor = H * (.58 if L.port else .60)
    bpm = 120.0
    beat = 60 / bpm
    r_g = min(W, H) * (.30 if L.port else .27)
    gx = W / 2 if L.port else W * .30
    gy = H * (.34 if L.port else .5)

    def level(t):
        pts = [(0, 26), (1.2, 28), (3.5, 64), (5.5, 96), (7.0, 70), (8.6, 31), (99, 31)]
        for (a, va), (b, vb) in zip(pts, pts[1:]):
            if t <= b:
                return lerp(va, vb, ease((t - a) / (b - a)))
        return 31

    def neon_arc(f, cx, cy, r, a0, a1, w, col, alpha=1.0):
        if a1 <= a0:
            return
        lay = aa(2 * r + 2 * w + 8, 2 * r + 2 * w + 8, lambda d, s: d.arc(
            [(w + 4) * s, (w + 4) * s, (w + 4 + 2 * r) * s, (w + 4 + 2 * r) * s], a0, a1, fill=col + (255,), width=int(w * s)), 2)
        bl = lay.filter(ImageFilter.GaussianBlur(w * 1.3))
        f.over(bl, cx, cy, alpha)
        f.over(bl, cx, cy, alpha * .7)
        f.over(lay, cx, cy, alpha)

    def draw(t):
        f = Frame(bg)
        # sun
        sunr = min(W, H) * .24
        sx, sy = (W / 2, hor - sunr * .35) if L.port else (W * .5, hor - sunr * .3)
        sun = gradient(int(sunr * 2), int(sunr * 2), [(0, (255, 214, 90)), (.5, (255, 90, 140)), (1, (180, 40, 200))])
        m = Image.new('L', sun.size, 0)
        ImageDraw.Draw(m).ellipse([0, 0, sun.width - 1, sun.height - 1], fill=255)
        md = ImageDraw.Draw(m)
        for k in range(8):
            y = sun.height * (.52 + k * .06)
            md.rectangle([0, y, sun.width, y + sun.height * (.004 + k * .008)], fill=0)
        sl = sun.convert('RGBA')
        sl.putalpha(m)
        pulse = 1 + .03 * math.sin(t * TAU_ / beat) if False else 1 + .025 * max(0, math.cos((t % beat) / beat * 6.283))
        f.glow(sx, sy, int(sunr * 1.8), (255, 70, 160), .35)
        f.over(sl.crop((0, 0, sl.width, int(sunr * 2 * .55) if False else sl.height)), sx, sy, .95, pulse)
        # cover below horizon
        f.img.paste(bg.crop((0, int(hor), W, H)), (0, int(hor)))
        # grid
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        sp = (t * .9) % 1.0
        for i in range(16):
            z = (i + 1 - sp) / 16.0
            y = hor + (H - hor) * z ** 2.1
            d.line([(0, y), (W, y)], fill=(255, 60, 200, int(255 * min(1, z * 2))), width=max(1, int(2 + z * 3)))
        for k in range(-14, 15):
            x2 = W / 2 + k * W * .17
            d.line([(W / 2 + k * W * .012, hor), (x2, H)], fill=(255, 60, 200, 200), width=2)
        f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
        f.img.alpha_composite(lay)
        # equalizer on the horizon
        n = 48
        for i in range(n):
            x = W * (i + .5) / n
            base = level(t) / 100.0
            hgt = H * .16 * (.15 + base * abs(math.sin(i * 1.7 + t * 6 + math.sin(t * 2 + i)))) * (.4 + .6 * math.sin(math.pi * i / n))
            col = level_color(20 + 75 * (hgt / (H * .16)))
            f.img.paste(col, (int(x - W / n * .3), int(hor - hgt), int(x + W / n * .3), int(hor)))
        # gauge
        lv = level(t)
        beat_p = max(0, math.cos((t % beat) / beat * 6.283)) ** 6
        col = level_color(lv)
        gs = 1 + .02 * beat_p
        f.glow(gx, gy, int(r_g * 1.7), col, .22)
        neon_arc(f, gx, gy, int(r_g * gs), 135, 405, int(r_g * .09), (60, 50, 110), .6)
        neon_arc(f, gx, gy, int(r_g * gs), 135, 135 + 270 * clamp(lv / 110), int(r_g * .09), col)
        f.text(f'{int(lv)}', gx, gy - r_g * .08, r_g * .95, WHITE, scale=1 + .015 * beat_p)
        f.text('dB', gx, gy + r_g * .42, r_g * .26, col, 1, 'SemiBold')
        word = 'VERY QUIET' if lv < 40 else 'MODERATE' if lv < 62 else 'LOUD' if lv < 85 else 'TOO LOUD'
        f.text(word, gx, gy + r_g * 1.32, r_g * .2, col, clamp((t - .6) / .4), 'Bold', spacing=.2)
        # headline
        if L.port:
            f.text('SEE THE SOUND', W / 2, H * .085, L.big * .78, WHITE, win(t, .2, 7.5, .4), spacing=.2)
        else:
            f.text('SEE THE\nSOUND', W * .30, H * .17 if False else H * .15, L.big * .62, WHITE, win(t, .2, 7.5, .4), spacing=.1)
        # device
        if 7.6 <= t < 12.6:
            e = ease((t - 7.6) / 1.1)
            out = ease((t - 11.8) / .8)
            dxx = (W / 2) if L.port else W * .72
            dyy = (H * .73) if L.port else H * .5
            f.glow(dxx, dyy, int(dev.h * .8), (255, 60, 200), .35 * e * (1 - out))
            put_device(f, dev, dev.face_seq([(7.6, 'meter'), (10.0, 'details_fit')], t), dxx, dyy + (1 - e) * H * .4 + out * H * .5,
                       yaw=lerp(60, -14, e) + 8 * math.sin(t * 1.2) * e, pitch=4, alpha=e * (1 - out))
        if t >= 12.4:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (8, 4, 24, int(255 * clamp((t - 12.4) / .5)))))
            end_card(f, t - 12.5, L, accent=(236, 72, 153))
        return f.rgb()
    return 15.0, draw


TAU_ = 6.283185


def a_neon():
    tr = Track(15.0)
    beat = .5
    tr.four_floor(120, 0, 12.4)
    notes = [(45, 0), (45, 1), (48, 2), (43, 3)]
    for bar in range(6):
        root = [45, 41, 48, 43][bar % 4]
        for k in range(8):
            t = bar * 2 + k * .25
            if t < 12.2:
                tr.bass(t + .0, root if k % 2 == 0 else root + 12, .22, .32)
        for k, m in enumerate((69, 72, 76, 72, 79, 76, 72, 76)):
            t = bar * 2 + k * .25 + .125
            if t < 12.2 and bar >= 1:
                tr.tone(t, m + (root - 45), .2, .1, ((1, 1), (2, .5), (3, .33), (4, .25)), atk=.003, dec=7, pan=-.5 + k * .14)
    tr.pad(0, [57, 60, 64], 4, .4)
    tr.pad(4, [53, 57, 60], 4, .4)
    tr.pad(8, [60, 64, 67], 4, .4)
    tr.riser(3.0, 2.5, .3)
    tr.impact(5.5, .8)
    tr.snare(7.5, .4); tr.clap(7.5, .4)
    tr.whoosh(7.4, .8, .35)
    tr.zap(11.9, .25)
    tr.impact(12.5, .7)
    tr.chime(12.8, .3)
    return tr


# ============================================================ 3. ISOMETRIC TOY CITY
def v_iso(L):
    W, H = L.W, L.H
    dev = L.device(.42 if L.port else .62)
    bg = gradient(W, H, [(0, (226, 236, 255)), (1, (255, 238, 226))])
    places = [('Library', 32), ('Bedroom', 38), ('Office', 55), ('Café', 68), ('Street', 82), ('Concert', 104)]
    s = W * .158 if L.port else min(W * .105, H * .17)
    cx0 = W / 2 if L.port else W * .62
    cy0 = H * (.56 if L.port else .60)
    k = s * .012

    def iso(x, y, z=0):
        return (cx0 + (x - y) * s * .866, cy0 + (x + y) * s * .5 - z)

    def cuboid(f, x, y, w, d, h, col, alpha=1.0):
        top = tuple(min(255, int(c * 1.18 + 20)) for c in col)
        left = col
        right = tuple(int(c * .72) for c in col)
        A, B, C, D = iso(x, y, h), iso(x + w, y, h), iso(x + w, y + d, h), iso(x, y + d, h)
        a, b, c_, d_ = iso(x, y, 0), iso(x + w, y, 0), iso(x + w, y + d, 0), iso(x, y + d, 0)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(lay)
        dr.polygon([D, C, c_, d_], fill=left + (255,))
        dr.polygon([B, C, c_, b], fill=right + (255,))
        dr.polygon([A, B, C, D], fill=top + (255,))
        x0 = int(min(p[0] for p in (A, B, C, D, a, b, c_, d_))) - 2
        y0 = int(min(p[1] for p in (A, B, C, D, a, b, c_, d_))) - 2
        x1 = int(max(p[0] for p in (A, B, C, D, a, b, c_, d_))) + 2
        y1 = int(max(p[1] for p in (A, B, C, D, a, b, c_, d_))) + 2
        f.over(lay.crop((max(0, x0), max(0, y0), min(W, x1), min(H, y1))), (max(0, x0) + min(W, x1)) / 2, (max(0, y0) + min(H, y1)) / 2, alpha)

    # grid positions (3 x 2), drawn back to front
    cells = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]
    pos = {i: (cells[i][0] * 1.5 - 1.5, cells[i][1] * 1.5 - .75) for i in range(6)}
    order = sorted(range(6), key=lambda i: pos[i][0] + pos[i][1])

    def draw(t):
        f = Frame(bg)
        for i in range(3):
            f.glow(W * (.2 + i * .3), H * (.25 + i * .2), int(min(W, H) * .5), [(255, 200, 220), (200, 220, 255), (210, 255, 235)][i], .5)
        # floor slab
        c = [iso(-2.4, -1.5), iso(2.4 + 1.1, -1.5), iso(2.4 + 1.1, 2.0), iso(-2.4, 2.0)]
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(c, fill=(255, 255, 255, 235))
        f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).polygon([(x, y + s * .22) for x, y in c], fill=(90, 90, 140, 60))
        f.img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s * .25)))
        f.img.alpha_composite(lay)
        # title
        if L.port:
            f.text('How loud is\nyour world?', W / 2, H * .15, L.big * .95, INK, win(t, .2, 12.3, .5) * (1 - clamp((t - 9.2) / .8) * 0), spacing=.1)
        else:
            f.text('How loud is\nyour world?', W * .26, H * .38, L.big * 1.05, INK, win(t, .2, 12.3, .5), spacing=.1)
            f.text('Every place has a level.', W * .26, H * .62, L.small, MUTED, win(t, 1.0, 12.3, .5), 'Medium')
        for i in order:
            name, db = places[i]
            t0 = 1.6 + i * .7
            u = out_back((t - t0) / .8, 1.4)
            hgt = max(.001, db * k * u)
            col = level_color(db)
            x, y = pos[i]
            bounce = 0
            cuboid(f, x, y, 1.0, 1.0, hgt, col)
        for i in order:
            name, db = places[i]
            t0 = 1.6 + i * .7
            x, y = pos[i]
            hgt = max(.001, db * k * out_back((t - t0) / .8, 1.4))
            col = level_color(db)
            la = clamp((t - t0 - .5) / .3)
            if la > 0:
                px, py = iso(x + .5, y + .5, hgt)
                f.rrect(px, py - s * .5 - (1 - la) * 10, s * 1.55, s * .5, s * .25, WHITE, la * .97)
                f.text(f'{name} {db}', px, py - s * .5 - (1 - la) * 10, s * .24, col if db < 90 else RED, la, 'Bold')
        if t >= 8.4:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (236, 240, 252, int(240 * ease((t - 8.4) / .8)))))
        # phone
        if t >= 8.6:
            e = ease((t - 8.6) / 1.1)
            out = ease((t - 12.4) / .6)
            px, py = (W * .5, H * .60) if L.port else (W * .68, H * .5)
            put_device(f, dev, dev.face('meter'), px, py + (1 - e) * H * .4, yaw=-18 + 14 * math.sin(t), pitch=-4, alpha=e * (1 - out), scale=1.0)
            ca = win(t, 9.4, 12.6, .4)
            if L.port:
                f.text('Measure it. Compare it.', W / 2, H * .12, L.big * .7, INK, ca, spacing=.1)
            else:
                f.text('Measure it.\nCompare it.', W * .27, H * .5, L.big, INK, ca, spacing=.1)
        if t >= 12.6:
            f.img.alpha_composite(Image.new('RGBA', (W, H), NAVY + (int(255 * clamp((t - 12.6) / .5)),)))
            end_card(f, t - 12.8, L)
        return f.rgb()
    return 15.5, draw


def a_iso():
    tr = Track(15.5)
    sc = [69, 72, 74, 76, 79, 81]
    # bouncy marimba loop at 110 bpm
    st = 60 / 110 / 2
    seq = [0, 2, 4, 2, 5, 4, 2, 0, 1, 3, 4, 3, 5, 4, 3, 1]
    t = .0
    i = 0
    while t < 12.3:
        tr.pluck(t, sc[seq[i % 16]] - (12 if i % 3 == 0 else 0), .6, .17, pan=-.4 + (i % 5) * .2)
        if i % 4 == 0:
            tr.bass(t, [45, 45, 48, 43][(i // 8) % 4], .5, .3)
        t += st
        i += 1
    tr.beat(110, 1.5, 12.0, snare=False, g=.55)
    for i in range(6):
        tr.pop(1.6 + i * .7 + .1, .4, 300 + i * 60, pan=-.5 + i * .2)
    tr.whoosh(8.4, .8, .3)
    tr.pop(9.6, .5, 600)
    tr.whoosh(12.4, .8, .3)
    tr.chime(12.9, .3)
    return tr


# ============================================================ 4. COVERFLOW
def v_flow(L):
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .62)
    bg = gradient(W, H, [(0, (14, 18, 28)), (.6, (18, 40, 52)), (1, (8, 60, 58))])
    names = ['home', 'meter', 'details_fit', 'history', 'explore']
    heads = ['Your day at a glance', 'Live noise meter', 'Quiet Fit verdicts', 'History & graphs', 'Explore places']
    moves = [3.3, 5.7, 8.1, 10.5]
    cy = H * (.50 if L.port else .53)
    floor = cy + dev.h / 2 + dev.h * .02
    sp = W * (.30 if L.port else .20)
    stages = {}

    def focus(t):
        p = 0.0
        for m in moves:
            p += ease((t - m) / .9)
        return p

    def draw(t):
        f = Frame(bg)
        f.glow(W / 2, cy, int(min(W, H) * .8), (30, 160, 140), .30)
        f.rings(W / 2, cy, min(W, H) * .4, MINT, .25, t, 4)
        # floor line glow
        lay = Image.new('RGBA', (W, 6), (255, 255, 255, 0))
        e_in = ease((t - .6) / 1.8)
        out = ease((t - 12.6) / .9)
        p = focus(t)
        items = []
        for i, nm in enumerate(names):
            o = i - p
            if abs(o) > 2.6:
                continue
            items.append((abs(o), i, o))
        for _, i, o in sorted(items, reverse=True):
            x = W / 2 + o * sp * e_in
            yaw = -max(-1.6, min(1.6, o)) * 38 * e_in + (1 - e_in) * 180
            sc = 1 - .11 * min(abs(o), 2.2)
            a = clamp(1.15 - abs(o) * .3) * (1 - out) * clamp(e_in * 3)
            put_device(f, dev, dev.face(nm), x, cy, yaw=yaw, pitch=3, alpha=a, scale=sc,
                       floor=floor if True else None, refl=abs(o) < 1.6)
        idx = int(round(p))
        fr = abs(p - idx)
        ha = win(t, 1.8, 12.9, .5) * (1 - clamp(fr * 2.6))
        f.text(heads[min(4, idx)], W / 2, H * (.14 if L.port else .095), L.big * (.62 if L.port else .5), WHITE, ha, dy=fr * 20)
        f.text('SilentSignal Pro', W / 2, H * (.89 if L.port else .90), L.small * .9, MIST, win(t, 2.0, 12.6, .5) * .8, 'Medium', spacing=.3)
        if t >= 12.8:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (8, 20, 28, int(255 * clamp((t - 12.8) / .5)))))
            end_card(f, t - 13.0, L)
        return f.rgb()
    return 15.5, draw


def a_flow():
    tr = Track(15.5)
    for i, c in enumerate([(57, 60, 64, 67), (53, 57, 60, 64), (55, 59, 62, 66), (52, 55, 59, 64)] * 2):
        tr.pad(i * 1.9, c, 3.0, .6, atk=.9, rel=1.4)
    for i in range(8):
        tr.bass(i * 1.9, [45, 41, 43, 40][i % 4], 1.7, .3)
    tr.impact(.5, .6)
    tr.whoosh(.6, 1.6, .3)
    for m in [3.3, 5.7, 8.1, 10.5]:
        tr.whoosh(m - .1, .9, .35, pan=.2)
        tr.pop(m + .5, .3, 480)
    for i in range(16):
        tr.bell(1.6 + i * .75, [81, 84, 88, 84][i % 4], 1.6, .09, pan=-.5 + (i % 5) * .25)
    tr.riser(11.3, 1.6, .25)
    tr.impact(12.9, .8)
    tr.chime(13.2, .3)
    return tr


# ============================================================ 5. KINETIC EXTRUDED TYPE
_ext = {}


def ext_word(word, size, col, dark, depth):
    key = (word, int(size), col, dark, depth)
    if key not in _ext:
        layer, pad = text_layer(word, size, 'Bold', col, .06)
        _ext[key] = extrude(layer, depth, 1.0, 1.0, dark)
        if len(_ext) > 60:
            _ext.pop(next(iter(_ext)))
    return _ext[key]


def v_kinetic(L):
    W, H = L.W, L.H
    dev = L.device(.60 if L.port else .78)
    bpm = 128.0
    b = 60 / bpm
    beats = [  # (word, bg, fg, shadow)
        ('Is it\nloud?', NAVY, WHITE, (4, 12, 24)),
        ('Is it\nquiet?', EMERALD, WHITE, (4, 80, 56)),
        ('Is it\nright?', (245, 247, 250), NAVY, (150, 170, 200)),
        ('Stop\nguessing.', (255, 90, 60), WHITE, (140, 30, 10)),
        ('Measure\nit.', TEAL, WHITE, (4, 50, 46)),
    ]
    t_word = [0.2 + i * 2 * b for i in range(5)]
    feats = [('LIVE', 6.9), ('FIT', 8.3), ('PRIVATE', 9.7)]
    base = {}

    def bgf(c):
        if c not in base:
            base[c] = gradient_angle(W, H, [(0, mix(c, WHITE, .12)), (1, mix(c, (0, 0, 0), .35))], 35)
        return base[c]

    def draw(t):
        idx = 0
        for i, tw in enumerate(t_word):
            if t >= tw:
                idx = i
        if t < 6.5:
            word, bgc, fg, shd = beats[idx]
            t0 = t_word[idx]
            frm = bgf(bgc)
            f = Frame(frm)
            u = (t - t0)
            slam = 1 + max(0, 1 - u / .22) * .9
            shake = max(0, 1 - u / .3)
            sx = math.sin(u * 90) * 14 * shake * L.u
            sy = math.cos(u * 77) * 10 * shake * L.u
            size = L.big * (1.55 if L.port else 1.6)
            lay = ext_word(word, size, fg, shd, int(L.u * 26))
            yaw = math.sin((t - t0) * 2.2 + idx) * 14
            pitch = 6 * math.cos((t - t0) * 1.7)
            tl, ox, oy = tilt_img(lay, yaw, pitch)
            f.over(tl, W / 2 + sx, H * .5 + sy, clamp(u / .05), slam)
            if u < .08:
                f.img.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(120 * (1 - u / .08)))))
            f.text(f'{idx + 1:02d}', W * .08, H * .06, L.small * 1.2, fg, .6, 'Bold', anchor='l')
            return f.rgb()
        # phone + feature slams
        f = Frame(bgf(NAVY))
        e = out_back((t - 6.3) / .45, 1.2)
        out = ease((t - 11.6) / .7)
        f.glow(L.dx, L.dy, int(dev.h * .8), MINT, .3 * e)
        px = (W / 2) if L.port else W * .70
        py = (H * .62) if L.port else H * .5
        put_device(f, dev, dev.face_seq([(6.3, 'meter'), (8.4, 'details_fit'), (9.8, 'settings')], t), px, py + (1 - clamp(e)) * H * .6 + out * H * .6,
                   yaw=-18 + 22 * math.sin((t - 6.3) * .9), pitch=5, alpha=1 - out)
        # words in front
        for wd, tw in feats:
            if tw <= t < tw + 1.35:
                u = t - tw
                slam = 1 + max(0, 1 - u / .2) * .8
                col = [EMERALD, ORANGE, (236, 72, 153)][[x[0] for x in feats].index(wd)]
                lay = ext_word(wd, L.big * (1.25 if L.port else 1.9), WHITE, tuple(int(c * .45) for c in col), int(L.u * 22))
                tl, _, _ = tilt_img(lay, 14 * math.sin(u * 3), 4)
                fx = (W / 2) if L.port else W * .27
                fy = (H * .17) if L.port else H * .5
                f.over(tl, fx, fy, clamp(u / .05) * (1 - clamp((u - 1.2) / .3)), slam)
        if t >= 11.5:
            f.img.alpha_composite(Image.new('RGBA', (W, H), NAVY + (int(255 * clamp((t - 11.5) / .4)),)))
            end_card(f, t - 11.7, L)
        return f.rgb()
    return 14.0, draw


def a_kinetic():
    tr = Track(14.0)
    b = 60 / 128
    tr.four_floor(128, 0, 6.2)
    for i in range(5):
        t = .2 + i * 2 * b
        tr.impact(t, .55)
        tr.bass(t, [43, 43, 46, 41, 48][i], .9, .45)
    tr.beat(128, 0, 6.3, kick=False, snare=True, hats=False, g=.9)
    tr.riser(4.6, 1.6, .3)
    tr.impact(6.3, .9)
    tr.beat(128, 6.5, 11.4, g=.8)
    for i, t in enumerate((6.9, 8.3, 9.7)):
        tr.clap(t, .5)
        tr.zap(t, .2, down=False)
    for i in range(10):
        tr.tone(6.5 + i * b, [69, 72, 76, 79][i % 4], .3, .1, ((1, 1), (2, .4), (3, .3)), atk=.003, dec=6)
    tr.whoosh(11.4, .6, .3)
    tr.chime(11.9, .3)
    return tr
