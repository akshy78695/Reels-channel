"""Chhat Ki Tapti Barsati Bani Luxury Studio
A young creative tenant turns a scorching hot tin-roof terrace room (barsati) into a
dream micro-studio on a ₹2500 budget using thermocol insulation, bamboo chick blinds,
upcycled vegetable crates, and cozy ambient lighting.
"""
import math, random
import bpy
from mathutils import Vector
from toon import *
from people import *
from city import *

RNG = random.Random(42)

# ------------------------------------------------------------------ sets & props

def barsati_exterior(rainy=False):
    """Terrace rooftop: weathered tiles, parapet wall, water tank, clothesline,
    and the corrugated tin-roof barsati shed with green door."""
    pbr('floor_tiles_06', meters=2.2, name='terrace_tiles')
    box('terrace_slab', (0, 0, -0.1), (14, 14, 0.2), pbr('floor_tiles_06', meters=2.2), outline=0)
    pbr('painted_plaster_wall', meters=2.0, tint=(0.82, 0.78, 0.72), name='parapet_tex')
    parapet_m = pbr('painted_plaster_wall', meters=2.0, tint=(0.82, 0.78, 0.72))
    box('para_back', (0, 6.8, 0.45), (14, 0.3, 0.9), parapet_m, outline=0)
    box('para_left', (-6.8, 0, 0.45), (0.3, 14, 0.9), parapet_m, outline=0)
    box('para_right', (6.8, 0, 0.45), (0.3, 14, 0.9), parapet_m, outline=0)
    box('para_front', (0, -6.8, 0.45), (14, 0.3, 0.9), parapet_m, outline=0)

    # Distant background buildings
    b1 = building((-12, 16), floors=5, bays=4, color='peach', seed=2, shops=False)
    b2 = building((8, 20), floors=7, bays=5, color='cream', seed=5, shops=False)

    # Rooftop water tank (black Sintex drum)
    cyl('water_tank', (-4.8, 4.2, 1.1), 0.75, 1.6, mat('tank_plastic', (0.1, 0.12, 0.13), rough=0.35), outline=0.01)
    cyl('tank_cap', (-4.8, 4.2, 1.95), 0.3, 0.12, mat('tank_cap_m', (0.15, 0.15, 0.18)), outline=0.005)

    # Barsati Shed Structure (x: -1.8 to 2.2, y: -0.5 to 3.5, z: 0 to 2.6)
    shed_wall_m = pbr('cracked_concrete_wall', meters=1.8, tint=(0.86, 0.82, 0.75), name='shed_wall')
    box('shed_front_l', (-1.2, -0.45, 1.25), (1.2, 0.25, 2.5), shed_wall_m, outline=0)
    box('shed_front_r', (1.7, -0.45, 1.25), (1.0, 0.25, 2.5), shed_wall_m, outline=0)
    box('shed_front_top', (0.3, -0.45, 2.3), (1.8, 0.25, 0.4), shed_wall_m, outline=0)
    box('shed_back', (0.2, 3.45, 1.25), (4.0, 0.25, 2.5), shed_wall_m, outline=0)
    box('shed_side_l', (-1.8, 1.5, 1.25), (0.25, 4.0, 2.5), shed_wall_m, outline=0)
    box('shed_side_r', (2.2, 1.5, 1.25), (0.25, 4.0, 2.5), shed_wall_m, outline=0)

    # Slanted corrugated tin roof
    tin_m = mat('tin_roof', (0.52, 0.55, 0.58), rough=0.3, metal=0.85)
    box('tin_roof', (0.2, 1.5, 2.62), (4.5, 4.6, 0.06), tin_m, rot=(math.radians(-6), 0, 0), outline=0.01)

    # Green wooden door (partly open or closed)
    door_m = mat('green_door', (0.16, 0.42, 0.26), rough=0.55)
    frame_m = mat('door_frame', (0.3, 0.25, 0.2))
    box('door_frame_l', (-0.55, -0.48, 1.05), (0.1, 0.3, 2.1), frame_m, outline=0)
    box('door_frame_r', (0.65, -0.48, 1.05), (0.1, 0.3, 2.1), frame_m, outline=0)
    box('door_frame_t', (0.05, -0.48, 2.12), (1.3, 0.3, 0.1), frame_m, outline=0)
    d = box('door_leaf', (0.05, -0.46, 1.05), (1.1, 0.05, 2.05), door_m, bevel=0.01, outline=0.008)

    # Clothesline on terrace
    wire('line', [(-3.5, 1.0, 1.6), (-3.5, -3.0, 1.6)], 0.004, mat('cord', (0.8, 0.8, 0.85)))
    cyl('post1', (-3.5, 1.0, 0.9), 0.03, 1.8, mat('post_iron', (0.25, 0.25, 0.28), metal=0.8))
    cyl('post2', (-3.5, -3.0, 0.9), 0.03, 1.8, mat('post_iron', (0.25, 0.25, 0.28), metal=0.8))
    cloth('towel1', (-3.5, 0.0, 1.6), 0.6, 0.9, fabric('towel_c', (0.85, 0.4, 0.25)), kind='towel', face=90)
    cloth('shirt1', (-3.5, -1.5, 1.6), 0.7, 0.8, fabric('shirt_c', (0.2, 0.4, 0.7)), kind='shirt', face=90)

    # Potted plants
    prop('potted_plant_01', (1.4, -0.9, 0.0), height=0.7)
    prop('potted_plant_02', (-1.1, -0.9, 0.0), height=0.55)
    return d


