# The Backwards Tag (Pocket Tales), 11 s test clip
Barley (bear), Nana (elephant) and Sarge (tin robot) on a toy shop counter at night. All shapes, fur and acting are our own code. Needs bpy 5.3.1, numpy, scipy, scikit-image, pillow; fonts Poppins (auto/assets/fonts) and Permanent Marker (Google Fonts, Apache licence) in /home/user/font. Paths assume /home/user/ts and /home/user/out.
1. `cutvo.py all` (trims the recorded voices in voice/out) -> `lips.py` (mouth timing)
2. `final.sh FIRST LAST` (frames 1-272, 720 wide, about 38 s each on 4 cores; skips finished ones)
3. `sound.py` -> `compose.py FRAMES OUT.mp4 272` (captions.txt, banner)
toy.py = kit (soft shapes, bones worked in numpy, fur, eyes, two-part arms); bear.py, nana.py, sarge.py = the toys; shop.py = the shop; act.py = everything anyone does, by time in seconds; scene.py = joins it, draws. In scene.py `pusher` keeps the trunk from passing through Barley's fur.
`t_bear.py`, `t_nana.py`, `t_set.py`: quick looks. The free lite voice model allows 10 requests a day.
Voices: Barley = Leda (take barley_d), Nana = Despina (take nana_f).
