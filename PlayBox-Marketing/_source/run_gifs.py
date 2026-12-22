import math
import pathlib
import subprocess

import pb_a as A
import pb_b as B
from common import *

OUT = pathlib.Path.home() / 'Desktop/PlayBox-Marketing/gifs'
S = 540
FPS = 15


def g_icon():
    bg = gradient_angle(S, S, A.BG_HOT, 65)
    n = 8
    games = A.G12[:n]

    def draw(t):
        f = Frame(bg)
        f.rings(S / 2, S / 2, S * .3, WHITE, .4, t, 4, 1 / 4)
        items = []
        for i, g in enumerate(games):
            th = i * 2 * math.pi / n + 2 * math.pi * t / 6.0
            items.append((math.sin(th), g, S / 2 + S * .36 * math.cos(th), S / 2 + S * .1 * math.sin(th), th))
        for dz, g, x, y, th in sorted(items):
            if dz < 0:
                tl, _, _ = tilt_img(game_card(g, 120), -math.cos(th) * 30, 0)
                f.over(tl, x, y, .75, .65 + .35 * (dz + 1) / 2)
        lay = extrude(icon(210), 8, math.sin(math.radians(360 * t / 6)) * 1.3 + .01, .8, (150, 20, 80))
        tl, _, _ = tilt_img(lay, 360 * t / 6.0, -6)
        f.glow(S / 2, S / 2, 180, YEL, .4)
        f.over(tl, S / 2, S / 2 + math.sin(2 * math.pi * t / 3) * 6)
        for dz, g, x, y, th in sorted(items):
            if dz >= 0:
                tl, _, _ = tilt_img(game_card(g, 120), -math.cos(th) * 30, 0)
                f.over(tl, x, y, 1, .65 + .35 * (dz + 1) / 2)
        f.text('PlayBox', S / 2, S * .90, 56, WHITE, 1, 'Boogaloo')
        return f.rgb()
    return 6.0, draw


def g_dice():
    bg = gradient_angle(S, S, [(0, (20, 190, 220)), (.5, (60, 90, 220)), (1, (120, 40, 170))], 70)

    def draw(t):
        f = Frame(bg)
        u = t / 4.0
        f.shadow_ellipse(S / 2, S * .72, 190, 36, .35 - .1 * math.sin(2 * math.pi * u))
        draw_die = B.draw_die
        draw_die(f, S / 2, S * .46 - abs(math.sin(2 * math.pi * u)) * 24, 105, (360 * u, 360 * u * 2, 360 * u), 30)
        f.text('ROLL THE DICE!', S / 2, S * .90, 44, WHITE, 1, 'Boogaloo')
        return f.rgb()
    return 4.0, draw


def g_ring():
    bg = gradient(S, S, A.BG_NIGHT)
    n = 10
    games = (A.G12 + ['sudoku'])[:n]

    def draw(t):
        f = Frame(bg)
        f.glow(S / 2, S * .54, 250, HOTPINK, .35)
        items = []
        for i in range(n):
            a = math.radians(i * 360 / n) + 2 * math.pi * t / 8.0
            items.append((math.cos(a), i, a))
        for cz, i, a in sorted(items):
            d = (cz + 1) / 2
            x = S / 2 + S * .33 * math.sin(a)
            y = S * .5 - cz * S * .06
            tl, _, _ = tilt_img(game_card(games[i], 150), -math.degrees(a) * .9, 0)
            f.over(tl, x, y, clamp(.25 + .85 * d), .5 + .55 * d)
        f.text('PICK YOUR GAME', S / 2, S * .11, 42, WHITE, 1, 'Boogaloo', spacing=.12)
        f.text('30 games · one box', S / 2, S * .90, 30, MIST, 1, 'Medium')
        return f.rgb()
    return 8.0, draw


