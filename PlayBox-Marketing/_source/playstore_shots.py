import pathlib
import pb_a as A
from common import *
import lib
SHOT_DIR = lib.SHOTS

OUT = pathlib.Path('/home/subrahmanyahegde/Desktop/flutter_projects/subshegde/playbox-mini-games/playbox/store/google-play/screenshots')
SIZES = {'phone': (1080, 1920), 'tablet-7': (1200, 1920), 'tablet-10': (1600, 2560)}
PAGES = [
    ('01_home', '04-home', 'Ready for a\nquick game?', '30 games · offline · no sign-up', [(255, 150, 90), HOTPINK, (110, 30, 150)], ['star_siege', 'connect_four', 'tower_rise']),
    ('02_games', '06-games-library', '30 games,\none box.', 'Board · puzzle · arcade · party', [NIGHT, (70, 20, 110), (190, 40, 120)], ['reversi', 'neon_runner', 'memory_match']),
    ('03_arcade', '07-games-arcade', 'PlayBox\nArcade', 'Action games with 100 levels each', [(20, 160, 200), (50, 90, 210), (100, 40, 170)], ['brick_breaker', 'sky_hopper', 'orbit_defense']),
    ('04_star_siege', '10-play-star-siege', 'Arcade action,\nfully offline.', 'Hold the line against ten waves', [(8, 6, 30), (40, 16, 90), (150, 34, 120)], ['asteroid_dodger', 'star_siege', 'neon_runner']),
    ('05_air_hockey', '11-play-air-hockey', 'Duel a friend\non one phone.', 'Split controls · or play the AI', [(30, 190, 220), (40, 110, 230), (90, 50, 190)], ['air_hockey', 'pong', 'tank_battle']),
    ('06_connect_four', '12-play-connect-four', 'Beat the AI.\nEasy to Hard.', 'Real strategy, not random moves', [(255, 170, 80), (240, 70, 110), (100, 24, 120)], ['connect_four', 'reversi', 'tic_tac_toe']),
    ('07_nearby', '14-nearby', 'Play nearby.\nNo internet.', 'Same Wi-Fi or hotspot · no account', [(150, 50, 200), HOTPINK, (255, 130, 90)], ['memory_match', 'dots_boxes', 'rock_paper_scissors']),
    ('08_themes', '17-home-dark', 'Six themes.\nOne tap.', 'Light, black, lavender, forest, sky', [(10, 6, 22), (34, 14, 70), (90, 26, 110)], ['sudoku', 'game_2048', 'maze_race']),
]


def tablet_screen(name, sw, sh):
    """The phone capture, fitted to the tablet screen height, centred; the sides continue the app's own edge colours."""
    im = Image.open(SHOT_DIR / f'{name}.png').convert('RGB')
    cw = int(sh * im.width / im.height)
    im = im.resize((cw, sh), Image.LANCZOS)
    out = Image.new('RGB', (sw, sh))
    left = im.crop((0, 0, 2, sh)).resize((sw, sh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(24))
    right = im.crop((cw - 2, 0, cw, sh)).resize((sw, sh), Image.BILINEAR).filter(ImageFilter.GaussianBlur(24))
    x0 = (sw - cw) // 2
    out.paste(left, (0, 0))
    out.paste(right.crop((x0 + cw, 0, sw, sh)), (x0 + cw, 0))
    out.paste(im, (x0, 0))
    return out


def render(W, H, shot, name_='phone'):
    slug, screen, head, sub, stops, cards = shot
    u = W / 1080.0
    bg = gradient_angle(W, H, [(0, stops[0]), (.5, stops[1]), (1, stops[2])], 70)
    f = Frame(bg)
    f.rings(W * .8, H * .62, min(W, H) * .5, WHITE, .22, 1.0, 4)
    f.glow(W / 2, H * .66, int(W * .6), WHITE, .12)
    tablet = name_ != 'phone'
    dev = Device('tablet' if tablet else 'phone', int(H * (.60 if tablet else .655)))
    if tablet:
        dev._screens[screen] = tablet_screen(screen, dev.sw, dev.sh)
    cy = H * .665
    # decorative 3D game cards behind the phone
    for i, g in enumerate(cards):
        c = game_card(g, int(W * .30))
        tl, _, _ = tilt_img(c, [28, -26, 30][i], 6)
        pos = [(.16, .50), (.86, .42), (.14, .83)][i]
        f.over(tl, W * pos[0], H * pos[1], .9, 1.0, rot=[-8, 7, 6][i])
    put_device(f, dev, dev.face(screen), W / 2, cy, yaw=-13, pitch=3, floor=cy + dev.h / 2 + dev.h * .015)
    f.text(head, W / 2, H * .125, 116 * u, WHITE, 1, 'Boogaloo', spacing=.02)
    f.text(sub, W / 2, H * .125 + 150 * u + (60 * u), 40 * u, (255, 255, 255), .92, 'Medium')
    return f.rgb()


if __name__ == '__main__':
    for name, (W, H) in SIZES.items():
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        if name == 'phone' and 'phone' not in __import__('sys').argv:
            continue
        for shot in PAGES:
            render(W, H, shot, name).save(d / f'{shot[0]}.jpg', quality=92, optimize=True, subsampling=0)
        print(name, flush=True)
