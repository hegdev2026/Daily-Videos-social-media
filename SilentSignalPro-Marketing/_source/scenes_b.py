"""Videos 6-10."""
from common import *
from audio import Track


def out_bounce(t):
    t = clamp(t)
    n, d = 7.5625, 2.75
    if t < 1 / d:
        return n * t * t
    if t < 2 / d:
        t -= 1.5 / d
        return n * t * t + .75
    if t < 2.5 / d:
        t -= 2.25 / d
        return n * t * t + .9375
    t -= 2.625 / d
    return n * t * t + .984375


# ============================================================ 6. GLITCH: LOUD vs CALM
def v_glitch(L):
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .74)
    bgA = gradient(W, H, [(0, (40, 4, 8)), (.5, (110, 14, 14)), (1, (24, 2, 6))])
    bgB = gradient(W, H, [(0, (8, 40, 62)), (.6, (10, 90, 96)), (1, (14, 120, 104))])
    T_CUT, T_CALM = 5.0, 5.4

    def wave(f, y, amp, col, n=120, wid=4, rnd=None, smooth=False, t=0):
        pts = []
        for i in range(n + 1):
            x = W * i / n
            env = math.sin(math.pi * i / n) ** .6
            if smooth:
                v = math.sin(i * .21 + t * 1.6) * .6 + math.sin(i * .09 - t) * .4
            else:
                v = rnd.uniform(-1, 1)
            pts.append((x, y + v * amp * env))
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).line(pts, fill=col + (255,), width=wid, joint='curve')
        bl = lay.filter(ImageFilter.GaussianBlur(wid * 2.5))
        f.img.alpha_composite(bl)
        f.img.alpha_composite(lay)

    def glitch_slices(img, rnd, n, maxdx):
        for _ in range(n):
            y0 = rnd.randint(0, H - 20)
            h = rnd.randint(8, int(H * .06))
            dx = rnd.randint(-maxdx, maxdx)
            band = img.crop((0, y0, W, y0 + h))
            img.paste(band, (dx, y0))
        return img

    def draw(t):
        fr = int(t * 30)
        rnd = random.Random(fr)
        if t < T_CUT:
            f = Frame(bgA)
            shake = (1 + min(1, t / 2)) * L.u
            sx, sy = rnd.uniform(-8, 8) * shake, rnd.uniform(-6, 6) * shake
            wave(f, H * .5 + sy, H * .20, (255, 70, 40), rnd=rnd, wid=max(2, int(4 * L.u)))
            wave(f, H * .5 + sy, H * .12, (255, 200, 120), rnd=rnd, wid=max(2, int(2 * L.u)))
            num = int(88 + rnd.randint(0, 12))
            sz = L.big * 2.4
            for dx, col in ((-8, (0, 255, 255)), (8, (255, 0, 60))):
                f.text(str(num), W / 2 + dx * L.u + sx, H * (.30 if L.port else .5) + sy, sz, col, .85)
            f.text(str(num), W / 2 + sx, H * (.30 if L.port else .5) + sy, sz, WHITE)
            f.text('dB', W / 2 + sx, H * (.30 if L.port else .5) + sy + sz * .62, sz * .22, (255, 180, 150), 1, 'SemiBold')
            ta = win(t, .5, T_CUT - .1, .2)
            msg = 'Too loud\nto think?'
            ty = H * (.78 if L.port else .78)
            for dx, col in ((-5, (0, 255, 255)), (5, (255, 0, 60))):
                f.text(msg, W / 2 + dx * L.u, ty, L.big * .9, col, ta * .8, scale=1 + rnd.uniform(0, .02))
            f.text(msg, W / 2, ty, L.big * .9, WHITE, ta)
            img = f.rgb()
            img = glitch_slices(img, rnd, 3 + (2 if (fr % 11) < 3 else 0), int(70 * L.u))
            if fr % 17 == 0:
                img = ImageChops.invert(img)
            return img
        if t < T_CALM:  # silence
            f = Frame(Image.new('RGB', (W, H), (2, 4, 8)))
            f.img.paste((200, 240, 235), (int(W * .3), int(H * .5) - 1, int(W * .7), int(H * .5) + 1))
            return f.rgb()
        tt = t - T_CALM
        f = Frame(bgB)
        f.glow(W / 2, H * .5, int(min(W, H) * .8), (60, 220, 190), .22)
        e = clamp(tt / 1.0)
        wave(f, H * .5, H * .035 * e, (190, 255, 240), wid=max(2, int(4 * L.u)), smooth=True, t=t)
        tall = H >= W * 1.3
        nx, ny = (W / 2, H * (.2 if tall else .13)) if L.port else (W * .27, H * .38)
        a = out_cubic(tt / .9)
        nsz = L.big * (2.3 if (tall or not L.port) else 1.7)
        f.text('28', nx, ny, nsz, WHITE, a, dy=(1 - a) * 30)
        f.text('dB  ·  Quiet', nx, ny + nsz * .58, L.big * .42, (190, 255, 240), a, 'SemiBold')
        tag = 'Know before\nyou stay.'
        ta = win(t, T_CALM + 1.6, 12.4, .5)
        if L.port:
            f.text(tag, W / 2, H * (.36 if tall else .385), L.big * .85, WHITE, ta, spacing=.1)
        else:
            f.text(tag, W * .27, H * .68, L.big * .85, WHITE, ta, spacing=.1)
        if T_CALM + 1.2 <= t < 12.6:
            e = ease((t - T_CALM - 1.2) / 1.2)
            out = ease((t - 11.9) / .7)
            dxx = W / 2 if L.port else W * .70
            dyy = H * (.68 if tall else .70) if L.port else H * .5
            put_device(f, dev, dev.face('meter'), dxx, dyy + (1 - e) * H * .5 + out * H * .5, yaw=lerp(-50, 0, e) + 12 * math.sin(tt * .8),
                       pitch=4, alpha=e * (1 - out))
        if t >= 12.3:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (6, 30, 48, int(255 * clamp((t - 12.3) / .5)))))
            end_card(f, t - 12.5, L)
        return f.rgb()
    return 15.0, draw


