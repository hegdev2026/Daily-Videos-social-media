# Gravity Puff: project context for marketing and store work

Read this before making any marketing or store asset for Gravity Puff: posts, videos, ads,
banners, store screenshots, trailers, press kits or copy. It holds everything you need to stay
accurate and on-brand without opening the code. If something here disagrees with the app, the app
wins. Check `../google-play/listing.md` for the current store text.

---

## 1. The game in one breath

**Gravity Puff** is a free 2.5D physics puzzle-platformer for Android phones and tablets, played
in landscape. You guide **Pufi**, a round puff of fluff who can **flip gravity in four
directions** (up, down, left, right). In each level Pufi walks, jumps and switches gravity to
collect crystals and reach a portal, without touching spikes or falling out of the world.

- **Tagline:** *Flip Gravity. Explore Worlds. Save the Little Universe.*
- **Short pitch:** Flip gravity any way! 150 levels in 15 worlds, up to IMPOSSIBLE. Can you beat it?
- **Genre:** casual puzzle-platformer, one-thumb friendly, "easy to learn, hard to three-star".
- **Audience:** casual mobile players 8+, puzzle and platformer fans, people who like cute
  characters and short sessions (a level takes 10 to 60 seconds).
- **Price model:** free with ads. No in-app purchases. Ads never appear in the middle of a level.
- **Privacy:** no sign-in, no account, no server, no analytics. Progress stays on the device.
- **Offline:** fully playable offline.
- **Platform:** Android (Google Play). Built with Flutter and Flame.
- **Package id:** `com.hegdev.gravitypuff`.

## 2. How it plays (facts you can state)

- **Controls:** a virtual joystick to walk, a JUMP button, and gravity arrow buttons. Each level
  says which gravity directions are allowed (some only up/down, some all four).
- **Gravity switch:** the world's "down" changes instantly. Pufi falls toward the new floor. Walls
  and ceilings become floors. Switching in mid-air has a short cooldown, longer in harder worlds.
- **Crystals:** normal (blue), rare (pink) and hidden crystals. Some portals stay locked until you
  collect enough crystals (shown in the HUD as a lock with a count, e.g. "0/3").
