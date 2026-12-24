"""Ghar Ki Ghadi 15 Minute Aage: A family comedy reel about Papa setting all clocks 15 mins fast.
Built with cel-shading toon helpers and MakeHuman 3D characters.
"""
import math, random
import bpy
from mathutils import Vector
from toon import *
from city import *
from people import *

RNG = random.Random(42)

# ------------------------------------------------------------------ custom props

def wall_clock(name, loc, hour=7, minute=15, rot=(0, 0, 0)):
    """A detailed circular Indian living room wall clock with rim, dial, numbers, and hands."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    rim_m = mat(name + '_rim', (0.55, 0.22, 0.08), rough=0.35, metal=0.2)
    dial_m = mat(name + '_dial', (0.96, 0.95, 0.92), rough=0.4)
    black_m = mat(name + '_black', (0.05, 0.05, 0.05), rough=0.2)
    red_m = emis(name + '_red', (0.9, 0.1, 0.1), 2.0)
    gold_m = mat(name + '_gold', (0.85, 0.7, 0.2), rough=0.25, metal=0.8)

    # Frame & dial
    c_rim = cyl(name + '_rim_mesh', (0, 0, 0), 0.32, 0.04, rim_m, rot=(math.radians(90), 0, 0), outline=0.005)
    c_dial = cyl(name + '_face', (0, -0.015, 0), 0.28, 0.02, dial_m, rot=(math.radians(90), 0, 0), outline=0)
    c_rim.parent = root
    c_dial.parent = root

    # 12 hour tick marks
    for i in range(12):
        angle = i * (math.pi / 6)
        tx = 0.23 * math.sin(angle)
        tz = 0.23 * math.cos(angle)
        sz = (0.012, 0.005, 0.035) if i % 3 == 0 else (0.007, 0.004, 0.02)
        tick = box(f'{name}_tick{i}', (tx, -0.026, tz), sz, black_m, outline=0, rot=(0, -angle, 0))
        tick.parent = root

    # Hour hand
    h_angle = (hour % 12 + minute / 60.0) * (math.pi / 6)
    hx = 0.07 * math.sin(h_angle)
    hz = 0.07 * math.cos(h_angle)
    h_hand = box(name + '_hhand', (hx, -0.028, hz), (0.015, 0.004, 0.14), black_m, outline=0, rot=(0, -h_angle, 0))
    h_hand.parent = root

    # Minute hand (15 mins = 90 deg)
    m_angle = (minute / 60.0) * (2 * math.pi)
    mx = 0.10 * math.sin(m_angle)
    mz = 0.10 * math.cos(m_angle)
    m_hand = box(name + '_mhand', (mx, -0.030, mz), (0.011, 0.003, 0.20), black_m, outline=0, rot=(0, -m_angle, 0))
    m_hand.parent = root

    # Center pin
    pin = cyl(name + '_pin', (0, -0.032, 0), 0.02, 0.01, gold_m, rot=(math.radians(90), 0, 0), outline=0)
    pin.parent = root

    root.location = loc
    root.rotation_euler = rot
    return root


def railway_digital_clock(name, loc, time_text="05:45", rot=(0, 0, 0)):
    """Platform digital LED clock display hanging overhead."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    body_m = mat(name + '_case', (0.1, 0.12, 0.15), rough=0.3, metal=0.7)
    display_m = mat(name + '_glass', (0.02, 0.02, 0.02), rough=0.1)
    led_m = emis(name + '_led', (1.0, 0.15, 0.05), 8.0)

    c_box = box(name + '_body', (0, 0, 0), (1.1, 0.18, 0.42), body_m, bevel=0.01, outline=0.006)
    c_screen = box(name + '_screen', (0, -0.091, 0), (0.96, 0.01, 0.32), display_m, outline=0)
    c_box.parent = root
    c_screen.parent = root

    # Overhead iron suspension poles
    iron_m = mat(name + '_pole_mat', (0.18, 0.18, 0.2), metal=0.8)
    p1 = cyl(name + '_p1', (-0.35, 0, 0.45), 0.02, 0.5, iron_m, outline=0)
    p2 = cyl(name + '_p2', (0.35, 0, 0.45), 0.02, 0.5, iron_m, outline=0)
    p1.parent = root
    p2.parent = root

    # LED text curve
    cu = bpy.data.curves.new(name + '_txt', 'FONT')
    cu.body = time_text
    cu.size = 0.22
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = 0.005
    o_txt = bpy.data.objects.new(name + '_time', cu)
    bpy.context.collection.objects.link(o_txt)
    o_txt.location = (0, -0.105, 0)
    o_txt.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(led_m)
    o_txt.parent = root

    root.location = loc
    root.rotation_euler = rot
    return root


