"""Image posts (3 sizes each) + GIF loops.  python3 pm_images.py"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pm_lib import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SIZES = {'landscape': (1920, 1080), 'square': (1080, 1080), 'story': (1080, 1920)}

def design(kind, W, H):
    u = min(W, H); port = H > W; sq = W == H
    im = dots_bg(W, H).copy()
    cy = H * (.55 if port else .52)
    if kind == 'hero':
        cw = int(W * (.9 if port else .6 if not sq else .86))
        place(im, card_layer('02-play-world-1', cw), W * (.5 if (port or sq) else .66), H * (.52 if port else .56 if sq else .52), 1, rot=2)
        place(im, tag_layer('Fold. Explore.\nEscape the mill.', int(u * (.085 if (port or sq) else .08)), INK, YEL), W * (.5 if (port or sq) else .27), H * (.13 if (port or sq) else .3), 1, rot=-2)
        place(im, form('pip', u * (.25 if (port or sq) else .42)), W * (.2 if port or sq else .26), H * (.85 if port else .86 if sq else .7), 1)
    elif kind == 'forms':
        im = grad(W, H, (111, 168, 227), (200, 232, 250)).copy()
        place(im, txt_layer('FOLD INTO ANYTHING', int(u * (.09 if not port else .075)), CREAM, INK), W / 2, H * .13, 1)
        cols = [ORANGE, TEAL, PURPLE, PINK]
        for k, nm in enumerate(('pip', 'racer', 'spring', 'box')):
            if port: x, y = W * (.28 + .44 * (k % 2)), H * (.34 + .26 * (k // 2))
            elif sq: x, y = W * (.28 + .44 * (k % 2)), H * (.38 + .3 * (k // 2))
            else: x, y = W * (.14 + .24 * k), H * .55
            r = u * (.2 if not port and not sq else .17)
            d = ImageDraw.Draw(im); d.ellipse((x - r * 1.1, y - r * 1.1, x + r * 1.1, y + r * 1.1), fill=PANEL, outline=cols[k], width=10)
            place(im, form(nm, r * 1.3), x, y, 1)
            place(im, tag_layer(('Fox', 'Racer', 'Spring', 'Box')[k], int(u * .05), INK, cols[k] if k != 0 else ORANGE, border=INK), x, y + r * 1.2, 1)
    elif kind == 'underworks':
        im = grad(W, H, (22, 14, 40), (60, 28, 80)).copy()
        cw = int(W * (.9 if (port or sq) else .62))
        place(im, card_layer('03-underworks-action', cw), W * (.5 if (port or sq) else .64), H * (.55 if port else .56 if sq else .52), 1, rot=-2)
        place(im, txt_layer('THE\nUNDERWORKS' if not (port or sq) else 'THE UNDERWORKS', int(u * (.1 if not (port or sq) else .085)), (255, 200, 90), (20, 12, 30)), W * (.5 if (port or sq) else .2), H * (.12 if (port or sq) else .4), 1)
        place(im, tag_layer('100 HARD LEVELS · FOAM BLASTER', int(u * (.045 if (port or sq) else .034)), CREAM, (34, 22, 52), border=PINK), W * .5 if (port or sq) else W * .22, H * (.9 if (port or sq) else .66), 1, rot=-1)
    elif kind == 'festive':
        im = grad(W, H, (110, 20, 50), (245, 180, 60)).copy(); confetti(im, 3, 7, [CREAM, YEL, PINK, TEAL], 50)
        a, b = '06-dasara-pack', '07-deepavali-pack'; cw = int(W * (.8 if (port or sq) else .42))
        if port: pos = [(W * .5, H * .36, -3), (W * .5, H * .68, 3)]
        elif sq: pos = [(W * .3, H * .5, -4), (W * .7, H * .55, 4)]; cw = int(W * .5)
        else: pos = [(W * .3, H * .55, -4), (W * .7, H * .58, 4)]
        for nm, (x, y, r) in zip((a, b), pos): place(im, card_layer(nm, cw), x, y, 1, rot=r)
        place(im, txt_layer('FESTIVE PACKS', int(u * .095), CREAM, INK), W / 2, H * (.09 if not port else .08), 1)
    elif kind == 'price':
        im = Image.new('RGB', (W, H), ORANGE); d = ImageDraw.Draw(im)
        place(im, icon(u * .26), W / 2, H * (.2 if not port else .17), 1)
        for k, (s, c) in enumerate((('PAY ONCE.', CREAM), ('NO ADS.', CREAM), ('100% OFFLINE.', CREAM), ('310 LEVELS.', CREAM))):
            place(im, tag_layer(s, int(u * .07), INK, (PANEL, YEL, TEAL, PINK)[k]), W / 2, H * (.38 + k * .125) if not port else H * (.32 + k * .1), 1, rot=(-2, 2, -1.5, 1.5)[k])
        place(im, form('racer', u * .2), W * .82, H * .72 if not port else H * .8, 1)
        place(im, tag_layer('COMING SOON', int(u * .04), CREAM, INK), W / 2, H * .92 if not port else H * .94, 1)
    elif kind == 'worlds':
        im = grad(W, H, (196, 150, 98), (243, 233, 210)).copy()
        cw = int(W * (.92 if (port or sq) else .62))
        place(im, card_layer('08-level-select', cw), W * (.5 if (port or sq) else .66), H * (.55 if port else .54 if sq else .52), 1, rot=-1.5)
        place(im, tag_layer('5 worlds.\n310 levels.', int(u * (.085 if (port or sq) else .09)), INK, YEL), W * (.5 if (port or sq) else .2), H * (.13 if (port or sq) else .35), 1, rot=-2)
        place(im, tag_layer('Pay once · No ads · Offline', int(u * .04), CREAM, INK), W * (.5 if (port or sq) else .2), H * (.92 if (port or sq) else .7), 1)
    elif kind == 'grid':
        im = dots_bg(W, H, KRAFT, (178, 134, 86)).copy()
        ns = [(1, 1.2), (19, 2), (34, 3), (57, 3), (101, 2), (151, 3), (201, 3), (315, 3)]
        cols, rows = (2, 4) if port else (2, 2) if sq else (4, 2)
        gp = 18; mt = int(H * .12) if not port else 150
        cw = (W - (cols + 1) * gp) // cols; ch = int(cw * 9 / 16)
        rowsH = rows * ch + (rows - 1) * gp; y0 = (H - rowsH) // 2 + (mt // 3)
        for k in range(cols * rows):
            n, t = ns[k]; x = gp + (k % cols) * (cw + gp); y = y0 + (k // cols) * (ch + gp)
            im.paste(framed(cover(clip(n, t), cw - 12, ch - 12), 6, 14, shadow=False).crop((26, 26, 26 + cw, 26 + ch)).convert('RGB'), (x, y))
        place(im, tag_layer('PAPER MILL 404', int(u * .07), INK, YEL), W / 2, y0 - u * .07 if not sq else H * .06, 1, rot=-1)
    return im

if __name__ == '__main__':
    for i, k in enumerate(('hero', 'forms', 'underworks', 'festive', 'price', 'worlds', 'grid'), 1):
        for sn, (W, H) in SIZES.items():
            design(k, W, H).save(f'{ROOT}/images/{i:02d}-{k}-{sn}.jpg', quality=88, optimize=True)
    for n, st, nm in ((1, 1.5, 'run'), (19, 1.0, 'spring'), (201, 2.0, 'halloween'), (315, 1.0, 'underworks')):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-start_number', str(int(st * 30)), '-i', f'{FR}/{n}/%04d.png', '-t', '3',
                        '-vf', 'fps=15,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',
                        f'{ROOT}/gifs/{nm}-loop.gif'], check=True)
