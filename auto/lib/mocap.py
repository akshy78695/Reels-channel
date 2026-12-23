"""Real motion capture for people.py characters.

The clips in auto/assets/mocap are from the CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu),
in Bruce Hahne's Motionbuilder-friendly BVH conversion. CMU places no restrictions on their use.
Every file starts with a T-pose facing +Z, which Blender's importer turns to face -Y, the way people.py
characters face.

Retargeting is done in world space: for each mapped bone, the change from the source T-pose is applied
to the target's own T-pose, so bones that are missing on one side (Neck1, finger bases) don't matter.
"""
import math, os
import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS_DIR = os.path.join(HERE, '..', 'assets', 'mocap')
B = 'mixamorig:'

# source (CMU) bone -> target (MPFB mixamo) bone, parents before children
MAP = [('Hips', 'Hips'), ('LowerBack', 'Spine'), ('Spine', 'Spine1'), ('Spine1', 'Spine2'),
       ('Neck', 'Neck'), ('Head', 'Head'),
       ('LeftShoulder', 'LeftShoulder'), ('LeftArm', 'LeftArm'), ('LeftForeArm', 'LeftForeArm'),
       ('LeftHand', 'LeftHand'),
       ('RightShoulder', 'RightShoulder'), ('RightArm', 'RightArm'), ('RightForeArm', 'RightForeArm'),
       ('RightHand', 'RightHand'),
       ('LeftUpLeg', 'LeftUpLeg'), ('LeftLeg', 'LeftLeg'), ('LeftFoot', 'LeftFoot'),
       ('LeftToeBase', 'LeftToeBase'),
       ('RightUpLeg', 'RightUpLeg'), ('RightLeg', 'RightLeg'), ('RightFoot', 'RightFoot'),
       ('RightToeBase', 'RightToeBase')]
ARM_BONES = {'L': ['LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand'],
             'R': ['RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']}

# named clips: file, first and last source frame (120 fps; 1 is the T-pose), what it is
CLIPS = {
    'walk':        ('02_01', 2, 344, 'ordinary walk'),
    'walk_b':      ('07_01', 2, 99999, 'ordinary walk, another person'),
    'walk_slow':   ('07_04', 2, 99999, 'slow walk'),
    'walk_tired':  ('08_04', 2, 99999, 'slow, heavy walk'),
    'stop':        ('16_33', 2, 99999, 'slow walk that comes to a stop'),
    'wait':        ('40_10', 2, 99999, 'standing, waiting for a bus: weight shifts, looks around'),
    'talk':        ('18_08', 2, 99999, 'standing and explaining with hand gestures'),
    'talk_b':      ('19_08', 2, 99999, 'standing and explaining with hand gestures, another person'),
    'sit_think':   ('13_04', 2, 99999, 'sitting on a stool, chin in hand'),
    'sit_stand':   ('13_01', 2, 99999, 'sits on a high stool, then stands up'),
    'sit_relax':   ('14_30', 2, 99999, 'sitting, ankle on knee, hand on chin'),
    'creep':       ('77_34', 2, 99999, 'creeping forward and pausing (horror)'),
    'look_around': ('77_05', 2, 99999, 'looking around with a torch (horror)'),
    'pick_up':     ('02_06', 2, 99999, 'bends over, scoops something up, stands, lifts an arm'),
    'turn':        ('69_13', 2, 99999, 'walk and turn in place'),
    'wave':        ('13_26', 2, 99999, 'waving and pointing'),
    'reach':       ('15_06', 2, 99999, 'leans forward and reaches for something'),
    'tired_drink': ('62_12', 2, 99999, 'slumped, drinking after a hard day'),
}
ARM_IN = 5.0          # degrees
WALKS = {'walk', 'walk_b', 'walk_slow', 'walk_tired', 'creep'}
_CACHE = {}


def _load(name):
    """Import a clip once; keep per-frame (30 fps) source bone world rotations relative to the T-pose,
    hips positions, and the T-pose bone directions."""
    if name in _CACHE:
        return _CACHE[name]
    fn, a, b, _ = CLIPS[name]
    path = os.path.join(CLIPS_DIR, fn + '.bvh')
    scn = bpy.context.scene
    keep_frame = scn.frame_current
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=path, global_scale=1.0, frame_start=1, use_fps_scale=False,
                            rotate_mode='NATIVE', axis_forward='-Z', axis_up='Y')
    src = [o for o in bpy.data.objects if o not in before and o.type == 'ARMATURE'][0]
    last = int(src.animation_data.action.frame_range[1])
    b = min(b, last)
    names = [s for s, _ in MAP]

    def grab(f):
        scn.frame_set(f)
        out = {}
        for s in names:
            pb = src.pose.bones[s]
            m = src.matrix_world @ pb.matrix
            out[s] = (m.to_quaternion(), m.translation.copy(), (src.matrix_world @ pb.tail) - m.translation)
        return out

    t = grab(1)
    tq_inv = {s: t[s][0].inverted() for s in names}
    tdir = {s: (t[s][2].normalized() if t[s][2].length > 1e-6 else None) for s in names}
    frames = []
    for f in range(a, b + 1, 4):                       # 120 fps -> 30 fps
        g = grab(f)
        frames.append({'rot': {s: g[s][0] @ tq_inv[s] for s in names}, 'hips': g['Hips'][1]})
    scn.frame_set(keep_frame)
    act = src.animation_data.action
    bpy.data.objects.remove(src, do_unlink=True)
    if act and act.users == 0:
        bpy.data.actions.remove(act)
    hips_h = t['Hips'][1].z
    feet = min(t['LeftFoot'][1].z, t['RightFoot'][1].z)
    clip = {'frames': frames, 'tdir': tdir, 'hips_h': hips_h - feet, 'feet_z': feet,
            'thips': t['Hips'][1], 'tl': t['LeftUpLeg'][1], 'tr': t['RightUpLeg'][1]}
    _prep(name, clip)
    _CACHE[name] = clip
    return clip


