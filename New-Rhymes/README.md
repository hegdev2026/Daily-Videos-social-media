# New Rhymes

Original 5-minute nursery rhyme videos (1920x1080), each under 100 MB.

| Folder | Contents |
|---|---|
| `videos/` | `<song title>.mp4` |
| `thumbnails/` | `<song title>_thumbnail.jpg` |
| `lyrics/` | lyric sheets |
| `audio/` | instrumental and sound-effect stems |
| `specs/` | story, lyrics, characters and scenes for each video |
| `studio/` | scripts that build them |

## How they are made
Lyrics, stories and characters are written for this project. Sound effects are
synthesised by `studio/sfx.py`. No stock footage, stock music or existing tunes.

| Part | Model or asset | Licence |
|---|---|---|
| Pictures | FLUX.2 [klein] 4B | Apache 2.0 |
| Animation | FastWan 2.2 TI2V 5B / Wan 2.2 | Apache 2.0 |
| Song | ACE-Step 1.5 | MIT |
| Upscaling | Real-ESRGAN x2plus | BSD-3-Clause |
| Title font | Fredoka | SIL OFL 1.1 |

## Before publishing on YouTube
- Watch and listen to the whole video.
- Upload as unlisted first and check for copyright claims.
- Set "Made for kids", and disclose altered or synthetic content.
