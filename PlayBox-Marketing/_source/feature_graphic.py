import pathlib, random
from common import *
import lib

OUT = pathlib.Path('/home/subrahmanyahegde/Desktop/flutter_projects/subshegde/playbox-mini-games/playbox/store/google-play/feature-graphic-all-games-1024x500.png')
K = 2
W, H = 1024 * K, 500 * K
names = sorted(p.stem for p in lib.PREV.glob('*.webp'))
random.Random(12).shuffle(names)
bg = gradient_angle(W, H, [(0, (255, 150, 90)), (.5, HOTPINK), (1, (96, 28, 150))], 65)
f = Frame(bg)
f.glow(W * .72, H * .5, int(H * 1.1), (255, 220, 120), .22)
# 3D wall of all 30 games (6 x 5), tilted
cols, rows, cw, gap = 6, 5, 300, 34
ch = int(cw * 2 / 3)
flat = Image.new('RGBA', (cols * (cw + gap), rows * (ch + gap)), (0, 0, 0, 0))
for i, g in enumerate(names):
    r, c = divmod(i, cols)
    card = game_card(g, cw)
    sh = Image.new('RGBA', (cw + 40, ch + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([20, 26, 20 + cw, 26 + ch], 22, fill=(40, 0, 50, 110))
    flat.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (c * (cw + gap) - 10, r * (ch + gap) - 4))
    flat.alpha_composite(card, (c * (cw + gap) + gap // 2, r * (ch + gap) + gap // 2))
tl, _, _ = tilt_img(flat, -32, -14, roll=-9, focal=2.0)
k = min((W * .64) / tl.width, (H * 1.15) / tl.height)
f.over(tl, W * .745, H * .50, 1, k)
# fade wall into text side
scrim = Image.new('RGBA', (W, H), (0, 0, 0, 0))
sp = scrim.load()
fade = gradient(W, 1, [(0, (255, 120, 90)), (.30, (250, 90, 100)), (.52, (240, 70, 120)), (.62, (240, 70, 120))], vertical=False)
a = Image.new('L', (W, H))
ad = ImageDraw.Draw(a)
for x in range(W):
    v = clamp(1 - (x - W * .36) / (W * .16))
    ad.line([(x, 0), (x, H)], fill=int(255 * v ** 1.2 * .97))
left = Image.new('RGBA', (W, H), (250, 90, 105, 255))
left.putalpha(a)
f.img.alpha_composite(left)
# text
isz = 150 * K
f.over(icon(isz), 118 * K, 112 * K, rot=-6)
f.text('PlayBox', 340 * K, 112 * K, 104 * K, WHITE, 1, 'Boogaloo', anchor='c')
f.text('30 games. One box.', 40 * K + 0, 232 * K, 50 * K, WHITE, 1, 'Rubik', anchor='l')
f.text('Board · puzzle · arcade · party', 40 * K, 292 * K, 29 * K, (255, 240, 235), .95, 'Medium', anchor='l')
for i, s in enumerate(['Works offline', 'Nearby play', 'No account']):
    xs = [40, 212, 366]
    w = [160, 140, 130][i]
    f.rrect((xs[i] + w / 2) * K, 372 * K, w * K, 44 * K, 22 * K, WHITE, .22, outline=WHITE, ow=2)
    f.text(s, (xs[i] + w / 2) * K, 372 * K, 21 * K, WHITE, 1, 'Rubik')
im = f.rgb().resize((1024, 500), Image.LANCZOS)
im.save(OUT, optimize=True)
im.save('/tmp/claude-1001/s/224203480185/scratchpad/fg_new.png')
print(OUT.stat().st_size / 1e3, 'KB', im.size, im.mode)
