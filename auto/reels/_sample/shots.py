"""Sample reel: 2 shots. Each build() makes the scene with toon.py helpers and keys frames 1..N."""
from toon import *


def build(shot, dur, fps):
    n = round(dur * fps)
    s = reset()
    world((0.02, 0.025, 0.05), 0.6)
    cam, tgt = camera(28)
    wall = mat('wall', (0.35, 0.22, 0.16)); floor = mat('floor', (0.18, 0.11, 0.07))
    box('floor', (0, 0, -0.05), (8, 8, 0.1), floor, outline=0)
    box('back', (0, 3, 1.5), (8, 0.2, 3), wall, outline=0)
    door = box('door', (0, 2.85, 1.0), (1.0, 0.12, 2.0), mat('door', (0.25, 0.12, 0.05)))
    light('POINT', (1.5, 0.5, 2.6), 180, (1.0, 0.7, 0.4), 0.3)
    light('AREA', (-2, -2, 3), 120, (0.5, 0.6, 1.0), 2.0, rot=(0.7, 0, -0.6))
    if shot == 1:
        key(cam, 'location', 1, (0, -6, 1.6)); key(cam, 'location', n, (0, -3.5, 1.4))
        tgt.location = (0, 2.8, 1.1)
        door.rotation_euler = (0, 0, 0); key(door, 'rotation_euler', int(n * 0.45), 0.0, 2)
        key(door, 'rotation_euler', n, -1.2, 2)
        return None
    ball = sph('ball', (0, 0.5, 0.4), 0.4, mat('ball', (0.9, 0.08, 0.06), rough=0.4), outline=0.02)
    cam.location = (2.5, -4, 1.4); tgt.location = (0, 0.5, 0.6)

    def on_frame(f):
        t = f / fps
        ball.location.z = 0.4 + 1.2 * abs(math.sin(t * 3.2))
    return on_frame
