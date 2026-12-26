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
        sph('naked_bulb', (0, 0, 1.78), 0.04, emis('bare_bulb', (1.0, 0.95, 0.85), 5.0), outline=0)
        light('POINT', (0.4, 0.2, 1.85), 30, (1.0, 0.93, 0.82), 0.6)
        prop('cardboard_box_01', (-0.9, 0.8, 0.0), height=0.6, rot_z=15)
        prop('folding_wooden_stool', (0.8, 0.6, 0.0), height=0.55, rot_z=-20)

    elif state == 'insulate':
        panel_m = mat('thermocol', (0.96, 0.96, 0.95), rough=0.8)
        jute_m = mat('jute', (0.68, 0.55, 0.38), rough=0.9)
        for i in range(3):
            y_pos = -1.0 + i * 1.05
            box(f'thermo_{i}', (0, y_pos, 2.45), (3.4, 0.95, 0.04), panel_m, rot=(math.radians(-4), 0, 0), outline=0.005)
            box(f'jute_band_{i}', (0, y_pos, 2.41), (3.5, 0.25, 0.02), jute_m, rot=(math.radians(-4), 0, 0), outline=0)
        light('POINT', (-0.6, -0.4, 1.6), 40, (1.0, 0.9, 0.8), 0.8)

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
        light('POINT', (0, 0.3, 2.1), 70, (1.0, 0.9, 0.8), 0.8)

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
        box('pallet_base', (-1.1, 0.75, 0.1), (1.0, 1.9, 0.2), mat('pallet_wood', (0.65, 0.5, 0.35)), outline=0.006)
        box('mattress', (-1.1, 0.75, 0.28), (0.92, 1.8, 0.16), fabric('bedsheet_khadi', (0.72, 0.58, 0.4)), outline=0.005)
        prop('throw_pillows_01', (-1.1, 1.45, 0.36), height=0.35)

        # Potted plants
        prop('potted_plant_02', (-1.4, 1.4, 0.0), height=0.6)

        # Fairy string lights
        light_strip_col = emis('fairy_glow', (1.0, 0.78, 0.4), 8.0)
        for k in range(12):
            sph(f'fairy_{k}', (-1.4 + k * 0.26, 1.78, 2.05 + 0.06 * math.sin(k * 0.9)), 0.022, light_strip_col, outline=0)

        # Warm cozy ambient lights
        light('POINT', (0.35, 1.15, 1.25), 45, (1.0, 0.82, 0.55), 0.35)
        light('POINT', (-0.6, 0.2, 1.9), 40, (1.0, 0.78, 0.45), 0.8)


def rain_storm(n_drops=600, area=((-5, 5), (-4, 4)), top=5.5):
    """Simulate heavy rain drops for exterior storm shots."""
    m = emis('storm_drop', (0.75, 0.85, 0.98), 0.7)
    drops = []
    for i in range(n_drops):
        x = RNG.uniform(*area[0]); y = RNG.uniform(*area[1]); z0 = RNG.uniform(0.1, top)
        drops.append((cyl(f'rain_{i}', (x, y, z0), 0.0025, 0.3, m, verts=4, outline=0), z0))

    def step(f):
        for d, z0 in drops:
            d.location.z = (z0 - f * 0.35) % top
    return step


# ------------------------------------------------------------------ people and camera