def a_glitch():
    tr = Track(15.0)
    r = tr.rnd
    # harsh half: dissonant saws, noise bursts
    for i in range(20):
        t = i * .25
        tr.noise_burst(t, .2, .25)
        tr.tone(t, [45, 46, 51, 52][i % 4], .24, .16, ((1, 1), (2, .8), (3, .7), (4, .6), (5, .5)), atk=.002, dec=3)
    tr.kick(0, .9)
    for i in range(10):
        tr.kick(i * .5, .8)
        tr.snare(i * .5 + .25, .35)
    for t in (.3, 1.4, 2.3, 3.1, 3.8, 4.4, 4.7):
        tr.glitch(t, .2, .3)
    tr.tone(0, 83, 4.9, .08, ((1, 1),), atk=.5, dec=0, sus=True, vib=3)
    tr.riser(2.6, 2.4, .35)
    # silence 5.0-5.4 then calm
    tr.impact(5.4, .5)
    tr.pad(5.4, (57, 64, 71, 76), 4.0, .7, atk=1.5, rel=1.5)
    tr.pad(9.2, (55, 62, 69, 74), 5.5, .7, atk=1.2, rel=2.5)
    for i, m in enumerate((81, 88, 83, 86, 76, 83, 79, 84)):
        tr.bell(6.4 + i * .9, m, 2.2, .1, pan=-.5 + i * .14)
    tr.whoosh(6.4, 1.0, .25)
    tr.whoosh(11.9, .8, .25)
    tr.chime(12.6, .3)
    return tr


