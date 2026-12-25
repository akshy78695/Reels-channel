"""Flat 703 Ka Intercom Mystery.
Night watchman Mohan (man in his 40s) alone in the Mumbai gate cabin at 2:13 AM.
Warm tungsten cabin interior vs cold moonlit blue outside; cut wires, disused intercom,
and glowing eyes in the dark stairwell.
"""
import math, random
import bpy
from mathutils import Vector
from toon import *
from people import *
from city import *

RNG = random.Random(703)


# ------------------------------------------------------------------ helpers & props

def text_label(name, s, loc, size, m, rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = 0.003
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; cu.materials.append(m)
    return o


def guard_booth(gate_light=True, bulb_flicker=False):
    """Guard booth set: concrete floor, plaster walls, front glass window looking at the compound,
    doorway on the right, hanging warm tungsten bulb, desk, chair, switchboard, intercoms."""
    floor_m = mat('booth_floor', (0.28, 0.28, 0.3), rough=0.7)
    wall_m = mat('booth_wall', (0.58, 0.54, 0.48), rough=0.82)
    box('cabin_floor', (0, 0, -0.05), (3.2, 2.8, 0.1), floor_m, outline=0)
    box('cabin_ceiling', (0, 0, 2.85), (3.2, 2.8, 0.1), mat('ceil_m', (0.35, 0.35, 0.38)), outline=0)

    # Walls
    box('w_back', (0, 1.35, 1.4), (3.2, 0.15, 2.8), wall_m, outline=0)
    box('w_left', (-1.55, 0, 1.4), (0.15, 2.8, 2.8), wall_m, outline=0)
    box('w_right_a', (1.55, 0.8, 1.4), (0.15, 1.2, 2.8), wall_m, outline=0)
    box('w_right_t', (1.55, -0.2, 2.5), (0.15, 0.8, 0.6), wall_m, outline=0)

    # Front window wall (sill below, glass above)
    box('w_front_sill', (0, -1.35, 0.5), (3.2, 0.15, 1.0), wall_m, outline=0)
    glass_m = mat('cabin_glass', (0.35, 0.45, 0.6), rough=0.08, emit=0.03, emit_col=(0.2, 0.3, 0.5))
    box('cabin_glass', (0, -1.35, 1.7), (2.8, 0.04, 1.4), glass_m, outline=0)
    wood_trim = mat('wood_trim', (0.25, 0.16, 0.1), rough=0.6)
    box('window_frame_h', (0, -1.35, 1.02), (2.85, 0.08, 0.05), wood_trim, outline=0)
    box('window_frame_v', (0, -1.35, 1.7), (0.06, 0.08, 1.4), wood_trim, outline=0)

    # Guard desk
    desk_wood = mat('desk_wood', (0.32, 0.2, 0.11), rough=0.55)
    box('desk_top', (0, -0.42, 0.74), (1.25, 0.65, 0.04), desk_wood, outline=0.005)
    for dx, dy in ((-0.55, -0.2), (0.55, -0.2), (-0.55, 0.2), (0.55, 0.2)):
        cyl(f'desk_leg_{dx}_{dy}', (dx, -0.42 + dy, 0.36), 0.025, 0.72, desk_wood, outline=0)

    # Chair
    chair_m = mat('chair_plastic', (0.18, 0.28, 0.4), rough=0.5)
    box('chair_seat', (0, 0.15, 0.44), (0.45, 0.45, 0.04), chair_m, outline=0.004)
    box('chair_back', (0, 0.36, 0.72), (0.42, 0.04, 0.52), chair_m, outline=0.004)
    for cx, cy in ((-0.18, 0.02), (0.18, 0.02), (-0.18, 0.28), (0.18, 0.28)):
        cyl(f'cleg_{cx}_{cy}', (cx, cy, 0.22), 0.016, 0.44, mat('metal_leg', (0.5, 0.5, 0.52), metal=0.8), outline=0)

    # Desk props: logbook, pen, steel tumbler, flashlight
    box('logbook', (0.18, -0.42, 0.77), (0.28, 0.2, 0.02), mat('paper_cover', (0.2, 0.35, 0.2)), outline=0.003)
    cyl('pen', (0.02, -0.42, 0.77), 0.005, 0.14, mat('pen_m', (0.1, 0.1, 0.8)), rot=(0, math.radians(90), 0), outline=0)
    cyl('tumbler', (0.42, -0.32, 0.83), 0.038, 0.12, mat('tumbler_steel', (0.7, 0.72, 0.75), rough=0.2, metal=0.9), outline=0)
    cyl('torch_body', (0.38, -0.52, 0.78), 0.022, 0.18, mat('torch_black', (0.08, 0.08, 0.09), rough=0.4),
        rot=(math.radians(90), 0, math.radians(35)), outline=0)

    # Desk intercom box
    intercom_case = mat('intercom_body', (0.72, 0.7, 0.65), rough=0.4)
    box('desk_intercom', (-0.38, -0.38, 0.78), (0.22, 0.24, 0.06), intercom_case, outline=0.004)
    box('screen_703', (-0.38, -0.32, 0.82), (0.14, 0.05, 0.01), mat('screen_dark', (0.05, 0.08, 0.05)), outline=0)
    text_label('screen_txt', '703', (-0.38, -0.32, 0.828), 0.035, emis('num_red', (1.0, 0.15, 0.05), 8.0))
    cyl('desk_led', (-0.45, -0.44, 0.82), 0.008, 0.012, emis('blink_red', (1.0, 0.1, 0.02), 9.0), outline=0)

    # Disused intercom on the rear wall right behind the chair
    box('wall_intercom', (0.0, 1.27, 1.48), (0.18, 0.08, 0.28), mat('wall_intercom_m', (0.65, 0.62, 0.55), rough=0.65), outline=0.004)
    cyl('wall_intercom_speaker', (0.0, 1.22, 1.54), 0.05, 0.01, mat('speaker_mesh', (0.15, 0.15, 0.15)), rot=(math.radians(90), 0, 0), outline=0)
    # Dangling cut wires from wall intercom
    wire('cut_wire1', [(0.02, 1.25, 1.34), (0.04, 1.26, 1.22), (0.01, 1.26, 1.12)], 0.004, mat('w_black', (0.08, 0.08, 0.08)))
    wire('cut_wire2', (-0.02, 1.25, 1.34), ((-0.02, 1.25, 1.34), (-0.05, 1.26, 1.24), (-0.03, 1.26, 1.15)), mat('w_red', (0.7, 0.1, 0.1))) if False else None

    # Switchboard on left wall
    box('switchboard', (-1.46, -0.5, 1.3), (0.03, 0.18, 0.24), mat('board_ivory', (0.8, 0.78, 0.72)), outline=0.003)
    cyl('switch_toggle', (-1.44, -0.5, 1.3), 0.012, 0.03, mat('toggle_red', (0.8, 0.15, 0.1)), rot=(0, math.radians(90), 0), outline=0)

    # Hanging overhead warm bulb
    cyl('bulb_cord', (0, -0.15, 2.45), 0.005, 0.8, mat('cord_b', (0.05, 0.05, 0.05)), outline=0)
    cyl('bulb_holder', (0, -0.15, 2.05), 0.022, 0.05, mat('brass_h', (0.4, 0.35, 0.15), metal=0.7), outline=0)
    sph('bulb_glass', (0, -0.15, 1.98), 0.045, emis('warm_fil', (1.0, 0.75, 0.35), 6.0), outline=0)
    bulb_pwr = 140 if not bulb_flicker else 35
    light('POINT', (0, -0.15, 1.92), bulb_pwr, (1.0, 0.75, 0.38), 0.2)

    # Outside moonlight streaming through the window
    world((0.015, 0.025, 0.06), 0.4)
    light('SUN', (0, -10, 12), 1.2, (0.3, 0.5, 0.85), 0.08, rot=(math.radians(65), 0, math.radians(-25)))

    # Gate pillar outside window
    box('gate_pillar', (-1.8, -4.0, 1.2), (0.6, 0.6, 2.4), mat('gate_conc', (0.45, 0.45, 0.48)), outline=0.01)
    if gate_light:
        sph('gate_lamp', (-1.8, -4.0, 2.5), 0.12, emis('gate_lamp_glow', (1.0, 0.9, 0.7), 8.0), outline=0)
        light('POINT', (-1.8, -4.0, 2.4), 180, (1.0, 0.88, 0.65), 0.3)


def watchman():
    """Mohan, security guard in his 40s with uniform and moustache."""
    return person('mohan', look='man_middle', clothes=['male_worksuit01', 'shoes02'], hair='short02',
                  facial='moustache', tone='brown', style='real')


def lobby_set():
    """Dark ground floor lobby with steel lift, floor display and stairs."""
    floor_t = mat('lobby_tile', (0.22, 0.24, 0.28), rough=0.35)
    wall_p = mat('lobby_wall', (0.42, 0.44, 0.46), rough=0.8)
    box('lobby_fl', (0, 0, -0.05), (8, 8, 0.1), floor_t, outline=0)
    box('lobby_back', (0, 3.5, 2.0), (8, 0.2, 4.0), wall_p, outline=0)
    box('lobby_l', (-3.8, 0, 2.0), (0.2, 8, 4.0), wall_p, outline=0)
    box('lobby_r', (3.8, 0, 2.0), (0.2, 8, 4.0), wall_p, outline=0)

    # Lift frame and closed doors
    steel = mat('lift_steel', (0.55, 0.56, 0.58), rough=0.3, metal=0.95)
    box('lift_frame_l', (-0.95, 3.4, 1.3), (0.1, 0.12, 2.6), steel, outline=0)
    box('lift_frame_r', (0.95, 3.4, 1.3), (0.1, 0.12, 2.6), steel, outline=0)
    box('lift_frame_t', (0, 3.4, 2.65), (2.0, 0.12, 0.1), steel, outline=0)
    box('door_left', (-0.44, 3.45, 1.3), (0.86, 0.04, 2.5), steel, outline=0.005)
    box('door_right', (0.44, 3.45, 1.3), (0.86, 0.04, 2.5), steel, outline=0.005)

    # Floor indicator above lift: glowing red "7"
    box('ind_box', (0, 3.38, 2.88), (0.4, 0.04, 0.18), mat('ind_frame', (0.08, 0.08, 0.1)), outline=0)
    text_label('floor_num_7', '7', (0, 3.35, 2.88), 0.12, emis('red_seven', (1.0, 0.1, 0.02), 9.0))

    # Dark blue ambient light + faint red glow
    world((0.01, 0.02, 0.05), 0.3)
    light('POINT', (0, 3.2, 2.8), 45, (1.0, 0.15, 0.05), 0.1)
    light('AREA', (0, -2, 3), 70, (0.25, 0.45, 0.8), 2.5, rot=(0.7, 0, 0))


def stairwell_view(with_eyes=False, eye_glow=8.0):
    """Concrete stairs leading into deep darkness, moonlit corridor, optional glowing eyes."""
    conc = mat('stair_conc', (0.35, 0.36, 0.38), rough=0.8)
    wall_dark = mat('stair_dark', (0.2, 0.22, 0.25), rough=0.9)
    box('stair_fl', (0, 0, -0.05), (4, 6, 0.1), conc, outline=0)
    box('stair_wall_l', (-1.4, 0, 2.0), (0.2, 6, 4.0), wall_dark, outline=0)
    box('stair_wall_r', (1.4, 0, 2.0), (0.2, 6, 4.0), wall_dark, outline=0)

    # Steps going up into darkness
    for i in range(8):
        box(f'stair_step{i}', (0, i * 0.32, (i + 1) * 0.18 / 2), (2.2, 0.32, (i + 1) * 0.18), conc, outline=0.004)

    # Shadowy stair opening
    box('dark_landing', (0, 3.2, 1.44), (2.2, 1.6, 0.1), conc, outline=0)
    box('dark_void', (0, 4.0, 2.4), (2.4, 0.2, 2.0), mat('void', (0.005, 0.005, 0.008)), outline=0)

    # Moonlight through side window
    world((0.008, 0.015, 0.04), 0.3)
    light('AREA', (-1.2, 1.0, 2.5), 90, (0.22, 0.42, 0.82), 1.8, rot=(0, math.radians(70), 0))

    if with_eyes:
        # Two piercing amber-yellow emissive eye spheres in the gloom
        eye_mat = emis('stair_eyes', (1.0, 0.65, 0.05), eye_glow)
        sph('eye_l', (-0.08, 3.6, 1.95), 0.024, eye_mat, outline=0)
        sph('eye_r', (0.08, 3.6, 1.95), 0.024, eye_mat, outline=0)


def building_facade(focus_7=False):
    """Multi-storey Mumbai apartment block at night under cold moonlight."""
    world((0.015, 0.025, 0.05), 0.4)
    light('SUN', (0, -20, 25), 1.4, (0.35, 0.52, 0.88), 0.05, rot=(math.radians(60), 0, math.radians(-30)))

    # Main building body: 8 floors
    wall_b = mat('facade_wall', (0.42, 0.38, 0.34), rough=0.85)
    trim_b = mat('facade_trim', (0.28, 0.25, 0.22))
    dark_win = mat('win_dark_glass', (0.03, 0.04, 0.06), rough=0.1)
    lit_faint = emis('flat_703_win', (0.1, 0.2, 0.35), 1.2)

    fh = 2.8
    box('b_block', (0, 0, fh * 4), (14, 8, fh * 8), wall_b, outline=0.02)
    for fl in range(8):
        z = fl * fh + 0.2
        box(f'slab_{fl}', (0, -4.05, z), (14.2, 0.3, 0.16), trim_b, outline=0)
        # Windows on each floor
        for w_idx, wx in enumerate((-4.5, -1.5, 1.5, 4.5)):
            is_703 = (fl == 6 and w_idx == 1)   # 7th floor, flat 703
            win_mat = lit_faint if is_703 else dark_win
            box(f'bwin_{fl}_{w_idx}', (wx, -4.02, z + 1.3), (1.4, 0.05, 1.4), win_mat, outline=0.005)
            # Balcony railing
            if w_idx in (1, 2):
                box(f'balc_{fl}_{w_idx}', (wx, -4.4, z + 0.45), (1.8, 0.04, 0.9), mat('balc_r', (0.15, 0.15, 0.18)), outline=0)

    # Road and compound wall
    box('compound_ground', (0, -8, -0.05), (40, 16, 0.1), mat('comp_asphalt', (0.12, 0.13, 0.14), rough=0.8), outline=0)
    box('comp_wall', (0, -5.5, 1.1), (28, 0.25, 2.2), mat('comp_wall_m', (0.35, 0.34, 0.32)), outline=0)


# ------------------------------------------------------------------ shots

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()

    # Shot 1: Cold Open Hook - Mohan at desk, intercom blinks 703, camera slow push-in
    if shot == 1:
        guard_booth(gate_light=True)
        p = watchman()
        p.place((0.0, 0.15), face=0)
        p.sit(1, n, seat=0.44, clip='wait')
        p.look(1, int(n * 0.4), (-0.38, -0.38, 0.78))
        cam, tgt = camera(32)
        key(cam, 'location', 1, (0.25, -1.6, 1.32)); key(cam, 'location', n, (0.08, -1.18, 1.25))
        tgt.location = (0.0, -0.15, 1.1)
        return None

    # Shot 2: Cabin Wide & Compound Context - 2:13 AM clock on wall, tense atmosphere
    if shot == 2:
        guard_booth(gate_light=True)
        # Wall clock
        cyl('wall_clock', (-1.1, 1.3, 2.1), 0.18, 0.03, mat('clock_rim', (0.2, 0.2, 0.22)), rot=(math.radians(90), 0, 0), outline=0)
        text_label('clock_face', '02:13', (-1.1, 1.26, 2.1), 0.06, emis('clock_green', (0.1, 0.9, 0.2), 7.0))
        p = watchman()
        p.place((0.0, 0.15), face=0)
        p.sit(1, n, seat=0.44, clip='wait')
        p.look(1, int(n * 0.6), (-1.1, 1.26, 2.1))
        cam, tgt = camera(28)
        key(cam, 'location', 1, (1.2, -1.8, 1.45)); key(cam, 'location', n, (0.85, -1.4, 1.38))
        key(tgt, 'location', 1, (-0.2, -0.2, 1.15)); key(tgt, 'location', n, (-0.35, 0.1, 1.2))
        return None

    # Shot 3: Close-up on Intercom - Red LED pulsing, "703" glowing on screen
    if shot == 3:
        world((0.015, 0.02, 0.04), 0.3)
        light('POINT', (-0.38, -0.38, 1.1), 90, (1.0, 0.75, 0.38), 0.15)
        # Detailed desk surface and intercom
        box('desk_srf', (-0.38, -0.38, 0.72), (0.8, 0.7, 0.04), mat('desk_wood', (0.32, 0.2, 0.11), rough=0.55), outline=0)
        box('intercom_body', (-0.38, -0.38, 0.78), (0.28, 0.3, 0.07), mat('intercom_body', (0.72, 0.7, 0.65), rough=0.4), outline=0.005)
        box('screen_703', (-0.38, -0.3, 0.825), (0.18, 0.08, 0.01), mat('screen_dark', (0.04, 0.06, 0.04)), outline=0)
        text_label('screen_txt', 'FLAT 703', (-0.38, -0.3, 0.835), 0.038, emis('num_red', (1.0, 0.12, 0.02), 9.0))
        led = cyl('blinking_led', (-0.46, -0.45, 0.825), 0.012, 0.015, emis('blink_red', (1.0, 0.08, 0.02), 12.0), outline=0)
        # Faint handset wire
        wire('curly_wire', [(-0.3, -0.45, 0.8), (-0.28, -0.48, 0.76), (-0.26, -0.42, 0.78)], 0.006, mat('w_blk', (0.1, 0.1, 0.1)))
        cam, tgt = camera(42)
        key(cam, 'location', 1, (-0.25, -0.75, 1.15)); key(cam, 'location', n, (-0.32, -0.62, 1.05))
        tgt.location = (-0.38, -0.36, 0.82)
        return None

    # Shot 4: Mohan Picks Up Receiver - Whispering voice, hand trembling
    if shot == 4:
        guard_booth(gate_light=True)
        p = watchman()
        p.place((0.0, 0.15), face=0)
        p.sit(1, n, seat=0.44, clip='wait')
        # Reach hand to ear holding receiver
        p.hand_at('R', 1, (0.15, -0.05, p.hip_h + 0.42))
        p.grip('R', 1, 0.9)
        # Receiver prop near ear
        box('handset', (0.12, 0.02, 1.16), (0.06, 0.18, 0.05), mat('handset_black', (0.1, 0.1, 0.1)), outline=0.003)
        p.look(1, int(n * 0.5), (0.0, -1.3, 1.5))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.35, -0.85, 1.25)); key(cam, 'location', n, (-0.22, -0.65, 1.22))
        tgt.location = (0.05, 0.05, 1.18)
        return None

    # Shot 5: Empty Lobby & Lift Stopping at 7
    if shot == 5:
        lobby_set()
        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.0, -1.5, 1.4)); key(cam, 'location', n, (0.0, -0.8, 1.85))
        key(tgt, 'location', 1, (0.0, 3.4, 1.8)); key(tgt, 'location', n, (0.0, 3.4, 2.85))
        return None

    # Shot 6: Mohan Shaken - Wiping sweat, gripping torch on desk
    if shot == 6:
        guard_booth(gate_light=True)
        p = watchman()
        p.place((0.0, 0.15), face=0)
        p.sit(1, n, seat=0.44, clip='wait')
        p.hand_at('R', 1, (0.28, -0.48, 0.8))
        p.grip('R', 1, 0.85)
        p.look(1, int(n * 0.7), (0.0, -1.35, 1.4))
        cam, tgt = camera(32)
        key(cam, 'location', 1, (0.42, -1.2, 1.15)); key(cam, 'location', n, (0.28, -0.92, 1.18))
        tgt.location = (0.05, -0.1, 1.1)
        return None

    # Shot 7: Next Night Call - Overhead light flickers, whispering command
    if shot == 7:
        guard_booth(gate_light=True, bulb_flicker=True)
        p = watchman()
        p.place((0.0, 0.15), face=0)
        p.sit(1, n, seat=0.44, clip='wait')
        p.hand_at('R', 1, (0.15, -0.05, p.hip_h + 0.42))
        p.grip('R', 1, 0.9)
        box('handset', (0.12, 0.02, 1.16), (0.06, 0.18, 0.05), mat('handset_black', (0.1, 0.1, 0.1)), outline=0.003)
        p.look(1, int(n * 0.4), (-1.46, -0.5, 1.3))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.2, -0.95, 1.25)); key(cam, 'location', n, (-0.35, -0.75, 1.22))
        tgt.location = (0.0, 0.0, 1.18)
        return None

    # Shot 8: Mohan Switches Off Gate Light - Compound goes dark blue
    if shot == 8:
        # Gate light turns OFF halfway through shot
        guard_booth(gate_light=False)
        p = watchman()
        p.place((-0.8, -0.3), face=-90)
        p.idle(1, n)
        p.reach('R', int(n * 0.2), int(n * 0.5), (-1.44, -0.5, 1.3), back=int(n * 0.85))
        p.look(int(n * 0.15), int(n * 0.45), (-1.44, -0.5, 1.3))
        cam, tgt = camera(28)
        key(cam, 'location', 1, (0.3, -1.4, 1.35)); key(cam, 'location', n, (0.05, -1.15, 1.3))
        tgt.location = (-0.8, -0.4, 1.25)
        return None

    # Shot 9: Stairwell in Cold Blue Shadow - Footsteps descending
    if shot == 9:
        stairwell_view(with_eyes=False)
        cam, tgt = camera(26)
        key(cam, 'location', 1, (0.6, -1.8, 0.95)); key(cam, 'location', n, (0.2, -0.8, 1.25))
        key(tgt, 'location', 1, (0.0, 1.6, 0.8)); key(tgt, 'location', n, (0.0, 2.8, 1.5))
        return None

    # Shot 10: Mohan Checks Intercom Cables Under Desk with Flashlight
    if shot == 10:
        guard_booth(gate_light=False)
        p = watchman()
        p.place((0.15, -0.1), face=180)
        p.idle(1, n)
        # Bending look down under desk
        p.look(1, int(n * 0.5), (-0.38, -0.42, 0.2))
        # Flashlight cone pointing down
        light('SPOT', (0.0, -0.35, 0.6), 260, (1.0, 0.95, 0.8), size=math.radians(24), rot=(math.radians(65), 0, math.radians(-30)))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.7, -0.9, 0.85)); key(cam, 'location', n, (0.5, -0.7, 0.65))
        tgt.location = (-0.2, -0.4, 0.35)
        return None

    # Shot 11: Cut Cable Close-up - Wire severed, frayed ends in flashlight beam
    if shot == 11:
        world((0.01, 0.01, 0.02), 0.2)
        box('wall_baseboard', (-0.38, 0.0, 0.15), (0.9, 0.08, 0.3), mat('base_conc', (0.4, 0.38, 0.36)), outline=0)
        box('floor_srf', (-0.38, -0.4, -0.02), (0.9, 0.8, 0.04), mat('dusty_floor', (0.22, 0.22, 0.24)), outline=0)
        # Severed wires with exposed copper
        wire('cable_main', [(-0.38, 0.0, 0.4), (-0.38, -0.05, 0.22), (-0.36, -0.1, 0.12)], 0.01, mat('cable_grey', (0.45, 0.45, 0.48)))
        wire('copper1', [(-0.36, -0.1, 0.12), (-0.35, -0.12, 0.1)], 0.002, emis('copper_shine', (0.9, 0.5, 0.2), 3.0))
        wire('copper2', [(-0.36, -0.1, 0.12), (-0.37, -0.13, 0.09)], 0.002, emis('copper_shine', (0.9, 0.5, 0.2), 3.0))
        # Cut loose end lying on floor
        wire('cable_cut', [(-0.32, -0.22, 0.01), (-0.28, -0.3, 0.01)], 0.01, mat('cable_grey', (0.45, 0.45, 0.48)))
        light('SPOT', (-0.15, -0.4, 0.7), 280, (1.0, 0.95, 0.85), size=math.radians(22), rot=(math.radians(50), 0, math.radians(-25)))
        cam, tgt = camera(40)
        key(cam, 'location', 1, (-0.18, -0.6, 0.45)); key(cam, 'location', n, (-0.24, -0.48, 0.38))
        tgt.location = (-0.35, -0.12, 0.11)
        return None

    # Shot 12: Low Angle on Mohan - Shock, realization the sound is right behind his chair
    if shot == 12:
        guard_booth(gate_light=False)
        p = watchman()
        p.place((0.0, 0.15), face=0)
        p.sit(1, n, seat=0.44, clip='wait')
        # Sudden stiff head motion
        p.look(1, int(n * 0.3), (0.0, 1.27, 1.48))
        cam, tgt = camera(30)
        key(cam, 'location', 1, (-0.45, -0.85, 0.75)); key(cam, 'location', n, (-0.3, -0.65, 0.85))
        tgt.location = (0.0, 0.2, 1.25)
        return None

    # Shot 13: Re-Hook - Mohan slowly turns around to face the dark doorway
    if shot == 13:
        guard_booth(gate_light=False)
        p = watchman()
        p.place((0.0, 0.15), face=0)
        p.sit(1, n, seat=0.44, clip='wait')
        p.look(1, int(n * 0.8), (1.4, 0.8, 1.4))
        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.4, -0.6, 1.35)); key(cam, 'location', n, (-0.25, -0.4, 1.32))
        tgt.location = (0.2, 0.4, 1.25)
        return None

    # Shot 14: Glowing Eyes in the Stairwell Darkness
    if shot == 14:
        stairwell_view(with_eyes=True, eye_glow=10.0)
        cam, tgt = camera(32)
        key(cam, 'location', 1, (0.0, 1.2, 1.75)); key(cam, 'location', n, (0.0, 2.0, 1.85))
        tgt.location = (0.0, 3.6, 1.95)
        return None

    # Shot 15: Mohan Frozen in Horror
    if shot == 15:
        guard_booth(gate_light=False)
        p = watchman()
        p.place((0.0, 0.15), face=60)
        p.sit(1, n, seat=0.44, clip='wait')
        p.look(1, int(n * 0.3), (1.5, 1.0, 1.6))
        cam, tgt = camera(38)
        key(cam, 'location', 1, (-0.35, -0.3, 1.25)); key(cam, 'location', n, (-0.2, -0.15, 1.25))
        tgt.location = (0.05, 0.15, 1.22)
        return None

    # Shot 16: Part 2 Hook - Building Exterior Tilt to Flat 703's Dark Balcony
    if shot == 16:
        building_facade(focus_7=True)
        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.0, -18.0, 2.0)); key(cam, 'location', n, (-1.0, -14.0, 14.0))
        key(tgt, 'location', 1, (0.0, -4.0, 4.0)); key(tgt, 'location', n, (-1.5, -4.0, 18.0))
        return None

    return None
