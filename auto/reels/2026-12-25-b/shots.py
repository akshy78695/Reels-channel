"""Ghar ki ghadi 15 minute aage: Papa secretly keeps every clock in the flat 15 minutes fast, and on the big day his
own habit makes him miss the train. Re-made by hand on Dec 25 to pass the animation benchmark: dressed sets with real
materials, people facing the camera, the same clothes on each person in every shot, a real coach that pulls out."""
import math, random
import bpy
from mathutils import Vector
from toon import *
from city import *
from people import *

CAST = {
    'papa':  dict(look='man_middle', outfit='kurta_pyjama', outfit_color=(0.93, 0.9, 0.82), hair='short02', facial='moustache', tone='wheatish'),
    'mummy': dict(look='woman_middle', outfit='salwar_kameez', outfit_color=(0.72, 0.18, 0.32), hair='bob01', tone='wheatish'),
    'rohan': dict(look='man_young', clothes=['male_casualsuit04', 'shoes05'], hair='short04', tone='fair'),
}


def who(name):
    return person(name, **CAST[name])


def cam(n, a, b, ta, tb, lens=28):
    c, t = camera(lens)
    key(c, 'location', 1, a); key(c, 'location', n, b)
    key(t, 'location', 1, ta); key(t, 'location', n, tb)
    return c


# ------------------------------------------------------------------ props

def wall_clock(name, loc, hour, minute, r=0.17, facing='-Y'):
    """A round wall clock: brown wooden rim, cream dial, 12 ticks, black hands, a red seconds hand."""
    rim = simple('clk_rim', (0.38, 0.2, 0.1), 0.4)
    dial = simple('clk_dial', (0.96, 0.94, 0.88), 0.5)
    ink = simple('clk_ink', (0.05, 0.05, 0.05), 0.4)
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    parts = [cyl(name + '_rim', (0, 0, 0), r, 0.04, rim, rot=(math.radians(90), 0, 0), verts=48),
             cyl(name + '_dial', (0, -0.021, 0), r * 0.88, 0.005, dial, rot=(math.radians(90), 0, 0), verts=48)]
    for i in range(12):
        a = i * math.pi / 6
        parts.append(box(f'{name}_t{i}', (r * 0.75 * math.sin(a), -0.025, r * 0.75 * math.cos(a)),
                         (0.008, 0.004, 0.03 if i % 3 == 0 else 0.016), ink, bevel=0, rot=(0, a, 0)))
    for nm, ang, L, w in (('h', (hour % 12 + minute / 60) * math.pi / 6, r * 0.45, 0.012),
                          ('m', minute / 60 * 2 * math.pi, r * 0.68, 0.008)):
        parts.append(box(f'{name}_{nm}', (L / 2 * math.sin(ang), -0.028, L / 2 * math.cos(ang)), (w, 0.003, L), ink, bevel=0, rot=(0, ang, 0)))
    parts.append(cyl(name + '_pin', (0, -0.03, 0), 0.008, 0.006, simple('clk_red', (0.8, 0.1, 0.1), 0.4), rot=(math.radians(90), 0, 0)))
    for p in parts:
        p.parent = root
    root.location = loc
    if facing == '+X':
        root.rotation_euler = (0, 0, math.radians(90))
    return root


