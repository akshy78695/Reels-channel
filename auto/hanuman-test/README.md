# Hanuman, 10 s test clip (Kissa Hanuman Ka)
Our own 3D Hanuman holding the mountain. Needs bpy 5.3.1, numpy, scipy, pillow, and the CC0 body data files of makehumancommunity/mpfb2 (read as data only, see base.py). Paths assume /home/user/hn.
1. `base.py` (strong body as numbers) -> `stylise.py` (proportions, muzzle, eyes, ears)
2. `final.sh` (240 frames, 720 wide, about 40 s each on 4 cores) -> `sound.py` -> `compose.py FRAMES OUT.mp4`
han.py = body, face sliders, skin that keeps the shoulders round; fur.py + coat.py = fur, brows, tail; dress.py = dhoti, crown, gold, gada; pose.py = stance and hands; place.py = mountain, camp, moon; scene.py = acting, cameras, light.
`t_face.py`, `t_body.py`: quick look at the face and body. `scene.py SHOT WIDTH SAMPLES OUTDIR frames...` draws single frames.
Voices: voice/out (Hanuman = Achird, Sushen = Algenib, free lite voice model). Only the end of h3 is used.
