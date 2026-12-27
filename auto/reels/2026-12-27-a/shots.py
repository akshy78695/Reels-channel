"""Sukhe Kuen Ka Lalten - 3D folk horror short with MakeHuman characters,
Poly Haven textures/props, dual lighting (cold moonlit blue vs warm haunted amber lantern),
and eerie atmospheric staging.
"""
import math, random
import bpy
from mathutils import Vector
from toon import *
from city import *
from people import *

RNG = random.Random(42)

def stone_well(base_loc=(0, 0, 0)):
    """A realistic stone village well with aged stone parapet, deep inner shaft, wooden crossbeam,
    pulley and dry leaves around."""
    bx, by, bz = base_loc
    stone_m = pbr('rustic_stone_wall_02', meters=1.5, tint=(0.6, 0.58, 0.55))
    wood_m = pbr('wood_table_worn', meters=1.2, tint=(0.3, 0.22, 0.15))
    dark_shaft = mat('shaft_dark', (0.015, 0.015, 0.02), rough=0.95)

    # Circular stone parapet (made of curved segments)
    r_outer = 1.35
    r_inner = 1.05
    height = 0.95
    segs = 16
    for i in range(segs):
        ang = i * (2 * math.pi / segs)
        ang_mid = ang + math.pi / segs
        cx = bx + (r_outer + r_inner) / 2 * math.cos(ang_mid)
        cy = by + (r_outer + r_inner) / 2 * math.sin(ang_mid)
        w = 2 * r_outer * math.sin(math.pi / segs) * 1.05
        box(f'well_stone_{i}', (cx, cy, bz + height / 2), (w, 0.32, height), stone_m, bevel=0.03, rot=(0, 0, ang_mid))

    # Deep inner hole
    cyl('well_pit', (bx, by, bz - 3.0), r_inner, 6.2, dark_shaft, verts=24, outline=0)

    # Well base platform (mossy stone rim)
    box('well_platform', (bx, by, bz - 0.05), (3.6, 3.6, 0.1), pbr('cracked_concrete_wall', meters=2.0), bevel=0.02)

    # Two wooden upright beams and a crossbeam for the rope pulley
    cyl('post_l', (bx - 1.2, by, bz + 1.3), 0.07, 2.6, wood_m, verts=12)
    cyl('post_r', (bx + 1.2, by, bz + 1.3), 0.07, 2.6, wood_m, verts=12)
    cyl('crossbeam', (bx, by, bz + 2.5), 0.07, 2.6, wood_m, rot=(0, math.radians(90), 0), verts=12)

    # Pulley wheel in the middle
    torus('pulley_wheel', (bx, by, bz + 2.3), 0.16, 0.03, mat('pulley_metal', (0.2, 0.2, 0.22), metal=0.8), rot=(math.radians(90), 0, 0))

    # Props around the well
    try:
        prop('dead_tree_trunk', (bx - 2.8, by + 1.5, bz), rot_z=35, height=2.4)
        prop('dry_branches_medium_01', (bx + 2.2, by - 1.2, bz), rot_z=110, height=0.7)
        prop('brass_pot_02', (bx + 1.25, by + 0.4, bz + height), rot_z=15, height=0.32)
    except Exception:
        pass


def ground_set(size=25.0):
    """Outdoor deserted village edge ground with dark earth, scattered stones and weeds."""
    ground_m = pbr('forest_ground_04', meters=3.0, tint=(0.4, 0.38, 0.32))
    box('ground', (0, 0, -0.06), (size, size, 0.12), ground_m, outline=0)


def village_surroundings():
    """Background trees, mud huts in silhouette, ruined village wall."""
    wall_m = pbr('brown_mud_dry', meters=2.0, tint=(0.45, 0.4, 0.35))
    box('ruin_wall_1', (-6.0, 5.0, 1.2), (7.0, 0.4, 2.4), wall_m, bevel=0.04)
    box('ruin_wall_2', (5.5, 6.0, 1.0), (6.0, 0.4, 2.0), wall_m, bevel=0.04)
    # Silhouette trees
    tree((-5.0, 7.5), h=7.5, seed=1)
    tree((4.5, 8.0), h=6.5, seed=2)
    tree((0.0, 9.5), h=8.0, seed=3)


