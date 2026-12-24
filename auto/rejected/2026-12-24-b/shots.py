import math, random
import bpy
from mathutils import Vector
from toon import *
from people import *

def build_room(messy=True, divider=False, shoebox=False):
    # Floor and Walls
    floor = box('floor', (0, 0, -0.05), (6, 6, 0.1), mat('floor', (0.75, 0.68, 0.6)))
    wb = box('wb', (0, 3, 1.5), (6, 0.1, 3), mat('wall', (0.92, 0.9, 0.88)))
    wl = box('wl', (-3, 0, 1.5), (0.1, 6, 3), mat('wall', (0.92, 0.9, 0.88)))
    
    # Right wall with a properly modeled doorway
    wr1 = box('wr1', (3, 1.5, 1.5), (0.1, 3.0, 3), mat('wall', (0.92, 0.9, 0.88)))
    wr2 = box('wr2', (3, -2.5, 1.5), (0.1, 1.0, 3), mat('wall', (0.92, 0.9, 0.88)))
    wr_top = box('wr_top', (3, -1.0, 2.5), (0.1, 2.0, 1), mat('wall', (0.92, 0.9, 0.88)))
    
    ceil = box('ceil', (0, 0, 3.05), (6, 6, 0.1), mat('ceil', (0.95, 0.95, 0.95)))
    
    # Window
    box('win_frame', (0, 2.95, 1.5), (1.5, 0.15, 1), mat('frame', (0.25, 0.25, 0.25)))
    box('win_glass', (0, 2.95, 1.5), (1.4, 0.05, 0.9), emis('glass', (0.8, 0.9, 1.0), 2))
    
    # Door (Open slightly inwards so characters can pass)
    box('door', (3.0, -2.0, 1.0), (0.12, 1.2, 2.0), mat('door_wood', (0.45, 0.25, 0.15)), rot=(0, 0, 1.0))
    
    # Bed
    box('bed_base', (-1.5, 1.5, 0.2), (2, 2.8, 0.4), mat('wood', (0.4, 0.2, 0.1)))
    box('mattress', (-1.5, 1.5, 0.45), (1.9, 2.7, 0.15), mat('bedding', (0.3, 0.4, 0.5)))
    box('pillow', (-1.5, 2.6, 0.55), (0.8, 0.4, 0.1), mat('white_cloth', (0.9, 0.9, 0.9)))
    
    # Study Table & Chair
    box('table', (1.5, 2.2, 0.75), (1.6, 0.8, 0.05), mat('wood_light', (0.6, 0.4, 0.25)))
    for x in (0.8, 2.2):
        for y in (1.9, 2.5):
            cyl(f'leg_{x}_{y}', (x, y, 0.375), 0.03, 0.75, mat('metal_blk', (0.15, 0.15, 0.15)))
            
    box('chair_seat', (1.5, 1.2, 0.45), (0.5, 0.5, 0.05), mat('blk', (0.1, 0.1, 0.1)))
    box('chair_back', (1.5, 0.95, 0.8), (0.5, 0.05, 0.4), mat('blk', (0.1, 0.1, 0.1)))
    cyl('chair_base', (1.5, 1.2, 0.22), 0.04, 0.45, mat('metal_grey', (0.5, 0.5, 0.5)))
    
    # Laptop
    box('laptop', (1.5, 2.0, 0.78), (0.4, 0.28, 0.02), mat('silver', (0.7, 0.7, 0.72), metal=0.8))
    
    if messy:
        # Clothes pile on chair
        sph('c1', (1.5, 1.2, 0.55), 0.2, mat('cloth1', (0.8, 0.25, 0.25)), scale=(1.2, 1, 0.5))
        sph('c2', (1.5, 1.1, 0.65), 0.2, mat('cloth2', (0.25, 0.6, 0.3)), scale=(1, 1.2, 0.5))
        sph('c3', (1.5, 1.3, 0.75), 0.15, mat('cloth3', (0.2, 0.3, 0.8)), scale=(1.5, 1, 0.5))
        # Books/mess on floor
        box('book1', (1.0, 0.5, 0.02), (0.3, 0.4, 0.04), mat('b1', (0.9, 0.8, 0.2)), rot=(0,0,0.4))
        box('book2', (1.2, 0.7, 0.02), (0.3, 0.4, 0.04), mat('b2', (0.2, 0.5, 0.8)), rot=(0,0,-0.2))
        # Tangled wires strictly on table
        wire('w1', [(1.6, 2.2, 0.78), (1.5, 2.1, 0.78), (1.7, 2.3, 0.78)], 0.005, mat('wire_blk', (0.05, 0.05, 0.05)))
        wire('w2', [(1.6, 2.0, 0.78), (1.8, 2.1, 0.78)], 0.005, mat('wire_wht', (0.9, 0.9, 0.9)))
        box('ext_board', (1.7, 2.3, 0.79), (0.25, 0.08, 0.03), mat('plastic', (0.9, 0.9, 0.9)))
    else:
        if shoebox:
            # Neat table with shoebox
            box('shoebox', (1.8, 2.3, 0.82), (0.3, 0.15, 0.1), mat('sb_cardboard', (0.8, 0.5, 0.3)))
            wire('w_neat', [(1.8, 2.3, 0.78), (1.6, 2.1, 0.78)], 0.005, mat('wire_blk', (0.05, 0.05, 0.05)))
            
    if divider:
        # Tension rod and curtain dividing the study area
        box('pillar', (0.1, 1.5, 1.5), (0.2, 1.0, 3.0), mat('wall', (0.92, 0.9, 0.88)))
        cyl('tension_rod', (1.5, 1.5, 2.0), 0.015, 2.8, mat('metal_rod', (0.8, 0.8, 0.85), metal=0.9), rot=(0, math.radians(90), 0))
        box('curtain', (1.5, 1.5, 1.0), (2.8, 0.04, 2.0), mat('curtain_cloth', (0.25, 0.5, 0.65)))

