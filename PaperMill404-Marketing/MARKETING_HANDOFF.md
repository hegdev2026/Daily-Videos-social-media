# Marketing kit handoff (videos, GIFs, image posts, store screenshots)

Reference for a future Claude session on any PC or project. It describes how the
SilentSignal Pro, PlayBox and Paper Mill 404 kits were made and how to repeat it.

## Where everything lives

| Kit | Folder | Public copy |
|---|---|---|
| SilentSignal Pro | `SilentSignalPro-Marketing/` | github.com/hegdev2026/Daily-Videos-social-media |
| PlayBox | `PlayBox-Marketing/` | same repo |
| Paper Mill 404 | `PaperMill404-Marketing/` | same repo |

Each kit has `videos/`, `images/`, `gifs/`, `_source/` (the generator scripts) and a README.
**Start from the `_source/` of the closest kit and copy it.** On a new PC, get it with the
sparse-clone trick below. The repo is huge.

```
git clone --depth 1 --filter=blob:none --sparse https://github.com/hegdev2026/Daily-Videos-social-media dvsm
cd dvsm && git sparse-checkout add PlayBox-Marketing/_source PaperMill404-Marketing/_source SilentSignalPro-Marketing/_source
```

## Tooling (no numpy, no Blender, no After Effects)

Python 3 + **Pillow** + **ffmpeg** only. Frames are drawn with Pillow in a
`multiprocessing.Pool` (about 26 workers) and piped as raw RGB into ffmpeg.
Encode: libx264 crf 27 (retry 30, 33 if over 5 MB), preset medium, 30 fps, aac 112k stereo
44.1 kHz, `-movflags +faststart`. Typical result: 1-4 MB per 15 s video.

Audio is synthesised in pure Python (`audio.py`: tone, pluck, bell, pad, bass, kick, snare,
hat, whoosh, riser, impact, pop, chime, zap, plus chiptune voices) and written to a wav.
Games that ship their own music and sfx (Paper Mill) mix those instead.

## The scene pattern

Each concept is a function `v_xxx(t, W, H) -> PIL RGB image` plus an audio spec.
`port = H > W` switches layout, so one function yields landscape and portrait.
Helpers: `place()` (scale, rotate, alpha), `tag_layer()` (paper label), `txt_layer()`
(outlined text), `framed()` (card with shadow), `cover()` (crop to fill), `blurbg()`
(blurred background for portrait), easing (`ease`, `oc`, `ob` = out-back).
Fake-3D: perspective-transform a device or screenshot (`Image.transform(PERSPECTIVE)`),
stack darker copies for thickness, add a shadow and reflection.

## Recipe for a new project

1. **Inputs.** Collect real screenshots, icon, fonts and brand colours. For a game, film
   real gameplay if the repo has a bot or replay tool (Paper Mill: `tool/videos`). For an app,
   capture a device (see the Pixel 9a notes in `PlayBox-Marketing/_source/HANDOFF.md`).
2. **Copy `_source/`** from the nearest kit, then fix paths, fonts, colours, copy text.
3. **Pick 8-10 concepts that look different.** Do not repeat one template. Used so far:
   hero orbit, neon synthwave, isometric city, coverflow, kinetic type, glitch,
   light-speed tunnel, 3D padlock, split screen, gallery of tilted cards, price pitch
   (colour wipes), festive packs, dark theme with scanlines and vignette, arcade CRT, dice, slots.
4. **Formats.** Phone: 1080x1920 and 1920x1080. Tablet: 1200x1920 and 1920x1200 (only if asked).
   Images: square 1080, 4:5 1080x1350, story 1080x1920, landscape 1920x1080.
   GIFs: 540-640 px, 3 s, palette-optimised (ffmpeg palettegen/paletteuse).
5. **Contact-sheet check before the full render.** Render frames at t = 1, 3.5, 6.5, 9.5, 11.5,
   13.8 for every concept in both shapes, tile them, and look. Most bugs (overlaps, cut-off
   text, objects too big) show up here. Then render everything (about 3 min for 16 videos).
6. **Verify.** `volumedetect` shows audio is not silent. Check duration with ffprobe and every
   file's size. Fix layout bugs, then re-render only those concepts (`python3 pm_videos.py 3 5`).
7. **Size limits for GitHub.** Keep each file under about 5 MB and the kit around 50-100 MB.
   GitHub warns at 50 MB per file and blocks at 100 MB.

## Store screenshots (Play Console)

Marketing-style 8 images per device class: phone 1080x1920, 7" tablet 1200x1920, 10" tablet
1600x2560. Draw a device frame around the screen, a caption on top and a gradient background.
There is no real tablet capture, so the phone capture is centred with its edge colours
extended, and the README states that. Feature graphic is 1024x500 (PNG, no alpha).

## Gotchas learned

- Pillow `rrect` with a tiny height and a big radius raises "y1 must be >= y0". Clamp the radius.
- The Rubik font has no star glyph. Draw a polygon instead.
- `aa()` supersampled shapes: multiply every coordinate by the scale or the shape is drawn tiny.
- `max()` of an empty list crashes before the first caption. Use `max([...] or [0])`.
- A list named like a module global (for example `SHOTS`) shadowed a path constant once.
- Do not hard-code level or clip numbers that were never rendered (a missing frame file
  raises FileNotFoundError). Check which clips exist first.
- Clamp indexes of timed lists, because the last card runs to t = n x period.
- Portrait video of a landscape game is a 16:9 strip on a blurred background. Say so.
- Do not leave "Get it on Google Play" on a game that is not live. Paper Mill says "COMING SOON".
- Repo-specific: Paper Mill's `tool/videos/build_videos.py` writes straight into the
  Daily-Videos repo (hard-coded OUT). Do not reuse it blindly. Its frames are gitignored and
  about 1 GB for 21 levels.

## Git and CI rules the user set

- **Never commit or push unless asked.** Give the commands instead.
- **No `actions/upload-artifact` in CI** (no GitHub Actions storage). SilentSignal Pro and
  PlayBox workflows had these removed. Crashlytics symbol upload stays.
- Pushing a kit to the public repo without cloning it all (the `--sparse` flag is required,
  or git silently adds nothing):

```
cd ~/Desktop/dvsm-push          # sparse clone made with the command above
git pull --rebase origin main
cp -r ~/Desktop/<Project>-Marketing .
find <Project>-Marketing -name __pycache__ -type d -exec rm -rf {} +
git add --sparse <Project>-Marketing
git commit -m "<Project>: marketing kit"
git push origin main
```

## Privacy

Do not send project names, emails or personal details to external services. Rendering is
fully local, so nothing needs to leave the machine.

## Prompt to give a new Claude session

> Read docs/MARKETING_HANDOFF.md. Make a marketing kit for <project> at
> ~/Desktop/<Project>-Marketing: 8-10 different-style videos (landscape + portrait), images,
> GIFs, each file small for GitHub. Use the real screenshots in <path>. Brand colours <...>.
> The game/app is <live | coming soon>. Do not commit or push.