def g_c4():
    bg = gradient(S, S, [(0, (255, 170, 80)), (.55, (240, 70, 110)), (1, (100, 24, 120))])
    cell = 54
    bw, bh = cell * 8, cell * 7
    moves = [(0, 0), (1, 1), (0, 1), (1, 2), (0, 3), (1, 2), (0, 2), (1, 3), (0, 4), (1, 3), (0, 3)]
    hs = [0] * 7
    placed = []
    for i, (pl, c) in enumerate(moves):
        row = 5 - hs[c]
        hs[c] += 1
        placed.append((pl, c, row, .3 + i * .36))
    RED, YEL_ = (240, 50, 70), (255, 206, 50)
    board = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(board).rounded_rectangle([0, 0, bw - 1, bh - 1], cell * .3, fill=(34, 78, 220, 255), outline=(20, 50, 160, 255), width=4)
    holes = Image.new('L', board.size, 255)
    for c in range(7):
        for r in range(6):
            ImageDraw.Draw(holes).ellipse([cell * (c + 1) - cell * .4, cell * (r + 1) - cell * .4, cell * (c + 1) + cell * .4, cell * (r + 1) + cell * .4], fill=0)
    board.putalpha(ImageChops.multiply(board.getchannel('A'), holes))

    def disc(col):
        def fn(d, s):
            R = cell * .4 * s
            d.ellipse([0, 0, 2 * R, 2 * R], fill=col + (255,))
            d.ellipse([R * .3, R * .22, R * .85, R * .6], fill=(255, 255, 255, 70))
        return aa(cell * .8, cell * .8, fn, 2)
    dr_, dy_ = disc(RED), disc(YEL_)
    T = 5.4

    def draw(t):
        f = Frame(bg)
        flat = Image.new('RGBA', (bw, bh + cell), (0, 0, 0, 0))
        discs = Image.new('RGBA', flat.size, (0, 0, 0, 0))
        fade = 1 - clamp((t - 4.8) / .5)
        for pl, c, row, t0 in placed:
            if t < t0:
                continue
            u = clamp((t - t0) / .4)
            ty = cell + cell * (row + 1)
            y = ty - (1 - A.out_bounce_(u)) * (ty + cell)
            sp = dr_ if pl == 0 else dy_
            discs.alpha_composite(sp, (int(cell * (c + 1) - sp.width / 2), int(y - sp.height / 2)))
        discs.putalpha(discs.getchannel('A').point(lambda v: int(v * fade)))
        flat.alpha_composite(discs)
        flat.alpha_composite(board, (0, cell))
        tl, _, _ = tilt_img(flat, 14 * math.sin(2 * math.pi * t / T), -20)
        f.over(tl, S / 2, S * .5, 1, 1.0)
        f.text('DROP. BLOCK. WIN.', S / 2, S * .08, 38, WHITE, 1, 'Boogaloo')
        f.text('Connect Four', S / 2, S * .93, 30, WHITE, .95, 'Rubik')
        return f.rgb()
    return T, draw


def g_slot():
    bg = gradient(S, S, [(0, (30, 10, 70)), (.6, (120, 30, 140)), (1, (255, 110, 120))])
    games = ['tic_tac_toe', 'star_siege', 'reversi', 'tower_rise', 'air_hockey', 'neon_runner', 'memory_match', 'brick_breaker', 'sky_hopper']
    cw = 120
    T = 5.0
    sq = {}

    def square(g):
        if g not in sq:
            im = game_card(g, 180)
            c = im.crop((30, 0, 30 + im.height, im.height)).resize((cw, cw), Image.LANCZOS)
            c.putalpha(rounded_mask(c.size, 14))
            sq[g] = c
        return sq[g]

    def draw(t):
        f = Frame(bg)
        f.rrect(S / 2, S * .52, S * .86, S * .72, 40, (255, 70, 130), 1.0, outline=(255, 214, 90), ow=10)
        f.text('SURPRISE ME', S / 2, S * .17, 44, YEL, 1, 'Boogaloo')
        f.rrect(S / 2, S * .5, S * .76, S * .36, 22, (250, 244, 255))
        stops = [2.2, 2.8, 3.4]
        for i in range(3):
            rx = S / 2 + (i - 1) * (cw + 14)
            lay = Image.new('RGBA', (cw, int(S * .34)), (0, 0, 0, 0))
            if t < stops[i]:
                off = (t * 900 + i * 200) % (cw * len(games))
                for j, g in enumerate(games):
                    y = (j * cw - off) % (cw * len(games)) - cw
                    lay.alpha_composite(square(g), (0, int(y)))
            else:
                p = clamp((t - stops[i]) / .25)
                off = 1 * cw
                lay.alpha_composite(square('star_siege'), (0, int(lay.height / 2 - cw / 2 - (1 - out_back(p, 1.3)) * 30)))
            f.over(lay, rx, S * .5)
        f.img.paste((255, 60, 90), (int(S * .12), int(S * .5) - 2, int(S * .88), int(S * .5) + 2))
        if 3.4 <= t < 4.7:
            u = t - 3.4
            f.glow(S / 2, S * .5, 220, YEL, .5 * (.5 + .5 * math.sin(u * 14)))
            f.text('JACKPOT!', S / 2, S * .82, 54, YEL, 1, 'Boogaloo', scale=out_back(u / .3, 2.0))
            for k in range(18):
                x = (k * 61) % S
                y = (u * 380 * (.5 + (k % 5) * .15) + k * 30) % (S * 1.1) - 20
                f.rrect(x, y, 14, 22, 7, YEL, .95)
        return f.rgb()
    return T, draw


