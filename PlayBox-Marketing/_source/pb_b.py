"""PlayBox videos 6-10."""
from common import *
from pb_a import SFX, NAMES, chips, G12, out_bounce_
from audio import Track, hz
import pathlib, random


def pill(f, s, cx, cy, size, fill, a=1.0, color=WHITE):
    w = f.text_w(s, size, 'Rubik') + size * 1.8
    f.rrect(cx, cy, w, size * 1.9, size * .95, fill, a)
    f.text(s, cx, cy, size, color, a, 'Rubik')


# ============================================================ 6. TUMBLING 3D DICE
PIPS = {1: [(0, 0)], 2: [(-.5, .5), (.5, -.5)], 3: [(-.5, .5), (0, 0), (.5, -.5)], 4: [(-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5)],
        5: [(-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5), (0, 0)], 6: [(-.5, -.55), (.5, -.55), (-.5, 0), (.5, 0), (-.5, .55), (.5, .55)]}
FACES = [((0, 0, 1), (1, 0, 0), (0, 1, 0), 3), ((0, 0, -1), (-1, 0, 0), (0, 1, 0), 4), ((0, 1, 0), (1, 0, 0), (0, 0, -1), 6),
         ((0, -1, 0), (1, 0, 0), (0, 0, 1), 1), ((1, 0, 0), (0, 0, -1), (0, 1, 0), 2), ((-1, 0, 0), (0, 0, 1), (0, 1, 0), 5)]


def rotm(ax, ay, az):
    ax, ay, az = math.radians(ax), math.radians(ay), math.radians(az)
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)

    def f(p):
        x, y, z = p
        y, z = y * cx - z * sx, y * sx + z * cx
        x, z = x * cy + z * sy, -x * sy + z * cy
        x, y = x * cz - y * sz, x * sz + y * cz
        return (x, y, z)
    return f


def draw_die(f, cx, cy, R, ang, cam_pitch=30, body=(255, 206, 50), alpha=1.0):
    rt = rotm(*ang)
    cp, sp = math.cos(math.radians(cam_pitch)), math.sin(math.radians(cam_pitch))
    Fc = 6.0

    def proj(p):
        x, y, z = rt(p)
        y, z = y * cp - z * sp, y * sp + z * cp
        s = Fc / (Fc - z)
        return (cx + x * R * s, cy - y * R * s), z

    def cam(p):
        x, y, z = rt(p)
        return (x, y * cp - z * sp, y * sp + z * cp)
    lay = Image.new('RGBA', (int(R * 5), int(R * 5)), (0, 0, 0, 0))
    ox, oy = cx - R * 2.5, cy - R * 2.5
    d = ImageDraw.Draw(lay)
    faces = []
    for n, u, v, val in FACES:
        nn = cam(n)
        if nn[2] <= 0.02:
            continue
        pts = []
        zs = 0
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = (n[0] + su * u[0] + sv * v[0], n[1] + su * u[1] + sv * v[1], n[2] + su * u[2] + sv * v[2])
            (px, py), z = proj(p)
            pts.append((px - ox, py - oy))
            zs += z
        faces.append((zs / 4, n, u, v, val, pts, nn))
    for zs, n, u, v, val, pts, nn in sorted(faces, key=lambda x: x[0]):
        light = .55 + .45 * max(0, (nn[0] * -.3 + nn[1] * .8 + nn[2] * .5) / 0.99)
        col = tuple(min(255, int(c * light)) for c in body)
        d.polygon(pts, fill=col + (255,), outline=tuple(min(255, int(c * light * 1.15 + 20)) for c in body) + (255,))
        for a, b in PIPS[val]:
            ring = []
            for k in range(16):
                th = k / 16 * 2 * math.pi
                ca, sa = math.cos(th) * .19, math.sin(th) * .19
                p = (n[0] * 1.002 + (a + ca) * u[0] + (b + sa) * v[0], n[1] * 1.002 + (a + ca) * u[1] + (b + sa) * v[1], n[2] * 1.002 + (a + ca) * u[2] + (b + sa) * v[2])
                (px, py), _ = proj(p)
                ring.append((px - ox, py - oy))
            d.polygon(ring, fill=(70, 20, 50, 255))
    f.over(lay, cx, cy, alpha)


