"""Upscale each animated clip and slow it smoothly to the length of its slot in the song.

Usage: python smooth.py specs/01.json    writes work/<n>/smooth/shot_XX.mp4 at 30 fps
"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import imageio.v3 as iio
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assemble import FADE, FPS, STUDIO, UPSCALER, timeline


def writer(path, w, h, fps):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "fast",
                             "-crf", "14", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)


def upscale(model, src, dst):
    frames = iio.imread(src)[6:]  # the first frames still carry the look of the source picture
    out = None
    with torch.no_grad():
        for f in frames:
            x = torch.from_numpy(f.copy()).cuda().permute(2, 0, 1)[None].half() / 255
            y = (model(x)[0].clamp(0, 1) * 255).byte().permute(1, 2, 0).cpu().numpy()
            if out is None:
                out = writer(dst, y.shape[1], y.shape[0], 24)
            out.stdin.write(y.tobytes())
    out.stdin.close()
    assert out.wait() == 0
    return len(frames)


def stretch(job):
    src, dst, factor, length = job
    vf = (f"setpts={factor:.6f}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
          f"tpad=stop_mode=clone:stop_duration=1")
    part = dst.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", vf, "-t", f"{length:.3f}",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", str(part)],
                   check=True)
    part.rename(dst)
    print(dst.name, flush=True)


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    work = STUDIO / "work" / Path(sys.argv[1]).stem
    big, out = work / "clips_2x", work / "smooth"
    big.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    from spandrel import ModelLoader
    model = ModelLoader().load_from_file(UPSCALER).cuda().eval().half()

    cuts = timeline(spec) + [(None, spec["music"]["duration"])]
    longest = {}  # a scene reused later gets one clip, long enough for its longest slot
    for (shot, start), (_, end) in zip(cuts, cuts[1:]):
        longest[shot] = max(longest.get(shot, 0), end - start + FADE)
    with ThreadPoolExecutor(6) as pool:  # smoothing runs on the CPU while the GPU upscales the next clip
        running = []
        for shot, length in longest.items():
            name = f"shot_{shot:02d}.mp4"
            src = work / "clips" / name
            if not src.exists() or (out / name).exists():
                continue
            n = upscale(model, src, big / name)
            running.append(pool.submit(stretch, (big / name, out / name, max(1.0, length / (n / 24)), length)))
        for job in running:
            job.result()


if __name__ == "__main__":
    main()
