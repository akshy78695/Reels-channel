from toon import *
import math, random

def make_skull(name, loc, size, m, rot=(0,0,0)):
    # Create the skull head at origin to inherit transforms cleanly
    head = sph(name, (0,0,0), size, m, outline=size*0.05)
    
    black = mat('black', (0.01, 0.01, 0.01), rough=0.9)
    # Eyes set slightly into the face (-0.8 relative to radius)
    eye1 = sph(name+'_e1', (-size*0.35, -size*0.8, size*0.1), size*0.25, black, outline=0)
    eye2 = sph(name+'_e2', (size*0.35, -size*0.8, size*0.1), size*0.25, black, outline=0)
    
    # Jaw placed slightly below and recessed
    jaw = box(name+'_j', (0, -size*0.6, -size*0.5), (size*0.45, size*0.4, size*0.4), m, outline=size*0.05)
    
    eye1.parent = head
    eye2.parent = head
    jaw.parent = head
    
    head.location = loc
    head.rotation_euler = rot
    return head

def build(shot, dur, fps):
    n = round(dur * fps)
    s = reset()
    
    bone = mat('bone', (0.8, 0.75, 0.65), rough=0.9)
    snow = mat('snow', (0.85, 0.9, 0.95), rough=0.8)
    
    if shot == 1:
        world((0.5, 0.6, 0.7), 0.8)
        cam, tgt = camera(35)
        light('SUN', (0, 0, 10), 2.0, (1, 0.9, 0.8), 0.1, (-0.5, -0.5, 0))
        
        box('ground', (0,0,-1), (10,10,1), snow, outline=0)
        make_skull('sk1', (0, 0, 0), 0.5, bone, rot=(-0.3, 0.2, 0.5))
        
        # Snow mound partially covering the skull
        box('snow_cov', (0.3, -0.5, -0.2), (1, 1, 0.5), snow, outline=0.02)
        
        cam.location = (2, -4, 2)
        tgt.location = (0, 0, 0)
        key(cam, 'location', 1, (2, -5, 1.5))
        key(cam, 'location', n, (1, -3.5, 1.0))
        return None

    if shot == 2:
        world((0.2, 0.25, 0.3), 0.5)
        cam, tgt = camera(28)
        light('AREA', (5, -5, 5), 500, (0.8, 0.9, 1), 5.0, (0.7, 0, 0.7))
        light('AREA', (-5, 0, 3), 200, (0.6, 0.7, 0.8), 5.0, (0.5, 0, -1))
        
        plane('water', (0,0,0), (20,20), mat('water', (0.05, 0.1, 0.15), rough=0.2, metal=0.8))
        box('bank', (0, -4, 0.1), (12, 4, 0.2), snow, outline=0)
        
        make_skull('sk1', (-2, -3, 0.5), 0.4, bone, rot=(-0.2, 0.1, -0.4))
        make_skull('sk2', (1.5, -4, 0.4), 0.35, bone, rot=(0.4, 0, 0.2))
        make_skull('sk3', (0, -2.5, 0.3), 0.4, bone, rot=(0.1, 0.5, 0.8))
        
        hails = []
        hail_mat = mat('hail', (1,1,1), rough=0.2)
        for i in range(40):
            hx, hy, hz = random.uniform(-6,6), random.uniform(-6,2), random.uniform(0, 10)
            h = sph(f'hail_{i}', (hx, hy, hz), 0.06, hail_mat, outline=0)
            hails.append(h)
            
        cam.location = (0, -8, 3)
        tgt.location = (0, -3, 0)
        key(cam, 'location', 1, (0, -9, 4))
        key(cam, 'location', n, (0, -7, 2.5))
        
        def on_frame(f):
            t = f/fps
            for i, h in enumerate(hails):
                h.location.z = 10 - ((t*6 + i) % 10)
        return on_frame

    if shot == 3:
        world((0.05, 0.05, 0.08), 0.4)
        cam, tgt = camera(40)
        light('POINT', (2, -2, 2), 50, (0.7, 0.8, 1), 1.0)
        
        box('table', (0,0,-0.5), (5,5,1), mat('table', (0.15,0.15,0.15)), outline=0)
        skull = make_skull('lab_sk', (0,0,0.5), 0.6, bone)
        
        scan_mat = emis('scan_mat', (0, 1, 0.5), 5)
        scanner = torus('scan', (0,0,0.5), 1.0, 0.03, scan_mat)
        
        cam.location = (0, -4, 2)
        tgt.location = (0, 0, 0.5)
        key(cam, 'location', 1, (3, -3, 2))
        key(cam, 'location', n, (2, -3.5, 1.5))
        
        def on_frame(f):
            t = f/fps
            scanner.location.z = 0.5 + math.sin(t*3)*0.6
        return on_frame

    if shot == 4:
        world((0.1, 0.1, 0.1), 0.5)
        cam, tgt = camera(35)
        light('AREA', (0, -4, 3), 100, (1, 0.9, 0.8), 2.0, (0.5, 0, 0))
        
        bone_old = mat('bone_old', (0.5, 0.45, 0.35), rough=0.9)
        bone_new = mat('bone_new', (0.85, 0.8, 0.75), rough=0.8)
        
        make_skull('sk_old', (-1.2, 0, 0), 0.5, bone_old, rot=(0, 0.2, 0.3))
        make_skull('sk_new', (1.2, 0, 0), 0.5, bone_new, rot=(0, -0.1, -0.2))
        
        cam.location = (0, -5, 0.5)
        tgt.location = (0, 0, 0)
        key(cam, 'location', 1, (0, -6, 0.5))
        key(cam, 'location', n, (0, -4, 0.5))
        return None

    if shot == 5:
        world((0.05, 0.08, 0.15), 0.6)
        cam, tgt = camera(35)
        light('POINT', (0, -3, 2), 150, (0.5, 0.6, 1), 0.5)
        light('AREA', (2, -2, 3), 200, (0.8, 0.9, 1.0), 3.0, (0.5, 0, 0))
        
        skull = make_skull('dna_sk', (0, 0, -1), 0.4, bone)
        
        dna_spheres = []
        dna_mat = emis('dna_glow', (0, 0.8, 1), 3)
        for i in range(24):
            z = i * 0.15
            s1 = sph(f'dna1_{i}', (0, 0, z), 0.06, dna_mat, outline=0)
            s2 = sph(f'dna2_{i}', (0, 0, z), 0.06, dna_mat, outline=0)
            dna_spheres.append((s1, s2, i))
            
        cam.location = (0, -6, 1.5)
        tgt.location = (0, 0, 1)
        key(cam, 'location', 1, (2, -5, 1))
        key(cam, 'location', n, (-1, -5, 1.5))
        
        def on_frame(f):
            t = f/fps
            for s1, s2, i in dna_spheres:
                angle = i * 0.6 - t * 3
                s1.location.x = math.cos(angle)*0.5
                s1.location.y = math.sin(angle)*0.5
                s2.location.x = -math.cos(angle)*0.5
                s2.location.y = -math.sin(angle)*0.5
        return on_frame

    if shot == 6:
        world((0.05, 0.1, 0.15), 0.7)
        cam, tgt = camera(30)
        light('SUN', (-5, -5, 5), 1.5, (0.6, 0.8, 1.0), 0.1)
        light('AREA', (0, -5, 5), 400, (0.7, 0.8, 1.0), 10.0, (0.5, 0, 0))
        
        plane('water', (0,0,0), (30,30), mat('water', (0.05, 0.1, 0.15), rough=0.1, metal=0.9))
        cone('m1', (-8, 10, -2), 6, 0, 15, mat('mnt', (0.1,0.1,0.15)), outline=0)
        cone('m2', (6, 12, -1), 7, 0, 18, mat('mnt2', (0.1,0.1,0.15)), outline=0)
        
        sk_mat = emis('sk_glow', (0.5, 0.8, 1.0), 2.0)
        for i in range(5):
            make_skull(f'gsk_{i}', (random.uniform(-3,3), random.uniform(-2,2), 0.2), 0.3, sk_mat, rot=(random.uniform(-1,1), random.uniform(-1,1), random.uniform(-2,2)))
            
        cam.location = (0, -8, 1)
        tgt.location = (0, 0, 0.5)
        key(cam, 'location', 1, (0, -6, 0.5))
        key(cam, 'location', n, (0, -12, 3))
        return None

    return None
