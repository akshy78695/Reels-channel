# Drawing Hanuman's film shots on the user's own PC
Windows 11, Ryzen 5 7600, 16 GB memory, no graphics card. Everything lives in one folder and is removed by deleting that folder. No Windows setting is changed, nothing is uploaded, no account is needed.
Folder: `C:\dev_games\hanuman_film`. Get this kit there:
`git clone --depth 1 --filter=blob:none --sparse -b hanuman-test https://github.com/akshy78695/Reels-channel.git C:\dev_games\hanuman_film`
`cd C:\dev_games\hanuman_film` ; `git sparse-checkout set auto/hanuman-test/pc` ; `cd auto\hanuman-test\pc`
All steps below run in that last folder; the programs (`env`) and models (`models`) stay inside it. Run long steps in the background and wait for them.

1. `python --version` : 3.11, 3.12, 3.13 or 3.14. If older or missing, stop and say so.
2. `python -m venv env` then `.\env\Scripts\python -m pip install --only-binary=:all: -r requirements.txt` : about 0.25 GB. Good: "Successfully installed".
   Small check before the big download: `.\env\Scripts\python -c "from diffusers import WanVACEPipeline, AutoencoderKLWan; import gguf, peft, transformers, accelerate, imageio_ffmpeg; print('imports good')"` and `.\env\Scripts\python draw.py check` (files are MISSING now, that is right, but it must say "fast half precision: True"; if False, stop).
3. `.\env\Scripts\python get_files.py` : about 23.1 GB, safe to run again. Good: `ALL FILES GOOD`.
4. `.\env\Scripts\python draw.py check` : Good: `ALL GOOD` and "fast half precision: True".
5. `.\env\Scripts\python draw.py words jobs\talk1 jobs\talk2 jobs\talk3` : a few minutes. Good: three lines ending "read ...".
6. `.\env\Scripts\python draw.py film jobs\talk1` : an hour or so (not timed on this PC). It prints a line after each of 4 steps. Good: `DONE`. Result: `jobs\talk1\out\clip.mp4`, `sheet.jpg`, `frames`.
7. Send back only `jobs/talk1/out`: `git switch -c hanuman-pc`, `git add -f jobs/talk1/out`, commit with the message `Hanuman talk1 from the PC [skip ci]`, `git push -u origin hanuman-pc`. Never add `env` or `models`, never touch another branch.
8. Only after talk1 has been looked at: the same with `jobs\talk2 jobs\talk3`.

If a step fails, stop and report its last 20 lines; change nothing else. Don't stop the user's other programs (a game server runs on this PC).