# ============================================================ 7. LIGHT-SPEED TUNNEL
def v_tunnel(L):
    W, H = L.W, L.H
    dev = L.device(.52 if L.port else .74)
    bg = gradient(W, H, [(0, (2, 4, 14)), (1, (2, 8, 22))])
    N = 16
    step = 1 / 300.0
    cum, c = [0.0], 0.0
    for i in range(int(16 / step)):
        t = i * step
        v = (5.5 + 3 * math.cos(.5 * t)) * (1 - ease((t - 5.4) / 2.2) * .94)
        c += v * step
        cum.append(c)

    def cam(t):
        i = min(len(cum) - 2, int(t / step))
        return cum[i]

    ss = 1.5
    diag = math.hypot(W, H)

    def draw(t):
        f = Frame(bg)
        cm = cam(t)
        lay = Image.new('RGBA', (int(W * ss), int(H * ss)), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, cy = W * ss / 2, H * ss * (.5 + .02 * math.sin(t * .8))
        m0 = int(cm)
        labels = []
        for m in range(m0 + 1, m0 + N + 1):
            dd = m - cm
            r = diag * ss * .11 / (dd * .55 + .03) ** 1.05
            if r > diag * ss * .9 or r < 6:
                continue
            a = int(255 * clamp(dd / 1.2) * clamp((N - dd) / 6))
            col = level_color(22 + (m * 13) % 80)
            wd = max(2, int(r * .045))
            rot = m * 37 + t * (25 if m % 2 else -25)
            for g in range(3):
                a0 = rot + g * 120
                d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 78, fill=col + (a,), width=wd)
            if m % 2 == 0 and r < diag * ss * .5 and r > 40:
                ang = math.radians(m * 137.5)
                labels.append((cx / ss + math.cos(ang) * r / ss * .98, cy / ss + math.sin(ang) * r / ss * .98, r / ss, 22 + (m * 13) % 80, a))
        lay = lay.resize((W, H), Image.LANCZOS)
        f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
        f.img.alpha_composite(lay)
        for x, y, r, db, a in labels:
            f.text(f'{db} dB', x, y, max(10, r * .09), level_color(db), a / 255 * .9, 'Bold')
        f.glow(W / 2, H / 2, int(min(W, H) * .5), (60, 140, 255), .25 * (1 - ease((t - 6) / 2)))
        f.text('Dive into\nthe sound.', W / 2, H / 2, L.big * 1.25, WHITE, win(t, .4, 3.3, .5), scale=lerp(.9, 1.12, clamp(t / 3.3)))
        f.text('Every place\nhas a level.', W / 2, H * (.14 if L.port else .5) if L.port else H * .5, L.big * (.85 if L.port else 1.0), WHITE,
               win(t, 3.6, 6.4, .5)) if False else None
        # device emerges from the vanishing point
        if 6.0 <= t < 12.4:
            e = ease((t - 6.0) / 1.6)
            out = ease((t - 11.6) / .8)
            sc = lerp(.04, 1.0, e ** 1.5)
            dxx = W / 2 if L.port else W * .68
            dyy = H * .60 if L.port else H * .5
            px = lerp(W / 2, dxx, e)
            py = lerp(H / 2, dyy, e)
            put_device(f, dev, dev.face_seq([(6.0, 'meter'), (9.0, 'explore')], t), px, py + out * H * .6,
                       yaw=lerp(540, -12, e) + 10 * math.sin((t - 6) * 1.0) * e, pitch=lerp(-20, 4, e), alpha=(1 - out), scale=sc)
            ca = win(t, 7.4, 11.8, .5)
            L.caption(f, 'Every place\nhas a level.', 'See it. Compare it. Keep it.', ca)
        if t >= 11.8:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (2, 6, 18, int(255 * clamp((t - 11.8) / .5)))))
            end_card(f, t - 12.0, L, accent=(59, 130, 246))
        return f.rgb()
    return 14.5, draw


def a_tunnel():
    tr = Track(14.5)
    tr.riser(0, 3.0, .4)
    tr.tone(0, 40, 6, .3, ((1, 1), (2, .4)), atk=2.5, dec=0, sus=True)
    tr.impact(3.4, .6)
    tr.four_floor(132, 3.4, 11.6, g=.8)
    for i in range(24):
        t = 3.4 + i * .227
        tr.tone(t, [69, 72, 76, 72, 79, 76, 72, 74][i % 8], .2, .09, ((1, 1), (2, .5), (3, .3)), atk=.003, dec=7, pan=-.6 + (i % 7) * .2)
    for i in range(0, 14):
        tr.whoosh(i * .45, .6, .12, up=(i % 2 == 0), pan=(-1) ** i * .6)
    tr.sweep_down(5.4, 1.5, .35)
    tr.impact(6.0, .9)
    tr.whoosh(6.0, 1.6, .35)
    tr.pad(6.2, (57, 64, 69, 76), 5.8, .6, atk=1.0, rel=2.0)
    tr.zap(11.7, .25)
    tr.impact(12.0, .7)
    tr.chime(12.4, .3)
    return tr


