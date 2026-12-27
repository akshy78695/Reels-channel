# Nightly reel writing

Each night the GitHub workflow "Write nightly reels" (`writer/write.py`, 9:30 PM India time, with a second try at
1:17 AM for any slot it couldn't write) writes **3 new reels** for the next day with Gemini, following this file and `writer-notes.md`, and checks every shot renders.
A Claude session can also write or fix a reel by hand with the same rules. GitHub Actions then builds them for free
(voice, 3D render, captions, sound) and puts the videos on the `media` branch. Nothing is posted until
the user approves each reel in chat (see `APPROVE.md`).

## What to make

- Reel folders are `auto/reels/YYYY-MM-DD-a`, `-b`, `-c`, where the date is the India date the reels
  will post (the run's own India date, since it runs after midnight). Slots: a = 2:00 PM, b = 4:00 PM, c = 6:00 PM IST
  (from `config.json`).
- Pick 3 different stories. Read the channel's notes first (`writer-notes.md`: their rules from Dec 22 win)
  and `ls auto/reels pipeline` so nothing repeats. The kinds rotate night by night among the six they picked:
  "Kya hoga agar...", room makeover, roommates or family mini-drama, horror kissa, underdog or prodigy story,
  true story (see `KINDS` in `writer/write.py`).
- Every reel must be its own work: its own story, scenes, camera, overlays and sound cues. YouTube does
  not pay for templated, mass-produced videos, so never reuse another reel's shots with new words.
- Facts: check every fact of a true story on at least two good sources and list them in
  `sources.md` in the reel folder. Say "reports ke mutabik" for claims, never invent quotes, never name
  private people who were not already widely reported. Mark recreations ("Kalpanik drishya").
- Death, crime, suicide or violence: `"post": {"youtube": {"made_for_kids": false}}`, adult-facing
  wording, no gore, and for suicide or self-harm set `"end_card": {"helpline": true}`.
- Length 60 to 75 seconds of narration (their pick, Dec 23), 14 to 22 shots, no shot longer than about 5
  seconds (each shot renders on its own runner; long shots take long).
- People are real 3D characters from `lib/people.py` that move with real motion capture (`lib/mocap.py`).
  Modern city stories use `style='real'`; stories that need Indian clothes use `style='cartoon'` with an
  `outfit` (kurta_pyjama, salwar_kameez, saree, lungi_vest).

## Hook and ending (every reel)

Viewers leave around seconds 4 to 10 when the opening is weak, so the first 3 seconds decide the reel.

1. **Pick the hook from 3.** Before writing the rest, write 3 different spoken openings (`hi` for phrase 0)
   and, for each, a short on-screen text hook. Keep the one that makes a viewer most need the answer:
   a question, or the strangest true fact of the story. Note the 3 options and why you picked one in
   `hooks.md` in the reel folder.
   - Phrase 0 is the hook, spoken from the very first frame. Never open on a date, a place name,
     a recap or a silent shot.
   - Add an overlay from phrase 0 (`"from": 0, "kind": "big"`) with the text hook. It should add to
     the spoken line, not repeat it word for word (for example voice "Mumbai mein ek kamra, 10 log?"
     and text "10x10 KA KAMRA").
   - Shot 1 must show the hook's subject at once, with the text readable.
   - Keep it honest: the reel must answer what the hook asks.
2. **Follow ask before the payoff, funny share line at the end.**
   - Around 65-75% of the reel, just before the twist or answer, add one short phrase (2-3 s, over a
     normal shot) that asks for a follow with the Part 2 hook (their pick), for example
     "Part 2 ke liye follow kijiye, asli twist abhi baaki hai".
     Add a big overlay "FOLLOW" on that phrase. The story keeps going after it.
   - Mark the last two phrases `"cta": true`. The first is a share line: "Ye reel us dost ko bhejo jo ..."
     naming a small, harmless habit you can picture, tied to the story's object or line (example:
     "us dost ko bhejo jo cinema ka 3D chashma ghar le aata hai"). A habit, not a type of person. Light
     teasing only: never body, caste, religion, gender, money troubles, or real victims. For true
     tragedies, use a respectful share line instead of a joke. Write 3 share lines in `hooks.md` and keep
     the funniest. Put a short version in `end_card.note` (about 45 characters, for example
     "Bhejo us dost ko jo 3D chashma ghar le jaata hai") so it shows on screen.
   - Share line styles they picked: a sarcastic twist (send it to the opposite of who it is about, like
     "ye reel unko bhejiye jo height mein bahut lambe hain" on a short man's story) or a friend with a habit.
   - The second is a pick-a-side comment question ("aap hote to kya karte, A ya B?"). Put the
     same question in `end_card.question`.
   - Use the same share line and "Follow @ek.tha.kissa" in `post.instagram.caption` and the YouTube
     description.

## Files in a reel folder

`reel.json` (see `reels/_sample/reel.json` for a full example):

| field | what it is |
|---|---|
| `title` | working title |
| `style` | `"blender"` (3D cel-shaded, default) or `"2d"` |
| `voice` | `name` (Kore), `style` (how to speak, in English), `tempo` (1.0 to 1.1) |
| `phrases` | the script, one phrase each: `hi` = Hindi in Devanagari (what is spoken), `cap` = Hinglish caption in Latin letters, `shot` = which shot it plays over. The last two phrases (share line, then comment question) are the spoken call to action, each with `"cta": true` and no shot. |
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
