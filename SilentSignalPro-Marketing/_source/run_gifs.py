import math
import pathlib
import subprocess

from common import *

OUT = pathlib.Path.home() / 'Desktop/SilentSignalPro-Marketing/gifs'
S = 540
FPS = 15


def g_rings():
    bg = gradient(S, S, [(0, NAVY), (.6, NAVY_HIGH), (1, TEAL)])

    def draw(t):
        f = Frame(bg)
        f.rings(S / 2, S * .42, S * .30, MINT, .9, t, 5, 1 / 3)
        f.glow(S / 2, S * .42, 200, EMERALD, .35)
        f.over(icon(170), S / 2, S * .42, scale=1 + .03 * math.sin(2 * math.pi * t / 3 * 2))
        db = 31 + int(round(5 * math.sin(2 * math.pi * t / 3)))
        f.rrect(S / 2, S * .74, 190, 56, 28, (255, 255, 255), .14, outline=MINT, ow=2)
        f.text(f'{db} dB  ·  Quiet', S / 2, S * .74, 26, WHITE, 1, 'Bold')
        f.text('SilentSignal Pro', S / 2, S * .90, 30, WHITE, .95, 'SemiBold')
        return f.rgb()
    return 3.0, draw


def g_spin():
    bg = gradient(S, S, [(0, (10, 22, 44)), (1, (12, 92, 88))])
    dev = Device('phone', 400)
    face = dev.face('meter')

    def draw(t):
        f = Frame(bg)
        f.glow(S / 2, S * .46, 260, MINT, .3)
        put_device(f, dev, face, S / 2, S * .46, yaw=360 * t / 4.0, pitch=5, floor=S * .46 + 205, refl=True)
        f.text('SilentSignal Pro', S / 2, S * .93, 28, WHITE, .95, 'SemiBold')
        return f.rgb()
    return 4.0, draw


def g_iso():
    bg = gradient(S, S, [(0, (226, 236, 255)), (1, (255, 238, 226))])
    s = 78
    cx0, cy0 = S / 2, S * .56
    k = s * .0085
    places = [('Library', 32), ('Bedroom', 38), ('Office', 55), ('Café', 68), ('Street', 82), ('Concert', 104)]
    pos = [((i % 3) * 1.5 - 1.5, (i // 3) * 1.5 - .75) for i in range(6)]
    order = sorted(range(6), key=lambda i: pos[i][0] + pos[i][1])

    def iso(x, y, z=0):
        return (cx0 + (x - y) * s * .866, cy0 + (x + y) * s * .5 - z)

    def draw(t):
        f = Frame(bg)
        c = [iso(-2.4, -1.5), iso(3.5, -1.5), iso(3.5, 2.0), iso(-2.4, 2.0)]
        lay = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(c, fill=(255, 255, 255, 240))
        f.img.alpha_composite(lay)
        hs = {}
        for i in order:
            name, db = places[i]
            x, y = pos[i]
            h = db * k * (1 + .18 * math.sin(2 * math.pi * t / 3 + i * 1.1))
            hs[i] = h
            col = level_color(db)
            top = tuple(min(255, int(v * 1.18 + 20)) for v in col)
            right = tuple(int(v * .72) for v in col)
            A, B, C, D = iso(x, y, h), iso(x + 1, y, h), iso(x + 1, y + 1, h), iso(x, y + 1, h)
            b_, c_, d_ = iso(x + 1, y, 0), iso(x + 1, y + 1, 0), iso(x, y + 1, 0)
            ImageDraw.Draw(f.img).polygon([D, C, c_, d_], fill=col + (255,))
            ImageDraw.Draw(f.img).polygon([B, C, c_, b_], fill=right + (255,))
            ImageDraw.Draw(f.img).polygon([A, B, C, D], fill=top + (255,))
        for i in order:
            name, db = places[i]
            px, py = iso(pos[i][0] + .5, pos[i][1] + .5, hs[i])
            f.rrect(px, py - 24, 100, 28, 14, WHITE, .96)
            f.text(f'{name} {db}', px, py - 24, 15, level_color(db), 1, 'Bold')
        f.text('How loud is your world?', S / 2, 46, 32, INK, 1, 'Bold')
        return f.rgb()
    return 3.0, draw


def g_neon():
    bg = gradient(S, S, [(0, (8, 4, 24)), (.55, (50, 10, 80)), (1, (6, 2, 18))])

    def draw(t):
        f = Frame(bg)
        lay = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        n = 22
        for i in range(n):
            x = S * (i + .5) / n
            v = .5 + .5 * math.sin(2 * math.pi * t / 2 * (1 + i % 3) + i * 1.3)
            h = 40 + v * S * .42 * (.45 + .55 * math.sin(math.pi * i / (n - 1)))
            col = level_color(25 + 70 * v)
            d.rounded_rectangle([x - 8, S * .66 - h, x + 8, S * .66 + h * .0 + 0], 8, fill=col + (255,))
            d.rounded_rectangle([x - 8, S * .66 + 6, x + 8, S * .66 + 6 + h * .35], 5, fill=col + (90,))
        f.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9)))
        f.img.alpha_composite(lay)
        f.text('SEE THE SOUND', S / 2, 62, 40, WHITE, 1, 'Bold', spacing=.2)
        f.text('SilentSignal Pro', S / 2, S * .90, 28, MIST, 1, 'SemiBold', spacing=.2)
        return f.rgb()
    return 2.0, draw