def living_room_set():
    """Detailed middle-class Indian living room flat set with warm morning ambiance."""
    floor_m = pbr('floor_tiles_06', meters=1.8, tint=(0.88, 0.85, 0.8))
    wall_m = pbr('painted_plaster_wall', meters=2.5, tint=(0.94, 0.91, 0.82))

    # Room envelope
    box('floor', (0, 0, -0.05), (7, 6, 0.1), floor_m, outline=0)
    box('wall_back', (0, 2.8, 1.5), (7, 0.2, 3.2), wall_m, outline=0)
    box('wall_left', (-3.4, 0, 1.5), (0.2, 6, 3.2), wall_m, outline=0)
    box('wall_right', (3.4, 0, 1.5), (0.2, 6, 3.2), wall_m, outline=0)
    box('ceiling', (0, 0, 3.05), (7, 6, 0.1), mat('ceil_white', (0.95, 0.95, 0.93)), outline=0)

    # Base skirting
    wood_trim = mat('skirt', (0.35, 0.2, 0.1), rough=0.4)
    box('skirt_back', (0, 2.68, 0.06), (6.8, 0.04, 0.12), wood_trim, outline=0)

    # Furniture & props
    prop('Sofa_01', (0.0, 1.7, 0.0), rot_z=180, height=0.9, name='sofa')
    prop('CoffeeTable_01', (0.0, 0.6, 0.0), rot_z=0, height=0.45, name='table')
    prop('Television_01', (2.4, -0.4, 0.0), rot_z=-90, height=1.1, name='tv')
    prop('potted_plant_01', (-2.7, 2.2, 0.0), height=0.85, name='plant')

    # Window with warm sunlight
    win_frame = mat('win_wood', (0.28, 0.15, 0.08), rough=0.5)
    box('window_frame', (-3.3, 0.5, 1.6), (0.1, 1.4, 1.5), win_frame, outline=0.01)
    glass_lit = emis('win_glow', (1.0, 0.95, 0.8), 3.0)
    box('window_glass', (-3.28, 0.5, 1.6), (0.02, 1.25, 1.35), glass_lit, outline=0)

    # Wall Calendar
    cal_m = mat('calendar', (0.95, 0.95, 0.95), rough=0.6)
    box('calendar', (1.8, 2.68, 1.7), (0.45, 0.02, 0.65), cal_m, outline=0.005)
    box('cal_header', (1.8, 2.67, 1.9), (0.42, 0.022, 0.18), mat('cal_red', (0.8, 0.15, 0.1)), outline=0)

    # Lighting
    light('SUN', (-5, -2, 6), 2.5, (1.0, 0.88, 0.72), 0.1, rot=(math.radians(45), 0, math.radians(-35)))
    light('POINT', (0, 0.8, 2.7), 150, (1.0, 0.92, 0.82), 0.4)