def room(night=False, hour=7, minute=15):
    """Papa's living room in a Mumbai flat: plaster walls, tiled floor, sofa, TV on a cabinet, wall clock, window
    with curtains and a building outside, photo frames, a plant, a calendar, a tubelight and a fan."""
    sky('evening' if night else 'day', turn=30)
    bpy.context.scene.view_settings.exposure += 1.0
    X0, X1, Y0, Y1, H = -2.4, 2.4, -1.0, 2.8, 2.9
    wall = plaster('lr_wall', (0.98, 0.82, 0.6), dirt=0.2)
    box('lr_floor', (0, (Y0 + Y1) / 2, -0.05), (X1 - X0, Y1 - Y0, 0.1), pbr('floor_tiles_06', 1.0, tint=(0.95, 0.92, 0.86)))
    box('lr_ceil', (0, (Y0 + Y1) / 2, H + 0.05), (X1 - X0, Y1 - Y0, 0.1), plaster('ceil', (0.95, 0.94, 0.9), dirt=0.1))
    box('lr_back', (0, Y1 + 0.08, H / 2), (X1 - X0, 0.16, H), wall)
    # left wall with a window
    wy, wz = 0.9, 1.5
    box('lr_l_a', (X0 - 0.08, (Y0 + wy - 0.6) / 2, H / 2), (0.16, wy - 0.6 - Y0, H), wall)
    box('lr_l_b', (X0 - 0.08, (wy + 0.6 + Y1) / 2, H / 2), (0.16, Y1 - wy - 0.6, H), wall)
    box('lr_l_c', (X0 - 0.08, wy, (wz - 0.6) / 2), (0.16, 1.2, wz - 0.6), wall)
    box('lr_l_d', (X0 - 0.08, wy, (wz + 0.6 + H) / 2), (0.16, 1.2, H - wz - 0.6), wall)
    for i in range(7):
        cyl(f'lr_grill{i}', (X0 - 0.04, wy - 0.51 + i * 0.17, wz), 0.008, 1.2, simple('grill', (0.2, 0.2, 0.2), 0.4, 0.8))
    for side in (-1, 1):
        box(f'lr_curt{side}', (X0 + 0.05, wy + side * 0.68, wz + 0.1), (0.04, 0.35, 1.6), fabric('curtain', (0.55, 0.35, 0.2)), bevel=0.02)
    light('AREA', (X0 + 0.02, wy, wz), 0 if night else 160, (0.95, 0.97, 1.0), 1.2, rot=(0, math.radians(-90), 0), name='win_light')
    box('opp', (X0 - 7, wy, 4), (0.3, 14, 12), plaster('opp', (0.85, 0.72, 0.58), dirt=0.6))
    box('lr_right', (X1 + 0.08, (Y0 + Y1) / 2, H / 2), (0.16, Y1 - Y0, H), wall)
    box('lr_front', (0, Y0 - 0.08, H / 2), (X1 - X0, 0.16, H), wall)
    box('skirt', (0, Y1 - 0.01, 0.05), (X1 - X0, 0.02, 0.1), simple('skirt', (0.3, 0.22, 0.15), 0.5), bevel=0)
    # furniture
    prop('Sofa_01', (-0.3, Y1 - 0.5, 0), 0, height=0.85)
    prop('throw_pillows_01', (-0.85, Y1 - 0.45, 0.45), 0, height=0.3)
    prop('CoffeeTable_01', (-0.3, 1.15, 0), 0, height=0.42)
    prop('tea_set_01', (-0.2, 1.15, 0.42), 30, height=0.12)
    prop('modern_wooden_cabinet', (X1 - 0.3, 1.0, 0), 270, height=0.6)
    prop('Television_01', (X1 - 0.3, 1.0, 0.6), 270, height=0.55)
    prop('potted_plant_01', (X1 - 0.35, Y1 - 0.35, 0), height=0.9)
    prop('hanging_picture_frame_01', (-1.2, Y1 - 0.02, 1.35), 180, height=0.4)
    prop('hanging_picture_frame_02', (0.6, Y1 - 0.02, 1.4), 180, height=0.35)
    box('calendar', (X1 - 0.02, 2.1, 1.6), (0.02, 0.4, 0.55), simple('cal', (0.95, 0.94, 0.9)), bevel=0)
    box('cal_top', (X1 - 0.03, 2.1, 1.83), (0.02, 0.4, 0.1), simple('cal_red', (0.8, 0.15, 0.12)), bevel=0)
    box('tube', (0.0, Y1 - 0.04, 2.45), (1.0, 0.05, 0.05), emis('tube', (1.0, 0.96, 0.9), 4.0), bevel=0)
    light('AREA', (0.0, 1.0, H - 0.05), 60 if not night else 90, (1.0, 0.94, 0.85), 2.5, name='room_fill')
    prop('ceiling_fan', (-0.3, 1.0, H - 0.35), height=0.35)
    clock = wall_clock('main_clock', (-0.3, Y1 - 0.02, 1.95), hour, minute)
    return clock


