"""Real 3D people for the reels: detailed humans from MakeHuman (MPFB, CC0 assets) that move with a rig.

Used by a reel's shots.py together with toon.py:  from toon import *;  from people import *

    p = person('rakesh', look='man_middle', clothes=['male_casualsuit03', 'shoes02'], hair='short02')
    p.place((0, 0), face=180)                 # metres; face = degrees, 0 = looking toward -Y (the camera side)
    p.walk(1, 60, (0, -2))                    # walk from where he stands to (0, -2) between frames 1 and 60
    p.reach('R', 60, 80, (0.4, -2.5, 1.2))    # right hand moves to that point (presses a button, takes a cup)
    p.hold('L', umbrella_obj)                 # an object follows the left hand
    p.look(1, 40, (0, -5, 1.6))               # head turns to look at a point
    p.idle(1, n)                              # breathing and small weight shifts between frames

    p.talk(1, n)                              # stands and talks with natural hand gestures
    p.play('sit_think', 1, n)                 # any motion-capture clip from mocap.CLIPS

Everything is keyed on frames, so a shot animates by fractions of its length like the rest of the reel.
Walking, standing, talking and gestures are real motion capture (CMU library, see mocap.py), so bodies,
arms and legs move like people. Hands switch to targets only while they reach for, press or hold something.
Indian outfits (kurta pyjama, salwar kameez, saree, lungi) come from CC0 community clothes, and
style='cartoon' gives the smooth animated-film look.
Needs MPFB in Blender's extension folder and the asset pack in its user data folder: see auto/chars/setup.py.
"""
import importlib, math, os, sys
import bpy
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mocap

