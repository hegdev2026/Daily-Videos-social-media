"""Shared helpers for the Paper Mill 404 marketing kit (Pillow + ffmpeg only).

Footage = the game's own frames from tool/videos (render_test.dart), so everything
shown is real gameplay. Set PM_APP if the repo lives elsewhere."""
import os, json, math, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops

APP = os.environ.get('PM_APP', '/home/subrahmanyahegde/Desktop/flutter_projects/subshegde/Paper-Mill-404/papermill404')
FR = os.path.join(APP, 'tool/videos/out/frames')
SHOTS = os.path.join(APP, 'store/website/screenshots')
FORMS = os.path.join(APP, 'store/website/forms')
ICON = os.path.join(APP, 'store/website/logo/icon-512-rounded.png')
KAL = os.path.join(APP, 'assets/fonts/kalam/Kalam-Bold.ttf')
ATK = os.path.join(APP, 'assets/fonts/atkinson/AtkinsonHyperlegible-Bold.ttf')
FPS = 30

CREAM, KRAFT, INK, ORANGE = (243, 233, 210), (196, 150, 98), (43, 33, 24), (240, 125, 52)
PANEL = (255, 249, 238)
TEAL, PINK, PURPLE, YEL, BLUE = (92, 198, 174), (238, 124, 156), (164, 139, 224), (245, 201, 82), (111, 168, 227)

clamp = lambda x: max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def oc(x): return 1 - (1 - clamp(x)) ** 3
def ob(x):
    x = clamp(x) - 1; return 1 + 2.70158 * x ** 3 + 1.70158 * x ** 2
def win(t, a, b): return clamp((t - a) / (b - a))

@lru_cache(None)
def kal(s): return ImageFont.truetype(KAL, int(s))
@lru_cache(None)
def atk(s): return ImageFont.truetype(ATK, int(s))

# ---------------------------------------------------------------- footage
@lru_cache(None)
def nframes(n): return json.load(open(f'{FR}/{n}.json'))['frames']
@lru_cache(maxsize=40)
def _load(n, i): return Image.open(f'{FR}/{n}/{i:04d}.png').convert('RGB')
def clip(n, t): return _load(n, min(int(t * FPS), nframes(n) - 1))

def cover(img, W, H, z=1.0, fx=.5, fy=.5, resample=Image.BILINEAR):
    """Crop img to W:H (optionally zoomed by z) and scale to W x H."""
    s = max(W / img.width, H / img.height) * z
    cw, ch = W / s, H / s
    x0 = (img.width - cw) * fx; y0 = (img.height - ch) * fy
    return img.resize((W, H), resample, box=(x0, y0, x0 + cw, y0 + ch))