def v_dice(L):
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .76)
    m = min(W, H)
    bg = gradient_angle(W, H, [(0, (20, 190, 220)), (.5, (60, 90, 220)), (1, (120, 40, 170))], 70)
    R = m * (.105 if L.port else .10)
    cy0 = H * (.52 if L.port else .55)
    xs = [-3.0, 0, 3.0]
    t0s = [1.5, 1.9, 2.3]
    fin = [(0, 0, 0), (0, 90, 0), (0, 180, 0)]
    spins = [(720, 540, 360), (-540, 720, 360), (360, 540, -720)]
    cr = random.Random(3)
    conf = [(cr.uniform(0, 1), cr.uniform(.3, 1), cr.uniform(0, 6), [YEL, WHITE, CORAL, LIME, CYAN][k % 5]) for k in range(70)]

    def draw(t):
        f = Frame(bg)
        for x, sp, ph, col in conf:
            y = ((t * H * .12 * sp) + ph * 300) % (H * 1.1) - H * .05
            f.over(Image.new('RGBA', (12, 8), col + (255,)), x * W, y, .5, 1, rot=t * 90 * sp + ph * 50)
        pos = e_ = ease((t - 8.0) / .9)
        out = ease((t - 12.0) / .6)
        # title
        f.text('ROLL THE DICE!', W / 2, H * (.14 if L.port else .15), L.big * 1.35, WHITE, win(t, .3, 4.8, .4), 'Boogaloo', dy=lerp(20, -5, clamp((t - .3) / 2)))
        tray_y = cy0 + R * 1.1
        f.shadow_ellipse(W / 2, tray_y, R * 8.5, R * 1.2, .35 * (1 - e_))
        for i in range(3):
            u = clamp((t - t0s[i]) / 2.4)
            height = 3.2 * abs(math.sin(u * 3 * math.pi)) * (1 - u) ** 1.4 if u < 1 else 0
            k = (1 - out_cubic(u)) if u < 1 else 0
            ang = tuple(fin[i][j] + spins[i][j] * k for j in range(3))
            x = W / 2 + xs[i] * R * (1 - e_ * .0)
            y = cy0 - height * R
            if t < t0s[i] - .1:
                y = -R * 3
            sh = clamp(1 - height / 3.4)
            f.shadow_ellipse(x, tray_y - R * .1, R * 1.7 * (.6 + .4 * sh), R * .38, .4 * sh * (1 - e_))
            draw_die(f, x, y + e_ * -H * .45, R * (1 - e_ * .3), ang, 30, alpha=1 - e_ * 1.0)
            if u >= 1 and t - (t0s[i] + 2.4) < .5:
                f.rings(x, tray_y, R * .5, WHITE, .7 * (1 - (t - t0s[i] - 2.4) / .5), (t - t0s[i] - 2.4) * 2, 1, 1.0)
        f.text('SIX! SIX! SIX!', W / 2, H * (.80 if L.port else .85), L.big * 1.1, YEL, win(t, 4.6, 7.6, .35), 'Boogaloo', scale=out_back((t - 4.6) / .4))
        if t >= 5.2 and t < 8.0:
            chips(f, ['Pass & play', 'Nearby', 'Solo'], W / 2, H * (.90 if L.port else .94), L.small * .7, win(t, 5.4, 7.8, .35))
        if 8.0 <= t < 12.8:
            put_device(f, dev, dev.face('14-nearby'), L.dx, L.dy + (1 - e_) * H * .5 + out * H * .5, yaw=lerp(60, -8, e_) + 10 * math.sin(t), pitch=3, alpha=e_ * (1 - out))
            L.caption(f, 'Play together.\nNo internet.', 'Same Wi-Fi or hotspot.', win(t, 8.5, 12.4, .4))
        if t >= 12.3:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (80, 40, 170, int(255 * clamp((t - 12.3) / .5)))))
            end_card(f, t - 12.5, L)
        return f.rgb()
    return 15.0, draw


