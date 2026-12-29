"""Cut the video: upscale stills, move the camera, mix song + effects, make the thumbnail.

Usage: python assemble.py specs/01.json work/01/music/take_1101.wav
Animated clips (animate.py, then smooth.py) in work/<n>/smooth replace the matching still.
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx

ROOT = Path(__file__).resolve().parent.parent
STUDIO = Path.home() / "new-rhymes-studio"
FPS, W, H, FADE = 30, 1920, 1080, 0.6
MAX_BYTES = 95 * 10**6
UPSCALER = STUDIO / "weights" / "RealESRGAN_x2plus.pth"
FONT = STUDIO / "weights" / "Fredoka.ttf"


def upscale_all(src, dst):
    """Real-ESRGAN x2 (BSD-3), in tiles to fit the GPU."""
    todo = [p for p in sorted(src.glob("*.png")) if p.name.startswith(("shot_", "thumb")) and not (dst / p.name).exists()]
    if not todo:
        return
    from spandrel import ModelLoader
    model = ModelLoader().load_from_file(UPSCALER).cuda().eval().half()
    dst.mkdir(parents=True, exist_ok=True)
    for p in todo:
        x = torch.from_numpy(np.array(Image.open(p).convert("RGB"))).cuda().permute(2, 0, 1)[None].half() / 255
        h, w = x.shape[2:]
        out = torch.zeros(1, 3, h * 2, w * 2, device="cuda").half()
        tile, pad = 384, 16
        with torch.no_grad():
            for y in range(0, h, tile):
                for z in range(0, w, tile):
                    y0, z0 = max(y - pad, 0), max(z - pad, 0)
                    piece = model(x[:, :, y0:min(y + tile + pad, h), z0:min(z + tile + pad, w)])
                    ch, cw = min(tile, h - y) * 2, min(tile, w - z) * 2
                    oy, ox = (y - y0) * 2, (z - z0) * 2
                    out[:, :, y * 2:y * 2 + ch, z * 2:z * 2 + cw] = piece[:, :, oy:oy + ch, ox:ox + cw]
        Image.fromarray((out[0].clamp(0, 1) * 255).byte().permute(1, 2, 0).cpu().numpy()).save(dst / p.name)
    del model
    torch.cuda.empty_cache()


def load(path):
    return torch.from_numpy(np.array(Image.open(path).convert("RGB"))).cuda().permute(2, 0, 1)[None].float() / 255


def view(img, zoom, cx, cy):
    """A 16:9 window of img at sub-pixel precision, so slow moves do not judder."""
    ih, iw = img.shape[2:]
    sx = min(1.0, (ih * W / H) / iw) / zoom
    sy = min(1.0, (iw * H / W) / ih) / zoom
    theta = torch.tensor([[[sx, 0, (1 - sx) * (2 * cx - 1)], [0, sy, (1 - sy) * (2 * cy - 1)]]],
                         device="cuda", dtype=torch.float32)
    grid = F.affine_grid(theta, (1, 3, H, W), align_corners=False)
    return F.grid_sample(img, grid, mode="bicubic", padding_mode="border", align_corners=False).clamp(0, 1)


MOVES = [  # (zoom0, x0, y0, zoom1, x1, y1)
    (1.00, .5, .5, 1.14, .5, .45),
    (1.14, .5, .45, 1.00, .5, .5),
    (1.12, .15, .5, 1.12, .85, .5),
    (1.02, .5, .6, 1.16, .55, .4),
    (1.12, .85, .5, 1.12, .15, .5),
]


class Shot:
    def __init__(self, index, stills, clips):
        self.move = MOVES[index % len(MOVES)]
        clip = clips / f"shot_{index:02d}.mp4"
        self.frames = None
        if clip.exists():  # already timed to its slot by smooth.py
            import imageio.v3 as iio
            self.frames = iio.imiter(clip)
            self.index, self.last = -1, None
        else:
            self.img = load(stills / f"shot_{index:02d}.png")

    def frame(self, t, length):
        u = min(max(t / length, 0), 1)
        if self.frames is not None:
            want = int(t * FPS + 0.5)
            while self.index < want:  # read forwards only, one frame in memory
                nxt = next(self.frames, None)
                if nxt is None:
                    break
                self.last, self.index = nxt, self.index + 1
            x = torch.from_numpy(self.last.copy()).cuda().permute(2, 0, 1)[None].float() / 255
            return view(x, 1.0 + 0.04 * u, .5, .5)
        u = u * u * (3 - 2 * u) * 0.5 + u * 0.5
        z0, x0, y0, z1, x1, y1 = self.move
        return view(self.img, z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)


def timeline(spec):
    """[(shot number, start seconds)] following the sung sections, cuts snapped to the beat."""
    beat, DURATION = 60 / spec["music"]["bpm"], spec["music"]["duration"]
    sections = spec.get("sections") or [[DURATION, list(range(len(spec["shots"])))]]
    out, begin = [], 0
    for end, shots in sections:
        step = (end - begin) / len(shots)
        out += [(shot, round((begin + k * step) / beat) * beat) for k, shot in enumerate(shots)]
        begin = end
    return out


def render(spec, stills, clips, audio, out, kbps):
    DURATION = spec["music"]["duration"]
    order = [shot for shot, _ in timeline(spec)]
    starts = [start for _, start in timeline(spec)] + [DURATION]
    n = len(order)
    enc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(audio), "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", f"{kbps}k",
         "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-t", str(DURATION), "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    shots, i = {}, 0
    for f in range(DURATION * FPS):
        t = f / FPS
        while t >= starts[i + 1]:
            shots.pop(i, None)
            i += 1
        cur = shots.get(i) or shots.setdefault(i, Shot(order[i], stills, clips))
        img = cur.frame(t - starts[i], starts[i + 1] - starts[i] + FADE)
        left = starts[i + 1] - t
        if left < FADE and i + 1 < n:  # cross-fade into the next shot
            nxt = shots.get(i + 1) or shots.setdefault(i + 1, Shot(order[i + 1], stills, clips))
            img = torch.lerp(img, nxt.frame(0, 1), 1 - left / FADE)
        img = img * min(1, t / 1.0, (DURATION - t) / 1.5)
        enc.stdin.write((img[0] * 255).byte().permute(1, 2, 0).cpu().numpy().tobytes())
    enc.stdin.close()
    if enc.wait():
        sys.exit("ffmpeg failed")


def mix(spec, song_path, out_dir):
    song, sr = sf.read(song_path, always_2d=True)
    assert sr == sfx.SR, f"expected 48 kHz, got {sr}"
    DURATION = spec["music"]["duration"]
    n = DURATION * sr
    song = np.pad(song[:n], ((0, max(0, n - len(song))), (0, 0)))
    fx = sfx.track(DURATION, [(start, spec["shots"][shot][1]) for shot, start in timeline(spec)],
                   kind=spec.get("sfx", "jungle"))
    total = song * 0.95 + fx * 0.6
    total /= max(1.0, np.abs(total).max() / 0.97)
    sf.write(out_dir / "mix.wav", total, sr)
    sf.write(out_dir / "sfx.wav", fx * 0.6, sr)
    return out_dir / "mix.wav"


def thumbnail(title, art, out, text_bottom, outline="#14361F"):
    """Title in the sky: every letter stays above text_bottom, clear of the animals' faces."""
    img = Image.open(art).convert("RGB").resize((1280, 720), Image.LANCZOS)
    draw = ImageDraw.Draw(img)
    words = title.split()
    half = (len(words) + 1) // 2
    layouts = [[title], [" ".join(words[:half]), " ".join(words[half:])]]

    def fit(lines):
        for size in range(150, 40, -2):
            font = ImageFont.truetype(str(FONT), size)
            font.set_variation_by_name("Bold")
            boxes = [draw.textbbox((640, 20 + k * size * 0.92), s, font=font, anchor="ma", stroke_width=12)
                     for k, s in enumerate(lines) if s]
            if all(b[0] >= 30 and b[2] <= 1250 and b[3] <= text_bottom for b in boxes):
                return size, font, lines
        return 0, None, lines

    size, font, lines = max((fit(l) for l in layouts), key=lambda f: f[0])
    assert font, f"no room for the title above y={text_bottom}"
    colours = ["#FFE14A", "#FFFFFF"]
    if len(lines) == 1:
        x = 640 - draw.textlength(title, font=font) / 2
        done = ""
        # first words yellow, last word white; drawn whole first so the outline never cuts a letter
        draw.text((x, 20), title, font=font, fill=colours[0], stroke_width=12, stroke_fill=outline)
        done = " ".join(words[:-1]) + " "
        draw.text((x + draw.textlength(done, font=font), 20), words[-1], font=font, fill=colours[1])
    else:
        for k, (line, colour) in enumerate(zip(lines, colours)):
            draw.text((640, 20 + k * size * 0.92), line, font=font, fill=colour, anchor="ma",
                      stroke_width=12, stroke_fill=outline)
    img.save(out, quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("song")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    work = STUDIO / "work" / Path(a.spec).stem
    hi, clips, tmp = work / "upscaled", work / "smooth", work / "audio"
    tmp.mkdir(parents=True, exist_ok=True)
    title = spec["title"]
    out = ROOT / "videos" / f"{title}.mp4"
    (ROOT / "videos").mkdir(exist_ok=True)
    (ROOT / "thumbnails").mkdir(exist_ok=True)

    order = [shot for shot, _ in timeline(spec)]
    assert len(order) == len(set(order)), "a scene is used more than once"
    missing = [shot for shot in order if not (clips / f"shot_{shot:02d}.mp4").exists()]
    assert not missing, f"scenes without animation (no still pictures allowed): {missing}"
    upscale_all(work / "images", hi)
    thumbnail(title, hi / "thumb.png", ROOT / "thumbnails" / f"{title}_thumbnail.jpg", spec.get("thumbnail_text_bottom", 170),
              spec.get("thumbnail_outline", "#14361F"))

    audio = mix(spec, a.song, tmp)
    for kbps in (2200, 1800, 1400):
        render(spec, hi, clips, audio, out, kbps)
        if out.stat().st_size < MAX_BYTES:
            break
    size = out.stat().st_size
    assert size < MAX_BYTES, f"{out.name} is {size / 1e6:.1f} MB"
    print(f"{out} {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
