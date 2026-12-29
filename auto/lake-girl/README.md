# Lake girl (10 s test clip)
Needs bpy 5.3.1, numpy, scipy, pillow; `auto/chars/setup.sh` (branch main) once; walks for gaitcmp.py in auto/assets/mocap (main). Paths assume /home/user/lk.
1. `base.py` (base body numbers) -> `maketex.py` (saree prints) -> `lips.py` (mouth timing from voice/out/b.wav)
2. `sim.py walk|stand skirt|drape` and `plait_sim.py walk|stand` (cloth and plait, about 2 min each)
3. `final.sh` (240 frames, 720 wide, about 35 s each on 4 cores) -> `sound.py` -> `compose.py FRAMES OUT.mp4`
Checks: `gaitcmp.py` (legs against recorded walks), `footcheck.py` (feet don't slide). `scene.py SHOT WIDTH SAMPLES OUTDIR frames...` draws single frames.
stylise.py = her face and proportions, girl.py = body, eyes, lips; hair.py, dress.py, place.py (the lake), act.py (what she does), scene.py (cameras, light, face acting).

Plait: plait_sim.py treats her right arm as solid. patch.py redraws only the area round the plait in frames that are already drawn; final2.sh runs it and then draws shot C.
