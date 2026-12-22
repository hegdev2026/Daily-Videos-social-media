"""PlayBox videos 1-5."""
from common import *
import pathlib, random
from audio import Track, hz

SFX = pathlib.Path('/home/subrahmanyahegde/Desktop/flutter_projects/subshegde/playbox-mini-games/playbox/assets/sfx')
NAMES = {'tic_tac_toe': 'Tic Tac Toe', 'connect_four': 'Connect Four', 'reversi': 'Reversi', 'air_hockey': 'Air Hockey',
         'star_siege': 'Star Siege', 'tower_rise': 'Tower Rise', 'neon_runner': 'Neon Runner', 'memory_match': 'Memory Match',
         'game_2048': '2048', 'sky_hopper': 'Sky Hopper', 'brick_breaker': 'Brick Breaker', 'sudoku': 'Sudoku',
         'tank_battle': 'Tank Battle', 'snake_arena': 'Snake Arena', 'mine_field': 'Mine Field', 'asteroid_dodger': 'Asteroid Dodger',
         'orbit_defense': 'Orbit Defense', 'pong': 'Paddle Battle', 'quiz_battle': 'Quiz Battle', 'maze_race': 'Maze Race'}
G12 = ['star_siege', 'connect_four', 'tower_rise', 'air_hockey', 'neon_runner', 'reversi', 'brick_breaker', 'memory_match',
       'sky_hopper', 'game_2048', 'tank_battle', 'orbit_defense']
BG_HOT = [(0, (56, 189, 248)), (.5, (3, 105, 161)), (1, (3, 8, 18))]
BG_NIGHT = [(0, NIGHT), (.55, (6, 36, 66)), (1, (3, 105, 161))]


def chips(f, items, cx, cy, size, a=1.0, gap=1.25, color=WHITE, fill=(255, 255, 255)):
    ws = [f.text_w(s, size, 'Rubik') + size * 1.6 for s in items]
    total = sum(ws) + size * .5 * (len(items) - 1)
    x = cx - total / 2
    for s, w in zip(items, ws):
        f.rrect(x + w / 2, cy, w, size * 1.9, size * .95, fill, .16 * a, outline=fill, ow=2)
        f.text(s, x + w / 2, cy, size, color, a, 'Rubik')
        x += w + size * .5