def blurbg(img, W, H, dark=.45):
    sm = cover(img, W // 10, H // 10).filter(ImageFilter.GaussianBlur(2))
    sm = ImageChops.multiply(sm, Image.new('RGB', sm.size, (int(255 * (1 - dark)),) * 3))
    return sm.resize((W, H), Image.BILINEAR)

# ---------------------------------------------------------------- backgrounds
@lru_cache(None)
def dots_bg(W, H, col=CREAM, dot=None, gap=None):
    gap = gap or max(40, W // 28)
    dot = dot or tuple(int(c * .93) for c in col)
    im = Image.new('RGB', (W, H), col); d = ImageDraw.Draw(im)
    r = max(3, gap // 10)
    for y in range(gap // 2, H, gap):
        for x in range(gap // 2 + (gap // 2 if (y // gap) % 2 else 0), W, gap):
            d.ellipse((x - r, y - r, x + r, y + r), fill=dot)
    return im

@lru_cache(None)
def grad(W, H, c1, c2):
    g = Image.linear_gradient('L').resize((W, H))
    return ImageOps.colorize(g, c1, c2)

@lru_cache(None)
def vignette(W, H, strength=170):
    g = Image.radial_gradient('L').resize((W, H))  # 0 centre -> 255 edge
    a = g.point(lambda v: int(max(0, v - 90) * strength / 165))
    im = Image.new('RGBA', (W, H), (8, 4, 16, 0)); im.putalpha(a); return im

@lru_cache(None)
def scanlines(W, H):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, H, 5): d.rectangle((0, y, W, y + 1), fill=(0, 0, 0, 38))
    return im

def confetti(im, t, seed, cols, n=34, speed=140):
    W, H = im.size; rnd = random.Random(seed); d = ImageDraw.Draw(im)
    u = min(W, H) / 1080
    for i in range(n):
        x0, y0, sz, sp, ph = rnd.random() * W, rnd.random() * H, rnd.uniform(14, 30) * u, rnd.uniform(.6, 1.4), rnd.random() * 6
        c = cols[i % len(cols)]
        y = (y0 + t * speed * sp * u) % (H + 60) - 30
        x = x0 + math.sin(t * 1.5 * sp + ph) * 40 * u
        a = t * 3 * sp + ph
        pts = [(x + math.cos(a + k * math.pi / 2) * sz, y + math.sin(a + k * math.pi / 2) * sz * .5) for k in range(4)]
        d.polygon(pts, fill=c)

# ---------------------------------------------------------------- layers
def place(im, lay, cx, cy, sc=1.0, rot=0.0, alpha=1.0):
    if sc <= 0.02 or alpha <= 0: return
    if sc != 1.0: lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.BILINEAR)
    if rot: lay = lay.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = lay.getchannel('A').point(lambda v: int(v * alpha)); lay = lay.copy(); lay.putalpha(a)
    im.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)

@lru_cache(None)
def tag_layer(txt, size, fg=INK, bg=CREAM, sub=None, subcol=ORANGE, border=INK, padx=.55, pady=.28):
    f = kal(size); lines = txt.split('\n'); lh = int(size * 1.18)
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    sf = atk(size * .40) if sub else None
    ws = [d0.textlength(l, font=f) for l in lines] + ([d0.textlength(sub, font=sf)] if sub else [])
    w = int(max(ws) + size * padx * 2); h = int(lh * len(lines) + (size * .55 if sub else 0) + size * pady * 2)
    m = int(size * .3)
    lay = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m + 3, m + 9, m + w + 3, m + h + 9), radius=h // 5, fill=(0, 0, 0, 95))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((m, m, m + w, m + h), radius=h // 5, fill=bg, outline=border, width=max(3, size // 16))
    y = m + size * pady
    if sub: d.text((m + w / 2, y + size * .24), sub, font=sf, fill=subcol, anchor='mm'); y += size * .55
    for l in lines: d.text((m + w / 2, y + lh * .52), l, font=f, fill=fg, anchor='mm'); y += lh
    return lay

@lru_cache(None)
def txt_layer(txt, size, fill=CREAM, stroke=INK, font='k', sw=None, shadow=True):
    f = (kal if font == 'k' else atk)(size); sw = size // 9 if sw is None else sw
    lines = txt.split('\n'); lh = int(size * 1.15)
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    w = int(max(d0.textlength(l, font=f) for l in lines) + size * .5 + sw * 2); h = int(lh * len(lines) + size * .5)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = size * .25 + lh * .5
    for l in lines:
        if shadow: d.text((w / 2 + size * .04, y + size * .07), l, font=f, fill=(0, 0, 0, 110), anchor='mm', stroke_width=sw, stroke_fill=(0, 0, 0, 110))
        d.text((w / 2, y), l, font=f, fill=fill, anchor='mm', stroke_width=sw, stroke_fill=stroke); y += lh
    return lay

@lru_cache(None)
def form(name, h):
    im = Image.open(f'{FORMS}/{name}.png').convert('RGBA'); im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), int(h)), Image.LANCZOS)

@lru_cache(None)
def icon(s): return Image.open(ICON).convert('RGBA').resize((int(s), int(s)), Image.LANCZOS)

@lru_cache(None)
def shot(name, w): 
    im = Image.open(f'{SHOTS}/{name}.png').convert('RGB'); return im.resize((int(w), int(w * im.height / im.width)), Image.LANCZOS)

@lru_cache(None)
def card_layer(src_key, w, border=16, radius=22, fill=CREAM):
    """Paper card around an image (a screenshot name) with baked shadow."""
    im = shot(src_key, w - 2 * border) if isinstance(src_key, str) else src_key
    return framed(im, border, radius, fill)

def framed(im, border=16, radius=22, fill=CREAM, shadow=True):
    w, h = im.width + 2 * border, im.height + 2 * border; m = 26
    lay = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((m + 4, m + 12, m + w + 4, m + h + 12), radius=radius, fill=(0, 0, 0, 110))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(lay); d.rounded_rectangle((m, m, m + w, m + h), radius=radius, fill=fill, outline=INK, width=4)
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=max(4, radius - 8), fill=255)
    lay.paste(im, (m + border, m + border), mask)
    return lay

def outro(t, W, H, line='Pay once  ·  No ads  ·  Offline', bg=None):
    """Closing card; t = seconds since the card appeared."""
    u = min(W, H); im = (bg or dots_bg(W, H)).copy()
    place(im, icon(u * .30), W / 2, H * .34, ob(t / .5))
    place(im, txt_layer('Paper Mill 404', int(u * .12), INK, CREAM, sw=0, shadow=False), W / 2, H * .55, ob((t - .15) / .45))
    place(im, txt_layer(line, int(u * .045), ORANGE, CREAM, 'a', sw=0, shadow=False), W / 2, H * .66, oc((t - .4) / .4))
    place(im, tag_layer('COMING SOON', int(u * .05), CREAM, INK, border=INK), W / 2, H * .79, ob((t - .6) / .45))
    return im

def stage(img, W, H, z=1.0, dark=.45):
    """Gameplay frame -> output canvas. Landscape: full-bleed. Portrait: blurred cover + centred frame."""
    if W >= H: return cover(img, W, H, z)
    bg = blurbg(img, W, H, dark)
    fg = cover(img, W, int(W * 9 / 16), z)
    bg.paste(fg, (0, (H - fg.height) // 2)); return bg

def flash(im, local, dur=.14, a=.55):
    if local < dur: return Image.blend(im, Image.new('RGB', im.size, (255, 250, 240)), a * (1 - local / dur))
    return im
