"""Proof scenes for the animation benchmark (Dec 24): a Mumbai street at golden hour.
shot 1: the camera rises from the street up the front of a 7-floor apartment block.
shot 2: street level close-up: a rickshaw waiting, a chai counter, people doing everyday things.
shot 3: a balcony close-up: clothes drying on the line, plants, grills, AC box."""
import math
import bpy
from toon import *
from city import *
from people import *


def street_set(n, people=True):
    sky('evening')
    street(-28, 28, 0.0, 10.0)
    building((-8.0, 0.0), floors=7, bays=5, color='peach', seed=1)
    building((8.4, 0.0), floors=6, bays=4, color='blue', seed=2)
    building((-22.6, 0.0), floors=8, bays=4, color='cream', seed=3)
    building((21.6, 0.0), floors=5, bays=3, color='pink', seed=4)
    rickshaw((-2.0, -4.6), face=180, name='rick1')
    rickshaw((4.5, -9.5), face=0, name='rick2')
    tree((14.5, -2.0), 6.5, 1)
    for i, (x, r) in enumerate(((0.8, 20), (1.5, -15), (5.9, 160))):
        prop('plastic_monobloc_chair_01', (x, -2.2, 0.2), r, height=0.82)
    prop('wooden_crate_01', (-4.5, -0.7, 0.2), 10, height=0.45)
    prop('wooden_crate_02', (-4.3, -0.7, 0.65), -5, height=0.4)
    prop('utility_box_01', (7.6, -0.5, 0.2), 0, height=1.3)
    prop('metal_trash_can', (-6.2, -2.5, 0.2), 0, height=0.9)
    prop('potted_plant_01', (-1.8, -0.6, 0.2), 0, height=0.9)
    if not people:
        return
    # everyday life in the foreground: a man reading on a plastic chair, a woman walking past with a bag,
    # a shopkeeper at his counter, two neighbours chatting
    a = person('a', 'man_middle', outfit='kurta_pyjama', facial='moustache', hair='short02', tone='brown')
    a.place((1.5, -2.0), face=200); a.sit(1, n, seat=0.6, seed=1)
    w = person('w', 'woman_middle', outfit='salwar_kameez', outfit_color=(0.6, 0.2, 0.35), hair='braid01', tone='wheatish')
    w.place((-5.0, -1.4), face=90); w.walk(1, n, (3.5, -1.4))
    k = person('k', 'man_young', clothes=['male_casualsuit02', 'shoes05'], hair='short04', tone='wheatish')
    k.place((-3.3, 1.2), face=0); k.talk(1, n, seed=2)
    c = person('c', 'man_middle', clothes=['male_casualsuit02', 'shoes05'], hair='short02', tone='brown')
    c.place((6.6, -1.6), face=250); c.talk(1, n, seed=1)
    # the shopkeeper behind the Patel Kirana counter
    sk = person('sk', 'man_middle', outfit='kurta_pyjama', outfit_color=(0.85, 0.8, 0.6), hair='short04', tone='wheatish')
    sk.place((-5.6, 1.1), face=0); sk.talk(1, n, seed=3)
    breeze(n)


def build(shot, dur, fps):
    n = max(2, round(dur * fps))
    reset()
    cam, tgt = camera(24)
    if shot == 1:
        street_set(n)
        key(cam, 'location', 1, (-7.0, -10.5, 1.7)); key(cam, 'location', n, (-4.0, -12.5, 6.5))
        key(tgt, 'location', 1, (3.0, 1.0, 4.5)); key(tgt, 'location', n, (2.0, 1.0, 11.0))
    elif shot == 2:
        street_set(n)
        cam.data.lens = 28
        # across the road at eye level: the rickshaw in front, the kirana shop and its shopkeeper behind it,
        # the woman walking past with her bag
        key(cam, 'location', 1, (-7.8, -7.4, 1.5)); key(cam, 'location', n, (-6.8, -7.1, 1.55))
        key(tgt, 'location', 1, (-3.6, -0.5, 1.9)); key(tgt, 'location', n, (-2.6, -0.5, 1.95))
    else:
        street_set(n, people=False); breeze(n, 7.0)
        cam.data.lens = 35
        # a low balcony near the middle of the main block that has washing on its line (not a corner one,
        # so the building fills the frame)
        bpy.context.view_layer.update()
        c = sorted((o for o in bpy.data.objects if o.name.startswith('b1_cl') and o.type == 'MESH'),
                   key=lambda o: abs(o.matrix_world.translation.x) * 2 + o.matrix_world.translation.z)[0]
        p = c.matrix_world.translation
        key(cam, 'location', 1, (p.x - 1.0, p.y - 5.0, p.z - 0.2)); key(cam, 'location', n, (p.x - 0.2, p.y - 4.3, p.z))
        key(tgt, 'location', 1, (p.x, p.y + 0.6, p.z - 0.6)); key(tgt, 'location', n, (p.x + 0.2, p.y + 0.6, p.z - 0.5))
    return None
