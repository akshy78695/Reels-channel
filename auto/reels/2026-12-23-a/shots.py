import bpy
import math
from toon import *
from people import *

def room(time='night'):
    wall = mat('wall', (0.75, 0.65, 0.5), rough=0.9)
    floor = mat('floor', (0.4, 0.3, 0.2), rough=0.8)
    box('r_floor', (0, 0, -0.05), (6, 6, 0.1), floor, outline=0)
    box('r_wall_back', (0, 3, 1.5), (6, 0.2, 3), wall, outline=0.01)
    box('r_wall_left', (-3, 0, 1.5), (0.2, 6, 3), wall, outline=0.01)
    box('r_wall_right', (3, 0, 1.5), (0.2, 6, 3), wall, outline=0.01)
    
    wood = mat('wood', (0.3, 0.2, 0.1), rough=0.7)
    box('door_frame', (2.9, 0, 1.0), (0.25, 1.2, 2.0), mat('frame', (0.2, 0.1, 0.05)), outline=0)
    
    door_root = bpy.data.objects.new('door_root', None)
    door_root.location = (2.9, 0, 1.0)
    bpy.context.collection.objects.link(door_root)
    door = box('door', (0, 0.5, 0), (0.05, 1.0, 1.9), wood, outline=0.005)
    door.parent = door_root
    
    box('win_hole', (-1, 3.1, 1.2), (1.0, 0.4, 1.0), mat('dark_win', (0.02, 0.02, 0.03)), outline=0)
    
    charpai_frame = box('c_frame', (-1, 0, 0.4), (2.0, 1.2, 0.08), wood, outline=0.005)
    for x in (-1.9, -0.1):
        for y in (-0.5, 0.5):
            cyl(f'c_leg_{x}_{y}', (x, y, 0.2), 0.04, 0.4, wood)
    box('c_weave', (-1, 0, 0.4), (1.8, 1.0, 0.06), mat('weave', (0.6, 0.5, 0.3)), outline=0)
    
    box('table', (-2.5, 1.5, 0.4), (0.6, 0.6, 0.8), wood, outline=0.005)
    
    if time == 'night':
        world((0.02, 0.02, 0.03), 0.1)
    elif time == 'moon':
        world((0.15, 0.2, 0.3), 0.4)
        light('AREA', (-1, 4, 2), 100, (0.5, 0.7, 1.0), 3.0, rot=(1.2, 0, 0))
    elif time == 'day':
        world((0.7, 0.8, 0.9), 1.0)
        light('SUN', (0, 0, 5), 2.0, (1.0, 0.9, 0.8), 0.1, rot=(1.0, 0.5, 0))
        
    return door_root

def courtyard():
    dirt = mat('dirt', (0.3, 0.25, 0.2), rough=0.9)
    wall = mat('out_wall', (0.6, 0.5, 0.45), rough=1.0)
    box('c_floor', (0, 0, -0.05), (10, 10, 0.1), dirt, outline=0)
    box('c_wall', (0, 5, 1.5), (10, 0.4, 3), wall, outline=0.01)
    box('c_wall_L', (-5, 0, 1.5), (0.4, 10, 3), wall, outline=0.01)
    
    world((0.1, 0.15, 0.25), 0.3)
    light('SUN', (0, 0, 5), 0.5, (0.5, 0.7, 1.0), 0.2, rot=(0.8, 0.2, 0))
    light('AREA', (0, 0, 4), 50, (0.4, 0.6, 0.9), 5.0)

def make_chakki(loc):
    stone = mat('stone', (0.4, 0.4, 0.4), rough=0.9)
    wood = mat('wood_h', (0.3, 0.2, 0.1))
    red_powder = mat('sindoor', (0.7, 0.1, 0.1), rough=1.0)
    
    x, y, z = loc
    base = cyl('chakki_base', (x, y, z + 0.1), 0.4, 0.2, stone, outline=0.005)
    
    top_root = bpy.data.objects.new('chakki_top_root', None)
    top_root.location = (x, y, z + 0.2)
    bpy.context.collection.objects.link(top_root)
    
    top = cyl('chakki_top', (0, 0, 0.05), 0.4, 0.1, stone, outline=0.005)
    top.parent = top_root
    
    handle = cyl('chakki_handle', (0.25, 0, 0.2), 0.03, 0.3, wood, outline=0.005)
    handle.parent = top_root
    
    hole = cyl('chakki_hole', (0, 0, 0.06), 0.08, 0.12, mat('dark_hole', (0.05, 0.05, 0.05)))
    hole.parent = top_root
    
    # Use a flat cylinder for the spill, avoiding the need for scale application
    spill = cyl('chakki_spill', (x, y, z + 0.02), 0.45, 0.02, red_powder)
    
    return top_root

