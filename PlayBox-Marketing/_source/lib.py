"""Drawing library for the SilentSignal Pro marketing kit (Pillow only)."""
import math
import pathlib

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

REPO = pathlib.Path('/home/subrahmanyahegde/Desktop/flutter_projects/subshegde/playbox-mini-games/playbox')
SHOTS = REPO / 'store/website/screenshots'
SHOTS_TAB = REPO / 'store/website/screenshots-tablet'  # real tablet captures (1600x2400, downscaled from 2136x3200), same names
FONTS = REPO / 'assets/fonts/inter'
ICON = REPO / 'assets/brand/app_icon_1024.png'
PREV = REPO / 'assets/previews'
FONT_FILES = {'Boogaloo': REPO / 'assets/fonts/boogaloo/Boogaloo-Regular.ttf',
              'Rubik': REPO / 'assets/fonts/rubik/Rubik-Bold.ttf',
              'RubikMed': REPO / 'assets/fonts/rubik/Rubik-Medium.ttf',
              'Mono': REPO / 'assets/fonts/space_mono/SpaceMono-Bold.ttf'}

CORAL = (56, 189, 248)   # sky
HOTPINK = (14, 165, 233)  # sky deep
YEL = (255, 204, 51)
LIME = (132, 204, 22)
NIGHT = (2, 5, 12)
NAVY = (11, 31, 58)
NAVY_HIGH = (28, 63, 115)
DEEP = (6, 14, 28)
TEAL = (15, 118, 110)
EMERALD = (16, 185, 129)
MINT = (52, 211, 153)
WHITE = (255, 255, 255)
MIST = (203, 213, 225)
INK = (11, 31, 58)
PAPER = (241, 246, 245)
MUTED = (71, 85, 105)
ORANGE = (234, 122, 12)
RED = (220, 38, 38)
BLUE = (37, 99, 235)
GREEN = (22, 163, 74)
VIOLET = (124, 58, 237)
PINK = (236, 72, 153)
CYAN = (34, 211, 238)


# ------------------------------------------------------------------ maths
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = clamp(t)
    return 4 * t * t * t if t < .5 else 1 - pow(-2 * t + 2, 3) / 2


def out_cubic(t):
    return 1 - pow(1 - clamp(t), 3)


def out_back(t, s=1.9):
    t = clamp(t) - 1
    return 1 + (s + 1) * t * t * t + s * t * t


def out_elastic(t):
    t = clamp(t)
    if t in (0, 1):
        return t
    return pow(2, -9 * t) * math.sin((t * 10 - .75) * (2 * math.pi) / 3) + 1


def win(t, a, b, fade=0.35):
    return clamp((t - a) / fade) * clamp((b - t) / fade)


def mix(c0, c1, t):
    t = clamp(t)
    return tuple(int(lerp(c0[i], c1[i], t)) for i in range(3))


def level_color(db):
    """Quiet green -> blue -> orange -> red, like the app."""
    stops = [(25, GREEN), (45, (34, 197, 130)), (60, BLUE), (75, ORANGE), (90, RED)]
    if db <= stops[0][0]:
        return stops[0][1]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if db <= b:
            return mix(ca, cb, (db - a) / (b - a))
    return stops[-1][1]


# ------------------------------------------------------------------ fonts / text
_fonts = {}


def font(weight, size):
    key = (weight, int(size))
    if key not in _fonts:
        p = FONT_FILES.get(weight) or FONTS / f'Inter-{weight}.ttf'
        _fonts[key] = ImageFont.truetype(str(p), max(4, int(size)))
    return _fonts[key]


_tl = {}


def text_layer(s, size, weight, color, spacing):
    key = (s, int(size), weight, color, spacing)
    if key not in _tl:
        f = font(weight, size)
        d = ImageDraw.Draw(Image.new('L', (1, 1)))
        sp = int(size * spacing)
        bb = d.multiline_textbbox((0, 0), s, font=f, align='center', spacing=sp)
        pad = int(size * .35)
        w, h = int(bb[2] - bb[0] + 2 * pad), int(bb[3] - bb[1] + 2 * pad)
        layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(layer).multiline_text((pad - bb[0], pad - bb[1]), s, font=f, fill=color + (255,),
                                             align='center', spacing=sp)
        if len(_tl) > 400:
            _tl.clear()
        _tl[key] = (layer, pad)
    return _tl[key]