# ============================================================ 8. 3D PADLOCK / PRIVACY
def lock_layer(size, closed):
    S0 = int(size)

    def fn(d, s):
        S = S0 * s
        bw, bh = S * .62, S * .46
        bx, by = (S - bw) / 2, S * .44
        lift = (1 - closed) * S * .14
        sw = S * .075
        g = (210, 220, 235, 255)
        top = S * .06 - lift
        hh = bw * .68 + S * .1
        d.arc([bx + bw * .16, top, bx + bw * .84, top + hh], 180, 360, fill=g, width=int(sw))
        d.line([(bx + bw * .16 + sw / 2, top + hh / 2), (bx + bw * .16 + sw / 2, by + S * .02)], fill=g, width=int(sw))
        d.line([(bx + bw * .84 - sw / 2, top + hh / 2), (bx + bw * .84 - sw / 2, by + S * .02)], fill=g, width=int(sw))
        d.rounded_rectangle([bx, by, bx + bw, by + bh], S * .07, fill=(16, 185, 129, 255))
        d.rounded_rectangle([bx, by + bh * .55, bx + bw, by + bh], S * .07, fill=(10, 150, 105, 255))
        d.rectangle([bx, by + bh * .55, bx + bw, by + bh * .66], fill=(16, 185, 129, 255))
        d.ellipse([S / 2 - S * .06, by + bh * .32, S / 2 + S * .06, by + bh * .32 + S * .12], fill=(8, 40, 40, 255))
        d.rounded_rectangle([S / 2 - S * .02, by + bh * .32 + S * .08, S / 2 + S * .02, by + bh * .32 + S * .22], S * .015, fill=(8, 40, 40, 255))
    return aa(S0, S0, fn, 2)


def v_lock(L):
    W, H = L.W, L.H
    dev = L.device(.52 if L.port else .74)
    bg = gradient(W, H, [(0, (4, 24, 30)), (.6, (6, 52, 54)), (1, (4, 30, 36))])
    rows = [('No account needed', 2.7), ('Audio is never saved', 3.6), ('No subscription', 4.5), ('Works fully offline', 5.4)]
    lock_cache = {}
    dots = stars(70, W, H, 11)
    tall0 = H >= W * 1.3
    lsize = int(min(W, H) * ((.60 if tall0 else .46) if L.port else .62))

    def lk(closed_q):
        if closed_q not in lock_cache:
            lock_cache[closed_q] = lock_layer(lsize, closed_q / 10.0)
        return lock_cache[closed_q]

    def draw(t):
        f = Frame(bg)
        for x, y, r, ph, sp in dots:
            f.circle(x, y + (t * 12 * sp) % 40 - 20, max(1, r * .8), MINT, .08 + .1 * math.sin(t * sp + ph) ** 2)
        lx, ly = (W / 2, H * (.27 if tall0 else .22)) if L.port else (W * .27, H * .5)
        closing = out_back((t - 1.5) / .5, 1.2)
        closed_q = int(round(clamp(closing) * 10)) if t < 6.8 else 10
        fadeout = ease((t - 6.4) / .6)
        ent = out_back(t / 1.0, 1.3)
        f.glow(lx, ly, int(lsize * .9), EMERALD, (.2 + .5 * max(0, 1 - abs(t - 1.7) / .35)) * (1 - fadeout))
        yaw = 28 * math.sin(t * 1.1) * (1 - fadeout)
        lay = extrude(lk(closed_q), int(L.u * 22), math.sin(math.radians(yaw)) * 1.6 + .01, .9, (4, 70, 52))
        tl, ox, oy = tilt_img(lay, yaw, -6 + 5 * math.sin(t * .8))
        f.over(tl, lx, ly - (1 - clamp(ent)) * 60, clamp(t / .5) * (1 - fadeout), clamp(ent) * (1 + .06 * max(0, 1 - abs(t - 1.6) / .2)))
        if 1.45 < t < 2.1:
            f.rings(lx, ly, lsize * .25, MINT, .8 * (1 - abs(t - 1.7) / .35 if abs(t - 1.7) < .35 else 0), (t - 1.5) * 1.5, 2, 1.2)
        # rows
        pw, ph = min(W, H) * (.86 if L.port else .58), min(W, H) * .105
        rx = W / 2 if L.port else W * .66
        for i, (txt, t0) in enumerate(rows):
            u = out_cubic((t - t0) / .55)
            if u <= 0:
                continue
            ry = (H * .58 + i * ph * 1.35) if L.port else (H * .5 + (i - 1.5) * ph * 1.4)
            a = u * (1 - fadeout)
            xo = (1 - u) * W * .3
            f.rrect(rx + xo, ry, pw, ph, ph * .5, (8, 70, 66), a * .9, outline=(52, 211, 153), ow=2)
            ccx = rx + xo - pw / 2 + ph * .55
            f.circle(ccx, ry, ph * .3, EMERALD, a)
            k = ph * .13
            lay = Image.new('RGBA', (int(ph), int(ph)), (0, 0, 0, 0))
            ImageDraw.Draw(lay).line([(ph * .34, ph * .52), (ph * .46, ph * .64), (ph * .68, ph * .38)], fill=(255, 255, 255, 255), width=max(3, int(ph * .08)), joint='curve')
            f.over(lay, ccx, ry, a)
            f.text(txt, rx + xo - pw / 2 + ph * 1.05, ry, ph * .38, WHITE, a, 'SemiBold', anchor='l')
        if 6.8 <= t < 12.4:
            e = ease((t - 6.8) / 1.0)
            out = ease((t - 11.6) / .8)
            dxx = W / 2 if L.port else W * .68
            dyy = H * .66 if L.port else H * .5
            f.glow(dxx, dyy, int(dev.h * .7), EMERALD, .28 * e * (1 - out))
            put_device(f, dev, dev.face('settings'), dxx, dyy + (1 - e) * H * .4 + out * H * .5, yaw=lerp(-60, 0, e) + 14 * math.sin((t - 6.8) * .9) * e,
                       pitch=4, alpha=e * (1 - out))
            L.caption(f, 'Your noise\nstays yours.', 'Delete everything any time.', win(t, 7.4, 11.8, .45))
        if t >= 11.9:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (4, 24, 30, int(255 * clamp((t - 11.9) / .5)))))
            end_card(f, t - 12.1, L)
        return f.rgb()
    return 14.5, draw


