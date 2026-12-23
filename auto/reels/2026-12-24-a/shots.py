import math, random
import bpy
from mathutils import Vector
from toon import *
from people import *

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()

    if shot == 1:
        # Hook: Man on street looking up, massive shadow falls over him
        world((0.6, 0.7, 0.9), 0.8)
        p = person('hero', 'man_young', clothes=['male_casualsuit04', 'shoes02'])
        p.place((0, 0), face=0)
        p.look(1, int(n * 0.4), (0, -2, 15))
        
        shadow_box = box('shadow', (10, -5, 15), (20, 20, 2), mat('dark_metal', (0.1, 0.1, 0.12)))
        key(shadow_box, 'location', 1, (10, -5, 15))
        key(shadow_box, 'location', n, (-2, -1, 15))
        
        light('SUN', (0, 0, 10), 3.0, (1.0, 0.9, 0.8), 0.1, rot=(math.radians(60), 0, math.radians(45)))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (1.5, -3.5, 1.2))
        key(cam, 'location', n, (1.2, -3.2, 1.0))
        tgt.location = (0, 0, 1.4)
        return None

    if shot == 2:
        # Top-down view of a miniature Wankhede stadium
        world((0.2, 0.6, 0.9), 1.0)
        stadium_green = mat('pitch', (0.15, 0.6, 0.2))
        stadium_white = mat('stands', (0.8, 0.8, 0.85))
        cyl('pitch', (0, 0, 0), 2, 0.1, stadium_green)
        bpy.data.objects['pitch'].scale = (1.2, 1.5, 1)
        
        t = torus('stands', (0, 0, 0.1), 2.2, 0.4, stadium_white)
        t.scale = (1.2, 1.5, 1)
        
        light('SUN', (0, 0, 10), 4.0, (1.0, 1.0, 1.0), 0.1)
        cam, tgt = camera(40)
        key(cam, 'location', 1, (0, -8, 7))
        key(cam, 'location', n, (0, -6, 5))
        tgt.location = (0, 0, 0)
        return None

    if shot == 3:
        # Man inside a glowing 100 sq ft wireframe box
        world((0.05, 0.05, 0.08), 0.2)
        p = person('hero', 'man_young', clothes=['male_casualsuit04', 'shoes02'])
        p.place((0, 0), face=0)
        p.idle(1, n, clip='look_around')
        
        wire_mat = emis('wire', (0.2, 0.8, 1.0), 8)
        pts = [(-1.5, -1.5, 0), (1.5, -1.5, 0), (1.5, 1.5, 0), (-1.5, 1.5, 0), (-1.5, -1.5, 0),
               (-1.5, -1.5, 3), (1.5, -1.5, 3), (1.5, 1.5, 3), (-1.5, 1.5, 3), (-1.5, -1.5, 3)]
        wire('w1', pts, 0.03, wire_mat)
        
        light('POINT', (0, -1, 2), 60, (0.2, 0.8, 1.0), 0.1)
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0, -5, 1.5))
        key(cam, 'location', n, (0, -4.5, 1.2))
        tgt.location = (0, 0, 1.4)
        return None

    if shot == 4:
        # Scale: Burj Khalifa vs Mount Everest vs Mega Block
        world((0.4, 0.6, 0.9), 1.0)
        cyl('burj', (-20, 0, 4.1), 0.5, 8.2, mat('grey', (0.6, 0.6, 0.62)))
        cone('everest', (0, 0, 44), 40, 0, 88, mat('snow', (0.9, 0.9, 0.95)))
        box('mega', (20, 0, 55), (4, 4, 110), mat('bldg', (0.1, 0.1, 0.15)))
        
        light('SUN', (-10, -10, 20), 4.0, (1.0, 0.9, 0.8))
        cam, tgt = camera(24)
        key(cam, 'location', 1, (0, -120, 10))
        key(cam, 'location', n, (0, -120, 40))
        key(tgt, 'location', 1, (0, 0, 20))
        key(tgt, 'location', n, (0, 0, 30))
        return None

    if shot == 5:
        # Rushing up the side of the 3500-floor building
        world((0.3, 0.4, 0.6), 1.0)
        win_mat = stripes('windows', (0.05, 0.05, 0.08), (0.8, 0.7, 0.4), scale=200, axis='Z', rough=0.2, metal=0.8)
        box('mega_wall', (0, 0, 50), (20, 20, 100), win_mat)
        
        light('SUN', (0, -10, 50), 3.0, (1.0, 0.8, 0.6))
        cam, tgt = camera(18)
        key(cam, 'location', 1, (0, -11, 2))
        key(cam, 'location', n, (0, -10.5, 45))
        tgt.location = (0, 0, 50)
        return None

    if shot == 6:
        # Ground floor in perpetual darkness
        world((0.15, 0.15, 0.18), 0.3)
        p = person('hero', 'man_young', clothes=['male_casualsuit04', 'shoes02'])
        p.place((0, 0), face=-30)
        p.idle(1, n, clip='look_around', arms='L')
        
        fl = cyl('flash', (0, 0, 0), 0.03, 0.15, mat('black', (0.1, 0.1, 0.1)))
        p.hand_at('R', 1, (0.3, -0.4, p.hip_h + 0.3))
        p.grip('R', 1)
        p.hold('R', fl)
        
        light('SPOT', (0.3, -0.4, p.hip_h + 0.3), 300, (1.0, 0.9, 0.8), size=0.4, rot=(math.radians(70), 0, math.radians(-30)))
        light('AREA', (0, -2, 2), 60, (0.6, 0.7, 0.9), 2)
        cam, tgt = camera(30)
        key(cam, 'location', 1, (-1.5, -2.5, 1.2))
        key(cam, 'location', n, (-1.2, -2.2, 1.3))
        tgt.location = (0, 0, 1.5)
        return None

    if shot == 7:
        # Looking straight up, tiny sliver of light
        world((0.1, 0.1, 0.15), 0.3)
        box('wall1', (-3, 0, 50), (2, 10, 100), mat('w', (0.1, 0.1, 0.1)))
        box('wall2', (3, 0, 50), (2, 10, 100), mat('w', (0.1, 0.1, 0.1)))
        box('sky_patch', (0, 0, 100), (2, 2, 1), emis('sky', (0.6, 0.8, 1.0), 12))
        
        light('POINT', (0, 0, 10), 300, (0.6, 0.7, 0.9))
        cam, tgt = camera(24)
        key(cam, 'location', 1, (0, 0, 1))
        key(cam, 'location', n, (0, 0, 2))
        tgt.location = (0, 0, 100)
        return None

    if shot == 8:
        # Top of the building above the clouds, a plane flies by
        world((0.1, 0.4, 0.8), 1.2)
        light('SUN', (0, 0, 10), 4.0, (1.0, 0.95, 0.9))
        
        box('top_roof', (0, 0, -5), (12, 12, 10), mat('roof', (0.7, 0.7, 0.72)))
        for i in range(5):
            sph(f'cloud{i}', (random.uniform(-10, 10), random.uniform(-5, 15), -1), 6, mat('cloud', (1, 1, 1)))
            bpy.data.objects[f'cloud{i}'].scale = (1.5, 1.5, 0.2)
            
        plane_body = cyl('plane', (-15, 5, 4), 0.5, 4, mat('white', (0.9, 0.9, 0.9)), rot=(0, math.radians(90), 0))
        key(plane_body, 'location', 1, (-15, 5, 4))
        key(plane_body, 'location', n, (15, 5, 4))
        
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0, -15, 2))
        key(cam, 'location', n, (0, -12, 3))
        tgt.location = (0, 0, 0)
        return None

    if shot == 9:
        # Balcony in freezing cold, man puts on oxygen mask
        world((0.5, 0.7, 1.0), 1.2)
        box('balcony', (0, 0, -0.1), (4, 4, 0.2), mat('snow', (0.95, 0.95, 0.98)))
        box('b_wall', (0, 2, 2), (4, 0.2, 4), mat('wall', (0.3, 0.3, 0.32)))
        
        p = person('hero', 'man_young', clothes=['male_casualsuit04', 'shoes02'])
        p.place((0, 0), face=-20)
        p.idle(1, n, clip='wait', arms='L')
        
        mask = sph('mask', (0, 0, 0), 0.08, mat('cyan_plastic', (0.1, 0.8, 0.9), rough=0.2))
        p.hand_at('R', 1, (0.1, -0.3, p.hip_h + 0.6))
        p.grip('R', 1)
        p.hold('R', mask)
        
        light('SUN', (-5, -5, 5), 3.0, (1.0, 0.95, 0.9))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (-1.5, -2.2, 1.4))
        key(cam, 'location', n, (-1.2, -1.8, 1.5))
        tgt.location = (0, 0, 1.5)
        return None

    if shot == 10:
        # Lift dropping rapidly
        world((0.2, 0.2, 0.2), 0.5)
        box('car_back', (0, 1.5, 1.2), (1.6, 0.04, 2.4), mat('steel', (0.5, 0.5, 0.52), metal=1.0))
        
        # Simulating dropping floor numbers by moving red strips downwards
        for i in range(4):
            t = box(f't{i}', (0, 1.45, 1.5 + i * 2), (0.6, 0.02, 0.2), emis('red_led', (1.0, 0.1, 0.1), 6))
            key(t, 'location', 1, (0, 1.45, 1.5 + i * 2))
            key(t, 'location', n, (0, 1.45, -2.5 + i * 2))
            
        light('POINT', (0, 0, 2), 100, (1.0, 0.9, 0.8))
        cam, tgt = camera(30)
        # Camera shake
        for f in range(1, n, 4):
            key(cam, 'location', f, (random.uniform(-0.02, 0.02), -1.5, 1.5 + random.uniform(-0.02, 0.02)))
        tgt.location = (0, 1.4, 1.5)
        return None

    if shot == 11:
        # Re-hook: Man inside lift, bored/tired waiting
        world((0.2, 0.2, 0.2), 0.5)
        box('car_back', (0, 1.5, 1.2), (1.6, 0.04, 2.4), mat('steel', (0.5, 0.5, 0.52), metal=1.0))
        
        p = person('hero', 'man_young', clothes=['male_casualsuit04', 'shoes02'])
        p.place((0, 0.8), face=0)
        p.idle(1, n, clip='look_around')
        
        light('POINT', (0, 0, 2), 80, (1.0, 0.9, 0.8))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0.5, -1.0, 1.4))
        key(cam, 'location', n, (0.2, -0.8, 1.4))
        tgt.location = (0, 0.8, 1.4)
        return None

    if shot == 12:
        # Mega building cracks the ground
        world((0.4, 0.5, 0.6), 1.0)
        box('bldg_base', (0, 0, 10), (6, 6, 20), mat('dark_bldg', (0.1, 0.1, 0.15)))
        
        g1 = box('g1', (-6, 0, -0.5), (11.8, 12, 1), mat('ground', (0.3, 0.25, 0.2)))
        g2 = box('g2', (6, 0, -0.5), (11.8, 12, 1), mat('ground', (0.3, 0.25, 0.2)))
        
        key(g1, 'rotation_euler', 1, (0, 0, 0))
        key(g1, 'rotation_euler', n, (0, -0.15, 0))
        key(g2, 'rotation_euler', 1, (0, 0, 0))
        key(g2, 'rotation_euler', n, (0, 0.15, 0))
        
        key(bpy.data.objects['bldg_base'], 'location', 1, (0, 0, 10))
        key(bpy.data.objects['bldg_base'], 'location', n, (0, 0, 9.2))
        
        light('SUN', (0, -10, 10), 3.0, (1.0, 0.9, 0.8))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0, -15, 2))
        key(cam, 'location', n, (0, -12, 3))
        tgt.location = (0, 0, 0)
        return None

    if shot == 13:
        # Seawater floods in
        world((0.4, 0.5, 0.6), 1.0)
        box('bldg_base2', (0, 0, 10), (6, 6, 20), mat('dark_bldg', (0.1, 0.1, 0.15)))
        
        water = plane('water', (0, 0, -1), (40, 40), mat('sea', (0.1, 0.4, 0.6), rough=0.1, metal=0.2))
        key(water, 'location', 1, (0, 0, -1))
        key(water, 'location', n, (0, 0, 2.5))
        
        light('SUN', (0, -10, 10), 3.0, (1.0, 0.9, 0.8))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (8, -12, 1.5))
        key(cam, 'location', n, (6, -10, 3.5))
        tgt.location = (0, 0, 1)
        return None

    if shot == 14:
        # Scientist pointing at tablet
        world((0.6, 0.7, 0.8), 1.0)
        p = person('scientist', 'man_middle', clothes=['male_worksuit01', 'shoes01'])
        p.place((0, 0), face=-10)
        p.talk(1, n, gesture=0.6)
        
        light('SUN', (-5, -5, 5), 2.5, (1.0, 0.9, 0.8))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-1.2, -2.5, 1.3))
        key(cam, 'location', n, (-1.0, -2.0, 1.4))
        tgt.location = (0, 0, 1.5)
        return None

    if shot == 15:
        # Scientist pointing at camera / open thread follow ask
        world((0.6, 0.7, 0.8), 1.0)
        p = person('scientist', 'man_middle', clothes=['male_worksuit01', 'shoes01'])
        p.place((0, 0), face=0)
        p.talk(1, n, gesture=0.6)
        
        light('SUN', (-5, -5, 5), 2.5, (1.0, 0.9, 0.8))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-1.2, -2.2, 1.4))
        key(cam, 'location', n, (-1.0, -1.8, 1.5))
        tgt.location = (0, 0, 1.5)
        return None

    return None
