from toon import *
import math
import random

def build(shot, dur, fps):
    n = round(dur * fps)
    s = reset()
    world((0.05, 0.05, 0.08), 0.6)
    cam, tgt = camera(30)

    # Materials
    wall_mat = mat('wall', (0.7, 0.6, 0.5))
    door_mat = mat('door', (0.3, 0.3, 0.35), metal=0.8)
    pnl_mat = mat('pnl', (0.1, 0.1, 0.1))
    btn_mat = mat('btn', (0.8, 0.8, 0.8))
    btn_lit = emis('lit', (1.0, 0.9, 0.2), 3.0)
    skin = mat('skin', (0.8, 0.5, 0.4))
    shirt = mat('shirt', (0.2, 0.6, 0.8))
    pant = mat('pant', (0.1, 0.1, 0.1))
    step_mat = mat('step', (0.4, 0.4, 0.4))
    umb_mat = mat('umb', (0.9, 0.1, 0.1))
    
    def make_char(loc, rot=(0,0,0)):
        h = sph('head', (loc[0], loc[1], loc[2]+0.9), 0.25, skin, rot=rot)
        b = cyl('body', (loc[0], loc[1], loc[2]+0.4), 0.2, 0.6, shirt, rot=rot)
        l = cyl('leg', (loc[0], loc[1], loc[2]+0.1), 0.18, 0.3, pant, rot=rot)
        return h, b, l

    def make_panel(loc):
        p = box('panel', loc, (0.3, 0.05, 1.2), pnl_mat)
        btns = []
        for i in range(10):
            bz = loc[2] - 0.45 + i * 0.1
            b = cyl(f'btn_{i}', (loc[0], loc[1]-0.03, bz), 0.025, 0.02, btn_mat, rot=(math.pi/2, 0, 0))
            btns.append(b)
        return p, btns

    light('AREA', (2, -4, 4), 200, (1, 0.9, 0.8), 4.0, rot=(0.5, 0, 0.5))
    light('POINT', (-2, -1, 2), 50, (0.6, 0.8, 1.0))

    if shot == 1:
        # Exterior building / elevator doors
        box('wall', (0, 0.1, 1.5), (4, 0.2, 3), wall_mat)
        box('door_l', (-0.5, 0, 1), (1, 0.1, 2), door_mat)
        box('door_r', (0.5, 0, 1), (1, 0.1, 2), door_mat)
        box('sign', (0, 0, 2.3), (0.6, 0.1, 0.3), pnl_mat)
        light('POINT', (0, -1, 2.5), 20, (1, 0.8, 0.5))
        
        cam.location = (0, -4, 2.5)
        tgt.location = (0, 0, 1.5)
        key(cam, 'location', 1, (0, -4, 2.5))
        key(cam, 'location', n, (0, -3.5, 1.5))
        return None

    elif shot == 2:
        # Inside elevator, character standing
        box('back_wall', (0, 1.5, 1.5), (3, 0.2, 3), wall_mat)
        box('floor', (0, 0, -0.1), (3, 3, 0.2), step_mat)
        make_char((0, 0, 0))
        light('POINT', (0, 0, 2.8), 80, (1, 1, 0.9))
        
        cam.location = (0, -3, 1.0)
        tgt.location = (0, 0, 0.8)
        # Subtle camera drift
        key(cam, 'location', 1, (0, -3, 1.0))
        key(cam, 'location', n, (0.2, -2.8, 1.0))
        return None

    elif shot == 3:
        # Close up of panel, hand presses 7
        p, btns = make_panel((0, 0, 1.5))
        box('wall', (0, 0.1, 1.5), (2, 0.1, 3), wall_mat)
        hand = cyl('hand', (0.5, -0.4, 1.0), 0.04, 0.5, skin, rot=(math.pi/2.5, 0, -0.4))
        
        cam.location = (0, -1.2, 1.5)
        tgt.location = (0, 0, 1.5)
        
        b7_z = 1.5 - 0.45 + 6 * 0.1
        key(hand, 'location', 1, (0.5, -0.4, 1.0))
        key(hand, 'location', int(n*0.4), (0, -0.05, b7_z))
        key(hand, 'location', n, (-0.2, -0.3, b7_z - 0.1))
        
        def on_frame(f):
            if f > n * 0.4:
                btns[6].data.materials[0] = btn_lit
        return on_frame

    elif shot == 4:
        # Stairs climbing
        for i in range(8):
            box(f'step_{i}', (0, i*0.3, i*0.2), (2, 0.3, 0.2), step_mat)
        box('wall', (-1, 1.5, 1.5), (0.2, 4, 4), wall_mat)
        
        h, b, l = make_char((0, 0, 0))
        cam.location = (3, -1, 1.0)
        tgt.location = (0, 1.0, 0.8)
        
        def on_frame(f):
            t = f / fps
            y_pos = t * 0.8
            z_pos = (y_pos / 0.3) * 0.2 + abs(math.sin(t * 8)) * 0.15
            for part in (h, b, l):
                part.location.y = y_pos
                if part.name == 'head':
                    part.location.z = z_pos + 0.9
                elif part.name == 'body':
                    part.location.z = z_pos + 0.4
                else:
                    part.location.z = z_pos + 0.1
        return on_frame

    elif shot == 5:
        # Doors opening smoothly (not broken)
        box('wall', (0, 0.1, 1.5), (4, 0.2, 3), wall_mat)
        d1 = box('door_l', (-0.5, 0, 1), (1, 0.1, 2), door_mat)
        d2 = box('door_r', (0.5, 0, 1), (1, 0.1, 2), door_mat)
        light('POINT', (0, 1, 1.5), 150, (1, 0.9, 0.7))
        
        cam.location = (0, -3, 1.2)
        tgt.location = (0, 0, 1.2)
        
        key(d1, 'location', 1, (-0.5, 0, 1))
        key(d2, 'location', 1, (0.5, 0, 1))
        key(d1, 'location', int(n*0.6), (-1.4, 0, 1))
        key(d2, 'location', int(n*0.6), (1.4, 0, 1))
        return None

    elif shot == 6:
        # Rainy day, holding umbrella
        world((0.01, 0.02, 0.05), 0.2)
        light('POINT', (-2, -2, 3), 100, (0.4, 0.6, 1.0))
        box('floor', (0, 0, -0.1), (4, 4, 0.2), step_mat)
        
        make_char((0, 0, 0))
        cone('umb_top', (0, 0, 1.5), 0.8, 0, 0.4, umb_mat)
        cyl('umb_stick', (0, 0, 1.1), 0.02, 0.8, pnl_mat)
        
        cam.location = (0, -3.5, 1.2)
        tgt.location = (0, 0, 1.0)
        
        drops = []
        for i in range(40):
            d = cyl(f'd_{i}', (random.uniform(-2,2), random.uniform(-2,2), random.uniform(0, 4)), 0.01, 0.1, emis('water', (0.6, 0.8, 1.0), 1.0))
            drops.append(d)
            
        def on_frame(f):
            for d in drops:
                d.location.z -= 0.3
                d.rotation_euler = (0.2, 0, 0)
                if d.location.z < 0:
                    d.location.z += 4
        return on_frame

    elif shot == 7:
        # Looking up at panel
        p, btns = make_panel((0, 0, 1.5))
        box('wall', (0, 0.1, 1.5), (2, 0.1, 3), wall_mat)
        
        cam.location = (0, -0.8, 0.5)
        tgt.location = (0, 0, 2.0)
        
        key(cam, 'location', 1, (0, -0.8, 0.5))
        key(cam, 'location', n, (0, -0.6, 0.7))
        return None

    elif shot == 8:
        # Follow Ask - Character looks at camera
        box('bg', (0, 1, 1.5), (4, 0.1, 3), wall_mat)
        h, b, l = make_char((0, 0, 0))
        
        qm_top = torus('qm_t', (0.7, 0, 1.4), 0.15, 0.04, btn_lit, rot=(math.pi/2, 0, 0))
        qm_dot = sph('qm_d', (0.7, 0, 1.05), 0.06, btn_lit)
        
        cam.location = (0, -2.5, 1.0)
        tgt.location = (0, 0, 1.0)
        
        def on_frame(f):
            t = f / fps
            h.rotation_euler = (0, 0, math.sin(t * 3) * 0.3)
            qm_top.location.z = 1.4 + math.sin(t * 5) * 0.05
            qm_dot.location.z = 1.05 + math.sin(t * 5) * 0.05
        return on_frame

    elif shot == 9:
        # Side view, arm reaching barely to 7
        p, btns = make_panel((1, 0, 1.5))
        box('wall', (1.1, 0, 1.5), (0.1, 3, 3), wall_mat)
        h, b, l = make_char((0, 0, 0))
        
        # Arm reaching up
        arm = cyl('arm', (0.3, 0, 1.15), 0.04, 0.6, shirt, rot=(0, math.pi/2.5, 0))
        
        cam.location = (0.5, -3, 1.2)
        tgt.location = (0.5, 0, 1.2)
        
        def on_frame(f):
            if f > n * 0.5:
                btns[6].data.materials[0] = btn_lit
        return on_frame

    elif shot == 10:
        # Umbrella presses 10
        p, btns = make_panel((1, 0, 1.5))
        box('wall', (1.1, 0, 1.5), (0.1, 3, 3), wall_mat)
        h, b, l = make_char((0, 0, 0))
        
        # Arm holding umbrella
        arm = cyl('arm', (0.2, 0, 0.9), 0.04, 0.4, shirt, rot=(0, math.pi/3, 0))
        cone('umb_top', (0.8, 0, 1.8), 0.6, 0, 0.3, umb_mat, rot=(0, math.pi/4, 0))
        umb_stick = cyl('umb_stick', (0.6, 0, 1.5), 0.02, 0.8, pnl_mat, rot=(0, math.pi/4, 0))
        
        cam.location = (0.5, -3, 1.5)
        tgt.location = (0.5, 0, 1.5)
        
        key(umb_stick, 'location', 1, (0.4, 0, 1.3))
        key(umb_stick, 'location', int(n*0.4), (0.6, 0, 1.5))
        
        def on_frame(f):
            t = f / fps
            # Umbrella hits button 10 (index 9)
            if f > n * 0.4:
                btns[9].data.materials[0] = btn_lit
        return on_frame

    return None
