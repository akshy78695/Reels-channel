"""Lift ki paheli, with real people: a short man lives on the 10th floor, presses 7 in the evening, takes the
stairs, and on rainy days presses 10 with the tip of his CLOSED umbrella.

Scene logic checked: the umbrella is open only outside in the rain; inside the lift it is closed, and it is the
closed umbrella's tip that presses 10. In the morning he presses G, the lowest button, which he can reach.
Button 7 sits at the top of his reach; 8, 9 and 10 are above it.
"""
import math, random
import bpy
from mathutils import Vector
from toon import *
from people import *

LOBBY_Y = 0.0
RNG = random.Random(7)


# ------------------------------------------------------------------ props

def text(name, s, loc, size, m, rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = 0.002
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; cu.materials.append(m)
    return o


def umbrella(name, open_=True, color=(0.08, 0.1, 0.35)):
    """Shaft, J handle, ribs and canopy (open) or a slim strapped canopy (closed). Origin at the grip, tip along +Z."""
    cloth = mat(name + '_cloth', color, rough=0.55)
    metal = mat('umb_metal', (0.6, 0.6, 0.62), rough=0.3, metal=0.9)
    wood = mat('umb_wood', (0.35, 0.18, 0.08), rough=0.5)
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    parts = [cyl(name + '_shaft', (0, 0, 0.42), 0.008, 0.84, metal, outline=0.003)]
    pts = [(0, 0, 0.02), (0, 0, -0.08)] + [(0.045 - 0.045 * math.cos(a), 0, -0.08 - 0.045 * math.sin(a))
                                          for a in [i * math.pi / 8 for i in range(1, 9)]]
    parts.append(wire(name + '_handle', pts, 0.014, wood))
    if open_:
        R, top = 0.52, 0.86
        parts.append(cone(name + '_canopy', (0, 0, top - 0.14), R, 0.02, 0.28, cloth, outline=0.006))
        for i in range(8):
            a = i * math.pi / 4
            parts.append(wire(f'{name}_rib{i}', [(0, 0, top), (R * math.cos(a), R * math.sin(a), top - 0.28)], 0.004, metal))
            parts.append(sph(f'{name}_tip{i}', (R * math.cos(a), R * math.sin(a), top - 0.29), 0.012, metal, outline=0))
        parts.append(cyl(name + '_ferrule', (0, 0, top + 0.05), 0.006, 0.1, metal, outline=0))
    else:
        parts.append(cone(name + '_wrap', (0, 0, 0.5), 0.045, 0.01, 0.62, cloth, outline=0.004))
        parts.append(cyl(name + '_strap', (0, 0, 0.42), 0.047, 0.035, mat('umb_strap', (0.05, 0.05, 0.06)), outline=0))
        parts.append(cyl(name + '_ferrule', (0, 0, 0.86), 0.006, 0.08, metal, outline=0))
    for o in parts:
        o.parent = root
    return root


def building_lobby(evening=False):
    """Ground-floor lobby (y < 0): tiled floor, two-tone walls, lift with steel doors and a call button,
    notice board, letter boxes, a plant, ceiling lights, glass entrance at the far end."""
    floor_m = stripes('tile', (0.78, 0.74, 0.68), (0.66, 0.62, 0.57), scale=2.0, axis='X', rough=0.35, metal=0.0)
    box('floor', (0, -3, -0.05), (8, 8, 0.1), floor_m, outline=0, bevel=0)
    wall_low = mat('wall_low', (0.55, 0.42, 0.3), rough=0.7)
    wall_up = mat('wall_up', (0.86, 0.82, 0.72), rough=0.8)
    for x0, x1 in ((-4, -0.85), (0.85, 4)):
        cx, w = (x0 + x1) / 2, (x1 - x0)
        box(f'wl{x0}', (cx, LOBBY_Y + 0.1, 0.5), (w, 0.2, 1.0), wall_low, outline=0)
        box(f'wu{x0}', (cx, LOBBY_Y + 0.1, 2.0), (w, 0.2, 2.0), wall_up, outline=0)
    box('w_top', (0, LOBBY_Y + 0.1, 2.75), (1.7, 0.2, 0.5), wall_up, outline=0)
    box('w_left', (-4, -3, 1.5), (0.2, 8, 3), wall_up, outline=0)
    box('w_right', (4, -3, 1.5), (0.2, 8, 3), wall_up, outline=0)
    box('ceiling', (0, -3, 3.05), (8, 8, 0.1), mat('ceil', (0.9, 0.9, 0.88)), outline=0)
    steel = mat('steel', (0.7, 0.71, 0.73), rough=0.22, metal=1.0)
    frame = mat('frame', (0.45, 0.45, 0.47), rough=0.3, metal=1.0)
    box('lift_frame_l', (-0.8, LOBBY_Y - 0.02, 1.1), (0.1, 0.12, 2.2), frame)
    box('lift_frame_r', (0.8, LOBBY_Y - 0.02, 1.1), (0.1, 0.12, 2.2), frame)
    box('lift_frame_t', (0, LOBBY_Y - 0.02, 2.25), (1.7, 0.12, 0.1), frame)
    box('shaft_back', (0, 1.6, 1.2), (1.8, 0.1, 2.6), mat('car_steel_b', (0.6, 0.6, 0.62), rough=0.3, metal=1.0), outline=0)
    box('shaft_floor', (0, 0.8, -0.02), (1.6, 1.6, 0.04), mat('car_floor', (0.22, 0.2, 0.19)), outline=0)
    dl = box('door_l', (-0.375, LOBBY_Y + 0.23, 1.1), (0.75, 0.04, 2.2), steel, bevel=0.004)
    dr = box('door_r', (0.375, LOBBY_Y + 0.23, 1.1), (0.75, 0.04, 2.2), steel, bevel=0.004)   # behind the wall, they slide into it
    box('floor_display', (0, LOBBY_Y - 0.09, 2.45), (0.36, 0.02, 0.14), mat('display', (0.02, 0.02, 0.02)), outline=0)
    text('display_num', 'G', (0, LOBBY_Y - 0.105, 2.45), 0.1, emis('led_red', (1.0, 0.15, 0.05), 6))
    box('call_plate', (1.05, LOBBY_Y - 0.03, 1.15), (0.12, 0.02, 0.22), frame, outline=0)
    cyl('call_btn', (1.05, LOBBY_Y - 0.05, 1.18), 0.025, 0.02, emis('btn_glow', (1.0, 0.75, 0.3), 3),
        rot=(math.radians(90), 0, 0), outline=0)
    box('board', (-2.4, LOBBY_Y - 0.02, 1.5), (1.0, 0.03, 0.7), mat('cork', (0.55, 0.38, 0.2)), outline=0.004)
    for i, c in enumerate(((0.95, 0.95, 0.9), (0.9, 0.85, 0.4), (0.6, 0.8, 0.95))):
        box(f'paper{i}', (-2.7 + i * 0.3, LOBBY_Y - 0.04, 1.52 + 0.06 * (i % 2)), (0.2, 0.005, 0.28), mat(f'paper{i}', c), outline=0)
    lb = mat('letterbox', (0.25, 0.32, 0.27), rough=0.5, metal=0.4)
    for r_ in range(3):
        for c_ in range(4):
            box(f'lbox{r_}{c_}', (-3.85, -2.2 + c_ * 0.32, 0.9 + r_ * 0.25), (0.12, 0.3, 0.23), lb, outline=0.003)
    cyl('pot', (2.6, -0.6, 0.25), 0.2, 0.5, mat('pot', (0.5, 0.22, 0.12)), outline=0.006)
    leaf = mat('leaf', (0.12, 0.4, 0.12), rough=0.6)
    for i in range(14):
        a = i * 2.4; h = 0.6 + 0.04 * (i % 5)
        sph(f'leaf{i}', (2.6 + 0.18 * math.cos(a), -0.6 + 0.18 * math.sin(a), h + 0.25), 0.11, leaf,
            scale=(0.5, 1.4, 0.25), rot=(0.4 * math.sin(a), 0.5, a), outline=0.004)
    for i, x in enumerate((-1.8, 1.8)):
        cyl(f'ceil_light{i}', (x, -1.6, 3.0), 0.18, 0.04, emis('lamp', (1.0, 0.9, 0.75), 3), outline=0)
        light('POINT', (x, -1.6, 2.7), 160 if evening else 120, (1.0, 0.85, 0.65), 0.3)
    box('entrance', (0, -6.95, 1.5), (8, 0.1, 3), mat('glass', (0.35, 0.45, 0.55), rough=0.05,
                                                       emit=0.15 if evening else 0.4, emit_col=(0.5, 0.6, 0.75)), outline=0)
    return dl, dr


def lift_car():
    """Inside of the lift (x -0.8..0.8, y 0..1.5): steel walls, handrail, ceiling light, button panel on the right wall."""
    steel = mat('car_steel', (0.62, 0.62, 0.64), rough=0.28, metal=1.0)
    box('car_floor', (0, 0.75, -0.02), (1.6, 1.5, 0.04), mat('car_floor', (0.22, 0.2, 0.19), rough=0.6), outline=0)
    box('car_back', (0, 1.52, 1.2), (1.6, 0.04, 2.4), steel, outline=0)
    box('car_left', (-0.82, 0.75, 1.2), (0.04, 1.5, 2.4), steel, outline=0)
    box('car_right', (0.82, 0.75, 1.2), (0.04, 1.5, 2.4), steel, outline=0)
    box('car_ceiling', (0, 0.75, 2.42), (1.6, 1.5, 0.04), mat('car_ceil', (0.85, 0.85, 0.85)), outline=0)
    plane('car_lamp', (0, 0.75, 2.39), (0.9, 0.6), emis('car_lamp', (1.0, 0.95, 0.85), 5), rot=(math.pi, 0, 0))
    light('AREA', (0, 0.75, 2.3), 140, (1.0, 0.95, 0.85), 0.8)
    light('POINT', (-0.5, -0.6, 1.8), 60, (1.0, 0.9, 0.8), 0.3)
    cyl('rail', (0, 1.42, 0.95), 0.02, 1.4, mat('rail', (0.8, 0.8, 0.82), rough=0.2, metal=1.0), rot=(0, math.radians(90), 0))
    box('panel', (0.8, 0.35, 1.38), (0.012, 0.2, 1.4), mat('panel', (0.15, 0.15, 0.16), rough=0.35, metal=0.6), outline=0)


def buttons(base_z, step, x=0.79, y=0.35):
    """G at the bottom, then 1..10 upward, in one column on the lift's right wall (facing -X)."""
    btn_off = mat('btn_off', (0.75, 0.75, 0.78), rough=0.25, metal=0.9)
    lab = mat('btn_label', (0.95, 0.95, 0.95), emit=0.4)
    out = {}
    for i, labtxt in enumerate(['G'] + [str(k) for k in range(1, 11)]):
        z = base_z + i * step
        b = cyl(f'btn_{labtxt}', (x, y, z), 0.022, 0.012, btn_off, rot=(0, math.radians(90), 0), outline=0)
        text(f'lab_{labtxt}', labtxt, (x - 0.004, y - 0.06, z), 0.035, lab, rot=(math.radians(90), 0, math.radians(-90)))
        out[labtxt] = b
    return out


def light_up(btn, frame):
    """The button looks like the others until `frame`, then glows (it was pressed)."""
    m = bpy.data.materials.new('btn_on_' + btn.name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.75, 0.75, 0.78, 1); b.inputs['Metallic'].default_value = 0.9
    b.inputs['Roughness'].default_value = 0.25
    b.inputs['Emission Color'].default_value = (1.0, 0.55, 0.15, 1)
    st = b.inputs['Emission Strength']
    st.default_value = 0.0; st.keyframe_insert('default_value', frame=max(1, frame - 1))
    st.default_value = 9.0; st.keyframe_insert('default_value', frame=max(1, frame))
    btn.data.materials.clear(); btn.data.materials.append(m)


def rain(n=500, area=((-5, 5), (-12, -6.6)), top=6.0, seed=3):
    m = emis('rain', (0.75, 0.82, 0.95), 1.2)
    rng = random.Random(seed)
    drops = []
    for i in range(n):
        x = rng.uniform(*area[0]); y = rng.uniform(*area[1]); z0 = rng.uniform(0, top)
        drops.append((cyl(f'drop{i}', (x, y, z0), 0.004, 0.22, m, verts=4, outline=0), z0))

    def step(f):
        for d, z0 in drops:
            d.location.z = (z0 - f * 0.28) % top
    return step


def street_building(lit_floor=10):
    """A 10-storey building: slabs, balconies, windows (one lit on the top floor), AC units, road, footpath."""
    wall = mat('facade', (0.78, 0.72, 0.6), rough=0.85)
    trim = mat('trim', (0.55, 0.5, 0.42))
    glass_dark = mat('win_dark', (0.06, 0.08, 0.1), rough=0.1)
    glass_lit = emis('win_lit', (1.0, 0.78, 0.45), 6)
    ac = mat('ac', (0.85, 0.85, 0.82))
    rail = mat('balc_rail', (0.2, 0.2, 0.22), metal=0.6)
    fh = 3.0
    box('b_body', (0, 0, fh * 5 + 0.5), (12, 6, fh * 10 + 1), wall, outline=0.02)
    for fl in range(10):
        z = 0.6 + fl * fh
        box(f'slab{fl}', (0, -3.05, z - 0.05), (12.2, 0.4, 0.18), trim, outline=0)
        for k, x in enumerate((-4.2, -1.4, 1.4, 4.2)):
            lit = (fl == lit_floor - 1 and k == 2) or RNG.random() < 0.18
            box(f'win{fl}{k}', (x, -3.02, z + 1.4), (1.5, 0.05, 1.4), glass_lit if lit else glass_dark, outline=0.006)
            if k in (0, 3):
                box(f'ac{fl}{k}', (x + 0.5, -3.35, z + 0.6), (0.7, 0.45, 0.45), ac, outline=0.006)
        box(f'balc{fl}', (0, -3.4, z + 0.55), (2.8, 0.05, 1.0), rail, outline=0)
    box('road', (0, -10, -0.05), (60, 12, 0.1), mat('road', (0.12, 0.12, 0.13), rough=0.7), outline=0)
    box('footpath', (0, -4.2, 0.05), (40, 2.2, 0.15), mat('footpath', (0.5, 0.48, 0.45)), outline=0)


def stairwell():
    """Concrete stairs going up toward -Y, railing, painted wall with the floor number."""
    conc = mat('stair', (0.6, 0.58, 0.55), rough=0.8)
    edge = mat('stair_edge', (0.3, 0.3, 0.3))
    rise, run, n = 0.17, 0.28, 12
    for i in range(n):
        box(f'step{i}', (0, -i * run, rise * (i + 1) / 2), (1.4, run, rise * (i + 1)), conc, outline=0.004, bevel=0.0)
        box(f'nose{i}', (0, -i * run + run / 2 - 0.01, rise * (i + 1)), (1.4, 0.03, 0.012), edge, outline=0)
    box('landing', (0, -n * run - 0.6, rise * n - 0.05), (1.4, 1.2, 0.1), conc, outline=0)
    box('lower_floor', (0, 1.4, -0.05), (1.4, 2.4, 0.1), conc, outline=0)
    box('stair_wall', (0.75, -1.5, 2.5), (0.1, 9, 6), mat('stair_wall', (0.7, 0.8, 0.75)), outline=0)
    wood = mat('handrail', (0.35, 0.2, 0.1), rough=0.4)
    length = math.hypot(n * run, n * rise)
    cyl('handrail', (-0.62, -(n - 1) * run / 2, rise * n / 2 + 0.95), 0.025, length + 0.3, wood,
        rot=(math.pi / 2 - math.atan2(n * rise, n * run), 0, 0))
    for i in range(0, n, 2):
        cyl(f'baluster{i}', (-0.62, -i * run, rise * (i + 1) + 0.45), 0.012, 0.9, mat('bal', (0.2, 0.2, 0.22), metal=0.6))
    text('floor_no', '8', (0.69, -n * run - 0.3, rise * n + 1.6), 0.5, mat('paint', (0.6, 0.1, 0.08)),
         rot=(math.radians(90), 0, math.radians(90)))

    def ground(x, y):
        if y > run / 2:
            return 0.0
        i = int(math.floor((-y + run / 2) / run))
        return rise * (min(i, n - 1) + 1)
    return ground


def man():
    """Sharma ji: a short adult man, shirt and trousers."""
    return person('sharma', 'man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.0, tone='wheatish')


def hand_follow(p, side, obj, n, tip_dir=(0, 0, 1), aim=None, aim_from=None, aim_to=None):
    """Key `obj` (grip at its origin, shaft along +Z) to the person's hand every other frame. The shaft points
    along tip_dir, or swings to point at `aim` (a world point) between frames aim_from and aim_to."""
    sc = bpy.context.scene
    bone = B + ('LeftHand' if side == 'L' else 'RightHand')
    obj.rotation_mode = 'QUATERNION'
    for f in list(range(1, n + 1, 2)) + [n]:
        sc.frame_set(f)
        pb = p.rig.pose.bones[bone]
        grip = p.rig.matrix_world @ (pb.head + (pb.tail - pb.head) * 0.7)
        d = Vector(tip_dir)
        if aim is not None and aim_from <= f <= aim_to:
            w = min(1.0, (f - aim_from) / max(1, (aim_to - aim_from) * 0.35))
            d = Vector(tip_dir) * (1 - w) + (Vector(aim) - grip).normalized() * w
        obj.location = grip
        obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_quaternion', frame=f)
    sc.frame_set(1)


# ------------------------------------------------------------------ shots

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()
    if shot == 1:
        # dusk: the building, camera tilts up to the one lit window on the top floor
        world((0.35, 0.4, 0.6), 0.8)
        street_building(10)
        light('SUN', (0, 0, 10), 2.2, (1.0, 0.7, 0.5), 0.05, rot=(math.radians(62), 0, math.radians(30)))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (3, -24, 2.0)); key(cam, 'location', n, (2.2, -22, 6))
        key(tgt, 'location', 1, (0, -3, 6)); key(tgt, 'location', n, (1.4, -3, 28.4))
        return None

    if shot in (2, 7, 8, 9, 10):
        world((0.2, 0.2, 0.22), 0.3)
        lift_car()
        p = man()
        bpy.context.scene.frame_set(1)
        p.place((0.45, 0.8), face=90)                    # inside the lift, facing the button wall (+X)
        sh = p.shoulder('R')
        dx, dy = 0.775 - sh.x, 0.35 - sh.y
        fingertips = p.arm_length('R') + 0.14             # shoulder to fingertips with the arm straight
        z7 = sh.z + math.sqrt(max(0.05, fingertips ** 2 - dx * dx - dy * dy))   # the highest button he can touch
        step = 0.09
        base = z7 - 7 * step
        btn = buttons(base, step)
        z10 = base + 10 * step
        b7 = Vector((0.775, 0.35, z7))
        cam, tgt = camera(32)
        p.idle(1, n)
        if shot == 2:
            # morning: he presses G, the lowest button, easily; bag on the shoulder
            p.reach('R', int(n * 0.3), int(n * 0.45), (0.74, 0.35, base + 0.02), back=int(n * 0.75))
            p.look(int(n * 0.2), int(n * 0.35), (0.8, 0.35, base))
            light_up(btn['G'], int(n * 0.45))
            key(cam, 'location', 1, (-0.25, -1.5, 1.2)); key(cam, 'location', n, (-0.1, -1.15, 1.15))
            tgt.location = (0.45, 0.6, 0.95)
            return None
        if shot == 7:
            # "why?": he holds the CLOSED, wet umbrella pointing down and looks up at the panel
            u = umbrella('umb', open_=False)
            p.hand_at('L', 1, (0.18, 0.05, p.hip_h - 0.02)); p.grip('L', 1)
            p.look(1, int(n * 0.5), (0.8, 0.35, z10))
            bpy.context.scene.frame_set(1)
            hand_follow(p, 'L', u, n, tip_dir=(0, 0, -1))
            key(cam, 'location', 1, (-0.45, -1.3, 1.1)); key(cam, 'location', n, (-0.3, -0.95, 1.25))
            tgt.location = (0.45, 0.5, 1.15)
            return None
        if shot == 8:
            # on the panel: 7 is lit (his reach), 10 lights up high above it
            light_up(btn['7'], 1); light_up(btn['10'], int(n * 0.6))
            key(cam, 'location', 1, (0.05, 0.0, base + 7 * step)); key(cam, 'location', n, (0.2, 0.1, base + 8 * step))
            tgt.location = (0.8, 0.36, base + 8.3 * step)
            cam.data.lens = 40
            return None
        if shot == 9:
            # he stretches up: his fingertips just touch 7; 8, 9 and 10 stay out of reach
            dirn = (b7 - sh).normalized()
            wrist = b7 - dirn * 0.14                      # fingertips on 7, arm fully stretched
            p.reach('R', int(n * 0.15), int(n * 0.45), tuple(wrist), back=int(n * 0.95), hold_frames=int(n * 0.3))
            p.look(int(n * 0.1), int(n * 0.3), (0.8, 0.35, z10))
            light_up(btn['7'], int(n * 0.47))
            key(cam, 'location', 1, (-0.35, -0.85, 1.15)); key(cam, 'location', n, (-0.25, -0.7, 1.3))
            tgt.location = (0.55, 0.45, 1.3)
            return None
        # shot 10, rainy day: he lifts the CLOSED umbrella and its tip presses 10
        u = umbrella('umb', open_=False)
        b10 = Vector(btn['10'].location)
        d = Vector((0.35, -0.08, 0.93)).normalized()
        grip_end = b10 - d * 0.875                       # where his hand must be for the tip to touch 10
        p.hand_at('R', 1, (-0.12, 0.05, p.hip_h - 0.02)); p.grip('R', 1)
        p.reach('R', int(n * 0.12), int(n * 0.42), grip_end, back=int(n * 0.9), hold_frames=int(n * 0.2))
        p.look(int(n * 0.1), int(n * 0.3), tuple(b10))
        bpy.context.scene.frame_set(1)
        hand_follow(p, 'R', u, n, tip_dir=(0, 0, -1), aim=b10, aim_from=int(n * 0.12), aim_to=int(n * 0.72))
        light_up(btn['10'], int(n * 0.45))
        key(cam, 'location', 1, (-0.6, -1.3, 1.05)); key(cam, 'location', n, (-0.5, -1.15, 1.15))
        tgt.location = (0.5, 0.45, 1.3)                  # man and umbrella sit above the captions
        return None

    if shot in (3, 5):
        world((0.15, 0.15, 0.18), 0.25)
        dl, dr = building_lobby(evening=True)
        p = man()
        cam, tgt = camera(28)
        if shot == 3:
            # evening: he walks from the entrance to the lift, presses the call button, the doors open
            p.place((0.4, -4.2), face=180)
            p.walk(1, int(n * 0.6), (0.85, -0.65))
            p.reach('R', int(n * 0.62), int(n * 0.72), (1.05, -0.08, 1.18), back=int(n * 0.85))
            p.look(int(n * 0.55), int(n * 0.65), (1.05, 0, 1.18))
            for dd, sgn in ((dl, -1), (dr, 1)):
                x0 = dd.location.x
                key(dd, 'location', int(n * 0.78), (x0, dd.location.y, dd.location.z))
                key(dd, 'location', n, (x0 + sgn * 0.7, dd.location.y, dd.location.z))
            key(cam, 'location', 1, (-1.6, -4.8, 1.5)); key(cam, 'location', n, (-1.2, -3.4, 1.45))
            key(tgt, 'location', 1, (0.3, -3.0, 1.0)); key(tgt, 'location', n, (0.6, -0.5, 1.1))
            return None
        # shot 5: the lift works fine (doors open and close); he stands there and shrugs
        p.place((-0.6, -1.4), face=-20)
        p.idle(1, n)
        p.look(1, int(n * 0.3), (-1.5, -4, 1.4))
        for dd, sgn in ((dl, -1), (dr, 1)):
            x0 = dd.location.x
            key(dd, 'location', 1, (x0, dd.location.y, dd.location.z))
            key(dd, 'location', int(n * 0.35), (x0 + sgn * 0.7, dd.location.y, dd.location.z))
            key(dd, 'location', int(n * 0.7), (x0 + sgn * 0.7, dd.location.y, dd.location.z))
            key(dd, 'location', n, (x0, dd.location.y, dd.location.z))
        light('AREA', (0, 0.8, 2.2), 120, (1.0, 0.95, 0.85), 0.8)
        # shrug: palms up from 0.3 to 0.62 of the shot, then the arms drop back to moving naturally
        for sd, x in (('L', 0.32), ('R', -0.32)):
            h = p.ctrl[f'hand{sd}']; h.location = (x * 0.9, -0.05, p.hip_h + 0.05)
            h.keyframe_insert('location', frame=int(n * 0.3))
            p._ik(sd, int(n * 0.3), 0.0)
            p.hand_at(sd, int(n * 0.45), (x, -0.12, p.hip_h + 0.22))
            p.free_arm(sd, int(n * 0.62), int(n * 0.8))
        key(cam, 'location', 1, (-1.9, -4.2, 1.4)); key(cam, 'location', n, (-1.6, -3.7, 1.35))
        tgt.location = (-0.3, -0.6, 1.1)
        return None

    if shot == 4:
        # he climbs the last three floors on the stairs: slow steps, head down, hand on the rail
        world((0.25, 0.27, 0.3), 0.35)
        ground = stairwell()
        light('POINT', (0.3, -2.2, 3.8), 260, (1.0, 0.88, 0.7), 0.4)
        light('AREA', (-2, -1, 3), 120, (0.7, 0.8, 1.0), 2, rot=(0.6, 0, -0.9))
        p = man()
        p.place((0.05, 0.9), face=0)
        p.walk(1, n, (0.05, -1.7), step=0.56, ground=ground, lift=0.22)
        p.look(1, 4, (0.05, -2.6, 0.9))
        cam, tgt = camera(26)
        key(cam, 'location', 1, (-2.8, 1.6, 1.7)); key(cam, 'location', n, (-2.6, -0.4, 2.3))
        key(tgt, 'location', 1, (0, 0.3, 1.0)); key(tgt, 'location', n, (0, -1.5, 1.6))
        return None

    if shot == 6:
        # heavy rain outside: he walks to the building entrance under his OPEN umbrella
        world((0.12, 0.14, 0.2), 0.35)
        street_building(10)
        light('SUN', (0, 0, 10), 0.8, (0.6, 0.7, 0.9), 0.1, rot=(math.radians(50), 0, math.radians(-30)))
        light('POINT', (0, -3.6, 3.2), 260, (1.0, 0.8, 0.55), 0.4)
        box('entrance_door', (0, -3.04, 1.3), (2.0, 0.06, 2.6), emis('door_glow', (1.0, 0.85, 0.6), 1.5), outline=0.01)
        p = man()
        p.place((-2.6, -8.5), face=180)
        p.walk(1, n, (-0.3, -4.2), step=0.6, swing='L')
        u = umbrella('umb', open_=True)
        for f in (1, n):
            p.hand_at('R', f, (-0.05, -0.3, p.hip_h + 0.42))
        p.grip('R', 1)
        bpy.context.scene.frame_set(1)
        hand_follow(p, 'R', u, n, tip_dir=(0, 0, 1))
        step = rain(700, area=((-6, 4), (-12, -3.3)), top=7)
        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.2, -10.6, 1.5)); key(cam, 'location', n, (1.2, -6.6, 1.6))
        key(tgt, 'location', 1, (-2.4, -8.2, 1.3)); key(tgt, 'location', n, (-0.4, -4.4, 1.4))
        return step
    return None