def setup_lights():
    world((0.15, 0.15, 0.18), 0.6)
    light('AREA', (0, 2.8, 1.5), 180, (0.8, 0.9, 1.0), 2.0)
    light('POINT', (0, 0, 2.8), 160, (1.0, 0.85, 0.7), 0.5)

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()
    
    if shot == 1:
        build_room(messy=True, divider=False, shoebox=False)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((0, -0.5), face=180)
        p.idle(1, n, clip='sit_think')
        cam, tgt = camera(28)
        key(cam, 'location', 1, (0, -3.5, 1.5)); key(cam, 'location', n, (0, -3.2, 1.6))
        tgt.location = (0, 0, 1.2)
        return None
        
    if shot == 2:
        build_room(messy=True, divider=False, shoebox=False)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((0.5, 1.0), face=90)
        p.reach('R', 1, int(n * 0.6), (1.5, 1.2, 0.8), back=n)
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.5, 0.5, 1.4)); key(cam, 'location', n, (-0.2, 0.6, 1.3))
        tgt.location = (1.5, 1.2, 0.8)
        return None
        
    if shot == 3:
        build_room(messy=True, divider=False, shoebox=False)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((1.0, 0.5), face=0)
        p.idle(1, n)
        ll = person('landlord', 'man_middle', clothes=['male_casualsuit03', 'shoes01'], style='real')
        # Placed safely inside the room
        ll.place((2.0, -0.8), face=-70)
        ll.talk(1, n, gesture=0.8)
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0.5, -2.5, 1.3)); key(cam, 'location', n, (0.8, -2.2, 1.4))
        tgt.location = (2.2, -0.5, 1.4)
        return None
        
    if shot == 4:
        build_room(messy=True, divider=False, shoebox=False)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((0, 0), face=180)
        p.idle(1, n)
        # Held safely in front of body
        rod = cyl('held_rod', (0,0,0), 0.015, 1.5, mat('metal_rod', (0.8, 0.8, 0.85), metal=0.9), rot=(0.5, 0, 0))
        p.hold('R', rod, offset=(0, 0, 0.3))
        p.hand_at('R', 1, (0.3, -0.4, p.hip_h + 0.3))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (-1.0, -2.5, 1.2)); key(cam, 'location', n, (-0.8, -2.2, 1.3))
        tgt.location = (0, 0, 1.4)
        return None

    if shot == 5:
        build_room(messy=True, divider=False, shoebox=False)
        setup_lights()
        cyl('tension_rod', (2.8, 1.5, 2.0), 0.015, 0.4, mat('metal_rod', (0.8, 0.8, 0.85), metal=0.9), rot=(0, math.radians(90), 0))
        cam, tgt = camera(45)
        key(cam, 'location', 1, (2.2, 1.2, 1.8)); key(cam, 'location', n, (2.4, 1.3, 1.9))
        tgt.location = (3.0, 1.5, 2.0)
        return None

    if shot == 6:
        build_room(messy=True, divider=True, shoebox=False)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        # Face angled so reaching with right arm is forward and natural
        p.place((1.2, 1.0), face=150)
        p.reach('R', 1, int(n * 0.6), (1.5, 1.4, 2.0), back=n)
        cam, tgt = camera(32)
        key(cam, 'location', 1, (-0.5, 0.0, 1.2)); key(cam, 'location', n, (-0.2, 0.2, 1.4))
        tgt.location = (1.2, 1.2, 1.6)
        return None

    if shot == 7:
        build_room(messy=False, divider=True, shoebox=False)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((0, 0), face=180)
        p.idle(1, n)
        cam, tgt = camera(28)
        key(cam, 'location', 1, (-1.5, -2.5, 1.4)); key(cam, 'location', n, (-1.2, -2.2, 1.5))
        tgt.location = (1.5, 1.5, 1.2)
        return None

    if shot == 8:
        build_room(messy=True, divider=True, shoebox=False)
        setup_lights()
        cam, tgt = camera(40)
        key(cam, 'location', 1, (1.0, 1.8, 1.2)); key(cam, 'location', n, (1.2, 1.9, 1.1))
        tgt.location = (1.6, 2.2, 0.78)
        return None

    if shot == 9:
        build_room(messy=False, divider=True, shoebox=False)
        setup_lights()
        wire('w1', [(1.6, 2.2, 0.78), (1.5, 2.1, 0.78), (1.7, 2.3, 0.78)], 0.005, mat('wire_blk', (0.05, 0.05, 0.05)))
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((0.8, 2.0), face=90)
        p.reach('R', 1, int(n * 0.7), (1.8, 2.3, 0.85))
        sb = box('shoebox_drop', (1.8, 2.3, 1.2), (0.3, 0.15, 0.1), mat('sb_cardboard', (0.8, 0.5, 0.3)))
        key(sb, 'location', 1, (1.8, 2.3, 1.2))
        key(sb, 'location', int(n * 0.7), (1.8, 2.3, 0.82))
        cam, tgt = camera(35)
        # Positioned right to frame both shoebox and hand clearly without body blocking
        key(cam, 'location', 1, (2.5, 1.8, 1.4)); key(cam, 'location', n, (2.3, 1.9, 1.3))
        tgt.location = (1.8, 2.3, 0.82)
        return None

    if shot == 10:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        cam, tgt = camera(40)
        key(cam, 'location', 1, (1.0, 1.8, 1.1)); key(cam, 'location', n, (1.2, 1.9, 1.0))
        tgt.location = (1.8, 2.3, 0.82)
        return None

    if shot == 11:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((0, 0), face=180)
        p.idle(1, n)
        cam, tgt = camera(26)
        key(cam, 'location', 1, (0, -3.5, 1.5)); key(cam, 'location', n, (0, -3.0, 1.6))
        tgt.location = (0, 0, 1.2)
        return None

    if shot == 12:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        # Placed perfectly on edge of mattress
        p.place((-0.6, 1.5), face=90)
        p.sit(1, n, seat=0.53)
        cam, tgt = camera(30)
        key(cam, 'location', 1, (1.0, -1.0, 1.4)); key(cam, 'location', n, (0.8, -0.8, 1.3))
        tgt.location = (-0.6, 1.5, 1.0)
        return None

    if shot == 13:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        ll = person('landlord', 'man_middle', clothes=['male_casualsuit03', 'shoes01'], style='real')
        # Walk path passing right through the door gap
        ll.place((3.8, -1.0), face=-90)
        ll.walk(1, n, (1.8, -1.0))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0, -3.0, 1.3)); key(cam, 'location', n, (0.2, -2.5, 1.4))
        tgt.location = (2.0, -1.0, 1.4)
        return None

    if shot == 14:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        # Placed safely on floor next to bed
        p.place((0.2, 1.0), face=90)
        p.idle(1, n)
        cam, tgt = camera(35)
        key(cam, 'location', 1, (1.5, -1.0, 1.3)); key(cam, 'location', n, (1.2, -0.8, 1.4))
        tgt.location = (0.2, 1.0, 1.5)
        return None

    if shot == 15:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        ll = person('landlord', 'man_middle', clothes=['male_casualsuit03', 'shoes01'], style='real')
        ll.place((1.0, -0.5), face=0)
        ll.play('look_around', 1, n)
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-1.0, -2.5, 1.4)); key(cam, 'location', n, (-0.8, -2.2, 1.5))
        tgt.location = (1.0, -0.5, 1.5)
        return None

    if shot == 16:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        ll = person('landlord', 'man_middle', clothes=['male_casualsuit03', 'shoes01'], style='real')
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        ll.place((0.6, 0), face=-90)
        p.place((-0.4, 0), face=90)
        ll.reach('R', 1, int(n * 0.4), (-0.1, 0, 1.4))
        ll.talk(1, n)
        p.idle(1, n)
        cam, tgt = camera(32)
        key(cam, 'location', 1, (0.5, -2.5, 1.3)); key(cam, 'location', n, (0.2, -2.2, 1.4))
        tgt.location = (0.1, 0, 1.4)
        return None

    if shot == 17:
        build_room(messy=False, divider=True, shoebox=True)
        setup_lights()
        p = person('sameer', 'man_young', clothes=['male_casualsuit04', 'shoes02'], style='real')
        p.place((0, 0), face=180)
        p.talk(1, n)
        cam, tgt = camera(32)
        key(cam, 'location', 1, (0, -2.5, 1.4)); key(cam, 'location', n, (0, -2.0, 1.5))
        tgt.location = (0, 0, 1.5)
        return None

    return None