def a_lock():
    tr = Track(14.5)
    tr.pad(0, (50, 57, 62), 6.5, .6, atk=1.2)
    tr.pad(6.5, (48, 55, 60, 67), 6.0, .6, atk=.8, rel=2.0)
    for i in range(28):
        t = i * .5
        if t < 12:
            tr.tone(t, [45, 45, 52, 45][i % 4] + (0 if i < 12 else 3), .35, .28, ((1, 1), (2, .3)), atk=.005, dec=5)
    for i in range(32):
        tr.tick(i * .25, .08)
    tr.impact(0.0, .5)
    tr.whoosh(.0, 1.2, .3)
    tr.tick(1.55, .8)
    tr.kick(1.6, 1.0)
    tr.impact(1.6, .7)
    for (txt, t0) in (('', 2.7), ('', 3.6), ('', 4.5), ('', 5.4)):
        tr.whoosh(t0 - .1, .5, .25)
        tr.pop(t0 + .25, .4, 560)
        tr.bell(t0 + .3, 88, 1.2, .12)
    tr.whoosh(6.5, .9, .3)
    tr.impact(6.8, .7)
    tr.beat(100, 7.0, 11.8, snare=False, g=.45)
    for i, m in enumerate((76, 79, 83, 79, 76, 79, 88, 83)):
        tr.pluck(7.2 + i * .6, m, 1.0, .12, pan=-.5 + i * .14)
    tr.whoosh(11.6, .8, .3)
    tr.chime(12.2, .3)
    return tr