def make_diya(loc):
    clay = mat('clay', (0.6, 0.3, 0.1), rough=0.9)
    flame_mat = emis('flame', (1.0, 0.6, 0.1), 5.0)
    
    root = bpy.data.objects.new('diya_root', None)
    root.location = loc
    bpy.context.collection.objects.link(root)
    
    base = sph('diya_base', (0, 0, 0), 0.06, clay)
    base.scale = (1, 1, 0.5)
    base.parent = root
    
    flame = sph('diya_flame', (0, 0.04, 0.04), 0.02, flame_mat)
    flame.scale = (0.5, 0.5, 1.5)
    flame.parent = root
    
    l = light('POINT', (0, 0.05, 0.1), 60, (1.0, 0.7, 0.3), 0.4)
    l.parent = root
    return root

def suresh():
    return person('suresh', look='man_middle', outfit='kurta_pyjama', outfit_color=(0.9, 0.85, 0.8), style='cartoon')

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()
    
    if shot == 1:
        courtyard()
        chakki_top = make_chakki((0, 1, 0))
        for f in range(1, n+1):
            key(chakki_top, 'rotation_euler', f, (0, 0, f * 0.2))
        cam, tgt = camera(40)
        key(cam, 'location', 1, (0, -1, 0.8))
        key(cam, 'location', n, (0, -0.5, 0.7))
        tgt.location = (0, 1, 0.2)
        return None
        
    if shot == 2:
        room('night')
        diya = make_diya((-2.5, 1.5, 0.8))
        p = suresh()
        p.place((-1, 0, 0.5), face=0)
        p.rig.rotation_euler = (math.radians(-90), 0, math.radians(90))
        p.idle(1, n, amount=0.1)
        cam, tgt = camera(35)
        key(cam, 'location', 1, (1.5, -1, 1.2))
        key(cam, 'location', n, (1.0, -0.8, 1.2))
        tgt.location = (-1, 0, 0.5)
        return None
        
    if shot == 3:
        room('night')
        make_diya((-2.5, 1.5, 0.8))
        p = suresh()
        p.place((-1, 0, 0.1), face=90)
        p.play('sit_think', 1, n)
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-1, -2, 1.0))
        key(cam, 'location', n, (-0.8, -1.8, 1.1))
        tgt.location = (-1, 0, 1.2)
        return None
        
    if shot == 4:
        room('night')
        make_diya((-2.5, 1.5, 0.8))
        p = suresh()
        p.place((-1, 0, 0.1), face=90)
        p.idle(1, n)
        p.look(1, n, (2.9, 0, 1.0))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-1.5, -1.5, 1.2))
        key(cam, 'location', n, (-1.2, -1.2, 1.2))
        tgt.location = (-1, 0, 1.2)
        return None
        
    if shot == 5:
        door = room('night')
        diya = make_diya((-1.5, 1.0, 1.0))
        p = suresh()
        p.place((-1.5, 1.0), face=-90)
        p.hold('R', diya)
        p.walk(1, n, (2.0, 0.5), swing='L')
        key(door, 'rotation_euler', int(n*0.5), (0, 0, 0))
        key(door, 'rotation_euler', int(n*0.8), (0, 0, math.radians(-80)))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (-1, -1.5, 1.2))
        key(cam, 'location', n, (1.0, -1.5, 1.2))
        key(tgt, 'location', 1, (-1.5, 1.0, 1.2))
        key(tgt, 'location', n, (2.0, 0.5, 1.2))
        return None
        
    if shot == 6:
        courtyard()
        chakki_top = make_chakki((0, 1, 0))
        for f in range(1, n+1):
            key(chakki_top, 'rotation_euler', f, (0, 0, f * 0.15))
        p = suresh()
        p.place((-2, -2), face=30)
        diya = make_diya((-2, -2, 1.0))
        p.hold('R', diya)
        p.walk(1, int(n*0.6), (-1, -0.5), swing='L')
        p.idle(int(n*0.6), n)
        cam, tgt = camera(30)
        key(cam, 'location', 1, (-3, -4, 1.2))
        key(cam, 'location', n, (-2, -2.5, 1.3))
        key(tgt, 'location', 1, (0, 1, 0.5))
        key(tgt, 'location', n, (0, 1, 0.5))
        return None
        
    if shot == 7:
        courtyard()
        chakki_top = make_chakki((0, 1, 0))
        for f in range(1, n+1):
            key(chakki_top, 'rotation_euler', f, (0, 0, f * 0.15))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0, -1.5, 0.8))
        key(cam, 'location', n, (0, -1.0, 0.7))
        tgt.location = (0, 1, 0.3)
        return None

    if shot == 8:
        courtyard()
        chakki_top = make_chakki((0, 1, 0))
        for f in range(1, n+1):
            key(chakki_top, 'rotation_euler', f, (0, 0, f * 0.2))
        cam, tgt = camera(45)
        key(cam, 'location', 1, (1.0, -2.0, 1.0))
        key(cam, 'location', n, (0.8, -1.5, 0.9))
        tgt.location = (0, 1, 0.2)
        return None
        
    if shot == 9:
        courtyard()
        chakki_top = make_chakki((0, 1, 0))
        for f in range(1, n+1):
            key(chakki_top, 'rotation_euler', f, (0, 0, f * 0.2))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (1.2, -0.5, 0.6))
        key(cam, 'location', n, (1.0, -0.2, 0.5))
        tgt.location = (0.2, 1.0, 0.05)
        return None
        
    if shot == 10:
        courtyard()
        p = suresh()
        p.place((0, -2), face=0)
        diya = make_diya((0, -2, 1.0))
        p.hold('R', diya)
        p.idle(1, n, clip='wait')
        p.look(1, int(n*0.5), (-3, 4, 1.0))
        cam, tgt = camera(40)
        key(cam, 'location', 1, (0.5, -3.5, 1.2))
        key(cam, 'location', n, (0.2, -3.0, 1.3))
        tgt.location = (0, -2, 1.5)
        return None
        
    if shot == 11:
        courtyard()
        eyes_mat = emis('eyes', (1.0, 0.8, 0.1), 0.0)
        sph('eye_L', (-3, 4, 1.5), 0.06, eyes_mat)
        sph('eye_R', (-2.7, 4, 1.5), 0.06, eyes_mat)
        
        # Access the generated Emission node instead of Principled BSDF
        e = eyes_mat.node_tree.nodes['Emission']
        st = e.inputs['Strength']
        st.default_value = 0.0
        st.keyframe_insert('default_value', frame=1)
        st.default_value = 15.0
        st.keyframe_insert('default_value', frame=int(n*0.4))
        
        cam, tgt = camera(50)
        key(cam, 'location', 1, (-1, -1, 1.2))
        key(cam, 'location', n, (-1.5, 0, 1.3))
        tgt.location = (-2.85, 4, 1.5)
        return None
        
    if shot == 12:
        courtyard()
        p = suresh()
        p.place((0, -2), face=-30)
        diya = make_diya((0, -2, 1.0))
        p.hold('R', diya)
        p.idle(1, n, clip='wait')
        p.look(1, n, (-3, 4, 1.5))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (1.5, -3, 1.2))
        key(cam, 'location', n, (1.0, -2.5, 1.2))
        tgt.location = (0, -2, 1.4)
        return None
        
    if shot == 13:
        door = room('night')
        diya = make_diya((2.0, 0.5, 1.0))
        p = suresh()
        p.place((3.5, 0.5), face=-90)
        p.hold('R', diya)
        p.walk(1, int(n*0.4), (1.5, 0.5), swing='L', style='walk')
        key(door, 'rotation_euler', 1, (0, 0, math.radians(-80)))
        key(door, 'rotation_euler', int(n*0.4), (0, 0, 0))
        p.turn(int(n*0.4), int(n*0.6), 90)
        p.reach('L', int(n*0.6), int(n*0.8), (2.8, 0.4, 1.1))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (0, -2, 1.2))
        key(cam, 'location', n, (0, -1.5, 1.1))
        key(tgt, 'location', 1, (2.9, 0.5, 1.2))
        key(tgt, 'location', n, (2.0, 0.5, 1.2))
        return None
        
    if shot == 14:
        room('day')
        p = suresh()
        p.place((0, 1), face=0)
        p.idle(1, n, clip='wait')
        p.look(1, n, (0, 3, 1.5))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (0, -2, 1.2))
        key(cam, 'location', n, (0, -1.5, 1.2))
        tgt.location = (0, 1, 1.5)
        return None
        
    if shot == 15:
        room('moon')
        chakki_top = make_chakki((-2, 2, 0))
        for f in range(1, n+1):
            key(chakki_top, 'rotation_euler', f, (0, 0, f * 0.2))
        p = suresh()
        p.place((-1, 0, 0.1), face=45)
        p.idle(1, n, clip='wait')
        p.look(1, n, (-2, 2, 0.5))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (1, -1, 1.2))
        key(cam, 'location', n, (0, 0, 1.0))
        key(tgt, 'location', 1, (-1, 0, 1.2))
        key(tgt, 'location', n, (-2, 2, 0.3))
        return None
        
    return None
