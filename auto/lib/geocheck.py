"""Geometry check for a built shot, run in Blender before anything is rendered (no Gemini needed).

Catches what the animation benchmark reviewer kept failing nightly reels on:
  - things floating in the air (a tree with no trunk on the ground, a phone beside a shoulder, a rickshaw above
    the road, a person whose feet don't reach the floor),
  - a person's body passing through furniture or walls (torso in a mattress, legs in a counter),
  - an arm or hand going into the person's own body,
  - two people in one shot who look the same (same build, hair and clothes),
  - a bare set (walls and floor with almost nothing in view) and plain untextured blocks standing in for things.

    from geocheck import check
    problems = check(frame)          # list of plain-English problems, empty when the shot is fine

Only what the camera can see is reported. Works on the scene as built by a reel's shots.py (toon.py, city.py,
sets.py and people.py objects alike).
"""
import math, os, re
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

B = 'mixamorig:'
# objects that may hang in the air on purpose
HOLDER = re.compile(r'cable|wire|rope|line|string|garland|toran|bunting|cord', re.I)
AIRBORNE = re.compile(r'sky|cloud|sun\b|moon|star|bird|kite|balloon|aeroplane|airplane|plane_fly|jet|helicopter|'
                      r'drone|dust|mote|particle|spark|firefl|rain|drop|snow|smoke|mist|fog|glow|halo|orb|eye|'
                      r'ghost|spirit|light|lamp|bulb|fan|chandelier|cable|wire|rope|line|string|garland|toran|'
                      r'bunting|fairy|lantern|bat\b|insect|mosquito|fly\b|leaf_fall|confetti|bubble|steam|flame|'
                      r'fire\b|flame|\bray|beam|\bcam\b|tgt|target|overlay|text|label|sign_hang|hang', re.I)
TORSO = {'Hips', 'Spine', 'Spine1', 'Spine2'}
CHEST = {'Spine1', 'Spine2'}


def _root(o):
    while o.parent:
        o = o.parent
    return o


def _textured(ob):
    for m in ob.data.materials if ob.data else []:
        if not m:
            continue
        if m.name.startswith(('pbr_', 'plaster_', 'set_')):
            return True
        if m.use_nodes and any(n.type in ('TEX_IMAGE', 'TEX_NOISE', 'TEX_VORONOI', 'TEX_WAVE', 'TEX_BRICK',
                                          'TEX_CHECKER', 'TEX_MUSGRAVE') for n in m.node_tree.nodes):
            return True
    return False


def _emissive(ob):
    for m in ob.data.materials if ob.data else []:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'EMISSION' and n.inputs['Strength'].default_value > 0.5:
                    return True
                if n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in n.inputs and \
                        n.inputs['Emission Strength'].default_value > 0.5:
                    return True
    return False


def _view_rect(scene, cam, lo, hi):
    """Screen rectangle (0..1) the box covers, clipped to the frame, or None when it is out of view."""
    xs, ys = [], []
    for c in ((lo.x, lo.y, lo.z), (hi.x, lo.y, lo.z), (lo.x, hi.y, lo.z), (hi.x, hi.y, lo.z),
              (lo.x, lo.y, hi.z), (hi.x, lo.y, hi.z), (lo.x, hi.y, hi.z), (hi.x, hi.y, hi.z)):
        v = world_to_camera_view(scene, cam, Vector(c))
        if v.z > 0.05:
            xs.append(v.x); ys.append(v.y)
    if not xs:
        return None
    x0, x1, y0, y1 = max(0, min(xs)), min(1, max(xs)), max(0, min(ys)), min(1, max(ys))
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1, y1)