# ============================================================ 9. NIGHT SKY / SLEEP
def v_sleep(L):
    W, H = L.W, L.H
    dev = L.device(.52 if L.port else .74)
    bg = gradient(W, H, [(0, (6, 8, 30)), (.55, (22, 20, 70)), (1, (48, 30, 92))])
    st = stars(220, W, H, 5)
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    mr = int(min(W, H) * (.11 if L.port else .12))
    mx, my = (W * .8, H * .1) if L.port else (W * .1, H * .22)

    def moon():
        S = mr * 2 + 8
        lay = Image.new('L', (S, S), 0)
        ImageDraw.Draw(lay).ellipse([4, 4, 4 + 2 * mr, 4 + 2 * mr], fill=255)
        cut = Image.new('L', (S, S), 0)
        ImageDraw.Draw(cut).ellipse([4 + mr * .55, 4 - mr * .15, 4 + 2 * mr + mr * .55, 4 + 2 * mr - mr * .15], fill=255)
        m = ImageChops.subtract(lay, cut).filter(ImageFilter.GaussianBlur(1))
        out = Image.new('RGBA', (S, S), (255, 244, 214, 255))
        out.putalpha(m)
        return out
    moon_l = moon()

    def draw(t):
        f = Frame(bg)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for x, y, r, ph, sp in st:
            a = int(255 * clamp(.35 + .65 * math.sin(t * sp + ph) ** 2) * clamp(t / 1.2))
            rr = r * .9
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 250, 235, a))
        f.img.alpha_composite(lay)
        f.glow(mx, my, int(mr * 3.2), (200, 200, 255), .35)
        f.over(moon_l, mx, my + math.sin(t * .6) * 4, clamp(t / 1.2), rot=-18)
        # shooting star
        if 6.0 <= t < 7.0:
            u = (t - 6.0) / 1.0
            x0, y0 = W * (.9 - .5 * u), H * (.08 + .25 * u)
            for k in range(14):
                f.circle(x0 + k * W * .012, y0 - k * H * .0075, max(1, 4 - k * .25), (255, 255, 255), (1 - k / 14) * math.sin(math.pi * u))
        # headline
        f.text('Is your bedroom\nquiet enough\nto sleep?', W / 2, H / 2 if True else 0, L.big * 1.05, WHITE, win(t, .6, 3.7, .6), dy=lerp(20, -10, clamp((t - .6) / 3)),
               spacing=.12)
        if 3.4 <= t < 12.6:
            e = ease((t - 3.4) / 1.4)
            out = ease((t - 11.8) / .8)
            bob = math.sin(t * 1.0) * H * .012
            dxx, dyy = L.dx, L.dy
            f.glow(dxx, dyy, int(dev.h * .8), (130, 110, 255), .30 * e * (1 - out))
            put_device(f, dev, dev.face_seq([(3.4, 'home'), (6.0, 'meter'), (9.0, 'details_fit')], t), dxx, dyy + bob + (1 - e) * H * .4 + out * H * .5,
                       yaw=lerp(40, -8, e) + 14 * math.sin((t - 3.4) * .5) * e, pitch=3, alpha=e * (1 - out))
            caps = [(3.4, 'Measure\nyour night.', 'Know your room before bed.'), (6.0, '26 dB.\nVery quiet.', 'Good for sleep.'), (9.0, 'Sleep\non facts.', 'Quiet Fit tells you the verdict.')]
            idx = max([i for i, c in enumerate(caps) if t >= c[0]] or [0])
            nxt = caps[idx + 1][0] if idx + 1 < len(caps) else 11.9
            L.caption(f, caps[idx][1], caps[idx][2], win(t, caps[idx][0] + .3, nxt - .05, .4))
        if t >= 12.2:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (10, 10, 40, int(255 * clamp((t - 12.2) / .5)))))
            end_card(f, t - 12.4, L, accent=(129, 140, 248))
        return f.rgb()
    return 15.0, draw


def a_sleep():
    tr = Track(15.0)
    tr.pad(0, (52, 59, 64, 67), 4.5, .6, atk=1.8, rel=1.8)
    tr.pad(4.2, (48, 55, 60, 64), 4.5, .6, atk=1.5, rel=1.8)
    tr.pad(8.4, (50, 57, 62, 66), 4.5, .6, atk=1.5, rel=2.0)
    tr.pad(12.0, (52, 59, 64, 67), 3.0, .6, atk=1.0, rel=1.5)
    mel = [76, 79, 83, 81, 79, 76, 74, 76, 79, 83, 86, 83, 81, 79, 76, 74]
    for i, m in enumerate(mel * 2):
        t = .8 + i * .9
        if t < 12.6:
            tr.bell(t, m, 2.4, .13, pan=-.4 + (i % 6) * .16)
    for i in range(4):
        tr.bass(i * 3.4, [40, 36, 38, 40][i], 3.0, .3) if False else tr.tone(i * 3.6, [40, 36, 38, 40][i], 3.4, .28, ((1, 1), (2, .2)), atk=.8, dec=.3)
    tr.whoosh(3.3, 1.5, .18)
    tr.bell(3.5, 93, 2.5, .15)
    tr.bell(6.0, 88, 2.0, .12)
    for i in range(4):
        tr.bell(6.0 + i * .08, 100 + i * 3, 1.2, .05, pan=-.5 + i * .3)  # shooting-star sparkle
    tr.whoosh(11.9, 1.0, .2)
    tr.chime(12.5, .25)
    return tr