# ------------------------------------------------------------------ images
def gradient(w, h, stops, vertical=True):
    n = h if vertical else w
    strip = Image.new('RGB', (1, n) if vertical else (n, 1))
    px = []
    for i in range(n):
        t = i / max(1, n - 1)
        c = stops[-1][1]
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t <= t1:
                c = mix(c0, c1, (t - t0) / max(1e-9, (t1 - t0)))
                break
        px.append(c)
    strip.putdata(px)
    return strip.resize((w, h), Image.NEAREST)


def gradient_angle(w, h, stops, deg):
    d = int(math.hypot(w, h)) + 4
    g = gradient(d, d, stops).rotate(deg, resample=Image.BILINEAR)
    return g.crop(((d - w) // 2, (d - h) // 2, (d - w) // 2 + w, (d - h) // 2 + h))


def rounded_mask(size, r):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], r, fill=255)
    return m


_radial = None


def radial_mask(d):
    global _radial
    if _radial is None:
        m = Image.radial_gradient('L').point(lambda v: int(255 * (1 - v / 255.0) ** 2.2) if v < 255 else 0)
        _radial = m
    return _radial.resize((max(2, int(d)), max(2, int(d))), Image.BILINEAR)


_icon = {}


def icon(size, rounded=True):
    key = (int(size), rounded)
    if key not in _icon:
        im = Image.open(ICON).convert('RGB').resize((int(size), int(size)), Image.LANCZOS).convert('RGBA')
        if rounded:
            im.putalpha(rounded_mask(im.size, size * .22))
        _icon[key] = im
    return _icon[key]


def aa(w, h, fn, ss=3):
    """Anti-aliased little RGBA layer: fn(draw, s) draws with coordinates * s."""
    layer = Image.new('RGBA', (int(w * ss), int(h * ss)), (0, 0, 0, 0))
    fn(ImageDraw.Draw(layer), ss)
    return layer.resize((int(w), int(h)), Image.LANCZOS)


def with_alpha(layer, alpha):
    if alpha >= 0.999:
        return layer
    layer = layer.copy()
    layer.putalpha(layer.getchannel('A').point(lambda v: int(v * alpha)))
    return layer