def a_dice():
    tr = Track(15.0)
    tr.chip_beat(124, 0, 12.4, .6)
    for i in range(26):
        tr.tri(i * .484, [43, 43, 46, 41][(i // 4) % 4] + 12, .4, .45, 3.0)
    tr.chip_arp(0, 12.4, [67, 71, 74, 79, 74, 71], .121, .08, pan=.5)
    tr.whoosh(1.3, .7, .3)
    for i, t0 in enumerate((1.5, 1.9, 2.3)):
        for k, ub in enumerate((.17, .50, .78, .93)):
            tr.sample(t0 + ub * 2.4, SFX / 'drop.wav', .5 * (1 - k * .2), pan=-.5 + i * .5)
        tr.sample(t0 + 2.35, SFX / 'place.wav', .5)
    tr.powerup(4.6, .25)
    for i in range(10):
        tr.coin(4.8 + i * .1, .12)
    tr.whoosh(7.9, .8, .3)
    tr.sample(8.3, SFX / 'unlock.wav', .5)
    tr.whoosh(12.3, .7, .3)
    tr.sample(12.7, SFX / 'win.wav', .6)
    return tr


# ============================================================ 7. 3D LANE RUNNER
def v_run(L):
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .74)
    m = min(W, H)
    hor = H * (.40 if L.port else .38)
    F = W * (.95 if L.port else .62)
    camh = 1.5
    V = 15.0
    sky = gradient(W, H, [(0, (14, 4, 40)), (.35, (110, 20, 120)), (.4, (255, 110, 120)), (.401, (20, 6, 40)), (1, (10, 4, 28))])
    lanes = [-1.5, 0, 1.5]
    # player plan: (time, lane)
    plan = [(0, 1), (3.0, 0), (4.4, 1), (5.8, 2), (7.2, 1), (8.4, 0), (9.6, 1)]
    rr = random.Random(8)

    def lane_at(t):
        cur = 1
        for tt, l in plan:
            if t >= tt:
                cur = l
        return cur
    obstacles = []
    for k in range(18):
        tc = 1.6 + k * .62
        pl = lane_at(tc)
        lane = rr.choice([l for l in (0, 1, 2) if l != pl])
        obstacles.append((tc, lane, 'box'))
        if rr.random() < .6:
            obstacles.append((tc + .2, pl, 'coin'))
    skyl = [(rr.uniform(0, 1), rr.uniform(.04, .14), rr.uniform(.03, .07)) for _ in range(30)]
    stars_ = stars(70, W, int(hor / .8), 9)
    PZ = 4.6

    def P(x, y, z, camx=0.0):
        s = F / z
        return (W / 2 + (x - camx) * s, hor + (camh - y) * s)

    def draw(t):
        f = Frame(sky)
        camx = (lane_x(t)) * .35
        for x, y, r, ph, sp in stars_:
            f.circle(x, y, max(1, r * .6), WHITE, .3 + .5 * math.sin(t * sp + ph) ** 2)
        for px, hh, ww in skyl:
            f.img.paste((26, 8, 54), (int(px * W), int(hor - hh * H), int(px * W + ww * W), int(hor)))
        # road
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        zf, zn = 80.0, .55
        quad = [P(-3.3, 0, zf, camx), P(3.3, 0, zf, camx), P(3.3, 0, zn, camx), P(-3.3, 0, zn, camx)]
        d.polygon(quad, fill=(24, 12, 50, 255))
        for x0 in (-3.3, 3.3):
            d.line([P(x0, 0, zf, camx), P(x0, 0, zn, camx)], fill=(60, 230, 255, 255), width=max(3, int(m * .008)))
        for x0 in (-.75, .75):
            for k in range(30):
                zz = 3 + k * 3.0 - (t * V) % 3.0
                if zz < zn or zz > zf:
                    continue
                a, b = P(x0, 0, zz, camx), P(x0, 0, zz + 1.3, camx)
                d.line([a, b], fill=(255, 80, 170, 255), width=max(2, int(m * .008 * (F / zz) / F * 12)))
        f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
        f.img.alpha_composite(lay)
        # pylons
        for k in range(14):
            zz = 4 + k * 6.0 - (t * V) % 6.0
            if zz < zn:
                continue
            for sx in (-3.8, 3.8):
                a, b = P(sx, 0, zz, camx), P(sx, 3.0, zz, camx)
                w = max(2, int(F / zz * .1))
                f.img.paste((255, 70, 160) if sx < 0 else (60, 230, 255), (int(a[0] - w / 2), int(b[1]), int(a[0] + w / 2), int(a[1])))
        # objects far -> near
        objs = []
        for tc, lane, kind in obstacles:
            z = PZ + (tc - t) * V
            if .8 < z < 70:
                objs.append((z, lane, kind))
        for z, lane, kind in sorted(objs, reverse=True):
            x = lanes[lane]
            if kind == 'box':
                cuboid3(f, x, 1.2, 1.0, z, camx, P, (255, 60, 160), alpha=clamp((70 - z) / 20))
            else:
                a = P(x, .9, z, camx)
                r = F / z * .38
                f.glow(a[0], a[1], int(r * 2.2), YEL, .4)
                wdt = max(2, abs(math.cos(t * 6 + z)) * r)
                f.img.alpha_composite(aa(2 * wdt + 4, 2 * r + 4, lambda dd, s: dd.ellipse([2 * s, 2 * s, (2 * wdt + 2) * s, (2 * r + 2) * s], fill=YEL + (255,), outline=(255, 255, 255, 255), width=int(2 * s)), 2) if False else
                                      Image.new('RGBA', (1, 1)), (0, 0))
                f.circle(a[0], a[1], max(2, r), YEL, .95, outline=(255, 240, 160), ow=max(1, int(r * .15))) if wdt > r * .5 else f.rrect(a[0], a[1], max(3, wdt * 2), r * 2, max(2, wdt), YEL, .95)
        # player
        px_ = lane_x(t)
        hop = abs(math.sin(t * 4.5)) * .08
        cuboid3(f, px_, .9, .9, PZ, camx, P, (40, 220, 255), lift=hop, glow=True)
        # hud
        f.text('NEON RUNNER', W * .06, H * .05, m * .04, (60, 230, 255), 1, 'Mono', anchor='l', spacing=.2)
        f.text(f'{int(t * 830):06d}', W * .94, H * .05, m * .06, WHITE, 1, 'Mono', anchor='r')
        f.text('x2' if t > 5 else 'x1', W * .94, H * .05 + m * .07, m * .04, YEL, 1, 'Mono', anchor='r')
        # speed lines
        if t > 7.0:
            rs = random.Random(int(t * 30))
            for k in range(26):
                a = rs.uniform(0, 6.283)
                r0 = rs.uniform(.25, .5) * m
                r1 = r0 + rs.uniform(.1, .3) * m
                ImageDraw.Draw(f.img).line([(W / 2 + math.cos(a) * r0 * 1.4, hor + math.sin(a) * r0), (W / 2 + math.cos(a) * r1 * 1.4, hor + math.sin(a) * r1)], fill=(255, 255, 255, 90), width=2)
        f.text('DODGE.\nCOLLECT.\nBOOST.' if not L.port else 'DODGE. COLLECT. BOOST.', W * .22 if not L.port else W / 2, H * .5 if not L.port else H * .15, L.big * (1.3 if not L.port else .8), WHITE,
               win(t, .3, 4.5, .4) * 0 + win(t, .4, 4.4, .4), 'Boogaloo', spacing=.05)
        if 9.6 <= t < 13.0:
            e = ease((t - 9.6) / .8)
            out = ease((t - 12.4) / .6)
            f.img.alpha_composite(Image.new('RGBA', (W, H), (10, 4, 28, int(200 * e * (1 - out)))))
            names = ['sky_hopper', 'orbit_defense', 'star_siege'] if True else []
            cw = int(m * (.34 if L.port else .24))
            for i, g in enumerate(names):
                u = out_back((t - 9.8 - i * .2) / .6, 1.3)
                x = W / 2 + (i - 1) * cw * 1.12 if not L.port else W / 2
                y = (H * .36 + i * cw * .72) if L.port else H * .5
                if not L.port:
                    x = W / 2 + (i - 1) * cw * 1.15
                tl, _, _ = tilt_img(game_card(g, cw), (-1 + i) * 18 * 0 + (i - 1) * -22, 0)
                f.over(tl, x, y + (1 - clamp(u)) * 300, clamp(u) * (1 - out), 1.0)
            f.text('ENDLESS ARCADE', W / 2, H * (.14 if L.port else .16), L.big * 1.0, WHITE, e * (1 - out), 'Boogaloo')
            f.text('Easy · Medium · Hard', W / 2, H * (.14 if L.port else .16) + L.big * .75, L.small, (60, 230, 255), e * (1 - out), 'Rubik')
        if t >= 12.7:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (10, 4, 28, int(255 * clamp((t - 12.7) / .5)))))
            end_card(f, t - 12.9, L, accent=(255, 60, 160))
        return f.rgb()

    def lane_x(t):
        # smooth lane change
        cur = lanes[1]
        for i, (tt, l) in enumerate(plan):
            if t >= tt:
                prev = lanes[plan[i - 1][1]] if i > 0 else lanes[1]
                cur = lerp(prev, lanes[l], ease((t - tt) / .28))
        return cur
    return 15.0, draw