- **Hazards:** spikes (touching them restarts the level), falling out of the world, slippery
  ice (Pufi slides and can barely stop), and **fire spitters**: metal nozzles on blocks that
  breathe a flame jet (1–6 tiles) on a fixed rhythm. The nozzle glows red just before each burst;
  cross in the gap. First met in 3-4 Upside Run ("Fire! It breathes in bursts. Cross in the
  gap."), also in 3-9, 4-4, 4-7, 5-3 (two jets taking turns) and 5-7.
- **Battery saver:** a Settings toggle caps the screen at 60 fps (high-refresh phones otherwise run
  at their top rate, e.g. 120 Hz).
- **Stars:** up to 3 per level: finish the level, collect every crystal, and finish inside the par
  time. Result screen: "Perfect!" for 3 stars.
- **Some levels forbid jumping:** "Your legs are tired: gravity only!"
- **Every level is proven solvable** by an automated solver, with every crystal, inside par time.
  You may say "every level is solvable" or "every level is beatable".

## 3. Worlds (15 worlds × 10 levels = 150 levels)

Worlds 6–15 (Extreme → Impossible) were added later: Lava Forge, Shifting Sands, Sunken Abyss,
Thorn Jungle, Storm Spire, Toxic Marsh, Clockwork Keep, Shadow Realm, Solar Crown, Void Core. Their
levels are built by the solver (longest 3-star routes it could prove), some as mirrored or
upside-down versions of other proven levels. A hard world opens only when the world before holds 20 of
its 30 stars. The first five worlds:

| # | World | Difficulty | Look | What is special |
|---|---|---|---|---|
| 1 | Green Meadows | Easy | Bright blue sky, green grass blocks, brown soil | Learn to walk, jump and flip |
| 2 | Crystal Cave | Medium | Deep purple cave, violet crystal-topped stone | Locked vaults, spike corridors, a no-jumping level |
| 3 | Sky Islands | Hard | Open pale sky, floating grass islands | Fall off an island and you are lost in the clouds; islands above are floors too |
| 4 | Frozen Mountain | Very Hard | Icy pale blue, snow-topped blocks, ice walls | Slippery ice, long gravity cooldowns, portals want most crystals |
| 5 | Nebula Rift | INSANE | Near-black space, purple and pink nebula glow, pink-topped blocks, ice ceilings | Open void, spikes on every surface, hidden crystals, portals want every crystal |

Worlds unlock in order: finish one to open the next. Each world has its own level map, drawn as
2.5D blocks of that world's terrain.

Notable level names you can use: *Gravity Box* (1-7), *Locked Vault* (2-4), *No Jumping* (2-5),
*Four Winds* (2-6), *Side Wind* (3-3), *Upside Run* (3-4), *Twin Towers* (3-5), *Avalanche*
(4-3), *Frozen Vault* (4-4), *Crevasse* (4-8), *Summit* (4-10), *Event Horizon* (5-1),
*Comet Trail* (5-5), *Supernova* (5-7), *The Singularity* (5-10, the final level).

## 4. Characters: the Pufis

Pufi is a round, fluffy puffball with a scalloped edge, big glossy eyes, pink cheeks, a small
smile, a white belly, tiny hands and feet, a little tuft on top and a curly tail with a glowing
orb at the tip. Moods: happy, surprised, sleepy, hurt, celebrate (arms up, big smile), focused.

**28 skins**, unlocked with collected crystals (cheapest first). Use these exact names:

| Skin | Fur | Pattern | Crystals |
|---|---|---|---|
| Blue Pufi (default) | #6FB8FF | plain | 0 |
| Pink Pufi | #FF9CC8 | plain | 3 |
| Green Pufi | #86DB7A | plain | 6 |
| Lemon Pufi | #FFE873 | plain | 9 |
| Mint Pufi | #8EEBD0 | spots | 12 |
| Peach Pufi | #FFB98A | plain | 15 |
| Lavender Pufi | #C3A8FF | plain | 18 |
| Golden Pufi | #FFD45E | plain | 21 |
| Cocoa Pufi | #B98A6B | spots | 25 |
| Cherry Pufi | #FF6B7A | plain | 28 |
| Ocean Pufi | #4FC3D9 | stripes | 32 |
| Winter Pufi | #EAF6FF | plain | 35 |
| Tiger Pufi | #FFA94D | stripes | 40 |
| Bubblegum Pufi | #FF8FE0 | spots | 45 |
| Lime Pufi | #C6F25E | stripes | 50 |
| Berry Pufi | #9B5DE5 | spots | 60 |
| Space Pufi | #3B3F8F | speckles (stars) | 70 |
| Coral Pufi | #FF8A65 | stripes | 80 |
| Midnight Pufi | #2B3A55 | speckles | 90 |
| Ember Pufi | #FF5E3A | stripes | 100 |
| Frost Pufi | #A8E6FF | speckles | 115 |
| Jade Pufi | #3FBF8A | spots | 130 |
| Nebula Pufi | #6A3FB8 | speckles | 150 |
| Shadow Pufi | #4A4A5A | spots | 170 |
| Sunset Pufi | #FFB36B | stripes | 200 |
| Royal Pufi | #3D5AFE | speckles | 230 |
| Starlight Pufi | #FFF1A8 | speckles | 260 |
| Rainbow Pufi | shifting rainbow | rainbow | 300 |

Transparent PNGs of every skin (happy and celebrate, 512 × 512) are rendered by
`flutter test tool/store/pufi_render_test.dart` into `tool/store/out/pufi/<skin>_<mood>.png`.
Always use these real renders. Never redraw Pufi in another style.

## 5. Progression and trophies

- **Crystals** are the currency: collected in levels, spent on skins. An optional rewarded ad
  gives a small crystal bonus (disclosed, never forced).
- **52 hard trophies** (7-day to 365-day streaks, every level at 3 stars) in 7 categories, shown as 2.5D hexagonal medals in bronze, silver, gold and
  diamond (10, 25, 50 and 100 trophy points):
  - Getting Started (First Steps, Hop!, Flip Side, Shiny!, Perfect Start, New Look)
  - Streaks (Warming Up 3 days, On Fire 7, Unstoppable 14, Dedicated 20, Legend of the Puff 30,
    Regular, Old Friend)
  - Exploration (Pathfinder, Meadow Explorer, ...)
  - Collector (Rare Gem, Gem Expert, Secret Finder, Treasure Hunter, Crystal Pocket to Crystal
    Mountain, Star Gazer, Star Catcher, Starlight)
  - Gravity Master (Topsy, Turvy, Gravity Guru, Master of Gravity, Bouncy, Spring Feet, Moon Boots)
  - Mastery (Perfectionist, Flawless Meadows, Untouchable, Ghost Walk, Quick Paws, Speed Puff,
    Never Give Up, Bounce Back, Encore)
  - Style (Dress Up, Fashionista, Wardrobe, Every Pufi)
- **Daily streak:** a 2.5D flame on the Trophies screen; play on consecutive days to keep it lit.
- An "Achievement unlocked!" toast slides in from the top when a trophy is earned.

## 6. Brand

**Personality:** cheerful, cosy, a little mischievous ("which way is down?"), never violent,
never scary. The difficulty is a playful challenge ("Can you beat it?"), not a threat.

**Colours** (from the app's theme; use these hex values):

| Role | Hex |
|---|---|
| Ink (dark text) | #1F2A44 |
| Primary blue | #4A8CFF (dark #2F64C9) |
| Accent yellow (stars, highlights) | #FFC93C (dark #D99A13) |
| Success green (CTA buttons) | #41C46B (dark #2A9450) |
| Violet | #8E6CF0 |
| Crystal cyan | #4FD8FF (dark #1FA6D6) |
| Nebula pink | #FF6FD8 (dark #D23FB0) |
| Sky gradient | #6EC3F7 → #DDF4FF |
| Night / nebula gradient | #0E0B2B → #3A1E6E |
| Brand gradient (icon, promo backgrounds) | #8E6CF0 → #4A8CFF → #3A3FC9 |

**Fonts** (bundled in `assets/fonts/`):
- *Boogaloo* for headlines and the logo.
- *Rubik* (Regular, Medium, SemiBold, Bold) for body text, buttons and labels.

**Logo / headline style:** "Gravity Puff" in Boogaloo, white letters with a thick #2F64C9 blue
outline, a yellow #FFC93C under-shadow and a soft drop shadow. Headlines in marketing use the same
treatment.

**App icon:** the blue Pufi inside a white two-arrow "flip" ring, with a cyan crystal in the
ring's gap, on the brand gradient. File: `../google-play/icon-512.png`. Do not alter it.

**Visual motifs:** floating 2.5D terrain blocks (top layer, soil front, wedge underneath), white
gravity arrows, glowing diamond crystals, soft clouds on light backgrounds, stars and pink glows
on dark ones, Pufis standing at every angle (gravity!).

**Voice and copy rules:**
- Short, warm, playful. Second person ("you decide where down is").
- Say "Pufi" (one character) and "Pufis" (plural, the skins).
- Write "INSANE" in capitals only for the Nebula Rift difficulty.
- Call to action: **"Free on Google Play"** (or "Get it on Google Play" when using Google's
  official badge, following Google's badge guidelines).

## 7. Claims: allowed and not allowed

Allowed (true): 15 worlds; 150 levels; every level solvable; 28 Pufis (2 free, the rest earned by hard goals, the Rainbow Pufi needs a 365-day streak); 52 trophies; save transfer between phones by save code (no account); daily streaks;
4-direction gravity; fire spitters; battery saver (60 fps) mode; works offline; no account; free; ads never mid-level; designed for phones
and tablets.

Not allowed (false or unverifiable): multiplayer, online leaderboards, cloud save, in-app
purchases, "no ads", "#1", download counts, ratings or reviews, awards, "more levels every week",
iOS availability, any partner or celebrity. Never use fake reviews or fake store badges or scores.
Never show screens or features that are not in the game.

## 8. Existing assets (start from these)

All paths are relative to this folder (`GravityPuff-Marketing/` in
[Daily-Videos-social-media](https://github.com/hegdev2026/Daily-Videos-social-media)). The game's
source is a separate repo (Gravity-Puff); `../assets/` and `tool/` below are in that repo.

| Path | What |
|---|---|
| `captures/phone/*.jpg` | 14 real phone captures, 2424 × 1080: home, gameplay in all 5 worlds, results "Perfect!", worlds list, level map, Pufi wardrobe, trophies |
| `captures/tablet/*.jpg` | 8 real tablet captures, 1728 × 1080 (16:10) |
| `captures/video/*.mp4` | Real gameplay recordings, 1920 × 856, 30 fps (see `README.md`) |
| `google-play/` | Icon, 2 feature graphics, 24 screenshots, listing, release notes |
| `posts/landscape`, `posts/portrait` | 10 + 10 social posts |
| `videos/landscape`, `videos/portrait` | 10 + 10 video edits |
| `assets/music/*.wav` (game repo) | The game's own music loops (menu, meadows) |
| `assets/sfx/*.wav` (game repo) | The game's own sound effects: flip, jump, crystal, rare, portal, star, win, unlock, hit |

Generators (Python + Pillow/numpy/imageio-ffmpeg, see `README.md`), in the game repo: `tool/store/kit.py`
(backgrounds, logo text, device frames, crystals, islands, arrows, Pufi sprites),
`make_store.py`, `shots.py`, `posts.py`, `make_videos.py`. Extend these, don't fork them, so
everything stays reproducible with `make store`.

## 9. Formats

| Asset | Size | Notes |
|---|---|---|
| Play feature graphic | 1024 × 500 | 24-bit PNG, no alpha; keep key content away from the edges |
| Play icon | 512 × 512 | 24-bit PNG, no alpha |
| Phone screenshots | 1920 × 1080 | Landscape (the game is landscape), JPEG, 2 to 8 |
| 7-inch tablet screenshots | 1920 × 1200 | Landscape |
| 10-inch tablet screenshots | 2560 × 1600 | Landscape |
| Social post, landscape | 1920 × 1080 | X/Twitter, YouTube community, Facebook |
| Social post, portrait | 1080 × 1920 | Stories, Reels covers, Shorts |
| Video, landscape | 1920 × 1080, 30 fps, H.264 + AAC | YouTube, Play promo video (upload to YouTube) |
| Video, portrait | 1080 × 1920, 30 fps | Reels, Shorts, TikTok; keep text out of the bottom 15% and top 10% (platform UI) |

## 10. Making something new: checklist

1. Use real captures or real recordings and the real Pufi renders. No mock screens.
2. Use the brand colours, Boogaloo + Rubik and the logo headline style.
3. Match backgrounds to the world shown (meadows = sky, cave = purple night, sky islands = pale
   sky, frozen = icy blue, nebula = dark space).
4. Only state facts from section 7.
5. End with the name and "Free on Google Play".
6. Put new files in this folder next to the existing ones and add a line to `README.md`.
7. For new device captures: build with `--dart-define=STORE_SHOTS=true` (ads off, debug only,
   never shipped).
