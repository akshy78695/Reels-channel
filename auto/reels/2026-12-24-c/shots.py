import math, random
import bpy
from mathutils import Vector
from toon import *
from people import *

def build_room(day=False):
    # Colors and materials
    wall_mat = mat('wall', (0.85, 0.8, 0.75), rough=0.9)
    floor_mat = mat('floor', (0.3, 0.25, 0.2), rough=0.6)
    bed_wood = mat('bed_wood', (0.4, 0.2, 0.1), rough=0.7)
    mattress = mat('mattress', (0.9, 0.9, 0.9), rough=0.8)
    ac_mat = mat('ac_body', (0.95, 0.95, 0.95), rough=0.4)
    ac_vent = mat('ac_vent', (0.1, 0.1, 0.1), rough=0.8)
    
    # Room geometry
    box('floor', (0, 0, -0.05), (6, 8, 0.1), floor_mat)
    box('wall_back', (0, 3.0, 1.5), (6, 0.1, 3.0), wall_mat)
    box('wall_left', (-3.0, 0, 1.5), (0.1, 8, 3.0), wall_mat)
    box('wall_right', (3.0, 0, 1.5), (0.1, 8, 3.0), wall_mat)
    
    # Beds
    box('bed_l_frame', (-1.5, 0.5, 0.2), (1.4, 2.2, 0.4), bed_wood)
    box('bed_l_mat', (-1.5, 0.5, 0.45), (1.3, 2.1, 0.15), mattress, bevel=0.03)
    box('bed_r_frame', (1.5, 0.5, 0.2), (1.4, 2.2, 0.4), bed_wood)
    box('bed_r_mat', (1.5, 0.5, 0.45), (1.3, 2.1, 0.15), mattress, bevel=0.03)
    
    # AC Unit
    ac_y, ac_z = 2.9, 2.5
    box('ac_unit', (0, ac_y, ac_z), (1.2, 0.25, 0.35), ac_mat, bevel=0.02)
    box('ac_flap', (0, ac_y - 0.1, ac_z - 0.1), (1.0, 0.1, 0.05), ac_vent)
    
    # Lighting
    if day:
        world((0.6, 0.7, 0.8), 0.8)
        light('AREA', (0, -2, 3), 400, (1.0, 0.95, 0.9), size=4.0)
        light('SUN', (0, -5, 5), 2.5, (1.0, 0.9, 0.8), rot=(math.radians(60), 0, math.radians(-20)))
    else:
        world((0.12, 0.15, 0.25), 0.3)
        light('POINT', (0, 0, 2.5), 80, (0.8, 0.9, 1.0))
        # Small AC LED glow
        box('ac_led', (0.4, ac_y - 0.13, ac_z - 0.05), (0.05, 0.02, 0.02), emis('led', (0.1, 1.0, 0.2), 3))

