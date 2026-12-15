# Ek Tha Kissa: free daily reels

3 reels a day, made and posted for free, each one waiting for the user's OK.

```
01:30 IST  Claude writes 3 reels (script, scenes, captions, titles)  -> pushes auto/reels/<date>-a|b|c
           GitHub Actions "Build reels": Gemini voice (Kore) -> timing -> every shot rendered in
           parallel in Blender -> captions, sound, cover -> media branch (GitHub Pages)
08:15 IST  Claude posts the 3 previews in chat and asks to post them
on "yes"   the session started by that reply schedules YouTube through Windsor (private, set to
           go public at the slot) and marks the reel approved
2:00, 4:00, 6:00 PM IST
           YouTube goes live by itself; "Post approved reels to Instagram" posts the Reel with
           Instagram's official API
```

Everything runs on free tiers: GitHub Actions is free for public repositories, the Gemini API free
tier gives a few voice requests a day (one per reel), Instagram's own API is free, Windsor's free plan
keeps one platform (YouTube). YouTube's own upload API is not used, because Google keeps videos
uploaded by unaudited apps private.

- How to write a reel: `NIGHTLY.md`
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
4. **Windsor.** When the free trial ends, keep YouTube as the one connected account on the free plan.
   Instagram posting does not need Windsor (it uses Instagram's own API), but Windsor's Instagram
   view counts stop on the free plan.
5. Optional: a fine-grained GitHub token for this repository with "Secrets: read and write", saved as
   `GH_PAT`, lets the weekly workflow save a refreshed Instagram token by itself. Without it, GitHub
   emails a reminder when the Instagram token needs replacing (every 60 days at most).

## Staying free (checked Dec 15, 2026)

| Piece | Free? | Cap to know about |
|---|---|---|
| GitHub Actions (rendering) | Free on a public repository with standard runners | 6 hours per job; scheduled workflows pause after 60 days with no commits (nightly reels keep it active) |
| GitHub Pages (previews, Instagram video link) | Free for a public repository | 1 GB site, about 100 GB a month; media older than 4 days is removed |
| Gemini voice (Kore) | Free tier, no billing | Google does not publish the free voice numbers. AI Studio showed about 3 a minute and 10 a day for the main voice model in Nov 2026. One request per reel; if the main model's day is used up the lite model is tried; if both fail, add the voice by hand (`APPROVE.md`) |
| Instagram API | Free | 100 API posts a day; token lasts 60 days |
| Windsor (YouTube upload) | Free plan after the trial: 1 source, 1 account; write actions are not tied to a plan | 100 MB per video. If it ever refuses, upload by hand (`APPROVE.md`) |

The repository must stay public for Actions minutes to stay free.