# ============================================================ 1. BOX BURST
def v_box(L):
    W, H = L.W, L.H
    dev = L.device(.52 if L.port else .76)
    bg = gradient_angle(W, H, BG_HOT, 65)
    m = min(W, H)
    cx, cy = W / 2, H * (.46 if L.port else .50)
    isz = int(m * .34)
    n = 10
    Rx = m * (.46 if L.port else .62)
    Ry = Rx * .30
    cw = int(m * .26)

    def draw(t):
        f = Frame(bg)
        f.rings(cx, cy, m * .36, WHITE, .35, t, 4, .28)
        e8 = ease((t - 8.0) / .9)
        f.text('Open the box.', W / 2, H * (.14 if L.port else .13), L.big * 1.3, WHITE, win(t, .3, 2.0), 'Boogaloo',
               dy=lerp(20, -6, clamp((t - .3) / 1.5)))
        f.text('30 games.\nOne box.', W / 2, H * (.88 if L.port else .5), L.big * (1.15 if L.port else 1.5), WHITE,
               win(t, 3.2, 7.8, .5) if L.port else 0, 'Boogaloo', spacing=.05)
        if not L.port:
            f.text('30 games.\nOne box.', W * .17, H * .5, L.big * 1.5, WHITE, win(t, 3.2, 7.8, .5), 'Boogaloo', spacing=.05)
        tt = t - 1.8
        # icon (centre; shrinks to the top when the phone arrives)
        ent = out_back(t / .9, 1.5)
        spin = 360 * ease((t - 1.5) / 1.0)
        icx = lerp(cx, W / 2 if L.port else W * .17, e8)
        icy = lerp(cy, H * .09 if L.port else H * .24, e8)
        isc = lerp(1.0, .40 if L.port else .5, e8)
        glow_a = (.5 + .3 * math.sin(t * 3)) * (1 - e8)
        f.glow(icx, icy, int(isz * 1.2 * isc), YEL, glow_a)

        def card_items():
            out = []
            if tt <= 0:
                return out
            for i, g in enumerate(G12[:n]):
                th = i * 2 * math.pi / n + tt * .5
                r = out_back(tt / 1.2, 1.1)
                rx, ry = Rx * r * (1 + e8 * .35), Ry * r * (1 + e8 * .6)
                x = cx + rx * math.cos(th)
                y = cy + ry * math.sin(th) - (1 - clamp(tt / 1.2)) * 0
                dz = math.sin(th)
                out.append((dz, g, x, y, th))
            return sorted(out)

        def draw_cards(front):
            for dz, g, x, y, th in card_items():
                if (dz >= 0) != front:
                    continue
                sc = (.62 + .38 * (dz + 1) / 2) * 1.0
                yaw = -math.cos(th) * 32
                tl, ox, oy = tilt_img(game_card(g, cw), yaw, 0)
                a = lerp(1.0, .4, e8) * clamp(tt / .25)
                f.over(tl, x, y, a, sc)
        draw_cards(False)
        lay = extrude(icon(isz), int(m * .014), math.sin(math.radians(spin + 20)) * 1.4 + .01, .8, (150, 20, 80))
        tl, _, _ = tilt_img(lay, spin + 14 * math.sin(t * 1.4), -8 + 4 * math.sin(t))
        f.over(tl, icx, icy + math.sin(t * 2.2) * 8, clamp(t / .4), ent * isc)
        draw_cards(True)
        if t >= 8.0 and t < 12.6:
            out = ease((t - 11.8) / .7)
            put_device(f, dev, dev.face_seq([(8.0, '04-home'), (10.0, '06-games-library')], t), L.dx, L.dy + (1 - e8) * H * .5 + out * H * .5,
                       yaw=lerp(-60, -10, e8) + 12 * math.sin((t - 8) * 1.0), pitch=4, alpha=(1 - out))
            if L.port:
                f.text('Play your way.', W / 2, H * .2, L.big * .95, WHITE, win(t, 8.6, 12.0, .4), 'Boogaloo')
                chips(f, ['Solo', 'Same device', 'Nearby'], W / 2, H * .27, L.small * .8, win(t, 8.8, 12.0, .4))
            else:
                f.text('Play\nyour way.', W * .27, H * .5, L.big * 1.3, WHITE, win(t, 8.6, 12.0, .4), 'Boogaloo', spacing=.05)
                chips(f, ['Solo', 'Same device', 'Nearby'], W * .27, H * .72, L.small * .75, win(t, 8.8, 12.0, .4))
        if t >= 12.2:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (3, 16, 32, int(255 * clamp((t - 12.2) / .5)))))
            end_card(f, t - 12.4, L)
        return f.rgb()
    return 15.0, draw


