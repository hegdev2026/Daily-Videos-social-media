"""Renders the 8 concepts x (landscape 1920x1080, portrait reel 1080x1920).
  python3 pm_videos.py            # all
  python3 pm_videos.py 3 5        # selected concepts"""
import os, sys, math, subprocess, array, wave, json
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from pm_lib import *
sys.path.insert(0, os.path.join(APP, 'tool/videos'))
import build_videos as bv

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos'))
DUR = 15.0
OUT_AT = 12.9   # outro starts here for most concepts

# ----------------------------------------------------------------- 1 hero reel
C1 = [(1, 1.0, 'Meet Pip'), (19, 2.0, 'Fold into a Spring'), (23, 3.0, 'Race the belts'),
      (34, 3.0, 'Splash through the mill'), (57, 4.0, "Folder's Studio"), (26, 2.0, 'Steam, ink & paint')]
def v1(t, W, H):
    u = min(W, H); port = H > W
    if t >= 13.2: return outro(t - 13.2, W, H)
    i = int(t / 2.2); loc = t - i * 2.2; n, st, cap = C1[i]
    im = stage(clip(n, st + loc), W, H, z=1 + .05 * loc / 2.2)
    im = flash(im, loc)
    if port: place(im, txt_layer('PAPER MILL 404', int(u * .115), CREAM), W / 2, H * .17, ob(t / .5))
    place(im, tag_layer(cap, int(u * (.075 if port else .062)), INK, CREAM, f'LEVEL {n}' if False else None),
          W / 2, H * (.80 if port else .13), ob(loc / .35), rot=-2 if i % 2 else 2)
    return im
def a1():
    segs = [(n, st, i * 2.2, 2.2, 'level') for i, (n, st, _) in enumerate(C1)]
    ev = [(i * 2.2, 'switch', .5) for i in range(6)] + [(13.2, 'complete', .8)]
    return dict(segs=segs, ev=ev, music=('level', 0, 13.2), tail='menu')

# ----------------------------------------------------------------- 2 fold into anything
FORMS = [('pip', 'Fox', 'Run & jump', ORANGE, 1.6), ('racer', 'Racer', 'Race the belts', TEAL, 3.0),
         ('spring', 'Spring', 'Bounce sky-high', PURPLE, 4.4), ('box', 'Box', 'Smash & shove', PINK, 5.8)]