def _yaw_q(angle):
    return Quaternion((0, 0, 1), angle)


def _prep(name, clip):
    """Turn the clip so the person walks (or faces) toward -Y, and for walks find one clean gait cycle
    and strip the forward travel, so it can loop in place while the rig object carries the person."""
    fr = clip['frames']
    if name in WALKS and len(fr) > 20:
        d = fr[-1]['hips'] - fr[0]['hips']
    else:
        # facing from the hips: forward = up x (right hip - left hip), averaged
        fw = Vector((0, 0, 0))
        for f in fr[::5]:
            qh = f['rot']['Hips']
            r = qh @ (clip['tr'] - clip['tl'])
            fw += Vector((0, 0, 1)).cross(r)
        d = fw
    d.z = 0
    ang = math.atan2(d.x, -d.y) if d.length > 1e-6 else 0.0     # angle from -Y
    yc = _yaw_q(-ang)
    for f in fr:
        f['rot'] = {s: yc @ q for s, q in f['rot'].items()}
        f['hips'] = yc @ (f['hips'] - clip['thips'])
    clip['loop'] = None
    if name in WALKS and len(fr) > 50:
        # best loop: two frames 26 to 44 apart (one full gait cycle) with the most similar legs
        legs = ['LeftUpLeg', 'LeftLeg', 'RightUpLeg', 'RightLeg', 'LeftArm', 'RightArm']
        best = None
        lo, hi = len(fr) // 5, len(fr) - 45
        for i in range(lo, max(lo + 1, hi)):
            for j in range(i + 26, min(len(fr), i + 45)):
                c = sum(fr[i]['rot'][s].rotation_difference(fr[j]['rot'][s]).angle for s in legs)
                if best is None or c < best[0]:
                    best = (c, i, j)
        _, i, j = best
        cyc = fr[i:j]
        travel = fr[j]['hips'] - fr[i]['hips']
        travel.z = 0
        n = j - i
        clip['loop'] = {'frames': cyc, 'n': n, 'speed': travel.length / n}   # source units per frame
        base = fr[i]['hips']
        for k, f in enumerate(cyc):
            f['ip'] = f['hips'] - base - travel * (k / n) + Vector((0, 0, base.z))


class Retarget:
    """Per-person data: the target T-pose and the scale from the clip to this person."""

    def __init__(self, rig):
        self.rig = rig
        self.rest = {}
        bones = rig.data.bones
        canon = _load('walk')
        self.scale = None
        corr = {}
        for s, t in MAP:
            # turn the target bone into the source's T-pose. Each bone first moves with its parent's turn,
            # then turns the rest of the way about its own hinge, so elbows and knees keep their bend axis
            bn = bones[B + t]
            par = bn.parent.name.replace(B, '') if bn.parent else None
            c = corr.get(par, Quaternion())
            d = canon['tdir'][s.replace('Hand', 'ForeArm') if s in ('LeftHand', 'RightHand') else s]
            if d is not None and bn.length > 1e-6 and 'Shoulder' not in t:   # keep our own collarbones
                tdir = c @ (bn.tail_local - bn.head_local).normalized()
                c = tdir.rotation_difference(d) @ c
            corr[t] = c
            self.rest[t] = c @ bn.matrix_local.to_quaternion()
        hips = bones[B + 'Hips'].head_local
        foot = min(bones[B + 'LeftFoot'].head_local.z, bones[B + 'RightFoot'].head_local.z)
        self.hips_h = hips.z - foot
        self.scale = self.hips_h / canon['hips_h']
        for s, t in MAP:
            pb = rig.pose.bones[B + t]
            pb.rotation_mode = 'QUATERNION'
        # MakeHuman shoulders sit wider than the CMU actors': bring the arms in a little so they hang
        # beside the body instead of floating out
        self.arm_in = {}
        for side, sg in (('Left', 1), ('Right', -1)):
            q = Quaternion((0, 1, 0), sg * math.radians(ARM_IN))
            for t in (side + 'Arm', side + 'ForeArm', side + 'Hand'):
                self.arm_in[t] = q

    def pose(self, fr, ip=None):
        """Pose-bone basis values (quaternions, hips location) for one source frame."""
        bones = self.rig.data.bones
        M = {}
        out = {}
        for s, t in MAP:
            bn = bones[B + t]
            # the CMU hands carry no real wrist data, so the hand follows its forearm
            src = s.replace('Hand', 'ForeArm') if s in ('LeftHand', 'RightHand') else s
            q = fr['rot'][src] @ self.rest[t]
            if t in self.arm_in:
                q = self.arm_in[t] @ q
            if t == 'Hips':
                p = (ip if ip is not None else fr['hips']) * self.scale
                pos = bn.head_local + p
                m = Matrix.Translation(pos) @ q.to_matrix().to_4x4()
                basis = bn.matrix_local.inverted() @ m
                out[t] = (basis.to_quaternion(), basis.translation.copy())
            else:
                par = bn.parent
                rel = par.matrix_local.inverted() @ bn.matrix_local
                head = (M[par.name.replace(B, '')] @ rel).translation
                m = Matrix.Translation(head) @ q.to_matrix().to_4x4()
                basis = rel.inverted() @ M[par.name.replace(B, '')].inverted() @ m
                out[t] = (basis.to_quaternion(), None)
            M[t] = m
        return out


