# Ek Tha Kissa: free daily reels

3 reels a day, made and posted for free, each one waiting for the user's OK.

```
21:30 IST  GitHub Actions "Write nightly reels": Gemini (free tier) writes the next morning's 3 reels (script, scenes, captions,
           titles), checks every shot renders, commits auto/reels/<date>-a|b|c, report in auto/nightly/
01:17 IST  the same workflow again: a second try for any slot the 21:30 run couldn't write (Gemini busy or limited)
           GitHub Actions "Build reels": Gemini voice (Kore, checked for spoken English notes) -> timing -> every shot rendered in
           parallel in Blender -> captions, sound, cover -> media branch (GitHub Pages)
08:15 IST  Claude posts the 3 previews in chat and asks to post them
on "yes"   the session started by that reply marks the reel approved with its time
2:00, 4:00, 6:00 PM IST
           "Post approved reels" (every 20 minutes) posts the Reel with Instagram's official API
           and adds it to auto/youtube-feed.xml; the user's own free Zap uploads it to YouTube as
           public within about 15 minutes
```

Everything runs on free tiers: GitHub Actions is free for public repositories, the Gemini API free
tier gives a few voice requests a day (one per reel), Instagram's own API is free, and YouTube uploads
go through a free Zapier Zap (about 90 tasks a month of the 100 free). Windsor's free plan uploads
only 1 video a day, and an upload from your own Google API project stays locked private until Google
audits it, so neither is used for YouTube.

- How to write a reel: `NIGHTLY.md` (the writer `writer/write.py` follows it; steer it with `writer-notes.md`)
- Night reports: `nightly/latest.json` (what was written) and `nightly/build-latest.json` (what built, errors)
- Preview and approval: `APPROVE.md`
- Code: `lib/` (tts, vo, shotrun, toon, compose, music, plan, publish, approve, ig_post, ig_refresh)
- Settings: `config.json` (posting times, how long videos stay on the media branch, render quality)
- Test reel: `reels/_sample` (never posted). Build it from the Actions tab: Build reels, Run workflow,
  reel `_sample`, tick "Use a stand-in voice".

## One-time setup (done by the user, keys never go through Claude)

1. **Gemini key.** In Google AI Studio (aistudio.google.com), choose Get API key, then Create API key.
   In this repository: Settings, Secrets and variables, Actions, New repository secret.
   Name `GEMINI_API_KEY`, paste the key, Add secret.
   Keep the key on the free tier: do not set up billing for that Google project. Without billing,
   going over the free allowance only makes the request fail for the day; it never charges.
2. **Instagram token.** At developers.facebook.com: My Apps, Create app, choose the use case for
   managing content on Instagram. In the app open Instagram, API setup with Instagram login,
   Generate access tokens, Add account, sign in as @ek.tha.kissa and allow it. Copy the token and save
   it as the repository secret `IG_TOKEN`. (The account must be a professional account, which it is
   already if it is connected to Windsor. If Meta asks for a tester invite, accept it in the Instagram
   app.)
3. **Preview page.** After the first build has run: Settings, Pages, Source "Deploy from a branch",
   branch `media`, folder `/ (root)`, Save. Previews then play at
   https://akshy78695.github.io/Reels-channel/
4. **YouTube Zap (free Zapier plan).** At zapier.com: Create, Zap.
   - Trigger: app "RSS by Zapier", event "New Item in Feed", Feed URL
     `https://raw.githubusercontent.com/akshy78695/Reels-channel/main/auto/youtube-feed.xml`.
     Test it: it finds an item titled "SETUP SAMPLE". That item is only there so the fields can be
     picked; it is never uploaded, because a Zap ignores items that exist when it is turned on.
   - Action: app "YouTube", event "Upload Video", sign in as the Ek Tha Kissa channel.
     Video = Link, Title = Title, Description = Description, Privacy Status = public,
     Made For Kids = Categories, Notify Subscribers = true.
   - Choose **Skip test** (a test would upload the sample), then Publish.
   Each reel then uses 1 Zapier task: 3 a day is about 90 of the 100 free tasks a month.
5. **Windsor.** Not needed for posting. When the trial ends, its free plan can keep one account for
   view counts (YouTube or Instagram).
6. Optional: a fine-grained GitHub token for this repository with "Secrets: read and write", saved as
   `GH_PAT`, lets the weekly workflow save a refreshed Instagram token by itself. Without it, GitHub
   emails a reminder when the Instagram token needs replacing (every 60 days at most).

## Staying free (checked Dec 15, 2026)

| Piece | Free? | Cap to know about |
|---|---|---|
| GitHub Actions (rendering) | Free on a public repository with standard runners | 6 hours per job; scheduled workflows pause after 60 days with no commits (nightly reels keep it active) |
| GitHub Pages (previews, Instagram video link) | Free for a public repository | 1 GB site, about 100 GB a month; media older than 4 days is removed |
| Gemini voice (Kore) | Free tier, no billing | Google does not publish the free voice numbers. AI Studio showed about 3 a minute and 10 a day for the main voice model in Nov 2026. One request per reel; if the main model's day is used up the lite model is tried; if both fail, add the voice by hand (`APPROVE.md`) |
| Instagram API | Free | 100 API posts a day; token lasts 60 days |
| YouTube via Zapier Zap | Free plan: 100 tasks a month, feed checked about every 15 minutes | 1 task per reel, so 3 a day is about 90 a month. A month with 31 days and retries is close to the cap; any reel can go by hand instead (`APPROVE.md`) |
| Windsor | Not used for posting | Its free plan uploads only 1 YouTube video a day (found Dec 15) |
| Own YouTube API project | Not used | Uploads stay locked private until Google audits the project |

The repository must stay public for Actions minutes to stay free.
