# Pocket Tales: morning preview and posting (for Claude)

Nothing goes public without the user's yes for that reel.

## Morning preview (scheduled, about 8:30 AM India time, after the nightly batch is switched on)
1. Read `https://raw.githubusercontent.com/akshy78695/Reels-channel/pocket-media/nightly/latest.json`.
   Each reel lists `built`, its `video` link and `report` (length, `warnings`, faces found per shot).
2. For each built reel, also read `reels/<id>/voice_check.json` (`match` below 0.85 means the voice may have
   said something else) and `reels/<id>/reel.json` (`post.title`).
3. Download each `reel.mp4`, look at frames of every shot (faces, hands, text) against
   `auto/ANIMATION-BENCHMARK.md`, and send only the ones that pass, with the title and length.
4. Ask once which to post. Default slot: 7 PM US Eastern the same day (5:30 AM India the next morning).

## When the user says yes to a reel (only in the session their own message started)
Upload with Windsor's `youtube_upload_video` to the Pocket Tales account (youtube 246081; 182819 is
Ek Tha Kissa), `video_url` = the reel's raw link on branch pocket-media, `title` and `description` from
`post`, `made_for_kids` from `post`, `privacy_status` private and `publish_at` = the slot time (YouTube makes it
public then). Windsor's free plan allows 1 upload a day for both channels together; a second reel that day is
uploaded by the user by hand from the file.
Then add the reel's id to `pocket/made.json` on main.

## Changes
Edit `queue/<id>/reel.json` and run the workflow with `reels=<id>` and `pictures_from=<run id>` to redo voice
and video without redrawing pictures, or without `pictures_from` to redraw them too.