def key_pose(rig, vals, frame, skip=(), blend=None):
    """Key the basis values; blend=(prev_vals, w) slerps from earlier values by weight w (0 = prev)."""
    for t, (q, loc) in vals.items():
        if t in skip:
            continue
        pb = rig.pose.bones[B + t]
        if blend is not None and t in blend[0]:
            pq, ploc = blend[0][t]
            if pq.dot(q) < 0:
                q = -q
            q = pq.slerp(q, blend[1])
            if loc is not None and ploc is not None:
                loc = ploc.lerp(loc, blend[1])
        pb.rotation_quaternion = q
        pb.keyframe_insert('rotation_quaternion', frame=frame)
        if loc is not None:
            pb.location = loc
            pb.keyframe_insert('location', frame=frame)


def current(rig, frame):
    """Read back the keyed basis values at a frame (to blend a new clip in from where the body is)."""
    ad = rig.animation_data
    out = {}
    if not ad or not ad.action:
        return out
    fc = {}
    for c in _fcurves(ad.action):
        fc[(c.data_path, c.array_index)] = c
    for _, t in MAP:
        dp = f'pose.bones["{B}{t}"].rotation_quaternion'
        if (dp, 0) not in fc:
            continue
        q = Quaternion([fc[(dp, i)].evaluate(frame) for i in range(4)])
        q.normalize()
        loc = None
        lp = f'pose.bones["{B}{t}"].location'
        if t == 'Hips' and (lp, 0) in fc:
            loc = Vector([fc[(lp, i)].evaluate(frame) for i in range(3)])
        out[t] = (q, loc)
    return out


def _fcurves(action):
    """F-curves of an action, for both the old and the layered (Blender 4.4+) action layout."""
    try:
        if action.fcurves:
            return list(action.fcurves)
    except Exception:
        pass
    out = []
    for layer in getattr(action, 'layers', []):
        for strip in layer.strips:
            for bag in getattr(strip, 'channelbags', []):
                out.extend(bag.fcurves)
    return out


def calm_start(name, length, seed=0, limit=16.0):
    """A start frame where the body stays upright (spine within `limit` degrees of vertical) for `length`
    frames, so an idle person never slouches or bends down. seed picks among the good windows."""
    c = _load(name); fr = c['frames']; n = len(fr)
    if 'tilt' not in c:
        up = Vector((0, 0, 1))
        parts = [(b, c['tdir'][b]) for b in ('LowerBack', 'Spine1', 'Neck', 'Head') if c['tdir'].get(b) is not None]
        down = Vector((0, 0, -1))
        arms = [(b, c['tdir'][b]) for b in ('LeftForeArm', 'RightForeArm')]
        # upright, and (for plain standing) hands down by the sides rather than on the hips or raised;
        # an arm angle counts at half weight so talking gestures still pass
        c['tilt'] = [max([math.degrees((f['rot'][b] @ d).angle(up)) for b, d in parts] +
                         [0.35 * math.degrees((f['rot'][b] @ d).angle(down)) for b, d in arms]) for f in fr]
    t = c['tilt']
    length = min(length, n - 1)
    good, best = [], None
    for st in range(0, n - length, 5):
        m = max(t[st:st + length + 1])
        if m <= limit:
            good.append(st)
        if best is None or m < best[0]:
            best = (m, st)
    if good:
        return good[(seed * 7919) % len(good)]
    return best[1]


def face_fix(name, idx, travel=False):
    """Yaw that turns a clip so the body at frame idx faces -Y (the way the character was placed)."""
    c = _load(name)
    fr = (c['loop']['frames'] if travel and c['loop'] else c['frames'])
    f = fr[int(idx) % len(fr)]
    r = f['rot']['Hips'] @ (c['tr'] - c['tl'])
    fw = Vector((0, 0, 1)).cross(r); fw.z = 0
    if fw.length < 1e-6:
        return Quaternion()
    ang = math.atan2(fw.x, -fw.y)
    return _yaw_q(-ang)