def cuboid3(f, x, h, w, z, camx, P, col, alpha=1.0, lift=0.0, glow=False):
    d = .9
    zn, zf = z - d / 2, z + d / 2
    x0, x1 = x - w / 2, x + w / 2
    y0, y1 = lift, lift + h
    def pt(a, b, c):
        return P(a, b, c, camx)
    front = [pt(x0, y0, zn), pt(x1, y0, zn), pt(x1, y1, zn), pt(x0, y1, zn)]
    top = [pt(x0, y1, zn), pt(x1, y1, zn), pt(x1, y1, zf), pt(x0, y1, zf)]
    if x > camx:
        side = [pt(x0, y0, zn), pt(x0, y1, zn), pt(x0, y1, zf), pt(x0, y0, zf)]
    else:
        side = [pt(x1, y0, zn), pt(x1, y1, zn), pt(x1, y1, zf), pt(x1, y0, zf)]
    xs = [p[0] for p in front + top + side]
    ys = [p[1] for p in front + top + side]
    x_a, y_a = int(min(xs)) - 4, int(min(ys)) - 4
    x_b, y_b = int(max(xs)) + 4, int(max(ys)) + 4
    if x_b < 0 or y_b < 0 or x_a > f.W or y_a > f.H or x_b - x_a > f.W * 3:
        return
    lay = Image.new('RGBA', (x_b - x_a, y_b - y_a), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    sh = lambda q: [(p[0] - x_a, p[1] - y_a) for p in q]
    dark = tuple(int(c * .55) for c in col)
    light = tuple(min(255, int(c * 1.25 + 30)) for c in col)
    dr.polygon(sh(side), fill=dark + (255,))
    dr.polygon(sh(top), fill=light + (255,))
    dr.polygon(sh(front), fill=col + (255,), outline=light + (255,))
    if glow:
        f.glow((x_a + x_b) / 2, (y_a + y_b) / 2, int(max(x_b - x_a, y_b - y_a) * .9), col, .5)
    f.over(lay, (x_a + x_b) / 2, (y_a + y_b) / 2, alpha)


def a_run():
    tr = Track(15.0)
    tr.chip_beat(150, 0, 12.8, .8)
    for i in range(45):
        tr.square(i * .2, [45, 45, 48, 43][(i // 8) % 4] + (12 if i % 2 else 0) - 12, .18, .22, .5, 4)
    tr.chip_arp(.4, 12.8, [69, 72, 76, 81, 76, 72, 79, 76], .1, .07, pan=.6)
    tr.riser(0, 1.6, .25)
    tr.impact(1.5, .5)
    for k in range(18):
        t = 1.6 + k * .62
        if t < 9.8:
            tr.jump(t - .15, .12)
            if k % 2 == 0:
                tr.coin(t + .15, .18)
    tr.whoosh(6.8, 1.0, .3)
    tr.powerup(7.0, .25)
    tr.whoosh(9.6, .7, .3)
    tr.sample(10.0, SFX / 'unlock.wav', .5)
    tr.whoosh(12.7, .6, .3)
    tr.sample(13.1, SFX / 'win.wav', .6)
    return tr


# ============================================================ 8. NEARBY BATTLE
def v_vs(L):
    W, H = L.W, L.H
    m = min(W, H)
    dev = L.device(.40 if L.port else .66)
    bg = gradient_angle(W, H, [(0, (255, 120, 80)), (.5, HOTPINK), (.5001, (20, 160, 220)), (1, (30, 60, 180))], 60)
    ay, by = (H * (.62 if L.port else .55)), (H * (.62 if L.port else .55))
    ax, bx = W * (.25 if L.port else .27), W * (.75 if L.port else .73)
    rs = random.Random(2)
    streaks = [(rs.uniform(0, 1), rs.uniform(0, 1), rs.uniform(.2, .6), rs.uniform(.5, 1.4)) for _ in range(40)]

    def bez(u):
        p0 = (ax, ay - dev.h * .42)
        p2 = (bx, by - dev.h * .42)
        p1 = (W / 2, ay - dev.h * .42 - m * .45)
        return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])

    def draw(t):
        f = Frame(bg)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for x, y, ln, sp in streaks:
            xx = ((x + t * .25 * sp) % 1.2 - .1) * W
            yy = y * H
            d.line([(xx, yy), (xx + ln * m * .5, yy - ln * m * .25)], fill=(255, 255, 255, 60), width=max(2, int(m * .004)))
        f.img.alpha_composite(lay)
        f.text('SAME ROOM.\nNO INTERNET.', W / 2, H * (.13 if L.port else .15), L.big * (1.15 if L.port else 1.1), WHITE, win(t, .3, 4.4, .4), 'Boogaloo', spacing=.05)
        e = ease((t - 1.0) / 1.0)
        out = ease((t - 12.0) / .6)
        scr = '12-play-connect-four' if t < 7.4 else '10-play-star-siege'
        scr2 = '12-play-connect-four' if t < 7.4 else '10-play-star-siege'
        for (x, y, yaw, sc_) in ((ax, ay, 34, scr), (bx, by, -34, scr2)):
            xx = x + (-1 if x < W / 2 else 1) * (1 - e) * W * .5
            put_device(f, dev, dev.face(sc_), xx, y + out * H * .5, yaw=yaw + 5 * math.sin(t * 1.5 + x), pitch=4, alpha=e * (1 - out), floor=y + dev.h / 2 + dev.h * .02 + out * H * .5)
        # beam
        if t > 2.0:
            a = win(t, 2.0, 12.4, .4)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            pts = [bez(i / 60) for i in range(61)]
            d.line(pts, fill=(255, 255, 255, 255), width=max(3, int(m * .008)), joint='curve')
            f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))
            f.img.alpha_composite(with_alpha(lay, .85 * a))
            for k in range(6):
                u = ((t * .5 + k / 6) % 1.0)
                px, py = bez(u)
                f.glow(px, py, int(m * .05), (255, 240, 120), .8 * a)
                f.circle(px, py, m * .012, WHITE, a)
            # wifi icon over centre
            wx, wy = bez(.5)
            for r in (1, 2, 3):
                f.arc(W / 2, wy - m * .02, m * .028 * r, 225, 315, max(4, int(m * .008)), WHITE, a * (1 if (int(t * 3) % 4) >= r - 1 else .35), cap=True)
            f.circle(W / 2, wy - m * .02, m * .009, WHITE, a)
        # VS badge
        if t > 2.6:
            u = out_back((t - 2.6) / .45, 2.0)
            va = win(t, 2.6, 12.2, .3)
            f.glow(W / 2, ay, int(m * .24), YEL, .5 * va)
            f.circle(W / 2, ay, m * .095 * clamp(u, 0, 1.2) , (30, 10, 70), va, outline=YEL, ow=6)
            f.text('VS', W / 2, ay, m * .10 * clamp(u, 0, 1.2), YEL, va, 'Boogaloo')
        if 4.4 <= t < 11.8:
            sc1 = min(9, int((t - 4.4) / 1.1) + 1)
            f.text(f'P1  {min(3, sc1)}  :  {min(2, max(0, sc1 - 1))}  P2', W / 2, H * (.26 if L.port else .27), L.big * .75, WHITE, win(t, 4.4, 7.4, .3), 'Boogaloo')
            f.text('SAME-SEED RACE', W / 2, H * (.26 if L.port else .27), L.big * .75, YEL, win(t, 7.6, 11.8, .3), 'Boogaloo', spacing=.1)
        f.text('Over Wi-Fi or a hotspot.', W / 2, H * (.90 if L.port else .90), L.small, WHITE, win(t, 4.4, 12.0, .4), 'Rubik')
        if t >= 12.2:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (60, 40, 150, int(255 * clamp((t - 12.2) / .5)))))
            end_card(f, t - 12.4, L)
        return f.rgb()
    return 14.8, draw