C2 = [19, 23, 11, 17]
@lru_cache(None)
def tile(name, label, sub, col, s):
    w, h = int(s), int(s * 1.08); m = 24
    lay = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((m + 3, m + 10, m + w + 3, m + h + 10), radius=w // 7, fill=(0, 0, 0, 90))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((m, m, m + w, m + h), radius=w // 7, fill=PANEL, outline=col, width=max(6, w // 40))
    art = form(name, h * .52); lay.paste(art, (int(m + (w - art.width) / 2), int(m + h * .09)), art)
    d.text((m + w / 2, m + h * .73), label, font=kal(w * .17), fill=INK, anchor='mm')
    d.text((m + w / 2, m + h * .89), sub, font=atk(w * .075), fill=col if col != YEL else ORANGE, anchor='mm')
    return lay
def v2(t, W, H):
    u = min(W, H); port = H > W
    if t >= OUT_AT: return outro(t - OUT_AT, W, H)
    im = dots_bg(W, H).copy()
    cw = int(W * .92) if port else int(W * .52); chh = int(cw * 9 / 16)
    cx, cy = (W / 2, H * .335) if port else (W * .735, H * .5)
    k = int(t / 3.2) % 4; loc = t - int(t / 3.2) * 3.2
    c = cover(clip(C2[k], 1.0 + loc), cw, chh)
    place(im, framed(c, 12, 26, INK), cx, cy, ob(t / .6))
    place(im, tag_layer('Fold into\nanything.', int(u * (.085 if port else .09)), INK, YEL),
          (W / 2 if port else W * .27), (H * .085 if port else H * .16), ob((t - .1) / .5), rot=-2)
    ts = u * (.30 if port else .22)
    for j, (nm, lb, sb, col, t0) in enumerate(FORMS):
        if port: x, y = W * (.27 + .46 * (j % 2)), H * (.595 + .185 * (j // 2)); ts2 = ts * .8
        else: x, y = W * (.12 + .185 * (j % 2)), H * (.45 + .295 * (j // 2)); ts2 = ts
        bob = math.sin(t * 3 + j) * 5 * (u / 1080)
        place(im, tile(nm, lb, sb, col, int(ts2)), x, y + bob, ob((t - t0) / .45))
    return im
def a2():
    return dict(segs=[(C2[i], 1.0, i * 3.2, 3.2, None) for i in range(4)],
                ev=[(f[4], 'transform', .8) for f in FORMS] + [(OUT_AT, 'complete', .8)], music=('toy_vault', 0, OUT_AT), tail='menu')

# ----------------------------------------------------------------- 3 worlds tour
C3 = [('The Paper Store', 1, 2.0), ('The Pulp Line', 17, 1.5), ('The Print Shop', 26, 1.5),
      ('The Cutting Room', 38, 1.5), ("Folder's Studio", 57, 1.5)]
def v3(t, W, H):
    u = min(W, H); port = H > W
    if t >= 13.0: return outro(t - 13.0, W, H, '5 worlds  ·  60 levels  ·  and more')
    i = int(t / 2.6); loc = t - i * 2.6; nm, n, st = C3[i]
    im = flash(stage(clip(n, st + loc), W, H, z=1 + .04 * loc / 2.6), loc)
    slide = 1 - oc(loc / .45)
    lay = tag_layer(nm, int(u * (.085 if port else .075)), INK, CREAM, f'WORLD {i + 1}', ORANGE)
    cx = (W / 2 if port else W * .27) - slide * W * .6; cy = H * (.80 if port else .15)
    place(im, lay, cx, cy, 1, rot=-3)
    for k in range(5):  # progress pips
        x = W / 2 + (k - 2) * u * .055; y = H * (.9 if port else .94)
        d = ImageDraw.Draw(im); r = u * .015
        d.ellipse((x - r, y - r, x + r, y + r), fill=ORANGE if k <= i else CREAM, outline=INK, width=3)
    if port: place(im, txt_layer('PAPER MILL 404', int(u * .1), CREAM), W / 2, H * .17, ob(t / .5))
    return im
def a3():
    return dict(segs=[(n, st, i * 2.6, 2.6, None) for i, (_, n, st) in enumerate(C3)],
                ev=[(i * 2.6 + .05, 'door', .8) for i in range(5)] + [(13.0, 'complete', .8)], music=('sky', 0, 13.0), tail='menu')

# ----------------------------------------------------------------- 4 festive packs
C4 = [('Christmas', 101, 'christmas', (20, 70, 60), (190, 50, 60)), ('New Year', 126, 'new_year', (18, 24, 70), (240, 160, 40)),
      ('Deepavali', 151, 'deepavali', (70, 20, 90), (250, 140, 40)), ('Snow', 176, 'winter', (60, 110, 190), (200, 230, 250)),
      ('Halloween', 201, 'halloween', (35, 15, 60), (240, 120, 30)), ('Dasara', 226, 'dasara', (110, 20, 50), (245, 180, 60))]
def v4(t, W, H):
    u = min(W, H); port = H > W
    if t >= 12.9: return outro(t - 12.9, W, H, 'Festive packs · 6 celebrations · 150 levels')
    i = int(t / 2.15); loc = t - i * 2.15; nm, n, _, c1, c2 = C4[i]
    im = grad(W, H, c1, c2).copy(); confetti(im, t, i, [CREAM, YEL, PINK, TEAL, ORANGE])
    pw = int(W * .88) if port else int(W * .6); pc = cover(clip(n, .6 + loc), pw, int(pw * 9 / 16))
    ent = 1 - oc(loc / .5); wob = math.sin(t * 1.6) * 1.6
    place(im, framed(pc, 20, 26), W / 2 + ent * W * .8, H * (.52 if port else .57), 1, rot=-3 * ent * 4 + wob)
    place(im, txt_layer(nm.upper(), int(u * (.13 if port else .12)), CREAM, INK), W / 2, H * (.17 if port else .15), ob(loc / .4))
    place(im, tag_layer('FESTIVE PACK · 25 LEVELS', int(u * .042), INK, YEL, border=INK), W / 2, H * (.82 if port else .91), ob((loc - .15) / .4))
    return flash(im, loc, .1, .35)
def a4():
    segs = [(n, .6, i * 2.15, 2.15, tr) for i, (_, n, tr, *_ ) in enumerate(C4)]
    return dict(segs=segs, ev=[(i * 2.15, 'keepsake', .7) for i in range(6)] + [(12.9, 'complete', .8)], music=None, tail='menu')

# ----------------------------------------------------------------- 5 underworks (dark)
def dark_title(im, t, s, size, col, cx, cy):
    j = max(0, 1 - t / .45)  # RGB-split glitch while arriving
    for dx, c in ((-1, (255, 70, 130)), (1, (60, 230, 220))):
        place(im, txt_layer(s, size, c, c, sw=0, shadow=False), cx + dx * j * 22, cy, 1)
    place(im, txt_layer(s, size, col, (20, 12, 30)), cx, cy, 1, alpha=clamp(t / .15))
def v5(t, W, H):
    u = min(W, H); port = H > W
    if t >= 13.0: return outro(t - 13.0, W, H, 'Ready for the Underworks?')
    if t < 4.6: n, st, loc = 315, .6, t; msg, sub = '100', 'HARD LEVELS'
    elif t < 9.2: n, st, loc = 308, .4, t - 4.6; msg, sub = '15', 'ZONES'
    else: n, st, loc = None, 0, t - 9.2; msg, sub = '', ''
    if n:
        im = stage(clip(n, st + loc), W, H, z=1 + .05 * loc / 4.6, dark=.7)
        im = ImageChops.multiply(im, Image.new('RGB', im.size, (170, 160, 200)))
    else:
        im = grad(W, H, (22, 14, 40), (50, 24, 70)).copy()
        for k, nm in enumerate(('03-underworks-action', '04-underworks-zones')):
            a = k * 2.2; l = loc - a
            if 0 <= l < 2.3:
                cw = int(W * .9) if port else int(W * .62)
                place(im, card_layer(nm, cw), W / 2, H * .5, 1 + .04 * l / 2.3, rot=math.sin(l * 2) * 1.5 + (-2 if k == 0 else 2), alpha=ease(l / .25) * (1 - ease((l - 2.0) / .3)))
        msg, sub = 'FOAM', 'BLASTER'
    ph = loc if n else 0
    big = (str(int(100 * ease(ph / 1.4))) if msg == '100' else msg)
    cy = H * (.17 if port else .2)
    dark_title(im, ph if n else loc, 'THE UNDERWORKS', int(u * (.1 if port else .105)), (255, 200, 90), W / 2, H * (.09 if port else .12))
    ly = place(im, tag_layer(f'{big}  {sub}', int(u * (.085 if port else .08)), CREAM, (34, 22, 52), border=PINK), W / 2, H * (.86 if port else .84), ob((loc - .2) / .4))
    im = im.convert('RGBA'); im.alpha_composite(vignette(W, H)); im.alpha_composite(scanlines(W, H))
    return im.convert('RGB')
def a5():
    return dict(segs=[(315, .6, 0, 4.6, None), (308, .4, 4.6, 4.6, None)],
                ev=[(0, 'warn', .7), (4.6, 'warn', .7), (9.2, 'zap', .8), (11, 'zap', .8), (13.0, 'complete', .8)], music=('underworks', 0, 13.0), tail='menu')

# ----------------------------------------------------------------- 6 split screen
C6 = [[1, 6], [19, 23], [34, 52], [57, 46]]
def v6(t, W, H):
    u = min(W, H); port = H > W
    if t >= OUT_AT: return outro(t - OUT_AT, W, H)
    im = dots_bg(W, H, KRAFT, (178, 134, 86)).copy()
    if port: cells = [(60, 150 + r * 556, 960, 540) for r in range(3)]; lv = C6[:3]
    else:
        g = 14; cw, ch = (W - 3 * g) // 2, (H - 3 * g) // 2
        cells = [(g + (k % 2) * (cw + g), g + (k // 2) * (ch + g), cw, ch) for k in range(4)]; lv = C6
    for k, (x, y, w, h) in enumerate(cells):
        t0 = .6 + k * .45
        if t < t0: continue
        loc = t - t0; n = lv[k][int(loc / 5.4) % 2]; st = (1.0 + k * .7) + loc % 5.4
        c = cover(clip(n, st), w, h)
        place(im, framed(c, 8, 18) if False else framed(c, 6, 14), x + w / 2, y + h / 2, ob(loc / .4))
    place(im, tag_layer('FOLD. FLIP. RUN.', int(u * (.075 if port else .07)), INK, YEL), W / 2, H * (.085 if port else .5), ob((t - 2.0) / .5), rot=-2)
    if port: place(im, txt_layer('PAPER MILL 404', int(u * .09), CREAM), W / 2, H * .965, 1)
    return im
def a6():
    return dict(segs=[(C6[0][0], 1.0, .6, 5.4, None), (C6[0][1], 1.0, 6.0, 5.4, None)],
                ev=[(.6 + k * .45, 'tap', .7) for k in range(4)] + [(2.0, 'unlock', .7), (OUT_AT, 'complete', .8)], music=('special', 0, OUT_AT), tail='menu')

# ----------------------------------------------------------------- 7 gallery
C7 = [('01-home', 'Paper-craft worlds'), ('02-play-world-1', 'Play & explore'), ('04-underworks-zones', '15 Underworks zones'),
      ('05-special-edition', 'Special Edition packs'), ('06-dasara-pack', 'Festive packs'), ('09-boss', 'Boss fights'), ('08-level-select', 'Find your level')]
def v7(t, W, H):
    u = min(W, H); port = H > W
    if t >= 12.4: return outro(t - 12.4, W, H)
    im = dots_bg(W, H, KRAFT, (178, 134, 86)).copy()
    per = 1.75; i = min(6, int(t / per)); loc = t - i * per
    cw = int(W * (.95 if port else .66))
    for k in (i - 1, i):
        if k < 0 or k >= len(C7): continue
        l = t - k * per
        if k == i: x = (1 - oc(l / .5)) * W * .9; r = -2 + 9 * (1 - oc(l / .5)); a = 1
        else: x = -oc((l - per) / .4) * W * .9 if False else -oc(l - per + .0 + 0.0) * 0; a = 1
        if k == i - 1: x = -ease((l - per) / .4) * W * 1.0; r = -2 - 8 * ease((l - per) / .4)
        place(im, card_layer(C7[k][0], cw), W / 2 + x, H * (.5 if port else .47), 1, rot=r)
    place(im, tag_layer(C7[i][1], int(u * (.065 if port else .06)), INK, YEL), W / 2, H * (.86 if port else .9), ob((loc - .25) / .35), rot=1.5)
    place(im, txt_layer('PAPER MILL 404', int(u * (.1 if port else .075)), CREAM), W / 2, H * (.1 if port else .08), 1)
    return im
def a7():
    return dict(segs=[], ev=[(i * 1.75 + .3, 'tap', .8) for i in range(7)] + [(12.4, 'complete', .8)], music=('menu', 0, 12.4), tail='menu')

# ----------------------------------------------------------------- 8 pay once
C8 = [('PAY ONCE.', 'No subscriptions. Ever.', ORANGE, 'pip'), ('NO ADS.', 'Not a single one.', TEAL, 'racer'),
      ('100% OFFLINE.', 'Play anywhere.', PURPLE, 'spring'), ('310 LEVELS.', '5 worlds · Underworks · packs', PINK, 'box')]
def v8(t, W, H):
    u = min(W, H); port = H > W
    if t >= 12.4: return outro(t - 12.4, W, H, 'Fold. Explore. Escape the mill.')
    i = min(3, int(t / 3.1)); loc = t - i * 3.1; big, sub, col, fm = C8[i]
    im = Image.new('RGB', (W, H), col)
    bgc = blurbg(clip([6, 23, 52, 101][i], 1 + loc), W, H, .1); im = Image.blend(im, bgc, .22)
    r = oc(loc / .5) * math.hypot(W, H)  # wipe circle of the new colour
    if i > 0:
        old = C8[i - 1][2]; o = Image.new('RGB', (W, H), old); m = Image.new('L', (W, H), 0)
        rr = (1 - oc(loc / .5)) * math.hypot(W, H); cx, cy = (W * .78, H * .7)
        ImageDraw.Draw(m).ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=255); im.paste(o, (0, 0), m)
    sz = int(u * (.115 if port else .1))
    if len(big) > 10 and port: sz = int(u * .095)
    place(im, txt_layer(big, sz, CREAM, INK, sw=sz // 8), W / 2 if port else W * .38, H * (.3 if port else .4), ob(loc / .45), rot=-3)
    place(im, tag_layer(sub, int(u * .045), INK, CREAM, border=INK), W / 2 if port else W * .38, H * (.42 if port else .58), ob((loc - .2) / .4), rot=1.5)
    bob = math.sin(t * 4) * u * .012
    place(im, form(fm, u * (.34 if port else .36)), W / 2 if port else W * .78, H * (.72 if port else .5) + bob, ob((loc - .1) / .5), rot=math.sin(t * 2) * 4)
    return im
def a8():
    return dict(segs=[], ev=[(0.2, 'unlock', .8), (3.3, 'key', .8), (6.4, 'switch', .8), (9.5, 'battery', .9), (12.4, 'complete', .8)], music=('toy_vault', 0, 12.4), tail='menu')

CONCEPTS = {1: ('Hero-Reel', v1, a1), 2: ('Fold-Into-Anything', v2, a2), 3: ('Worlds-Tour', v3, a3), 4: ('Festive-Packs', v4, a4),
            5: ('Underworks-Dark', v5, a5), 6: ('Split-Screen-Rush', v6, a6), 7: ('Paper-Gallery', v7, a7), 8: ('Pay-Once-No-Ads', v8, a8)}

# ----------------------------------------------------------------- audio
def build_audio(spec, path):
    SR = bv.SR; buf = array.array('f', [0.0]) * int((DUR + .5) * SR)
    if spec['music']:
        tr, off, dur = spec['music']; bv.mix_item(buf, 0, dur, tr, [], .55)
    for n, st, on, dur, tr in spec['segs']:
        meta = json.load(open(f'{FR}/{n}.json'))
        cues = [(f - int(st * FPS), c, v) for f, c, v in meta['cues'] if st * FPS <= f < (st + dur) * FPS]
        bv.mix_item(buf, on, dur, tr, cues, .5, .8)
    for t, nm, v in spec['ev']:
        s = bv.wav(f'sfx/{nm}.wav'); n0 = int(t * SR)
        for j, x in enumerate(s):
            if n0 + j >= len(buf): break
            buf[n0 + j] += x * v * 1.1
    if spec.get('tail'):
        t0 = spec['ev'][-1][0]; bv.mix_item(buf, t0, DUR - t0, spec['tail'], [], .5)
    n_in, n_out = int(.2 * SR), int(.9 * SR); end = int(DUR * SR)
    for i in range(n_in): buf[i] *= i / n_in
    for i in range(n_out): buf[end - i - 1] *= i / n_out
    bv.write_audio(buf[:end], path)

# ----------------------------------------------------------------- render
_job = None
def work(i):
    fn, W, H = _job; return fn(i / FPS, W, H).tobytes()

def render(cid, port):
    global _job
    name, fn, af = CONCEPTS[cid]; W, H = (1080, 1920) if port else (1920, 1080)
    tag = 'portrait' if port else 'landscape'
    out = f'{OUT}/{tag}/{cid:02d}-{name}-{tag}.mp4'
    wav = f'/tmp/claude-1001/s/224203480185/scratchpad/pm_a{cid}.wav'
    if not os.path.exists(wav): build_audio(af(), wav)
    _job = (fn, W, H)
    for crf in (27, 30, 33):
        p = subprocess.Popen(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                              '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '112k', '-ar', '44100', '-ac', '2',
                              '-t', str(DUR), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        with Pool(26) as pool:
            for b in pool.imap(work, range(int(DUR * FPS)), chunksize=6): p.stdin.write(b)
        p.stdin.close(); p.wait()
        mb = os.path.getsize(out) / 1048576; print(out, '%.1f MB crf%d' % (mb, crf), flush=True)
        if mb <= 5: break

if __name__ == '__main__':
    ids = [int(a) for a in sys.argv[1:]] or sorted(CONCEPTS)
    for c in ids:
        for port in (False, True): render(c, port)
