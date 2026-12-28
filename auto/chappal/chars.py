"""The people of the horror reel "Saans": Rohan, Maa, and the thing that wears Maa's face.
MakeHuman bodies (CC0) with full-size skins, real strand hair, our own eyes, and face sliders that can move."""
import os, sys, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
import people, attire
from people import person, LOOKS, B
from fam import cloth
SK = os.path.join(HERE, 'skins'); sm = attire.sm
LOOKS['rohan'] = dict(LOOKS['man_young'], age=.47, weight=.42, muscle=.5, race={'asian': .22, 'caucasian': .58, 'african': .20})
LOOKS['maa'] = dict(LOOKS['woman_middle'], age=.80, weight=.52, race={'asian': .22, 'caucasian': .58, 'african': .20})
SKIN = {'tara': 'tara/tara.png', 'golu': 'young_asian_male/young_lightskinned_male_diffuse3.png', 'rohan': 'young_asian_male/young_lightskinned_male_diffuse3.png', 'maa': 'middleage_asian_female/middleage_lightskinned_female_diffuse2.png', 'thing': 'old_asian_female/old_lightskinned_female_diffuse2.png'}


def svc(n): return getattr(importlib.import_module('bl_ext.user_default.mpfb.services.' + n.lower()), n)


def rest(o):
    """Rest-pose vertex positions with all sliders mixed in."""
    ks = o.data.shape_keys
    if not ks: return np.array([v.co[:] for v in o.data.vertices])
    base = np.array([k.co[:] for k in ks.key_blocks[0].data]); out = base.copy()
    for k in ks.key_blocks[1:]:
        if k.value and not k.mute: out += (np.array([x.co[:] for x in k.data]) - np.array([x.co[:] for x in k.relative_key.data])) * k.value
    return out


def sliders(p, static=None, moving=()):
    """static: {slider: weight} set once. moving: slider names kept as shape keys on the body and on everything fitted to it."""
    TS, CS, LS = svc('TargetService'), svc('ClothesService'), svc('LocationService'); base = LS.get_mpfb_data('targets')
    F = {}
    for d in ('head', 'chin', 'cheek', 'eyes', 'mouth', 'nose', 'neck', 'forehead', 'eyebrows'):
        for f in os.listdir(os.path.join(base, d)): F[f.split('.')[0]] = os.path.join(base, d, f)
    ex = os.path.join(base, 'expression', 'units', 'caucasian')
    for f in os.listdir(ex): F[f.split('.')[0]] = os.path.join(ex, f)
    def hits(k):
        k = k.replace('_', '-'); h = [n for n in F if n in (k, 'l-' + k, 'r-' + k) or n.replace('-left', '').replace('-right', '') == k]
        if not h: raise SystemExit('no slider ' + k)
        return h
    for k, v in (static or {}).items():
        for n in hits(k): TS.load_target(p.mesh, F[n], weight=v)
    fitted = [o for o in p.rig.children_recursive if o.type == 'MESH' and any(q in o.name.lower() for q in ('eyelash', 'eyebrow', 'low-poly', 'teeth', 'tongue'))]
    def refit():
        for o in fitted:
            if o.data.shape_keys: o.shape_key_clear()
            CS.fit_clothes_to_human(o, p.mesh)
    refit(); base_co = {o: np.array([v.co[:] for v in o.data.vertices]) for o in fitted}; p.keys = {}; rec = {}
    for k in moving:
        for n in hits(k):
            before = {x.name for x in p.mesh.data.shape_keys.key_blocks}
            TS.load_target(p.mesh, F[n], weight=1.0)
            kb = next(x for x in p.mesh.data.shape_keys.key_blocks if x.name not in before); kb.slider_max = 4; kb.slider_min = -1
            refit(); rec[n] = {o: np.array([v.co[:] for v in o.data.vertices]) for o in fitted}; kb.value = 0; p.keys[n] = [kb]
    refit()
    for o in fitted: o.shape_key_add(name='Basis')
    for n, r in rec.items():
        for o in fitted:
            if np.abs(r[o] - base_co[o]).max() < 1e-5: continue
            k = o.shape_key_add(name=n); k.slider_max = 4; k.slider_min = -1
            for i, c in enumerate(r[o]): k.data[i].co = c
            k.value = 0; p.keys[n].append(k)
    p.fitted = fitted