def eerie_lantern(name='lanten', loc=(0, 0, 1.0), glow=True, cold=False):
    """Old brass hurricane lantern with an emitting flame and point light."""
    brass_m = mat(name + '_brass', (0.45, 0.35, 0.18), rough=0.35, metal=0.7)
    glass_m = mat(name + '_glass', (0.8, 0.85, 0.85), rough=0.1, emit=0.1)

    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)

    # Base tank
    cyl(name + '_base', (loc[0], loc[1], loc[2] + 0.06), 0.11, 0.12, brass_m, verts=16)
    # Glass globe
    sph(name + '_globe', (loc[0], loc[1], loc[2] + 0.22), 0.1, glass_m, scale=(0.85, 0.85, 1.2))
    # Metal chimney & cap
    cyl(name + '_cap', (loc[0], loc[1], loc[2] + 0.36), 0.08, 0.08, brass_m, verts=16)
    # Wire guard
    torus(name + '_guard', (loc[0], loc[1], loc[2] + 0.22), 0.105, 0.008, brass_m)

    if glow:
        if cold:
            flame_col = (0.2, 0.75, 1.0)
            flame_emis = emis(name + '_flame_m', flame_col, 8.0)
            sph(name + '_flame', (loc[0], loc[1], loc[2] + 0.2), 0.035, flame_emis, scale=(0.6, 0.6, 1.4), outline=0)
            light('POINT', (loc[0], loc[1], loc[2] + 0.22), energy=70, col=flame_col, size=0.15, name=name + '_light')
        else:
            flame_col = (1.0, 0.55, 0.12)
            flame_emis = emis(name + '_flame_m', flame_col, 10.0)
            sph(name + '_flame', (loc[0], loc[1], loc[2] + 0.2), 0.035, flame_emis, scale=(0.6, 0.6, 1.4), outline=0)
            light('POINT', (loc[0], loc[1], loc[2] + 0.22), energy=95, col=flame_col, size=0.15, name=name + '_light')

    return root


def torch_prop(name='torch_light', loc=(0, 0, 1.0), dir_rot=(0, 0, 0)):
    """Flashlight with a spot beam."""
    body_m = mat('torch_body', (0.1, 0.1, 0.12), rough=0.4, metal=0.5)
    t = cyl(name + '_cyl', loc, 0.03, 0.22, body_m, rot=dir_rot)
    sp = light('SPOT', loc, energy=220, col=(0.85, 0.92, 1.0), size=0.08, rot=dir_rot, name=name + '_beam')
    sp.data.spot_size = math.radians(35)
    sp.data.spot_blend = 0.25
    return t


