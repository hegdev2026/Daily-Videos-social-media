import pathlib

import pb_a as A
import pb_b as B
from common import *

OUT = pathlib.Path.home() / 'Desktop/PlayBox-Marketing/images'
SIZES = {'square-1080x1080': (1080, 1080), 'portrait-4x5-1080x1350': (1080, 1350), 'story-9x16-1080x1920': (1080, 1920),
         'landscape-16x9-1920x1080': (1920, 1080)}
GRID = ['star_siege', 'connect_four', 'tower_rise', 'air_hockey', 'neon_runner', 'reversi', 'brick_breaker', 'memory_match', 'sky_hopper',
        'game_2048', 'tank_battle', 'orbit_defense', 'snake_arena', 'sudoku', 'asteroid_dodger', 'mine_field', 'quiz_battle', 'maze_race',
        'tic_tac_toe', 'pong']


def d_wall(L):
    W, H = L.W, L.H
    m = min(W, H)
    bg = gradient_angle(W, H, BG_HOT_, 65)

    def draw():
        f = Frame(bg)
        f.rings(W / 2, H * .55, m * .5, WHITE, .3, 1, 4)
        cols, rows = (4, 5) if L.port else (5, 4)
        cw = 300
        gap = 36
        flat = Image.new('RGBA', (cols * (cw + gap), rows * (int(cw * 2 / 3) + gap)), (0, 0, 0, 0))
        for i, g in enumerate(GRID[:cols * rows]):
            r, c = divmod(i, cols)
            flat.alpha_composite(game_card(g, cw), (c * (cw + gap) + gap // 2, r * (int(cw * 2 / 3) + gap) + gap // 2))
        tl, ox, oy = tilt_img(flat, -22 if not L.port else -16, -34 if L.port else -30)
        k = min((W * (.98 if L.port else .62)) / tl.width, (H * (.62 if L.port else .9)) / tl.height)
        f.shadow_ellipse(W / 2 if L.port else W * .68, H * (.74 if L.port else .86), tl.width * k * .7, 30, .0)
        if L.port:
            f.over(tl, W / 2, H * .60, 1, k)
            f.text('30 games.\nOne box.', W / 2, H * .14, L.big * 1.3, WHITE, 1, 'Boogaloo', spacing=.05)
            f.text('Board · Puzzle · Arcade · Party', W / 2, H * (.27 if H >= W * 1.3 else .315), L.small, WHITE, .9, 'Medium')
        else:
            f.over(tl, W * .68, H * .52, 1, k)
            f.text('30 games.\nOne box.', W * .24, H * .42, L.big * 1.5, WHITE, 1, 'Boogaloo', spacing=.05)
            f.text('Board · Puzzle · Arcade · Party', W * .24, H * .68, L.small, WHITE, .9, 'Medium')
        f.over(icon(m * .14), W * .1 if L.port else W * .08, H * .06 if L.port else H * .1)
        return f.rgb()
    return draw


BG_HOT_ = A.BG_HOT


def d_trio(L):
    W, H = L.W, L.H
    dev = L.device(.46 if L.port else .68)
    bg = gradient(W, H, BG_NIGHT_)
    cy = H * (.52 if L.port else .55)
    floor = cy + dev.h / 2 + dev.h * .02
    sp = W * (.30 if L.port else .21)

    def draw():
        f = Frame(bg)
        f.glow(W / 2, cy, int(min(W, H) * .8), HOTPINK, .35)
        for o, nm, yaw, sc in ((-1, '06-games-library', 34, .86), (1, '14-nearby', -34, .86), (0, '04-home', 0, 1.0)):
            put_device(f, dev, dev.face(nm), W / 2 + o * sp, cy, yaw=yaw, pitch=4, scale=sc, floor=floor, refl=True)
        f.text('Solo. Same device. Nearby.', W / 2, H * (.11 if L.port else .11), L.big * (.8 if L.port else .7), WHITE, 1, 'Boogaloo')
        f.text('Play your way. No sign-up, no internet.', W / 2, H * (.11 if L.port else .11) + L.big * .62, L.small * .85, MIST, 1, 'Medium')
        f.text('PlayBox', W / 2, H * .93, L.big * .6, WHITE, .95, 'Boogaloo')
        return f.rgb()
    return draw


BG_NIGHT_ = A.BG_NIGHT


def d_cta(L):
    W, H = L.W, L.H
    m = min(W, H)
    bg = gradient_angle(W, H, BG_HOT_, 60)

    def draw():
        f = Frame(bg)
        f.rings(W / 2 if L.port else W * .3, H * .38 if L.port else H * .5, m * .45, WHITE, .5, 1.3)
        cx = W / 2 if L.port else W * .3
        cy = H * .30 if L.port else H * .5
        f.glow(cx, cy, int(m * .6), YEL, .5)
        f.over(icon(m * (.34 if L.port else .40)), cx, cy, rot=-6)
        tx = W / 2 if L.port else W * .68
        if L.port:
            f.text('PlayBox', tx, H * .52, m * .15, WHITE, 1, 'Boogaloo')
            f.text('30 games. One box.', tx, H * .52 + m * .13, m * .05, WHITE, .95, 'Medium')
            y = max(H * .66, H * .52 + m * .13 + m * .1)
        else:
            f.text('PlayBox', tx, H * .3, m * .15, WHITE, 1, 'Boogaloo')
            f.text('30 games. One box.', tx, H * .3 + m * .13, m * .05, WHITE, .95, 'Medium')
            y = H * .52
        for i, s in enumerate(['Offline', 'No sign-up', 'Nearby play']):
            f.rrect(tx + (i - 1) * m * .32, y, m * .29, m * .075, m * .037, WHITE, .18, outline=WHITE, ow=2)
            f.text(s, tx + (i - 1) * m * .32, y, m * .031, WHITE, 1, 'Rubik')
        by = y + m * .17
        f.rrect(tx, by + m * .008, m * .62, m * .105, m * .052, (150, 20, 70), .7)
        f.rrect(tx, by, m * .62, m * .105, m * .052, (255, 190, 40))
        f.text('Free on Android', tx, by, m * .045, (90, 20, 50), 1, 'Rubik')
        return f.rgb()
    return draw


STILLS = [
    ('01_box-burst', A.v_box, 6.0), ('02_3d-card-carousel', A.v_ring, 6.4), ('03_arcade-crt', A.v_crt, 6.8),
    ('04_isometric-tower', A.v_tower, 9.4), ('05_connect-four-3d', A.v_c4, 8.6), ('06_3d-dice', B.v_dice, 6.4),
    ('07_neon-runner', B.v_run, 7.6), ('08_nearby-battle', B.v_vs, 9.6), ('09_level-road', B.v_road, 7.0), ('10_slot-machine', B.v_slot, 8.0),
]
CUSTOM = [('11_game-wall-3d', d_wall), ('12_play-your-way', d_trio), ('13_download-card', d_cta)]

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for sizename, (W, H) in SIZES.items():
        d = OUT / sizename
        d.mkdir(exist_ok=True)
        for slug, fn, t in STILLS:
            fn(Lay(W, H, 'phone'))[1](t).save(d / f'PlayBox_{slug}_{sizename}.jpg', quality=88, optimize=True, subsampling=0)
        for slug, fn in CUSTOM:
            fn(Lay(W, H, 'phone'))().save(d / f'PlayBox_{slug}_{sizename}.jpg', quality=88, optimize=True, subsampling=0)
        print(sizename, flush=True)