CAST = {
    'kabir': dict(look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', height=0.5, tone='wheatish'),
    # Rahul wears a light red striped shirt so the two friends never look alike (two blue tops read as one person)
    'rahul': dict(look='man_young', clothes=['male_casualsuit03', 'shoes02'], hair='short02', height=0.55, tone='wheatish',
                  colors={'male_casualsuit03': (2.3, 2.1, 2.0)}),
}


def who(name):
    return person(name, **CAST[name])


def cam(n, a, b, ta, tb, lens=28):
    c, t = camera(lens)
    key(c, 'location', 1, a); key(c, 'location', n, b)
    key(t, 'location', 1, ta); key(t, 'location', n, tb)
    return c


# ------------------------------------------------------------------ shots
# Benchmark rules kept here: standing people use talk / talk_b or arms='' (never 'wait', whose hands rest in front of
# the jeans or go in pockets); everyone faces the camera at least three quarters; framing knees-up or waist-up, never
# from behind or from above; no lamp closer than a metre to a face.

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()
    F = lambda u: max(1, int(n * u))

    if shot == 1:       # the hook: the two friends on the roof in front of the tin-roof barsati
        sky('day')
        barsati_exterior()
        k = who('kabir'); k.place((-0.1, -1.7), face=-15); k.idle(1, n, clip='talk_b')
        r = who('rahul'); r.place((0.9, -1.95), face=-35); r.talk(1, n, gesture=0.45)
        r.look(1, F(0.1), (-0.1, -1.7, 1.6))
        face_fill((-0.1, -1.7, 1.6), strength=50); face_fill((0.9, -1.95, 1.65), strength=50, side=1)
        cam(n, (0.25, -4.4, 1.5), (0.3, -3.8, 1.5), (0.4, -1.7, 1.3), (0.4, -1.7, 1.35), 30)
    elif shot == 2:     # inside the hot shed: Rahul laughs "ye kamra nahi tandoor hai"
        world((0.4, 0.38, 0.35), 0.5)
        barsati_interior('before')
        k = who('kabir'); k.place((-0.55, 0.45), face=20); k.idle(1, n, arms='')
        r = who('rahul'); r.place((0.55, 0.25), face=-30); r.talk(1, n, gesture=0.7)
        k.look(1, F(0.1), (0.55, 0.25, 1.6))
        face_fill((-0.55, 0.45, 1.55), strength=40); face_fill((0.55, 0.25, 1.6), strength=40, side=1)
        cam(n, (0.0, -1.75, 1.45), (0.0, -1.5, 1.45), (0.0, 0.35, 1.2), (0.0, 0.35, 1.22), 24)
    elif shot == 3:     # Kabir: Rs 2,500 and seven days
        world((0.4, 0.38, 0.35), 0.5)
        barsati_interior('before')
        k = who('kabir'); k.place((0.0, 0.3), face=10); k.idle(1, n, clip='talk')
        face_fill((0.0, 0.3, 1.55), strength=45)
        cam(n, (0.25, -1.4, 1.5), (0.2, -1.15, 1.5), (0.0, 0.3, 1.35), (0.0, 0.3, 1.38), 30)
    elif shot == 5:     # thermocol and jute under the tin: Kabir looks up at the new ceiling, then at us
        world((0.35, 0.35, 0.38), 0.45)
        barsati_interior('insulate')
        k = who('kabir'); k.place((0.0, 0.5), face=-5); k.idle(1, n, clip='talk', arms='')    # 'wait' turned his back to us by the end
        k.look(F(0.05), F(0.4), (0.1, -0.3, 2.45))     # up at the new ceiling in front of him, so his face stays to us
        k.look(F(0.75), n, (0.3, -1.0, 1.6))           # then back to us
        face_fill((0.0, 0.5, 1.55), strength=45)
        cam(n, (0.3, -1.05, 1.15), (0.25, -0.85, 1.2), (0.05, 0.55, 1.7), (0.05, 0.55, 1.72), 22)
    elif shot == 8:     # free fruit crates from the sabzi mandi, stacked beside him
        world((0.35, 0.35, 0.38), 0.45)
        barsati_interior('crates_raw')
        k = who('kabir'); k.place((-0.45, 0.6), face=10); k.idle(1, n, clip='talk')     # talk_b rests his hands on the jeans
        face_fill((-0.45, 0.6, 1.55), strength=45)
        cam(n, (0.15, -1.45, 1.35), (0.1, -1.2, 1.3), (0.0, 0.6, 1.0), (0.0, 0.6, 1.02), 26)
    elif shot == 11:    # warm lights and plants: the finished corner glows
        world((0.15, 0.15, 0.2), 0.25)
        barsati_interior('after')
        k = who('kabir'); k.place((0.15, 0.35), face=-25); k.idle(1, n, clip='talk')
        face_fill((0.15, 0.35, 1.55), strength=40)
        cam(n, (0.55, -1.45, 1.4), (0.5, -1.15, 1.38), (-0.2, 0.9, 1.3), (-0.2, 0.9, 1.32), 24)
    elif shot == 12:    # the storm on the roof: rain, lightning, the barsati's window glowing warm
        world((0.1, 0.13, 0.2), 0.55)
        barsati_exterior(rainy=True)
        light('SUN', (0, 0, 10), 0.6, (0.6, 0.7, 0.95), 2.0, rot=(math.radians(40), 0, math.radians(30)), name='moon')
        light('POINT', (0.05, -0.2, 1.4), 60, (1.0, 0.75, 0.45), 0.4, name='door_glow')   # warm light from inside
        lt = light('POINT', (2, -3, 7.0), 30, (0.7, 0.85, 1.0), 1.0)
        for f, e in ((1, 30), (F(0.28), 30), (F(0.3), 2500), (F(0.34), 80), (F(0.36), 1600), (F(0.42), 30),
                     (F(0.66), 30), (F(0.68), 2800), (F(0.74), 40)):
            lt.data.energy = e; lt.data.keyframe_insert('energy', frame=f)
        step = rain_storm(700, area=((-4, 4), (-3.3, 1.5)), top=5.0)
        cam(n, (2.2, -5.0, 1.8), (1.8, -4.3, 1.7), (0.2, -0.4, 1.5), (0.2, -0.4, 1.55), 26)
        return step
    elif shot == 13:    # "ruko, asli twist abhi baaki hai": Kabir looks up at the drumming roof
        world((0.1, 0.1, 0.15), 0.3)
        barsati_interior('storm_inside')
        k = who('kabir'); k.place((0.2, 0.4), face=10); k.idle(1, n, clip='talk', arms='')
        k.look(F(0.05), F(0.45), (0.3, -0.35, 2.45))    # up at the drumming roof, face still to us (looking up behind bent his neck back)
        face_fill((0.2, 0.4, 1.55), strength=45)
        cam(n, (0.4, -1.25, 1.35), (0.35, -0.95, 1.4), (0.2, 0.45, 1.5), (0.2, 0.45, 1.52), 30)
    elif shot == 14:    # not a drop leaks: Kabir sits at the crate desk with chai, rain outside
        world((0.12, 0.14, 0.2), 0.25)
        barsati_interior('after')
        cyl('chai_glass', (0.55, 1.15, 0.95), 0.035, 0.09, mat('glass_chai', (0.85, 0.7, 0.5), rough=0.2), outline=0.003)
        k = who('kabir'); k.place((0.55, 0.75), face=20); k.sit(1, n, seat=0.45, clip='talk')
        face_fill((0.55, 0.75, 1.2), strength=55)
        cam(n, (-0.45, -0.75, 1.25), (-0.3, -0.5, 1.2), (0.6, 0.95, 1.0), (0.6, 0.95, 1.02), 26)
    elif shot == 15:    # next morning Rahul steps in and stops, stunned, looking round the room
        world((0.4, 0.4, 0.42), 0.5)
        barsati_interior('after')
        fw = pbr('painted_plaster_wall', meters=2.0, tint=(0.94, 0.92, 0.87))      # the front wall and its door behind him
        box('in_front_l', (-1.2, -1.85, 1.3), (1.4, 0.15, 2.6), fw, outline=0)
        box('in_front_r', (1.25, -1.85, 1.3), (1.3, 0.15, 2.6), fw, outline=0)
        box('in_front_t', (0.05, -1.85, 2.35), (1.0, 0.15, 0.5), fw, outline=0)
        box('door_open', (0.6, -2.2, 1.05), (0.05, 0.9, 2.05), mat('green_door', (0.16, 0.42, 0.26), rough=0.55), outline=0.008)
        r = who('rahul'); r.place((0.0, -0.9), face=165); r.idle(1, n, arms='')
        r.look(1, F(0.35), (-1.2, 0.6, 1.4)); r.look(F(0.4), F(0.75), (1.2, 1.3, 1.6)); r.look(F(0.8), n, (0.0, 0.8, 1.6))
        face_fill((0.0, -0.9, 1.6), strength=45, side=1)
        light('AREA', (0.0, 0.6, 1.6), 15, (1.0, 0.85, 0.65), 1.0, rot=(math.radians(-90), 0, 0), name='room_glow')
        cam(n, (0.25, 1.35, 1.45), (0.2, 1.1, 1.45), (0.0, -0.9, 1.4), (0.0, -0.9, 1.45), 28)
    elif shot == 16:    # "ye wahi barsati hai ya luxury resort?"
        world((0.4, 0.4, 0.42), 0.5)
        barsati_interior('after')
        k = who('kabir'); k.place((0.6, 0.35), face=-30); k.idle(1, n, clip='talk')
        r = who('rahul'); r.place((-0.25, 0.15), face=30); r.talk(1, n, gesture=0.6)
        face_fill((0.6, 0.35, 1.55), strength=40, side=1); face_fill((-0.25, 0.15, 1.6), strength=40)
        cam(n, (0.2, -1.65, 1.45), (0.2, -1.4, 1.42), (0.2, 0.3, 1.25), (0.2, 0.3, 1.27), 24)
    elif shot == 17:    # Part 2: the landlord wants the rent doubled; Kabir raises an eyebrow at us
        world((0.4, 0.4, 0.42), 0.5)
        barsati_interior('after')
        k = who('kabir'); k.place((0.3, 0.5), face=0); k.idle(1, n, clip='talk_b')
        face_fill((0.3, 0.5, 1.55), strength=45)
        cam(n, (0.4, -1.1, 1.5), (0.4, -0.85, 1.52), (0.3, 0.5, 1.45), (0.3, 0.5, 1.47), 32)
    return None
