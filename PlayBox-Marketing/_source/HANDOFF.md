# PlayBox marketing kit: handoff (regenerate after the UI redesign)

You are picking up work done in another session. The PlayBox app UI has changed completely, so every
marketing asset that shows the app screens must be rebuilt from NEW captures taken on a Pixel 9a.
Nothing in this folder needs to be redesigned: the generators exist, they just need new screenshots.

## Paths
- App repo: `/home/subrahmanyahegde/Desktop/flutter_projects/subshegde/playbox-mini-games` (Flutter app in `playbox/`)
- Generators (Python 3.12, Pillow 10 + ffmpeg only, NO numpy): `~/Desktop/PlayBox-Marketing/_source/`
- Outputs: `~/Desktop/PlayBox-Marketing/{videos,images,gifs}/`
- Play Store art goes into the repo: `playbox/store/google-play/screenshots/{phone,tablet-7,tablet-10}/*.jpg`
  and `playbox/store/google-play/feature-graphic-all-games-1024x500.png`
- Unrelated and finished, do not touch: `~/Desktop/SilentSignalPro-Marketing/`

## What the generators read from the app repo (see `lib.py` top)
- `playbox/store/website/screenshots/<NN-name>.png`: phone captures, **1080x2424** (Pixel 9a). The device frame
  (`Device` in `lib.py`) assumes that aspect (1080/2424).
- `playbox/assets/previews/*.webp`: 720x480 game art cards (30 games; regenerate with `make previews` in `playbox/` if art changed)
- `playbox/assets/brand/app_icon_1024.png`, `playbox/assets/fonts/{boogaloo,rubik,space_mono,inter}`, `playbox/assets/sfx/*.wav`

### Screens the code uses by filename (keep these names, recapture each one)
| File | Must show |
|---|---|
| `04-home.png` | Home tab (hero, daily challenge, weekly goals) |
| `06-games-library.png` | Games tab, search + collections + list |
| `07-games-arcade.png` | Games tab, PlayBox Arcade collection selected |
| `10-play-star-siege.png` | Star Siege gameplay |
| `11-play-air-hockey.png` | Air Hockey vs AI |
| `12-play-connect-four.png` | Connect Four vs AI |
| `13-profile.png` | Profile, stats, achievements |
| `14-nearby.png` | Nearby: host or join a room |
| `17-home-dark.png` | Home in the Black (dark) theme |
Other existing captures (`01-03` welcome, `05`, `08`, `09`, `15`, `16`, `18`) are not used by the generators; refresh them too if cheap.
If the new UI has no screen that matches a name/headline, change the headline in `playstore_shots.py` (`PAGES`) and the scene
captions in `pb_a.py` / `pb_b.py` so text still matches what the screen shows. Check the claims on the slides
(30 games, 6 themes, Easy/Medium/Hard, nearby needs no internet) against the new app before shipping.

## How to capture on the Pixel 9a (clean status bar, as in `store/website/README.md`)
```
adb devices
adb shell settings put global sysui_demo_allowed 1
adb shell am broadcast -a com.android.systemui.demo -e command enter
adb shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 1200
adb shell am broadcast -a com.android.systemui.demo -e command battery -e level 100 -e plugged false
adb shell am broadcast -a com.android.systemui.demo -e command network -e wifi show -e level 4
adb shell am broadcast -a com.android.systemui.demo -e command network -e mobile show -e datatype none -e level 4
adb shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false
adb exec-out screencap -p > playbox/store/website/screenshots/04-home.png     # one per screen
adb shell am broadcast -a com.android.systemui.demo -e command exit               # when done
```
Light theme unless the file is `*-dark`. Verify each PNG is exactly 1080x2424 and shows no debug banner, no test-ad
label, no real player names or personal data.