_HS = _AS = None
LOOKS = {
    # macro sliders (0..1) and the skin each look uses. Race mix tuned for South Asian faces.
    'man_young':    dict(gender=1.0, age=0.5, weight=0.5, muscle=0.5, height=0.5, skin='young_asian_male',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'man_middle':   dict(gender=1.0, age=0.72, weight=0.6, muscle=0.45, height=0.45, skin='middleage_asian_male',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'man_old':      dict(gender=1.0, age=1.0, weight=0.5, muscle=0.35, height=0.4, skin='old_asian_male',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'woman_young':  dict(gender=0.0, age=0.5, weight=0.45, muscle=0.4, height=0.45, skin='young_asian_female',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'woman_middle': dict(gender=0.0, age=0.72, weight=0.6, muscle=0.4, height=0.4, skin='middleage_asian_female',
                         race={'asian': 0.35, 'caucasian': 0.45, 'african': 0.20}),
    'woman_old':    dict(gender=0.0, age=1.0, weight=0.55, muscle=0.3, height=0.35, skin='old_asian_female',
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
        self.pos = Vector((0, 0)); self.face = 0.0; self.z = 0.0
        self._ret = None
        self._on = {'legs': True, 'L': True, 'R': True, 'look': True}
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
        if not getattr(self, '_posed', False):
            # natural standing pose from motion capture; targets only switch on when a move needs them
            for k in ('legs', 'L', 'R', 'look'):
                self._ik(k, 0, 0.0)
            self.play('wait', frame, frame + 1, start=mocap.calm_start('wait', 30), blend=0)
            self._posed = True
        return self

    def _local_to_world(self, v):
        rot = Euler((0, 0, math.radians(self.face))).to_matrix()
        return Vector((self.pos.x, self.pos.y, 0)) + rot @ v

    def turn(self, f0, f1, face):
        """Turn on the spot to face `face` degrees between f0 and f1, with two small steps (left foot, then
        right) so the feet never twist on the floor."""
        f1 = max(f1, f0 + 8)
        z = getattr(self, 'z', 0.0)
        self.rig.rotation_euler = (0, 0, math.radians(self.face)); self.rig.keyframe_insert('rotation_euler', frame=f0)
        old = {s: self._local_to_world(Vector((0.1 if s == 'L' else -0.1, -0.02, 0.07 + z))) for s in 'LR'}
        self.face = float(face)
        self.rig.rotation_euler = (0, 0, math.radians(face)); self.rig.keyframe_insert('rotation_euler', frame=f1)
        new = {s: self._local_to_world(Vector((0.1 if s == 'L' else -0.1, -0.02, 0.07 + z))) for s in 'LR'}
        mid = (f0 + f1) // 2
        steps = {'L': (f0, mid), 'R': (mid, f1)}
        for s in 'LR':
            e = self.ctrl[f'foot{s}']; a, b = steps[s]
            e.location = old[s]; e.keyframe_insert('location', frame=f0); e.keyframe_insert('location', frame=a)
            e.location = (old[s] + new[s]) / 2 + Vector((0, 0, 0.06)); e.keyframe_insert('location', frame=(a + b) // 2)
            e.location = new[s]; e.keyframe_insert('location', frame=b); e.keyframe_insert('location', frame=f1)
        self._ik('legs', max(0, f0 - 3), 0.0 if not self._on['legs'] else 1.0)
        self._ik('legs', f0, 1.0); self._ik('legs', f1, 1.0)
        return self

    def walk(self, f0, f1, to, step=0.62, ground=None, lift=0.12, swing='LR', style='walk'):
        """Walk in a straight line from the current spot to `to` (x, y).
        On a flat floor this is real motion capture (style: walk, walk_b, walk_slow, walk_tired, creep);
        swing: the arms that move freely ('' when both hands carry something).
        ground: optional function (x, y) -> floor height, for stairs and slopes (feet are then placed step
        by step with targets)."""
        if ground is None:
            return self._walk_mc(f0, f1, to, style, swing)
        try:
            c = mocap._load('walk'); nat = c['loop']['speed'] * self._mc().scale
            self.play('walk', f0, f1, rate=max(0.5, min(1.6, ((Vector(to) - self.pos).length / max(1, f1 - f0)) / nat)),
                      travel=True, arms=swing, legs=False)
        except Exception as e:
            print('people.walk: no upper-body motion on stairs:', e)
        self._ik('legs', f0, 1.0)
        gz = ground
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

    # ---------------------------------------------------------------- motion capture
    # heavier and women's bodies are wider at the waist than the CMU actors: their arms hang further out so the
    # hands don't sink into the hips while they talk (measured with lib/geocheck.py)
    ARM_OUT = {'man_young': 2.0, 'man_middle': 9.0, 'man_old': 6.0, 'woman_young': 6.0, 'woman_middle': 11.0,
               'woman_old': 8.0, 'boy': 0.0, 'girl': 2.0}

    def _mc(self):
        if self._ret is None:
            self._ret = mocap.Retarget(self.rig)
            lk = getattr(self, 'look_name', None) or str(self.rig.get('look', '')).split('_[')[0]
            out = self.ARM_OUT.get(lk, 0.0) + (3.0 if getattr(self, 'heavy', False) else 0.0)
            if out:
                from mathutils import Quaternion
                for side, sg in (('Left', 1), ('Right', -1)):
                    q = Quaternion((0, 1, 0), sg * math.radians(mocap.ARM_IN - out))
                    for t in (side + 'Arm', side + 'ForeArm', side + 'Hand'):
                        self._ret.arm_in[t] = q
        return self._ret

    def _ik(self, which, frame, value):
        """Key how much the targets drive a part: 'legs', 'L' / 'R' arm, 'look' (head)."""
        bones = {'legs': ['LeftLeg', 'RightLeg'], 'L': ['LeftForeArm'], 'R': ['RightForeArm'], 'look': ['Head']}[which]
        for b in bones:
            for c in self.rig.pose.bones[B + b].constraints:
                c.influence = value * (0.6 if which == 'look' else 1.0)
                c.keyframe_insert('influence', frame=frame)
        self._on[which] = value > 0

    def play(self, clip, f0, f1, start=0.0, rate=1.0, loop=True, arms='LR', blend=6, travel=False, legs=True,
             hip_offset=None, gesture=1.0):
        """Play a motion-capture clip (see mocap.CLIPS) in place between frames f0 and f1.
        start: clip frame to begin at; rate: speed (1 = real time); arms: the arms the clip moves
        (leave out an arm that holds or reaches for something); blend: frames to ease in from the pose before;
        gesture: below 1 the arms move less (0.5 = half as wide), measured from the clip's calm starting pose."""
        r = self._mc(); c = mocap._load(clip)
        lp = c['loop'] if travel else None
        fr = lp['frames'] if lp else c['frames']
        n = len(fr)
        skip = set()
        for sd in 'LR':
            if sd not in arms:
                skip |= set(mocap.ARM_BONES[sd])
        if not legs:
            skip |= {'LeftUpLeg', 'LeftLeg', 'RightUpLeg', 'RightLeg'}
        elif self._on['legs']:
            self._ik('legs', max(0, f0 - 1), 1.0); self._ik('legs', f0 + max(1, blend), 0.0)
        prev = mocap.current(self.rig, f0) if blend else None
        yq = mocap.face_fix(clip, start) if not travel else None
        arm_src = {sname for sname, t in mocap.MAP if t in mocap.ARM_BONES['L'] + mocap.ARM_BONES['R']}
        calm = None
        if gesture < 1.0:                       # arms hanging relaxed, from a calm moment of a standing person
            wc = mocap._load('wait'); calm = wc['frames'][mocap.calm_start('wait', 30, 0)]['rot']
            if yq is not None:                  # same facing as this clip before the clip's own turn
                yw = mocap.face_fix('wait', mocap.calm_start('wait', 30, 0))
                calm = {k: yw @ q for k, q in calm.items()}
                calm = {k: yq.inverted() @ q for k, q in calm.items()}
        for k in range(0, f1 - f0 + 1):
            x = start + k * rate
            if loop:
                x = x % n
            else:
                x = min(x, n - 1.001)
            i = int(x); j = (i + 1) % n if loop else min(i + 1, n - 1); w = x - i
            a, b = fr[i], fr[j]
            rot = {sname: a['rot'][sname].slerp(b['rot'][sname], w) for sname in a['rot']}
            if calm is not None:
                for sname in arm_src & rot.keys():
                    rot[sname] = calm[sname].slerp(rot[sname], gesture)
            if yq is not None:
                rot = {sname: yq @ q for sname, q in rot.items()}
            if lp:
                hp = a['ip'].lerp(b['ip'], w)
            else:
                hp = a['hips'].lerp(b['hips'], w)
                hp = Vector((0.0, 0.0, hp.z))          # stay on the spot the shot put the person
            if hip_offset is not None:
                hp = hp + Vector(hip_offset) / r.scale
            vals = r.pose({'rot': rot}, ip=hp)
            bl = (prev, min(1.0, k / blend)) if prev and k < blend else None
            mocap.key_pose(self.rig, vals, f0 + k, skip=skip, blend=bl)
        self._hold_hands(f0, f1)
        return self

    def _hold_hands(self, f0, f1):
        """Relaxed fingers (a slight curl) unless grip() set them."""
        if getattr(self, '_relaxed', False):
            return
        for sd in 'LR':
            self.grip(sd, max(0, f0), 0.45)
        self._relaxed = True

    def _walk_mc(self, f0, f1, to, clip, arms):
        start = self.pos.copy(); end = Vector(to); d = end - start; dist = d.length
        if dist < 0.05:
            return self.idle(f0, f1)
        face = math.degrees(math.atan2(d.x, -d.y))
        tf = 0
        if abs(((face - self.face + 180) % 360) - 180) > 5:
            tf = max(8, min(10, (f1 - f0) // 5))           # turn() never takes fewer than 8 frames
            self.turn(f0, f0 + tf, face)
            # the turn plants the feet with targets; let the walk's own leg motion take over again, or the feet
            # stay pinned where the turn left them and the body rises off the floor as it walks away (Dec 28)
            self._ik('legs', f0 + tf + 1, 0.0)
        self.face = face
        g0 = f0 + tf
        frames = max(1, f1 - g0)
        r = self._mc()
        need = dist / frames                                # metres per frame the shot asks for
        if clip == 'walk':
            # pick the real walk whose own pace is closest, so the steps are never slowed down or sped up
            # much (a stretched gait is what makes a walk look floaty or rushed)
            clip = min(('walk', 'walk_b', 'walk_slow', 'walk_tired'),
                       key=lambda k: abs(math.log(need / (mocap._load(k)['loop']['speed'] * r.scale))))
        nat = mocap._load(clip)['loop']['speed'] * r.scale  # metres per frame at real speed
        rate = need / nat
        if rate < 0.85:
            # far too much time for the distance: stand for a moment first, then walk at a real pace
            walk_frames = max(10, int(round(dist / (nat * 0.92))))
            wait = frames - walk_frames
            self.idle(g0, g0 + wait)
            g0 += wait; f0 = g0; frames = walk_frames; rate = (dist / frames) / nat
        elif rate > 1.3:
            print(f'people.walk: {self.name} walks at {rate:.2f}x real speed; give the walk more frames')
        self.rig.location = (start.x, start.y, self.z); self.rig.keyframe_insert('location', frame=g0)
        for k in range(0, frames + 1):
            t = k / frames
            p = start + d * t
            self.rig.location = (p.x, p.y, self.z)
            self.rig.keyframe_insert('location', frame=g0 + k)
        self.play(clip, f0, f1, rate=rate, travel=True, arms=arms, blend=6)
        # settle into a standing pose after the last step
        self.settle(f1)
        self.pos = end
        return self

    def sit(self, f0, f1, seat=0.45, seed=0, arms='LR', clip='wait', feet=0.42, spread=0.13):
        """Sit on a seat `seat` metres high (sofa, bed, chair) at the spot the person was placed, facing the same
        way: the upper body moves like a real person (clip 'wait' or 'talk'), the hips sit on the seat and the
        feet rest flat on the floor in front."""
        r = self._mc()
        bpy.context.view_layer.update()
        hips_rest = self.rig.data.bones[B + 'Hips'].head_local.z
        drop = (seat + 0.08) - hips_rest                        # hip joint about 8 cm above the seat
        st = mocap.calm_start(clip, f1 - f0, seed) if clip in ('wait', 'talk', 'talk_b') else 0
        self.play(clip, f0, f1, start=st, arms=arms, loop=False, legs=False, blend=0,
                  hip_offset=(0.0, 0.06, drop))
        # legs: thighs forward along the seat, shins down to the floor
        for sd, x in (('L', spread), ('R', -spread)):
            e = self.ctrl[f'foot{sd}']
            e.location = self._local_to_world(Vector((x, -feet, 0.07 + getattr(self, 'z', 0.0))))
            e.keyframe_insert('location', frame=f0); e.keyframe_insert('location', frame=f1)
        self._ik('legs', f0, 1.0)
        self.seated = (f0, f1, seat)
        return self

    def settle(self, f, frames=10):
        """Ease from whatever the body is doing at frame f into a relaxed standing pose."""
        r = self._mc(); c = mocap._load('wait')
        a = c['frames'][0]
        vals = r.pose({'rot': a['rot']}, ip=Vector((0, 0, a['hips'].z)))
        prev = mocap.current(self.rig, f)
        for k in range(1, frames + 1):
            mocap.key_pose(self.rig, vals, f + k, blend=(prev, k / frames))
        return self

    def shoulder(self, side='R'):
        """World position of a shoulder joint right now (to work out what the person can reach)."""
        bpy.context.view_layer.update()
        return self._bone_world(('Left' if side == 'L' else 'Right') + 'Arm')

    def arm_length(self, side='R'):
        """Shoulder to wrist, in metres."""
        sd = 'Left' if side == 'L' else 'Right'
        bn = self.rig.data.bones
        return bn[B + sd + 'Arm'].length + bn[B + sd + 'ForeArm'].length

    def reach(self, side, f0, f1, point, back=None, hold_frames=8):
        """Move hand `side` ('L'/'R') to a world point between f0 and f1; return it by frame `back` if given.
        A reach that would put the arm through the body is skipped (the hand stays as the clip has it): a point
        behind the person, across the body on the other hand's side, or at the person's own head or face."""
        h = self.ctrl[f'hand{side}']
        loc = self.rig.matrix_world.inverted() @ Vector(point)
        rest = self.ctrl[f'hand{side}_rest']
        out = 1 if rest.x >= 0 else -1                     # which side of the body this hand is on (rig space)
        fwd = -loc.y                                      # people face -Y in their own rig space
        if fwd < 0.08 or (loc.x * out < -0.12 and fwd < 0.35) or (loc.z > 1.35 and abs(loc.x) < 0.2 and fwd < 0.3):
            print(f'reach skipped for {self.name} {side}: point {tuple(round(c, 2) for c in loc)} would bend the arm '
                  'through the body (behind, across, or at the face)')
            return
        if not self._on[side]:
            self._ik(side, f0, 0.0)
        self._ik(side, f1, 1.0)
        h.keyframe_insert('location', frame=f0)
        local = self.rig.matrix_world.inverted() @ Vector(point)
        h.location = local; h.keyframe_insert('location', frame=f1)
        h.keyframe_insert('location', frame=f1 + hold_frames)
        if back:
            h.location = self.ctrl[f'hand{side}_rest']; h.keyframe_insert('location', frame=back)
            self._ik(side, f1 + hold_frames, 1.0); self._ik(side, back, 0.0)
        return self

    def hand_at(self, side, frame, local_xyz):
        """Put hand `side` at a point in the person's own space (x right... y back, z up) on a frame."""
        h = self.ctrl[f'hand{side}']; h.location = Vector(local_xyz); h.keyframe_insert('location', frame=frame)
        self._ik(side, frame, 1.0)
        return self

    def free_arm(self, side, f0, f1):
        """Hand goes back to moving naturally (motion capture) between f0 and f1."""
        self._ik(side, f0, 1.0); self._ik(side, f1, 0.0)
        return self

    def hold(self, side, obj, offset=(0, 0, 0), upright=False):
        """Parent an object to the hand so it moves with it (an umbrella, a cup, a phone).
        upright=True: the object follows the hand but stays standing straight (a cup or a glass that mustn't tip),
        with `offset` in world metres from the palm."""
        bone = B + ('LeftHand' if side == 'L' else 'RightHand')
        if upright:
            c = obj.constraints.new('COPY_LOCATION'); c.target = self.rig; c.subtarget = bone; c.head_tail = 0.7
            obj.location = offset; c.use_offset = True
            return obj
        obj.parent = self.rig; obj.parent_type = 'BONE'; obj.parent_bone = bone
        obj.location = offset
        return obj

    def hold_front(self, side, f0, f1, height=1.05, fwd=0.45, out=0.2):
        """Bring hand `side` up in front of the body on its own side, at `height` m, as when holding a cup or a phone
        to look at it, between frames f0 and f1, and keep it there. Always a safe reach (never through the body)."""
        rest = self.ctrl[f'hand{side}_rest']
        sgn = 1 if rest.x >= 0 else -1
        pt = self.rig.matrix_world @ Vector((sgn * out, -fwd, height))
        return self.reach(side, f0, f1, tuple(pt))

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
        tf = min(1.0, 0.4 + amount)                   # thumb folds in along the index finger
        for k, w in ((1, 0.6), (2, 0.35)):
            th = self.rig.pose.bones.get(f'{B}{sd}HandThumb{k}')
            if th is not None:
                th.rotation_mode = 'XYZ'; th.rotation_euler = (w * tf, 0, 0)
                th.keyframe_insert('rotation_euler', frame=frame)
        return self

    def look(self, f0, f1, point):
        """Turn the head toward a world point between f0 and f1 (to what they talk about, a sound, a door)."""
        e = self.ctrl['look']; e.keyframe_insert('location', frame=f0)
        if not self._on['look']:
            self._ik('look', f0, 0.0)
        self._ik('look', f1, 1.0)
        loc = self.rig.matrix_world.inverted() @ Vector(point)
        head = self._bone_world('Head'); head = self.rig.matrix_world.inverted() @ head
        d = loc - head
        ang = math.atan2(d.x, -d.y)                     # 0 = straight ahead (people face -Y in rig space)
        lim = math.radians(70)
        if abs(ang) > lim:                              # a head can't turn round to the back: stop at 70 degrees
            r = max(0.6, math.hypot(d.x, d.y)); a = math.copysign(lim, ang)
            loc = Vector((head.x + r * math.sin(a), head.y - r * math.cos(a), loc.z))
        loc.z = min(max(loc.z, head.z - 1.2), head.z + 1.2)   # and not fold down onto the chest or right back
        e.location = loc; e.keyframe_insert('location', frame=f1)
        return self

    def idle(self, f0, f1, amount=1.0, seed=0, arms='LR', clip='wait', gesture=None):
        """A real person standing (weight shifts, small looks) so nobody is ever frozen.
        clip: 'wait', 'talk', 'talk_b', 'look_around', 'sit_think', 'sit_relax' ... (mocap.CLIPS)."""
        st = mocap.calm_start(clip, f1 - f0, seed) if clip in ('wait', 'talk', 'talk_b') else 0
        if gesture is None:
            gesture = 0.22 if clip.startswith('talk') else 0.85   # real recordings gesture wider than people at home
        return self.play(clip, f0, f1, start=st, arms=arms, loop=False, gesture=gesture)

    def talk(self, f0, f1, seed=0, arms='LR', gesture=0.22):
        """Stand and talk with natural hand gestures (gesture 1 = as wide as the recording, 0.22 = calm)."""
        return self.idle(f0, f1, seed=seed, arms=arms, clip='talk' if seed % 2 == 0 else 'talk_b', gesture=gesture)


def _tint(obj, rgb, amount=1.0):
    """Multiply the colour of every material on obj by rgb (skin tone, hair colour, cloth colour)."""
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes or m.get('tinted'):
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:       # some garments use their own shader group: give them a plain cloth material
            nm = bpy.data.materials.new(f'{obj.name}_flat'); nm.use_nodes = True
            b2 = nm.node_tree.nodes['Principled BSDF']
            b2.inputs['Base Color'].default_value = (*rgb, 1); b2.inputs['Roughness'].default_value = 0.8
            nm['tinted'] = 1; slot.material = nm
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
           eyebrows='eyebrow001', tone='wheatish', hair_color=(0.05, 0.04, 0.035), height=None, colors=None,
           outfit=None, outfit_color=None, facial=None, style='real', shape=None, over=None, drape=True):
    """Make a detailed person. look: one of LOOKS; clothes and hair: names from CLOTHES and HAIR.
    tone: a SKIN_TONES name; height: 0..1 overrides the look's height (0 = very short adult);
    colors: {clothes name: (r, g, b)} to recolour a garment.
    outfit: an Indian outfit from OUTFITS ('kurta_pyjama', 'salwar_kameez', 'saree', 'lungi_vest') in place of
    clothes; outfit_color: its main colour. facial: 'moustache', 'beard' or 'stubble'.
    style: 'real' (natural skin and cloth) or 'cartoon' (smooth colours, slightly bigger head, like an animated film).
    over: {garment name: metres} pushes a garment out a little so the body never shows through it in close-ups;
    drape=False leaves out a saree's pallu band.
    shape: optional macro overrides (age, weight, muscle, height, proportions 0..1; race {'asian','caucasian','african'})
    so two people of the same look get different faces and builds."""
    flat = set(); under = []
    if outfit:
        o = OUTFITS[outfit]
        under = o.get('under', [])
        clothes = list(o['clothes'])
        flat = set(o['tint'])
        colors = dict(colors or {})
        main = outfit_color or o['color']
        for c, k in o['tint'].items():
            colors[c] = main if k == 'main' else k
    if facial:
        clothes = list(clothes) + [FACIAL[facial]]
        colors = dict(colors or {}); colors.setdefault(FACIAL[facial], hair_color)
    HS, _ = _services()
    L = LOOKS[look]
    macro = {'gender': L['gender'], 'age': L['age'], 'muscle': L['muscle'], 'weight': L['weight'],
             'proportions': 0.5, 'height': L['height'] if height is None else height, 'cupsize': 0.5, 'firmness': 0.5, 'race': dict(L['race'])}
    for k, v in (shape or {}).items():
        macro[k] = dict(v) if k == 'race' else v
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
        if any(u in n for u in under):
            d = o.modifiers.new('under', 'DISPLACE'); d.strength = -0.012; d.mid_level = 0.0
        if outfit and any(u in n for u in OUTFITS[outfit].get('smooth', [])):
            for slot in o.material_slots:       # plain cotton sleeves, not chunky knit (the knit bumps read grey)
                if slot.material and slot.material.use_nodes:
                    bs = next((x for x in slot.material.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                    if bs:
                        for l in list(bs.inputs['Normal'].links) + list(bs.inputs['Alpha'].links):
                            slot.material.node_tree.links.remove(l)
                        bs.inputs['Alpha'].default_value = 1.0     # its see-through neck opening showed skin as a patch
        for u, amt in list((OUTFITS[outfit].get('over', {}) if outfit else {}).items()) + list((over or {}).items()):
            if u in n:           # a garment worn over another, pushed out a little so the one under never pokes through
                d = o.modifiers.new('over', 'DISPLACE'); d.strength = amt; d.mid_level = 0.0
        if outfit:
            for g, tgt in OUTFITS[outfit].get('hug', {}).items():
                if g in n:
                    _hug(o, rig, tgt)
            for g, top in OUTFITS[outfit].get('cut', {}).items():
                if g in n:
                    _cut(o, rig, top)
        for c, rgb in (colors or {}).items():
            if c in n:
                if c in flat:
                    _flat(o, rgb)
                else:
                    _tint(o, rgb)
    for o in [bm] + list(rig.children_recursive):
        if o.type == 'MESH':
            for mod in o.modifiers:
                if mod.type == 'SUBSURF':
                    mod.levels = 0; mod.render_levels = 1
    rig['look'] = look + ('' if not shape else '_' + str(sorted((k, str(v)) for k, v in shape.items()))[:40]); rig['hair'] = hair or ''
    rig['wear'] = outfit or ','.join(sorted(c for c in clothes if not c.startswith('shoes')))
    main = (outfit_color or OUTFITS[outfit]['color']) if outfit else next(iter((colors or {}).values()), None)
    rig['col'] = str(tuple(round(x, 1) for x in main)) if main else ''
    p = Person(name, rig, bm)
    p.colors = dict(colors or {})
    p.look_name, p.tone_rgb, p.hair_rgb = look, tone_rgb, hair_color
    p.heavy = (shape or {}).get('weight', LOOKS[look]['weight']) > 0.62
    p.hair_name = hair
    if outfit and drape and OUTFITS[outfit].get('drape'):
        p.drape = _drape(p, OUTFITS[outfit]['drape'], outfit_color or OUTFITS[outfit]['color'])
    if style == 'cartoon':
        _cartoon(p)
    p.place((0, 0), 0)
    return p


# Indian outfits from the CC0 community packs (see auto/chars/trim_assets.py). 'main' takes outfit_color.
OUTFITS = {
    # 'under': garments worn under a long top, pulled in a little so they never poke through it
    'kurta_tunic':   {'under': ['toigo_harem_pants'], 'clothes': ['wdg_mycenaean_tunic', 'toigo_harem_pants', 'shoes06'], 'color': (0.92, 0.9, 0.84),
                      'tint': {'wdg_mycenaean_tunic': 'main', 'toigo_harem_pants': (0.95, 0.94, 0.9)}},
    # a long kurta with full sleeves: a plain knit top under a knee-length shift, both one cloth colour (the old
    # tunic had short puffy sleeves and gaps at the neck and shoulders)
    'kurta_pyjama':  {'under': [], 'over': {'toigo_shift_dress': 0.02, 'male_casualsuit02': 0.009}, 'smooth': ['male_casualsuit02'],
                      'cut': {'toigo_shift_dress': 0.6},   # only the shift's skirt, from the waist down: hugging its top onto the
                                                           # shirt left dark specks where the two cloths met
                      # a fitted long-sleeve top and trousers (MakeHuman casual suit) under a knee-length shift = a plain
                      # kurta with full sleeves; the chunky fisherman sweater made the chest and arms look padded
                      'clothes': ['male_casualsuit02', 'toigo_shift_dress', 'shoes06'], 'color': (0.92, 0.9, 0.84),
                      'tint': {'male_casualsuit02': 'main', 'toigo_shift_dress': 'main'}},
    'salwar_kameez': {'under': ['toigo_harem_pants'], 'over': {'toigo_shift_dress': 0.018}, 'smooth': ['fisherman_sweater'],
                      'clothes': ['toigo_fisherman_sweater', 'toigo_shift_dress', 'toigo_harem_pants', 'shoes04'], 'color': (0.75, 0.2, 0.35),
                      'tint': {'fisherman_sweater': 'main', 'toigo_shift_dress': 'main', 'toigo_harem_pants': (0.95, 0.85, 0.6)}},
                      # no dupatta for now: the band read as a stiff lump on the chest (Dec 25 review)
    'saree':         {'under': [], 'clothes': ['toigo_long_full_skirt', 'toigo_basic_tucked_t-shirt', 'shoes04'], 'color': (0.8, 0.25, 0.1),
                      'tint': {'toigo_long_full_skirt': 'main', 'toigo_basic_tucked_t-shirt': 'main'},
                      'drape': 'pallu'},
    'lungi_vest':    {'under': [], 'clothes': ['toigo_long_full_skirt', 'toigo_keyhole_tank_top'], 'color': (0.2, 0.35, 0.6),
                      'tint': {'toigo_long_full_skirt': 'main', 'toigo_keyhole_tank_top': (0.95, 0.95, 0.93)}},
}
FACIAL = {'moustache': 'rehmanpolanski_moustache_viking', 'beard': 'wdg_scruffy_beard',
          'stubble': 'wdg_scruffy_beard'}


def _surface(p, z, x, front=True):
    """How far the clothed body reaches forward (or back) at height z near x, in the person's own space."""
    best = None
    for o in [p.mesh] + [c for c in p.rig.children_recursive if c.type == 'MESH']:
        if o.hide_render:
            continue
        mw = p.rig.matrix_world.inverted() @ o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            if abs(w.z - z) < 0.03 and abs(w.x - x) < 0.05:
                y = w.y
                if best is None or (y < best if front else y > best):
                    best = y
    return best if best is not None else (-0.12 if front else 0.12)


def _drape(p, kind, rgb):
    """A saree pallu or a dupatta: a cloth band over the left shoulder and across the chest, riding with the
    upper body."""
    bpy.context.view_layer.update()
    sh = p.rig.matrix_world.inverted() @ p._bone_world('LeftArm')
    hip = p.hip_h
    top = sh.z + 0.02
    if kind == 'pallu':       # from the right waist, across the chest, over the left shoulder, down the back
        path = [(-0.16, hip + 0.02, 'f'), (-0.08, hip + 0.2, 'f'), (0.02, hip + 0.38, 'f'), (0.1, top - 0.08, 'f'),
                (0.13, top, 'top'), (0.14, top - 0.12, 'b'), (0.15, hip + 0.1, 'b'), (0.15, hip - 0.25, 'b')]
        width = 0.2
    else:                     # dupatta: both ends hang down the back from the shoulders, a loop across the chest
        path = [(-0.14, top - 0.2, 'b'), (-0.14, top, 'top'), (-0.1, top - 0.12, 'f'), (0.0, top - 0.24, 'f'),
                (0.1, top - 0.12, 'f'), (0.14, top, 'top'), (0.14, top - 0.2, 'b'), (0.14, hip - 0.1, 'b')]
        width = 0.13
    pts = []
    for x, z, side in path:
        if side == 'top':
            pts.append(Vector((x, (_surface(p, z - 0.03, x) + _surface(p, z - 0.03, x, False)) / 2, z + 0.015)))
        else:
            y = _surface(p, z, x, front=(side == 'f'))
            pts.append(Vector((x, y - 0.018 if side == 'f' else y + 0.018, z)))
    # smooth the path (Catmull-Rom), then sweep a band along it, carrying its sideways direction from one
    # point to the next so the cloth never twists
    def cr(p0, p1, p2, p3, t):
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    sm = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
        for k in range(4):
            sm.append(cr(p0, p1, p2, p3, k / 4))
    sm.append(pts[-1])
    t0 = (sm[1] - sm[0]).normalized()
    out0 = Vector((0, -1, 0)) if path[0][2] == 'f' else Vector((0, 1, 0))
    side = t0.cross(out0).normalized()
    verts, faces = [], []
    for i, c in enumerate(sm):
        a = sm[max(0, i - 1)]; b = sm[min(len(sm) - 1, i + 1)]
        t = (b - a).normalized()
        side = (side - t * side.dot(t)).normalized()
        verts += [c - side * (width / 2), c + side * (width / 2)]
        if i:
            k = 2 * i
            faces.append((k - 2, k - 1, k + 1, k))
    rgb = tuple(c * 0.82 for c in rgb)           # a shade deeper than the outfit, so the drape reads
    p.colors[kind] = rgb
    me = bpy.data.meshes.new(f'{p.name}_{kind}'); me.from_pydata([tuple(v) for v in verts], [], faces)
    ob = bpy.data.objects.new(f'{p.name}_{kind}', me)
    bpy.context.collection.objects.link(ob)
    so = ob.modifiers.new('t', 'SOLIDIFY'); so.thickness = 0.003
    for poly in me.polygons:
        poly.use_smooth = True
    m = bpy.data.materials.new(f'{p.name}_{kind}_m'); m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*rgb, 1); bs.inputs['Roughness'].default_value = 0.55
    try:
        bs.inputs['Sheen Weight'].default_value = 0.4
    except Exception:
        pass
    ob.data.materials.append(m)
    # skin it to the nearest torso bones so it moves with the body like the clothes do
    ob.parent = p.rig
    bones = [p.rig.data.bones[B + b] for b in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'LeftShoulder',
                                               'RightShoulder', 'LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg')]
    groups = {bn.name: ob.vertex_groups.new(name=bn.name) for bn in bones}
    for v in me.vertices:
        ds = []
        for bn in bones:
            a, b = bn.head_local, bn.tail_local
            ab = b - a
            t = max(0.0, min(1.0, (v.co - a).dot(ab) / max(1e-9, ab.dot(ab))))
            ds.append(((v.co - (a + ab * t)).length, bn.name))
        ds.sort()
        w = [(1.0 / max(1e-4, d) ** 4, n) for d, n in ds[:2]]
        tot = sum(x for x, _ in w)
        for x, n in w:
            groups[n].add([v.index], x / tot, 'REPLACE')
    am = ob.modifiers.new('arm', 'ARMATURE'); am.object = p.rig
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


def _hug(o, rig, target_name, lo=0.5, hi=0.64, top=0.78):
    """Make the top of a loose garment (a women's shift dress used as a kurta) follow the garment under it, so the chest
    and shoulders don't balloon; below the waist it hangs loose. lo/hi: share of the body's height where the hug
    fades out (below lo: loose, above hi: hugging)."""
    tgt = next((x for x in rig.children_recursive if x.type == 'MESH' and target_name in x.name.lower()), None)
    if tgt is None or not o.data.vertices:
        return
    mw = o.matrix_world
    body = next((x for x in rig.children_recursive if x.type == 'MESH' and x.name.endswith('_body')), tgt)
    bz = [(body.matrix_world @ v.co).z for v in body.data.vertices]; z0, z1 = min(bz), max(bz)
    vg = o.vertex_groups.new(name='hug')
    for v in o.data.vertices:
        f = ((mw @ v.co).z - z0) / max(1e-6, z1 - z0)
        w = min(1.0, max(0.0, (f - lo) / (hi - lo)))
        w = w * w * (3 - 2 * w)
        if w > 0:
            vg.add([v.index], w, 'REPLACE')
    keep = o.vertex_groups.new(name='keep')       # the shift's own neckline tears when hugged: cut it off above the
    for v in o.data.vertices:                     # chest and let the fitted top under it be the kurta's yoke and neck
        if ((mw @ v.co).z - z0) / max(1e-6, z1 - z0) <= top:
            keep.add([v.index], 1.0, 'REPLACE')
    mk = o.modifiers.new('neck', 'MASK'); mk.vertex_group = 'keep'
    m = o.modifiers.new('hug', 'SHRINKWRAP'); m.target = tgt; m.vertex_group = 'hug'
    m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'OUTSIDE_SURFACE'; m.offset = 0.009


def _cut(o, rig, top):
    """Keep only the part of a garment below `top` (share of the body's height), e.g. a dress's skirt worn over a shirt."""
    body = next((x for x in rig.children_recursive if x.type == 'MESH' and x.name.endswith('_body')), None)
    if body is None:
        return
    bz = [(body.matrix_world @ v.co).z for v in body.data.vertices]; z0, z1 = min(bz), max(bz)
    mw = o.matrix_world
    keep = o.vertex_groups.new(name='keep')
    for v in o.data.vertices:
        if ((mw @ v.co).z - z0) / max(1e-6, z1 - z0) <= top:
            keep.add([v.index], 1.0, 'REPLACE')
    mk = o.modifiers.new('cut', 'MASK'); mk.vertex_group = 'keep'


def _flat(obj, rgb):
    """One plain colour for a garment (drops its printed pattern, keeps the cloth's bumps)."""
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:       # some garments use their own shader group: give them a plain cloth material
            nm = bpy.data.materials.new(f'{obj.name}_flat'); nm.use_nodes = True
            b2 = nm.node_tree.nodes['Principled BSDF']
            b2.inputs['Base Color'].default_value = (*rgb, 1); b2.inputs['Roughness'].default_value = 0.8
            nm['tinted'] = 1; slot.material = nm
            continue
        inp = bsdf.inputs['Base Color']
        for l in list(inp.links):
            nt.links.remove(l)
        inp.default_value = (*rgb, 1)
        if 'Roughness' in bsdf.inputs:
            bsdf.inputs['Roughness'].default_value = 0.8
        m['tinted'] = 1


SKIN_FLAT = {'fair': (0.86, 0.66, 0.53), 'wheatish': (0.74, 0.52, 0.38), 'brown': (0.56, 0.37, 0.25),
             'dark': (0.38, 0.24, 0.16)}


def _avg_color(img):
    try:
        px = img.pixels[:]
        n = len(px) // 4
        step = max(1, n // 4000)
        r = g = b = c = 0.0
        for i in range(0, n, step):
            a = px[i * 4 + 3]
            if a < 0.5:
                continue
            r += px[i * 4]; g += px[i * 4 + 1]; b += px[i * 4 + 2]; c += 1
        return (r / c, g / c, b / c) if c else None
    except Exception:
        return None


def _cartoon(p):
    """Cartoon 3D: every surface becomes one smooth colour, with a soft dark outline and a slightly bigger
    head, like an animated film."""
    import toon
    tone = p.tone_rgb
    skin = next((v for k, v in SKIN_FLAT.items() if SKIN_TONES[k] == tone), None) or tuple(c * 0.95 for c in tone)
    meshes = [p.mesh] + [o for o in p.rig.children_recursive if o.type == 'MESH']
    for o in meshes:
        n = o.name.lower()
        if ('eye' in n and 'brow' not in n and 'lash' not in n) or 'teeth' in n or 'tongue' in n:
            continue
        if o == p.mesh:
            col, rough, sss = skin, 0.55, 0.0
        elif (p.hair_name and p.hair_name in n) or 'brow' in n or 'lash' in n or any(f in n for f in ('beard', 'moustache')):
            col, rough, sss = p.hair_rgb, 0.5, 0.0
        else:
            col = next((rgb for c, rgb in p.colors.items() if c in n), None)
            if col is None:
                img = None
                for slot in o.material_slots:
                    if slot.material and slot.material.use_nodes:
                        img = next((x.image for x in slot.material.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image), None)
                        if img:
                            break
                col = _avg_color(img) if img else (0.6, 0.6, 0.6)
            rough, sss = 0.75, 0.0
        m = bpy.data.materials.new(f'{o.name}_toon'); m.use_nodes = True
        bs = m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value = (*[min(1.0, c * 1.08) for c in col], 1)
        bs.inputs['Roughness'].default_value = rough
        for k, v in (('Subsurface Weight', sss), ('Specular IOR Level', 0.2)):
            if k in bs.inputs:
                bs.inputs[k].default_value = v
        alpha_img = None
        if 'lash' in n or 'brow' in n or (p.hair_name and p.hair_name in n) or 'beard' in n or 'moustache' in n:
            # keep the strands' cut-out shape from the original texture's alpha
            for slot in o.material_slots:
                if slot.material and slot.material.use_nodes:
                    alpha_img = next((x.image for x in slot.material.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image), None)
                    if alpha_img:
                        break
        if alpha_img is not None:
            nt = m.node_tree
            tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = alpha_img
            nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
        for slot in o.material_slots:
            slot.material = m
    hb = p.rig.pose.bones[B + 'Head']
    hb.scale = (1.12, 1.12, 1.12)
    hb.keyframe_insert('scale', frame=0)
    p.style = 'cartoon'