def g_star():
    bg = gradient(S, S, [(0, (110, 205, 255)), (.35, (200, 236, 255)), (.36, (130, 225, 150)), (1, (70, 190, 150))])
    T = 3.6
    pts = [(S * .5, S * .86), (S * .36, S * .62), (S * .62, S * .40), (S * .44, S * .18)]

    def draw(t):
        f = Frame(bg)
        for a, b in zip(pts, pts[1:]):
            ImageDraw.Draw(f.img).line([a, b], fill=(255, 190, 110, 255), width=58)
            ImageDraw.Draw(f.img).line([a, b], fill=(255, 244, 214, 255), width=44)
        cols = [CORAL, HOTPINK, (60, 140, 255), (255, 190, 40)]
        for k, (x, y) in enumerate(pts):
            f.circle(x, y, 34, cols[k], 1.0, outline=WHITE, ow=5)
            f.text(str(k + 1), x, y, 30, WHITE, 1, 'Boogaloo')
        seg = t / 1.0
        k = min(2, int(seg))
        u = clamp(seg - k)
        mx = lerp(pts[k][0], pts[k + 1][0], ease(u)) if seg < 3 else pts[3][0]
        my = lerp(pts[k][1], pts[k + 1][1], ease(u)) if seg < 3 else pts[3][1]
        hop = math.sin(math.pi * u) * 50 if seg < 3 else 0
        for kk in range(1, 4):
            if seg >= kk:
                tt = seg - kk
                for s_ in range(3):
                    ss = 17 * out_back(tt * 2 - s_ * .15, 2.0)
                    if ss > 1:
                        lay = Image.new('RGBA', (int(ss * 2.6), int(ss * 2.6)), (0, 0, 0, 0))
                        ImageDraw.Draw(lay).polygon(B.star_poly(ss * 1.3, ss * 1.3, ss), fill=YEL + (255,), outline=(255, 160, 20, 255))
                        f.over(lay, pts[kk][0] + (s_ - 1) * 38, pts[kk][1] - 56 - (s_ == 1) * 12)
        f.circle(mx, my - hop - 14, 24, CORAL, 1.0, outline=WHITE, ow=4)
        f.circle(mx - 8, my - hop - 18, 5, WHITE)
        f.circle(mx + 8, my - hop - 18, 5, WHITE)
        f.text('LEVEL UP!', S / 2, S * .07, 44, (60, 20, 110), 1, 'Boogaloo')
        return f.rgb()
    return T, draw


GIFS = [('01_box-orbit', g_icon), ('02_3d-dice', g_dice), ('03_card-carousel', g_ring), ('04_connect-four-3d', g_c4),
        ('05_slot-jackpot', g_slot), ('06_level-up-stars', g_star)]

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, fn in GIFS:
        dur, draw = fn()
        n = int(dur * FPS)
        path = OUT / f'PlayBox_{slug}.gif'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{S}x{S}', '-r', str(FPS), '-i', '-',
                              '-filter_complex', '[0:v]split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle',
                              '-loop', '0', str(path)], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(draw(i / FPS).tobytes())
        p.stdin.close()
        p.wait()
        print(path.name, f'{path.stat().st_size / 1e6:.2f} MB', flush=True)