def a_vs():
    tr = Track(14.8)
    tr.chip_beat(132, 0, 12.4, .8)
    for i in range(48):
        tr.square(i * .227, [48, 48, 51, 46][(i // 8) % 4] - 12 + (12 if i % 2 else 0), .2, .22, .5, 4)
    tr.chip_arp(1, 12.4, [72, 76, 79, 84, 79, 76], .114, .07, pan=-.5)
    tr.whoosh(.8, .8, .3)
    tr.impact(1.0, .5)
    for i in range(3):
        tr.laser(2.0 + i * .3, .12)
    tr.impact(2.7, .9)
    tr.powerup(2.7, .22)
    for i in range(6):
        tr.sample(4.4 + i * 1.1, SFX / 'score.wav', .5, pan=-.4 + (i % 2) * .8)
    tr.sample(7.5, SFX / 'go.wav', .6)
    tr.laser(8.0, .15); tr.explode(8.6, .3, .4)
    tr.whoosh(12.2, .7, .3)
    tr.sample(12.6, SFX / 'win.wav', .6)
    return tr


# ============================================================ 9. 3D LEVEL ROAD
def make_road():
    PWid, PHt = 1300, 4400
    r = random.Random(6)
    img = gradient(PWid, PHt, [(0, (120, 220, 255)), (.12, (200, 240, 255)), (.2, (130, 225, 150)), (1, (70, 190, 150))]).convert('RGBA')
    d = ImageDraw.Draw(img)
    for _ in range(90):
        x, y, rad = r.randint(0, PWid), r.randint(900, PHt), r.randint(30, 90)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=r.choice([(60, 170, 110, 255), (90, 200, 120, 255), (50, 150, 120, 255)]))
        d.ellipse([x - rad * .6, y - rad * .8, x + rad * .1, y - rad * .1], fill=(255, 255, 255, 40))
    nodes = []
    n = 10
    for k in range(n):
        nodes.append((650 + 330 * math.sin(k * .95 + .4), PHt - 300 - k * 400))
    path = []
    for (x0, y0), (x1, y1) in zip(nodes, nodes[1:]):
        for s in range(24):
            u = s / 24
            e = (1 - math.cos(math.pi * u)) / 2
            path.append((lerp(x0, x1, e * .0 + u) + 0, lerp(y0, y1, u)))
    # smoother: draw segments with a thick line
    for w, col in ((150, (255, 190, 110, 255)), (124, (255, 244, 214, 255))):
        d.line([nodes[0]] + path + [nodes[-1]], fill=col, width=w, joint='curve')
    cols = [CORAL, HOTPINK, (255, 190, 40), (40, 200, 160), (60, 140, 255), (160, 90, 240), CORAL, HOTPINK, (255, 190, 40), (255, 190, 40)]
    for k, (x, y) in enumerate(nodes):
        rad = 66 if k < n - 1 else 90
        d.ellipse([x - rad, y - rad + 10, x + rad, y + rad + 10], fill=(0, 0, 0, 70))
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=cols[k] + (255,), outline=(255, 255, 255, 255), width=10)
        layer, pad = text_layer(str(k + 1) if k < n - 1 else '100', 62 if k < n - 1 else 54, 'Boogaloo', WHITE, .1)
        img.alpha_composite(layer, (int(x - layer.width / 2), int(y - layer.height / 2)))
    return img, nodes


_road = None


def star_poly(cx, cy, r, rot=0):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36 + rot)
        rr = r if i % 2 == 0 else r * .45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return pts