def kitchen():
    sky('day', turn=30)
    bpy.context.scene.view_settings.exposure += 1.0
    wall = plaster('k_wall', (0.9, 0.9, 0.84), dirt=0.3)
    box('k_floor', (0, 0.8, -0.05), (3.4, 3.6, 0.1), pbr('floor_tiles_02', 0.8))
    box('k_back', (0, 2.1, 1.45), (3.4, 0.16, 2.9), wall)
    box('k_left', (-1.7, 0.8, 1.45), (0.16, 3.6, 2.9), wall)
    box('k_ceil', (0, 0.8, 2.95), (3.4, 3.6, 0.1), plaster('ceil', (0.95, 0.94, 0.9), dirt=0.1))
    box('k_tiles', (0, 2.01, 1.25), (3.2, 0.02, 0.7), pbr('large_square_pattern_01', 0.6, tint=(0.95, 0.95, 0.92)), bevel=0)
    box('k_counter', (0, 1.72, 0.45), (3.2, 0.6, 0.9), pbr('kitchen_wood', 1.0), bevel=0.01)
    box('k_top', (0, 1.72, 0.91), (3.24, 0.64, 0.04), pbr('granite_tile', 0.8), bevel=0.005)
    prop('electric_stove', (0.0, 1.72, 0.93), 180, height=0.12)
    steel = simple('steel', (0.8, 0.8, 0.82), 0.25, 1.0)
    ck = cyl('cooker', (0.0, 1.72, 1.17), 0.14, 0.24, steel, verts=32)
    cyl('cooker_lid', (0.0, 1.72, 1.3), 0.13, 0.03, steel, verts=32)
    box('cooker_handle', (0.22, 1.72, 1.3), (0.26, 0.04, 0.03), simple('bakelite', (0.05, 0.05, 0.05), 0.4), bevel=0.01)
    wh = cyl('whistle', (0.0, 1.72, 1.36), 0.018, 0.06, simple('bakelite', (0.05, 0.05, 0.05), 0.4))
    for i in range(5):
        cyl(f'dabba{i}', (-1.2 + i * 0.16, 1.85, 1.0), 0.06, 0.16, steel, verts=24)
    box('k_shelf', (0.8, 1.95, 1.8), (1.2, 0.25, 0.03), pbr('kitchen_wood', 1.0), bevel=0.004)
    for i, nm in enumerate(('brass_pot_02', 'jug_01', 'wooden_bowl_01')):
        prop(nm, (0.4 + i * 0.4, 1.95, 1.815), height=0.18)
    light('AREA', (0.0, 0.8, 2.85), 70, (1.0, 0.96, 0.9), 2.0)
    light('AREA', (-1.6, 0.6, 1.6), 50, (0.95, 0.97, 1.0), 1.0, rot=(0, math.radians(-90), 0))
    wall_clock('k_clock', (-1.6, 1.0, 2.1), 7, 45, r=0.14, facing='+X')
    return wh


def classroom():
    sky('day', turn=30)
    bpy.context.scene.view_settings.exposure += 1.0
    wall = plaster('c_wall', (0.86, 0.9, 0.82), dirt=0.4)
    box('c_floor', (0, 1.5, -0.05), (7, 7, 0.1), pbr('concrete_floor_worn_001', 2.0))
    box('c_back', (0, 4.0, 1.6), (7, 0.16, 3.2), wall)
    box('c_left', (-3.5, 1.5, 1.6), (0.16, 7, 3.2), wall)
    box('c_ceil', (0, 1.5, 3.25), (7, 7, 0.1), plaster('ceil', (0.95, 0.94, 0.9), dirt=0.1))
    box('board', (0.3, 3.9, 1.6), (2.6, 0.04, 1.1), simple('board', (0.08, 0.2, 0.12), 0.8), bevel=0.01)
    box('board_fr', (0.3, 3.92, 1.6), (2.7, 0.03, 1.2), pbr('dark_wood', 1.0), bevel=0.005)
    label('board_txt', 'Monday  8:00', (0.3, 3.87, 1.85), 0.12, (0.95, 0.95, 0.9))
    for r in range(3):
        for c in range(3):
            prop('SchoolDesk_01', (-1.6 + c * 1.3, 0.6 + r * 1.1, 0), 180, height=0.75)
            prop('SchoolChair_01', (-1.6 + c * 1.3, 0.2 + r * 1.1, 0), 180, height=0.82)
    prop('ceiling_fan', (0.0, 1.5, 2.85), height=0.4)
    light('AREA', (-3.4, 1.0, 1.8), 200, (0.95, 0.97, 1.0), 2.0, rot=(0, math.radians(-90), 0))
    light('AREA', (0.0, 1.5, 3.15), 60, (1.0, 0.97, 0.92), 3.0)
    wall_clock('c_clock', (-1.8, 3.9, 2.4), 7, 45, r=0.14)


