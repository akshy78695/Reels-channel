from toon import *
import math
import random

def build(shot, dur, fps):
    s = reset()
    n = round(dur * fps)
    
    if shot == 1:
        world((0.4, 0.6, 0.9), 0.8)
        cam, tgt = camera(30)
        head = sph('head', (0, 0, 1.5), 0.5, mat('skin', (0.9, 0.7, 0.5)))
        body = cyl('body', (0, 0, 0.5), 0.4, 1.0, mat('shirt', (0.2, 0.5, 0.8)))
        cheek1 = sph('c1', (0.3, -0.4, 1.3), 0.15, mat('skin', (0.9, 0.7, 0.5)))
        cheek2 = sph('c2', (-0.3, -0.4, 1.3), 0.15, mat('skin', (0.9, 0.7, 0.5)))
        
        clock = cyl('clock', (-1.5, -0.5, 2), 0.6, 0.1, mat('clock', (1,1,1)), rot=(math.pi/2, 0, 0))
        hand = box('hand', (-1.5, -0.55, 2), (0.05, 0.05, 0.4), mat('hand', (0,0,0)))
        
        light('SUN', (0, 0, 5), 3, (1, 0.9, 0.8), rot=(0.5, 0, 0.5))
        light('AREA', (0, -4, 2), 50, size=4)
        
        cam.location = (0, -4, 1.5)
        tgt.location = (0, 0, 1.5)
        
        key(cam, 'location', 1, (0, -4, 1.5))
        key(cam, 'location', n, (0, -3.2, 1.5))
        
        def on_frame(f):
            t = f / fps
            hand.rotation_euler = (0, -int(t) * 1.0, 0)
        return on_frame

    elif shot == 2:
        world((0.4, 0.6, 0.9), 0.8)
        cam, tgt = camera(35)
        head = sph('head', (0, 0, 1.5), 0.5, mat('skin', (0.9, 0.7, 0.5)))
        arm1 = cyl('a1', (0.6, -0.2, 1.2), 0.1, 0.6, mat('skin', (0.9, 0.7, 0.5)), rot=(0, -0.5, 0))
        arm2 = cyl('a2', (-0.6, -0.2, 1.2), 0.1, 0.6, mat('skin', (0.9, 0.7, 0.5)), rot=(0, 0.5, 0))
        
        w1 = torus('w1', (0.6, 0, 1.5), 0.2, 0.02, mat('wave', (1, 0, 0), emit=2.0), rot=(0, math.pi/2, 0))
        w2 = torus('w2', (-0.6, 0, 1.5), 0.2, 0.02, mat('wave', (1, 0, 0), emit=2.0), rot=(0, math.pi/2, 0))
        
        light('SUN', (0, -2, 5), 2, (1, 1, 1))
        cam.location = (0, -3.5, 1.5)
        tgt.location = (0, 0, 1.5)
        
        key(cam, 'location', 1, (0, -3.5, 1.5))
        key(cam, 'location', n, (0, -2.5, 1.5))
        
        def on_frame(f):
            t = f / fps
            s_val = 0.5 + (t % 1.0) * 1.5
            w1.scale = (s_val, s_val, s_val)
            w2.scale = (s_val, s_val, s_val)
        return on_frame

    elif shot == 3:
        bg = world((0.4, 0.7, 1.0), 1.0)
        cam, tgt = camera(30)
        sun_obj = sph('sun', (0, 5, 5), 1.0, mat('sunmat', (1, 0.9, 0.2), emit=2.0))
        sph('c1', (-2, 4, 3), 0.8, mat('cloud', (1,1,1)))
        sph('c2', (-1, 4.2, 3), 0.6, mat('cloud', (1,1,1)))
        sph('c3', (2, 5, 4), 1.2, mat('cloud', (1,1,1)))
        
        light('SUN', (0, -2, 5), 2, (1, 1, 1))
        cam.location = (0, -5, 2)
        tgt.location = (0, 5, 4)
        
        def on_frame(f):
            t = f / n
            r = max(0.01, 0.4 - 0.4 * t)
            g = max(0.01, 0.7 - 0.7 * t)
            b = max(0.01, 1.0 - 1.0 * t)
            bg.inputs['Color'].default_value = (r, g, b, 1)
        return on_frame

    elif shot == 4:
        world((0.15, 0.15, 0.2), 0.8)
        cam, tgt = camera(35)
        
        box('ground', (0, 0, 0), (10, 10, 0.2), mat('g', (0.2, 0.2, 0.2)))
        
        b1 = box('b1', (-2, 2, 2), (1, 1, 4), mat('conc', (0.6, 0.6, 0.6)))
        b2 = box('b2', (0, 3, 3), (1.5, 1.5, 6), mat('conc', (0.6, 0.6, 0.6)))
        b3 = box('b3', (2, 2, 2.5), (1.2, 1.2, 5), mat('conc', (0.6, 0.6, 0.6)))
        
        light('SUN', (-2, -5, 5), 3, (1, 0.9, 0.8))
        light('AREA', (0, -5, 5), 1500, (1, 0.9, 0.8), 5)
        
        cam.location = (0, -8, 1)
        tgt.location = (0, 0, 3)
        
        key(cam, 'location', 1, (0, -8, 1))
        key(cam, 'location', n, (0, -6, 2))
        
        def on_frame(f):
            t = f / n
            ct = max(0.0, (t - 0.2) / 0.8)
            h = 1.0 - ct * 0.95
            b1.scale = (1, 1, h)
            b1.location.z = 2 * h
            b2.scale = (1, 1, h)
            b2.location.z = 3 * h
            b3.scale = (1, 1, h)
            b3.location.z = 2.5 * h
        return on_frame

    elif shot == 5:
        world((0.2, 0.2, 0.2), 0.6)
        cam, tgt = camera(35)
        head = sph('head', (0, 0, 1.5), 0.5, mat('skin', (0.9, 0.7, 0.5)))
        body = cyl('body', (0, 0, 0.5), 0.4, 1.0, mat('shirt', (0.2, 0.5, 0.8)))
        sph('e1', (0.2, -0.45, 1.6), 0.1, mat('eye', (1,1,1)))
        sph('e2', (-0.2, -0.45, 1.6), 0.1, mat('eye', (1,1,1)))
        sph('p1', (0.2, -0.52, 1.6), 0.04, mat('pupil', (0,0,0)))
        sph('p2', (-0.2, -0.52, 1.6), 0.04, mat('pupil', (0,0,0)))
        
        arm = cyl('arm', (0.6, -0.5, 1.0), 0.08, 0.8, mat('skin', (0.9, 0.7, 0.5)), rot=(math.pi/2, 0, -0.3))
        
        light('SUN', (2, -2, 5), 2.0, (1, 0.9, 0.8))
        light('POINT', (2, -2, 2), 200, (1, 0.8, 0.6))
        light('POINT', (-2, -2, 2), 150, (0.6, 0.8, 1))
        
        cam.location = (0, -3.5, 1.5)
        tgt.location = (0, 0, 1.5)
        
        key(cam, 'location', 1, (0, -3.5, 1.5))
        key(cam, 'location', n, (0, -2.8, 1.5))
        return None

    elif shot == 6:
        world((0.2, 0.15, 0.1), 0.8)
        cam, tgt = camera(40)
        
        blocks = []
        gm = mat('ground', (0.3, 0.2, 0.1))
        random.seed(42)
        for x in range(-3, 4):
            for y in range(-3, 4):
                b = box(f'g_{x}_{y}', (x, y, 0), (0.95, 0.95, 0.5), gm)
                blocks.append((b, x, y, random.random()))
                
        head = sph('head', (0, 0, 1.5), 0.4, mat('skin', (0.9, 0.7, 0.5)))
        body = cyl('body', (0, 0, 0.5), 0.3, 1.0, mat('shirt', (0.8, 0.2, 0.2)))
        
        light('SUN', (-2, -5, 5), 3, (1, 0.7, 0.4))
        light('AREA', (0, -5, 5), 2000, (1, 0.7, 0.4), 8)
        
        cam.location = (0, -6, 3)
        tgt.location = (0, 0, 0)
        
        key(cam, 'location', 1, (0, -6, 3))
        key(cam, 'location', n, (0, -4, 6))
        
        def on_frame(f):
            t = f / n
            for b, x, y, rand_val in blocks:
                start_t = rand_val * 0.3
                if t > start_t:
                    dt = t - start_t
                    fall = 15 * dt * dt
                    b.location.z = -fall
                    b.rotation_euler = (dt*x, dt*y, dt)
                    if x == 0 and y == 0:
                        head.location.z = 1.5 - fall
                        body.location.z = 0.5 - fall
        return on_frame
