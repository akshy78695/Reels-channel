"""Papa ka WiFi password: a family mini-drama with real 3D people.

Rohan (24, tee and jeans) finds the WiFi off at 11 PM every night. Papa (40s, kurta pyjama, moustache) changes
the password and sticks a note on the router with a question about the family. The 7th night Papa only wants
help with a video call.

Scene logic checked: the router stays on the same wall shelf in every night shot; notes are stuck on the router
and Rohan takes the first one off before reading it; Papa's room door opens before he walks through; Rohan hides
behind the sofa (only his head and shoulders show above its back); the kitchen scene is morning light; the
phone is always in a hand while someone looks at it.
"""
import math
import bpy
from mathutils import Vector, Matrix, Quaternion
from toon import *
from people import *

ROUTER = Vector((1.55, 2.28, 1.25))       # router on the wall shelf of the living room
DOOR = Vector((2.95, 0.9, 0.0))            # Papa's room door (right wall)
SOFA = Vector((-0.6, 0.15, 0.0))           # sofa, facing -Y


# ------------------------------------------------------------------ props

def text(name, s, loc, size, m, rot=(math.radians(90), 0, 0), align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = 0.0005
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; cu.materials.append(m)
    return o


def note(name, lines, loc, w=0.16, h=0.12, size=0.016, rot=(math.radians(90), 0, 0)):
    """A small paper note with handwritten-looking lines, facing -Y."""
    paper = mat(name + '_paper', (0.97, 0.93, 0.72), rough=0.9)
    o = box(name, loc, (w, 0.002, h), paper, bevel=0, outline=0.0015, rot=(0, 0, rot[2]))
    ink = mat(name + '_ink', (0.05, 0.1, 0.35), rough=0.6)
    for i, ln in enumerate(lines):
        z = loc[2] + h / 2 - (i + 1) * h / (len(lines) + 1)
        t = text(f'{name}_t{i}', ln, (loc[0], loc[1] - 0.0025, z), size, ink, rot=(math.radians(90), 0, rot[2]))
        t.parent = o; t.matrix_parent_inverse = o.matrix_world.inverted()
    return o


def router(night=True):
    body = mat('router', (0.92, 0.92, 0.9), rough=0.35)
    box('router_body', tuple(ROUTER), (0.28, 0.16, 0.05), body, bevel=0.01, outline=0.003)
    for i, x in enumerate((-0.11, 0.11)):
        cyl(f'antenna{i}', (ROUTER.x + x, ROUTER.y + 0.06, ROUTER.z + 0.12), 0.008, 0.2, body, outline=0.002)
    leds = []
    for i in range(4):
        leds.append(cyl(f'led{i}', (ROUTER.x - 0.08 + i * 0.05, ROUTER.y - 0.081, ROUTER.z), 0.006, 0.004,
                        emis(f'led_m{i}', (0.2, 0.6, 1.0), 6), rot=(math.radians(90), 0, 0), outline=0))
    return leds


def blink(leds, n, seed=0):
    """Router lights flicker like data is moving."""
    for i, l in enumerate(leds):
        m = l.data.materials[0]
        nd = next(x for x in m.node_tree.nodes if x.type == 'EMISSION')
        for f in range(1, n + 1, 4):
            on = 7 if ((f // 4 + i * 3 + seed) % 5) else 1
            nd.inputs['Strength'].default_value = on
            nd.inputs['Strength'].keyframe_insert('default_value', frame=f)


def phone(name='phone', lit=True, screen=(0.55, 0.75, 1.0), label=None):
    """Phone with its own origin at the middle of its back; screen faces local -Y."""
    body = mat(name + '_b', (0.05, 0.05, 0.06), rough=0.3)
    o = box(name, (0, 0, 0), (0.072, 0.009, 0.15), body, bevel=0.004, outline=0.0015)
    sc = box(name + '_screen', (0, -0.0051, 0), (0.064, 0.001, 0.138),
             emis(name + '_glow', screen, 2.5 if lit else 0.05), bevel=0, outline=0)
    sc.parent = o
    if label:
        t = text(name + '_label', label, (0, -0.0065, 0.01), 0.009, emis(name + '_txt', (1.0, 0.25, 0.2), 4))
        t.parent = o
    return o


def in_hand(p, side, obj, n, offset=(0.0, 0.0, 0.05), tilt=(0, 0, 0), face_head=True, up=0.03, f0=1):
    """Key obj (a phone or a note) to the person's hand on every frame from f0. Its front (local -Y) turns
    toward the person's eyes, so they look at it and a camera over their shoulder sees it."""
    sc = bpy.context.scene
    bone = B + ('LeftHand' if side == 'L' else 'RightHand')
    obj.rotation_mode = 'QUATERNION'
    for f in range(f0, n + 1):
        sc.frame_set(f)
        pb = p.rig.pose.bones[bone]
        mw = p.rig.matrix_world
        palm = mw @ (pb.head + (pb.tail - pb.head) * 1.4) + Vector((0, 0, up))
        head = mw @ p.rig.pose.bones[B + 'Head'].head + Vector((0, 0, 0.08))
        if face_head:
            q = (head - palm).to_track_quat('-Y', 'Z')
        else:
            q = (mw @ pb.matrix @ Matrix.Translation(offset) @ Euler_m(tilt)).to_quaternion()
        obj.location = palm; obj.rotation_quaternion = q
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_quaternion', frame=f)
    sc.frame_set(1)


def Euler_m(t):
    from mathutils import Euler
    return Euler(t).to_matrix().to_4x4()


def phone_pose(p, f, both=True, z=1.18, y=-0.3):
    """Hold a phone in front of the chest and look at it. z: height of the phone above the floor (about 1.18 m
    standing, 0.8 m sitting)."""
    p.hand_at('R', f, (-0.09, y, z))
    if both:
        p.hand_at('L', f, (0.06, y + 0.02, z - 0.03))


def sofa(loc=SOFA, color=(0.42, 0.22, 0.16)):
    m = mat('sofa', color, rough=0.85)
    cush = mat('cushion', (0.85, 0.65, 0.35), rough=0.9)
    x, y = loc.x, loc.y
    box('sofa_seat', (x, y, 0.22), (1.9, 0.85, 0.42), m, bevel=0.05, outline=0.006)
    box('sofa_back', (x, y + 0.38, 0.62), (1.9, 0.2, 0.62), m, bevel=0.05, outline=0.006)
    for s in (-1, 1):
        box(f'sofa_arm{s}', (x + s * 0.92, y, 0.5), (0.18, 0.85, 0.42), m, bevel=0.04, outline=0.006)
    for i, cx in enumerate((-0.55, 0.0, 0.55)):
        box(f'cushion{i}', (x + cx, y + 0.22, 0.65), (0.42, 0.14, 0.36), cush, bevel=0.05, outline=0.004,
            rot=(math.radians(-12), 0, 0))


def living_room(night=True):
    """A Mumbai flat's living room: tiled floor, two-tone walls, wall shelf with the router, wall clock,
    framed family photo, sofa, rug, side table with a lamp, plant, curtains on a window, Papa's room door."""
    floor = stripes('tile', (0.8, 0.76, 0.7), (0.72, 0.68, 0.62), scale=2.5, axis='X', rough=0.35, metal=0.0)
    box('floor', (0, 0, -0.05), (7, 7, 0.1), floor, outline=0, bevel=0)
    wall = mat('wall', (0.86, 0.8, 0.68), rough=0.85)
    dado = mat('dado', (0.55, 0.38, 0.26), rough=0.7)
    box('wall_back', (0, 2.5, 1.5), (7, 0.1, 3), wall, outline=0)
    box('dado_back', (0, 2.44, 0.45), (7, 0.02, 0.9), dado, outline=0)
    box('wall_right_a', (3.0, 2.0, 1.5), (0.1, 1.0, 3), wall, outline=0)
    box('wall_right_b', (3.0, -1.6, 1.5), (0.1, 4.2, 3), wall, outline=0)
    box('wall_right_top', (3.0, 0.9, 2.55), (0.1, 1.2, 0.9), wall, outline=0)
    box('wall_left', (-3.0, 0, 1.5), (0.1, 7, 3), wall, outline=0)
    box('ceiling', (0, 0, 3.0), (7, 7, 0.1), mat('ceil', (0.92, 0.9, 0.86)), outline=0)
    # Papa's door (opens inward into his room, hinge at the back edge)
    wood = mat('door_wood', (0.45, 0.28, 0.15), rough=0.6)
    box('door_frame_t', (2.95, 0.9, 2.12), (0.12, 1.1, 0.08), wood, outline=0.004)
    hinge = bpy.data.objects.new('door_hinge', None); bpy.context.collection.objects.link(hinge)
    hinge.location = (3.0, 1.38, 0)
    d = box('door', (3.0, 0.92, 1.03), (0.05, 0.92, 2.06), wood, bevel=0.01, outline=0.004)
    d.parent = hinge; d.location = (0, -0.46, 1.03)
    sph('door_knob', (2.96, 0.55, 1.0), 0.03, mat('brass', (0.8, 0.6, 0.25), rough=0.3, metal=1.0), outline=0.002)
    # wall shelf with the router, a few books and a small plant
    shelf = mat('shelf', (0.5, 0.32, 0.18), rough=0.6)
    box('shelf', (1.5, 2.33, 1.2), (1.1, 0.24, 0.04), shelf, outline=0.004)
    for i, (c, h) in enumerate((((0.6, 0.15, 0.12), 0.22), ((0.15, 0.3, 0.5), 0.2), ((0.85, 0.7, 0.25), 0.18))):
        box(f'book{i}', (1.08 + i * 0.05, 2.33, 1.22 + h / 2), (0.04, 0.17, h), mat(f'book{i}', c), outline=0.002)
    cyl('shelf_pot', (1.95, 2.33, 1.28), 0.05, 0.1, mat('pot', (0.6, 0.3, 0.15)), outline=0.003)
    leaf = mat('leaf', (0.15, 0.42, 0.15), rough=0.6)
    for i in range(6):
        a = i * 1.05
        sph(f'sleaf{i}', (1.95 + 0.05 * math.cos(a), 2.33 + 0.05 * math.sin(a), 1.38), 0.05, leaf,
            scale=(0.5, 1.3, 0.3), rot=(0.5, 0.3, a), outline=0.002)
    leds = router(night)
    # wall clock showing 11:00
    cyl('clock', (-0.4, 2.44, 2.15), 0.2, 0.04, mat('clock_face', (0.95, 0.95, 0.92)), rot=(math.radians(90), 0, 0), outline=0.006)
    hand_m = mat('clock_hand', (0.05, 0.05, 0.05))
    box('hour_hand', (-0.4 - 0.05, 2.41, 2.15 + 0.06), (0.018, 0.01, 0.14), hand_m, rot=(0, math.radians(-30), 0), outline=0)
    box('min_hand', (-0.4, 2.41, 2.15 + 0.08), (0.012, 0.01, 0.17), hand_m, outline=0)
    # family photo frame
    box('photo_frame', (-1.7, 2.44, 1.75), (0.6, 0.03, 0.45), mat('frame_gold', (0.55, 0.42, 0.2), rough=0.4, metal=0.6), outline=0.004)
    box('photo', (-1.7, 2.42, 1.75), (0.52, 0.01, 0.37), mat('photo', (0.55, 0.45, 0.4), rough=0.5), outline=0)
    # rug, side table, lamp
    box('rug', (-0.6, -0.9, 0.005), (2.4, 1.6, 0.01), stripes('rug', (0.6, 0.18, 0.12), (0.78, 0.55, 0.2), scale=6, axis='X', rough=0.95, metal=0), outline=0)
    box('side_table', (-2.1, 0.3, 0.3), (0.5, 0.5, 0.6), mat('table', (0.45, 0.3, 0.18)), bevel=0.01, outline=0.004)
    cyl('lamp_base', (-2.1, 0.3, 0.72), 0.06, 0.24, mat('lamp_base', (0.75, 0.65, 0.5)), outline=0.003)
    cone('lamp_shade', (-2.1, 0.3, 0.95), 0.2, 0.12, 0.22, emis('shade', (1.0, 0.8, 0.5), 2.5 if night else 0.6), outline=0.004)
    light('POINT', (-2.1, 0.3, 1.0), 45 if night else 20, (1.0, 0.68, 0.38), 0.15)
    # window with curtains on the left wall
    box('window', (-2.96, -0.9, 1.6), (0.02, 1.4, 1.3), mat('win', (0.1, 0.14, 0.25) if night else (0.75, 0.85, 0.95),
                                                            emit=0.2 if night else 0.45, emit_col=(0.25, 0.35, 0.6) if night else (0.9, 0.95, 1.0)), outline=0)
    cur = mat('curtain', (0.75, 0.55, 0.3), rough=0.95)
    for s in (-1, 1):
        box(f'curtain{s}', (-2.9, -0.9 + s * 0.85, 1.55), (0.05, 0.35, 2.2), cur, bevel=0.02, outline=0.004)
    cyl('plant_pot', (2.4, 2.0, 0.22), 0.18, 0.44, mat('pot2', (0.35, 0.2, 0.12)), outline=0.005)
    for i in range(12):
        a = i * 2.4
        sph(f'leaf{i}', (2.4 + 0.15 * math.cos(a), 2.0 + 0.15 * math.sin(a), 0.75 + 0.03 * (i % 4)), 0.1, leaf,
            scale=(0.5, 1.4, 0.25), rot=(0.4 * math.sin(a), 0.5, a), outline=0.003)
    sofa()
    if night:
        world((0.02, 0.025, 0.05), 0.25)
        light('AREA', (-2.6, -0.9, 1.6), 45, (0.35, 0.45, 0.9), 1.2, rot=(0, math.radians(90), 0))   # moonlight
        light('AREA', (0.5, -1.0, 2.9), 12, (0.9, 0.8, 0.75), 2.0)                                     # faint fill
        light('POINT', (ROUTER.x, ROUTER.y - 0.35, ROUTER.z + 0.05), 4, (0.25, 0.55, 1.0), 0.05)      # router glow
    else:
        world((0.7, 0.75, 0.82), 0.4)
        light('AREA', (-2.6, -0.9, 1.6), 170, (1.0, 0.95, 0.85), 1.4, rot=(0, math.radians(90), 0))
        light('AREA', (0.5, -1.0, 2.9), 150, (1.0, 0.95, 0.9), 2.5)
    return leds


def kitchen():
    """A small Indian kitchen in morning light: granite counter, gas stove with a pot, steel containers on a
    shelf, tiled wall, window."""
    world((0.75, 0.78, 0.82), 0.6)
    box('k_floor', (0, 0, -0.05), (5, 5, 0.1), stripes('ktile', (0.82, 0.8, 0.76), (0.74, 0.72, 0.68), scale=3, axis='X', rough=0.4, metal=0), outline=0)
    tiles = stripes('wall_tiles', (0.9, 0.92, 0.9), (0.82, 0.86, 0.84), scale=10, axis='Z', rough=0.3, metal=0)
    box('k_wall', (0, 1.6, 1.5), (5, 0.1, 3), tiles, outline=0)
    box('k_wall_l', (-2.0, 0, 1.5), (0.1, 5, 3), mat('kwall', (0.9, 0.84, 0.7)), outline=0)
    box('k_ceil', (0, 0, 2.9), (5, 5, 0.1), mat('kceil', (0.94, 0.93, 0.9)), outline=0)
    granite = mat('granite', (0.12, 0.11, 0.11), rough=0.25)
    box('counter', (0, 1.25, 0.88), (3.2, 0.6, 0.06), granite, outline=0.004)
    box('cabinet', (0, 1.25, 0.43), (3.2, 0.58, 0.84), mat('cab', (0.65, 0.45, 0.28)), bevel=0.01, outline=0.004)
    steel = mat('steel', (0.75, 0.75, 0.77), rough=0.25, metal=1.0)
    box('stove', (0.3, 1.25, 0.95), (0.7, 0.4, 0.08), mat('stove', (0.1, 0.1, 0.1), rough=0.3, metal=0.5), outline=0.003)
    cyl('pot', (0.15, 1.25, 1.07), 0.13, 0.17, steel, outline=0.004)
    cyl('kadai', (0.47, 1.25, 1.03), 0.15, 0.06, mat('kadai', (0.15, 0.13, 0.12), metal=0.6, rough=0.4), outline=0.004)
    box('k_shelf', (-0.6, 1.5, 1.6), (1.4, 0.2, 0.03), mat('kshelf', (0.5, 0.32, 0.18)), outline=0.003)
    for i in range(6):
        cyl(f'dabba{i}', (-1.15 + i * 0.22, 1.5, 1.71), 0.07, 0.18 + 0.03 * (i % 2), steel, outline=0.003)
    box('k_window', (1.4, 1.54, 1.6), (0.9, 0.02, 0.8), mat('kwin', (0.85, 0.92, 1.0), emit=1.5, emit_col=(1.0, 0.97, 0.9)), outline=0.004)
    light('AREA', (1.4, 1.0, 1.7), 260, (1.0, 0.92, 0.78), 1.0, rot=(math.radians(-90), 0, 0))
    light('AREA', (-0.5, -1.5, 2.6), 160, (1.0, 0.97, 0.92), 2.5)


def bedroom():
    """Papa's room at night: bed with a quilt, bedside table lamp, wardrobe, his specs and a glass of water."""
    world((0.04, 0.05, 0.08), 0.3)
    box('b_floor', (0, 0, -0.05), (5, 5, 0.1), stripes('btile', (0.62, 0.56, 0.5), (0.55, 0.5, 0.45), scale=2.5, axis='X', rough=0.4, metal=0), outline=0)
    w = mat('bwall', (0.72, 0.78, 0.72), rough=0.85)
    box('b_wall', (0, 1.8, 1.5), (5, 0.1, 3), w, outline=0)
    box('b_wall_l', (-2.2, 0, 1.5), (0.1, 5, 3), w, outline=0)
    box('b_wall_r', (2.2, 0, 1.5), (0.1, 5, 3), w, outline=0)
    box('b_door', (2.16, -1.2, 1.03), (0.04, 0.9, 2.06), mat('bdoor', (0.45, 0.28, 0.15), rough=0.6), outline=0.004)
    box('b_ceil', (0, 0, 2.9), (5, 5, 0.1), mat('bceil', (0.9, 0.9, 0.86)), outline=0)
    wood = mat('bwood', (0.4, 0.25, 0.14), rough=0.6)
    box('bed', (0, 0.8, 0.22), (1.6, 2.0, 0.44), wood, bevel=0.02, outline=0.005)
    box('mattress', (0, 0.8, 0.5), (1.55, 1.95, 0.14), mat('mattress', (0.92, 0.9, 0.85)), bevel=0.04, outline=0.004)
    box('quilt', (0, 1.0, 0.59), (1.6, 1.4, 0.06), stripes('quilt', (0.6, 0.15, 0.2), (0.85, 0.6, 0.2), scale=8, axis='X', rough=0.95, metal=0), bevel=0.03, outline=0.004)
    box('headboard', (0, 1.78, 0.9), (1.7, 0.08, 1.0), wood, bevel=0.02, outline=0.005)
    box('pillow', (0, 1.55, 0.66), (0.9, 0.35, 0.12), mat('pillow', (0.95, 0.93, 0.88)), bevel=0.05, outline=0.004)
    box('bedside', (1.15, 1.45, 0.3), (0.45, 0.4, 0.6), wood, bevel=0.01, outline=0.004)
    cyl('b_lamp', (1.15, 1.45, 0.75), 0.05, 0.25, mat('blamp', (0.7, 0.6, 0.45)), outline=0.003)
    cone('b_shade', (1.15, 1.45, 0.98), 0.17, 0.1, 0.2, emis('bshade', (1.0, 0.78, 0.45), 3), outline=0.003)
    light('POINT', (1.15, 1.45, 1.0), 90, (1.0, 0.72, 0.42), 0.15)
    cyl('glass', (1.05, 1.35, 0.66), 0.035, 0.11, mat('water', (0.8, 0.9, 1.0), rough=0.05), outline=0.002)
    box('wardrobe', (-1.6, 1.2, 1.0), (1.0, 0.6, 2.0), mat('ward', (0.55, 0.38, 0.22)), bevel=0.01, outline=0.005)
    light('AREA', (0.5, -1.5, 2.6), 50, (0.95, 0.85, 0.75), 2.0)


# ------------------------------------------------------------------ people

def rohan():
    return person('rohan', 'man_young', clothes=['male_casualsuit02', 'shoes05'], hair='short04', tone='wheatish')


def papa():
    return person('papa', 'man_middle', outfit='kurta_pyjama', facial='moustache', hair='short02', tone='brown',
                  hair_color=(0.08, 0.07, 0.06))


def maa():
    return person('maa', 'woman_middle', outfit='salwar_kameez', outfit_color=(0.2, 0.45, 0.45), hair='braid01',
                  tone='wheatish')


def sit(p, f0, f1, seed=0, arms='LR', seat=0.45, feet=0.42):
    """Seated on the sofa (0.45 m) or the bed (0.57 m): real upper-body motion, hips on the seat, feet on the floor."""
    p.sit(f0, f1, seat=seat, seed=seed, arms=arms, feet=feet)


def cam_move(cam, tgt, n, a, b, ta, tb):
    key(cam, 'location', 1, a); key(cam, 'location', n, b)
    key(tgt, 'location', 1, ta); key(tgt, 'location', n, tb)


# ------------------------------------------------------------------ shots

def build(shot, dur, fps):
    n = max(2, round(dur * fps))
    reset()
    cam, tgt = camera(32)

    if shot == 1:
        # 11 PM: Papa at the router, typing on his phone; blue router lights, clock at 11
        leds = living_room(night=True); blink(leds, n)
        pa = papa(); pa.place((ROUTER.x + 0.35, ROUTER.y - 0.6), face=180)
        pa.idle(1, n, seed=2, arms='')
        ph = phone('papa_phone'); phone_pose(pa, 1); in_hand(pa, 'R', ph, n, offset=(0, 0.02, 0.06), tilt=(math.radians(-70), 0, 0))
        pa.look(1, 4, (ROUTER.x + 0.3, ROUTER.y - 0.85, 1.1))
        cam_move(cam, tgt, n, (-0.6, -0.4, 1.5), (0.2, 0.6, 1.45), (1.5, 1.95, 1.25), (1.55, 2.05, 1.25))
        return None

    if shot == 2:
        # evening: Rohan on the sofa, scrolling his phone
        living_room(night=False)
        r = rohan(); r.place((SOFA.x + 0.3, SOFA.y - 0.1), face=0)
        sit(r, 1, n, arms='')
        ph = phone('r_phone'); phone_pose(r, 1, z=0.82, y=-0.34)
        in_hand(r, 'R', ph, n, offset=(0, 0.02, 0.06), tilt=(math.radians(-60), 0, 0))
        r.look(1, 4, (SOFA.x + 0.25, SOFA.y - 0.7, 0.65))
        cam_move(cam, tgt, n, (1.4, -2.4, 1.3), (1.0, -1.9, 1.15), (SOFA.x + 0.2, SOFA.y, 0.85), (SOFA.x + 0.25, SOFA.y, 0.8))
        return None

    if shot == 3:
        # 11 PM on the sofa: router lights still on behind, phone says wrong password
        leds = living_room(night=True); blink(leds, n, 3)
        r = rohan(); r.place((SOFA.x + 0.3, SOFA.y - 0.1), face=0)
        sit(r, 1, n, seed=0, arms='')
        ph = phone('r_phone', screen=(0.9, 0.92, 1.0), label='Wrong password')
        phone_pose(r, 1, z=0.82, y=-0.34); phone_pose(r, int(n * 0.6), z=0.9, y=-0.38)
        in_hand(r, 'R', ph, n, offset=(0, 0.02, 0.06), tilt=(math.radians(-60), 0, 0))
        r.look(1, 4, (SOFA.x + 0.25, SOFA.y - 0.7, 0.75))
        cam_move(cam, tgt, n, (-1.6, -1.6, 1.25), (-1.2, -1.2, 1.2), (SOFA.x + 0.3, SOFA.y - 0.4, 0.8), (ROUTER.x - 0.6, ROUTER.y, 1.1))
        return None

    if shot == 4:
        # Rohan gets up a little and looks at Papa's closed door
        leds = living_room(night=True); blink(leds, n, 5)
        r = rohan(); r.place((SOFA.x + 0.3, SOFA.y - 0.1), face=0)
        sit(r, 1, n, seed=2)
        r.look(int(n * 0.15), int(n * 0.35), (DOOR.x, DOOR.y, 1.5))
        cam_move(cam, tgt, n, (-0.2, -2.2, 1.0), (-0.35, -1.7, 0.95), (SOFA.x + 0.3, SOFA.y, 0.95), (SOFA.x + 0.5, SOFA.y, 0.95))
        return None

    if shot == 5:
        # Rohan hides behind the sofa; at 11 Papa's door opens and he steps out
        leds = living_room(night=True); blink(leds, n, 7)
        r = rohan(); r.place((SOFA.x - 0.2, SOFA.y + 0.72), face=-30)
        sit(r, 1, n, seed=3, seat=0.3, feet=0.2)   # crouched behind the sofa back: head and shoulders show
        r.look(1, 3, (DOOR.x, DOOR.y, 1.5))
        hinge = bpy.data.objects['door_hinge']
        key(hinge, 'rotation_euler', int(n * 0.35), (0, 0, 0)); key(hinge, 'rotation_euler', int(n * 0.55), (0, 0, math.radians(-80)))
        pa = papa(); pa.place((DOOR.x + 0.6, DOOR.y), face=90)
        pa.idle(1, int(n * 0.5), seed=1)
        pa.walk(int(n * 0.52), n, (DOOR.x - 1.1, DOOR.y + 0.3))
        r.look(int(n * 0.5), n, (DOOR.x - 0.8, DOOR.y + 0.2, 1.4))
        cam_move(cam, tgt, n, (-2.2, -1.9, 1.5), (-2.0, -1.6, 1.45), (0.0, 0.8, 1.0), (0.7, 0.9, 1.05))
        return None

    if shot == 6:
        # Papa at the router typing; Rohan peeks over the sofa back in the foreground
        leds = living_room(night=True); blink(leds, n, 2)
        pa = papa(); pa.place((ROUTER.x - 0.05, ROUTER.y - 0.6), face=180)
        pa.idle(1, n, seed=3, arms='')
        ph = phone('papa_phone'); phone_pose(pa, 1); in_hand(pa, 'R', ph, n, offset=(0, 0.02, 0.06), tilt=(math.radians(-70), 0, 0))
        r = rohan(); r.place((SOFA.x + 0.4, SOFA.y + 0.72), face=200)
        sit(r, 1, n, seed=4, seat=0.3, feet=0.2)
        r.look(1, 3, (ROUTER.x, ROUTER.y - 0.5, 1.4))
        cam_move(cam, tgt, n, (-1.6, -0.2, 1.25), (-1.3, 0.1, 1.25), (ROUTER.x - 0.3, ROUTER.y - 0.4, 1.2), (ROUTER.x - 0.2, ROUTER.y - 0.4, 1.25))
        return None

    if shot == 7:
        # Papa sticks a note on the router and walks back to his room
        leds = living_room(night=True); blink(leds, n, 4)
        pa = papa(); pa.place((ROUTER.x - 0.05, ROUTER.y - 0.6), face=180)
        nt = note('note1', ['Naya password chahiye?', 'Pehle batao:', 'aaj Maa ne khaana khaaya?'],
                  (0, 0, 0), w=0.16, h=0.11, size=0.011)
        stick = (ROUTER.x, ROUTER.y - 0.083, ROUTER.z - 0.07)
        pa.idle(1, int(n * 0.12), seed=4)
        pa.reach('R', int(n * 0.12), int(n * 0.32), (stick[0] + 0.02, stick[1] - 0.04, stick[2]), back=int(n * 0.45), hold_frames=6)
        pa.grip('R', int(n * 0.1), 0.7); pa.grip('R', int(n * 0.36), 0.3)
        # the note is in his hand until it touches the router, then it stays there
        sc = bpy.context.scene; hb = B + 'RightHand'
        for f in range(1, int(n * 0.34) + 1):
            sc.frame_set(f); pb = pa.rig.pose.bones[hb]
            nt.location = pa.rig.matrix_world @ pb.tail; nt.rotation_euler = (0, 0, 0)
            nt.keyframe_insert('location', frame=f)
        nt.location = stick; nt.keyframe_insert('location', frame=int(n * 0.34) + 1)
        sc.frame_set(1)
        pa.turn(int(n * 0.5), int(n * 0.6), 60)
        pa.walk(int(n * 0.6), n, (DOOR.x - 0.3, DOOR.y))
        cam_move(cam, tgt, n, (0.0, -1.2, 1.45), (-0.3, -1.6, 1.5), (ROUTER.x, ROUTER.y, 1.2), (2.0, 1.4, 1.1))
        return None

    if shot == 8:
        # Rohan tiptoes to the router, takes the note off and reads it (close-up of the note at the end)
        leds = living_room(night=True); blink(leds, n, 1)
        nt = note('note1', ['Naya password chahiye?', 'Pehle batao:', 'aaj Maa ne khaana khaaya?'],
                  (ROUTER.x, ROUTER.y - 0.083, ROUTER.z - 0.07), w=0.16, h=0.11, size=0.011)
        r = rohan(); r.place((SOFA.x + 0.6, SOFA.y + 0.8), face=210)
        r.walk(1, int(n * 0.4), (ROUTER.x - 0.05, ROUTER.y - 0.62), style='walk_slow')
        r.reach('R', int(n * 0.42), int(n * 0.5), (ROUTER.x, ROUTER.y - 0.12, ROUTER.z - 0.07))
        r.grip('R', int(n * 0.5), 0.8)
        hold = (ROUTER.x - 0.05, ROUTER.y - 0.32, r.hip_h + 0.45)
        r.reach('R', int(n * 0.52), int(n * 0.62), hold)
        r.look(int(n * 0.4), int(n * 0.5), (ROUTER.x, ROUTER.y, ROUTER.z)); r.look(int(n * 0.55), int(n * 0.62), hold)
        nt.rotation_mode = 'QUATERNION'
        nt.keyframe_insert('location', frame=int(n * 0.5) - 1); nt.keyframe_insert('rotation_quaternion', frame=int(n * 0.5) - 1)
        in_hand(r, 'R', nt, n, f0=int(n * 0.5), up=0.05)
        cam_move(cam, tgt, n, (0.3, -0.9, 1.5), (ROUTER.x - 0.55, ROUTER.y - 1.3, 1.55),
                 (ROUTER.x - 0.2, ROUTER.y - 0.6, 1.2), (ROUTER.x - 0.05, ROUTER.y - 0.35, 1.45))
        return None

    if shot == 9:
        # he stands still with the note, thinking: he didn't know
        leds = living_room(night=True); blink(leds, n, 6)
        r = rohan(); r.place((ROUTER.x - 0.05, ROUTER.y - 0.62), face=180)
        r.idle(1, n, seed=5, arms='L')
        nt = note('note1', ['Naya password chahiye?', 'Pehle batao:', 'aaj Maa ne khaana khaaya?'], (0, 0, 0), w=0.16, h=0.11, size=0.011)
        r.hand_at('R', 1, (-0.12, -0.32, r.hip_h + 0.3)); r.grip('R', 1, 0.8)
        in_hand(r, 'R', nt, n, up=0.05)
        r.look(1, 4, (ROUTER.x - 0.1, ROUTER.y - 0.9, r.hip_h + 0.3)); r.look(int(n * 0.5), int(n * 0.65), (-1.7, 2.4, 1.75))
        cam_move(cam, tgt, n, (ROUTER.x - 0.9, ROUTER.y - 2.3, 1.55), (ROUTER.x - 0.6, ROUTER.y - 1.8, 1.55),
                 (ROUTER.x - 0.05, ROUTER.y - 0.6, 1.45), (ROUTER.x - 0.05, ROUTER.y - 0.6, 1.5))
        return None

    if shot == 10:
        # morning, kitchen: Maa at the stove; Rohan walks in and asks; she turns to him
        kitchen()
        m = maa(); m.place((0.25, 0.65), face=180)
        m.idle(1, int(n * 0.45), seed=2)
        m.turn(int(n * 0.45), int(n * 0.55), 330)
        m.talk(int(n * 0.55), n, seed=1)
        r = rohan(); r.place((-1.5, -1.2), face=310)
        r.walk(1, int(n * 0.35), (-0.55, 0.05))
        r.turn(int(n * 0.36), int(n * 0.42), 300)
        r.talk(int(n * 0.42), n, seed=2)
        r.look(int(n * 0.35), int(n * 0.45), (0.25, 0.65, 1.55)); m.look(int(n * 0.5), int(n * 0.6), (-0.55, 0.05, 1.6))
        cam_move(cam, tgt, n, (1.6, -1.9, 1.45), (1.3, -1.6, 1.45), (-0.2, 0.4, 1.3), (-0.15, 0.4, 1.35))
        return None

    if shot == 11:
        # night: a new note on the router: the password is Maa ki hansi
        leds = living_room(night=True); blink(leds, n, 8)
        note('note2', ['Aaj ka password:', 'MAA KI HANSI'], (ROUTER.x, ROUTER.y - 0.083, ROUTER.z - 0.07), w=0.15, h=0.09, size=0.013)
        cam_move(cam, tgt, n, (ROUTER.x - 0.25, ROUTER.y - 0.95, 1.3), (ROUTER.x - 0.1, ROUTER.y - 0.55, 1.22),
                 (ROUTER.x, ROUTER.y, 1.2), (ROUTER.x, ROUTER.y, 1.19))
        return None

    if shot == 12:
        # next note: Dadi; Rohan by the window on a long call with her, phone at his ear
        living_room(night=False)
        r = rohan(); r.place((-2.2, -0.6), face=90)
        r.talk(1, n, seed=3, arms='L')
        ph = phone('r_phone', lit=True)
        r.hand_at('R', 1, (-0.12, -0.05, r.hip_h + 0.55))
        el = r.ctrl['elbowR']; el.location = (-0.22, -0.35, r.hip_h - 0.05); el.keyframe_insert('location', frame=1)
        r.look(1, 4, (-1.2, -1.3, 1.5))
        in_hand(r, 'R', ph, n, offset=(0.0, 0.02, 0.06), tilt=(0, 0, math.radians(90)))
        note('note3', ['Dadi ko aakhri baar', 'phone kab kiya tha?'], (ROUTER.x, ROUTER.y - 0.083, ROUTER.z - 0.07), w=0.15, h=0.09, size=0.012)
        cam_move(cam, tgt, n, (-0.5, -1.9, 1.55), (-0.8, -1.6, 1.55), (-2.2, -0.6, 1.4), (-2.2, -0.6, 1.45))
        return None

    if shot == 13:
        # every night a new question: the router wall slowly fills with notes
        leds = living_room(night=True); blink(leds, n, 9)
        qs = [['Maa ne khaana', 'khaaya?'], ['Dadi ko phone', 'kab kiya?'], ['Chhoti behen', 'ka exam kab hai?'],
              ['Papa ki dawai', 'kab khatam?'], ['Ghar mein sabse', 'pehle kaun uthta hai?'], ['Aakhri baar saath', 'khaana kab khaaya?']]
        spots = [(-0.3, 0.14), (0.3, 0.16), (-0.42, -0.06), (0.42, -0.02), (-0.2, 0.3), (0.22, 0.32)]
        for i, (q, (dx, dz)) in enumerate(zip(qs, spots)):
            o = note(f'n{i}', q, (ROUTER.x + dx, ROUTER.y + 0.08, ROUTER.z + dz), w=0.2, h=0.11, size=0.014)
            o.scale = (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=max(1, int(n * i / 7)))
            o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=max(2, int(n * i / 7)) + 6)
        cam_move(cam, tgt, n, (ROUTER.x, ROUTER.y - 1.7, 1.35), (ROUTER.x, ROUTER.y - 1.3, 1.35), (ROUTER.x, ROUTER.y, 1.35), (ROUTER.x, ROUTER.y, 1.36))
        return None

    if shot == 14:
        # 7th night: Rohan reads the new note at the router
        leds = living_room(night=True); blink(leds, n, 10)
        nt = note('note7', ['Aaj ka password tum banao.', 'Mere kamre mein aakar batao.'],
                  (ROUTER.x, ROUTER.y - 0.083, ROUTER.z - 0.07), w=0.18, h=0.09, size=0.0105)
        r = rohan(); r.place((ROUTER.x - 0.05, ROUTER.y - 0.62), face=180)
        r.idle(1, n, seed=6)
        r.look(1, 4, (ROUTER.x, ROUTER.y, ROUTER.z - 0.05)); r.look(int(n * 0.6), int(n * 0.75), (DOOR.x, DOOR.y, 1.5))
        cam_move(cam, tgt, n, (ROUTER.x + 0.8, ROUTER.y - 1.5, 1.5), (ROUTER.x + 0.55, ROUTER.y - 0.55, 1.35),
                 (ROUTER.x - 0.1, ROUTER.y - 0.4, 1.35), (ROUTER.x, ROUTER.y - 0.08, ROUTER.z - 0.06))
        return None

    if shot == 15:
        # Papa's room: Papa sits on the bed edge with his phone, worried; Rohan comes in
        bedroom()
        pa = papa(); pa.place((0.1, -0.15), face=0)
        sit(pa, 1, n, seed=1, arms='', seat=0.57)
        ph = phone('papa_phone'); phone_pose(pa, 1, z=0.92, y=-0.34)
        in_hand(pa, 'R', ph, n, offset=(0, 0.02, 0.06), tilt=(math.radians(-60), 0, 0))
        pa.look(1, 4, (0.1, -0.7, 0.62)); pa.look(int(n * 0.55), int(n * 0.7), (-1.0, -1.4, 1.6))
        r = rohan(); r.place((-1.8, -2.0), face=310)
        r.walk(1, int(n * 0.5), (-0.9, -1.2))
        r.idle(int(n * 0.5), n, seed=7)
        r.look(int(n * 0.4), int(n * 0.5), (0.1, -0.15, 1.1))
        cam_move(cam, tgt, n, (1.7, -2.4, 1.4), (1.4, -2.1, 1.35), (-0.3, -0.5, 1.0), (-0.2, -0.4, 1.0))
        return None

    if shot == 16:
        # Rohan sits next to Papa and shows him the video call on his phone; both look at the screen
        bedroom()
        pa = papa(); pa.place((0.25, -0.15), face=0)
        sit(pa, 1, n, seed=2, seat=0.57)
        r = rohan(); r.place((-0.45, -0.15), face=0)
        sit(r, 1, n, seed=3, arms='', seat=0.57)
        ph = phone('r_phone', screen=(0.6, 0.85, 0.6), label='Video call')
        phone_pose(r, 1, z=0.95, y=-0.36)
        in_hand(r, 'R', ph, n, offset=(0, 0.02, 0.06), tilt=(math.radians(-50), 0, 0))
        r.look(1, 4, (-0.4, -0.6, 1.0)); pa.look(1, 6, (-0.35, -0.6, 1.0))
        cam_move(cam, tgt, n, (-1.5, -1.9, 1.2), (-1.25, -1.55, 1.15), (-0.05, -0.2, 0.95), (-0.05, -0.25, 0.95))
        return None

    if shot == 17:
        # the router at night with the last note: Papa aur main; the phone beside it shows a video call
        leds = living_room(night=True); blink(leds, n, 11)
        note('note8', ['Naya password:', 'PAPA AUR MAIN'], (ROUTER.x, ROUTER.y - 0.083, ROUTER.z - 0.07), w=0.15, h=0.09, size=0.014)
        cam_move(cam, tgt, n, (ROUTER.x - 0.6, ROUTER.y - 1.2, 1.4), (ROUTER.x - 0.15, ROUTER.y - 0.6, 1.25),
                 (ROUTER.x, ROUTER.y, 1.2), (ROUTER.x, ROUTER.y, 1.19))
        return None
    return None