def a_box():
    tr = Track(15.0)
    tr.chip_beat(120, 1.8, 12.2, .7)
    tr.chip_arp(1.8, 12.2, [69, 72, 76, 81, 76, 72], .125, .09, pan=.5)
    for i in range(24):
        t = 1.8 + i * .5
        tr.tri(t, [45, 45, 48, 43][(i // 2) % 4] + 12, .45, .45, 3.0)
    tr.whoosh(.0, .8, .3)
    tr.impact(.3, .4)
    tr.powerup(1.5, .22)
    tr.explode(1.8, .45, .5)
    tr.whoosh(1.8, 1.2, .3)
    for i in range(10):
        tr.coin(2.0 + i * .08, .1)
    tr.whoosh(7.9, .8, .3)
    tr.sample(8.2, SFX / 'unlock.wav', .5)
    tr.pop(10.0, .4, 600)
    tr.whoosh(12.2, .7, .3)
    tr.sample(12.6, SFX / 'win.wav', .6)
    tr.chime(12.9, .2)
    return tr


# ============================================================ 2. 3D CARD CAROUSEL RING
def v_ring(L):
    W, H = L.W, L.H
    dev = L.device(.52 if L.port else .76)
    bg = gradient(W, H, BG_NIGHT)
    m = min(W, H)
    n = 12
    cw = int(m * (.42 if L.port else .27))
    R = W * (.34 if L.port else .30)
    cyy = H * (.48 if L.port else .52)

    def rot(t):
        return 42 * t + 20 * math.sin(t * .6) if t < 9 else 42 * 9 + 20 * math.sin(9 * .6) + 40 * (1 - math.exp(-(t - 9) * 2))

    def draw(t):
        f = Frame(bg)
        f.glow(W / 2, cyy + R * .12, int(R * 1.5), HOTPINK, .35)
        e = ease((t - 9.4) / .9)
        out = ease((t - 12.2) / .6)
        f.text('PICK YOUR GAME', W / 2, H * (.10 if L.port else .11), L.big * .85, WHITE, win(t, .3, 9.4, .4), 'Boogaloo', spacing=.15)
        # floor ring
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([W / 2 - R * 1.1, cyy + R * .30 - R * .22, W / 2 + R * 1.1, cyy + R * .30 + R * .22], outline=(255, 120, 190, 200), width=max(3, int(m * .006)))
        f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
        f.img.alpha_composite(lay)
        r0 = rot(t)
        items = []
        for i in range(n):
            a = math.radians(i * 30 + r0)
            items.append((math.cos(a), i, a))
        front = max(items)[1]
        ent = ease(t / 1.2)
        shrink = 1 - e * .35
        for cz, i, a in sorted(items):
            d = (cz + 1) / 2
            x = W / 2 + R * math.sin(a) * ent * (1 - e * .4)
            y = cyy - cz * R * .09 + (1 - ent) * H * .4
            sc = (.5 + .55 * d) * shrink
            tl, _, _ = tilt_img(game_card(G12[i], cw), -math.degrees(a) * .9 if abs(math.degrees(a) % 360 - 180) > 1 else 0, 0)
            al = clamp(.25 + .85 * d) * (1 - e * .65) * (1 - out)
            if i == front and t < 9.4:
                f.glow(x, y, int(cw * sc * .9), YEL, .35 * d)
            f.over(tl, x, y, al, sc)
        if t < 9.4:
            nm = NAMES.get(G12[front], '')
            f.rrect(W / 2, cyy + R * .62, m * .5, m * .095, m * .047, (255, 255, 255), .16, outline=WHITE, ow=2)
            f.text(nm, W / 2, cyy + R * .62, m * .045, WHITE, 1, 'Rubik')
        if 9.4 <= t < 13.0:
            put_device(f, dev, dev.face('06-games-library'), L.dx, L.dy + (1 - e) * H * .5 + out * H * .5, yaw=lerp(50, -8, e) + 6 * math.sin(t), pitch=3, alpha=e * (1 - out))
            L.caption(f, 'Search 30\ngames.', 'Board · Puzzle · Arcade · Party', win(t, 9.9, 12.5, .4))
        if t >= 12.4:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (3, 16, 32, int(255 * clamp((t - 12.4) / .5)))))
            end_card(f, t - 12.6, L)
        return f.rgb()
    return 15.0, draw


def a_ring():
    tr = Track(15.0)
    tr.chip_beat(112, 0, 12.4, .6)
    for i in range(28):
        t = i * .535
        tr.tri(t, [40, 40, 43, 38][(i // 4) % 4] + 12, .5, .5, 2.5)
    tr.chip_arp(1.0, 12.4, [64, 67, 71, 76, 71, 67], .134, .08, pan=-.5)
    tr.riser(0, 1.2, .25)
    for i in range(26):
        tr.tick(.6 + i * .5, .13)
    tr.whoosh(9.2, .8, .3)
    tr.sample(9.5, SFX / 'unlock.wav', .5)
    tr.whoosh(12.4, .6, .3)
    tr.sample(12.7, SFX / 'win.wav', .6)
    return tr


# ============================================================ 3. ARCADE CRT
def v_crt(L):
    W, H = L.W, L.H
    dev = L.device(.54 if L.port else .78)
    bg = gradient(W, H, [(0, (2, 4, 8)), (1, (6, 24, 44))])
    m = min(W, H)
    scan = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scan)
    for y in range(0, H, 4):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, 70), width=1)
    vig = vignette(W, H, .6)
    grid_games = ['star_siege', 'tower_rise', 'neon_runner', 'air_hockey', 'brick_breaker', 'sky_hopper']
    PX = 56

    def pix(name, w):
        im = game_card(name, PX).resize((int(w), int(w * 2 / 3)), Image.NEAREST)
        return im

    def hud(f, t):
        f.text('1UP', W * .08, H * .045, m * .03, (125, 211, 252), 1, 'Mono', anchor='l')
        f.text(f'{min(99999, int(t * 4210)):06d}', W * .08, H * .045 + m * .04, m * .03, WHITE, 1, 'Mono', anchor='l')
        f.text('HI-SCORE', W / 2, H * .045, m * .03, (255, 220, 80), 1, 'Mono')
        f.text('099999', W / 2, H * .045 + m * .04, m * .03, WHITE, 1, 'Mono')
        f.text('CREDIT 01' if t > 3.2 else 'CREDIT 00', W * .92, H * .045, m * .03, (90, 230, 255), 1, 'Mono', anchor='r')

    def draw(t):
        f = Frame(bg)
        # perspective floor grid
        hor = H * .66
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        sp = (t * .5) % 1.0
        for i in range(14):
            z = (i + 1 - sp) / 14.0
            y = hor + (H - hor) * z ** 2
            d.line([(0, y), (W, y)], fill=(90, 230, 255, int(150 * z)), width=2)
        for k in range(-12, 13):
            d.line([(W / 2 + k * W * .01, hor), (W / 2 + k * W * .16, H)], fill=(90, 230, 255, 110), width=2)
        f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
        f.img.alpha_composite(lay)
        hud(f, t)
        # INSERT COIN
        if t < 4.6:
            blink = 1.0 if int(t * 2.4) % 2 == 0 or t > 3.1 else .15
            f.glow(W / 2, H * .45, int(m * .5), (56, 189, 248), .25 * blink)
            f.text('INSERT COIN' if t < 3.2 else 'PLAYER 1\nREADY!', W / 2, H * .42, m * (.12 if L.port else .11), (255, 230, 90), blink if t < 3.2 else 1, 'Mono', spacing=.2,
                   scale=1 + (.05 * math.sin(t * 14) if t > 3.2 else 0))
            if t < 3.3:
                u = clamp((t - .9) / 1.1)
                cyc = lerp(-m * .05, H * .66, u * u) if u < 1 else H * .66
                if u < 1:
                    f.circle(W / 2, cyc, m * .045, YEL, 1.0, outline=(200, 140, 20), ow=6)
                    f.text('$', W / 2, cyc, m * .05, (200, 140, 20), 1, 'Mono')
                else:
                    f.rrect(W / 2, H * .68, m * .22, m * .03, m * .015, (255, 220, 80), clamp(1 - (t - 2.0) / .6))
        # level select grid
        if 4.4 <= t < 9.3:
            a = win(t, 4.4, 9.3, .35)
            cols = 3 if L.port else 3
            gw = m * (.30 if L.port else .24)
            for i, g in enumerate(grid_games):
                r, c = divmod(i, cols)
                x = W / 2 + (c - 1) * gw * 1.18
                y = H * (.30 if L.port else .38) + r * gw * .82 + (0 if L.port else 0)
                sel = int((t - 4.6) / .55) % 6 if t < 8.2 else 4
                s = pix(g, gw)
                ya = (1 - clamp((t - 4.4 - i * .06) / .3)) * 40
                if i == sel:
                    f.rrect(x, y + ya, gw * 1.1, gw * .78, 6, (255, 230, 90), a * (.7 + .3 * math.sin(t * 20)))
                f.over(s, x, y + ya, a * (1.0 if i == sel else .75))
            f.text('SELECT GAME', W / 2, H * (.17 if L.port else .15), m * .06, (90, 230, 255), a, 'Mono', spacing=.2)
            f.text('> ' + NAMES[grid_games[int((t - 4.6) / .55) % 6 if t < 8.2 else 4]].upper(), W / 2, H * (.80 if L.port else .83), m * .05, WHITE, a, 'Mono')
        if 9.0 <= t < 12.6:
            e = ease((t - 9.0) / .8)
            out = ease((t - 12.0) / .6)
            f.glow(L.dx, L.dy, int(dev.h * .75), (56, 189, 248), .35 * e)
            put_device(f, dev, dev.face_seq([(9.0, '10-play-star-siege'), (10.8, '12-play-connect-four')], t), L.dx, L.dy + (1 - e) * H * .5 + out * H * .5,
                       yaw=lerp(-70, 0, e) + 12 * math.sin(t * 1.3), pitch=3, alpha=e * (1 - out))
            L.caption(f, '30 GAMES\n1 BOX', 'PRESS START', win(t, 9.5, 12.4, .35), (255, 230, 90), (90, 230, 255))
        # crt look
        f.img.alpha_composite(scan)
        f.img.alpha_composite(vig)
        if t >= 12.4:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (2, 4, 10, int(255 * clamp((t - 12.4) / .4)))))
            end_card(f, t - 12.6, L, accent=(56, 189, 248))
            f.img.alpha_composite(scan)
        return f.rgb()
    return 15.0, draw