def v_road(L):
    global _road
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .74)
    m = min(W, H)
    if _road is None:
        _road = make_road()
    ROAD, nodes = _road
    ytop, ybot = H * .17, H * 1.02
    wtop, wbot = W * (.5 if L.port else .55), W * (1.8 if L.port else 1.6)
    ww = 1150
    wh = ww * ((ybot - ytop) / ((wtop + wbot) / 2))
    sky = gradient(W, H, [(0, (110, 205, 255)), (.3, (200, 236, 255)), (1, (200, 236, 255))])
    haze = Image.new('RGBA', (W, int(H * .2)), (200, 236, 255, 255))
    haze.putalpha(Image.linear_gradient('L').transpose(Image.FLIP_TOP_BOTTOM).resize((W, int(H * .2))))
    tk = [1.5 + k * .85 for k in range(len(nodes))]
    star_cnt = [3, 2, 3, 3, 2, 3, 3, 2, 3, 3]

    def marker(t):
        for k in range(len(nodes) - 1):
            if tk[k] <= t < tk[k + 1]:
                u = (t - tk[k]) / (tk[k + 1] - tk[k])
                u2 = clamp((u - .15) / .7)
                x = lerp(nodes[k][0], nodes[k + 1][0], ease(u2))
                y = lerp(nodes[k][1], nodes[k + 1][1], ease(u2))
                return x, y, math.sin(math.pi * u2) * 120, k
        if t < tk[0]:
            return nodes[0][0], nodes[0][1], 0, -1
        return nodes[-1][0], nodes[-1][1], 0, len(nodes) - 1

    def draw(t):
        mx_, my_, hop, kcur = marker(t)
        cxm, cym = 650 + (mx_ - 650) * .4, my_ - wh * .25
        sq = [(cxm - ww / 2, cym - wh / 2), (cxm + ww / 2, cym - wh / 2), (cxm + ww / 2, cym + wh / 2), (cxm - ww / 2, cym + wh / 2)]
        dq = [(W / 2 - wtop / 2, ytop), (W / 2 + wtop / 2, ytop), (W / 2 + wbot / 2, ybot), (W / 2 - wbot / 2, ybot)]
        pan = ROAD.transform((W, H), Image.PERSPECTIVE, persp_coeffs(dq, sq), Image.BILINEAR)
        f = Frame(sky)
        f.img.alpha_composite(pan)
        f.over(haze, W / 2, ytop + haze.height / 2 - 4)
        fwd = persp_coeffs(sq, dq)

        def sp(x, y):
            sx, sy = apply_h(fwd, x, y)
            return sx, sy, lerp(.5, 1.25, clamp((sy - ytop) / (ybot - ytop)))
        f.text('100 LEVELS\nPER GAME', W / 2, H * (.10 if L.port else .15) if L.port else H * .5, L.big * (1.0 if L.port else 1.3), (255, 255, 255), win(t, .3, 1.8, .3) if False else 1.0, 'Boogaloo', spacing=.05) if False else None
        # stars on completed nodes
        for k, (x, y) in enumerate(nodes):
            if t >= tk[k] + .2 and k < len(nodes) - 1:
                sx, sy, sc = sp(x, y)
                u = clamp((t - tk[k] - .2) / .5)
                for s_ in range(star_cnt[k]):
                    off = (s_ - (star_cnt[k] - 1) / 2) * 48 * sc
                    ss = m * .028 * sc * out_back(u - s_ * .12, 2.0)
                    if ss > 1:
                        lay = Image.new('RGBA', (int(ss * 2.6), int(ss * 2.6)), (0, 0, 0, 0))
                        ImageDraw.Draw(lay).polygon(star_poly(ss * 1.3, ss * 1.3, ss), fill=YEL + (255,), outline=(255, 160, 20, 255))
                        f.over(lay, sx + off, sy - 86 * sc - (s_ == 1) * 14 * sc)
        # marker
        sx, sy, sc = sp(mx_, my_)
        r = m * .042 * sc
        f.shadow_ellipse(sx, sy + 8 * sc, r * 2, r * .5, .3)
        yy = sy - hop * sc * .6 - r * .8
        f.glow(sx, yy, int(r * 3), YEL, .5)
        f.circle(sx, yy, r, CORAL, 1.0, outline=WHITE, ow=max(2, int(r * .18)))
        f.circle(sx - r * .3, yy - r * .1, r * .17, WHITE)
        f.circle(sx + r * .3, yy - r * .1, r * .17, WHITE)
        f.circle(sx - r * .28, yy - r * .08, r * .08, INK)
        f.circle(sx + r * .32, yy - r * .08, r * .08, INK)
        total = sum(star_cnt[:max(0, kcur + 1)]) if t >= tk[0] else 0
        f.rrect(W * .16, H * .06, m * .3, m * .085, m * .042, (30, 10, 70), .85)
        sl = Image.new('RGBA', (int(m * .08), int(m * .08)), (0, 0, 0, 0))
        ImageDraw.Draw(sl).polygon(star_poly(m * .04, m * .042, m * .036), fill=YEL + (255,), outline=(255, 160, 20, 255))
        f.over(sl, W * .16 - m * .07, H * .06)
        f.text(f'{total}', W * .16 + m * .03, H * .06, m * .05, WHITE, 1, 'Rubik')
        f.rrect(W * .84, H * .06, m * .3, m * .085, m * .042, (30, 10, 70), .85)
        f.text(f'LVL {max(1, kcur + 1)}', W * .84, H * .06, m * .05, WHITE, 1, 'Rubik')
        la = win(t, 1.4, 8.6, .4)
        f.text('LEVEL UP!', W / 2 + 4, H * (.2 if L.port else .22) + 5, L.big * 1.0, (60, 20, 110), la * .55, 'Boogaloo')
        f.text('LEVEL UP!', W / 2, H * (.2 if L.port else .22), L.big * 1.0, WHITE, la, 'Boogaloo')
        if t >= 9.2:
            e = ease((t - 9.2) / .9)
            out = ease((t - 12.2) / .6)
            f.img.alpha_composite(Image.new('RGBA', (W, H), (70, 30, 140, int(210 * e * (1 - out)))))
            put_device(f, dev, dev.face('13-profile'), L.dx, L.dy + (1 - e) * H * .5 + out * H * .5, yaw=lerp(-55, -8, e) + 8 * math.sin(t), pitch=3, alpha=e * (1 - out))
            L.caption(f, 'Earn stars.\nUnlock games.', '100 levels in every arcade game.', win(t, 9.7, 12.4, .4))
        if t >= 12.4:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (70, 30, 140, int(255 * clamp((t - 12.4) / .5)))))
            end_card(f, t - 12.6, L)
        return f.rgb()
    return 15.0, draw


