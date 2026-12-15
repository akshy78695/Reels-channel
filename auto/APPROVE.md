# Morning preview and approval (for Claude)

Nothing goes public without the user's yes for that reel.

## Morning preview (scheduled, about 8:15 AM India time)

1. `git pull`, then read `auto/reels/<today>-a|b|c/status.json`. A reel is ready when `built_at` is
   from last night and `fake_voice` is false.
2. If a reel is missing, look at the last "Build reels" run:
   `gh api repos/akshy78695/Reels-channel/actions/runs?per_page=3` and its jobs, and say which reel
   failed and why in one line. If the voice failed because today's free voice allowance was used up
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
scheduled or unattended run (those cannot post publicly). The YouTube upload happens now, as a private
video set to go public at the slot; the Instagram post is made later by GitHub Actions because the
reel is marked approved. No Claude session has to be running at posting time.

1. `python auto/lib/approve.py <id>` (or `--at "YYYY-MM-DD HH:MM"` for another India time). It prints
   the time in UTC. Commit `status.json` and push to `main`.
2. YouTube, with Windsor's `youtube_upload_video` (account 182819): `video_url` = the reel's
   `raw_video_url`, title, description and tags from `reel.json` `post.youtube`,
   `made_for_kids` from there (false for true crime), `privacy_status` private, `publish_at` = the UTC
   time from step 1. Then `python auto/lib/approve.py <id> --youtube-id <video id>` and push.
3. Instagram needs nothing more: the "Post approved reels to Instagram" workflow posts it at that time
   with the official API, and writes the link into `status.json` (`instagram.permalink`).
   If posting fails, `instagram.error` says why and GitHub emails the repository owner.

### If the YouTube upload through Windsor fails or is not allowed

Windsor's free plan keeps one connected account. If the upload is refused (plan, quota, or the
account is not connected), do not try another route. Tell the user in one line and give them, for
uploading by hand in the YouTube app: the reel file (attach it), the title, the description, the
audience setting (made for kids yes or no) and the slot time to schedule it for. When they send the
video link back, run `approve.py <id> --youtube-id <id from the link>` and push. Instagram still
posts by itself.

## Changes

Edit the reel's `reel.json`, `shots.py` or `sfx.py` and push: the reel rebuilds by itself. The voice
is made again only if the spoken text or voice settings changed (a few free requests a day).
To take back an approval before it posts: `python auto/lib/approve.py <id> --cancel`, push, and delete
the scheduled YouTube video in YouTube Studio.