class Frame:
    def __init__(self, bg):
        self.img = bg.convert('RGBA') if bg.mode != 'RGBA' else bg.copy()
        self.W, self.H = self.img.size

    def over(self, layer, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
        if alpha <= 0.003 or scale <= 0.003:
            return
        if scale != 1.0:
            layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
        if rot:
            layer = layer.rotate(rot, resample=Image.BILINEAR, expand=True)
        x, y = int(round(cx - layer.width / 2)), int(round(cy - layer.height / 2))
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + layer.width, self.W), min(y + layer.height, self.H)
        if x1 <= x0 or y1 <= y0:
            return
        sub = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
        sub = with_alpha(sub, alpha)
        self.img.alpha_composite(sub, (x0, y0))

    def text(self, s, cx, cy, size, color=WHITE, alpha=1.0, weight='Bold', scale=1.0, dx=0, dy=0,
             rot=0.0, spacing=.12, anchor='c'):
        if alpha <= 0.003:
            return
        layer, pad = text_layer(s, size, weight, color, spacing)
        if anchor == 'l':
            cx = cx + layer.width / 2 - pad
        elif anchor == 'r':
            cx = cx - layer.width / 2 + pad
        self.over(layer, cx + dx, cy + dy, alpha, scale, rot)

    def text_w(self, s, size, weight='Bold', spacing=.12):
        layer, pad = text_layer(s, size, weight, WHITE, spacing)
        return layer.width - 2 * pad

    def rrect(self, cx, cy, w, h, r, fill, alpha=1.0, outline=None, ow=0, scale=1.0):
        pad = max(2, ow + 2)
        w, h = max(4, int(w)), max(4, int(h))
        r = max(1, min(r, w / 2 - 1, h / 2 - 1))

        def fn(d, s):
            d.rounded_rectangle([pad * s, pad * s, (pad + w) * s, (pad + h) * s], r * s,
                                fill=fill + (255,) if fill else None,
                                outline=(outline + (255,)) if outline else None, width=int(ow * s))
        self.over(aa(w + 2 * pad, h + 2 * pad, fn, 2), cx, cy, alpha, scale)

    def circle(self, cx, cy, r, fill, alpha=1.0, outline=None, ow=0):
        pad = ow + 2

        def fn(d, s):
            d.ellipse([pad * s, pad * s, (pad + 2 * r) * s, (pad + 2 * r) * s],
                      fill=(fill + (255,)) if fill else None, outline=(outline + (255,)) if outline else None,
                      width=int(ow * s))
        self.over(aa(2 * r + 2 * pad, 2 * r + 2 * pad, fn, 2), cx, cy, alpha)

    def arc(self, cx, cy, r, a0, a1, width, color, alpha=1.0, cap=True):
        """Arc with round caps; angles in degrees, 0 = 3 o'clock, clockwise."""
        pad = width + 2
        size = 2 * r + 2 * pad

        def fn(d, s):
            box = [pad * s, pad * s, (pad + 2 * r) * s, (pad + 2 * r) * s]
            d.arc(box, a0, a1, fill=color + (255,), width=int(width * s))
            if cap:
                for a in (a0, a1):
                    x = (pad + r + (r - width / 2) * math.cos(math.radians(a))) * s
                    y = (pad + r + (r - width / 2) * math.sin(math.radians(a))) * s
                    d.ellipse([x - width * s / 2, y - width * s / 2, x + width * s / 2, y + width * s / 2],
                              fill=color + (255,))
        self.over(aa(size, size, fn, 2), cx, cy, alpha)

    def glow(self, cx, cy, r, color, alpha=0.5):
        if alpha <= 0.003:
            return
        m = radial_mask(2 * r)
        layer = Image.new('RGBA', m.size, color + (255,))
        layer.putalpha(m.point(lambda v: int(v * alpha)))
        self.over(layer, cx, cy)

    def rings(self, cx, cy, base, color, alpha, t, count=5, speed=.25):
        layer = Image.new('RGBA', self.img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for i in range(count):
            u = (t * speed + i / count) % 1.0
            r = base * (0.3 + 2.4 * u)
            a = int(255 * alpha * math.sin(math.pi * u) * 0.5)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color + (a,), width=max(2, int(base / 90)))
        self.img.alpha_composite(layer)

    def shadow_ellipse(self, cx, cy, w, h, alpha=.5, blur=None):
        blur = blur or h * .35
        pad = int(blur * 3)
        layer = Image.new('RGBA', (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse([pad, pad, pad + w, pad + h], fill=(0, 0, 0, int(255 * alpha)))
        self.over(layer.filter(ImageFilter.GaussianBlur(blur)), cx, cy)

    def rgb(self):
        return self.img.convert('RGB')


# ------------------------------------------------------------------ 3D device
def _solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c:
                k = m[r][c] / m[c][c]
                for j in range(c, n + 1):
                    m[r][j] -= k * m[c][j]
    return [m[i][n] / m[i][i] for i in range(n)]


def persp_coeffs(dst, src):
    """Coefficients for Image.transform(PERSPECTIVE): output (dst) -> source."""
    a, b = [], []
    for (xd, yd), (xs, ys) in zip(dst, src):
        a.append([xd, yd, 1, 0, 0, 0, -xs * xd, -xs * yd])
        b.append(xs)
        a.append([0, 0, 0, xd, yd, 1, -ys * xd, -ys * yd])
        b.append(ys)
    return _solve(a, b)


def homography(src, dst):
    """3x3 forward matrix mapping src points to dst points."""
    c = persp_coeffs(src, dst)  # solves for mapping src->dst in the same form
    return c


def apply_h(c, x, y):
    d = c[6] * x + c[7] * y + 1
    return ((c[0] * x + c[1] * y + c[2]) / d, (c[3] * x + c[4] * y + c[5]) / d)


SCREENS_PHONE = {'home', 'meter', 'details_fit', 'details_top', 'history', 'explore', 'home_scrolled', 'settings'}
TABLET_MAP = {'details_fit': 'details', 'details_top': 'details', 'home_scrolled': 'home'}


class Device:
    """A phone or tablet. face(...) gives the flat device; render3d tilts it in space."""

    def __init__(self, kind, height):
        self.kind = kind
        self.h = int(height)
        h = self.h
        if kind == 'phone':
            aspect, self.bez, self.rad = 1080 / 2424, h * .016, h * .058
        else:
            aspect, self.bez, self.rad = 1600 / 2400, h * .020, h * .034
        self.sh = int(h - 2 * self.bez)
        self.sw = int(self.sh * aspect)
        self.w = int(self.sw + 2 * self.bez)
        self.sil = rounded_mask((self.w, self.h), self.rad)
        self.smask = rounded_mask((self.sw, self.sh), max(2, self.rad - self.bez * .8))
        body = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        body.paste((16, 22, 36, 255), (0, 0), self.sil)
        ol = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        ImageDraw.Draw(ol).rounded_rectangle([0, 0, self.w - 1, self.h - 1], self.rad,
                                             outline=(96, 110, 138, 255), width=max(2, int(h / 300)))
        body.alpha_composite(ol)
        self.body = body
        self._screens = {}
        self._backs = None

    def screen(self, name):
        if name not in self._screens:
            self._screens[name] = Image.open((SHOTS_TAB if self.kind == 'tablet' else SHOTS) / f'{name}.png').convert('RGB').resize((self.sw, self.sh), Image.LANCZOS)
        return self._screens[name]

    def face(self, name, name2=None, mixv=0.0):
        s = self.screen(name)
        if name2 and mixv > 0:
            s = Image.blend(s, self.screen(name2), clamp(mixv))
        out = self.body.copy()
        sc = s.convert('RGBA')
        sc.putalpha(self.smask)
        out.alpha_composite(sc, (int(self.bez), int(self.bez)))
        r = self.h * (.0075 if self.kind == 'phone' else .004)
        cx, cy = self.w / 2, self.bez + self.h * (.019 if self.kind == 'phone' else .012)
        ImageDraw.Draw(out).ellipse([cx - r, cy - r, cx + r, cy + r], fill=(6, 8, 14, 255))
        return out

    def face_seq(self, seq, t, fade=.35):
        """seq: [(t0, screen)]. Crossfades when the screen changes."""
        idx = 0
        for i, (t0, _) in enumerate(seq):
            if t >= t0:
                idx = i
        cur = seq[idx][1]
        if idx > 0 and t - seq[idx][0] < fade:
            return self.face(seq[idx - 1][1], cur, ease((t - seq[idx][0]) / fade))
        return self.face(cur)

    def back(self):
        if self._backs is None:
            b = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
            b.paste((44, 20, 56, 255), (0, 0), self.sil)
            ic = icon(self.w * .34)
            b.alpha_composite(ic, (int((self.w - ic.width) / 2), int(self.h * .40)))
            r = self.w * .12
            ImageDraw.Draw(b).rounded_rectangle([self.w * .15, self.h * .045, self.w * .15 + r * 3.2, self.h * .045 + r * 1.3],
                                                r * .5, fill=(10, 14, 24, 255))
            self._backs = b
        return self._backs

    def render3d(self, face, yaw=0.0, pitch=0.0, roll=0.0, thick=None, focal=3.0, edge=(88, 102, 130)):
        """Returns (RGBA, anchor_x, anchor_y): pixel inside the image where the device centre lands."""
        w, h = self.w, self.h
        T = thick if thick is not None else h * .028
        F = focal * h
        cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp_, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        cr_, sr_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))

        def proj(x, y, z):
            x1 = x * cy_ + z * sy_
            z1 = -x * sy_ + z * cy_
            y2 = y * cp_ - z1 * sp_
            z2 = y * sp_ + z1 * cp_
            x3 = x1 * cr_ - y2 * sr_
            y3 = x1 * sr_ + y2 * cr_
            s = F / (F + z2)
            return x3 * s, y3 * s, z2

        def quad(z):
            return [proj(-w / 2, -h / 2, z), proj(w / 2, -h / 2, z), proj(w / 2, h / 2, z), proj(-w / 2, h / 2, z)]

        zf, zb = -T / 2, T / 2
        fq, bq = quad(zf), quad(zb)
        pts = [(p[0], p[1]) for p in fq + bq]
        minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
        miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
        m = 6
        cw, ch = int(maxx - minx + 2 * m), int(maxy - miny + 2 * m)
        ox, oy = -minx + m, -miny + m
        out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        src = [(0, 0), (w, 0), (w, h), (0, h)]

        def warp(img, q, srcq, resample=Image.BILINEAR):
            dst = [(p[0] + ox, p[1] + oy) for p in q]
            return img.transform((cw, ch), Image.PERSPECTIVE, persp_coeffs(dst, srcq), resample)

        front_visible = fq[0][2] + 0 < bq[0][2] + 1e9 and self._front_visible(fq)
        disp = max(math.hypot(fq[i][0] - bq[i][0], fq[i][1] - bq[i][1]) for i in range(4))
        ns = int(clamp(disp / 1.4, 1, 22)) if disp > 1.5 else 0
        for k in range(ns):
            z = zb + (zf - zb) * (k / max(1, ns))
            q = quad(z)
            sh = 0.55 + 0.45 * (k / max(1, ns))
            col = tuple(int(c * sh) for c in edge) + (255,)
            mk = warp(self.sil, q, src)
            out.paste(Image.new('RGBA', (cw, ch), col), (0, 0), mk)
        if front_visible:
            out.alpha_composite(warp(face, fq, src))
        else:
            bsrc = [(w, 0), (0, 0), (0, h), (w, h)]
            out.alpha_composite(warp(self.back(), bq, bsrc))
        return out, ox, oy

    @staticmethod
    def _front_visible(q):
        # signed area of the projected front quad: positive = facing the camera
        a = 0
        for i in range(4):
            x0, y0 = q[i][0], q[i][1]
            x1, y1 = q[(i + 1) % 4][0], q[(i + 1) % 4][1]
            a += x0 * y1 - x1 * y0
        return a > 0


