# Pocket Tales: free nightly reels

Pocket Tales (YouTube @pocket.tales.shorts) is the English Shorts channel for US viewers. This folder makes its
reels for free on GitHub's machines. It costs nothing, uses no Gemini request (so it never touches Ek Tha Kissa's
free Gemini limits), changes nothing in `auto/`, and posts nothing.

```
queue/<reel>/reel.json   a finished script: cast and voices, character and room pictures, shots, lines,
                         hook, re-hooks, share line, comment question, YouTube title and description
3:00 AM India  "Pocket Tales nightly reels" (switched OFF until the user says yes)
               plan     picks tonight's reels from the queue by series (schedule.json)
               refs     FLUX.2 [klein] 4B draws each character and room once (Apache 2.0, free, CPU)
               shots    every shot, 4 machines per reel, using those pictures so faces and rooms match
               voice    Kokoro-82M voices each character (Apache 2.0, free, CPU), Whisper checks the words
               compose  faces found automatically, then they blink, the speaker's mouth moves with the voice,
                        heads turn a little, the camera moves with depth; captions, hook, end card, music
               publish  branch pocket-media: reels/<reel>/reel.mp4, sheet.jpg, report.json; nightly/latest.json
8:30 AM India  preview in chat; each reel posts only after the user's yes for it
on yes         Windsor uploads it to Pocket Tales on YouTube, scheduled for 7 PM US Eastern (5:30 AM India)
```

## Series and schedule (defaults chosen Dec 31; the user can change any of them)

| Series | What it is | Look | Length |
| --- | --- | --- | --- |
| `mia-leo` Mia and Leo | couple comedy, a joke every few seconds, twist ending | webtoon 2D | 25 to 40 s |
| `parkers` The Parkers | US family comedy: Dad, Mom, Zoe (15), Grandpa | Pixar-like 3D | 30 to 45 s |
| `judgments` What you didn't see | 3 quick snap judgments, each with the kind truth | Pixar-like 3D | 30 to 40 s |

`schedule.json` says which series each night makes first. Posting: 1 reel a day to YouTube at 7 PM US Eastern
(Windsor's free plan uploads 1 video a day). Reels made beyond that wait for the user's hand upload or for
Instagram/Facebook once those accounts exist.

## Run it by hand
Actions tab, "Pocket Tales nightly reels", Run workflow. `reels` = queue folders (comma list) or empty for the
next ones by schedule; `pictures_from` = an earlier run's id to reuse its pictures and only redo voice and video.

## Writing reels
Scripts are written by Claude into `queue/` (a weekly scheduled task in the chat can keep about 10 waiting).
Rules for every reel:
- Funny first. A joke or turn every 3 to 5 seconds. Hook spoken and on screen from frame 1. Re-hooks
  (`overlays`) at about 30% and 60%. A twist at the end, then the share line and a pick-a-side question.
- People only for now: the face finder (YuNet) works on illustrated human faces; animal faces don't get mouths.
- Every shot names who is in it, left to right (`who`), so the right mouth moves.
- No text in pictures (the picture model can't spell). No real people, brands, politics or religion.
- A reel already on branch `pocket-media` is never made again by the schedule (`made.json` can add more).

## Switch on
In `.github/workflows/pocket-tales-nightly.yml`, uncomment the two `schedule` lines. Only after the user's yes.