def _items(dg, scene, cam):
    out = []
    for inst in dg.object_instances:
        ob = inst.object
        if ob.type != 'MESH':
            continue
        orig = ob.original
        par = inst.parent.original if inst.is_instance and inst.parent else None
        root = _root(par if par else orig)
        if root.hide_render or orig.hide_render or (par and par.hide_render):
            continue
        M = inst.matrix_world.copy()
        pts = [M @ Vector(c) for c in ob.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        if (hi - lo).length < 1e-4:
            continue
        person = root.type == 'ARMATURE'
        name = orig.name if not par else par.name
        out.append(dict(group=root.name, name=name, lo=lo, hi=hi, ob=orig, M=M, person=person,
                        rect=_view_rect(scene, cam, lo, hi), inst=bool(par),
                        textured=_textured(orig), nf=len(ob.data.polygons) if ob.data else 0,
                        emissive=_emissive(orig)))
    return out


def _floating(items, scene, verts=None):
    """Groups of things that touch nothing standing on the ground."""
    if not items:
        return []
    lo = np.array([tuple(i['lo']) for i in items]); hi = np.array([tuple(i['hi']) for i in items])
    big = [(i['hi'].x - i['lo'].x) * (i['hi'].y - i['lo'].y) > 1.0 for i in items]
    floor = min((items[k]['lo'].z for k in range(len(items)) if big[k]), default=float(lo[:, 2].min()))
    # a floor slab has a thickness: things standing on it start at its top, not its underside
    ftop = max((items[k]['hi'].z for k in range(len(items)) if big[k] and items[k]['lo'].z <= floor + 0.01
                and items[k]['hi'].z - items[k]['lo'].z < 0.35), default=floor)
    floor = max(floor, ftop)
    n = len(items)
    grounded = np.zeros(n, bool)
    for k, it in enumerate(items):
        d = it['hi'] - it['lo']
        slab = d.x * d.y > 1.0 and d.z < 0.6 and not it['person']      # a floor, a road, a terrace: set down on purpose
        if slab:                                                        # ... unless something is under it (a ceiling)
            under = np.all(lo[:, :2] < hi[k, :2], axis=1) & np.all(hi[:, :2] > lo[k, :2], axis=1) & (hi[:, 2] <= lo[k, 2] + 0.01)
            under[k] = False
            slab = not under.any()
        if slab or it['lo'].z <= floor + 0.05:
            grounded[k] = True
    exempt = np.array([bool(AIRBORNE.search(it['name']) or AIRBORNE.search(it['group']) or it['emissive']) for it in items])
    # a line, rope or wire tied to something grounded holds what hangs on it (washing on a clothesline)
    holder = np.array([bool(HOLDER.search(it['name']) or HOLDER.search(it['group'])) for it in items])
    air = exempt & ~holder
    # union-find over touching boxes (3 cm tolerance) and parts of one object
    par = list(range(n))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a

    def u(a, b):
        a, b = f(a), f(b)
        if a != b:
            par[a] = b
    first = {}
    for k, it in enumerate(items):
        g = it['group']
        m = re.match(r'b(\d+)_', g)             # a city.building() part whose base empty was removed: still one building
        if m:
            g = f'bld{m.group(1)}'
        if g in first:
            u(k, first[g])
        else:
            first[g] = k
    t = 0.05
    isp = np.array([it['person'] for it in items])
    for k in range(n):
        hit = np.all(lo[k] - t <= hi, axis=1) & np.all(hi[k] + t >= lo, axis=1)
        if air[k] and not grounded[k]:
            continue                       # cables, lights, birds don't hold anything up
        for j in np.nonzero(hit)[0]:
            if j <= k or (air[j] and not grounded[j]):
                continue
            if isp[k] != isp[j] and verts is not None:          # a thing touches a person only where the body is
                pk, ob = (k, j) if isp[k] else (j, k)
                v = verts.get(items[pk]['group'])
                if v is not None:
                    a, b = lo[ob] - 0.04, hi[ob] + 0.04
                    if not np.any(np.all((v >= a) & (v <= b), axis=1)):
                        continue
            u(k, int(j))
    comp = {}
    for k in range(n):
        comp.setdefault(f(k), []).append(k)
    out = []
    for ks in comp.values():
        if any(grounded[k] for k in ks):
            continue
        ks = [k for k in ks if not exempt[k]]
        if not ks:
            continue
        seen = [k for k in ks if items[k]['rect']]
        if not seen:
            continue
        size = max((items[k]['hi'] - items[k]['lo']).length for k in ks)
        if size < 0.06:
            continue
        names = sorted({items[k]['group'] for k in ks})
        gap = min(items[k]['lo'].z for k in ks) - floor
        who = ', '.join(names[:4])
        if any(items[k]['person'] for k in ks):
            out.append(f'{who}: the person floats {gap:.2f} m above the floor (feet must stand on the floor, or sit '
                       f'on a seat at its real height)')
        else:
            out.append(f'{who} floats in the air ({gap:.2f} m above the floor, touching nothing): rest it on the '
                       f'floor or on the top of a table/shelf (its bottom at that surface\'s height); if it belongs on a wall (an AC unit, '
                       f'clock, mirror, sign, TV) place it with S.mount(model, x, y, z) so its back touches the wall; or remove it')
    return out


def _weights(me_orig):
    """Each body vertex's main bone (None for helper geometry)."""
    gi = {g.index: g.name for g in me_orig.vertex_groups}
    body = next((g.index for g in me_orig.vertex_groups if g.name == 'body'), None)
    top = []
    for v in me_orig.data.vertices:
        best, bw, isbody = None, 0.0, body is None
        for g in v.groups:
            if g.group == body and g.weight > 0.5:
                isbody = True
            nm = gi.get(g.group, '')
            if nm.startswith(B) and g.weight > bw:
                best, bw = nm[len(B):], g.weight
        top.append(best if isbody else None)
    return top


_WCACHE = {}


def _people(dg):
    """Bodies with masks off (so vertex order matches the base mesh): {rig_name: (world verts array, bones list)}."""
    rigs = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE' and not o.hide_render]
    out = {}
    masks = []
    for r in rigs:
        for c in r.children:
            if c.type == 'MESH' and c.name.endswith('_body'):
                for m in c.modifiers:
                    if m.type == 'MASK' and m.show_viewport:
                        m.show_viewport = False; masks.append(m)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    try:
        for r in rigs:
            body = next((c for c in r.children if c.type == 'MESH' and c.name.endswith('_body')), None)
            if not body:
                continue
            ev = body.evaluated_get(dg)
            me = ev.to_mesh()
            if len(me.vertices) != len(body.data.vertices):
                ev.to_mesh_clear(); continue
            if body.name not in _WCACHE:
                _WCACHE[body.name] = _weights(body)
            co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
            co = co.reshape(-1, 3)
            M = np.array(ev.matrix_world)
            co = co @ M[:3, :3].T + M[:3, 3]
            polys = [tuple(p.vertices) for p in me.polygons]
            ev.to_mesh_clear()
            out[r.name] = (co, _WCACHE[body.name], polys)
    finally:
        for m in masks:
            m.show_viewport = True
        bpy.context.view_layer.update()
    return out


def _hull(pts):
    """2D convex hull (counter-clockwise) of a list of (x, y)."""
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _depth_in(hull, p):
    """How far (m) point p lies inside a CCW convex polygon (negative = outside)."""
    best = 1e9
    for i in range(len(hull)):
        a, b = hull[i], hull[(i + 1) % len(hull)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ex, ey) or 1e-9
        d = (ex * (p[1] - a[1]) - ey * (p[0] - a[0])) / L
        best = min(best, d)
    return best


def _slices(co, idx, band=0.04):
    """Cross-sections of the posed body part made of vertices idx: {band index: hull}."""
    out = {}
    for i in idx:
        out.setdefault(int(co[i][2] // band), []).append((round(float(co[i][0]), 3), round(float(co[i][1]), 3)))
    return {k: _hull(v) for k, v in out.items() if len(v) >= 8}


def _inside_slices(sl, co, idx, margin, band=0.04):
    n = 0
    for i in idx:
        h = sl.get(int(co[i][2] // band))
        if h and len(h) >= 3 and _depth_in(h, (co[i][0], co[i][1])) > margin:
            n += 1
    return n


def _limbs(people):
    out = []
    for name, (co, top, polys) in people.items():
        torso = [i for i, b in enumerate(top) if b in TORSO]
        chest = [i for i, b in enumerate(top) if b in CHEST]
        if not torso:
            continue
        ts = _slices(co, torso); cs = _slices(co, chest)
        for sd, side in (('Left', 'left'), ('Right', 'right')):
            hand = [i for i, b in enumerate(top) if b and (b.startswith(sd + 'Hand') or b == sd + 'ForeArm')][::2]
            k = _inside_slices(ts, co, hand, 0.03)
            if k > 12:
                out.append(f'{name}: the {side} hand/forearm goes into the body ({k} points inside the torso): '
                           f'keep the hand in front of or beside the body (hold_front(), reach() to a point in front, '
                           f'or free_arm())')
                continue
            th = 0
            for leg in ('LeftUpLeg', 'RightUpLeg'):
                li = [i for i, b in enumerate(top) if b == leg]
                if li:
                    th += _inside_slices(_slices(co, li), co, hand, 0.02)
            if th > 10:
                out.append(f'{name}: the {side} hand/forearm goes into a thigh ({th} points): keep the hand beside the leg '
                           f'(hand_at() a little out to the side, or free_arm())')
                continue
            upper = [i for i, b in enumerate(top) if b == sd + 'Arm'][::2]
            k = _inside_slices(cs, co, upper, 0.05)
            if k > 30:
                out.append(f'{name}: the {side} upper arm sinks into the chest near the shoulder ({k} points): '
                           f'the arm must hang beside the body, not inside it')
    return out


def _solid(it):
    d = it['hi'] - it['lo']
    return min(d) > 0.06 and it['nf'] >= 6 and not AIRBORNE.search(it['name'])


def _through(people, items, dg):
    out = []
    for name, (co, top, polys) in people.items():
        idx = [i for i, b in enumerate(top) if b][::4]
        pts = co[idx]
        bone_of = {tuple(co[i]): top[i] for i in idx}
        plo, phi = pts.min(0), pts.max(0)
        hits = {}
        for it in items:
            if it['person'] or not _solid(it):
                continue
            lo, hi = np.array(tuple(it['lo'])), np.array(tuple(it['hi']))
            if np.any(lo > phi) or np.any(hi < plo):
                continue
            sel = pts[np.all(pts >= lo + 0.03, axis=1) & np.all(pts <= hi - 0.03, axis=1)]
            if len(sel) < 10:
                continue
            try:
                bvh = BVHTree.FromObject(it['ob'].evaluated_get(dg), dg)
            except Exception:
                continue
            Mi = it['M'].inverted(); M = it['M']
            k = 0; dbg = []
            for p in sel:
                pl = Mi @ Vector(p)
                hit = bvh.find_nearest(pl)
                if hit[0] is None:
                    continue
                q, nrm = hit[0], hit[1]
                if (pl - q).dot(nrm) < 0 and ((M @ q) - Vector(p)).length > 0.06:
                    k += 1; dbg.append(bone_of.get(tuple(p), '?'))
            if os.environ.get('GEODEBUG') and k:
                from collections import Counter
                print('GEODEBUG', name, it['name'], k, Counter(dbg).most_common(6))
            if k >= 45:
                hits[it['group'] if it['inst'] or it['group'] != it['name'] else it['name']] = \
                    hits.get(it['group'], 0) + k
        for g, k in sorted(hits.items(), key=lambda x: -x[1])[:2]:
            out.append(f'{name}\'s body passes through {g} ({k} points inside it): stand beside it, or sit on it at '
                       f'its real seat height (sets.py seats), never inside it')
    return out


def _lookalikes():
    rigs = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE' and not o.hide_render and 'look' in o]
    out = []
    for i, a in enumerate(rigs):
        for b in rigs[i + 1:]:
            same = sum(a.get(k) == b.get(k) for k in ('look', 'hair', 'wear', 'col'))
            if same >= 3:
                out.append(f'{a.name} and {b.name} look the same (same build, hair and clothes): give them a different '
                           f'look, hair, outfit and colour (sets.py CAST has people who already look different)')
    return out


def _dressing(items, scene):
    out = []
    groups = {}
    for it in items:
        if it['rect']:
            groups.setdefault(it['group'], []).append(it)
    person_area = 0.0
    plain = []
    count = 0
    for g, its in groups.items():
        if any(i['person'] for i in its):
            r = [i['rect'] for i in its if i['rect']]
            if r:
                x0 = min(q[0] for q in r); y0 = min(q[1] for q in r); x1 = max(q[2] for q in r); y1 = max(q[3] for q in r)
                person_area = max(person_area, (x1 - x0) * (y1 - y0))
            continue
        if len(its) > 25:
            count += 4; continue
        big = any(max(i['hi'] - i['lo']) > 2.6 for i in its)
        if its[0]['inst']:
            count += 1; continue
        if big:
            continue
        if all(i['emissive'] for i in its):
            continue
        area = max((i['rect'][2] - i['rect'][0]) * (i['rect'][3] - i['rect'][1]) for i in its)
        if not any(i['textured'] for i in its) and len(its) <= 2 and sum(i['nf'] for i in its) < 400 and area > 0.02 \
                and not AIRBORNE.search(g):
            plain.append((area, g))
        if area > 0.002:
            count += 1
    if person_area < 0.3 and count < 5:
        out.append(f'the set looks bare: only {count} things in view besides walls and floor. Use a ready-made set from '
                   f'sets.py (dressed rooms, shops, streets) or add real props (prop()) on the floor, walls and surfaces')
    plain.sort(reverse=True)
    if len(plain) >= 3 or (plain and plain[0][0] > 0.15):
        out.append('plain untextured blocks in view (' + ', '.join(g for _, g in plain[:5]) + '): use real models '
                   '(prop()), sets.py pieces or pbr() materials instead of flat-colour boxes, cylinders and spheres')
    return out


def check(frame=None):
    scene = bpy.context.scene
    if frame is not None:
        scene.frame_set(frame)
    cam = scene.camera
    if not cam:
        return ['the shot has no camera']
    dg = bpy.context.evaluated_depsgraph_get()
    probs = []
    try:
        ppl = _people(dg)
    except Exception as e:
        print('geocheck: people skipped', e); ppl = {}
    dg = bpy.context.evaluated_depsgraph_get()
    items = _items(dg, scene, cam)
    allv = {}
    for o in scene.objects:                     # every visible mesh of each person (clothes, hair, held things)
        if o.type == 'ARMATURE' and not o.hide_render:
            pts = []
            for c in o.children_recursive:
                if c.type == 'MESH' and not c.hide_render:
                    ev = c.evaluated_get(dg); me = ev.to_mesh()
                    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
                    M = np.array(ev.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
                    pts.append(co[::3]); ev.to_mesh_clear()
            if pts:
                allv[o.name] = np.concatenate(pts)
    probs += _floating(items, scene, allv)
    seen_people = {i['group'] for i in items if i['person'] and i['rect']}
    ppl = {k: v for k, v in ppl.items() if k in seen_people}
    probs += _limbs(ppl)
    probs += _through(ppl, items, dg)
    probs += _lookalikes()
    probs += _dressing(items, scene)
    return probs
