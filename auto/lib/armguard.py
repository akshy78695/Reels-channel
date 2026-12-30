"""Keep every person's hands and forearms out of their own body, in every pose and through the whole shot.

shotrun.py calls guard(1, n) after a shot's build(): it plays the shot every few frames, finds the frames where a
hand or forearm sinks into the torso, hips or a thigh (the same body cross-sections lib/geocheck.py uses), and
swings that upper arm out from the body just enough, easing in and out over a few frames so the motion stays
smooth. Arms moved by motion capture are turned at the shoulder; arms placed with hand_at()/reach() (IK) have
their hand target moved out to the side instead. Off with ARMGUARD=0.
"""
import math
import os
import time

import bpy
import numpy as np
from mathutils import Quaternion, Vector

import geocheck as G

B = 'mixamorig:'
STEP = int(os.environ.get('ARMGUARD_STEP', '2'))   # frames between looks (the writer's quick checks use 3)
SPREAD = 6        # frames the correction eases in and out over
MAX_DEG = 24.0


def _clip(co, top, sd):
    """Points of the `sd` hand/forearm inside the torso or either thigh."""
    torso = [i for i, b in enumerate(top) if b in G.TORSO]
    hand = [i for i, b in enumerate(top) if b and (b.startswith(sd + 'Hand') or b == sd + 'ForeArm')][::2]
    if not torso or not hand:
        return 0
    k = G._inside_slices(G._slices(co, torso), co, hand, 0.012)
    for leg in ('LeftUpLeg', 'RightUpLeg'):
        th = [i for i, b in enumerate(top) if b == leg]
        if th:
            k += G._inside_slices(G._slices(co, th), co, hand, 0.008)
    return k


def _ik_on(rig, sd):
    pb = rig.pose.bones.get(B + sd + 'ForeArm')
    if not pb:
        return None
    for c in pb.constraints:
        if c.type == 'IK' and c.influence > 0.5 and c.target:
            return c
    return None


def _scan(frames):
    """{(rig, side): {frame: (points inside, ik constraint or None)}}"""
    sc = bpy.context.scene
    out = {}
    for f in frames:
        sc.frame_set(f)
        ppl = G._people(bpy.context.evaluated_depsgraph_get())
        for name, (co, top, _p) in ppl.items():
            rig = bpy.data.objects[name]
            for sd in ('Left', 'Right'):
                k = _clip(co, top, sd)
                if k > 3:
                    out.setdefault((name, sd), {})[f] = (k, _ik_on(rig, sd))
    return out


def _weights(bad):
    """Per-frame degrees: `extra` at each bad frame, eased to 0 over SPREAD frames either side."""
    w = {}
    for f, deg in bad.items():
        for d in range(-SPREAD - STEP, SPREAD + STEP + 1):
            a = deg * max(0.0, 1 - max(0, abs(d) - STEP) / SPREAD)
            if a > 0:
                w[f + d] = max(w.get(f + d, 0.0), a)
    return w


def _fcurves(obj, path):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    import mocap
    return [fc for fc in mocap._fcurves(ad.action) if fc.data_path == path]


def _turn_fk(rig, sd, w):
    """Swing the upper arm out from the body about the person's front-back axis by w[frame] degrees."""
    path = f'pose.bones["{B}{sd}Arm"].rotation_quaternion'
    fcs = sorted(_fcurves(rig, path), key=lambda c: c.array_index)
    if len(fcs) != 4:
        return 0
    keyed = sorted({int(round(k.co[0])) for k in fcs[0].keyframe_points})
    lo, hi = min(w), max(w)
    todo = [t for t in keyed if lo <= t <= hi and w.get(t, 0) > 0]
    # frames between keys pick up the change by interpolation; make sure the eased edges are keyed too
    sc = bpy.context.scene
    pb = rig.pose.bones[B + sd + 'Arm']
    sg = 1 if sd == 'Left' else -1
    new = {}
    for t in todo:
        sc.frame_set(t)
        qa = pb.matrix.to_quaternion()                       # armature space
        basis = pb.rotation_quaternion.copy()
        C = qa @ basis.inverted()
        R = Quaternion((0, 1, 0), -sg * math.radians(w[t]))
        new[t] = C.inverted() @ R @ qa
    for t, q in new.items():
        for i, fc in enumerate(fcs):
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == t:
                    d = q[i] - kp.co[1]
                    kp.co[1] = q[i]; kp.handle_left[1] += d; kp.handle_right[1] += d
    for fc in fcs:
        fc.update()
    return len(new)


def _push_ik(rig, sd, c, w):
    """Move the IK hand target out to the side (rig space) by about 1 cm per degree."""
    tgt = c.target
    fcs = sorted(_fcurves(tgt, 'location'), key=lambda f: f.array_index)
    if len(fcs) != 3:
        return 0
    sc = bpy.context.scene
    sc.frame_set(min(w))
    hb = rig.pose.bones[B + sd + 'Hand']
    hx = (hb.head).x                                       # rig space: which side the hand is on
    out = 1 if hx >= 0 else -1
    n = 0
    keyed = {int(round(k.co[0])): k for k in fcs[0].keyframe_points}
    for t, deg in w.items():
        if t in keyed:
            kp = keyed[t]; d = out * deg * 0.01
            kp.co[1] += d; kp.handle_left[1] += d; kp.handle_right[1] += d; n += 1
    if n == 0:                                             # target held still by one key: key the eased push
        for t in sorted(w):
            sc.frame_set(t)
            base = Vector(tgt.location)
            tgt.location = (base.x + out * w[t] * 0.01, base.y, base.z)
            tgt.keyframe_insert('location', frame=t); n += 1
    fcs[0].update()
    return n


def guard(f0, f1, log=print):
    if os.environ.get('ARMGUARD') == '0':
        return
    if not any(o.type == 'ARMATURE' and not o.hide_render for o in bpy.context.scene.objects):
        return
    t0 = time.time()
    frames = list(range(f0, f1 + 1, STEP))
    total = {}
    bad = _scan(frames)
    for rnd in range(4):
        if not bad:
            break
        for (name, sd), fr in bad.items():
            rig = bpy.data.objects[name]
            add = {f: min(MAX_DEG - total.get((name, sd, f), 0), 7.0 + 0.15 * k) for f, (k, _c) in fr.items()}
            add = {f: a for f, a in add.items() if a > 0.5}
            if not add:
                continue
            for f, a in add.items():
                total[(name, sd, f)] = total.get((name, sd, f), 0) + a
            ik = {f: c for f, (k, c) in fr.items() if c is not None and f in add}
            fk = {f: a for f, a in add.items() if f not in ik}
            if fk:
                _turn_fk(rig, sd, _weights(fk))
            if ik:
                c = next(iter(ik.values()))
                _push_ik(rig, sd, c, _weights({f: add[f] for f in ik}))
        again = sorted({f for fr in bad.values() for f in fr})
        bad = _scan(again)
    left = sum(len(v) for v in bad.values())
    fixed = len({(n, s, f) for (n, s, f) in total})
    if fixed:
        log(f'armguard: moved arms out on {fixed} frame(s), {left} still close, {time.time() - t0:.0f} s')
