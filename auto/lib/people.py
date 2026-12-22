"""Real 3D people for the reels: detailed humans from MakeHuman (MPFB, CC0 assets) that move with a rig.

Used by a reel's shots.py together with toon.py:  from toon import *;  from people import *

    p = person('rakesh', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], hair='short02')
    p.place((0, 0), face=180)                 # metres; face = degrees, 0 = looking toward -Y (the camera side)
    p.walk(1, 60, (0, -2))                    # walk from where he stands to (0, -2) between frames 1 and 60
    p.reach('R', 60, 80, (0.4, -2.5, 1.2))    # right hand moves to that point (presses a button, takes a cup)
    p.hold('L', umbrella_obj)                 # an object follows the left hand
    p.look(1, 40, (0, -5, 1.6))               # head turns to look at a point
    p.idle(1, n)                              # breathing and small weight shifts between frames

Everything is keyed on frames, so a shot animates by fractions of its length like the rest of the reel.
The body is driven by targets (feet, hands, head), which keeps the moves physically sensible: feet stay
planted while walking, hands go where the story needs them.
Needs MPFB in Blender's extension folder and the asset pack in its user data folder: see auto/chars/setup.py.
"""
import importlib, math, os
import bpy
from mathutils import Vector, Euler

_HS = _AS = None
LOOKS = {
    # macro sliders (0..1) and the skin each look uses. Race mix tuned for South Asian faces.
    'man_young':    dict(gender=1.0, age=0.5, weight=0.5, muscle=0.5, height=0.5, skin='young_asian_male',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'man_middle':   dict(gender=1.0, age=0.72, weight=0.6, muscle=0.45, height=0.45, skin='middleage_asian_male',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'man_old':      dict(gender=1.0, age=0.92, weight=0.5, muscle=0.35, height=0.4, skin='old_asian_male',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'woman_young':  dict(gender=0.0, age=0.5, weight=0.45, muscle=0.4, height=0.45, skin='young_asian_female',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'woman_middle': dict(gender=0.0, age=0.72, weight=0.6, muscle=0.4, height=0.4, skin='middleage_asian_female',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'woman_old':    dict(gender=0.0, age=0.95, weight=0.55, muscle=0.3, height=0.35, skin='old_asian_female',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'boy':          dict(gender=1.0, age=0.25, weight=0.45, muscle=0.4, height=0.35, skin='young_asian_male',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'girl':         dict(gender=0.0, age=0.25, weight=0.45, muscle=0.35, height=0.35, skin='young_asian_female',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
}
HAIR = ('afro01', 'bob01', 'bob02', 'braid01', 'long01', 'ponytail01', 'short01', 'short02', 'short03', 'short04')
CLOTHES = ('female_casualsuit01', 'female_casualsuit02', 'female_elegantsuit01', 'female_sportsuit01',
           'male_casualsuit01', 'male_casualsuit02', 'male_casualsuit03', 'male_casualsuit04', 'male_casualsuit05',
           'male_casualsuit06', 'male_elegantsuit01', 'male_worksuit01', 'fedora01',
           'shoes01', 'shoes02', 'shoes03', 'shoes04', 'shoes05', 'shoes06')
B = 'mixamorig:'


def _services():
    global _HS, _AS
    if _HS is None:
        import addon_utils
        addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
        _HS = importlib.import_module('bl_ext.user_default.mpfb.services.humanservice').HumanService
        _AS = importlib.import_module('bl_ext.user_default.mpfb.services.assetservice').AssetService
    return _HS, _AS


def _asset(name, sub, ext):
    _, AS = _services()
    p = AS.find_asset_absolute_path(f'{name}.{ext}', asset_subdir=sub)
    if not p:
        raise FileNotFoundError(f'{sub}/{name}.{ext} is not installed (run auto/chars/setup.py)')
    return p


class Person:
    def __init__(self, name, rig, mesh):
        self.name, self.rig, self.mesh = name, rig, mesh
        self.root = rig                      # move the whole person by the rig object
        self.ctrl = {}
        self.pos = Vector((0, 0)); self.face = 0.0
        self._setup_targets()

    # ---------------------------------------------------------------- rig set-up
    def _bone_world(self, bone, tail=False):
        b = self.rig.data.bones[B + bone]
        return self.rig.matrix_world @ (b.tail_local if tail else b.head_local)

    def _empty(self, key, loc, parent=None):
        e = bpy.data.objects.new(f'{self.name}_{key}', None)
        e.empty_display_size = 0.05
        bpy.context.collection.objects.link(e)
        e.location = loc
        if parent is not None:
            e.parent = parent
        self.ctrl[key] = e
        return e

    def _setup_targets(self):
        r = self.rig
        bpy.context.view_layer.update()
        hip_h = self._bone_world('Hips').z
        self.hip_h = hip_h
        # feet and hands are world-space targets; the rig object carries the body along a walk
        for s, side in (('L', 'Left'), ('R', 'Right')):
            ankle = self._bone_world(f'{side}Foot')
            foot = self._empty(f'foot{s}', ankle)
            knee = self._bone_world(f'{side}Leg')
            pole = self._empty(f'knee{s}', knee + Vector((0, -0.6, 0)), parent=r)
            pole.location = r.matrix_world.inverted() @ pole.location
            c = r.pose.bones[B + f'{side}Leg'].constraints.new('IK')
            c.target = foot; c.pole_target = pole; c.chain_count = 2
            c.pole_angle = math.radians(80 if s == 'L' else 45)   # knee points forward (measured)
            c.use_tail = True
            # relaxed arm: hand beside the thigh, elbow slightly back
            sx = 1 if s == 'L' else -1
            hand_rest = Vector((sx * 0.21, 0.02, hip_h - 0.06))
            hand = self._empty(f'hand{s}', hand_rest, parent=r)
            elbow = self._empty(f'elbow{s}', Vector((sx * 0.3, 0.45, hip_h + 0.2)), parent=r)
            c = r.pose.bones[B + f'{side}ForeArm'].constraints.new('IK')
            c.target = hand; c.pole_target = elbow; c.chain_count = 2
            c.pole_angle = math.radians(0 if s == 'L' else 180)   # elbow out and a little back (measured)
            c.use_tail = True
            self.ctrl[f'hand{s}_rest'] = hand_rest.copy()
        look = self._empty('look', Vector((0, -3, self._bone_world('Head').z + 0.1)), parent=r)
        c = r.pose.bones[B + 'Head'].constraints.new('DAMPED_TRACK')
        c.target = look; c.track_axis = 'TRACK_Z'; c.influence = 0.6   # the head bone's +Z is the face
        self.ctrl['look_rest'] = look.location.copy()

    # ---------------------------------------------------------------- placing and moving
    def place(self, xy, face=0.0, frame=1, z=0.0):
        """Stand at (x, y) on a floor at height z, facing `face` degrees (0 = toward -Y, 90 = toward +X)."""
        self.pos = Vector(xy); self.face = float(face); self.z = z
        self.rig.location = (xy[0], xy[1], z); self.rig.rotation_euler = (0, 0, math.radians(face))
        bpy.context.view_layer.update()
        for s, side in (('L', 'Left'), ('R', 'Right')):
            self.ctrl[f'foot{s}'].location = self._local_to_world(Vector((0.1 if s == 'L' else -0.1, -0.02, 0.07 + z)))
        for k in ('footL', 'footR'):
            self.ctrl[k].keyframe_insert('location', frame=frame)
        self.rig.keyframe_insert('location', frame=frame); self.rig.keyframe_insert('rotation_euler', frame=frame)
        return self

    def _local_to_world(self, v):
        rot = Euler((0, 0, math.radians(self.face))).to_matrix()
        return Vector((self.pos.x, self.pos.y, 0)) + rot @ v

    def turn(self, f0, f1, face):
        self.rig.rotation_euler = (0, 0, math.radians(self.face)); self.rig.keyframe_insert('rotation_euler', frame=f0)
        self.face = float(face)
        self.rig.rotation_euler = (0, 0, math.radians(face)); self.rig.keyframe_insert('rotation_euler', frame=f1)
        for s in 'LR':
            e = self.ctrl[f'foot{s}']; e.keyframe_insert('location', frame=f0)
            e.location = self._local_to_world(Vector((0.1 if s == 'L' else -0.1, -0.02, 0.07)))
            e.keyframe_insert('location', frame=f1)

    def walk(self, f0, f1, to, step=0.62, ground=None, lift=0.12, swing='LR'):
        """Walk in a straight line from the current spot to `to` (x, y), feet planted step by step.
        ground: optional function (x, y) -> floor height, for stairs and slopes."""
        gz = ground or (lambda x, y: 0.0)
        start = self.pos.copy(); end = Vector(to); d = end - start
        dist = d.length
        if dist < 0.05:
            return self
        face = math.degrees(math.atan2(d.x, -d.y))
        if abs(((face - self.face + 180) % 360) - 180) > 5:
            self.turn(f0, f0 + 1, face)
        self.face = face
        rot = Euler((0, 0, math.radians(face))).to_matrix()
        n = max(2, math.ceil(dist / step))
        frames = f1 - f0
        # body moves smoothly; it bobs twice per stride
        for k in range(0, frames + 1, 2):
            t = k / frames
            p = start + d * t
            self.rig.location = (p.x, p.y, gz(p.x, p.y) + 0.025 * abs(math.sin(math.pi * n * t)) - 0.012)
            self.rig.keyframe_insert('location', frame=f0 + k)
        # one step per interval, feet taking turns: the swinging foot lands half a step ahead of the body,
        # the other stays planted
        side_off = {'L': 0.1, 'R': -0.1}
        half = (dist / n) * 0.5
        for i in range(n):
            s = 'L' if i % 2 == 0 else 'R'
            fa, fb = f0 + round(i / n * frames), f0 + round((i + 1) / n * frames)
            e = self.ctrl[f'foot{s}']
            along = min(dist, dist * (i + 1) / n + half) if i < n - 1 else dist
            p_land = start + d.normalized() * along
            land = Vector((p_land.x, p_land.y, gz(p_land.x, p_land.y))) + rot @ Vector((side_off[s], -0.02, 0.07))
            e.keyframe_insert('location', frame=fa)
            mid = (Vector(e.location) + land) / 2; mid.z = max(e.location.z, land.z) + lift
            e.location = mid; e.keyframe_insert('location', frame=(fa + fb) // 2)
            e.location = land; e.keyframe_insert('location', frame=fb)
        other = 'R' if n % 2 == 1 else 'L'         # the foot that did not take the last step joins it
        e = self.ctrl[f'foot{other}']
        fl = min(f1 + 8, f1 + max(4, frames // n))
        e.keyframe_insert('location', frame=f1)
        land = Vector((end.x, end.y, gz(end.x, end.y))) + rot @ Vector((side_off[other], -0.02, 0.07))
        mid = (Vector(e.location) + land) / 2; mid.z = max(e.location.z, land.z) + lift * 0.6
        e.location = mid; e.keyframe_insert('location', frame=(f1 + fl) // 2)
        e.location = land; e.keyframe_insert('location', frame=fl)
        # arms swing against the legs (leave out an arm that carries something)
        for s in swing:
            h = self.ctrl[f'hand{s}']; rest = self.ctrl[f'hand{s}_rest']
            for k in range(0, frames + 1, 3):
                t = k / frames
                sw = 0.13 * math.sin(math.pi * n * t + (0 if s == 'L' else math.pi))
                h.location = rest + Vector((0, sw, 0.02 * abs(sw) / 0.13))
                h.keyframe_insert('location', frame=f0 + k)
            h.location = rest; h.keyframe_insert('location', frame=f1)
        self.pos = end
        return self

    def shoulder(self, side='R'):
        """World position of a shoulder joint right now (to work out what the person can reach)."""
        bpy.context.view_layer.update()
        return self._bone_world(('Left' if side == 'L' else 'Right') + 'Arm')

    def arm_length(self, side='R'):
        sd = 'Left' if side == 'L' else 'Right'
        bn = self.rig.data.bones
        return bn[B + sd + 'Arm'].length + bn[B + sd + 'ForeArm'].length

    def reach(self, side, f0, f1, point, back=None, hold_frames=8):
        """Move hand `side` ('L'/'R') to a world point between f0 and f1; return it by frame `back` if given."""
        h = self.ctrl[f'hand{side}']
        h.keyframe_insert('location', frame=f0)
        local = self.rig.matrix_world.inverted() @ Vector(point)
        h.location = local; h.keyframe_insert('location', frame=f1)
        h.keyframe_insert('location', frame=f1 + hold_frames)
        if back:
            h.location = self.ctrl[f'hand{side}_rest']; h.keyframe_insert('location', frame=back)
        return self

    def hand_at(self, side, frame, local_xyz):
        """Put hand `side` at a point in the person's own space (x right... y back, z up) on a frame."""
        h = self.ctrl[f'hand{side}']; h.location = Vector(local_xyz); h.keyframe_insert('location', frame=frame)
        return self

    def hold(self, side, obj, offset=(0, 0, 0)):
        """Parent an object to the hand so it moves with it (an umbrella, a cup, a phone)."""
        bone = B + ('LeftHand' if side == 'L' else 'RightHand')
        obj.parent = self.rig; obj.parent_type = 'BONE'; obj.parent_bone = bone
        obj.location = offset
        return obj

    def grip(self, side, frame, amount=1.0):
        """Curl the fingers of hand `side` (as around a handle) from `frame`; amount 0 opens the hand again."""
        sd = 'Left' if side == 'L' else 'Right'
        sign = -1 if side == 'L' else 1
        for fng in ('Index', 'Middle', 'Ring', 'Pinky'):
            for k, w in ((1, 0.9), (2, 1.2), (3, 0.9)):
                pb = self.rig.pose.bones.get(f'{B}{sd}Hand{fng}{k}')
                if pb is None:
                    continue
                pb.rotation_mode = 'XYZ'
                pb.rotation_euler = (0, 0, sign * w * amount)
                pb.keyframe_insert('rotation_euler', frame=frame)
        th = self.rig.pose.bones.get(f'{B}{sd}HandThumb2')
        if th is not None:
            th.rotation_mode = 'XYZ'; th.rotation_euler = (0, 0, sign * 0.5 * amount)
            th.keyframe_insert('rotation_euler', frame=frame)
        return self

    def look(self, f0, f1, point):
        e = self.ctrl['look']; e.keyframe_insert('location', frame=f0)
        e.location = self.rig.matrix_world.inverted() @ Vector(point); e.keyframe_insert('location', frame=f1)
        return self

    def idle(self, f0, f1, amount=1.0, seed=0):
        """Breathing and small weight shifts so a standing person is never frozen."""
        sp = self.rig.pose.bones[B + 'Spine1']; sp.rotation_mode = 'XYZ'
        for k in range(f0, f1 + 1, 6):
            t = (k + seed * 17) / 30.0
            sp.rotation_euler = (0.03 * amount * math.sin(t * 2.1), 0, 0.02 * amount * math.sin(t * 0.7))
            sp.keyframe_insert('rotation_euler', frame=k)
        return self


def _tint(obj, rgb, amount=1.0):
    """Multiply the colour of every material on obj by rgb (skin tone, hair colour, cloth colour)."""
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes or m.get('tinted'):
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:
            continue
        inp = bsdf.inputs['Base Color']
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = amount
        mix.inputs[7].default_value = (*rgb, 1)
        if inp.links:
            src = inp.links[0].from_socket
            nt.links.remove(inp.links[0]); nt.links.new(src, mix.inputs[6])
        else:
            mix.inputs[6].default_value = inp.default_value
        nt.links.new(mix.outputs[2], inp)
        m['tinted'] = 1


SKIN_TONES = {'fair': (0.92, 0.82, 0.74), 'wheatish': (0.78, 0.6, 0.46), 'brown': (0.62, 0.45, 0.33),
              'dark': (0.45, 0.31, 0.23)}


def person(name, look='man_middle', clothes=('male_casualsuit03', 'shoes02'), hair='short02', eyes='brown',
           eyebrows='eyebrow001', tone='wheatish', hair_color=(0.05, 0.04, 0.035), height=None, colors=None):
    """Make a detailed person. look: one of LOOKS; clothes and hair: names from CLOTHES and HAIR.
    tone: a SKIN_TONES name; height: 0..1 overrides the look's height (0 = very short adult);
    colors: {clothes name: (r, g, b)} to recolour a garment."""
    HS, _ = _services()
    L = LOOKS[look]
    macro = {'gender': L['gender'], 'age': L['age'], 'muscle': L['muscle'], 'weight': L['weight'],
             'proportions': 0.5, 'height': L['height'] if height is None else height, 'cupsize': 0.5, 'firmness': 0.5, 'race': dict(L['race'])}
    bm = HS.create_human(macro_detail_dict=macro)
    bm.name = f'{name}_body'
    rig = HS.add_builtin_rig(bm, 'mixamo')       # rig first, so every added part is bound to it
    try:
        HS.set_character_skin(_asset(L['skin'], 'skins', 'mhmat'), bm, skin_type='MAKESKIN')
    except Exception as e:
        print('person: skin fallback', e)
    for sub, nm, kind in (('eyes', 'low-poly', 'Eyes'), ('eyebrows', eyebrows, 'Eyebrows'),
                          ('eyelashes', 'eyelashes01', 'Eyelashes'), ('teeth', 'teeth_base', 'Teeth')):
        try:
            HS.add_mhclo_asset(_asset(nm, sub, 'mhclo'), bm, asset_type=kind, subdiv_levels=0)
        except Exception as e:
            print('person: skipped', sub, nm, e)
    if hair:
        HS.add_mhclo_asset(_asset(hair, 'hair', 'mhclo'), bm, asset_type='Hair', subdiv_levels=0)
    for c in clothes:
        HS.add_mhclo_asset(_asset(c, 'clothes', 'mhclo'), bm, asset_type='Clothes', subdiv_levels=0)
    rig.name = name
    tone_rgb = SKIN_TONES.get(tone, tone) if isinstance(tone, str) else tone
    _tint(bm, tone_rgb)
    for o in rig.children_recursive:
        n = o.name.lower()
        if o.type != 'MESH':
            continue
        if hair and hair in n:
            _tint(o, hair_color)
        elif 'eyebrow' in n or 'eyelash' in n:
            _tint(o, (0.2, 0.17, 0.15))
        for c, rgb in (colors or {}).items():
            if c in n:
                _tint(o, rgb)
    for o in [bm] + list(rig.children_recursive):
        if o.type == 'MESH':
            for mod in o.modifiers:
                if mod.type == 'SUBSURF':
                    mod.levels = 0; mod.render_levels = 1
    p = Person(name, rig, bm)
    p.place((0, 0), 0)
    return p