def ex(p, frame=None, **w):  # noqa
    """Set face sliders now, or key them at a frame. eye_closure -> both eyes."""
    for k, v in w.items():
        k = k.replace('_', '-')
        for n, ks in p.keys.items():
            if n == k or n.replace('-left', '').replace('-right', '') == k:
                for kb in ks:
                    kb.value = v
                    if frame is not None: kb.keyframe_insert('value', frame=frame)


def newkey(p, name, fn):
    """A slider of our own: fn(xyz array) -> displaced array, on the body and all fitted parts."""
    p.keys[name] = []
    for o in [p.mesh] + p.fitted:
        co = rest(o); new = fn(co.copy()); ks = o.data.shape_keys; k = o.shape_key_add(name=name, from_mix=False); k.slider_max = 3
        b = np.array([x.co[:] for x in ks.key_blocks[0].data]); d = new - co
        k.data.foreach_set('co', (b + d).astype(np.float32).ravel()); k.value = 0; p.keys[name].append(k)


def paint(p, name, vals):
    a = p.mesh.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(vals, np.float32))


def skin(p, kind, tint, sss=.12, rough=.48, dead=0.0):
    """One good skin material for the whole body: full-size photo skin, light passing through, pores, oily shine; dead = grey, veined."""
    m = bpy.data.materials.new(p.name + '_skin'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes['Principled BSDF']
    t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(SK, SKIN[kind]), check_existing=True)
    def mix(a, bb, fac, mode='MULTIPLY'):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; x.clamp_factor = True
        for s, v in ((x.inputs[6], a), (x.inputs[7], bb), (x.inputs[0], fac)):
            if hasattr(v, 'is_output'): L(v, s)
            else: s.default_value = v if not isinstance(v, tuple) or len(v) == 4 else (*v, 1)
        return x.outputs[2]
    def attr(n): a = N('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs['Fac']
    def math_(op, a, c=None, clamp=True):
        x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
        for s, v in zip(x.inputs, (a, c)):
            if v is None: continue
            if hasattr(v, 'is_output'): L(v, s)
            else: s.default_value = v
        return x.outputs[0]
    tc = N('ShaderNodeTexCoord').outputs['Object']
    def noise(sc, det=4, dist=0, ro=.55): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dist; n.inputs['Roughness'].default_value = ro; L(tc, n.inputs['Vector']); return n.outputs['Fac']
    c = mix(t.outputs['Color'], tint, 1.0)
    blot = noise(16, 3); c = mix(c, (.86, .74, .70), math_('MULTIPLY', math_('SUBTRACT', blot, .45), 1.6))
    if dead:
        hs = N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1 - .58 * dead; hs.inputs['Value'].default_value = .92; L(c, hs.inputs['Color']); c = mix(hs.outputs[0], (.80, .90, .96), dead)
        # veins: thin dark branching lines
        v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 34; wn = N('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 22; wn.inputs['Detail'].default_value = 5; L(tc, wn.inputs['Vector'])
        vm = N('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; L(wn.outputs['Color'], vm.inputs[0]); vm.inputs[1].default_value = (.055, .055, .055); L(tc, vm.inputs[2]); L(vm.outputs[0], v.inputs['Vector'])
        r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[0].color = (1, 1, 1, 1); r.color_ramp.elements[1].position = .026; r.color_ramp.elements[1].color = (0, 0, 0, 1); L(v.outputs['Distance'], r.inputs[0])
        gate = math_('MULTIPLY', math_('SUBTRACT', noise(9, 2), .44), 6); veins = math_('MULTIPLY', math_('MULTIPLY', r.outputs[0], gate), .85 * dead)
        c = mix(c, (.20, .15, .24), veins)
    c = mix(c, (.10, .08, .08), attr('scalp')); c = mix(c, (.30, .16, .16) if not dead else (.055, .035, .045), attr('eyedark')); c = mix(c, (.62, .26, .24) if not dead else (.10, .03, .04), attr('lipdark'))
    L(c, b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .32, .16) if not dead else (.6, .5, .6); b.inputs['Subsurface Scale'].default_value = .006
    fine = noise(420, 2); pores = noise(900, 2); L(math_('ADD', math_('MULTIPLY', fine, .22), rough - .11 - (.06 if dead else 0)), b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = .45; b.inputs['Coat Weight'].default_value = .06; b.inputs['Coat Roughness'].default_value = .3
    bw = N('ShaderNodeRGBToBW'); L(t.outputs['Color'], bw.inputs[0])
    b1 = N('ShaderNodeBump'); b1.inputs['Strength'].default_value = .55 if not dead else .9; b1.inputs['Distance'].default_value = .0022; L(bw.outputs[0], b1.inputs['Height'])
    b2 = N('ShaderNodeBump'); b2.inputs['Strength'].default_value = .22; b2.inputs['Distance'].default_value = .0006; L(math_('ADD', fine, math_('MULTIPLY', pores, .6), False), b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal']); last = b2
    if dead: b3 = N('ShaderNodeBump'); b3.inputs['Strength'].default_value = .18; b3.inputs['Distance'].default_value = .0008; L(veins, b3.inputs['Height']); L(b2.outputs[0], b3.inputs['Normal']); last = b3
    L(last.outputs[0], b.inputs['Normal'])
    for i in range(len(p.mesh.data.materials)): p.mesh.data.materials[i] = m
    return m


def eyes(p, kind='brown'):
    """Two round eyeballs with a clear cornea bump. p.eye['L'/'R'] are empties: rotate them to look about."""
    o = next(x for x in p.fitted if 'low-poly' in x.name.lower()); co = rest(o); p.eye = {}; hb = p.rig.data.bones[B + 'Head']
    m = bpy.data.materials.new(p.name + '_eye'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes['Principled BSDF']
    at = N('ShaderNodeAttribute'); at.attribute_name = 'ang'; ang = at.outputs['Fac']; tc = N('ShaderNodeTexCoord').outputs['Object']
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; L(ang, r.inputs[0])        # ang: 0 at the pupil, 1 at the back
    if kind == 'brown':
        st = [(0, (.002, .002, .002)), (.062, (.002, .002, .002)), (.072, (.075, .030, .010)), (.150, (.050, .020, .008)), (.172, (.008, .005, .004)), (.190, (.50, .44, .40)), (.34, (.60, .54, .50)), (.5, (.55, .30, .26)), (1, (.5, .2, .18))]
    else:
        st = [(0, (.66, .66, .62)), (.10, (.66, .66, .62)), (.18, (.64, .63, .58)), (.24, (.60, .56, .50)), (.31, (.52, .40, .34)), (.40, (.40, .16, .12)), (1, (.3, .05, .05))]          # no iris, no ring: plain clouded white, red only in the far corners
    while len(e) < len(st): e.new(.5)
    for q, (x, c) in zip(e, st): q.position = x; q.color = (*c, 1)
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 260; n.inputs['Detail'].default_value = 4; L(tc, n.inputs['Vector'])
    v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 190; wn = N('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 120; L(tc, wn.inputs['Vector']); va = N('ShaderNodeVectorMath'); va.operation = 'MULTIPLY_ADD'; va.inputs[1].default_value = (.008,) * 3; L(wn.outputs['Color'], va.inputs[0]); L(tc, va.inputs[2]); L(va.outputs[0], v.inputs['Vector'])
    vr = N('ShaderNodeValToRGB'); vr.color_ramp.elements[0].color = (1, 1, 1, 1); vr.color_ramp.elements[1].position = .06; vr.color_ramp.elements[1].color = (0, 0, 0, 1); L(v.outputs[0], vr.inputs[0])
    g = N('ShaderNodeMapRange'); g.inputs[1].default_value = .20 if kind == 'brown' else .13; g.inputs[2].default_value = .42; g.inputs[4].default_value = .55 if kind == 'brown' else .8; L(ang, g.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(vr.outputs[0], mu.inputs[0]); L(g.outputs[0], mu.inputs[1])
    x1 = N('ShaderNodeMix'); x1.data_type = 'RGBA'; x1.blend_type = 'MULTIPLY'; x1.inputs[0].default_value = .5; L(r.outputs[0], x1.inputs[6]); L(n.outputs['Color'], x1.inputs[7])
    x2 = N('ShaderNodeMix'); x2.data_type = 'RGBA'; L(mu.outputs[0], x2.inputs[0]); L(r.outputs[0], x2.inputs[6]); x2.inputs[7].default_value = (.45, .03, .02, 1); L(x2.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .30; b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Scale'].default_value = .002; b.inputs['Coat Weight'].default_value = 1 if kind == 'brown' else .55; b.inputs['Coat Roughness'].default_value = .015 if kind == 'brown' else .10; b.inputs['Coat IOR'].default_value = 1.45
    if kind != 'brown': b.inputs['Emission Color'].default_value = (.75, .85, .9, 1); b.inputs['Emission Strength'].default_value = .0; p.eye_mat = b; b.inputs['Roughness'].default_value = .45
    for s, sel in (('L', co[:, 0] > 0), ('R', co[:, 0] < 0)):
        q = co[sel]; c = (q.min(0) + q.max(0)) / 2; R = (q.max(0) - q.min(0))[0] / 2
        me = bpy.data.meshes.new('eye'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=48, radius=R)
        an = []
        for vv in bm.verts:
            d = vv.co.normalized(); a = math.acos(max(-1, min(1, -d.y))) / math.pi; an.append(a); vv.co *= 1 + (.055 if kind == 'brown' else 0) * (1 - sm(.0, .19, a))      # cornea bulge toward -Y
        bm.to_mesh(me); bm.free(); a = me.attributes.new('ang', 'FLOAT', 'POINT'); a.data.foreach_set('value', an)
        for f in me.polygons: f.use_smooth = True
        eo = bpy.data.objects.new(f'{p.name}_eye{s}', me); bpy.context.collection.objects.link(eo); me.materials.append(m)
        eo.parent = p.rig; eo.parent_type = 'BONE'; eo.parent_bone = B + 'Head'
        eo.matrix_parent_inverse = (hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted(); eo.location = Vector(c); p.eye[s] = eo; p.eyeR = R
    o.hide_render = True; o.hide_viewport = True
    p.eyec = {s: p.eye[s].location.copy() for s in 'LR'}


def gaze(p, yaw=0, pitch=0, frame=None):
    """Degrees: yaw + = toward the person's left (+X in rest), pitch + = up."""
    for e in p.eye.values():
        e.rotation_euler = (math.radians(-pitch), 0, math.radians(yaw))
        if frame is not None: e.keyframe_insert('rotation_euler', frame=frame)


# ------------------------------------------------------------------ hair
def hair_mat(name, rgb, rough=.32, grey=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'COLOR'; h.inputs['Color'].default_value = (*rgb, 1); h.inputs['Roughness'].default_value = rough; h.inputs['Random Roughness'].default_value = .2
    if grey:
        i = nt.nodes.new('ShaderNodeHairInfo'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 1 - grey; r.color_ramp.elements[1].position = min(1, 1 - grey + .02); r.color_ramp.elements[0].color = (*rgb, 1); r.color_ramp.elements[1].color = (.42, .40, .38, 1); nt.links.new(i.outputs['Random'], r.inputs[0]); nt.links.new(r.outputs[0], h.inputs['Color'])
    nt.links.new(h.outputs[0], o.inputs[0]); return m


def add_strands(p, name, strands, mat, r0=.00006, r1=.00002, bone='Head'):
    """strands: list of (n,3) arrays in rest-pose coordinates."""
    c = bpy.data.hair_curves.new(p.name + name); c.add_curves([len(s) for s in strands]); pts = np.concatenate(strands).astype(np.float32)
    c.position_data.foreach_set('vector', pts.ravel()); rad = np.concatenate([np.linspace(r0, r1, len(s)) for s in strands]).astype(np.float32)
    a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', rad); c.materials.append(mat)
    o = bpy.data.objects.new(p.name + name, c); bpy.context.collection.objects.link(o)
    if bone: hb = p.rig.data.bones[B + bone]; o.parent = p.rig; o.parent_type = 'BONE'; o.parent_bone = B + bone; o.matrix_parent_inverse = (hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted()
    return o


def headtree(p):
    co = rest(p.mesh); me = p.mesh.data; g = {v.index: v.name for v in p.mesh.vertex_groups}; bi = p.mesh.vertex_groups['body'].index
    ok = np.zeros(len(co), bool); hd = np.zeros(len(co))
    for v in me.vertices:
        for x in v.groups:
            if x.group == bi: ok[v.index] = True
            if g[x.group] == B + 'Head': hd[v.index] = x.weight
    P = [tuple(f.vertices) for f in me.polygons if all(ok[i] for i in f.vertices)]
    p.hd = hd; p.co = co; p.ok = ok
    return BVHTree.FromPolygons([tuple(c) for c in co], P), P


def roots(p, polys, inside, n, seed=1, e0=.25, e1=.010):
    """n random points on head skin where inside(co) is true, with normals."""
    rng = np.random.default_rng(seed); co = p.co; tri = []
    for f in polys:
        if p.hd[list(f)].min() < .5: continue
        if inside(co[list(f)].mean(0)) < -.012: continue
        tri.append((f[0], f[1], f[2])); 
        if len(f) == 4: tri.append((f[0], f[2], f[3]))
    T = np.array(tri); A, Bb, C = co[T[:, 0]], co[T[:, 1]], co[T[:, 2]]; nr = np.cross(Bb - A, C - A); ar = np.linalg.norm(nr, axis=1); nr /= ar[:, None] + 1e-12
    out, on = [], []
    while len(out) < n:
        i = rng.choice(len(T), 4000, p=ar / ar.sum()); u, v = rng.random(4000), rng.random(4000); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; q = A[i] + (Bb[i] - A[i]) * u[:, None] + (C[i] - A[i]) * v[:, None]
        for a, b_ in zip(q, nr[i]):
            k = inside(a)
            if k > 0 and rng.random() < min(1, e0 + k / e1): out.append(a); on.append(b_)
    return np.array(out[:n]), np.array(on[:n]), rng


def hairline(p, pts):
    L = attire.landmarks(p); bz, cy, k = L['brow'], L['cy'], L['k']
    def f(c):
        ph = math.degrees(math.atan2(abs(c[0]), -(c[1] - cy))); y = pts[-1][1]
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if ph <= b: y = u + (v - u) * sm(a, b, ph); break
        return c[2] - bz - y * k
    return f, L


def short_hair(p, n=34000, length=.058, seed=3, grav=Vector((0, 1, 0))):
    """A young man's messy short hair. grav: which way is down for him, in rest-pose directions (lying on his back: +Y)."""
    f, L = hairline(p, [(0, .058), (20, .056), (38, .050), (50, .036), (58, .012), (66, -.006), (76, -.030), (86, -.034), (94, .004), (104, .010), (114, -.010), (128, -.052), (150, -.085), (180, -.092)])
    tree, P = headtree(p); R, Nn, rng = roots(p, P, f, n, seed); k = L['k']; top = np.array([0, L['cy'] + .03, L['top']]); G = np.array(grav[:]); S = []
    cl = R[rng.choice(n, 520)]; cdir = rng.normal(size=(520, 3)) * .38
    from scipy.spatial import cKDTree
    ci = cKDTree(cl).query(R)[1]
    for i in range(n):
        r, nn = R[i], Nn[i]; h = f(r); fr = np.array([0, -1, .15]) if r[2] > L['brow'] + .03 else np.array([0, .3, -1.0])
        ln = length * (.42 + .58 * sm(-.03, .07, r[2] - L['brow'])) * (.75 + .5 * rng.random()) * k
        crown = np.array([0, L['cy'] + .055, L['top'] - .015]); out = r - crown; out -= nn * out.dot(nn); out /= np.linalg.norm(out) + 1e-6      # hair falls away from the crown, close to the head
        d = nn * (.62 if r[2] > L['brow'] + .05 else .30) + out * .85 + cdir[ci[i]] * .8 + rng.normal(size=3) * .08 + G * .18; d /= np.linalg.norm(d); q = r.copy(); s = [q.copy()]
        tgt = cl[ci[i]] - r
        for j in range(7):
            h_, n_, _, dist = tree.find_nearest(Vector(q)); n_ = np.array(n_)
            d = d + out * .10 + G * .10 - n_ * .16 + tgt / (np.linalg.norm(tgt) + .01) * .06; d /= np.linalg.norm(d); q = q + d * ln / 7
            h_, n_, _, dist = tree.find_nearest(Vector(q)); mn = .0022 + .004 * (j / 7) * (i % 7) / 7
            if (Vector(q) - h_).dot(n_) < mn: q = np.array(h_ + n_ * mn)
            s.append(q.copy())
        S.append(np.array(s))
    return add_strands(p, '_hair', S, hair_mat(p.name + '_hairm', (.0045, .0040, .0038), .40), .000072, .000028)


def parted_hair(p, n=30000, seed=5, grey=.10, loose=0, face=0, wet=False):
    """Centre-parted long hair drawn back to the nape, with flyaways; loose = strands that have come out; face = strands across the face."""
    f, L = hairline(p, [(0, .058), (22, .055), (42, .040), (56, .022), (67, .000), (75, -.016), (84, -.012), (92, .006), (104, .008), (114, -.008), (126, -.045), (145, -.078), (180, -.088)])
    f1 = f; wob = lambda c: (lambda a: .0032 * math.sin(a * 9.1 + 1) + .0022 * math.sin(a * 23.7) + .0014 * math.sin(a * 51))(math.atan2(c[0], -(c[1] - L['cy']))); f = lambda c: f1(c) + wob(c) * L['k']
    tree, P = headtree(p); R, Nn, rng = roots(p, P, f, n, seed, .05, .020); k = L['k']; nape = np.array([0, L['back'] - .012, L['brow'] - .035 * k]); S = []
    for i in range(n):
        r = R[i]; side = 1 if r[0] >= 0 else -1; q = r.copy(); s = [q.copy()]; lift = .0010 + .0125 * rng.random() ** .8 * sm(0, .05, f(r)) * sm(.002, .03, abs(r[0]) + .02 * (r[1] > L['cy'])) + .0012 * rng.random(); fly = rng.random() < .07
        tot = np.linalg.norm(nape - r) * 1.12 + .01; st = 13; d = None
        for j in range(st):
            t = (j + 1) / st; aim = nape + np.array([side * .012 * (1 - t), 0, 0]) - q; aim /= np.linalg.norm(aim) + 1e-9
            sweep = np.array([side * .75, .15, -.28]) * max(0, 1 - t * 1.9) * (1 if r[1] < L['cy'] + .02 else .2)
            v = aim + sweep; h_, n_, _, _ = tree.find_nearest(Vector(q)); n_ = np.array(n_); v -= n_ * v.dot(n_); v /= np.linalg.norm(v) + 1e-9; d = v if d is None else d * .45 + v * .55; d /= np.linalg.norm(d)
            q = q + d * tot / st; h_, n_, _, _ = tree.find_nearest(Vector(q)); lf = lift * min(1, t * 5) + (.012 * rng.random() * t if fly else 0); q = np.array(h_ + n_ * lf) + rng.normal(size=3) * (.0004 if not fly else .0012); s.append(q.copy())
        S.append(np.array(s))
    m = hair_mat(p.name + '_hairm', (.0085, .0072, .0068), .22 if wet else .34, grey); p.hairm = m
    E = [i for i in range(n) if -.002 < f(R[i]) < .012 and R[i][1] < L['cy'] + .03]           # baby hair along the edge
    for i in E[:1500]:
        r = R[i]; nn = Nn[i]; d = nape - r; d -= nn * d.dot(nn); d /= np.linalg.norm(d); d = d * .6 + rng.normal(size=3) * .45 + nn * .12; ln = (.006 + .016 * rng.random()) * k; q = r - (nape - r) * .01; s = [q.copy()]
        for j in range(5):
            d = d + rng.normal(size=3) * .12; d /= np.linalg.norm(d); q = q + d * ln / 5; h_, n_, _, _ = tree.find_nearest(Vector(q)); q = np.array(h_ + n_ * (.0006 + .0012 * j / 5 * rng.random())); s.append(q.copy())
        S.append(np.array(s))
    for i in range(face):                       # a few damp locks fallen over the forehead and cheeks
        g = i % 7; rg = np.random.default_rng(100 + g); sd = 1 if g % 2 else -1; ph = math.radians(rg.uniform(8, 48)); r0_ = np.array([sd * math.sin(ph), -math.cos(ph)]); z_ = next(z for z in np.arange(.02, .09, .001) if f1(np.array([r0_[0] * .07, L['cy'] + r0_[1] * .09, L['brow'] + z])) > .006); q = np.array(tree.find_nearest(Vector(np.array([r0_[0] * .07, L['cy'] + r0_[1] * .09, L['brow'] + z_]) + rng.normal(size=3) * np.array([.0032, .001, .0016])))[0]); s = [q.copy()]; tot = rg.uniform(.07, .15) * (.75 + .3 * rng.random()); drift_ = sd * rg.uniform(-.15, .45); w0 = rg.uniform(0, 6)
        for j in range(16):
            u = j / 16; v = np.array([drift_ + .28 * math.sin(w0 + u * 7), 0, -1.0]) + rng.normal(size=3) * .05; h_, n_, _, _ = tree.find_nearest(Vector(q)); n_ = np.array(n_); v -= n_ * v.dot(n_); v /= np.linalg.norm(v); q = q + v * tot / 16; h_, n_, _, _ = tree.find_nearest(Vector(q)); q = np.array(h_ + n_ * (.0009 + .0014 * (i % 5) / 5)); s.append(q.copy())
        S.append(np.array(s))
    return add_strands(p, '_hair', S, m, .000066, .00003)


def fallen_hair(p, tag, grav, n=2600, length=.34, seed=11, side=None):
    """Hair that has come loose and hangs. grav: which way is down, in rest-pose directions. Hidden until a shot wants it."""
    f, L = hairline(p, [(0, .056), (22, .053), (42, .038), (56, .022), (75, -.010), (92, .006), (114, .000), (180, -.02)]); tree, P = headtree(p); R, Nn, rng = roots(p, P, lambda c: f(c) if (c[1] < L['cy'] + .05 and f(c) < .05 and (not side or side[0] < math.degrees(math.atan2(abs(c[0]), -(c[1] - L['cy']))) < side[1])) else -1, n, seed); G = np.array(grav, float); G /= np.linalg.norm(G); S = []; nl = 46; cl = R[rng.choice(n, nl)]
    from scipy.spatial import cKDTree
    ci = cKDTree(cl).query(R)[1]; lk = [(rng.uniform(.55, 1.15), rng.normal(size=3) * .10, rng.uniform(0, 6)) for _ in range(nl)]
    for i in range(n):
        a, dr, w0 = lk[ci[i]]; q = R[i].copy(); s = [q.copy()]; ln = length * a * (.8 + .3 * rng.random()); d = Nn[i] * .8 + G * .3; st = 16; off = rng.normal(size=3) * .05
        for j in range(st):
            u = (j + 1) / st; tg = cl[ci[i]] + G * ln * u - q; d = d * .55 + (G + dr + off * .5 + tg * 2.0 * u + np.cross(G, dr) * 2.2 * math.sin(w0 + u * 6)) * .45; d /= np.linalg.norm(d); q = q + d * ln / st; h_, n_, _, dist = tree.find_nearest(Vector(q))
            if (Vector(q) - h_).dot(n_) < .003: q = np.array(h_ + n_ * .003)
            s.append(q.copy())
        S.append(np.array(s))
    for sd, q in (('L', [a for a in S if a[0][0] >= 0]), ('R', [a for a in S if a[0][0] < 0])): o = add_strands(p, f'_fall_{tag}_{sd}', q, p.hairm, .000070, .00003); o.hide_render = True


def stubble(p, n=9000, seed=9):
    """One day's beard: short hairs on the upper lip, chin and jaw."""
    L = attire.landmarks(p); tree, P = headtree(p); bz, cy, k = L['brow'], L['cy'], L['k']; li = sorted({v for f in p.mesh.data.polygons if f.material_index == 2 for v in f.vertices}) if len(p.mesh.data.materials) > 2 else []; lc = p.co[li].mean(0) if li else np.array([0, L['front'], bz - .070 * k]); lp = p.co[li] if li else lc[None]
    from scipy.spatial import cKDTree
    lt = cKDTree(lp)
    def inside(c):
        x, y, z = abs(c[0]), c[1], c[2]; top = lc[2] + (.016 * k if x < .024 else .016 * k - .030 * sm(.024, .040, x) + .060 * sm(.045, .066, x)); low = lc[2] - .062 * k
        return min(top - z, z - low, cy + .012 - y, (lt.query(c)[0] - .004)) if y < cy + .02 else -1
    R, Nn, rng = roots(p, P, inside, n, seed, .08, .016); S = []
    for r, nn in zip(R, Nn): d = nn * .55 + np.array([0, .12, -.8]) + rng.normal(size=3) * .25; d /= np.linalg.norm(d); l = .0012 + .0016 * rng.random(); S.append(np.array([r - nn * .0002, r + d * l * .5, r + d * l]))
    return add_strands(p, '_stub', S, hair_mat(p.name + '_stubm', (.008, .007, .007), .4), .000045, .00003)


def folds(m, scale=5.0, depth=.035, weave=1100, strength=.9):
    """Real cotton: soft pulled creases and a fine weave."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new
    for l in list(b.inputs['Normal'].links): nt.links.remove(l)
    tc = N('ShaderNodeTexCoord').outputs['Object']; wn = N('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = scale * .6; L(tc, wn.inputs['Vector']); va = N('ShaderNodeVectorMath'); va.operation = 'MULTIPLY_ADD'; va.inputs[1].default_value = (.22, .22, .22); L(wn.outputs['Color'], va.inputs[0]); L(tc, va.inputs[2]); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (.3, .5, .6); mp.inputs['Scale'].default_value = (1, .35, 1.5); L(va.outputs[0], mp.inputs[0])
    n = N('ShaderNodeTexNoise'); n.noise_type = 'RIDGED_MULTIFRACTAL'; n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3; n.inputs['Roughness'].default_value = .35; L(mp.outputs[0], n.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs[1].default_value = .1; mr.inputs[2].default_value = 1.6; L(n.outputs['Fac'], mr.inputs[0])
    b1 = N('ShaderNodeBump'); b1.inputs['Strength'].default_value = strength; b1.inputs['Distance'].default_value = depth; L(mr.outputs[0], b1.inputs['Height']); w = N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = weave; w.inputs['Detail'].default_value = 1; L(tc, w.inputs['Vector']); b2 = N('ShaderNodeBump'); b2.inputs['Strength'].default_value = .30; b2.inputs['Distance'].default_value = .0008; L(w.outputs['Fac'], b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal']); L(b2.outputs[0], b.inputs['Normal'])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .5; mx.inputs[6].default_value = b.inputs['Base Color'].default_value[:]; r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[0].color = (.45, .45, .47, 1); r.color_ramp.elements[1].position = .65; L(w.outputs['Fac'], r.inputs[0]); L(r.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])


def geo_paint(p):
    """Dark shading masks around the eyes and lips."""
    co = p.co if hasattr(p, 'co') else rest(p.mesh); e = np.stack([np.array(c) for c in p.eyec.values()]); R = p.eyeR
    d = np.min(np.linalg.norm((co[:, None] - e[None]) * np.array([1, .8, 1.15]), axis=2), axis=1); p.ed = d
    return np.clip(1 - (d - R * 1.0) / (R * 1.5), 0, 1)


MV = ('eye_closure', 'eye_opened_up', 'eyebrows_inner_up', 'eyebrows_up', 'eyebrows_down', 'mouth_open', 'mouth_corner_puller', 'mouth_retraction', 'mouth_compression', 'mouth_depression', 'cheek_volume_decr', 'cheek_inner_decr', 'nose_dilatation', 'neck_platysma')
LOOKS['tara'] = dict(LOOKS['woman_young'], cup=.15, age=.48, weight=.42, race={'asian': .22, 'caucasian': .58, 'african': .20})
LOOKS['golu'] = dict(LOOKS['boy'], age=.175, weight=.55, height=.5, race={'asian': .25, 'caucasian': .53, 'african': .22})


def make_tara():
    p = person('tara', look='tara', outfit='kurta_pyjama', outfit_color=(.03, .12, .13), hair=None, tone=(1, 1, 1))
    sliders(p, dict(head_oval=.3, eye_scale_incr=.55, chin_width_decr=.3, mouth_lowerlip_volume_incr=.35, mouth_upperlip_volume_incr=.25, nose_scale_horiz_decr=.2), MV)
    p.co = rest(p.mesh); eyes(p); br = {k: p.eye[k] for k in 'LR'}; eyes(p, 'blind'); p.white = p.eye; p.eye = br; m = geo_paint(p); paint(p, 'eyedark', m ** 1.8 * .55); paint(p, 'lipdark', np.zeros(len(m)))
    for k, e in p.white.items(): e.name = 'tara_white' + k; e.hide_render = True
    skin(p, 'tara', (.76, .57, .45), sss=.10, rough=.52); p.hair_name = '~none~'; attire.hairdo(p, plait=False, bun=False, sindoor=False); parted_hair(p, 40000, grey=0, face=60)
    from fam import two_piece; two_piece(p, (.022, .105, .115), (.50, .46, .38)); T = bpy.data.materials['tara_top']; folds(T, 6, .022); folds(bpy.data.materials['tara_bottom'], 6, .022) if 'tara_bottom' in bpy.data.materials else None
    for o in p.rig.children_recursive:
        if o.type == 'MESH' and 'shift' in o.name: o.data.materials.clear(); o.data.materials.append(T)
    print('mats', [m.name for m in bpy.data.materials if m.name.startswith('tara')])
    fallen_hair(p, 'stand', (0, .06, -1), n=9000, length=.42, side=(28, 150)); fallen_hair(p, 'bed', (0, 1, -.35), n=7000, length=.36, side=(40, 170)); return p


def make_golu():
    p = person('golu', look='golu', clothes=['male_casualsuit02'], hair=None, tone=(1, 1, 1)); from fam import two_piece; two_piece(p, (.42, .13, .03), (.05, .07, .12)); folds(bpy.data.materials['golu_top'])
    sliders(p, dict(eye_scale_incr=.35, head_round=.4), MV); p.co = rest(p.mesh); eyes(p); m = geo_paint(p); paint(p, 'eyedark', m ** 2 * .35); paint(p, 'lipdark', np.zeros(len(m)))
    hf, HL = hairline(p, [(0, .066), (50, .046), (66, .012), (80, -.010), (110, .010), (128, -.040), (180, -.080)]); paint(p, 'scalp', [sm(0, .02, hf(c)) * p.hd[i] * .95 if hasattr(p, 'hd') else 0 for i, c in enumerate(p.co)])
    skin(p, 'golu', (.80, .60, .48), sss=.12, rough=.55); short_hair(p, 30000, .046); return p