def reflection(img, strength=.30, reach=.45):
    """Mirror below an image, fading out. Returns RGBA same width, height*reach."""
    fl = img.transpose(Image.FLIP_TOP_BOTTOM)
    rh = max(2, int(img.height * reach))
    fl = fl.crop((0, 0, img.width, rh))
    grad = Image.linear_gradient('L').transpose(Image.FLIP_TOP_BOTTOM).resize((img.width, rh))
    a = ImageChops.multiply(fl.getchannel('A'), grad.point(lambda v: int(v * strength)))
    fl.putalpha(a)
    return fl


def put_device(f, dev, face, cx, cy, yaw=0, pitch=0, roll=0, alpha=1.0, scale=1.0, shadow=True, refl=False,
               floor=None, thick=None):
    """Draw a device centred at (cx, cy). floor: y of the floor for shadow/reflection."""
    img, ox, oy = dev.render3d(face, yaw, pitch, roll, thick=thick)
    if scale != 1.0:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.BILINEAR)
        ox, oy = ox * scale, oy * scale
    x, y = cx - ox + img.width / 2 - img.width / 2, cy - oy
    # over() centres, so convert: top-left = (cx-ox, cy-oy)
    ccx, ccy = cx - ox + img.width / 2, cy - oy + img.height / 2
    if floor is not None and shadow:
        f.shadow_ellipse(cx, floor + dev.h * .01, dev.w * scale * (1.0 + abs(math.sin(math.radians(yaw))) * .5),
                         dev.h * .045 * scale, .55 * alpha)
    if floor is not None and refl:
        r = reflection(img, .28 * alpha, .38)
        f.over(r, ccx, ccy + img.height / 2 + r.height / 2 - 2, 1.0)
    f.over(img, ccx, ccy, alpha)
    return ccx, ccy