# ============================================================ 10. TILTED 3D MAP
def make_map(MS=3000):
    r = random.Random(21)
    img = Image.new('RGB', (MS, MS), (232, 240, 236))
    d = ImageDraw.Draw(img)
    # blocks
    for gx in range(0, MS, 300):
        for gy in range(0, MS, 300):
            for _ in range(5):
                x = gx + r.randint(30, 200)
                y = gy + r.randint(30, 200)
                w, h = r.randint(40, 110), r.randint(40, 110)
                c = r.choice([(214, 222, 228), (222, 228, 234), (205, 214, 222)])
                d.rectangle([x, y, x + w, y + h], fill=c)
    for _ in range(18):
        x, y = r.randint(0, MS - 400), r.randint(0, MS - 400)
        d.rounded_rectangle([x, y, x + r.randint(160, 420), y + r.randint(160, 380)], 60, fill=(188, 228, 196))
    # river
    pts = [(x, 1500 + 380 * math.sin(x / 520.0) + 120 * math.sin(x / 170.0)) for x in range(0, MS + 40, 40)]
    d.line(pts, fill=(170, 206, 238), width=130, joint='curve')
    # roads
    for k in range(0, MS, 300):
        d.line([(k, 0), (k, MS)], fill=(255, 255, 255), width=46)
        d.line([(0, k), (MS, k)], fill=(255, 255, 255), width=46)
    d.line([(0, 600), (MS, 2400)], fill=(255, 245, 214), width=70)
    d.line([(600, 0), (2500, MS)], fill=(255, 245, 214), width=54)
    return img.convert('RGBA')


_map = None


