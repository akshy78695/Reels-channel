# Morning preview and approval (for Claude)

Nothing goes public without the user's yes for that reel.

## Morning preview (scheduled, about 8:15 AM India time)

1. Read (no sign-in needed, the repository is public):
   - `https://raw.githubusercontent.com/akshy78695/Reels-channel/main/auto/nightly/latest.json`: what the
     writer made last night (`written`, and `failed` with a reason for each reel it could not write),
   - `https://raw.githubusercontent.com/akshy78695/Reels-channel/main/auto/nightly/build-latest.json`: the
     last build (`jobs`, `built`, `errors`, and each reel's `built_at`, `seconds`, `fake_voice`, video links),
   - each `auto/reels/<today>-a|b|c/status.json` and `reel.json` on the same raw path for titles.
   A reel is ready when `built_at` is from last night and `fake_voice` is false.
2. If a reel is missing, say which and why in one line, from those two reports. If the voice failed because today's free voice allowance was used up
   ("TTS failed on every model"), say so and offer the hand-made voice: the user makes the narration
   in Google AI Studio (Generate speech, voice Kore) from the reel's `phrases[].hi` lines, one short
   pause between lines, and sends the file in the chat. A session started by that message saves it as
   `auto/reels/<id>/voice.wav` (or .mp3 / .m4a) and pushes; the reel rebuilds with it.
3. Download each ready `reel.mp4` (from `video_url`, or `raw_video_url`) into
   `/mnt/project-files/reels/auto/<id>/` and attach them to the post, with each reel's YouTube title,
   its length, and the preview page https://akshy78695.github.io/Reels-channel/ .
4. Ask once: should these post at 2:00, 4:00 and 6:00 PM? The user can approve some, all, or ask
   for changes.

## When the user approves a reel

Do this only in a session started by the user's own approval message, right after it, never from a
scheduled or unattended run. Nothing is uploaded now: at the reel's time GitHub Actions posts it to
Instagram and adds it to `auto/youtube-feed.xml`, and the user's own Zapier Zap uploads it to YouTube
as public. No Claude session has to be running at posting time.

1. `python auto/lib/approve.py <id>` (or `--at "YYYY-MM-DD HH:MM"` for another India time). Commit
   `status.json` and push to `main`.
2. Nothing more for either platform. Instagram's link lands in `status.json` (`instagram.permalink`);
   if posting fails, `instagram.error` says why and GitHub emails the repository owner.
   `youtube.fed_at` shows when the reel was handed to the Zap; the Zap's own history in Zapier shows
   whether the upload worked.

### If the user wants to upload a reel to YouTube by hand

Use `approve.py <id> --youtube-by-hand` so it never enters the feed. Give the user, for the YouTube
app: the reel file (attach it), the title, the description, the audience setting (made for kids yes
or no) and the time. When they send the video link back, run `approve.py <id> --youtube-id <id from the
link>` and push. Do the same if the Zap is off or Zapier's free tasks for the month are used up.

## Changes

Edit the reel's `reel.json`, `shots.py` or `sfx.py` and push: the reel rebuilds by itself. The voice
is made again only if the spoken text or voice settings changed (a few free requests a day).
To take back an approval before it posts: `python auto/lib/approve.py <id> --cancel` and push. If the
time has already passed, it may be on YouTube already: the user deletes it in YouTube Studio.