def tilt_img(img, yaw=0.0, pitch=0.0, roll=0.0, z=0.0, focal=2.5):
    """Rotate a flat RGBA picture in 3D (perspective). z shifts it away from the camera.
    Returns (img, ox, oy): where the picture's centre lands in the result."""
    w, h = img.size
    F = focal * max(w, h)
    cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp_, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr_, sr_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    pts = []
    for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        x1 = x * cy_
        z1 = -x * sy_ + z
        y2 = y * cp_ - z1 * sp_
        z2 = y * sp_ + z1 * cp_
        x3 = x1 * cr_ - y2 * sr_
        y3 = x1 * sr_ + y2 * cr_
        s = F / (F + z2)
        pts.append((x3 * s, y3 * s))
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    cw, ch = int(maxx - minx + 4), int(maxy - miny + 4)
    ox, oy = -minx + 2, -miny + 2
    dst = [(p[0] + ox, p[1] + oy) for p in pts]
    out = img.transform((cw, ch), Image.PERSPECTIVE, persp_coeffs(dst, [(0, 0), (w, 0), (w, h), (0, h)]), Image.BILINEAR)
    return out, ox, oy


def extrude(layer, depth, dx, dy, dark=(0, 0, 0), shade=.45):
    """Fake 3D thickness: stack shifted, darker copies of an RGBA layer."""
    w, h = layer.size
    out = Image.new('RGBA', (int(w + abs(dx) * depth), int(h + abs(dy) * depth)), (0, 0, 0, 0))
    ox = 0 if dx >= 0 else int(-dx * depth)
    oy = 0 if dy >= 0 else int(-dy * depth)
    a = layer.getchannel('A')
    for k in range(depth, 0, -1):
        col = Image.new('RGBA', (w, h), dark + (255,))
        col.putalpha(a)
        out.alpha_composite(col, (int(ox + dx * k), int(oy + dy * k)))
    out.alpha_composite(layer, (ox, oy))
    return out


_cards = {}


def game_card(name, w, r=None, border=(255, 255, 255)):
    """A game's real art as a rounded card (3:2)."""
    key = (name, int(w))
    if key not in _cards:
        h = int(w * 2 / 3)
        im = Image.open(PREV / f'{name}.webp').convert('RGB').resize((int(w), h), Image.LANCZOS).convert('RGBA')
        r = r or w * .07
        im.putalpha(rounded_mask(im.size, r))
        ol = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(ol).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, outline=border + (200,), width=max(2, int(w / 90)))
        im.alpha_composite(ol)
        _cards[key] = im
    return _cards[key]
