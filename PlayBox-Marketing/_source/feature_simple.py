"""Simple 1024x500 Play feature graphic in the black + sky look."""
import pathlib
from common import *
OUT = pathlib.Path('/home/subrahmanyahegde/Desktop/flutter_projects/subshegde/playbox-mini-games/playbox/store/google-play/feature-graphic-1024x500.png')
K = 2
W, H = 1024 * K, 500 * K
bg = gradient_angle(W, H, [(0, (2, 6, 14)), (.55, (5, 40, 72)), (1, (14, 165, 233))], 20)
f = Frame(bg)
f.glow(W * .17, H * .5, int(H * .8), (56, 189, 248), .35)
f.rings(W * .17, H * .5, H * .42, (125, 211, 252), .25, 1.0, 3)
f.over(icon(250 * K), 170 * K, 250 * K, rot=-5)
f.text('PlayBox', 665 * K, 150 * K, 120 * K, WHITE, 1, 'Boogaloo', anchor='c')
f.text('30 party, board & arcade games', 665 * K, 262 * K, 34 * K, (186, 230, 253), 1, 'Rubik', anchor='c')
f.text('Play offline, or with friends nearby', 665 * K, 312 * K, 29 * K, MIST, .95, 'Medium', anchor='c')
for i, (s, w) in enumerate([('Works offline', 170), ('Nearby play', 150), ('No account', 150)]):
    cx = [490, 675, 845][i] + (0 if i else 0)
    f.rrect(cx * K, 392 * K, w * K, 44 * K, 22 * K, (56, 189, 248), .2, outline=(56, 189, 248), ow=2)
    f.text(s, cx * K, 392 * K, 21 * K, WHITE, 1, 'Rubik')
im = f.rgb().resize((1024, 500), Image.LANCZOS)
im.save(OUT, optimize=True)
print(OUT.stat().st_size // 1000, 'KB')
