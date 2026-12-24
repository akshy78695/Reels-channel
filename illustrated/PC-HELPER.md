# Running the picture and clip steps on your own PC (draft, not set up yet)

Why: on GitHub's free machines a picture takes 1.5 to 4 minutes and a 2-second moving clip takes about 45 to 50
minutes (one machine on Dec 24 ran 12 times slower). That is enough for about 1 illustrated reel a night. A graphics
card like the RTX 2070 Super should be many times faster, but this has NOT been measured yet: the first step below
is a timed test, and no number of reels a night is promised until it is done.

## How it would work
- A new PRIVATE GitHub repo (for example `reels-gpu`) holds only the picture and clip scripts.
- Your PC runs GitHub's own "self-hosted runner" program for that private repo only. GitHub starts jobs on it at
  night; the PC does the pictures and clips and pushes them back. Nothing posts anything.
- The public `Reels-channel` repo never runs jobs on your PC.

## Safety
- GitHub's own advice: a self-hosted runner should almost never be attached to a public repo, because anyone could
  send code that runs on the machine. So: private repo only, no outside collaborators.
- Run the runner under a separate, standard (non-admin) Windows user, in its own folder.
- The private repo's workflows only start on a schedule or by hand (never on pull requests).
- Keep no passwords or other secrets on that Windows user. The runner needs none of your keys: the voice stays on
  GitHub with the free Gemini key.
- You can stop it any time: close the runner window, or remove it in the repo's Settings > Actions > Runners.

## Steps (to be tested end to end before you're asked to run them)
1. Timed test: one picture and one 2-second clip on the PC, to get real speeds.
2. GitHub: New repository > Private > `reels-gpu`. Settings > Actions > Runners > New self-hosted runner > Windows
   x64: GitHub shows the exact download and `config.cmd` commands with a one-time token, to paste into PowerShell
   in a new folder such as `C:\actions-runner`.
3. Install Python 3.12 and the NVIDIA driver, then the CUDA build of PyTorch, from their official sites.
4. Leave the PC on and awake at night (Windows sleep set to Never while plugged in).

## If the PC is off or busy for a night
- Nothing is made that night. The shelf of about 7 finished reels covers 2 or more days at 3 a day.
- The morning preview says the PC was off. If it happens 2 nights in a row, the preview says so plainly.
- Slower fallback: GitHub's free machines can still make about 1 reel a night with pictures and a few clips.