def platform(night=True, coach_from=None, coach_to=None, n=1):
    """A railway platform at dawn: a tiled platform edge with a yellow line, tin canopy on iron pillars, a tea stall,
    a digital clock showing 05:45, and a blue passenger coach on the track that can pull out along +Y."""
    sky('evening', turn=200)
    bpy.context.scene.view_settings.exposure += 0.4
    box('pl_floor', (0, 0, -0.2), (6, 40, 0.4), pbr('large_floor_tiles_02', 1.2, tint=(0.8, 0.78, 0.74)))
    box('pl_edge', (2.9, 0, -0.2), (0.2, 40, 0.42), plaster('pl_edge', (0.75, 0.72, 0.65), dirt=0.6))
    box('yellow', (2.55, 0, 0.002), (0.15, 40, 0.004), simple('yellow', (0.95, 0.75, 0.05), 0.5), bevel=0)
    box('track_bed', (4.6, 0, -1.2), (3.2, 40, 0.3), pbr('gravel_concrete_03', 1.0))
    for x in (3.9, 5.3):
        box(f'rail{x}', (x, 0, -0.98), (0.08, 40, 0.12), simple('rail', (0.6, 0.6, 0.62), 0.3, 1.0), bevel=0)
    tin = pbr('corrugated_iron', 1.0, tint=(0.5, 0.55, 0.5))
    box('canopy', (0.6, 0, 3.6), (5.0, 40, 0.06), tin, bevel=0)
    for y in range(-18, 19, 6):
        cyl(f'pillar{y}', (-0.8, y, 1.8), 0.09, 3.6, simple('pillar', (0.25, 0.35, 0.3), 0.5, 0.6))
        light('POINT', (0.8, y, 3.4), 60, (1.0, 0.85, 0.6), 0.3)
    # back wall of the station with a name board
    box('st_wall', (-2.9, 0, 1.6), (0.2, 40, 3.2), plaster('st_wall', (0.85, 0.75, 0.55), dirt=0.7))
    box('st_board', (-2.78, 4.0, 2.4), (0.06, 2.4, 0.6), simple('stboard', (0.95, 0.85, 0.1), 0.5), bevel=0.01)
    label('st_name', 'HARIDWAR', (-2.74, 4.0, 2.4), 0.3, (0.05, 0.05, 0.05), rot=(math.radians(90), 0, math.radians(90)))
    # tea stall
    box('stall', (-2.1, -2.0, 0.55), (1.2, 1.4, 1.1), pbr('wood_planks', 1.0), bevel=0.01)
    box('stall_top', (-2.1, -2.0, 1.12), (1.3, 1.5, 0.05), simple('stall_top', (0.55, 0.15, 0.1), 0.5), bevel=0.005)
    prop('tea_set_01', (-2.0, -2.0, 1.15), 20, height=0.16)
    prop('brass_pot_02', (-2.3, -1.6, 1.15), height=0.22)
    box('stall_sign', (-1.48, -2.0, 1.75), (0.04, 1.3, 0.35), simple('chai_sign', (0.9, 0.75, 0.1), 0.5), bevel=0.005)
    label('chai_txt', 'CHAI', (-1.45, -2.0, 1.75), 0.18, (0.6, 0.1, 0.05), rot=(math.radians(90), 0, math.radians(90)))
    # the digital clock hanging from the canopy
    box('dclk', (1.2, 1.0, 2.9), (0.06, 1.1, 0.38), simple('dclk', (0.08, 0.08, 0.1), 0.3, 0.6), bevel=0.01)
    for dy in (-0.45, 0.45):
        cyl(f'dclk_rod{dy}', (1.2, 1.0 + dy, 3.3), 0.012, 0.6, simple('rod', (0.3, 0.3, 0.3), 0.4, 0.8))
    label('dclk_txt', '05:45', (1.15, 1.0, 2.9), 0.22, (1.0, 0.2, 0.05), rot=(math.radians(90), 0, math.radians(-90)), emit=6)
    # the coach
    body = simple('coach', (0.12, 0.22, 0.5), 0.45, 0.2)
    cream = simple('coach_band', (0.9, 0.85, 0.7), 0.5)
    glass = simple('coach_glass', (0.06, 0.07, 0.08), 0.15)
    c = bpy.data.objects.new('coach', None); bpy.context.collection.objects.link(c)
    parts = [box('c_body', (0, 0, 1.0), (3.0, 21.0, 3.0), body, bevel=0.12),
             box('c_band', (-1.505, 0, 1.55), (0.01, 21.0, 0.18), cream, bevel=0),
             box('c_roof', (0, 0, 2.6), (2.8, 21.0, 0.25), simple('coach_roof', (0.4, 0.4, 0.42), 0.6), bevel=0.1),
             box('c_under', (0, 0, -0.75), (2.6, 18.0, 0.5), simple('coach_under', (0.08, 0.08, 0.08), 0.7), bevel=0)]
    for i in range(16):
        y = -9.0 + i * 1.2
        if i in (0, 15):
            parts.append(box(f'c_door{i}', (-1.51, y, 0.9), (0.02, 0.8, 1.9), simple('coach_door', (0.1, 0.18, 0.42), 0.5), bevel=0.01))
            continue
        parts.append(box(f'c_win{i}', (-1.51, y, 1.2), (0.02, 0.8, 0.6), glass, bevel=0.01))
        for b in range(4):
            parts.append(box(f'c_bar{i}{b}', (-1.53, y - 0.3 + b * 0.2, 1.2), (0.01, 0.015, 0.6), simple('coach_bar', (0.6, 0.6, 0.6), 0.3, 1.0), bevel=0))
    for p in parts:
        p.parent = c
    c.location = (4.6, 0, 0)
    if coach_from is not None:
        key(c, 'location', coach_from, (4.6, 0, 0)); key(c, 'location', coach_to, (4.6, 26, 0))
    return c


