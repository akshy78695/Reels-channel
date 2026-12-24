"""Proof scene for the animation benchmark (Dec 24): a Mumbai street at golden hour, with apartment blocks that
read as Mumbai buildings without captions. One shot: the camera starts at a rickshaw on the street and rises up
the front of the main building to its roof tanks."""
import math
from toon import *
from city import *
from people import *


def build(shot, dur, fps):
    n = max(2, round(dur * fps))
    reset()
    sky('evening')
    street(-28, 28, 0.0, 10.0)
    building((-8.0, 0.0), floors=7, bays=5, color='peach', seed=1)
    building((8.4, 0.0), floors=6, bays=4, color='blue', seed=2)
    building((-22.6, 0.0), floors=8, bays=4, color='cream', seed=3)
    building((21.6, 0.0), floors=5, bays=3, color='pink', seed=4)
    # across the road, seen only when the camera looks back
    rickshaw((-2.0, -5.2), face=180, name='rick1')
    rickshaw((4.5, -9.5), face=0, name='rick2')
    tree((14.5, -2.0), 6.5, 1)
    # street life: plastic chairs and crates outside the shops, a utility box, a dustbin, plants
    for i, (x, r) in enumerate(((0.8, 20), (1.5, -15), (5.9, 160))):
        prop('plastic_monobloc_chair_01', (x, -2.2, 0.2), r, height=0.82)
    prop('wooden_crate_01', (-4.5, -0.7, 0.2), 10, height=0.45)
    prop('wooden_crate_02', (-4.3, -0.7, 0.65), -5, height=0.4)
    prop('utility_box_01', (7.6, -0.5, 0.2), 0, height=1.3)
    prop('metal_trash_can', (-6.2, -2.5, 0.2), 0, height=0.9)
    prop('potted_plant_01', (-1.8, -0.6, 0.2), 0, height=0.9)
    # people on the footpath
    a = person('a', 'man_young', clothes=['male_casualsuit02', 'shoes05'], hair='short04', tone='wheatish')
    a.place((-1.0, -1.6), face=90); a.walk(1, n, (4.0, -1.6))
    b = person('b', 'man_middle', outfit='kurta_pyjama', facial='moustache', hair='short02', tone='brown')
    b.place((2.6, -0.9), face=0); b.idle(1, n, seed=2)
    c = person('c', 'woman_middle', outfit='salwar_kameez', outfit_color=(0.6, 0.2, 0.35), hair='braid01', tone='wheatish')
    c.place((3.3, -1.0), face=300); c.talk(1, n, seed=1)
    cam, tgt = camera(24)
    # three-quarter view from across the road: buildings recede down the street, shops at eye level
    key(cam, 'location', 1, (-7.0, -10.5, 1.7)); key(cam, 'location', n, (-4.0, -12.5, 6.5))
    key(tgt, 'location', 1, (3.0, 1.0, 4.5)); key(tgt, 'location', n, (2.0, 1.0, 11.0))
    return None