def barsati_interior(state='before'):
    """Inside the 3.6m x 3.6m room.
    'before': dingy, raw walls, naked bulb, exposed tin roof, dust boxes.
    'hot_roof': raw tin roof heat focus.
    'insulate': thermocol sheets and hessian cloth under the rafters.
    'damp_wall': peeling moisture-stained plaster.
    'walls': bamboo chick and warm wallpaper on the wall.
    'crates_raw': loose raw crates brought into the room.
    'after': fully transformed studio with crates desk, fairy lights, books, cozy mattress."""
    # Floor
    fl_mat = pbr('concrete_floor_02', meters=1.8) if state in ('before', 'hot_roof', 'insulate', 'damp_wall') else pbr('wood_floor', meters=2.0)
    box('in_floor', (0, 0, -0.05), (3.8, 3.8, 0.1), fl_mat, outline=0)

    # Walls
    wall_m = pbr('cracked_concrete_wall', meters=2.0, tint=(0.85, 0.82, 0.76))
    if state in ('walls', 'crates_raw', 'after', 'storm_inside'):
        wall_m = pbr('painted_plaster_wall', meters=2.0, tint=(0.94, 0.92, 0.87))
    box('in_back_wall', (0, 1.85, 1.3), (3.8, 0.15, 2.6), wall_m, outline=0)
    box('in_left_wall', (-1.85, 0, 1.3), (0.15, 3.8, 2.6), wall_m, outline=0)
    box('in_right_wall', (1.85, 0, 1.3), (0.15, 3.8, 2.6), wall_m, outline=0)

    # Window on right wall looking outside
    box('window_frame', (1.84, 0.4, 1.45), (0.18, 1.1, 1.1), mat('win_frame', (0.3, 0.22, 0.15)), outline=0)
    plane('window_glass', (1.84, 0.4, 1.45), (1.0, 1.0), mat('glass', (0.4, 0.5, 0.6), rough=0.1, emit=0.1),
          rot=(0, math.radians(90), 0))

    # Tin ceiling
    tin_m = mat('in_tin', (0.5, 0.53, 0.56), rough=0.35, metal=0.8)
    box('in_tin_ceil', (0, 0, 2.58), (3.9, 3.9, 0.04), tin_m, rot=(math.radians(-4), 0, 0), outline=0)

    # State specific dressings
    if state in ('before', 'hot_roof'):
        wire('bulb_wire', [(0, 0, 2.55), (0, 0, 1.85)], 0.004, mat('bwire', (0.1, 0.1, 0.1)))
        cyl('bulb_holder', (0, 0, 1.84), 0.025, 0.05, mat('bholder', (0.2, 0.2, 0.2)), outline=0)
        sph('naked_bulb', (0, 0, 1.78), 0.04, emis('bare_bulb', (1.0, 0.95, 0.85), 12.0), outline=0)
        light('POINT', (0, 0, 1.72), 180, (1.0, 0.95, 0.88), 0.25)
        prop('cardboard_box_01', (-0.9, 0.8, 0.0), height=0.6, rot_z=15)
        prop('folding_wooden_stool', (0.8, 0.6, 0.0), height=0.55, rot_z=-20)

    elif state == 'insulate':
        panel_m = mat('thermocol', (0.96, 0.96, 0.95), rough=0.8)
        jute_m = mat('jute', (0.68, 0.55, 0.38), rough=0.9)
        for i in range(3):
            y_pos = -1.0 + i * 1.05
            box(f'thermo_{i}', (0, y_pos, 2.45), (3.4, 0.95, 0.04), panel_m, rot=(math.radians(-4), 0, 0), outline=0.005)
            box(f'jute_band_{i}', (0, y_pos, 2.41), (3.5, 0.25, 0.02), jute_m, rot=(math.radians(-4), 0, 0), outline=0)
        light('POINT', (0, 0, 2.1), 140, (1.0, 0.9, 0.8), 0.5)

    elif state == 'damp_wall':
        # Damp peeling wall patch
        box('seelan_patch', (-1.82, 0.2, 1.1), (0.02, 1.6, 1.4), mat('damp_stain', (0.35, 0.32, 0.28), rough=0.9), outline=0)
        light('POINT', (0, 0, 1.8), 120, (0.9, 0.85, 0.75), 0.4)

    elif state == 'walls':
        chick_m = stripes('chick_blind', (0.75, 0.6, 0.4), (0.45, 0.35, 0.2), scale=32.0, axis='Z')
        box('bamboo_chick', (-1.78, 0.2, 1.35), (0.03, 1.6, 1.9), chick_m, outline=0.005)
        box('wall_brick_paper', (0.2, 1.83, 1.3), (1.8, 0.02, 2.4), pbr('red_brick', meters=1.5), outline=0)
        light('POINT', (0, 0, 2.1), 160, (1.0, 0.88, 0.75), 0.5)

    elif state == 'crates_raw':
        # Loose vegetable crates on floor before assembly
        prop('wooden_crate_01', (0.2, 0.4, 0.0), rot_z=15, height=0.42)
        prop('wooden_crate_02', (0.8, 0.3, 0.0), rot_z=-30, height=0.45)
        prop('wooden_crate_01', (0.5, 1.0, 0.0), rot_z=60, height=0.42)
        light('POINT', (0, 0, 2.1), 160, (1.0, 0.9, 0.8), 0.5)

    elif state in ('after', 'storm_inside'):
        panel_m = mat('thermocol_fin', (0.95, 0.94, 0.92), rough=0.8)
        box('fin_ceil', (0, 0, 2.45), (3.6, 3.6, 0.04), panel_m, rot=(math.radians(-4), 0, 0), outline=0)
        chick_m = stripes('chick_fin', (0.75, 0.6, 0.4), (0.45, 0.35, 0.2), scale=32.0, axis='Z')
        box('bamboo_chick', (-1.78, 0.2, 1.35), (0.03, 1.6, 1.9), chick_m, outline=0.005)

        # Fruit crate desk & modular bookshelf
        prop('wooden_crate_01', (0.85, 1.3, 0.0), rot_z=90, height=0.42)
        prop('wooden_crate_01', (0.85, 1.3, 0.42), rot_z=90, height=0.42)
        prop('wooden_crate_02', (1.4, 1.3, 0.0), rot_z=0, height=0.45)
        prop('wooden_crate_02', (1.4, 1.3, 0.45), rot_z=0, height=0.45)
        box('crate_desk_top', (0.9, 1.25, 0.88), (1.6, 0.65, 0.04), mat('pine_top', (0.78, 0.62, 0.45), rough=0.4), outline=0.005)
        prop('book_encyclopedia_set_01', (1.4, 1.25, 0.9), height=0.22)
        prop('desk_lamp_arm_01', (0.35, 1.25, 0.9), height=0.45, rot_z=45)

        # Low bed / seating: pallet base, mattress, cushions
        box('pallet_base', (-0.75, 0.6, 0.1), (1.5, 1.9, 0.2), mat('pallet_wood', (0.65, 0.5, 0.35)), outline=0.006)
        box('mattress', (-0.75, 0.6, 0.28), (1.4, 1.8, 0.16), mat('bedsheet_khadi', (0.92, 0.9, 0.85)), outline=0.005)
        prop('throw_pillows_01', (-0.75, 1.35, 0.36), height=0.35)

        # Potted plants
        prop('potted_plant_02', (-1.4, 1.4, 0.0), height=0.6)

        # Fairy string lights
        light_strip_col = emis('fairy_glow', (1.0, 0.78, 0.4), 8.0)
        for k in range(12):
            sph(f'fairy_{k}', (-1.4 + k * 0.26, 1.78, 2.05 + 0.06 * math.sin(k * 0.9)), 0.022, light_strip_col, outline=0)

        # Warm cozy ambient lights
        light('POINT', (0.35, 1.15, 1.25), 110, (1.0, 0.82, 0.55), 0.35)
        light('POINT', (-0.5, 0.5, 1.8), 90, (1.0, 0.78, 0.45), 0.6)