def v_map(L):
    global _map
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .74)
    if _map is None:
        _map = make_map()
    MAP = _map
    sky = gradient(W, H, [(0, (170, 205, 235)), (.3, (226, 240, 247)), (1, (226, 240, 247))])
    ytop, ybot = H * .20, H * 1.02
    wtop, wbot = W * (.55 if L.port else .62), W * (1.9 if L.port else 1.8)
    ww = 1500
    wh = ww * ((ybot - ytop) / ((wtop + wbot) / 2))
    haze = Image.new('RGBA', (W, int(H * .2)), (226, 240, 247, 255))
    haze.putalpha(Image.linear_gradient('L').transpose(Image.FLIP_TOP_BOTTOM).resize((W, int(H * .2))))
    pins = [(-.26, -.20, 52, 'Park'), (.18, -.26, 71, 'Mall'), (-.10, -.02, 28, 'Library'), (.28, .06, 64, 'Café'),
            (-.28, .12, 45, 'Home'), (.04, .20, 82, 'Station'), (.24, .30, 38, 'Gym')]
    sprites = {}
    ps = int(min(W, H) * .17)

    def pin_sprite(db, hi=False):
        key = (db, hi)
        if key not in sprites:
            col = level_color(db)

            def fn(d, s):
                P = ps * s
                cx, r = P / 2, P * .36
                d.polygon([(cx - r * .8, P * .5), (cx + r * .8, P * .5), (cx, P * .98)], fill=col + (255,))
                d.ellipse([cx - r, P * .5 - r - r * .1, cx + r, P * .5 + r - r * .1], fill=col + (255,))
                d.ellipse([cx - r * .72, P * .5 - r * .82 - r * .1, cx + r * .72, P * .5 + r * .62 - r * .1], fill=(255, 255, 255, 255))
            lay = aa(ps, ps, fn, 3)
            ImageDraw.Draw(lay)
            ld, pad = text_layer(str(db), ps * .30, 'Bold', col, .1)
            lay.alpha_composite(ld, (int(ps / 2 - ld.width / 2), int(ps * .405 - ld.height / 2 + ps * .045)))
            sprites[key] = lay
        return sprites[key]

    def draw(t):
        cxm = 1500 + 90 * math.sin(t * .22) + t * 8
        cym = 1500 + 60 * math.cos(t * .17) - t * 10
        sq = [(cxm - ww / 2, cym - wh / 2), (cxm + ww / 2, cym - wh / 2), (cxm + ww / 2, cym + wh / 2), (cxm - ww / 2, cym + wh / 2)]
        dq = [(W / 2 - wtop / 2, ytop), (W / 2 + wtop / 2, ytop), (W / 2 + wbot / 2, ybot), (W / 2 - wbot / 2, ybot)]
        pan_bg = MAP.transform((W, H), Image.PERSPECTIVE, persp_coeffs(dq, sq), Image.BILINEAR)
        f = Frame(sky)
        f.img.alpha_composite(pan_bg)
        f.over(haze, W / 2, ytop + haze.height / 2 - 4)
        fwd = persp_coeffs(sq, dq)
        # title
        if t < 7.8:
            f.text('Find your quiet spot.' if H < W * 1.3 else 'Find your\nquiet spot.', W / 2, H * (.11 if H >= W * 1.3 else .065), L.big * (.9 if H >= W * 1.3 else .62), INK,
                   win(t, .3, 7.4, .5), spacing=.1) if L.port else f.text('Find your\nquiet spot.', W * .2, H * .5, L.big, INK, win(t, .3, 7.4, .5), spacing=.1)
        # pins, far to near
        order = sorted(range(len(pins)), key=lambda i: pins[i][1])
        quiet_i = min(range(len(pins)), key=lambda i: pins[i][2])
        for i in order:
            ox, oy, db, nm = pins[i]
            mx, my = cxm + ox * ww * 1.1, cym + oy * wh * 1.0
            sx, sy = apply_h(fwd, mx, my)
            persp = lerp(.55, 1.3, clamp((sy - ytop) / (ybot - ytop)))
            t0 = 1.4 + i * .45
            u = (t - t0) / .75
            if u <= 0:
                continue
            drop = (1 - out_bounce(u)) * H * .55
            f.shadow_ellipse(sx, sy, ps * .5 * persp, ps * .14 * persp, .35 * clamp(u * 2))
            spr = pin_sprite(db)
            if i == quiet_i and t > 6.0:
                pr = (t - 6.0) * 1.2
                f.rings(sx, sy, ps * .35 * persp, GREEN, .9 * win(t, 6.0, 8.2, .3), pr, 2, 1.0)
            f.over(spr, sx, sy - ps * .48 * persp - drop, clamp(u * 4), persp * (1.0 + (.12 if i == quiet_i and 6 < t < 8 else 0)))
            if i == quiet_i and 6.3 < t < 8.2:
                a = win(t, 6.3, 8.2, .3)
                f.rrect(sx, sy - ps * 1.35 * persp, ps * 2.0, ps * .42, ps * .21, GREEN, a)
                f.text('Quietest · 28 dB', sx, sy - ps * 1.35 * persp, ps * .2, WHITE, a, 'Bold')
        if t >= 8.0:
            e = ease((t - 8.0) / 1.1)
            out = ease((t - 12.1) / .7)
            dxx = W / 2 if L.port else W * .72
            dyy = H * .62 if L.port else H * .5
            put_device(f, dev, dev.face('explore'), dxx, dyy + (1 - e) * H * .5 + out * H * .5, yaw=lerp(-50, -8, e) + 6 * math.sin(t), pitch=lerp(-20, 6, e),
                       alpha=e * (1 - out))
            L.caption(f, 'Explore.\nCompare.', 'Quietest and loudest places, side by side.', win(t, 8.5, 12.4, .45), INK, MUTED) if not L.port else \
                f.text('Explore. Compare.', W / 2, H * .09, L.big * .75, INK, win(t, 8.5, 12.4, .45))
        if t >= 12.2:
            f.img.alpha_composite(Image.new('RGBA', (W, H), NAVY + (int(255 * clamp((t - 12.2) / .5)),)))
            end_card(f, t - 12.4, L)
        return f.rgb()
    return 14.8, draw


def a_map():
    tr = Track(14.8)
    st = 60 / 112 / 2
    seq = [0, 2, 4, 2, 5, 4, 2, 0]
    sc = [67, 69, 72, 74, 76, 79]
    t, i = 0, 0
    while t < 12.0:
        tr.pluck(t, sc[seq[i % 8]], .5, .16, pan=-.4 + (i % 5) * .2)
        if i % 4 == 0:
            tr.bass(t, [48, 48, 43, 45][(i // 8) % 4], .45, .3)
        t += st
        i += 1
    tr.beat(112, .0, 12.0, snare=False, g=.5)
    tr.clap(.0, .0)
    for i in range(7):
        tr.pop(1.4 + i * .45 + .255, .5, 280 + i * 35, pan=-.5 + i * .17)
        tr.noise_burst(1.4 + i * .45 + .255, .05, .12)
    tr.whoosh(.0, .8, .25)
    tr.chime(6.1, .3)
    tr.whoosh(7.9, .8, .3)
    tr.pop(9.2, .4, 600)
    tr.whoosh(12.3, .7, .3)
    tr.chime(12.7, .3)
    return tr