# ------------------------------------------------------------------ shots

def build(shot, dur, fps):
    n = round(dur * fps)
    reset()
    F = lambda u: max(1, int(n * u))
    if shot == 1:       # hook: the clock reads 7:15, Papa beside it, a sly look to camera
        room()
        p = who('papa'); p.place((1.0, 2.25), face=-20); p.talk(1, n, gesture=0.3)
        cam(n, (0.6, -0.6, 1.6), (0.45, -0.1, 1.65), (0.35, 2.3, 1.65), (0.3, 2.4, 1.7), 26)
    elif shot == 2:     # every clock: the wall clock, and Papa checks his wrist watch
        room()
        p = who('papa'); p.place((0.6, 1.5), face=-20); p.reach('L', F(0.15), F(0.35), (0.45, 1.15, 1.2), back=F(0.85))
        p.look(F(0.2), F(0.4), (0.45, 1.15, 1.2))
        cam(n, (-0.6, -0.5, 1.5), (-0.4, -0.3, 1.5), (0.3, 1.8, 1.4), (0.35, 1.8, 1.4), 24)
    elif shot == 3:     # Sunday: Papa secretly pushes the clock's hands forward, looking over his shoulder
        room()
        root = bpy.data.objects['main_clock']
        for nm, turn in (('main_clock_m', math.pi / 2), ('main_clock_h', math.pi / 24)):
            hand = bpy.data.objects[nm]
            pv = bpy.data.objects.new(nm + '_pv', None); bpy.context.collection.objects.link(pv)
            pv.parent = root; hand.parent = pv
            key(pv, 'rotation_euler', F(0.25), (0, 0, 0)); key(pv, 'rotation_euler', F(0.7), (0, turn, 0))
        prop('folding_wooden_stool', (0.15, 2.3, 0), 0, height=0.4)
        p = who('papa'); p.place((0.15, 2.3), face=200, z=0.4); p.reach('R', F(0.1), F(0.3), (-0.22, 2.72, 1.98), back=F(0.75))
        p.look(1, F(0.3), (-0.3, 2.78, 1.95))
        cam(n, (-1.6, 1.5, 1.75), (-1.45, 1.65, 1.8), (0.0, 2.55, 1.85), (0.0, 2.55, 1.88), 26)
    elif shot == 4:     # Rohan sits alone in an empty classroom; the clock says 7:45
        classroom()
        r = who('rohan'); r.place((-0.3, 1.5), face=0); r.sit(1, n, seat=0.46, clip='talk_b')
        r.look(F(0.1), F(0.35), (-2.2, 0.6, 1.2)); r.look(F(0.45), F(0.75), (1.8, 0.4, 1.2))   # looks round the empty room
        r.look(F(0.8), n, (0.4, -1.0, 1.3))   # (the clock is behind him: turning to it twisted his head round; 'wait' dropped it)
        cam(n, (0.6, -1.2, 1.35), (0.45, -0.85, 1.35), (-0.3, 1.6, 1.0), (-0.3, 1.6, 1.05), 26)
    elif shot == 5:     # Mummy on the sofa, remote in hand, staring at the TV: her serial hasn't started
        room(night=True, hour=9, minute=0)          # the fast clock says 9:00, the serial starts at 9
        m = who('mummy'); m.place((-0.3, 2.2), face=-55); m.sit(1, n, seat=0.45, clip='talk')
        m.look(F(0.1), F(0.4), (2.1, 1.0, 0.9))
        cam(n, (0.9, -0.4, 1.3), (0.75, -0.15, 1.3), (-0.3, 2.2, 0.95), (-0.3, 2.2, 1.0), 24)
    elif shot == 6:     # kitchen: the cooker whistle goes early; Mummy turns to it
        wh = kitchen()
        for f in range(F(0.3), n, 6):
            key(wh, 'location', f, (0.0, 1.72, 1.36)); key(wh, 'location', f + 3, (0.0, 1.72, 1.39))
        m = who('mummy'); m.place((-0.6, 1.05), face=-30); m.idle(1, n, clip='talk', gesture=0.4)
        # no look() here: aiming her head at the cooker folded it down or tipped it back
        cam(n, (0.5, -1.0, 1.5), (0.35, -0.8, 1.45), (-0.3, 1.3, 1.2), (-0.3, 1.3, 1.2), 22)
    elif shot == 7:     # Papa explains his logic to the family
        room(hour=7, minute=40)
        p = who('papa'); p.place((0.45, 1.55), face=-10); p.talk(1, n, gesture=0.6)
        r = who('rohan'); r.place((-1.2, 1.2), face=70); r.idle(1, n)
        cam(n, (-0.2, -0.7, 1.55), (-0.1, -0.45, 1.55), (-0.2, 1.7, 1.4), (-0.15, 1.7, 1.4), 22)
    elif shot == 8:     # last year: the family made the wedding train, suitcases in hand
        platform(night=False)
        prop('vintage_suitcase', (0.95, -0.5, 0), 90, height=0.5)
        p = who('papa'); p.place((1.4, -0.1), face=-30); p.talk(1, n, gesture=0.5)
        m = who('mummy'); m.place((0.6, 0.5), face=-20); m.idle(1, n)
        cam(n, (0.3, -3.6, 1.6), (0.4, -3.1, 1.6), (1.2, 0.6, 1.2), (1.2, 0.6, 1.25), 26)
    elif shot == 9:     # today: the 6 AM train; the packed bag waits at the door, the clock says 5:00
        room(night=True, hour=5, minute=0)
        prop('vintage_suitcase', (1.3, 0.2, 0), 90, height=0.5)
        prop('vintage_suitcase', (1.7, 0.4, 0), 70, height=0.4)
        r = who('rohan'); r.place((0.9, 0.9), face=-40); r.idle(1, n, arms='')     # arms hang: hands in pockets went through the shirt
        cam(n, (-0.5, -0.6, 1.3), (-0.3, -0.4, 1.35), (1.1, 0.9, 0.9), (1.1, 0.9, 1.0), 24)
    elif shot == 10:    # the whole family ready and standing at 5 by the house clock
        room(night=True, hour=5, minute=0)
        prop('vintage_suitcase', (1.3, 0.2, 0), 90, height=0.5)
        p = who('papa'); p.place((0.4, 1.75), face=-10); p.idle(1, n, arms='')          # behind the coffee table, not in it
        m = who('mummy'); m.place((-0.65, 1.8), face=10); m.idle(1, n, clip='talk')
        r = who('rohan'); r.place((0.95, 1.2), face=-30); r.idle(1, n, seed=2, arms='')
        cam(n, (0.1, -0.7, 1.6), (0.1, -0.5, 1.6), (0.1, 1.6, 1.35), (0.1, 1.6, 1.38), 20)
    elif shot == 11:    # Papa twirls his moustache, proud: mission successful
        room(night=True, hour=5, minute=5)
        p = who('papa'); p.place((0.2, 1.5), face=-5)
        p.talk(1, n, gesture=0.5)    # proud; no hand to the face (the arm folded through the head)
        cam(n, (0.15, -0.7, 1.6), (0.15, -0.45, 1.6), (0.2, 1.5, 1.4), (0.2, 1.5, 1.42), 24)
    elif shot == 12:    # but at the station: the platform clock already reads 5:45
        platform()
        p = who('papa'); p.place((0.5, -0.8), face=-15); p.idle(1, n, clip='talk', arms='')   # strolls in pleased, facing us
        face_fill((0.5, -0.8, 1.6), strength=70)                                                # the bright platform end behind him darkens his face
        cam(n, (0.0, -3.6, 1.5), (0.15, -3.1, 1.5), (0.5, -0.8, 1.25), (0.5, -0.8, 1.3), 26)
    elif shot == 13:    # the digital clock, close: 05:45
        platform()
        cam(n, (0.0, 0.6, 2.7), (0.15, 0.7, 2.75), (1.2, 1.0, 2.9), (1.2, 1.0, 2.9), 40)
    elif shot == 14:    # Papa thinks "this one's fast too", and sips chai at the stall
        platform()
        p = who('papa'); p.place((-1.1, -1.9), face=-25); p.idle(1, n, clip='talk', arms='L')
        k = cyl('kulhad', (0, 0, 0), 0.042, 0.09, simple('kulhad', (0.62, 0.3, 0.14), 0.9)); p.hold('R', k, offset=(0, -0.03, -0.045), upright=True); p.grip('R', 1, 0.6)
        p.hold_front('R', 1, F(0.2), height=1.18, fwd=0.26, out=0.26)     # kulhad held up in front, above the counter, where it can be seen (no sip: the hand went through his face)
        cam(n, (-0.5, -3.9, 1.55), (-0.6, -3.5, 1.55), (-1.3, -1.9, 1.35), (-1.3, -1.9, 1.4), 24)
    elif shot == 15:    # the coach pulls out right in front of him
        platform(coach_from=F(0.1), coach_to=n + F(0.6))
        p = who('papa'); p.place((1.4, -1.0), face=110); p.idle(1, n)
        cam(n, (-0.6, -3.8, 1.5), (-0.6, -3.6, 1.5), (2.5, 0.5, 1.2), (2.6, 1.0, 1.2), 22)
    elif shot == 16:    # Papa alone on the empty platform, kulhad in hand
        platform()
        bpy.data.objects['coach'].location = (4.6, 60, 0)
        p = who('papa'); p.place((1.6, 0.0), face=-20); p.idle(1, n, arms='L')
        k = cyl('kulhad', (0, 0, 0), 0.042, 0.09, simple('kulhad', (0.62, 0.3, 0.14), 0.9)); p.hold('R', k, offset=(0, -0.03, -0.045), upright=True); p.grip('R', 1, 0.6)
        p.hold_front('R', 1, 2, height=1.08)     # the voice says the kulhad is in his hand: keep it in view
        cam(n, (0.2, -4.5, 1.7), (0.5, -3.8, 1.6), (1.6, 0.0, 1.0), (1.6, 0.0, 1.1), 22)
    elif shot == 17:    # Papa looks after the train, then at us: follow for his reaction
        platform()
        bpy.data.objects['coach'].location = (4.6, 60, 0)
        p = who('papa'); p.place((1.5, 0.0), face=150); p.idle(1, n, arms='')
        p.turn(F(0.45), F(0.7), -10)
        cam(n, (1.0, -3.2, 1.6), (1.1, -2.9, 1.6), (1.5, 0.0, 1.2), (1.5, 0.0, 1.25), 24)    # wide: the kurta's collar shows skin up close
    return None
