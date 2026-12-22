import multiprocessing as mp
import pathlib
import subprocess
import sys
import time

import pb_a as A
import pb_b as B
from common import Lay

OUT = pathlib.Path.home() / 'Desktop/PlayBox-Marketing/videos'
WORK = pathlib.Path('/tmp/pbwork')
WORK.mkdir(parents=True, exist_ok=True)
FPS = 30
CONCEPTS = [
    ('01', 'Box-Burst', A.v_box, A.a_box),
    ('02', '3D-Card-Carousel', A.v_ring, A.a_ring),
    ('03', 'Arcade-CRT-Cabinet', A.v_crt, A.a_crt),
    ('04', 'Isometric-Tower-Stack', A.v_tower, A.a_tower),
    ('05', 'Connect-Four-3D', A.v_c4, A.a_c4),
    ('06', 'Tumbling-3D-Dice', B.v_dice, B.a_dice),
    ('07', 'Neon-Lane-Runner', B.v_run, B.a_run),
    ('08', 'Nearby-Battle', B.v_vs, B.a_vs),
    ('09', '3D-Level-Road', B.v_road, B.a_road),
    ('10', 'Slot-Machine-Surprise', B.v_slot, B.a_slot),
]
FORMATS = {'mobile-portrait': (1080, 1920), 'mobile-landscape': (1920, 1080), 'tablet-portrait': (1200, 1920), 'tablet-landscape': (1920, 1200)}
_draw = None


def _work(i):
    return _draw(i / FPS).tobytes()


def make_audio(c):
    p = WORK / f'{c[0]}.wav'
    c[3]().master(p)
    return str(p)


def render(c, fmt):
    global _draw
    num, name, vfn, _ = c
    W, H = FORMATS[fmt]
    d = OUT / fmt
    d.mkdir(parents=True, exist_ok=True)
    out = d / f'PlayBox_{num}_{name}_{fmt}.mp4'
    dur, draw = vfn(Lay(W, H, 'tablet' if fmt.startswith('tablet') else 'phone'))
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
