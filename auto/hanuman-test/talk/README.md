# Making a film-look picture talk, by code
One finished picture (last frame of the finished shot) is cleaned and then moved by code. No video model, no GitHub Actions.
1. plate.py: takes the leaf, gold cords and green specks out, adds face fur and a white cotton thread. Writes plate.npy and leaf.png.
2. lm.py: the lip, eyelid and iris lines of that picture, measured by hand on 6x crops.
3. talk.py OUT 81 240 [step]: lips, tongue, teeth, blinks, gaze, brows, head, leaf, dust, camera. 160 pictures at 1080x1920 took 22 s on 4 cores.
4. comp.py OUT.mp4: first 3.3 s come from the finished shot (slowed), then the talking pictures, captions and sound.
A new picture needs its own lm.py lines. The body hardly moves, so use real moving shots for action.
