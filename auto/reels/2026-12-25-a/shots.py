"""Party andar hogi ya balcony mein? Rohan's tiny 1RK, mocked by friends, made over in 7 days.
One room set, built at a stage (0 = the old room ... 6 = finished), so every shot shows the same room changing.
People mostly sit or stand; the room does the moving (bench folds down, lights come on, rack rises, table opens,
shelf breaks and is fixed, the blue door opens)."""
import math, random
import bpy
from mathutils import Vector
from toon import *
from city import *
from people import *

# room: floor x -1.7..1.7, y -0.6..3.2 (back wall at y=3.2), ceiling 2.85; door in the right wall near the front
X0, X1, Y0, Y1, H = -1.7, 1.7, -0.6, 3.2, 2.85
DOOR_Y = 1.0            # middle of the blue door along the right wall
WIN = (-0.55, 1.55)      # window centre (x, z) in the back wall, 1.0 x 1.0 m

# the cast: four friends who never share clothes, hair or skin tone
CAST = {
    'rohan':  dict(look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', tone='wheatish'),
    'vicky':  dict(look='man_young', clothes=['male_casualsuit06', 'shoes02'], hair='short01', tone='fair'),
    'sameer': dict(look='man_young', clothes=['male_casualsuit03', 'shoes03'], hair='short03', tone='brown',
                   colors={'male_casualsuit03': (2.3, 2.1, 2.0)}),     # red-striped shirt, brightened: his dark top read as a silhouette
    'priya':  dict(look='woman_young', clothes=['female_casualsuit01', 'shoes06'], hair='ponytail01', tone='wheatish',
                   colors={'female_casualsuit01': (0.85, 0.6, 0.12)}),
}


def who(name):
    return person(name, **CAST[name])


# ------------------------------------------------------------------ pieces of the room

def hinge(name, loc):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc
    return e


def blue_door(open_from=None, open_to=None, ang=0.0):
    """The old blue front door in the right wall: painted frame, two raised panels, a brass latch, a tower bolt.
    It swings into the room on a hinge at its front edge; ang in degrees (0 = shut)."""
    blue = simple('door_blue', (0.08, 0.28, 0.55), 0.5)
    frame = simple('door_frame', (0.9, 0.88, 0.82), 0.6)
    brass = simple('brass_d', (0.8, 0.6, 0.25), 0.3, 0.9)
    y0 = DOOR_Y - 0.45
    box('door_fr_t', (X1 - 0.02, DOOR_Y, 2.1), (0.08, 1.06, 0.08), frame, bevel=0.01)
    box('door_fr_a', (X1 - 0.02, y0 - 0.04, 1.03), (0.08, 0.08, 2.06), frame, bevel=0.01)
    box('door_fr_b', (X1 - 0.02, DOOR_Y + 0.49, 1.03), (0.08, 0.08, 2.06), frame, bevel=0.01)
    hg = hinge('door_hinge', (X1 - 0.05, y0, 0))
    leaf = box('door_leaf', (0, 0.45, 1.03), (0.05, 0.9, 2.04), blue, bevel=0.008); leaf.parent = hg
    for i, zz in enumerate((1.5, 0.6)):
        p = box(f'door_pn{i}', (-0.03, 0.45, zz), (0.015, 0.66, 0.7), blue, bevel=0.02); p.parent = hg
    lt = cyl('door_latch', (-0.05, 0.82, 1.0), 0.015, 0.14, brass); lt.parent = hg
    tb = box('door_bolt', (-0.04, 0.8, 1.75), (0.02, 0.03, 0.16), brass, bevel=0.003); tb.parent = hg
    if open_from is not None:
        key(hg, 'rotation_euler', open_from, (0, 0, 0))
        key(hg, 'rotation_euler', open_to, (0, 0, math.radians(ang)))
    else:
        hg.rotation_euler = (0, 0, math.radians(ang))
    # the corridor outside: lit plaster wall and a tiled floor, seen when the door opens
    box('corr_floor', (X1 + 1.0, DOOR_Y, -0.05), (2.0, 3.0, 0.1), pbr('floor_tiles_06', 1.2))
    box('corr_wall', (X1 + 1.9, DOOR_Y, 1.4), (0.1, 3.0, 2.8), plaster('corr', (0.85, 0.8, 0.68), dirt=0.6))
    box('corr_ceil', (X1 + 1.0, DOOR_Y, H + 0.05), (2.0, 3.0, 0.1), plaster('ceil', (0.93, 0.92, 0.88), dirt=0.2))
    box('corr_end', (X1 + 1.0, DOOR_Y + 1.5, 1.4), (2.0, 0.1, 2.8), plaster('corr', (0.85, 0.8, 0.68), dirt=0.6))
    light('POINT', (X1 + 1.0, DOOR_Y, 2.4), 25, (1.0, 0.9, 0.75), 0.3)
    return hg


def room(stage=0, night=False):
    """Build the 1RK at a stage of the makeover.
    0 old room (stained grey walls, wet clothes on a line across the room, one dim tube light, boxes on the floor)
    1 + fold-down bench on the right wall          2 + warm walls, string lights and a big mirror
    3 + ceiling drying rack (clothes up high)       4 + fold-down table on the back wall
    5 + shelf above the bench (iron brackets)       6 finished: cushions, rug, plants, party things"""
    sky('evening' if night else 'day', turn=40)
    bpy.context.scene.view_settings.exposure += 1.1          # indoor: expose for the room, not the sky
    old = stage == 0
    wall = (plaster('wall_old', (0.62, 0.64, 0.6), dirt=0.95) if stage < 2 else plaster('wall_new', (0.98, 0.84, 0.62), dirt=0.08))
    floor = pbr('floor_tiles_02', 0.9, tint=(0.95, 0.92, 0.88))
    box('floor', (0, (Y0 + Y1) / 2, -0.05), (X1 - X0, Y1 - Y0, 0.1), floor)
    box('ceiling', (0, (Y0 + Y1) / 2, H + 0.05), (X1 - X0, Y1 - Y0, 0.1), plaster('ceil', (0.93, 0.92, 0.88), dirt=0.2))
    # back wall with a window hole
    wx, wz = WIN
    box('wb_l', ((X0 + wx - 0.5) / 2, Y1 + 0.08, H / 2), (wx - 0.5 - X0, 0.16, H), wall)
    box('wb_r', ((wx + 0.5 + X1) / 2, Y1 + 0.08, H / 2), (X1 - wx - 0.5, 0.16, H), wall)
    box('wb_b', (wx, Y1 + 0.08, (wz - 0.5) / 2), (1.0, 0.16, wz - 0.5), wall)
    box('wb_t', (wx, Y1 + 0.08, (wz + 0.5 + H) / 2), (1.0, 0.16, H - wz - 0.5), wall)
    box('w_left', (X0 - 0.08, (Y0 + Y1) / 2, H / 2), (0.16, Y1 - Y0 + 0.3, H), wall)
    box('w_front', (0, Y0 - 0.08, H / 2), (X1 - X0 + 0.3, 0.16, H), wall)
    # right wall with the door hole
    box('w_r_back', (X1 + 0.08, (DOOR_Y + 0.5 + Y1) / 2, H / 2), (0.16, Y1 - DOOR_Y - 0.5, H), wall)
    box('w_r_front', (X1 + 0.08, (Y0 + DOOR_Y - 0.5) / 2, H / 2), (0.16, DOOR_Y - 0.5 - Y0, H), wall)
    box('w_r_top', (X1 + 0.08, DOOR_Y, (2.1 + H) / 2), (0.16, 1.0, H - 2.1), wall)
    skirting = simple('skirt', (0.25, 0.2, 0.16), 0.5)
    box('sk_b', (0, Y1 - 0.01, 0.05), (X1 - X0, 0.02, 0.1), skirting, bevel=0)
    box('sk_l', (X0 + 0.01, (Y0 + Y1) / 2, 0.05), (0.02, Y1 - Y0, 0.1), skirting, bevel=0)
    # window: frame, grill bars, the sky outside and a building across the lane
    wf = simple('win_frame', (0.25, 0.4, 0.35), 0.5)
    for dz in (-0.5, 0.5):
        box(f'wf_h{dz}', (wx, Y1 + 0.02, wz + dz), (1.04, 0.1, 0.05), wf, bevel=0.005)
    for dx in (-0.5, 0.5):
        box(f'wf_v{dx}', (wx + dx, Y1 + 0.02, wz), (0.05, 0.1, 1.04), wf, bevel=0.005)
    for i in range(7):
        cyl(f'grill{i}', (wx - 0.42 + i * 0.14, Y1 + 0.05, wz), 0.008, 1.0, simple('grill', (0.15, 0.15, 0.14), 0.4, 0.8))
    box('chajja', (wx, Y1 + 0.3, wz + 0.62), (1.3, 0.5, 0.06), plaster('chajja', (0.7, 0.68, 0.62), dirt=0.7))
    # daylight coming in through the window, soft, like an overcast Mumbai morning
    light('AREA', (wx, Y1 - 0.02, wz), 0.0 if night else 140, (0.95, 0.97, 1.0), 1.0, rot=(math.radians(90), 0, 0), name='win_light')
    light('AREA', (0.0, 1.2, H - 0.05), 25 if night else 45, (1.0, 0.95, 0.88), 2.0, name='bounce')
    box('opp_bldg', (wx, Y1 + 6, 4), (12, 0.3, 12), plaster('opp', (0.85, 0.72, 0.58), dirt=0.6))
    for i in range(6):
        for j in range(4):
            box(f'opp_w{i}{j}', (wx - 4 + i * 1.6, Y1 + 5.83, 0.8 + j * 2.6), (0.8, 0.05, 1.0), simple('opp_glass', (0.12, 0.14, 0.16), 0.2))
    # the bed along the left wall: wooden frame, mattress, a printed sheet, a pillow
    wood = pbr('dark_wood', 1.0)
    box('bed_frame', (X0 + 0.48, 2.2, 0.2), (0.95, 1.95, 0.4), wood, bevel=0.01)
    box('bed_head', (X0 + 0.48, Y1 - 0.04, 0.55), (0.95, 0.06, 0.9), wood, bevel=0.01)
    box('mattress', (X0 + 0.48, 2.18, 0.46), (0.9, 1.9, 0.14), fabric('mattress', (0.85, 0.82, 0.75)), bevel=0.04)
    sheet = fabric('sheet_new', (0.2, 0.42, 0.55)) if stage >= 2 else fabric('sheet_old', (0.55, 0.42, 0.38))
    box('sheet', (X0 + 0.48, 2.0, 0.54), (0.94, 1.45, 0.03), sheet, bevel=0.01)
    box('pillow', (X0 + 0.48, 2.95, 0.58), (0.6, 0.32, 0.12), fabric('pillow', (0.92, 0.9, 0.85)), bevel=0.05)
    # light: an old tube on the back wall (dim and cold before), a ceiling fan
    tube = box('tube', (0.75, Y1 - 0.05, 2.35), (0.9, 0.05, 0.05), emis('tube', (0.8, 0.92, 1.0), 6.0 if old else 3.0), bevel=0)
    box('tube_base', (0.75, Y1 - 0.02, 2.35), (1.0, 0.03, 0.08), simple('tube_base', (0.9, 0.9, 0.88)), bevel=0.003)
    tl = light('AREA', (0.75, Y1 - 0.25, 2.3), 30 if old else 12, (0.85, 0.93, 1.0), 0.9,
               rot=(math.radians(-80), 0, 0), name='tube_light')
    prop('ceiling_fan', (0.1, 0.9, H - 0.32), height=0.32)
    # a switchboard and a calendar so the walls are never bare
    box('switchbd', (X1 - 0.01, DOOR_Y - 0.75, 1.2), (0.02, 0.3, 0.18), simple('switch', (0.92, 0.9, 0.85)), bevel=0.004)
    box('calendar', (X0 + 0.02, 0.4, 1.6), (0.02, 0.4, 0.55), simple('cal', (0.95, 0.94, 0.9)), bevel=0)
    box('cal_top', (X0 + 0.03, 0.4, 1.83), (0.02, 0.4, 0.1), simple('cal_red', (0.8, 0.15, 0.12)), bevel=0)
    # the door
    rig = {'tube': tube, 'tube_light': tl}
    if old:
        # wet clothes on a sagging line right across the room, boxes and a bucket on the floor
        line_m = simple('line', (0.85, 0.85, 0.8), 0.6)
        wire('cline', sag((X0 + 0.1, 2.3, 2.05), (X1 - 0.1, 2.3, 2.05), 0.08), 0.005, line_m)
        rnd = random.Random(4); cx = X0 + 0.4; c = 0
        for kind, wid, L, col in (('towel', 0.5, 0.75, (0.85, 0.3, 0.3)), ('shirt', 0.42, 0.68, (0.9, 0.9, 0.88)),
                                  ('pants', 0.38, 0.95, (0.15, 0.2, 0.35)), ('saree', 0.7, 1.25, (0.95, 0.55, 0.1)),
                                  ('towel', 0.45, 0.7, (0.3, 0.6, 0.4))):
            span = wid * (1.6 if kind == 'shirt' else 1.0)
            cx += span / 2
            drop = 0.08 * 4 * ((cx - X0) / (X1 - X0)) * (1 - (cx - X0) / (X1 - X0))
            cloth(f'wet_cl{c}', (cx, 2.3, 2.05 - drop), wid, L, fabric(f'wet{c}', col), kind, seed=c)
            cx += span / 2 + 0.12; c += 1
        prop('cardboard_box_01', (0.9, 2.6, 0), 20, height=0.45)
        prop('cardboard_box_01', (1.25, 2.75, 0), -10, height=0.35)
        prop('wooden_bucket_01', (0.4, 2.85, 0), height=0.32)
        prop('vintage_suitcase', (-0.4, 0.0, 0), 80, height=0.2)
    if stage >= 1:
        rig['bench'] = bench(stage >= 6)
    if stage >= 2:
        rig['lights'] = string_lights()
        prop('ornate_mirror_01', (0.95, Y1 - 0.06, 0.95), 0, height=1.15)
        tl.data.energy = 6
    if stage >= 3:
        box('cleat', (X0 + 0.02, 1.15, 1.35), (0.03, 0.04, 0.16), simple('rack_steel', (0.75, 0.76, 0.78), 0.3, 1.0), bevel=0.004)
        wire('rope_down', [(X0 + 0.04, 1.15, 1.4), (X0 + 0.04, 1.15, H - 0.05), (-0.9, 2.0, H - 0.05)], 0.004, simple('rope', (0.85, 0.8, 0.65), 0.8))
        rig['rack'] = drying_rack(clothes=stage < 6)
    if stage >= 4:
        rig['table'] = fold_table()
    if stage >= 5:
        rig['shelf'] = shelf()
    if stage >= 6:
        box('rug', (0.15, 1.2, 0.005), (1.6, 1.1, 0.01), fabric('rug', (0.75, 0.3, 0.18)), bevel=0)
        prop('potted_plant_02', (-0.05, Y1 - 0.25, 0), height=0.7)
        prop('pachira_aquatica_01', (X0 + 0.3, 0.05, 0), height=1.0)
        prop('throw_pillows_01', (-0.2, 1.1, 0), 30, height=0.25)
        prop('throw_pillows_01', (0.55, 0.9, 0), -40, height=0.25)
    return rig


def bench(cushions=False):
    """A fold-down wall bench on the right wall: a plank on a hinge at the wall, two chain stays.
    Folded = standing up flat against the wall; open = level at seat height. Returns its hinge."""
    wood = pbr('fine_grained_wood', 0.8, tint=(0.95, 0.85, 0.7))
    hg = hinge('bench_hinge', (X1 - 0.02, 2.5, 0.45))
    seat = box('bench_seat', (-0.22, 0, -0.02), (0.44, 1.35, 0.045), wood, bevel=0.008); seat.parent = hg
    for i, dy in enumerate((-0.55, 0.55)):
        br = box(f'bench_br{i}', (-0.01, dy, -0.12), (0.02, 0.05, 0.24), simple('iron', (0.15, 0.15, 0.16), 0.4, 0.8), bevel=0.003)
        br.parent = hg
    # rail on the wall that the bench hangs from
    box('bench_rail', (X1 - 0.01, 2.5, 0.47), (0.02, 1.4, 0.06), wood, bevel=0.004)
    if cushions:
        for i, (dy, col) in enumerate(((-0.4, (0.9, 0.6, 0.15)), (0.35, (0.2, 0.45, 0.4)))):
            c = box(f'cush{i}', (-0.22, dy, 0.06), (0.4, 0.65, 0.09), fabric(f'cush{i}', col), bevel=0.035); c.parent = hg
        box('shoe_rack', (X1 - 0.2, 2.5, 0.08), (0.36, 1.2, 0.16), wood, bevel=0.005)
        for i in range(4):
            box(f'shoe{i}', (X1 - 0.22, 2.05 + i * 0.28, 0.2), (0.26, 0.11, 0.08), simple(f'shoe{i}', [(0.1, 0.1, 0.1), (0.8, 0.8, 0.82), (0.5, 0.3, 0.15), (0.2, 0.3, 0.6)][i], 0.5), bevel=0.03)
    hg.rotation_euler = (0, 0, 0)
    return hg


def string_lights():
    """Warm fairy lights in two sagging runs: along the top of the back wall and down over the bed.
    Returns the bulbs in order so a shot can switch them on one by one."""
    wire_m = simple('fl_wire', (0.1, 0.12, 0.1), 0.5)
    bulb = emis('fl_bulb', (1.0, 0.72, 0.35), 18.0)
    runs = [sag((X0 + 0.05, Y1 - 0.05, 2.55), (X1 - 0.05, Y1 - 0.05, 2.55), 0.18, 22),
            sag((X0 + 0.05, Y1 - 0.06, 2.5), (X0 + 0.05, 0.6, 2.5), 0.22, 16)]
    bulbs = []
    for r, pts in enumerate(runs):
        wire(f'fl_w{r}', pts, 0.004, wire_m)
        for i, p in enumerate(pts[1:-1]):
            bulbs.append(sph(f'fl_b{r}_{i}', (p[0], p[1], p[2] - 0.03), 0.022, bulb))
    for i, (x, y) in enumerate(((0.0, Y1 - 0.4), (X0 + 0.4, 1.6))):
        light('POINT', (x, y, 2.3), 35, (1.0, 0.7, 0.38), 0.6, name=f'fl_glow{i}')
    return bulbs


def drying_rack(clothes=True):
    """A ceiling pulley drying rack across the middle of the room: two steel rods, ropes up to ceiling pulleys and
    the clothes on it. Returns (rack empty, ropes) so a shot can raise it; rack z is the rods' height."""
    steel = simple('rack_steel', (0.75, 0.76, 0.78), 0.3, 1.0)
    rope_m = simple('rope', (0.85, 0.8, 0.65), 0.8)
    rk = hinge('rack', (0.1, 2.0, 2.55))
    for i, dy in enumerate((-0.12, 0.12)):
        r = cyl(f'rack_rod{i}', (0, dy, 0), 0.012, 2.2, steel, rot=(0, math.radians(90), 0)); r.parent = rk
    for i, dx in enumerate((-1.0, 1.0)):
        e = box(f'rack_end{i}', (dx, 0, 0), (0.04, 0.32, 0.04), steel, bevel=0.005); e.parent = rk
        cyl(f'pulley{i}', (0.1 + dx, 2.0, H - 0.04), 0.035, 0.025, steel, rot=(0, math.radians(90), 0))
    ropes = [cyl(f'rope{i}', (0.1 + dx, 2.0, (H + 2.55) / 2), 0.004, 1.0, rope_m) for i, dx in enumerate((-1.0, 1.0))]
    rnd = random.Random(9); cx = -0.85
    for c, (kind, wid, L, col) in enumerate(() if not clothes else (('shirt', 0.4, 0.62, (0.9, 0.9, 0.88)), ('towel', 0.45, 0.62, (0.85, 0.3, 0.3)),
                                            ('pants', 0.36, 0.8, (0.15, 0.2, 0.35)))):
        span = wid * (1.6 if kind == 'shirt' else 1.0); cx += span / 2
        for o in cloth(f'rack_cl{c}', (cx, -0.12 + 0.24 * (c % 2), 0), wid, L, fabric(f'rk{c}', col), kind, seed=c + 20):
            o.location = Vector(o.location) + Vector((0, 0, 0)); o.parent = rk
        cx += span / 2 + 0.15
    set_rack(rk, ropes, 2.55)
    return rk, ropes


def set_rack(rk, ropes, z, frame=None):
    rk.location.z = z
    if frame:
        rk.keyframe_insert('location', index=2, frame=frame)
    for r in ropes:
        L = H - 0.04 - z
        r.location.z = z + L / 2; r.scale = (1, 1, L)
        if frame:
            r.keyframe_insert('location', index=2, frame=frame); r.keyframe_insert('scale', index=2, frame=frame)


def fold_table():
    """A fold-down table on the back wall right of the window: hangs flat against the wall when shut, level when
    open, with a folding leg. Returns its hinge (rotation x: 90 deg = hanging down, 0 = open)."""
    wood = pbr('fine_grained_wood', 0.8, tint=(0.95, 0.85, 0.7))
    hg = hinge('table_hinge', (0.55, Y1 - 0.02, 0.75))
    top = box('table_top', (0, -0.3, 0.02), (0.9, 0.6, 0.035), wood, bevel=0.008); top.parent = hg
    leg = box('table_leg', (0.35, -0.55, -0.37), (0.04, 0.04, 0.74), wood, bevel=0.004); leg.parent = hg
    box('table_cleat', (0.55, Y1 - 0.01, 0.73), (0.95, 0.03, 0.06), wood, bevel=0.004)
    return hg


def shelf(broken_from=None, broken_to=None):
    """A plank shelf on the right wall above the bench, with books, a jug, a clock and a plant. Iron L brackets.
    Returns (pivot, items) so a shot can drop its far end (pivot at the front end)."""
    wood = pbr('fine_grained_wood', 0.8, tint=(0.9, 0.78, 0.62))
    iron = simple('iron', (0.15, 0.15, 0.16), 0.4, 0.8)
    pv = hinge('shelf_pivot', (X1 - 0.14, 1.9, 1.6))
    pl = box('shelf_plank', (0, 0.6, 0), (0.26, 1.25, 0.035), wood, bevel=0.005); pl.parent = pv
    items = []
    ox, oy, oz = pv.location
    for i in range(5):
        b = box(f'book{i}', (ox, oy + 0.15 + i * 0.07, oz + 0.14), (0.18, 0.05, 0.24),
                simple(f'book{i}', [(0.6, 0.1, 0.1), (0.1, 0.3, 0.55), (0.85, 0.7, 0.2), (0.15, 0.45, 0.25), (0.4, 0.2, 0.4)][i], 0.6), bevel=0.004)
        items.append(b)
    for nm, dy, h in (('jug_01', 0.75, 0.22), ('alarm_clock_01', 0.98, 0.12), ('potted_plant_04', 1.12, 0.3)):
        o = prop(nm, (ox, oy + dy, oz + 0.018), 0, height=h); items.append(o)
    brk = []
    for i, dy in enumerate((0.05, 1.15)):
        a = box(f'shelf_br{i}_v', (X1 - 0.02, 1.9 + dy, 1.5), (0.02, 0.04, 0.2), iron, bevel=0.002)
        b = box(f'shelf_br{i}_h', (X1 - 0.12, 1.9 + dy, 1.575), (0.2, 0.04, 0.02), iron, bevel=0.002)
        brk += [a, b]
    return pv, items, brk


def lights_on(bulbs, f0, f1):
    """Switch the fairy lights on one by one between f0 and f1 (each pops from off to bright)."""
    for i, b in enumerate(bulbs):
        f = int(f0 + (f1 - f0) * i / max(1, len(bulbs) - 1))
        key(b, 'scale', max(1, f - 1), (0.001, 0.001, 0.001)); key(b, 'scale', f + 2, (1, 1, 1))
    for nm in ('fl_glow0', 'fl_glow1'):
        o = bpy.data.objects.get(nm)
        if o:
            o.data.energy = 0; o.data.keyframe_insert('energy', frame=f0)
            o.data.energy = 35; o.data.keyframe_insert('energy', frame=f1)


def fill(target, strength=35, dist=1.0, side=1):
    """A soft light inside the room just in front of a face (face_fill sits 2.2 m out, behind this room's front wall)."""
    x, y, z = target
    o = light('AREA', (x + side * 0.45, y - dist, z + 0.3), strength, (1.0, 0.95, 0.88), 0.8)
    c = o.constraints.new('TRACK_TO'); e = bpy.data.objects.new('fill_t', None)
    bpy.context.collection.objects.link(e); e.location = target; c.target = e
    c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return o


def cam(n, a, b, ta, tb, lens=28):
    c, t = camera(lens)
    key(c, 'location', 1, a); key(c, 'location', n, b)
    key(t, 'location', 1, ta); key(t, 'location', n, tb)
    return c


# ------------------------------------------------------------------ shots

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()
    F = lambda u: max(1, int(n * u))

    if shot == 1:       # Vicky laughs in the doorway; Rohan sits on the bed in the foreground; wet clothes behind
        room(0); blue_door(ang=-80)
        r = who('rohan'); r.place((-0.95, 1.4), face=70); r.sit(1, n, seat=0.55, clip='wait')
        v = who('vicky'); v.place((X1 - 0.3, DOOR_Y), face=265); v.talk(1, n, gesture=0.55)
        r.look(F(0.05), F(0.3), (X1 - 0.3, DOOR_Y, 1.6))
        breeze(n, 3)
        cam(n, (-1.45, -0.35, 1.5), (-1.4, -0.25, 1.5), (0.2, 1.45, 1.05), (0.2, 1.45, 1.07), 18)
    elif shot == 2:     # three friends inside the tiny room, Rohan on the bed, the washing behind them
        room(0); blue_door(ang=-80)
        r = who('rohan'); r.place((-1.05, 1.8), face=90); r.sit(1, n, seat=0.55, clip='wait')
        v = who('vicky'); v.place((0.85, 1.15), face=-25); v.talk(1, n, gesture=0.4)
        s = who('sameer'); s.place((0.1, 0.75), face=15); s.idle(1, n, clip='talk_b', gesture=0.3)
        s.look(1, F(0.08), (-0.1, -0.45, 1.6))        # head up, towards us (the clip alone dips his head)
        p = who('priya'); p.place((0.5, 1.75), face=-10); p.idle(1, n)
        fill((0.1, 0.75, 1.6), dist=0.9)     # Sameer stands between us and the tube light: light his face
        breeze(n, 3)
        cam(n, (0.05, -0.5, 1.65), (0.0, -0.4, 1.6), (0.0, 1.6, 1.1), (-0.05, 1.6, 1.12), 18)
    elif shot == 3:     # "baithenge kahan?" Sameer spreads his arms over the bare floor
        room(0); blue_door(ang=-80)
        s = who('sameer'); s.place((0.15, 1.0), face=0); s.talk(1, n, gesture=0.9)
        s.look(1, F(0.08), (0.2, -0.4, 1.55))
        fill((0.15, 1.0, 1.6), dist=1.0)
        breeze(n, 3)
        cam(n, (0.25, -0.45, 0.9), (0.2, -0.3, 0.95), (0.15, 1.3, 1.25), (0.15, 1.2, 1.28), 22)
    elif shot == 4:     # "itna andhera": the old tube flickers, Priya looks up at it
        rig = room(0); blue_door(ang=-80)
        p = who('priya'); p.place((0.6, 1.9), face=10); p.idle(1, n)
        p.look(1, F(0.3), (0.75, Y1, 2.35))
        tl = rig['tube_light'].data
        for f, e in ((1, 30), (F(0.3), 30), (F(0.33), 2), (F(0.36), 30), (F(0.55), 30), (F(0.57), 0), (F(0.62), 0), (F(0.65), 28)):
            tl.energy = e; tl.keyframe_insert('energy', frame=f)
        em = rig['tube'].active_material.node_tree.nodes['Emission'].inputs['Strength']
        for f, e in ((1, 6), (F(0.3), 6), (F(0.33), 0.4), (F(0.36), 6), (F(0.55), 6), (F(0.57), 0), (F(0.62), 0), (F(0.65), 6)):
            em.default_value = e; em.keyframe_insert('default_value', frame=f)
        cam(n, (-0.3, 0.3, 1.2), (-0.15, 0.5, 1.25), (0.7, 2.6, 1.9), (0.7, 2.7, 2.0), 26)
    elif shot == 5:     # "geele kapde": Vicky ducks under the line of wet washing
        room(0); blue_door(ang=-80)
        v = who('vicky'); v.place((0.35, 1.95), face=-10); v.talk(1, n, gesture=0.6)   # complains to us, the wet washing
        v.look(1, F(0.08), (0.2, 0.2, 1.55))                                                     # hanging right behind his head
        fill((0.35, 1.95, 1.6), strength=25, dist=1.1)
        breeze(n, 6)
        cam(n, (0.2, 0.15, 1.5), (0.22, 0.4, 1.5), (0.35, 2.0, 1.45), (0.35, 2.0, 1.48), 26)
    elif shot == 6:     # "saat din baad aana": Rohan, standing, says it with a smile; Vicky at the door
        room(0); blue_door(ang=-80)
        r = who('rohan'); r.place((-0.1, 1.55), face=15); r.talk(1, n, gesture=0.4)
        v = who('vicky'); v.place((X1 - 0.3, DOOR_Y), face=265); v.idle(1, n)
        breeze(n, 3)
        cam(n, (-0.45, -0.45, 1.6), (-0.4, -0.3, 1.6), (0.45, 1.4, 1.35), (0.4, 1.4, 1.4), 20)
    elif shot == 7:     # day 1: the bench folds down from the wall
        rig = room(1); blue_door()
        hg = rig['bench']
        key(hg, 'rotation_euler', 1, (0, math.radians(90), 0)); key(hg, 'rotation_euler', F(0.25), (0, math.radians(90), 0))
        key(hg, 'rotation_euler', F(0.6), (0, 0, 0))
        r = who('rohan'); r.place((0.95, 1.5), face=95); r.idle(1, n, arms='')    # faces the bench and watches it come down; arms hang on the far side of his body (hands in front of the jeans read badly)
        r.look(F(0.1), F(0.4), (X1 - 0.2, 2.5, 0.7))
        cam(n, (-0.8, 2.95, 1.4), (-0.7, 2.8, 1.35), (1.2, 1.95, 0.8), (1.2, 1.95, 0.75), 22)
    elif shot == 8:     # four can sit: Rohan sits on the bench, shoes below
        room(1); blue_door()
        box('shoe_rack', (X1 - 0.2, 2.5, 0.08), (0.36, 1.2, 0.16), pbr('fine_grained_wood', 0.8, tint=(0.95, 0.85, 0.7)), bevel=0.005)
        r = who('rohan'); r.place((X1 - 0.3, 2.3), face=270); r.sit(1, n, seat=0.47, clip='wait')
        cam(n, (-0.3, 1.25, 1.0), (-0.15, 1.35, 1.0), (X1 - 0.3, 2.5, 0.7), (X1 - 0.3, 2.5, 0.72), 24)
    elif shot == 9:     # warm walls, and the fairy lights come on one by one
        rig = room(2); blue_door()
        lights_on(rig['lights'], F(0.15), F(0.8))
        r = who('rohan'); r.place((-0.2, 2.4), face=180); r.reach('R', 1, F(0.12), (-0.4, Y1 - 0.08, 2.4), back=F(0.25))
        cam(n, (0.6, -0.4, 1.4), (0.4, -0.2, 1.5), (-0.3, 2.6, 1.9), (-0.4, 2.6, 1.95), 22)
    elif shot == 10:    # the big mirror makes the room look twice as big
        room(2); blue_door()
        r = who('rohan'); r.place((0.55, 2.3), face=175); r.idle(1, n)
        cam(n, (-0.6, 0.2, 1.5), (-0.2, 0.35, 1.5), (0.8, Y1, 1.35), (0.9, Y1, 1.4), 22)
    elif shot == 11:    # the drying rack goes up to the ceiling with the clothes on it; Rohan pulls the rope
        rig = room(3); blue_door()
        rk, ropes = rig['rack']
        set_rack(rk, ropes, 1.75, 1); set_rack(rk, ropes, 1.75, F(0.15)); set_rack(rk, ropes, 2.55, F(0.75))
        r = who('rohan'); r.place((-1.25, 1.2), face=270); r.reach('R', 1, F(0.12), (X0 + 0.06, 1.15, 1.55), back=F(0.85))
        r.reach('L', F(0.1), F(0.2), (X0 + 0.06, 1.15, 1.75), back=F(0.85))
        cam(n, (0.9, -0.3, 1.35), (0.85, -0.2, 1.45), (-0.5, 1.8, 1.7), (-0.5, 1.8, 1.95), 18)
    elif shot == 12:    # the fold-down table opens from the back wall, the tea set goes on it
        rig = room(4); blue_door()
        hg = rig['table']
        key(hg, 'rotation_euler', 1, (math.radians(90), 0, 0)); key(hg, 'rotation_euler', F(0.2), (math.radians(90), 0, 0))
        key(hg, 'rotation_euler', F(0.55), (0, 0, 0))
        tea = prop('tea_set_01', (0.4, Y1 - 0.3, 0.79), 10, height=0.15)
        k = tuple(tea.scale)
        key(tea, 'scale', 1, (0.001,) * 3); key(tea, 'scale', F(0.6), (0.001,) * 3); key(tea, 'scale', F(0.68), k)
        r = who('rohan'); r.place((-0.2, 2.55), face=120); r.reach('L', F(0.1), F(0.25), (0.2, Y1 - 0.4, 0.5), back=F(0.55))
        cam(n, (1.0, 0.6, 1.3), (0.9, 0.8, 1.25), (0.3, 2.9, 0.8), (0.3, 2.9, 0.82), 22)
    elif shot == 13:    # night before the party: the shelf's far bracket gives way, books fall
        rig = room(4, night=True); blue_door()
        pv, items, brk = shelf()
        key(pv, 'rotation_euler', 1, (0, 0, 0)); key(pv, 'rotation_euler', F(0.4), (0, 0, 0))
        key(pv, 'rotation_euler', F(0.47), (math.radians(-28), 0, 0), interp='LINEAR')
        key(brk[2], 'rotation_euler', F(0.4), (0, 0, 0)); key(brk[2], 'rotation_euler', F(0.47), (math.radians(-40), 0, 0))
        key(brk[3], 'location', F(0.4), tuple(brk[3].location)); key(brk[3], 'location', F(0.55), (X1 - 0.2, 3.0, 0.05))
        for i, it in enumerate(items):
            x, y, z = it.location
            key(it, 'location', F(0.42), (x, y, z)); key(it, 'rotation_euler', F(0.42), (0, 0, 0))
            if i < 5 or i == 6:     # books and the clock slide off onto the bench and floor; jug and plant stay
                land = (x - 0.12 - 0.04 * i, y + 0.25 + 0.05 * i, 0.55 if i % 2 else 0.06)
                key(it, 'location', F(0.58 + i * 0.025), land, interp='LINEAR')
                key(it, 'rotation_euler', F(0.58 + i * 0.025), (math.radians(85), 0, math.radians(25 * i)))
            else:
                key(it, 'location', F(0.47), (x, y, z - 0.25 * (y - 1.9)))
        r = who('rohan'); r.place((-0.3, 2.7), face=95); r.idle(1, n); r.look(F(0.44), F(0.5), (X1, 2.6, 1.3))
        cam(n, (-1.25, 0.8, 1.5), (-1.15, 0.9, 1.45), (1.0, 2.5, 1.2), (1.05, 2.55, 1.15), 20)
    elif shot == 14:    # fixed: bigger iron brackets, the shelf straight and stronger
        room(5); blue_door()
        r = who('rohan'); r.place((1.0, 2.25), face=120); r.idle(1, n)    # in front of the table, not inside it
        r.look(F(0.1), F(0.35), (X1 - 0.08, 3.0, 1.52))
        cam(n, (-1.1, 1.1, 1.5), (-0.95, 1.2, 1.5), (1.3, 2.55, 1.4), (1.3, 2.6, 1.45), 22)
    elif shot == 15:    # day 7: the friends come back; the blue door opens and they stop on the threshold
        room(6); blue_door(open_from=F(0.1), open_to=F(0.45), ang=-85)
        v = who('vicky'); v.place((X1 + 0.85, DOOR_Y + 0.15), face=-90); v.idle(1, n); v.look(F(0.45), F(0.7), (0, 2.5, 1.2))
        p = who('priya'); p.place((X1 + 1.15, DOOR_Y + 0.45), face=-90); p.idle(1, n)
        cam(n, (-0.9, 2.4, 1.5), (-0.8, 2.2, 1.5), (X1, DOOR_Y, 1.3), (X1, DOOR_Y, 1.35), 24)
    elif shot == 16:    # the old blue door is the only thing they recognise
        room(6); blue_door(ang=-35)
        s = who('sameer'); s.place((X1 - 0.45, DOOR_Y + 0.15), face=-90); s.talk(1, n, gesture=0.6)
        s.look(1, F(0.3), (0.9, 0.5, 1.65))
        light('AREA', (0.4, -0.2, 1.6), 40, (1.0, 0.95, 0.9), 1.0, rot=(math.radians(80), 0, math.radians(-60)))
        cam(n, (0.2, -0.3, 1.35), (0.35, -0.2, 1.4), (X1 - 0.1, DOOR_Y, 1.2), (X1 - 0.2, DOOR_Y, 1.25), 26)
    elif shot == 17:    # the party, inside: everyone seated, cake on the table, lights glowing
        rig = room(6, night=True); blue_door(); shelf()
        lights_on(rig['lights'], 1, 2)
        prop('carrot_cake', (0.5, Y1 - 0.32, 0.79), height=0.14)
        prop('tea_set_01', (0.8, Y1 - 0.25, 0.79), 10, height=0.15)
        r = who('rohan'); r.place((X1 - 0.3, 2.2), face=270); r.sit(1, n, seat=0.52, clip='talk')
        v = who('vicky'); v.place((X1 - 0.3, 2.75), face=270); v.sit(1, n, seat=0.52, clip='wait', seed=1)
        prop('folding_wooden_stool', (0.55, 1.45, 0), 20, height=0.45)
        p = who('priya'); p.place((0.55, 1.45), face=150); p.sit(1, n, seat=0.45, clip='talk', seed=2)
        prop('plastic_monobloc_chair_01', (-0.45, 2.15, 0), 0, height=0.82)
        s = who('sameer'); s.place((-0.45, 2.15), face=90); s.sit(1, n, seat=0.44, clip='talk_b', seed=3)
        cam(n, (-1.3, -0.35, 1.6), (-1.15, -0.2, 1.55), (0.75, 2.3, 0.9), (0.75, 2.3, 0.92), 21)
    return None