def railway_platform_set():
    """Dawn railway station platform set with track, canopy, yellow lines, and mist."""
    asphalt_m = pbr('asphalt_02', meters=2.0, tint=(0.4, 0.42, 0.45))
    conc_m = pbr('concrete_floor_worn_001', meters=2.0, tint=(0.65, 0.65, 0.68))
    metal_m = mat('plat_steel', (0.2, 0.22, 0.25), rough=0.3, metal=0.85)

    # Platform floor & safety yellow strip
    box('plat_floor', (0, 0, 0.6), (8, 20, 1.2), conc_m, outline=0)
    yel_m = mat('safety_yellow', (0.95, 0.75, 0.05), rough=0.4)
    box('yellow_line', (2.2, 0, 1.21), (0.18, 20, 0.01), yel_m, outline=0)

    # Railway tracks on right side (x > 2.8)
    gravel_m = mat('ballast', (0.35, 0.33, 0.32), rough=0.9)
    box('track_bed', (4.2, 0, 0.1), (3.6, 20, 0.2), gravel_m, outline=0)
    steel_rail = mat('rail_steel', (0.7, 0.72, 0.75), rough=0.2, metal=0.95)
    box('rail_l', (3.4, 0, 0.32), (0.08, 20, 0.12), steel_rail, outline=0)
    box('rail_r', (5.0, 0, 0.32), (0.08, 20, 0.12), steel_rail, outline=0)

    # Overhanging platform canopy
    roof_m = mat('tin_roof', (0.15, 0.3, 0.25), rough=0.6)
    box('canopy_roof', (-0.5, 0, 4.2), (5.5, 20, 0.15), roof_m, outline=0.01, rot=(0, math.radians(-5), 0))
    for y_pos in (-6, 0, 6):
        cyl(f'pillar_{y_pos}', (-1.8, y_pos, 2.7), 0.1, 3.0, metal_m, outline=0.008)

    # Tea stall kiosk on the platform
    stall_m = mat('tea_stall_wood', (0.45, 0.25, 0.12), rough=0.6)
    box('tea_counter', (-2.2, 2.5, 1.7), (1.4, 0.8, 1.0), stall_m, outline=0.008)
    box('tea_board', (-2.2, 2.5, 2.7), (1.5, 0.06, 0.35), mat('chai_yellow', (0.9, 0.7, 0.1)), outline=0.005)
    prop('tea_set_01', (-2.0, 2.5, 2.2), rot_z=45, height=0.35, name='samovar')

    # Station board: "HARIDWAR JN"
    sb = box('station_board', (1.8, 7.5, 2.6), (0.08, 1.8, 0.65), mat('board_yel', (0.95, 0.85, 0.1)), outline=0.008)
    cu = bpy.data.curves.new('stn_name', 'FONT')
    cu.body = "HARIDWAR"
    cu.size = 0.18
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = 0.004
    o_stn = bpy.data.objects.new('stn_txt', cu)
    bpy.context.collection.objects.link(o_stn)
    o_stn.location = (1.75, 7.5, 2.6)
    o_stn.rotation_euler = (math.radians(90), 0, math.radians(90))
    cu.materials.append(mat('stn_black', (0.05, 0.05, 0.05)))

    # Atmospheric dawn light
    sky('evening', turn=math.pi / 2)
    light('POINT', (-1.8, 2.5, 3.2), 180, (1.0, 0.75, 0.4), 0.5)
    light('AREA', (1.0, 0, 3.8), 220, (0.7, 0.82, 1.0), 2.0, rot=(0.4, 0, 0))


