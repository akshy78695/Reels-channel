# Keeping a week of reels ready (design, Dec 24, 2026)

Goal: about 7 finished reels always wait on a "shelf", so one reply can approve several named reels and a bad
night (PC off, voice limit reached, a reel that fails the benchmark) never leaves a day empty.

## Series and slots (India time)
| Series | Kind | Slot | Days |
| --- | --- | --- | --- |
| Ghar Ghar Ki Kahani | family and roommate comedy | 4 PM | every day |
| Kyun? | money and everyday business stories | 2 PM | Mon, Wed, Fri, Sun |
| Kamra Badlo | room makeovers | 2 PM | Tue, Thu, Sat |
| Raat Ka Raaz | funny-scary | 6 PM | Tue, Fri, Sun |
| Kya Hoga Agar / Asli Kissa | what-if and checked true stories | 6 PM | Mon, Wed, Thu, Sat |

## The shelf
- A reel joins the shelf only after it passes `auto/ANIMATION-BENCHMARK.md` (2 review rounds) and the voice check
  (transcript matches the script, no English notes spoken).
- Each reel on the shelf has: id, series, title, length, made date, preview link, review notes.
- Target: 7 on the shelf, at least 1 per series. A reel older than 10 days that was never approved is dropped.
- Two-part stories go on the shelf as a pair; part 2 is posted the next day in the same slot.

## Nightly
- The writer looks at the shelf first and writes only for the series that are short (most short first), up to 3.
- Pictures and clips: made on the PC (GitHub runner in a private repo). Voice: free Gemini key. Assembly and
  checks: GitHub.
- PC off or busy for a night: nothing new is made; the shelf still holds about 7 reels, which covers 2 or more
  days at 3 a day. The morning preview says so in one line. Two nights in a row, the preview says the PC needs
  checking. Nothing is posted without approval in either case.
- Voice limit reached: the reel waits on the shelf as "needs voice" and gets its voice the next night.

## Morning preview (8:15 AM)
- Lists the shelf by number: "1 Remote kiske paas tha (Ghar Ghar, 64 s), 2 Darzi (Kyun?, 61 s), ..." with the
  slot each would take, and the default pick for today's 2, 4 and 6 PM.
- One reply approves several: "1, 3 and 5" puts those reels into the next open slot of their own series;
  "all 3" approves today's default picks. Anything not named stays on the shelf.

## What changes in auto/ (owned by the nightly batch thread)
- `config.json`: the series table above instead of one shared 2/4/6 PM rotation.
- A shelf file (for example `auto/shelf.json`) and a check that a reel passed the benchmark before it joins.
- `approve.py`: accept several reel ids in one call and assign each to its series' next open slot.
- Writer: pick series by shelf gaps; support two-part pairs.
- Preview routine prompt: list the shelf by number with series and slot, and the one-reply approval.
