# Nightly reel writing (for the scheduled Claude run)

Each night Claude writes **3 new reels** for the coming day. GitHub Actions then builds them for free
(voice, 3D render, captions, sound) and puts the videos on the `media` branch. Nothing is posted until
the user approves each reel in chat (see `APPROVE.md`).

## What to make

- Reel folders are `auto/reels/YYYY-MM-DD-a`, `-b`, `-c`, where the date is the India date the reels
  will post (the run's own India date, since it runs after midnight). Slots: a = 2:00 PM, b = 4:00 PM, c = 6:00 PM IST
  (from `config.json`).
- Pick 3 different stories. Read the channel's notes first (memory: research log, growth plan, what did
  well) and `ls auto/reels pipeline` so nothing repeats. Mix kinds: a true story, a "what if" science
  idea, a riddle or mind trick. What has done best so far: riddles (Daadi ki Paheli) and true mysteries.
- Every reel must be its own work: its own story, scenes, camera, overlays and sound cues. YouTube does
  not pay for templated, mass-produced videos, so never reuse another reel's shots with new words.
- Facts: check every fact of a true story on at least two good sources and list them in
  `sources.md` in the reel folder. Say "reports ke mutabik" for claims, never invent quotes, never name
  private people who were not already widely reported. Mark recreations ("Kalpanik drishya").
- Death, crime, suicide or violence: `"post": {"youtube": {"made_for_kids": false}}`, adult-facing
  wording, no gore, and for suicide or self-harm set `"end_card": {"helpline": true}`.
- Length 35 to 60 seconds of narration, 6 to 10 shots, no shot longer than about 8 seconds
  (each shot renders on its own runner; long shots take long).

## Files in a reel folder

`reel.json` (see `reels/_sample/reel.json` for a full example):

| field | what it is |
|---|---|
| `title` | working title |
| `style` | `"blender"` (3D cel-shaded, default) or `"2d"` |
| `voice` | `name` (Kore), `style` (how to speak, in English), `tempo` (1.0 to 1.1) |
| `phrases` | the script, one phrase each: `hi` = Hindi in Devanagari (what is spoken), `cap` = Hinglish caption in Latin letters, `shot` = which shot it plays over. The last phrase is the spoken call to action with `"cta": true` and no shot. |
| `keywords` | caption words shown in red |
| `overlays` | text on screen: `text`, `from`/`to` (phrase numbers, from 0), `kind` (`box`, `big`, `small`), `y` (pixels from top, 1920 tall), `color` (`yellow`, `white`, `red`, `cyan`, `green`, `orange`) |
| `end_card` | `question` (shown above COMMENT KARO), optional `note`, `helpline` |
| `music` | `thriller`, `warm`, `curious` or `wonder` for the default score, or write `sfx.py` |
| `grade` | `dark`, `warm` or `none` |
| `cover` | `shot`, `u` (0 to 1 within the shot), `top`, `lines` ([text, color, size]) |
| `render` | optional `{"pct": 75, "samples": 8, "step": 2}` |
| `post.youtube` | `title` (Question? Topic emoji #shorts), `description`, `tags`, `made_for_kids` (false) |
| `post.instagram` | `caption` (hook + emoji, body, "Comment karo", follow line, about 5 hashtags incl #ekthakissa) |

`shots.py` (style blender): `from toon import *` and define `build(shot, dur, fps)`. Build the scene
for that shot with the helpers in `lib/toon.py` (reset, world, mat, box, cyl, sph, light, camera, key,
outline on every object) and key the animation over frames `1 .. round(dur*fps)`. Shot lengths come
from the real narration, so animate by fraction of `dur`, never by fixed seconds. Optionally return
`on_frame(f)` for per-frame changes. Look at earlier 3D reels for the house look: cel shading, black
outlines, warm practical lights, slow camera moves, small characters built from primitives.

`scene.py` (style 2d): define `draw(shot, t, dur)` returning a 1080x1920 PIL image.

`sfx.py` (optional): define `make(timing, kit)` and return the score as a numpy array, using the
`Kit` helpers in `lib/music.py` (hit, braam, riser, drone, heartbeat, whoosh, pluck, pad, ...).
`timing['phrases'][i]` gives each phrase's [start, end] in seconds, `timing['shots']`, `timing['end']`.

## Check before pushing

```bash
pip install bpy==5.3.1 numpy pillow     # once per run; also apt ffmpeg if missing
cd auto
python lib/tts.py reels/ID --fake && python lib/vo.py reels/ID          # stand-in voice, real timing shape
PCT=35 SAMPLES=4 python lib/shotrun.py reels/ID still 1 0.1 0.9           # stills per shot -> build/stills/
python lib/compose.py reels/ID still 2.0 10.0                            # needs the shot clips
```
Look at the stills: subject in frame, nothing clipping the camera, captions area (y 1400 to 1650) not
covering faces. Fix and look again. Do not commit `build/` (it is ignored).

## Push

Commit only the reel folders and push straight to `main` (the build starts on push to main):
`git add auto/reels/ID && git commit -m "Reels for DATE" && git push origin HEAD:main`.
Never approve or post anything. If something failed, say which reel and why in the run's report.
The free Gemini voice allows only a few requests a day, so push each reel once, finished.
