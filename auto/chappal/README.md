# Chappal (Raat Ke Niyam, reel 1)
Made on one machine, no GitHub render jobs. Needs: bpy 5.3.1, numpy, scipy, pillow; `auto/chars/setup.sh` once; the scene-assets branch unpacked at $ASSETS.
1. `python stage.py` builds the room and the two people (about 100 s) into chappal.blend ($OUT).
2. `./render.sh OUTDIR` draws every shot. Locked cameras: only the moving part (BOX) and only the moving moments (MOVE) are drawn, over one still picture per shot. Safe to restart.
3. `python mouth.py` (lip movement from the voices, run before step 2), `python sound.py`, `python compose.py OUTDIR mix.wav OUT.mp4`.
Voices: voice/lines_first.json (tara), voice/lines.json (tara2, golu2).