def g_fit():
    bg = gradient(S, S, [(0, PAPER), (1, (210, 238, 228))])

    def draw(t):
        f = Frame(bg)
        p = ease(t / 2.0)
        fade = 1 - clamp((t - 3.5) / .4)
        r = 150
        f.arc(S / 2, S * .44, r, 0, 360, 30, (205, 218, 228), fade, cap=False)
        if p > .01:
            f.arc(S / 2, S * .44, r, -90, -90 + 360 * .92 * p, 30, EMERALD, fade)
        f.text(str(int(92 * p)), S / 2, S * .43, 120, INK, fade)
        f.text('Quiet Fit', S / 2, S * .44 + 82, 28, MUTED, fade, 'SemiBold')
        ca = clamp((t - 2.0) / .4) * fade
        f.rrect(S / 2, S * .79, 300, 60, 30, EMERALD, ca, scale=out_back((t - 2.0) / .5))
        f.text('Great for sleep', S / 2, S * .79, 28, WHITE, ca, 'Bold')
        f.text('SilentSignal Pro', S / 2, S * .93, 26, MUTED, .9, 'SemiBold')
        return f.rgb()
    return 4.0, draw


def g_flow():
    bg = gradient(S, S, [(0, (14, 18, 28)), (.6, (18, 40, 52)), (1, (8, 60, 58))])
    dev = Device('phone', 330)
    names = ['home', 'meter', 'details_fit', 'history']
    faces = [dev.face(n) for n in names]
    PER = 6.0

    def draw(t):
        f = Frame(bg)
        f.glow(S / 2, S * .46, 230, (30, 160, 140), .3)
        u = (t / PER) * 4
        p = math.floor(u) + ease(u - math.floor(u) - .0)
        items = []
        for i in range(4):
            o = ((i - p + 2) % 4) - 2
            items.append((abs(o), i, o))
        floor = S * .46 + 170
        for _, i, o in sorted(items, reverse=True):
            a = clamp(2.2 - abs(o) * 1.0)
            if a <= 0:
                continue
            put_device(f, dev, faces[i], S / 2 + o * 150, S * .46, yaw=-max(-1.6, min(1.6, o)) * 38, pitch=3, alpha=a,
                       scale=1 - .11 * min(abs(o), 2), floor=floor, refl=False, shadow=True)
        f.text('SilentSignal Pro', S / 2, S * .93, 26, MIST, .9, 'SemiBold', spacing=.2)
        return f.rgb()
    return PER, draw


GIFS = [('01_sound-rings', g_rings), ('02_3d-phone-spin', g_spin), ('03_isometric-bars', g_iso), ('04_neon-equalizer', g_neon),
        ('05_quiet-fit-score', g_fit), ('06_3d-coverflow', g_flow)]

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, fn in GIFS:
        dur, draw = fn()
        n = int(dur * FPS)
        path = OUT / f'SilentSignalPro_{slug}.gif'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{S}x{S}', '-r', str(FPS), '-i', '-',
                              '-filter_complex', '[0:v]split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle',
                              '-loop', '0', str(path)], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(draw(i / FPS).tobytes())
        p.stdin.close()
        p.wait()
        print(path.name, f'{path.stat().st_size / 1e6:.2f} MB', flush=True)