## Regenerate (all scripts run from `_source/`; the new session has no scratch dir, so fix these two paths first)
1. `run_videos.py`: change `WORK = pathlib.Path('/tmp/claude-1001/.../pbwork')` to `/tmp/pbwork`.
2. `feature_graphic.py`: remove or repoint the second `im.save('/tmp/claude-1001/...')` preview line.
3. Run:
```
cd ~/Desktop/PlayBox-Marketing/_source
python3 run_videos.py            # 10 concepts x 4 formats = 40 mp4 (~6 min). Args: concept numbers (01..10) and/or format names
python3 run_images.py            # 13 designs x 4 sizes = 52 jpg
python3 run_gifs.py              # 6 gifs
python3 playstore_shots.py       # writes into the repo: phone / tablet-7 / tablet-10 (8 each); add arg `phone` to also redo phone
python3 feature_graphic.py       # 1024x500 PNG into the repo store folder
```
Note: `playstore_shots.py` only rebuilds the tablet folders unless you pass `phone` on the command line.
Delete `__pycache__` folders before committing.

## Files
- `lib.py` drawing + fake-3D (`Device`, `tilt_img`, `put_device`, `extrude`, `game_card`, fonts via the `weight` string:
  `Boogaloo`, `Rubik`, `Mono`, `Medium`, `Bold`, `SemiBold`)
- `audio.py` pure-python synth (chiptune, sfx, reverb) -> stereo wav; can mix the app's own `assets/sfx/*.wav`
- `common.py` `Lay` layout helper (`port = H >= 0.9*W`), `end_card`, `vignette`, `stars`
- `pb_a.py` videos 1-5 (Box Burst, 3D Card Carousel, Arcade CRT, Isometric Tower, Connect Four 3D)
- `pb_b.py` videos 6-10 (Tumbling Dice, Neon Lane Runner, Nearby Battle, 3D Level Road, Slot Machine)
- `run_videos.py` formats: mobile-portrait 1080x1920, mobile-landscape 1920x1080, tablet-portrait 1200x1920,
  tablet-landscape 1920x1200; 30 fps, x264 crf 27, aac 112k, ~15 s each
- `run_images.py`, `run_gifs.py`, `playstore_shots.py`, `feature_graphic.py` as above
Each scene is `v_xxx(Lay) -> (duration, draw(t) -> PIL image)` with a matching `a_xxx() -> Track` for audio.

## Gotchas learned (save yourself the debugging)
- `aa(w, h, fn, ss)` hands `fn(draw, s)`: ALL coordinates inside `fn` must be multiplied by `s`, or the shape draws tiny in a corner.
- Rubik has no star glyph: draw a polygon (`star_poly` in `pb_b.py`).
- In `playstore_shots.py` the page list is `PAGES` (a name clash with `lib.SHOTS` once broke it).
- Tablet store shots draw a tablet frame; the app screen is the phone capture centred with edge colours extended
  (`tablet_screen`). They are not real tablet captures. If Play review wants real tablet UI, capture at tablet size
  (`adb shell wm size 1600x2560` and `wm density 280`, capture, then `wm size reset` and `wm density reset`) and feed those instead.
- After regenerating, LOOK at contact sheets of frames from every video and every image (text overlaps, cropped devices,
  the new UI looking wrong in the 3D tilt). Layout was tuned to the old screens.

## Hard constraints (GitHub)
- Every file stays small (videos are 1-4 MB each now). Whole kit ~100 MB. No file near 100 MB.
- The repo CI no longer uploads artifacts (storage saved); do not add artifact uploads back.
- Publishing the marketing folder: the target repo is large, so use a shallow sparse clone, never a full clone:
```
git clone --depth 1 --filter=blob:none --sparse https://github.com/hegdev2026/Daily-Videos-social-media.git dvsm-push
cd dvsm-push && git config http.postBuffer 524288000
cp -r ~/Desktop/PlayBox-Marketing .
git add --sparse PlayBox-Marketing     # --sparse is required or git silently adds nothing
git commit -m "PlayBox: marketing kit refresh" && git push origin main
```
Do not commit or push anything unless the user asks.