# ------------------------------------------------------------------ shots builder

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()

    # ---------------- Shot 1: Climax hook open
    if shot == 1:
        world((0.2, 0.2, 0.25), 0.4)
        living_room_set()
        # Wall clock at center displaying 07:15
        clk = wall_clock('main_clock', (0.0, 2.72, 1.95), hour=7, minute=15)
        # Papa stands slyly beside the clock
        p = person('papa', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache', height=0.48)
        p.place((0.65, 2.2), face=195)
        p.talk(1, n, gesture=0.35)
        p.look(1, int(n * 0.4), (0.0, 2.72, 1.95))

        cam, tgt = camera(35)
        key(cam, 'location', 1, (0.4, -0.6, 1.85))
        key(cam, 'location', n, (0.3, 0.3, 1.9))
        tgt.location = (0.25, 2.3, 1.9)
        return None

    # ---------------- Shot 2: Multiple clocks overview
    if shot == 2:
        world((0.22, 0.22, 0.25), 0.4)
        living_room_set()
        wall_clock('clk1', (-1.2, 2.72, 2.1), hour=7, minute=15)
        prop('mantel_clock_01', (0.3, 0.6, 0.48), height=0.25, name='table_clock')
        # Papa checking his wrist watch proudly
        p = person('papa', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        p.place((0.1, 1.4), face=170)
        p.reach('L', 1, int(n * 0.35), (0.05, 1.15, 1.25), back=int(n * 0.95))
        p.look(int(n * 0.2), int(n * 0.5), (0.05, 1.15, 1.25))

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-0.8, -1.0, 1.4))
        key(cam, 'location', n, (-0.2, -0.5, 1.5))
        key(tgt, 'location', 1, (-0.3, 1.2, 1.3))
        key(tgt, 'location', n, (0.0, 1.4, 1.35))
        return None

    # ---------------- Shot 3: Papa secretly tweaking the clock knob
    if shot == 3:
        world((0.2, 0.2, 0.22), 0.35)
        living_room_set()
        wall_clock('tweak_clk', (0.0, 2.72, 1.85), hour=7, minute=15)
        p = person('papa', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        p.place((0.35, 2.35), face=150)
        p.reach('R', int(n * 0.1), int(n * 0.4), (0.0, 2.68, 1.85), back=int(n * 0.9))
        p.look(1, int(n * 0.3), (0.0, 2.72, 1.85))

        cam, tgt = camera(42)
        key(cam, 'location', 1, (0.55, 1.1, 1.8))
        key(cam, 'location', n, (0.42, 1.35, 1.85))
        tgt.location = (0.1, 2.45, 1.85)
        return None

    # ---------------- Shot 4: Son reaching early in empty classroom/hall
    if shot == 4:
        world((0.3, 0.32, 0.35), 0.5)
        floor_m = pbr('concrete_floor_worn_001', meters=2.0)
        box('cl_floor', (0, 0, -0.05), (8, 8, 0.1), floor_m, outline=0)
        box('cl_wall', (0, 3.5, 1.5), (8, 0.2, 3.0), mat('hall_wall', (0.85, 0.88, 0.82)), outline=0)
        for i, x in enumerate((-1.6, 0.0, 1.6)):
            prop('SchoolDesk_01', (x, 1.2, 0.0), rot_z=180, height=0.75, name=f'desk_{i}')

        son = person('rohan', look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04')
        son.place((0.0, 1.4), face=180)
        son.sit(1, n, seat=0.45, clip='wait')
        son.look(int(n * 0.2), int(n * 0.6), (-1.5, -1.0, 1.2))

        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.5, -1.8, 1.4))
        key(cam, 'location', n, (-0.2, -1.3, 1.35))
        tgt.location = (0.0, 1.3, 0.9)
        return None

    # ---------------- Shot 5: Mummy staring at TV waiting for her serial
    if shot == 5:
        world((0.25, 0.25, 0.28), 0.4)
        living_room_set()
        mummy = person('mummy', look='woman_middle', hair='bob01', outfit='salwar_kameez', outfit_color=(0.8, 0.25, 0.35))
        mummy.place((0.0, 1.7), face=180)
        mummy.sit(1, n, seat=0.45, clip='talk')
        mummy.look(1, int(n * 0.5), (2.4, -0.4, 0.9))

        cam, tgt = camera(32)
        key(cam, 'location', 1, (1.2, -0.6, 1.25))
        key(cam, 'location', n, (0.8, -0.2, 1.2))
        tgt.location = (0.1, 1.6, 1.05)
        return None

    # ---------------- Shot 6: Kitchen pressure cooker clash
    if shot == 6:
        world((0.25, 0.25, 0.26), 0.4)
        counter_m = pbr('granite_tile', meters=1.5)
        box('kitchen_floor', (0, 0, -0.05), (6, 6, 0.1), pbr('floor_tiles_06', meters=1.5), outline=0)
        box('counter', (0, 1.8, 0.45), (4, 0.9, 0.9), counter_m, outline=0.01)
        prop('brass_pot_02', (-0.3, 1.8, 0.9), height=0.32, name='cooker')

        mummy = person('mummy_k', look='woman_middle', outfit='salwar_kameez', outfit_color=(0.8, 0.25, 0.35))
        mummy.place((0.7, 1.5), face=-90)
        mummy.idle(1, n, clip='talk_b')
        mummy.look(int(n * 0.2), int(n * 0.5), (-0.3, 1.8, 1.1))

        cam, tgt = camera(36)
        key(cam, 'location', 1, (0.9, -0.2, 1.45))
        key(cam, 'location', n, (0.5, 0.3, 1.4))
        tgt.location = (0.1, 1.7, 1.1)
        return None

    # ---------------- Shot 7: Papa's justification speech
    if shot == 7:
        world((0.25, 0.25, 0.28), 0.4)
        living_room_set()
        papa = person('papa_speech', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        papa.place((0.0, 1.2), face=180)
        papa.talk(1, n, gesture=0.45)

        cam, tgt = camera(38)
        key(cam, 'location', 1, (-0.2, -1.2, 1.55))
        key(cam, 'location', n, (0.0, -0.7, 1.5))
        tgt.location = (0.0, 1.2, 1.4)
        return None

    # ---------------- Shot 8: Flashback - Wedding rush saved
    if shot == 8:
        world((0.3, 0.35, 0.45), 0.6)
        street(x0=-15, x1=15, width=8)
        prop('vintage_suitcase', (-0.4, 1.2, 0.1), height=0.45, name='suit_flash')
        papa = person('papa_flash', look='man_middle', clothes=['male_casualsuit01', 'shoes01'])
        papa.place((-0.8, 1.2), face=90)
        papa.talk(1, n, gesture=0.3)

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-1.8, -2.2, 1.4))
        key(cam, 'location', n, (-1.2, -1.4, 1.35))
        tgt.location = (-0.4, 1.2, 1.1)
        return None

    # ---------------- Shot 9: Early morning train mission - Packed bags
    if shot == 9:
        world((0.15, 0.16, 0.22), 0.3)
        living_room_set()
        prop('vintage_suitcase', (-0.6, 0.8, 0.0), height=0.5, name='bag1')
        prop('vintage_suitcase', (0.2, 0.7, 0.0), height=0.45, name='bag2')
        wall_clock('early_clk', (0.0, 2.72, 1.95), hour=5, minute=0)

        cam, tgt = camera(34)
        key(cam, 'location', 1, (-0.8, -1.2, 1.2))
        key(cam, 'location', n, (-0.3, -0.6, 1.3))
        tgt.location = (-0.1, 1.2, 0.8)
        return None

    # ---------------- Shot 10: Family ready 15 min early at 5:00 AM
    if shot == 10:
        world((0.18, 0.18, 0.25), 0.35)
        living_room_set()
        wall_clock('early_clk2', (0.0, 2.72, 1.95), hour=5, minute=0)
        son = person('rohan_ready', look='man_young', clothes=['male_casualsuit04', 'shoes05'])
        son.place((-0.8, 1.4), face=160)
        son.idle(1, n, clip='wait')

        mummy = person('mum_ready', look='woman_middle', outfit='salwar_kameez', outfit_color=(0.8, 0.25, 0.35))
        mummy.place((0.8, 1.4), face=200)
        mummy.idle(1, n, clip='talk')

        cam, tgt = camera(30)
        key(cam, 'location', 1, (0.0, -1.6, 1.5))
        key(cam, 'location', n, (0.0, -1.0, 1.45))
        tgt.location = (0.0, 1.4, 1.2)
        return None

    # ---------------- Shot 11: Papa proud and confident
    if shot == 11:
        world((0.2, 0.2, 0.25), 0.35)
        living_room_set()
        papa = person('papa_proud', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        papa.place((0.0, 1.3), face=180)
        papa.idle(1, n, clip='talk_b', gesture=0.25)
        papa.look(int(n * 0.1), int(n * 0.4), (0.0, -2.0, 1.5))

        cam, tgt = camera(36)
        key(cam, 'location', 1, (-0.2, -0.6, 1.55))
        key(cam, 'location', n, (0.1, -0.25, 1.5))
        tgt.location = (0.0, 1.3, 1.42)
        return None

    # ---------------- Shot 12: Railway platform dawn reveal (Re-hook)
    if shot == 12:
        railway_platform_set()
        railway_digital_clock('stn_clk', (0.0, 0.0, 3.2), time_text="05:45")
        cam, tgt = camera(30)
        key(cam, 'location', 1, (-1.8, -4.5, 2.2))
        key(cam, 'location', n, (-0.8, -2.8, 2.4))
        key(tgt, 'location', 1, (0.0, 0.5, 2.5))
        key(tgt, 'location', n, (0.0, 0.2, 3.0))
        return None

    # ---------------- Shot 13: Close-up on station LED clock showing 05:45
    if shot == 13:
        world((0.15, 0.18, 0.25), 0.35)
        railway_platform_set()
        railway_digital_clock('zoom_clk', (0.0, 0.0, 2.8), time_text="05:45")

        cam, tgt = camera(48)
        key(cam, 'location', 1, (0.0, -2.4, 2.8))
        key(cam, 'location', n, (0.0, -1.6, 2.8))
        tgt.location = (0.0, 0.0, 2.8)
        return None

    # ---------------- Shot 14: Papa calculating and thinking station clock is fast too
    if shot == 14:
        railway_platform_set()
        railway_digital_clock('stn_clk2', (0.0, 2.0, 3.4), time_text="05:45")
        papa = person('papa_calc', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        papa.place((0.2, 0.2), face=180)
        papa.reach('R', int(n * 0.15), int(n * 0.4), (0.15, 0.15, 1.55), back=int(n * 0.85))
        papa.look(1, int(n * 0.4), (0.0, 2.0, 3.4))

        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.3, -1.8, 1.6))
        key(cam, 'location', n, (0.1, -1.2, 1.55))
        tgt.location = (0.15, 0.2, 1.4)
        return None

    # ---------------- Shot 15: Papa sipping chai while train coach pulls out
    if shot == 15:
        railway_platform_set()
        # Train carriage on tracks (box with blue livery & windows)
        train_m = mat('train_blue', (0.12, 0.25, 0.55), rough=0.35, metal=0.7)
        tr = box('train_car', (4.2, -2.0, 2.0), (2.2, 12, 2.6), train_m, outline=0.015)
        key(tr, 'location', 1, (4.2, -4.0, 2.0))
        key(tr, 'location', n, (4.2, 8.0, 2.0))  # Train speeds away

        papa = person('papa_tea', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        papa.place((-1.2, 2.0), face=-30)
        papa.reach('R', int(n * 0.1), int(n * 0.35), (-1.25, 1.85, 1.45), hold_frames=int(n * 0.4))
        papa.look(int(n * 0.45), int(n * 0.7), (4.2, 4.0, 2.0))

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-2.4, -0.5, 1.7))
        key(cam, 'location', n, (-1.8, 0.4, 1.65))
        tgt.location = (0.5, 2.2, 1.6)
        return None

    # ---------------- Shot 16: Climax - Papa alone on platform with kulhad
    if shot == 16:
        railway_platform_set()
        # Empty tracks stretching away
        papa = person('papa_shocked', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        papa.place((0.8, 0.0), face=30)
        papa.reach('R', 1, int(n * 0.2), (0.75, 0.2, 1.25))
        papa.look(1, int(n * 0.3), (4.2, 10.0, 1.8))

        # Kulhad clay cup in hand
        kulhad_m = mat('kulhad_clay', (0.6, 0.35, 0.22), rough=0.7)
        cyl('kulhad', (0.75, 0.2, 1.25), 0.04, 0.09, kulhad_m, outline=0.003)

        cam, tgt = camera(34)
        key(cam, 'location', 1, (-0.8, -3.2, 1.8))
        key(cam, 'location', n, (0.0, -1.8, 1.65))
        tgt.location = (0.8, 0.5, 1.35)
        return None

    # ---------------- Shot 17: Follow ask payoff shot
    if shot == 17:
        railway_platform_set()
        papa = person('papa_end', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], facial='moustache')
        papa.place((0.5, 0.0), face=180)
        papa.talk(1, n, gesture=0.25)
        papa.look(1, int(n * 0.2), (0.5, -2.5, 1.4))

        cam, tgt = camera(38)
        key(cam, 'location', 1, (0.5, -2.0, 1.55))
        key(cam, 'location', n, (0.5, -1.3, 1.5))
        tgt.location = (0.5, 0.0, 1.4)
        return None

    return None
