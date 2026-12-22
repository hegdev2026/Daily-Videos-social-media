"""Website promo video (31 s, no audio) from the new phone captures, black + sky look."""
import pathlib, subprocess
from PIL import Image, ImageDraw
from common import *
import lib
OUT = lib.REPO / 'store/website'
W, H = 1080, 1920
SL = [('PlayBox', '30 games. One box.', None),
      ('Ready for a quick game?', 'Home, daily challenge, weekly goals', '04-home'),
      ('30 games, one box', 'Board · puzzle · arcade · party', '06-games-library'),
      ('PlayBox Arcade', 'Action games with 100 levels each', '07-games-arcade'),
      ('Hold the line', 'Star Siege · ten waves', '10-play-star-siege'),
      ('Duel the AI', 'Air Hockey', '11-play-air-hockey'),
      ('Beat the AI', 'Connect Four · Easy to Hard', '12-play-connect-four'),
      ('Six themes', 'White · Black · Lavender · Forest · Sky', '17-home-dark'),
      ('Get it on Google Play', 'Free · offline · no sign-up', None)]
tmp = pathlib.Path('/tmp/pbpromo'); tmp.mkdir(exist_ok=True)
for i, (h, s, shot) in enumerate(SL):
    f = Frame(gradient_angle(W, H, [(0, (56, 189, 248)), (.45, (3, 80, 130)), (1, (2, 5, 12))], 70) if i % 2 == 0 else gradient_angle(W, H, [(0, (3, 8, 18)), (.55, (5, 45, 80)), (1, (14, 165, 233))], 70))
    f.rings(W * .5, H * .6, 520, WHITE, .2, 1.0, 4)
    if shot:
        sh = Image.open(lib.SHOTS / f'{shot}.png').convert('RGB')
        sh = sh.resize((int(1300 * sh.width / sh.height), 1300), Image.LANCZOS)
        m = Image.new('L', sh.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sh.width - 1, sh.height - 1], 60, fill=255)
        im = sh.convert('RGBA'); im.putalpha(m)
        f.over(im, W / 2, H * .6, 1, 1)
        f.text(h, W / 2, H * .115, 104, WHITE, 1, 'Boogaloo')
        f.text(s, W / 2, H * .115 + 120, 38, (186, 230, 253), 1, 'Medium')
    else:
        f.over(icon(380), W / 2, H * .38)
        f.text(h, W / 2, H * .6, 120, WHITE, 1, 'Boogaloo')
        f.text(s, W / 2, H * .6 + 120, 46, (186, 230, 253), 1, 'Medium')
    f.rgb().save(tmp / f'{i}.png')
D, X = 4.0, .5
inp, flt, last = [], [], '0:v'
for i in range(len(SL)):
    inp += ['-loop', '1', '-t', str(D + X), '-i', str(tmp / f'{i}.png')]
for i in range(1, len(SL)):
    off = i * (D) - X + X  # each xfade starts at i*D
    flt.append(f'[{last}][{i}:v]xfade=transition=fade:duration={X}:offset={i * D:.2f}[v{i}]'); last = f'v{i}'
tot = D * len(SL)
for name, vf in (('playbox-promo.mp4', ''), ('playbox-promo-square.mp4', ',pad=1080:1080:0:-420:color=0x05182a,crop=1080:1080:0:0')):
    pass
base = OUT / 'playbox-promo.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(flt), '-map', f'[{last}]', '-r', '30', '-c:v', 'libx264', '-crf', '28', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(base)], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(base), '-vf', 'scale=-2:1080,pad=1080:1080:(ow-iw)/2:0:color=0x03101c', '-c:v', 'libx264', '-crf', '28', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(OUT / 'playbox-promo-square.mp4')], check=True)
for f in (base, OUT / 'playbox-promo-square.mp4'): print(f.name, f.stat().st_size // 1000, 'KB')