def rain_storm(n_drops=600, area=((-5, 5), (-4, 4)), top=5.5):
    """Simulate heavy rain drops for exterior storm shots."""
    m = emis('storm_drop', (0.75, 0.85, 0.98), 1.6)
    drops = []
    for i in range(n_drops):
        x = RNG.uniform(*area[0]); y = RNG.uniform(*area[1]); z0 = RNG.uniform(0.1, top)
        drops.append((cyl(f'rain_{i}', (x, y, z0), 0.004, 0.3, m, verts=4, outline=0), z0))

    def step(f):
        for d, z0 in drops:
            d.location.z = (z0 - f * 0.35) % top
    return step


# ------------------------------------------------------------------ shots

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()

    # -------------------------------------------------------------- Shot 1: The Hook
    # Rooftop exterior: Kabir looks anxious outside the rusty barsati shed while Rahul points and laughs.
    if shot == 1:
        sky('day')
        barsati_exterior()
        p1 = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p2 = person('rahul', look='man_young', clothes=['male_casualsuit01', 'shoes02'], hair='short02', height=0.55, tone='wheatish')
        p1.place((0.2, -1.8), face=15)
        p2.place((1.4, -1.6), face=-45)
        p1.idle(1, n, clip='talk_b')
        p2.talk(1, n, gesture=0.35)
        face_fill((0.2, -1.8, 1.6), strength=70)
        face_fill((1.4, -1.6, 1.65), strength=70)

        cam, tgt = camera(32)
        key(cam, 'location', 1, (0.8, -4.5, 1.55)); key(cam, 'location', n, (0.75, -3.4, 1.5))
        tgt.location = (0.7, -1.7, 1.35)
        return None

    # -------------------------------------------------------------- Shot 2: The Mockery
    # Inside dingy shed: Rahul mocks the heat ("tandoor"), Kabir wipes sweat.
    if shot == 2:
        world((0.4, 0.38, 0.35), 0.6)
        barsati_interior('before')
        p1 = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p2 = person('rahul', look='man_young', clothes=['male_casualsuit01', 'shoes02'], hair='short02', height=0.55, tone='wheatish')
        p1.place((-0.45, 0.2), face=30)
        p2.place((0.6, 0.4), face=-35)
        p1.idle(1, n, clip='wait')
        p2.talk(1, n, gesture=0.4)
        face_fill((-0.45, 0.2, 1.55), strength=65)
        face_fill((0.6, 0.4, 1.6), strength=65)

        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.1, -1.6, 1.45)); key(cam, 'location', n, (0.1, -1.2, 1.42))
        tgt.location = (0.1, 0.3, 1.25)
        return None

    # -------------------------------------------------------------- Shot 3: Determination
    # Kabir sets down his bag, rolls up sleeves, gazes at the space with resolute body language.
    if shot == 3:
        world((0.4, 0.38, 0.35), 0.6)
        barsati_interior('before')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.0, 0.1), face=15)
        p.idle(1, n, clip='talk')
        face_fill((0.0, 0.1, 1.55), strength=75)

        cam, tgt = camera(35)
        key(cam, 'location', 1, (0.0, -1.8, 1.45)); key(cam, 'location', n, (0.0, -1.15, 1.48))
        tgt.location = (0.0, 0.1, 1.4)
        return None

    # -------------------------------------------------------------- Shot 4: The Heat Problem
    # Close upward angle on the blazing hot corrugated tin roof; Kabir shields his eyes.
    if shot == 4:
        world((0.5, 0.45, 0.4), 0.7)
        barsati_interior('hot_roof')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.0, 0.3), face=0)
        p.look(1, int(n * 0.7), (0.0, 0.8, 2.5))
        p.idle(1, n, clip='wait')
        face_fill((0.0, 0.3, 1.55), strength=70)

        cam, tgt = camera(26)
        key(cam, 'location', 1, (0.0, -1.3, 1.1)); key(cam, 'location', n, (0.0, -1.0, 1.35))
        key(tgt, 'location', 1, (0.0, 0.6, 2.1)); key(tgt, 'location', n, (0.0, 0.8, 2.4))
        return None

    # -------------------------------------------------------------- Shot 5: Fix 1 - Ceiling Insulation
    # Kabir installs thermocol sheets and hessian cloth under the hot corrugated tin roof.
    if shot == 5:
        world((0.35, 0.35, 0.38), 0.5)
        barsati_interior('insulate')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.15, 0.4), face=180)
        p.reach('R', int(n * 0.15), int(n * 0.45), (0.2, 0.7, 1.9), back=int(n * 0.85))
        p.look(1, int(n * 0.7), (0.1, 0.8, 2.4))
        p.idle(1, n, clip='wait')
        face_fill((0.15, 0.4, 1.55), strength=60)

        cam, tgt = camera(28)
        key(cam, 'location', 1, (0.2, -1.4, 1.2)); key(cam, 'location', n, (0.1, -1.1, 1.45))
        key(tgt, 'location', 1, (0.15, 0.5, 1.7)); key(tgt, 'location', n, (0.1, 0.6, 2.0))
        return None

    # -------------------------------------------------------------- Shot 6: Damp Wall Problem
    # Kabir inspecting the peeling, moisture-stained damaged plaster wall with a sigh.
    if shot == 6:
        world((0.35, 0.35, 0.38), 0.5)
        barsati_interior('damp_wall')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((-0.6, 0.2), face=-80)
        p.idle(1, n, clip='talk_b')
        face_fill((-0.6, 0.2, 1.55), strength=70)

        cam, tgt = camera(32)
        key(cam, 'location', 1, (0.5, -1.0, 1.35)); key(cam, 'location', n, (0.2, -0.8, 1.35))
        tgt.location = (-0.8, 0.2, 1.3)
        return None

    # -------------------------------------------------------------- Shot 7: Fix 2 - Bamboo Chick & Wallpaper
    # Unrolling bamboo chick blind and applying textured wallpaper on peeling wall.
    if shot == 7:
        world((0.35, 0.35, 0.38), 0.5)
        barsati_interior('walls')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((-0.8, 0.3), face=-70)
        p.reach('L', int(n * 0.2), int(n * 0.5), (-1.4, 0.3, 1.4), back=int(n * 0.9))
        p.idle(1, n, clip='wait')
        face_fill((-0.8, 0.3, 1.55), strength=70)

        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.6, -1.2, 1.35)); key(cam, 'location', n, (0.3, -0.9, 1.35))
        tgt.location = (-0.9, 0.3, 1.3)
        return None

    # -------------------------------------------------------------- Shot 8: Raw Crates Arrival
    # Mandi wooden crates: Kabir brings in stacks of raw fruit crates from the sabzi mandi.
    if shot == 8:
        world((0.35, 0.35, 0.38), 0.5)
        barsati_interior('crates_raw')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.0, -0.8), face=180)
        p.walk(1, int(n * 0.7), (0.0, 0.1))
        p.idle(int(n * 0.7), n, clip='wait')
        face_fill((0.0, 0.1, 1.55), strength=70)

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-0.4, -2.0, 1.35)); key(cam, 'location', n, (-0.2, -1.5, 1.3))
        tgt.location = (0.2, 0.4, 0.8)
        return None

    # -------------------------------------------------------------- Shot 9: Fix 3 - Upcycled Desk & Bookshelf
    # Stacking vegetable wooden crates to build desk and modular bookshelf.
    if shot == 9:
        world((0.35, 0.35, 0.38), 0.5)
        barsati_interior('after')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.2, 0.8), face=80)
        p.reach('R', int(n * 0.15), int(n * 0.45), (0.7, 1.2, 0.95), back=int(n * 0.85))
        p.idle(1, n, clip='wait')
        face_fill((0.2, 0.8, 1.55), strength=70)

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-0.6, -0.4, 1.25)); key(cam, 'location', n, (-0.3, -0.2, 1.15))
        tgt.location = (0.7, 1.1, 0.85)
        return None

    # -------------------------------------------------------------- Shot 10: Fix 4 - Pallet Bed & Khadi
    # Low pallet bed with neat cream mattress, colorful cushions. Kabir relaxes admiring the space.
    if shot == 10:
        world((0.35, 0.35, 0.38), 0.5)
        barsati_interior('after')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((-0.75, 0.6), face=0)
        p.sit(1, n, seat=0.36, clip='wait')
        face_fill((-0.75, 0.6, 1.15), strength=75)

        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.4, -1.2, 1.15)); key(cam, 'location', n, (0.2, -0.85, 1.05))
        tgt.location = (-0.6, 0.6, 0.85)
        return None

    # -------------------------------------------------------------- Shot 11: Fix 5 - Warm Lighting & Plants
    # Fairy lights glow along the wall, soft desk lamp on, plants in corner.
    if shot == 11:
        world((0.15, 0.15, 0.2), 0.25)
        barsati_interior('after')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.2, 0.6), face=-25)
        p.idle(1, n, clip='talk_b')
        face_fill((0.2, 0.6, 1.55), strength=60)

        cam, tgt = camera(28)
        key(cam, 'location', 1, (-0.2, -1.4, 1.35)); key(cam, 'location', n, (-0.1, -1.0, 1.3))
        tgt.location = (0.2, 0.7, 1.25)
        return None

    # -------------------------------------------------------------- Shot 12: The Threat - Night Storm
    # Exterior terrace: sudden massive rainstorm lashes the roof! Lightning flickers.
    if shot == 12:
        world((0.08, 0.1, 0.16), 0.3)
        barsati_exterior(rainy=True)
        lt = light('POINT', (0, 0, 6.0), 30, (0.7, 0.85, 1.0), 1.0)
        key(lt.data, 'energy', 1, 40)
        key(lt.data, 'energy', int(n * 0.3), 450)
        key(lt.data, 'energy', int(n * 0.35), 60)
        key(lt.data, 'energy', int(n * 0.65), 550)
        key(lt.data, 'energy', int(n * 0.72), 50)

        step = rain_storm(550, area=((-5, 5), (-5, 5)), top=6.0)
        cam, tgt = camera(30)
        key(cam, 'location', 1, (1.8, -5.2, 2.2)); key(cam, 'location', n, (1.4, -4.2, 1.9))
        tgt.location = (0.3, -0.4, 1.4)
        return step

    # -------------------------------------------------------------- Shot 13: Re-hook
    # Inside: Kabir looks up tensely at the drumming roof. "Rukiye, asli twist abhi baaki hai!"
    if shot == 13:
        world((0.1, 0.1, 0.15), 0.25)
        barsati_interior('storm_inside')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.0, 0.4), face=20)
        p.look(1, int(n * 0.5), (0.2, 0.8, 2.5))
        p.idle(1, n, clip='wait')
        face_fill((0.0, 0.4, 1.55), strength=70)

        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.2, -1.2, 1.35)); key(cam, 'location', n, (-0.1, -0.85, 1.45))
        tgt.location = (0.0, 0.4, 1.45)
        return None

    # -------------------------------------------------------------- Shot 14: Cozy Payoff
    # Zero leak! Ambient warm room, rain pitter-patters outside window, Kabir sips chai at desk.
    if shot == 14:
        world((0.12, 0.14, 0.2), 0.25)
        barsati_interior('after')
        cyl('chai_glass', (0.55, 1.2, 0.95), 0.035, 0.09, mat('glass_chai', (0.85, 0.7, 0.5), rough=0.2), outline=0.003)
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.55, 0.8), face=35)
        p.sit(1, n, seat=0.45, clip='talk')
        face_fill((0.55, 0.8, 1.25), strength=80)

        cam, tgt = camera(28)
        key(cam, 'location', 1, (-0.6, -0.6, 1.2)); key(cam, 'location', n, (-0.35, -0.3, 1.15))
        tgt.location = (0.55, 1.0, 1.05)
        return None

    # -------------------------------------------------------------- Shot 15: Morning Reveal
    # Sunny morning: Rahul arrives on terrace holding his bike helmet, stops stunned at the green door.
    if shot == 15:
        sky('day')
        d = barsati_exterior()
        d.rotation_euler.z = math.radians(45)
        p = person('rahul', look='man_young', clothes=['male_casualsuit01', 'shoes02'], hair='short02', height=0.55, tone='wheatish')
        p.place((0.4, -2.8), face=180)
        p.walk(1, int(n * 0.7), (0.4, -1.3))
        p.idle(int(n * 0.7), n, clip='wait')
        face_fill((0.4, -1.3, 1.65), strength=70)

        cam, tgt = camera(30)
        key(cam, 'location', 1, (1.2, -4.2, 1.6)); key(cam, 'location', n, (0.9, -3.2, 1.55))
        tgt.location = (0.4, -1.1, 1.35)
        return None

    # -------------------------------------------------------------- Shot 16: Rahul Stunned
    # Inside studio: Rahul stands wide-eyed, jaw dropped, shaking Kabir's hand.
    if shot == 16:
        world((0.4, 0.4, 0.42), 0.55)
        barsati_interior('after')
        p1 = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p2 = person('rahul', look='man_young', clothes=['male_casualsuit01', 'shoes02'], hair='short02', height=0.55, tone='wheatish')
        p1.place((0.2, 0.6), face=-40)
        p2.place((-0.45, 0.4), face=45)
        p1.idle(1, n, clip='talk')
        p2.talk(1, n, gesture=0.45)
        face_fill((0.2, 0.6, 1.55), strength=75)
        face_fill((-0.45, 0.4, 1.65), strength=75)

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-0.1, -1.3, 1.4)); key(cam, 'location', n, (-0.1, -0.95, 1.35))
        tgt.location = (-0.1, 0.5, 1.3)
        return None

    # -------------------------------------------------------------- Shot 17: Follow Ask (Part 2 Hook)
    # Kabir gets phone notification/call from landlord threatening rent hike. He raises an eyebrow.
    if shot == 17:
        world((0.4, 0.4, 0.42), 0.55)
        barsati_interior('after')
        p = person('kabir', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish')
        p.place((0.1, 0.5), face=10)
        p.idle(1, n, clip='talk_b')
        face_fill((0.1, 0.5, 1.55), strength=80)

        cam, tgt = camera(35)
        key(cam, 'location', 1, (0.1, -1.2, 1.45)); key(cam, 'location', n, (0.1, -0.85, 1.5))
        tgt.location = (0.1, 0.5, 1.45)
        return None

    return None
