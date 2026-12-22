import multiprocessing as mp
import pathlib
import subprocess
import sys
import time

import scenes_a as A
import scenes_b as B
from common import Lay

OUT = pathlib.Path.home() / 'Desktop/SilentSignalPro-Marketing/videos'
WORK = pathlib.Path('/tmp/claude-1001/s/224203480185/scratchpad/work')
WORK.mkdir(parents=True, exist_ok=True)
FPS = 30
CONCEPTS = [
    ('01', 'Hero-Orbit', A.v_hero, A.a_hero),
    ('02', 'Neon-Synthwave', A.v_neon, A.a_neon),
    ('03', 'Isometric-Toy-City', A.v_iso, A.a_iso),
    ('04', '3D-Coverflow', A.v_flow, A.a_flow),
    ('05', 'Kinetic-3D-Type', A.v_kinetic, A.a_kinetic),
    ('06', 'Glitch-Loud-vs-Calm', B.v_glitch, B.a_glitch),
    ('07', 'Light-Speed-Tunnel', B.v_tunnel, B.a_tunnel),
    ('08', '3D-Padlock-Privacy', B.v_lock, B.a_lock),
    ('09', 'Night-Sky-Sleep', B.v_sleep, B.a_sleep),
    ('10', 'Tilted-3D-Map', B.v_map, B.a_map),
]
FORMATS = {  # name: (W, H, device kind)
    'mobile-portrait': (1080, 1920, 'phone'),
    'mobile-landscape': (1920, 1080, 'phone'),
    'tablet-portrait': (1200, 1920, 'tablet'),
    'tablet-landscape': (1920, 1200, 'tablet'),
}
_draw = None


def _work(i):
    return _draw(i / FPS).tobytes()


def make_audio(c):
    num, name, _, afn = c
    p = WORK / f'{num}.wav'
    if not p.exists():
        afn().master(p)
    return str(p)


def render(c, fmt):
    global _draw
    num, name, vfn, _ = c
    W, H, kind = FORMATS[fmt]
    d = OUT / fmt
    d.mkdir(parents=True, exist_ok=True)
    out = d / f'SilentSignalPro_{num}_{name}_{fmt}.mp4'
    dur, draw = vfn(Lay(W, H, kind))
    _draw = draw
    n = int(dur * FPS)
    p = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
         '-i', str(WORK / f'{num}.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '27', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart', '-shortest', str(out)], stdin=subprocess.PIPE)
    with mp.get_context('fork').Pool(26) as pool:
        for b in pool.imap(_work, range(n), chunksize=3):
            p.stdin.write(b)
    p.stdin.close()
    p.wait()
    print(out.name, f'{out.stat().st_size / 1e6:.1f} MB', flush=True)


if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a in {c[0] for c in CONCEPTS}]
    fmts = [a for a in sys.argv[1:] if a in FORMATS] or list(FORMATS)
    cs = [c for c in CONCEPTS if not only or c[0] in only]
    t0 = time.time()
    with mp.get_context('fork').Pool(10) as pool:
        pool.map(make_audio, cs)
    print('audio done', round(time.time() - t0), 's', flush=True)
    for c in cs:
        for fm in fmts:
            render(c, fm)
    print('all done', round(time.time() - t0), 's', flush=True)
