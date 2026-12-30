# Three looks for our Hanuman (stills, 30 Dec 2026)
Brief, in the owner's words: handsome, innocent, macho, good looking.
1. Vanar prince: golden hair and beard, slight muzzle, gold mukut, red dhoti.
2. Divine: clean face, long dark hair, tall mukut, U tilak, marigold garland, red shawl, yellow dhoti.
3. Warrior: short beard, leaf headband, leather wrist guards, broadest build, maroon dhoti.

- `looks.py`: all numbers of the three looks. `LOOK=1|2|3` picks one.
- `still.py close|full|test WIDTH SAMPLES OUT.png`: one picture. `ENV=0` leaves the camp out, `Q=.3` thins the hair for quick tests.
- `mane.py`: long hair. `cloth.py`: dhoti, front panel and shawl settled by Blender's cloth solver on the posed body.
- `finish.py`: glow, vignette and the number. `cmp.sh`: the three side by side.
- `base.pkl` comes from `base.py`, as for the test clip. Paths point at /home/user/hl.
- Time: about 5 min a full picture and 13 min a close-up at 1080 wide, three at once on 4 cores.
- For movement: hair and cloth are settled for one pose only. A moving shot needs the cloth solver run through the move and the hair guides given their own motion.