def a_road():
    tr = Track(15.0)
    tr.chip_beat(118, 0, 12.4, .5)
    for i in range(26):
        tr.tri(i * .508, [48, 48, 43, 45][(i // 4) % 4], .45, .45, 2.5)
    tr.chip_arp(0, 12.4, [72, 76, 79, 84, 79, 76], .127, .07, pan=.5)
    tr.whoosh(.0, .6, .25)
    for k in range(10):
        t = 1.5 + k * .85
        tr.jump(t + .1, .15)
        tr.sample(t + .6, SFX / 'place.wav', .45)
        for s_ in range(3):
            tr.coin(t + .75 + s_ * .09, .1)
    tr.sample(9.0, SFX / 'unlock.wav', .6)
    tr.whoosh(9.2, .8, .3)
    tr.whoosh(12.4, .7, .3)
    tr.sample(12.8, SFX / 'win.wav', .6)
    return tr


# ============================================================ 10. SLOT MACHINE
def v_slot(L):
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .74)
    m = min(W, H)
    bg = gradient(W, H, [(0, (30, 10, 70)), (.6, (120, 30, 140)), (1, (255, 110, 120))])
    mw = m * (.86 if L.port else .78)
    mh = mw * 1.12
    if not L.port:
        mh = H * .86
        mw = mh / 1.12
    mcx = W / 2 if L.port else W * .5
    mcy = H * (.5 if L.port else .53)
    n_cards = 9
    games = ['tic_tac_toe', 'star_siege', 'reversi', 'tower_rise', 'air_hockey', 'neon_runner', 'memory_match', 'brick_breaker', 'sky_hopper']
    target = 1  # star_siege
    stops = [5.0, 6.0, 7.0]
    cw = int(mw * .25)
    step = 40.0
    rr = random.Random(5)
    coins = [(rr.uniform(.05, .95), rr.uniform(.5, 1.0), rr.uniform(0, 6)) for _ in range(60)]

    def square(g):
        im = game_card(g, int(cw * 1.5)).copy()
        c = im.crop((int(im.width * .17), 0, int(im.width * .17) + im.height, im.height)).resize((cw, cw), Image.LANCZOS)
        c.putalpha(rounded_mask(c.size, cw * .12))
        return c
    sq = {}

    def reel_angle(i, t):
        ts, te = 1.9, stops[i]
        if t >= te:
            return -target * step
        p = clamp((t - ts) / (te - ts))
        D = 360 * (6 + i * 2)
        return -target * step - D * (1 - out_cubic(p)) ** 1.0

    def draw(t):
        f = Frame(bg)
        for k in range(14):
            f.rings(W / 2, mcy, m * .5, WHITE, .15, t, 3, .2) if k == 0 else None
        e_in = out_back(t / .9, 1.2)
        shake = max(0, 1 - (t - 7.0) / .5) * 6 if t >= 7.0 else 0
        e8 = ease((t - 9.2) / .9)
        out = ease((t - 12.2) / .6)
        mx_ = mcx + math.sin(t * 60) * shake - e8 * W * (.0 if L.port else .26) + math.sin(0) * 0
        my_ = mcy + (1 - clamp(e_in)) * H * .6 + e8 * H * .95 + out * H * .5
        # body
        f.rrect(mx_ + mw * .02, my_ + mh * .02, mw, mh, mw * .09, (20, 6, 40), .5)
        f.rrect(mx_, my_, mw, mh, mw * .09, (255, 70, 130), 1.0, outline=(255, 214, 90), ow=max(6, int(mw * .02)))
        f.rrect(mx_, my_ - mh * .38, mw * .78, mh * .17, mw * .05, (40, 12, 80), 1.0, outline=(255, 214, 90), ow=4)
        jp = win(t, 7.1, 9.4, .2)
        f.text('SURPRISE ME', mx_, my_ - mh * .38, mw * .095, YEL if int(t * 6) % 2 == 0 or jp else WHITE, 1, 'Boogaloo')
        for k in range(12):
            bx = mx_ - mw * .38 + k * mw * .76 / 11
            on = (int(t * 8) + k) % 3 == 0 or jp > 0
            f.circle(bx, my_ - mh * .27, mw * .016, (255, 240, 140) if on else (150, 90, 60), 1.0)
        # window
        wx, wy, ww_, wh_ = mx_, my_ + mh * .03, mw * .8, mh * .44
        f.rrect(wx, wy, ww_, wh_, mw * .05, (250, 244, 255), 1.0)
        for i in range(3):
            rx = wx + (i - 1) * cw * 1.12
            ang0 = reel_angle(i, t)
            lay = Image.new('RGBA', (int(cw * 1.2), int(wh_ * .96)), (0, 0, 0, 0))
            R = wh_ * .5
            items = []
            for j in range(n_cards):
                a = math.radians(j * step + ang0)
                items.append((math.cos(a), j, a))
            for cz, j, a in sorted(items):
                if cz <= .08:
                    continue
                g = games[j]
                if g not in sq:
                    sq[g] = square(g)
                hh = max(2, int(cw * cz))
                card = sq[g].resize((cw, hh), Image.BILINEAR)
                shade = Image.new('RGBA', card.size, (0, 0, 0, int(160 * (1 - cz))))
                card = card.copy()
                card.alpha_composite(shade)
                card.putalpha(ImageChops.multiply(card.getchannel('A'), sq[g].resize((cw, hh), Image.BILINEAR).getchannel('A')))
                y = lay.height / 2 + R * math.sin(a) * .95
                lay.alpha_composite(card, (int((lay.width - cw) / 2), int(y - hh / 2)))
            f.over(lay, rx, wy)
            f.rrect(rx, wy, cw * 1.15, wh_ * .95, cw * .1, (255, 255, 255), 0, outline=(210, 190, 240), ow=4)
        # payline
        f.img.paste((255, 60, 90), (int(wx - ww_ / 2), int(wy) - 2, int(wx + ww_ / 2), int(wy) + 2)) if t > 1.9 else None
        # lever
        lp = ease((t - 1.0) / .5) - ease((t - 1.6) / .5)
        lx = mx_ + mw * .56
        f.rrect(lx, my_ + mh * (.05 - lp * .0), mw * .035, mh * .30, mw * .018, (200, 200, 220), 1.0)
        f.circle(lx, my_ - mh * .13 + lp * mh * .22, mw * .055, (255, 60, 90), 1.0, outline=WHITE, ow=4)
        # jackpot
        if t >= 7.1:
            u = (t - 7.1)
            f.glow(mx_, wy, int(mw * .9), YEL, .5 * win(t, 7.1, 9.4, .2))
            f.text('JACKPOT!', mx_, my_ + mh * .36, mw * .14, YEL, win(t, 7.1, 9.6, .2), 'Boogaloo', scale=out_back(u / .4, 2.0))
            for x, sp, ph in coins:
                yy = ((u * H * .8 * sp) - H * .1 + ph * 20) % (H * 1.2) if u < 2.5 else -999
                if u < 2.4:
                    cx_ = x * W
                    wdt = max(3, abs(math.cos(u * 8 + ph)) * m * .02)
                    f.rrect(cx_, -H * .1 + u * H * .55 * sp + ph * 10, wdt * 2, m * .04, wdt, YEL, .95)
        if t < 5.0:
            f.text('FEELING LUCKY?' if t > 0.6 else '', W / 2, H * (.08 if L.port else .08), L.big * .95, WHITE, win(t, .6, 4.8, .3), 'Boogaloo')
        if 9.2 <= t < 12.8:
            put_device(f, dev, dev.face('04-home'), L.dx if not L.port else W / 2, (L.dy if not L.port else H * .45) + (1 - e8) * H * .5 + out * H * .5, yaw=lerp(60, -8, e8) + 8 * math.sin(t), pitch=3, alpha=e8 * (1 - out))
            if L.port:
                f.text('Can\'t decide?', W / 2, H * .14, L.big * .95, WHITE, win(t, 9.7, 12.4, .4), 'Boogaloo')
                f.text('"Surprise me" picks a game for you.', W / 2, H * .205, L.small * .85, MIST, win(t, 9.7, 12.4, .4), 'Medium')
            else:
                f.text('Can\'t decide?', W * .78 if False else W * .26, H * .42, L.big * 1.2, WHITE, win(t, 9.7, 12.4, .4), 'Boogaloo', spacing=.05) if False else None
                f.text('Can\'t decide?\nSurprise me.', W * .22, H * .45, L.big * 1.15, WHITE, win(t, 9.7, 12.4, .4), 'Boogaloo', spacing=.05)
                f.text('Picks a game you\'ve unlocked.', W * .22, H * .72, L.small, MIST, win(t, 9.7, 12.4, .4), 'Medium')
        if t >= 12.3:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (60, 20, 110, int(255 * clamp((t - 12.3) / .5)))))
            end_card(f, t - 12.5, L)
        return f.rgb()
    return 15.0, draw


def a_slot():
    tr = Track(15.0)
    tr.chip_beat(124, 0, 12.2, .6)
    for i in range(26):
        tr.tri(i * .484, [45, 45, 48, 43][(i // 4) % 4], .4, .45, 3.0)
    tr.chip_arp(0, 12.2, [72, 76, 79, 84, 79, 76], .121, .07, pan=-.5)
    tr.whoosh(.0, .6, .25)
    tr.jump(1.1, .2)
    tr.tick(1.0, .3)
    for i in range(36):
        t = 1.9 + i * .1
        if t < 7.0:
            tr.tick(t, .13)
    for i, t in enumerate((5.0, 6.0, 7.0)):
        tr.sample(t, SFX / 'place.wav', .7, pan=-.5 + i * .5)
        tr.impact(t, .25)
    tr.sample(7.1, SFX / 'win.wav', .8)
    tr.powerup(7.1, .28)
    for i in range(24):
        tr.coin(7.3 + i * .09, .14)
    tr.whoosh(9.1, .8, .3)
    tr.sample(9.5, SFX / 'unlock.wav', .5)
    tr.whoosh(12.3, .7, .3)
    tr.sample(12.7, SFX / 'win.wav', .6)
    return tr