def a_crt():
    tr = Track(15.0)
    tr.chip_arp(0, 3.0, [57, 60, 64, 69], .125, .07)
    tr.coin(1.9, .35)
    tr.sample(3.2, SFX / 'go.wav', .6)
    tr.powerup(3.3, .25)
    tr.chip_beat(140, 3.5, 12.4, .8)
    for i in range(36):
        t = 3.5 + i * .2143
        if t < 12.3:
            tr.square(t, [57, 57, 60, 55][(i // 4) % 4] - 12 + (12 if i % 2 else 0), .18, .22, .5, 4.0)
    tr.chip_arp(3.5, 12.3, [76, 79, 83, 88, 83, 79, 84, 88], .107, .08, pan=.6)
    for i in range(9):
        tr.sample(4.6 + i * .55, SFX / 'tap.wav', .5) if 4.6 + i * .55 < 8.3 else None
    tr.sample(8.3, SFX / 'unlock.wav', .5)
    tr.laser(9.2, .15); tr.laser(9.6, .15); tr.explode(10.1, .3, .4)
    tr.sample(12.6, SFX / 'win.wav', .6)
    return tr


# ============================================================ 4. TOWER STACK (isometric)
def v_tower(L):
    W, H = L.W, L.H
    dev = L.device(.50 if L.port else .74)
    m = min(W, H)
    bg = gradient(W, H, [(0, (2, 6, 14)), (.5, (7, 89, 133)), (1, (56, 189, 248))])
    s = m * .30
    cxm = W / 2 if L.port else W * .66
    base_y = H * (.78 if L.port else .78)
    lh = s * .17
    layers = 14
    t0s = [1.0 + i * .78 for i in range(layers)]
    sk = random.Random(4)
    rest = [(.0)] + [sk.choice([0, 0, .06, -.08, 0, .05]) for _ in range(layers)]
    cols = [mix((14, 165, 233), (186, 230, 253), i / layers) for i in range(layers)]
    sk2 = random.Random(11)
    city = [(sk2.uniform(0, 1), sk2.uniform(.05, .22), sk2.uniform(.04, .09)) for _ in range(26)]

    def iso(x, y, z):
        return (cxm + (x - y) * s * .5 * .866 * 2 * .5, base_y + (x + y) * s * .25 - z)

    def slab(f, x, y, w, d, z, h, col, alpha=1.0):
        top = tuple(min(255, int(c * 1.2 + 25)) for c in col)
        left = col
        right = tuple(int(c * .7) for c in col)
        A, B, C, D = iso(x, y, z + h), iso(x + w, y, z + h), iso(x + w, y + d, z + h), iso(x, y + d, z + h)
        c_, d_, b_ = iso(x + w, y + d, z), iso(x, y + d, z), iso(x + w, y, z)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(lay)
        dr.polygon([D, C, c_, d_], fill=left + (255,))
        dr.polygon([B, C, c_, b_], fill=right + (255,))
        dr.polygon([A, B, C, D], fill=top + (255,))
        f.img.alpha_composite(lay)

    def draw(t):
        f = Frame(bg)
        n_done = sum(1 for x in t0s if t >= x + .35)
        cam = max(0, n_done - 5) * lh
        cam_s = cam
        # smooth camera
        tgt = 0.0
        for i, x in enumerate(t0s):
            if i >= 5:
                tgt += lh * ease((t - x - .3) / .5)
        cam_s = tgt
        for k, (px, hh, ww) in enumerate(city):
            bx = px * W
            bh = hh * H * (1 + .0)
            f.img.paste((6, 26, 48), (int(bx), int(H - bh + cam_s * .15), int(bx + ww * W), H))
        # title
        f.text('STACK.\nTAP.\nCLIMB.' if not L.port else 'STACK. TAP. CLIMB.', W * .27 if not L.port else W / 2, H * (.45 if not L.port else .09), L.big * (1.5 if not L.port else .85), WHITE,
               win(t, .3, 10.6, .5), 'Boogaloo', spacing=.05)
        tw = 1.0
        cur = 0
        for i in range(layers):
            if t < t0s[i] - 1.5:
                break
            drop_t = t0s[i]
            z = i * lh
            off = rest[i] * s
            w0 = 1.0
            if t >= drop_t:
                u = clamp((t - drop_t) / .22)
                sq = 1 - .25 * math.sin(math.pi * clamp((t - drop_t - .2) / .3)) * (1 if t > drop_t + .2 else 0)
                slab(f, 0 + off / s, 0, 1.0, 1.0, z - cam_s, lh * sq, cols[i])
            else:
                # swinging in
                u = (drop_t - t)
                sw = math.sin(t * 5.2) * 1.4 * clamp(u / .7)
                fall = max(0, 1 - clamp(u / .0001)) * 0
                slab(f, sw, 0, 1.0, 1.0, z - cam_s + clamp(u / 1.5) * lh * 6 * 0 + lh * 0, lh, cols[i], 1.0)
        # perfect pops
        for i in range(layers):
            if 0 <= t - t0s[i] < .8:
                u = (t - t0s[i]) / .8
                px, py = iso(.5, .5, i * lh - cam_s + lh)
                f.text('PERFECT!' if i % 3 != 2 else 'COMBO x2', px + s * .5, py - s * .25 - u * 60, m * .05, YEL, 1 - u, 'Boogaloo', scale=out_back(u * 3, 1.5))
        f.text(f'{n_done:02d}', W * .93, H * .06, m * .09, WHITE, win(t, .5, 10.6, .3), 'Boogaloo', anchor='r')
        f.text('HEIGHT', W * .93, H * .06 + m * .075, m * .025, MIST, win(t, .5, 10.6, .3), 'Rubik', anchor='r', spacing=.3)
        if 10.4 <= t < 13.2:
            e = ease((t - 10.4) / .8)
            out = ease((t - 12.6) / .6)
            put_device(f, dev, dev.face('04-home'), L.dx, L.dy + (1 - e) * H * .5 + out * H * .5, yaw=lerp(60, -10, e), pitch=3, alpha=e * (1 - out))
            L.caption(f, '+29 more\ngames.', 'All in one box.', win(t, 10.8, 13.0, .4))
        if t >= 12.9:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (3, 16, 32, int(255 * clamp((t - 12.9) / .5)))))
            end_card(f, t - 13.1, L)
        return f.rgb()
    return 15.5, draw


def a_tower():
    tr = Track(15.5)
    tr.chip_beat(100, 0, 13, .55)
    for i in range(34):
        t = i * .6
        tr.tri(t, [45, 45, 41, 43][(i // 4) % 4] + 12, .5, .45, 2.5)
    tr.chip_arp(1.0, 13, [69, 72, 76, 72, 74, 77, 81, 77], .15, .07, pan=-.4)
    for i in range(14):
        t = 1.0 + i * .78 + .02
        tr.sample(t, SFX / 'place.wav', .55, pan=-.3 + (i % 5) * .15)
        tr.square(t + .02, 72 + i, .09, .12, .25, 5)
        if i % 3 == 2:
            tr.coin(t + .1, .2)
    tr.whoosh(10.3, .8, .3)
    tr.sample(10.6, SFX / 'unlock.wav', .5)
    tr.whoosh(12.9, .7, .3)
    tr.sample(13.3, SFX / 'win.wav', .6)
    return tr


# ============================================================ 5. CONNECT FOUR 3D
def v_c4(L):
    W, H = L.W, L.H
    dev = L.device(.46 if L.port else .74)
    m = min(W, H)
    bg = gradient(W, H, [(0, (56, 189, 248)), (.55, (3, 105, 161)), (1, (3, 8, 18))])
    cell = int(m * (.105 if L.port else .095))
    bw, bh = cell * 7 + cell, cell * 6 + cell
    moves = [(0, 0), (1, 1), (0, 1), (1, 2), (0, 3), (1, 2), (0, 2), (1, 3), (0, 4), (1, 3), (0, 3)]
    heights = [0] * 7
    placed = []
    for i, (pl, col) in enumerate(moves):
        row = 5 - heights[col]
        heights[col] += 1
        placed.append((pl, col, row, 1.1 + i * .62))
    win_cells = [(0, 5), (1, 4), (2, 3), (3, 2)]
    RED, YELLOW = (240, 50, 70), (255, 206, 50)
    board = Image.new('RGBA', (int(bw), int(bh)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(board)
    bd.rounded_rectangle([0, 0, bw - 1, bh - 1], cell * .3, fill=(34, 78, 220, 255), outline=(20, 50, 160, 255), width=5)
    holes = Image.new('L', board.size, 255)
    hd = ImageDraw.Draw(holes)
    for c in range(7):
        for r in range(6):
            cx_, cy_ = cell * (c + 1), cell * (r + 1)
            hd.ellipse([cx_ - cell * .4, cy_ - cell * .4, cx_ + cell * .4, cy_ + cell * .4], fill=0)
    board.putalpha(ImageChops.multiply(board.getchannel('A'), holes))
    rim = Image.new('RGBA', board.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    for c in range(7):
        for r in range(6):
            cx_, cy_ = cell * (c + 1), cell * (r + 1)
            rd.ellipse([cx_ - cell * .4, cy_ - cell * .4, cx_ + cell * .4, cy_ + cell * .4], outline=(18, 44, 150, 255), width=4)
    board.alpha_composite(rim)

    def disc(col, r):
        def fn(d, s):
            R = r * s
            d.ellipse([0, 0, 2 * R, 2 * R], fill=col + (255,))
            d.ellipse([R * .22, R * .22, 2 * R - R * .22, 2 * R - R * .22], outline=tuple(int(c * .78) for c in col) + (255,), width=int(R * .12))
            d.ellipse([R * .35, R * .25, R * .85, R * .6], fill=(255, 255, 255, 70))
        return aa(2 * r, 2 * r, fn, 2)
    dr_, dy_ = disc(RED, cell * .4), disc(YELLOW, cell * .4)

    def draw(t):
        f = Frame(bg)
        f.glow(W / 2, H * .5, int(m * .7), YEL, .18)
        flat = Image.new('RGBA', (int(bw), int(bh + cell * 1.4)), (0, 0, 0, 0))
        discs = Image.new('RGBA', flat.size, (0, 0, 0, 0))
        oy = cell * 1.4
        for pl, col, row, t0 in placed:
            u = clamp((t - t0) / .55)
            if t < t0 - .05:
                continue
            ty = oy + cell * (row + 1)
            y = ty - (1 - out_bounce_(u)) * (ty + cell)
            sp = dr_ if pl == 0 else dy_
            discs.alpha_composite(sp, (int(cell * (col + 1) - sp.width / 2), int(y - sp.height / 2)))
        flat.alpha_composite(discs)
        flat.alpha_composite(board, (0, int(oy)))
        # win highlight
        tw = placed[-1][3] + .6
        if t > tw:
            for c, r in win_cells:
                p = .5 + .5 * math.sin((t - tw) * 8)
                gl = Image.new('RGBA', flat.size, (0, 0, 0, 0))
                ImageDraw.Draw(gl).ellipse([cell * (c + 1) - cell * .48, oy + cell * (r + 1) - cell * .48, cell * (c + 1) + cell * .48, oy + cell * (r + 1) + cell * .48],
                                           outline=(255, 255, 255, int(255 * p)), width=8)
                flat.alpha_composite(gl)
        ent = ease(t / 1.0)
        yaw = 16 * math.sin(t * .7)
        pitch = -20 + 4 * math.sin(t * .9)
        lay = extrude(flat, int(cell * .16), 0.0, .9, (14, 30, 110)) if False else flat
        tl, ox, oy2 = tilt_img(lay, yaw, pitch)
        px, py = (W / 2, H * (.50 if L.port else .5)) if t < 9.6 else (W / 2, H * .5)
        e2 = ease((t - 9.2) / .9)
        px = lerp(px, W * (.5 if L.port else .26), e2)
        py = lerp(py, H * (.30 if L.port else .5), e2)
        sc = lerp(1.0, .55 if L.port else .62, e2)
        f.shadow_ellipse(px, py + tl.height * sc * .48, tl.width * sc * .8, tl.height * sc * .07, .35 * ent)
        f.over(tl, px, py + (1 - ent) * 60, ent * (1 - ease((t - 9.3) / .6)), sc)
        f.text('DROP. BLOCK. WIN.', W / 2, H * (.09 if L.port else .1), L.big * .95, WHITE, win(t, .3, 9.0, .4), 'Boogaloo') if (L.port or True) else None
        if tw + .1 < t < 9.4:
            a = out_back((t - tw) / .4)
            f.text('FOUR IN A ROW!', W / 2, H * (.88 if L.port else .88), L.big * 1.0, YEL, clamp(a), 'Boogaloo', scale=clamp(a))
            # confetti
            rr = random.Random(5)
            for k in range(60):
                x0, sp, ph = rr.uniform(0, W), rr.uniform(.4, 1.0), rr.uniform(0, 6)
                y = ((t - tw) * H * .5 * sp + k * 40) % (H * 1.1) - H * .05
                col = [RED, YELLOW, CYAN, WHITE, LIME][k % 5]
                lay2 = Image.new('RGBA', (16, 10), col + (255,))
                f.over(lay2, x0 + 30 * math.sin(t * 3 + ph), y, .95, 1, rot=t * 200 * sp + k * 40)
        if t >= 9.3 and t < 13.4:
            e = ease((t - 9.3) / .9)
            out = ease((t - 12.8) / .6)
            put_device(f, dev, dev.face('12-play-connect-four'), L.dx, L.dy + (1 - e) * H * .5 + out * H * .5, yaw=lerp(-60, -10, e) + 6 * math.sin(t), pitch=3, alpha=e * (1 - out))
            if L.port:
                f.text('Solo, same device\nor nearby.', W / 2, H * .83, L.big * .65, WHITE, win(t, 9.9, 12.8, .4), 'Boogaloo', spacing=.05) if False else None
            L.caption(f, 'Play vs AI\nor a friend.', 'Easy · Medium · Hard', win(t, 9.9, 12.8, .4)) if not L.port else f.text('Play vs AI or a friend.', W / 2, H * .88, L.big * .6, WHITE, win(t, 9.9, 12.8, .4), 'Boogaloo')
        if t >= 13.0:
            f.img.alpha_composite(Image.new('RGBA', (W, H), (3, 16, 32, int(255 * clamp((t - 13.0) / .5)))))
            end_card(f, t - 13.2, L)
        return f.rgb()
    return 15.5, draw


def out_bounce_(t):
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


def a_c4():
    tr = Track(15.5)
    tr.chip_beat(116, 0, 13.0, .5)
    for i in range(30):
        tr.tri(i * .517, [48, 48, 43, 45][(i // 4) % 4], .45, .45, 2.5)
    tr.chip_arp(.5, 13, [72, 76, 79, 76, 74, 77, 81, 77], .129, .07, pan=.5)
    for i in range(11):
        t = 1.1 + i * .62 + .3
        tr.sample(t, SFX / 'drop.wav', .55, pan=-.3 + (i % 2) * .6)
    tw = 1.1 + 10 * .62 + .6
    tr.sample(tw, SFX / 'win.wav', .7)
    tr.powerup(tw, .25)
    for i in range(8):
        tr.coin(tw + .3 + i * .15, .12)
    tr.whoosh(9.1, .8, .3)
    tr.sample(9.6, SFX / 'unlock.wav', .5)
    tr.whoosh(13.0, .7, .3)
    tr.sample(13.4, SFX / 'win.wav', .6)
    return tr