def build(shot, dur, fps):
    n = round(dur * fps)
    reset()

    # Base horror moonlight atmosphere for all shots
    world((0.02, 0.03, 0.06), strength=0.25)
    light('SUN', (5, -10, 15), 0.5, (0.45, 0.55, 0.8), size=0.1, rot=(math.radians(55), 0, math.radians(-35)))

    # -------------------------------------------------------------------------
    # Shot 1: Climax hook cold open - Extreme close up of the glowing floating lantern
    # hovering right at the dark stone rim, eerie mist / blue shadow behind.
    if shot == 1:
        ground_set()
        stone_well()
        village_surroundings()
        eerie_lantern('hook_lantern', loc=(0.6, 0.8, 1.05), glow=True, cold=False)

        cam, tgt = camera(35)
        # Slow creeping push-in on the lantern and dark well rim
        key(cam, 'location', 1, (0.4, -0.6, 1.25))
        key(cam, 'location', n, (0.52, 0.15, 1.15))
        tgt.location = (0.6, 0.8, 1.05)
        face_fill((0.6, 0.8, 1.05), strength=25, side=1)
        return None

    # -------------------------------------------------------------------------
    # Shot 2: Wide shot of the desolate 50-year-old abandoned well under pale moonlight.
    if shot == 2:
        ground_set()
        stone_well()
        village_surroundings()

        cam, tgt = camera(28)
        key(cam, 'location', 1, (-3.8, -5.2, 2.5))
        key(cam, 'location', n, (-3.1, -4.2, 2.1))
        tgt.location = (0, 0, 0.8)
        return None

    # -------------------------------------------------------------------------
    # Shot 3: Village elders' warning remembered - Villager in kurta gesturing caution.
    if shot == 3:
        ground_set()
        p = person('chacha', look='man_middle', outfit='kurta_pyjama', outfit_color=(0.85, 0.8, 0.72), facial='moustache', style='cartoon')
        p.place((0, 0), face=0)
        p.talk(1, n, gesture=0.28)
        face_fill((0, 0, 1.6), strength=45, side=-1)

        # Background hut doorway
        box('hut_door', (0, 1.8, 1.3), (1.4, 0.1, 2.4), pbr('wood_table_worn', meters=1.0))
        box('hut_wall', (0, 1.85, 1.5), (6.0, 0.2, 3.0), pbr('brown_mud_dry', meters=2.0))
        light('POINT', (-0.9, 1.2, 1.8), 35, (1.0, 0.65, 0.25))

        cam, tgt = camera(35)
        key(cam, 'location', 1, (0.2, -2.4, 1.55))
        key(cam, 'location', n, (0.1, -1.9, 1.52))
        tgt.location = (0, 0, 1.45)
        return None

    # -------------------------------------------------------------------------
    # Shot 4: Vikram (young man) dismissive, folding hands or shaking head.
    if shot == 4:
        ground_set()
        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((0, 0), face=-20)
        v.idle(1, n, clip='talk_b')
        face_fill((0, 0, 1.65), strength=55, side=1)

        cam, tgt = camera(38)
        key(cam, 'location', 1, (-0.6, -2.2, 1.6))
        key(cam, 'location', n, (-0.4, -1.7, 1.6))
        tgt.location = (0, 0, 1.5)
        return None

    # -------------------------------------------------------------------------
    # Shot 5: Midnight arrival - Vikram walks through overgrown weeds holding torch towards the well.
    if shot == 5:
        ground_set()
        stone_well()
        village_surroundings()

        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-3.2, -3.8), face=130)
        v.walk(1, n, (-1.2, -1.8), step=0.58)

        # Torch beam in hand
        torch_prop('vik_torch', loc=(-1.8, -2.4, 1.1), dir_rot=(math.radians(70), 0, math.radians(40)))

        cam, tgt = camera(30)
        key(cam, 'location', 1, (-4.5, -6.0, 2.2))
        key(cam, 'location', n, (-3.2, -4.5, 1.9))
        tgt.location = (-0.5, -0.8, 0.9)
        return None

    # -------------------------------------------------------------------------
    # Shot 6: 12:00 AM clock strike / Vikram shining torch down the black gaping mouth of the well.
    if shot == 6:
        ground_set()
        stone_well()

        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-0.8, -1.2), face=45)
        v.idle(1, n, clip='look_around')
        face_fill((-0.8, -1.2, 1.6), strength=45, side=-1)

        # Strong torch beam angled down inside the well
        torch_prop('well_torch', loc=(-0.6, -0.9, 1.15), dir_rot=(math.radians(120), 0, math.radians(35)))

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-1.8, -2.8, 2.1))
        key(cam, 'location', n, (-1.3, -2.0, 1.7))
        tgt.location = (0, 0, 0.5)
        return None

    # -------------------------------------------------------------------------
    # Shot 7: The deep pit - an amber glow emerges from the dark depths, floating upward!
    if shot == 7:
        stone_well()
        lan = eerie_lantern('deep_lantern', loc=(0, 0, -2.8), glow=True)
        # Key the lantern floating up from -2.8m to -0.3m
        key(lan, 'location', 1, (0, 0, -2.8))
        key(lan, 'location', n, (0, 0, -0.3))

        cam, tgt = camera(35)
        # Top-down looking into the well abyss
        key(cam, 'location', 1, (0.0, -0.1, 2.2))
        key(cam, 'location', n, (0.0, -0.05, 1.8))
        tgt.location = (0, 0, -1.0)
        return None

    # -------------------------------------------------------------------------
    # Shot 8: Vikram's reaction - shocked, freezing in place as the light rises without rope.
    if shot == 8:
        ground_set()
        stone_well()
        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-0.9, -0.9), face=45)
        v.idle(1, n, clip='wait')
        # Amber glow illuminating his face from below
        light('POINT', (-0.2, -0.2, 0.8), 75, (1.0, 0.6, 0.15))
        face_fill((-0.9, -0.9, 1.6), strength=30, side=-1)

        cam, tgt = camera(40)
        key(cam, 'location', 1, (-1.8, -1.6, 1.7))
        key(cam, 'location', n, (-1.4, -1.3, 1.65))
        tgt.location = (-0.9, -0.9, 1.55)
        return None

    # -------------------------------------------------------------------------
    # Shot 9: The lantern lands smoothly on the stone ledge by itself.
    if shot == 9:
        stone_well()
        lan = eerie_lantern('resting_lantern', loc=(0.3, 0.95, 1.05), glow=True)
        # Gentle settle
        key(lan, 'location', 1, (0.3, 0.95, 1.4))
        key(lan, 'location', int(n * 0.7), (0.3, 0.95, 1.05))
        key(lan, 'location', n, (0.3, 0.95, 1.05))

        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.2, -0.5, 1.4))
        key(cam, 'location', n, (0.1, 0.2, 1.2))
        tgt.location = (0.3, 0.95, 1.1)
        return None

    # -------------------------------------------------------------------------
    # Shot 10: Vikram suspecting a prank, smirking and stepping closer.
    if shot == 10:
        ground_set()
        stone_well()
        eerie_lantern('rest_lan10', loc=(0.3, 0.95, 1.05), glow=True)

        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-0.7, -0.5), face=65)
        v.idle(1, n, clip='talk')
        face_fill((-0.7, -0.5, 1.6), strength=50, side=1)

        cam, tgt = camera(32)
        key(cam, 'location', 1, (-1.8, -1.8, 1.6))
        key(cam, 'location', n, (-1.3, -1.2, 1.45))
        tgt.location = (-0.2, 0.2, 1.1)
        return None

    # -------------------------------------------------------------------------
    # Shot 11: Reaching hand - Vikram extends his hand towards the flickering flame.
    if shot == 11:
        ground_set()
        stone_well()
        eerie_lantern('lan11', loc=(0.1, 0.85, 1.05), glow=True)

        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-0.3, 0.3), face=65)
        v.reach('R', int(n * 0.15), int(n * 0.6), (0.05, 0.8, 1.25), hold_frames=int(n * 0.3))
        face_fill((-0.3, 0.3, 1.6), strength=40, side=-1)

        cam, tgt = camera(42)
        key(cam, 'location', 1, (-0.7, 0.0, 1.45))
        key(cam, 'location', n, (-0.45, 0.35, 1.35))
        tgt.location = (0.05, 0.8, 1.2)
        return None

    # -------------------------------------------------------------------------
    # Shot 12: The Reversal! The flame turns ice-blue and emits frost mist!
    if shot == 12:
        ground_set()
        stone_well()
        # Cold ice-blue glowing lantern
        eerie_lantern('lan_ice', loc=(0.1, 0.85, 1.05), glow=True, cold=True)

        # Frost particles / cold light
        light('POINT', (0.1, 0.85, 1.3), 110, (0.1, 0.8, 1.0), size=0.25)

        cam, tgt = camera(45)
        key(cam, 'location', 1, (-0.4, 0.3, 1.35))
        key(cam, 'location', n, (-0.25, 0.5, 1.25))
        tgt.location = (0.1, 0.85, 1.25)
        return None

    # -------------------------------------------------------------------------
    # Shot 13: Re-hook ("Asli twist abhi baaki hai") - Vikram gasps, pulls his hand back in horror.
    if shot == 13:
        ground_set()
        stone_well()
        eerie_lantern('lan13', loc=(0.1, 0.85, 1.05), glow=True, cold=True)

        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-0.3, 0.3), face=65)
        v.idle(1, n, clip='wait')
        # Back off hand
        v.hand_at('R', 1, (0.2, -0.15, 1.1))
        face_fill((-0.3, 0.3, 1.65), strength=60, side=-1)

        cam, tgt = camera(35)
        key(cam, 'location', 1, (-1.2, -0.6, 1.7))
        key(cam, 'location', n, (-0.9, -0.2, 1.65))
        tgt.location = (-0.3, 0.3, 1.55)
        return None

    # -------------------------------------------------------------------------
    # Shot 14: Crunching leaves behind him - Close up on dried leaves and a shadowed foot.
    if shot == 14:
        ground_set()
        # Dry branches and leaves
        try:
            prop('dry_branches_medium_01', (0, 0, 0), height=0.5)
        except Exception:
            pass
        # Ghostly foot hovering just above leaves
        old_leg = box('ghost_foot', (0.1, 0.2, 0.35), (0.12, 0.28, 0.6), mat('ghost_cloth', (0.3, 0.32, 0.35)))
        key(old_leg, 'location', 1, (0.1, 0.5, 0.45))
        key(old_leg, 'location', n, (0.1, 0.1, 0.35))

        cam, tgt = camera(35)
        key(cam, 'location', 1, (-0.8, -0.6, 0.6))
        key(cam, 'location', n, (-0.6, -0.3, 0.45))
        tgt.location = (0.1, 0.1, 0.25)
        return None

    # -------------------------------------------------------------------------
    # Shot 15: The Old Man figure in worn dhoti/kurta holding another lantern, glowing yellow eyes!
    if shot == 15:
        ground_set()
        village_surroundings()

        baba = person('old_baba', look='man_old', outfit='kurta_pyjama', outfit_color=(0.35, 0.35, 0.38), style='cartoon')
        baba.place((0, 1.8), face=0, z=0.55)  # Hovering in air!
        baba.idle(1, n, clip='talk')

        # Glowing yellow demonic eyes
        eye_emis = emis('glow_eyes', (1.0, 0.9, 0.1), 12.0)
        sph('eye_l', (-0.035, 1.68, 2.08), 0.015, eye_emis, outline=0)
        sph('eye_r', (0.035, 1.68, 2.08), 0.015, eye_emis, outline=0)

        # Baba holds another glowing lantern
        eerie_lantern('baba_lantern', loc=(-0.35, 1.55, 1.3), glow=True)
        face_fill((0, 1.8, 2.05), strength=35, side=-1)

        cam, tgt = camera(35)
        key(cam, 'location', 1, (0.3, -0.5, 1.8))
        key(cam, 'location', n, (0.15, 0.4, 1.95))
        tgt.location = (0, 1.8, 1.9)
        return None

    # -------------------------------------------------------------------------
    # Shot 16: Vikram spins around and sees the old man floating 2 feet off the ground!
    if shot == 16:
        ground_set()
        stone_well()

        v = person('vikram', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-0.4, 0.2), face=180)
        v.idle(1, n, clip='wait')

        baba = person('old_baba_wide', look='man_old', outfit='kurta_pyjama', outfit_color=(0.35, 0.35, 0.38), style='cartoon')
        baba.place((0.6, 2.0), face=0, z=0.6)  # Floating visibly above the floor
        baba.idle(1, n, clip='talk')

        # Glowing eyes
        eye_emis = emis('glow_eyes_w', (1.0, 0.9, 0.1), 12.0)
        sph('eye_lw', (0.565, 1.88, 2.13), 0.015, eye_emis, outline=0)
        sph('eye_rw', (0.635, 1.88, 2.13), 0.015, eye_emis, outline=0)

        eerie_lantern('baba_lan_w', loc=(0.25, 1.75, 1.35), glow=True)

        cam, tgt = camera(26)
        key(cam, 'location', 1, (-1.8, -1.8, 1.5))
        key(cam, 'location', n, (-1.2, -1.1, 1.45))
        tgt.location = (0.2, 1.2, 1.4)
        return None

    # -------------------------------------------------------------------------
    # Shot 17: Dramatic Cliffhanger & Follow ask - Camera orbits Vikram looking back at the floating ghost!
    if shot == 17:
        ground_set()
        stone_well()

        v = person('vikram_end', look='man_young', clothes=('male_casualsuit04', 'shoes02'), hair='short04', style='real', tone='wheatish')
        v.place((-0.2, 0.1), face=180)
        v.idle(1, n, clip='wait')
        face_fill((-0.2, 0.1, 1.6), strength=50, side=1)

        baba = person('baba_end', look='man_old', outfit='kurta_pyjama', outfit_color=(0.35, 0.35, 0.38), style='cartoon')
        baba.place((0.5, 2.2), face=0, z=0.65)
        baba.idle(1, n, clip='talk')

        eye_emis = emis('glow_eyes_end', (1.0, 0.9, 0.1), 14.0)
        sph('eye_lend', (0.465, 2.08, 2.18), 0.015, eye_emis, outline=0)
        sph('eye_rend', (0.535, 2.08, 2.18), 0.015, eye_emis, outline=0)

        eerie_lantern('end_lan', loc=(0.15, 1.95, 1.4), glow=True)

        cam, tgt = camera(32)
        # Tense orbiting slow push-in framing both figures
        key(cam, 'location', 1, (-1.5, -1.2, 1.7))
        key(cam, 'location', n, (-0.8, -0.6, 1.55))
        tgt.location = (0.1, 1.1, 1.4)
        return None

    return None