def get_remote(name, scale=1.0):
    rem_mat = mat(name+'_mat', (0.1, 0.1, 0.1), rough=0.4)
    btn_mat = emis(name+'_btn', (1.0, 0.2, 0.1), 2)
    r = box(name, (0,0,0), (0.05 * scale, 0.15 * scale, 0.02 * scale), rem_mat, bevel=0.005)
    b = box(name+'_b', (0, 0.05 * scale, 0.01 * scale), (0.02 * scale, 0.02 * scale, 0.02 * scale), btn_mat)
    b.parent = r
    return r

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()
    
    # Define day/night based on shot
    is_day = shot in [7, 8, 9, 10, 11, 12, 13, 14, 15]
    build_room(day=is_day)
    
    cam, tgt = camera(30)
    
    # Characters
    rahul = person('rahul', 'man_young', clothes=['male_casualsuit01', 'shoes01'])
    sharma = person('sharma', 'man_middle', clothes=['male_casualsuit04', 'shoes02'])
    
    if shot == 1:
        # Wide shot, standoff on beds (standing on the mattresses at z=0.55)
        rahul.place((-1.5, 0.5), face=160, z=0.55)
        sharma.place((1.5, 0.5), face=200, z=0.55)
        rem1 = get_remote('r1')
        rem2 = get_remote('r2')
        rahul.hold('R', rem1)
        sharma.hold('R', rem2)
        rahul.reach('R', 1, 5, (0, 2.9, 2.5), hold_frames=n)
        sharma.reach('R', 1, 5, (0, 2.9, 2.5), hold_frames=n)
        
        # Camera pulled back to fit both comfortably in frame
        key(cam, 'location', 1, (0, -4.8, 1.5))
        key(cam, 'location', n, (0, -4.3, 1.6))
        tgt.location = (0, 0.5, 1.5)
        return None

    if shot == 2:
        # Rahul looking smug pressing remote, standing on mattress
        rahul.place((-1.5, 0.5), face=150, z=0.55)
        rem = get_remote('r1')
        rahul.hold('R', rem)
        rahul.reach('R', 1, int(n*0.3), (-1.2, 1.5, 1.5), hold_frames=n)
        rahul.idle(1, n, clip='talk')
        
        key(cam, 'location', 1, (-1.5, -1.5, 1.6))
        key(cam, 'location', n, (-1.4, -1.2, 1.6))
        tgt.location = (-1.5, 0.5, 1.6)
        return None

    if shot == 3:
        # Sharma shivering on bed
        sharma.place((1.5, 0.5), face=-45)
        sharma.sit(1, n, seat=0.55, clip='wait')
        # A folded blanket resting next to him on the bed
        box('razai', (1.5, 1.0, 0.6), (0.6, 0.8, 0.2), mat('blnk', (0.8, 0.3, 0.2)), bevel=0.05)
        
        key(cam, 'location', 1, (1.5, -1.5, 1.5))
        key(cam, 'location', n, (1.6, -1.2, 1.4))
        tgt.location = (1.5, 0.5, 1.2)
        return None

    if shot == 4:
        # Sharma creeping towards AC between the beds
        sharma.place((0.5, -1.0), face=170)
        rem = get_remote('r2')
        sharma.hold('R', rem)
        sharma.walk(1, n, (0.5, 1.5), style='creep')
        sharma.reach('R', int(n*0.5), int(n*0.8), (0, 2.9, 2.5), hold_frames=n)
        
        key(cam, 'location', 1, (2.5, -2.5, 1.2))
        key(cam, 'location', n, (2.0, -1.5, 1.3))
        tgt.location = (0.5, 1.0, 1.4)
        return None

    if shot == 5:
        # Rahul sliding remote under pillow
        rahul.place((-1.5, 0.5), face=90)
        rahul.sit(1, n, seat=0.55, clip='wait')
        rem = get_remote('r1')
        rahul.hold('R', rem)
        pillow = box('pillow', (-1.5, 1.2, 0.55), (0.6, 0.4, 0.1), mat('pill', (0.9, 0.9, 0.9)), bevel=0.04)
        rahul.reach('R', int(n*0.2), int(n*0.7), (-1.5, 1.2, 0.5), hold_frames=n)
        
        key(cam, 'location', 1, (-2.5, -0.5, 1.5))
        key(cam, 'location', n, (-2.2, -0.2, 1.4))
        tgt.location = (-1.5, 1.0, 0.6)
        return None

    if shot == 6:
        # Sharma pulling out universal remote on the floor
        sharma.place((0.8, -0.5), face=-20)
        sharma.idle(1, n, clip='talk_b')
        big_rem = get_remote('r_uni', scale=1.8)
        sharma.hold('R', big_rem)
        sharma.reach('R', 1, int(n*0.2), (1.2, -0.2, 1.2), hold_frames=n)
        
        key(cam, 'location', 1, (0.5, -1.5, 1.4))
        key(cam, 'location', n, (0.8, -1.2, 1.5))
        tgt.location = (0.8, -0.5, 1.5)
        return None

    if shot == 7:
        # Mechanic and both guys
        mech = person('mech', 'man_young', clothes=['male_worksuit01', 'shoes03'])
        mech.place((0, 1.8), face=0)
        rahul.place((-0.8, 0.0), face=160)
        sharma.place((0.8, 0.0), face=200)
        
        mech.idle(1, n, clip='look_around')
        rahul.idle(1, n)
        sharma.idle(1, n)
        
        key(cam, 'location', 1, (0, -2.5, 1.4))
        key(cam, 'location', n, (0, -2.0, 1.5))
        tgt.location = (0, 2.0, 1.5)
        return None

    if shot == 8 or shot == 9:
        # Mechanic talking and opening AC
        mech = person('mech', 'man_young', clothes=['male_worksuit01', 'shoes03'])
        mech.place((0, 2.2), face=-20)
        mech.talk(1, n, arms='L')
        mech.reach('R', 1, int(n*0.3), (0.2, 2.8, 2.4), hold_frames=n)
        
        key(cam, 'location', 1, (-1.0, 0.0, 1.5))
        key(cam, 'location', n, (-0.8, 0.5, 1.6))
        tgt.location = (0, 2.2, 1.6)
        return None

    if shot == 10:
        # AC close up (normal fan gently moving flap)
        ac_y, ac_z = 2.9, 2.5
        flap = bpy.data.objects['ac_flap']
        key(flap, 'location', 1, (0, ac_y - 0.1, ac_z - 0.1))
        key(flap, 'location', int(n*0.5), (0, ac_y - 0.12, ac_z - 0.12))
        key(flap, 'location', n, (0, ac_y - 0.1, ac_z - 0.1))
        
        key(cam, 'location', 1, (0.5, 1.5, 2.2))
        key(cam, 'location', n, (0.2, 1.8, 2.3))
        tgt.location = (0, 2.9, 2.5)
        return None

    if shot == 11 or shot == 12:
        # Rahul shocked/angry
        rahul.place((-0.8, 0.0), face=-20)
        rahul.talk(1, n, gesture=0.8)
        
        key(cam, 'location', 1, (-1.5, -2.0, 1.5))
        key(cam, 'location', n, (-1.2, -1.5, 1.6))
        tgt.location = (-1.0, 0.0, 1.6)
        return None

    if shot == 13:
        # Sharma points under bed
        sharma.place((0.8, 0.0), face=135) # facing towards Rahul's bed
        sharma.idle(1, n, clip='talk')
        sharma.reach('R', int(n*0.2), int(n*0.6), (-1.0, 0.5, 0.2), hold_frames=n)
        
        key(cam, 'location', 1, (1.5, -2.0, 1.5))
        key(cam, 'location', n, (1.2, -1.5, 1.4))
        tgt.location = (1.0, 0.0, 1.5)
        return None

    if shot == 14:
        # Ice blocks under bed
        ice_mat = mat('ice', (0.8, 0.9, 1.0), rough=0.1, emit=0.15, emit_col=(0.6, 0.8, 1.0))
        box('ice1', (-1.3, 0.8, 0.2), (0.6, 0.4, 0.3), ice_mat, bevel=0.02)
        box('ice2', (-1.6, 0.4, 0.15), (0.5, 0.5, 0.2), ice_mat, bevel=0.02)
        
        key(cam, 'location', 1, (-0.5, -1.0, 0.3))
        key(cam, 'location', n, (-1.0, -0.5, 0.3))
        tgt.location = (-1.5, 0.6, 0.2)
        return None

    if shot == 15:
        # Sharma laughing, Part 2 ask
        sharma.place((0.8, 0.0), face=-30)
        sharma.talk(1, n, gesture=1.0)
        
        key(cam, 'location', 1, (1.0, -2.5, 1.4))
        key(cam, 'location', n, (0.8, -2.0, 1.5))
        tgt.location = (1.0, 0.0, 1.6)
        return None

    return None
