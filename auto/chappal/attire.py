"""Indian dress and hair for the women of the family, cut from each body's own surface so it always fits:
a draped saree with clean edges and a gold border, long hair with a centre parting, bun and plait, and jewellery."""
import math, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from people import B

sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - a) / (b - a))))


def mat(name, rgb, rough=.6, metal=0.0, streak=None, bump=0.0, spec=.4):
    """Plain material; streak=(across, along, dark) draws fine lines along the mesh's UV."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if streak:
        uv = nt.nodes.new('ShaderNodeUVMap'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (streak[0], streak[1], 1)
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 4
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = (*[c * streak[2] for c in rgb], 1); r.color_ramp.elements[1].color = (*rgb, 1)
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .003
        L = nt.links.new; L(uv.outputs[0], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(n.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); L(n.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    return m


def body_bm(p, keep):
    """The body's surface in the rig's rest pose, sliders applied, helpers dropped, only faces whose corners pass keep(co, weights)."""
    ob = p.mesh.copy(); ob.data = p.mesh.data.copy()
    if ob.data.shape_keys:
        bpy.context.collection.objects.link(ob); ob.shape_key_add(name='mix', from_mix=True); co = [k.co.copy() for k in ob.data.shape_keys.key_blocks['mix'].data]; ob.shape_key_clear()
        for v, c in zip(ob.data.vertices, co): v.co = c
        bpy.context.collection.objects.unlink(ob)
    names = {g.index: g.name for g in ob.vertex_groups}; bi = next(i for i, n in names.items() if n == 'body')
    W = [{names[g.group]: g.weight for g in v.groups} for v in ob.data.vertices]
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    dead = [v for v in bm.verts if 'body' not in W[v.index] or not keep(v.co, W[v.index])]
    bmesh.ops.delete(bm, geom=dead, context='VERTS'); return bm, ob


def finish(p, bm, tmpl, name, mats, armature=True, solid=.003):
    """Turn a bmesh cut from the body into an object that moves with the rig."""
    ob = tmpl; bm.to_mesh(ob.data); bm.free(); ob.name = p.name + '_' + name; bpy.context.collection.objects.link(ob)
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    idx = [pl.material_index for pl in ob.data.polygons]; ob.data.materials.clear()
    for m in mats: ob.data.materials.append(m)
    for pl, i in zip(ob.data.polygons, idx): pl.use_smooth = True; pl.material_index = i
    ob.parent = p.rig; rigged(p, ob)
    if solid: s = ob.modifiers.new('th', 'SOLIDIFY'); s.thickness = solid; s.offset = 1
    return ob


def rigged(p, o):
    a = o.modifiers.new('arm', 'ARMATURE'); a.object = p.rig; a.use_deform_preserve_volume = False; return o


def new(p, name, vs, fs, mats, w, uvs=None, mi=None, smooth=True):
    """A mesh made in rest-pose coordinates. w: bone name, or function(vertex) -> {bone: weight}."""
    me = bpy.data.meshes.new(p.name + '_' + name); me.from_pydata([tuple(v) for v in vs], [], fs); o = bpy.data.objects.new(p.name + '_' + name, me); bpy.context.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    for i, pl in enumerate(me.polygons): pl.use_smooth = smooth; pl.material_index = mi[i] if mi else 0
    if uvs:
        ul = me.uv_layers.new(name='UVMap')
        for l in me.loops: ul.data[l.index].uv = uvs[l.vertex_index]
    g = {}
    for i, v in enumerate(vs):
        for b, x in ({w: 1.0} if isinstance(w, str) else w(Vector(v))).items():
            if x > 0: g.setdefault(b, o.vertex_groups.get(B + b) or o.vertex_groups.new(name=B + b)); g[b].add([i], x, 'REPLACE')
    o.parent = p.rig; o['acc'] = 1; return rigged(p, o)


def isocut(bm, f, level):
    """Split the mesh exactly along f = level, so edges come out clean."""
    lay = bm.verts.layers.float.get('f') or bm.verts.layers.float.new('f')
    for v in bm.verts: v[lay] = f(v.co) - level
    for v in bm.verts:
        if abs(v[lay]) < 1e-6: v[lay] = 1e-6
    for e in list(bm.edges):
        a, b = e.verts
        if a[lay] * b[lay] < 0:
            t = a[lay] / (a[lay] - b[lay]); _, v = bmesh.utils.edge_split(e, a, t); v[lay] = 0.0
    for fc in list(bm.faces):
        z = [v for v in fc.verts if v[lay] == 0.0]
        if len(z) == 2 and not any(set(e.verts) == set(z) for e in fc.edges): bmesh.utils.face_split(fc, z[0], z[1])
    bm.normal_update()


def densify(bm, times):
    for _ in range(times): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.4)
    bm.normal_update()


def relax(bm, k, fac=.5, pin=lambda v: v.is_boundary):
    for _ in range(k): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not pin(v)], factor=fac, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()


def lined(e):
    return e.is_boundary or (len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index)


def tidy_edge(bm, k=12):
    """Smooth the open edges along themselves, so a cut edge runs as one clean line."""
    nb = {}
    for e in bm.edges:
        if lined(e): a, b = e.verts; nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    fix = {v for v, n in nb.items() if len(n) != 2}
    for _ in range(k):
        new_ = {v: v.co * .5 + (n[0].co + n[1].co) * .25 for v, n in nb.items() if v not in fix}
        for v, c in new_.items(): v.co = c
    bm.normal_update()


def landmarks(p):
    if hasattr(p, 'lm'): return p.lm
    hb = {b.name.replace(B, ''): b.head_local.copy() for b in p.rig.data.bones}; tl = {b.name.replace(B, ''): b.tail_local.copy() for b in p.rig.data.bones}
    bm, ob = body_bm(p, lambda c, w: w.get(B + 'Head', 0) > .5); vs = [v.co.copy() for v in bm.verts]; tree = BVHTree.FromBMesh(bm); bm.free(); bpy.data.objects.remove(ob)
    brow = [o for o in p.rig.children_recursive if o.type == 'MESH' and 'eyebrow' in o.name.lower()]
    bv = [v.co for o in brow for v in o.data.vertices]
    if brow and brow[0].data.shape_keys: bv = [k.co for k in brow[0].data.shape_keys.key_blocks[0].data]
    bz = sum(v.z for v in bv) / len(bv); ys = [v.y for v in vs if v.z > bz]; top = max(v.z for v in vs)
    p.lm = dict(hb=hb, tl=tl, head=vs, tree=tree, brow=bz, cy=(min(ys) + max(ys)) / 2, front=min(ys), back=max(ys), top=top, wide=max(abs(v.x) for v in vs if v.z > bz + .02), k=(top - bz) / .115)
    return p.lm


def hairdo(p, rgb=(.012, .009, .008), plait=True, bun=True, sindoor=True):
    """Centre-parted hair drawn back over the ears."""
    L = landmarks(p); bz, cy, k = L['brow'], L['cy'], L['k']
    for o in list(p.rig.children_recursive):
        if o.type == 'MESH' and p.hair_name in o.name.lower(): bpy.data.objects.remove(o)
    pts = [(0, .058), (22, .055), (42, .040), (56, .022), (67, .000), (75, -.016), (84, -.012), (92, .006), (104, .008), (114, -.008), (126, -.045), (145, -.078), (180, -.088)]
    def line(ph):
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if ph <= b: return (u + (v - u) * sm(a, b, ph)) * k
        return pts[-1][1] * k
    f = lambda c: c.z - bz - line(math.degrees(math.atan2(abs(c.x), -(c.y - cy))))
    bm, ob = body_bm(p, lambda c, w: w.get(B + 'Head', 0) + w.get(B + 'Neck', 0) > .5 and f(c) > -.03 * k)
    f0 = f; f = lambda c: f0(c) - (.013 + .003 * math.sin(c.x * 310 + c.z * 90)) * k       # only a thin dark under-layer, well inside the hairline: the real strands make the edge
    densify(bm, 2); isocut(bm, f, 0.0); lay = bm.verts.layers.float['f']
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if f(v.co) < -1e-5], context='VERTS')
    isocut(bm, lambda c: c.x, .0016); isocut(bm, lambda c: c.x, -.0016)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if abs(q.calc_center_median().x) < .0016 and q.calc_center_median().y < cy + .02], context='FACES')      # the parting is bare skin
    tidy_edge(bm); relax(bm, 14, .5)
    nr = {v: v.normal.copy() for v in bm.verts}
    N = Vector((0, L['back'] - .012, bz - .012 * k)); C = Vector((0, cy, bz + .015 * k)); ax = (N - C).normalized(); up = (Vector((0, 0, 1)) - ax * ax.z).normalized()
    uvl = bm.loops.layers.uv.verify()
    def uv(c):
        d = c - C; al = d.dot(ax); r = d - ax * al; return (math.atan2(r.x, r.dot(up)) / math.pi + .5, al * 4)
    for v in bm.verts:
        h = f(v.co); part = sm(.002, .020, abs(v.co.x)) if v.co.y < L['back'] - .04 else 1
        d = (.0006 + .0040 * sm(.01, .05, h)) * k * (.15 + .85 * part)
        u = uv(v.co)[0]; d += .0006 * k * math.sin(u * 95) * sm(.004, .02, h) * part
        v.co += nr[v] * d
    front = lambda c: c.y < cy + .02
    for fc in bm.faces:
        c = fc.calc_center_median(); fc.material_index = (1 if (c.y < cy - .035 and sindoor) else 2) if False else 0
        for l in fc.loops: l[uvl].uv = uv(l.vert.co)
    bm.normal_update(); key = p.name; hm = mat(key + '_hair', rgb, .42, 0, (150, 3, .35), .55, .5); scalp = mat(key + '_scalp', (.16, .075, .045), .8); sd = mat('sindoor', (.62, .012, .01), .8)
    o = finish(p, bm, ob, 'hairnew', [hm, sd, scalp], solid=0); o['acc'] = 1
    if bun:
        R = .046 * k; c0 = N + ax * R * .55; vs, fs, us = [], [], []; nu, nv = 48, 24; e1 = Vector((1, 0, 0)); e2 = ax.cross(e1).normalized()
        for j in range(nv + 1):
            th = math.pi * j / nv
            for i in range(nu):
                a = 2 * math.pi * i / nu; coil = a + th * 2.2; rr = R * (1 + .05 * math.sin(3 * coil * 1.0 + th * 6)); vs.append(c0 + (e1 * math.cos(a) + e2 * math.sin(a)) * rr * math.sin(th) * 1.08 + ax * rr * math.cos(th) * .72); us.append((th * .6 + i / nu * .5, i / nu))
        fs = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]; new(p, 'bun', vs, fs, [hm], 'Head', us)
    if plait: braid(p, hm, N, k)
    return o


def torso_tree(p):
    bm, ob = body_bm(p, lambda c, w: sum(w.get(B + x, 0) for x in ('Spine', 'Spine1', 'Spine2', 'Neck', 'Hips', 'LeftShoulder', 'RightShoulder')) > .4); t = BVHTree.FromBMesh(bm); bm.free(); bpy.data.objects.remove(ob); return t


def braid(p, m, N, k, side=-1):
    """A thick three-strand plait from the nape, over the shoulder and down the front."""
    hb = landmarks(p)['hb']; T = torso_tree(p); nz = hb['Neck'].z; sx = abs(hb['LeftArm'].x)
    raw = [N + Vector((side * .015, .005, -.03)), Vector((side * .050, hb['Neck'].y + .055, nz + .035)), Vector((side * .078, hb['Neck'].y + .005, nz + .025)), Vector((side * .086, hb['Neck'].y - .07, nz - .035)), Vector((side * .080, -.2, nz - .11)), Vector((side * .078, -.2, nz - .19)), Vector((side * .082, -.2, nz - .27)), Vector((side * .088, -.2, nz - .345))]
    P = [raw[0]]
    for q in raw[1:]:
        if q.y == -.2: h = T.ray_cast(Vector((q.x, -.6, q.z)), Vector((0, 1, 0))); q = Vector((q.x, (h[0].y if h[0] else -.12) - .026, q.z))
        else:
            c, n, _, d = T.find_nearest(q); q = c + n * .027
        P.append(q)
    def at(t):
        t = max(0, min(len(P) - 1.001, t)); i = int(t); u = t - i; g = lambda j: P[max(0, min(len(P) - 1, j))]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        return .5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    S = [at(i / 300 * (len(P) - 1)) for i in range(301)]; cum = [0]
    for a, b in zip(S, S[1:]): cum.append(cum[-1] + (b - a).length)
    def arc(s):
        import bisect
        i = max(1, min(300, bisect.bisect_left(cum, s))); u = (s - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1]); return S[i - 1].lerp(S[i], u)
    Ln = cum[-1]; vs, fs, us, mi = [], [], [], []; M = 10; per = .062 * k; steps = int(Ln / .004)
    for st in range(3):
        base = len(vs)
        for i in range(steps + 1):
            s = i * Ln / steps; c = arc(s); tn = (arc(s + .004) - arc(s - .004)).normalized(); cc, nn, _, _ = T.find_nearest(c); nn = (nn - tn * nn.dot(tn)).normalized(); bi = tn.cross(nn)
            w = (1 - .45 * s / Ln) * k; ph = 2 * math.pi * (s / per + st / 3); x = .0135 * w * math.sin(ph); y = .0075 * w * math.sin(2 * ph); r = .0112 * w; cen = c + bi * x + nn * y
            for j in range(M): a = 2 * math.pi * j / M; vs.append(cen + bi * r * math.cos(a) * 1.05 + nn * r * math.sin(a)); us.append((j / M * .35 + st, s * 3))
        for i in range(steps):
            for j in range(M): fs.append((base + i * M + j, base + i * M + (j + 1) % M, base + (i + 1) * M + (j + 1) % M, base + (i + 1) * M + j)); mi.append(0)
    e = arc(Ln); tn = (arc(Ln) - arc(Ln - .01)).normalized()
    def ball(c, rx, rz, mm, n=10, tip=0):
        b0 = len(vs)
        for j in range(n + 1):
            th = math.pi * j / n; q = c + tn * (-rz * math.cos(th)); r = rx * math.sin(th) * (1 - tip * j / n)
            for i in range(12): a = math.pi * i / 6; vs.append(q + Vector((r * math.cos(a), r * math.sin(a), 0))); us.append((i / 12, j * .1))
        for j in range(n):
            for i in range(12): fs.append((b0 + j * 12 + i, b0 + j * 12 + (i + 1) % 12, b0 + (j + 1) * 12 + (i + 1) % 12, b0 + (j + 1) * 12 + i)); mi.append(mm)
    ball(e, .0135 * k, .008, 1); ball(e + tn * .035, .013 * k, .036, 0, tip=.6)
    z0 = nz - .06; z1 = nz + .05
    def w(v):
        a = sm(z0, z1, v.z) if v.y > hb['Neck'].y - .03 else 0; h = sm(nz + .02, nz + .08, v.z); s2 = sm(hb['Spine2'].z - .12, hb['Spine2'].z + .02, v.z); r = 1 - a
        return {'Head': a * h, 'Neck': a * (1 - h), 'Spine2': r * s2, 'Spine1': r * (1 - s2)}
    new(p, 'plait', vs, fs, [m, mat('ribbon', (.70, .03, .05), .6)], w, us, mi)


def tube_ring(vs, fs, c, a, b, R, r, n=28, m=8):
    k0 = len(vs)
    for i in range(n):
        t = 2 * math.pi * i / n; d = a * math.cos(t) + b * math.sin(t); nn = a.cross(b)
        for j in range(m): u = 2 * math.pi * j / m; vs.append(c + d * (R + r * math.cos(u)) + nn * r * math.sin(u))
    for i in range(n):
        for j in range(m): fs.append((k0 + i * m + j, k0 + ((i + 1) % n) * m + j, k0 + ((i + 1) % n) * m + (j + 1) % m, k0 + i * m + (j + 1) % m))


def sphere(vs, fs, c, r, n=10, sx=1, sz=1):
    k0 = len(vs)
    for j in range(n + 1):
        th = math.pi * j / n
        for i in range(n): a = 2 * math.pi * i / n; vs.append(c + Vector((r * sx * math.sin(th) * math.cos(a), r * math.sin(th) * math.sin(a), r * sz * math.cos(th))))
    for j in range(n):
        for i in range(n): fs.append((k0 + j * n + i, k0 + j * n + (i + 1) % n, k0 + (j + 1) * n + (i + 1) % n, k0 + (j + 1) * n + i))


def jewels(p, bindi=True, bangles=((.62, .02, .04), (.85, .55, .12)), chain=True):
    L = landmarks(p); hb, tl, k = L['hb'], L['tl'], L['k']; gold = mat('gold', (.86, .52, .13), .25, 1.0)
    if bindi:
        h, n, _, _ = L['tree'].ray_cast(Vector((0, -1, L['brow'] + .010 * k)), Vector((0, 1, 0))); vs = [h + n * .0022]; r = .0062 * k; e2 = Vector((0, 0, 1)); fs = []
        for i in range(24): a = 2 * math.pi * i / 24; q = Vector((r * math.cos(a), 0, r * math.sin(a))); hh = L['tree'].find_nearest(h + q); vs.append(hh[0] + hh[1] * .0010)
        fs = [(0, 1 + i, 1 + (i + 1) % 24) for i in range(24)]; new(p, 'bindi', vs, fs, [mat('bindi', (.60, .008, .02), .5)], 'Head')
    vs, fs = [], []
    for s in (1, -1):
        c = [v for v in L['head'] if v.x * s > 0 and L['brow'] - .078 * k < v.z < L['brow'] - .046 * k and v.y > L['cy'] - .04]
        if c: q = max(c, key=lambda v: abs(v.x)); sphere(vs, fs, q + Vector((s * .002, -.004, -.002)), .0065 * k); sphere(vs, fs, q + Vector((s * .002, -.004, -.014 * k)), .0085 * k, 12, 1, .8)
    new(p, 'ears', vs, fs, [gold], 'Head')
    for s in ('Left', 'Right'):
        a, b = hb[s + 'ForeArm'], hb[s + 'Hand']; d = (b - a).normalized(); e1 = d.orthogonal().normalized(); e2 = d.cross(e1); vs, fs, mi = [], [], []
        bm, ob = body_bm(p, lambda c, w: w.get(B + s + 'ForeArm', 0) + w.get(B + s + 'Hand', 0) > .5); wr = [v.co.copy() for v in bm.verts]; bm.free(); bpy.data.objects.remove(ob); Ln = (b - a).length
        for i in range(6):
            c = a + d * (Ln - .022 - i * .0062); near = [v for v in wr if abs((v - c).dot(d)) < .012]; cen = sum(near, Vector()) / len(near) if near else c; cen = cen - d * (cen - c).dot(d); R = max(((v - cen) - d * (v - cen).dot(d)).length for v in near) if near else .028
            f0 = len(fs); tube_ring(vs, fs, cen, e1, e2, R + .003, .0024); mi += [1 if i in (0, 3, 5) else 0] * (len(fs) - f0)
        new(p, 'bangles' + s[0], vs, fs, [mat(p.name + '_bangle', bangles[0], .15, 0, spec=.8), gold], s + 'ForeArm', mi=mi)
    if chain:
        T = torso_tree(p); vs, fs, mi = [], [], []; nz = hb['Neck'].z; n = 54
        for i in range(n + 1):
            u = i / n * 2 - 1; x = u * .066; z = nz - .010 - .125 * (1 - abs(u) ** 1.25); h = T.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))
            if h[0]: f0 = len(fs); sphere(vs, fs, h[0] + h[1] * .004, .0034 if i != n // 2 else .009, 8); mi += [1 if i % 4 == 0 or i == n // 2 else 0] * (len(fs) - f0)
        new(p, 'chain', vs, fs, [mat('blackbead', (.012, .012, .012), .25), gold], 'Spine2', mi=mi)


def drape(p, rgb, border):
    """The pallu: a pleated band from the right hip over the left shoulder and down the back, with straight edges and a gold border."""
    L = landmarks(p); hb = L['hb']; sh, hip, mid = hb['LeftArm'], hb['Hips'], hb['Spine2']; side = 1 if sh.x > 0 else -1; ax = abs(sh.x)
    a = Vector((-side * ax * 1.05, hip.z + .02)); b = Vector((side * ax * .60, sh.z + .07)); d = (b - a).normalized(); nr = Vector((-d.y, d.x)) * side
    def t(c):
        q = Vector((c.x, c.z)) - a; f = q.dot(nr); g = ax * .60 - c.x * side; w = sm(mid.y - .02, mid.y + .05, c.y); return f * (1 - w) + g * w
    bad = [B + n for n in ('RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'Head', 'LeftUpLeg', 'RightUpLeg')]; lo, hi = -.088, .066
    def keep(c, w): return sum(w.get(n, 0) for n in bad) < .5 and hip.z - .10 < c.z < sh.z + .13 and lo - .05 < t(c) < hi + .05 
    bm, ob = body_bm(p, keep); densify(bm, 2); relax(bm, 60, .5)
    zc = lambda c: c.z - (hip.z + .068 - .128 * sm(mid.y - .01, mid.y + .05, c.y))
    for f, l in ((t, lo), (t, lo + .013), (t, hi - .013), (t, hi), (zc, 0), (zc, .013)): isocut(bm, f, l)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if t(v.co) < lo - 1e-4 or t(v.co) > hi + 1e-4 or zc(v.co) < -1e-4], context='VERTS')
    back = lambda c: c.y > mid.y + .02
    for f in bm.faces: c = f.calc_center_median(); u = t(c); f.material_index = 1 if u < lo + .013 or u > hi - .013 or (zc(c) < .013 and back(c)) else 0
    isl, seen = [], set()                                   # keep the big piece only
    for v in bm.verts:
        if v in seen: continue
        st, g = [v], []; seen.add(v)
        while st:
            x = st.pop(); g.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o not in seen: seen.add(o); st.append(o)
        isl.append(g)
    isl.sort(key=len); bmesh.ops.delete(bm, geom=[v for g in isl[:-1] for v in g], context='VERTS'); bm.normal_update()
    nrm = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts:
        u = (t(v.co) - lo) / (hi - lo); tk = 1 if back(v.co) else sm(0, .07, zc(v.co)); v.co += nrm[v] * (.003 + .018 * tk + .0042 * tk * sm(0, .12, min(u, 1 - u)) * math.sin(u * 2 * math.pi * 4.5 + 1.2 * math.sin(v.co.z * 11)))
    tidy_edge(bm, 20); relax(bm, 5, .5, lambda v: any(lined(e) for e in v.link_edges)); return finish(p, bm, ob, 'pallu', [rgb, border], solid=.004)


def skirt(p, rgb, border, width=1.0):
    """The wrapped lower part: a soft tube round both legs, front pleats, gold hem."""
    L = landmarks(p); hb = L['hb']; hip, kn, an = hb['Hips'], hb['LeftLeg'], hb['LeftFoot']; up = hb['LeftUpLeg']; top = hip.z + .085; bot = .045
    bm, ob = body_bm(p, lambda c, w: sum(w.get(B + x, 0) for x in ('Hips', 'Spine', 'Spine1', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot')) > .5); pts = [v.co.copy() for v in bm.verts]; bm.free(); bpy.data.objects.remove(ob)
    nz, na = 80, 360; dirs = [Vector((math.sin(2 * math.pi * i / na), -math.cos(2 * math.pi * i / na))) for i in range(na)]; sup = []; cy = hip.y
    zs = [top + (bot - top) * j / nz for j in range(nz + 1)]
    for z in zs:                                            # support distance of the legs' outline, so the cloth spans the gap between them
        near = [Vector((q.x, q.y - cy)) for q in pts if abs(q.z - z) < .02 and (q.z > .09 or q.y > an.y - .06)]; sup.append([max(q.dot(d) for q in near) if near else None for d in dirs])
    for j in range(len(sup)):
        if sup[j][0] is None: sup[j] = sup[j - 1][:]
    for j in range(1, len(sup)):                            # cloth hangs from the widest point above; it never tucks in under the hips
        if zs[j] < up.z: sup[j] = [max(a, b * .996) for a, b in zip(sup[j], sup[j - 1])]
    for _ in range(6): sup = [[(sup[max(0, j - 1)][i] + 2 * sup[j][i] + sup[min(nz, j + 1)][i]) / 4 for i in range(na)] for j in range(nz + 1)]
    vs, fs, us, mi = [], [], [], []
    for j, z in enumerate(zs):
        h = sup[j]; u = j / nz; fl = sm(.12, 1, u)
        for i, d in enumerate(dirs):
            nxt = (h[(i + 1) % na] - h[i - 1]) / (2 * 2 * math.pi / na); th = 2 * math.pi * i / na; tang = Vector((math.cos(th), math.sin(th))); q = d * h[i] + tang * nxt    # point of the convex outline
            ang = (i / na * 360 + 180) % 360 - 180; fr = math.exp(-(ang / 34) ** 2)
            off = .010 + .014 * fl * width + (.25 + .75 * fl) * (.0060 * math.sin(th * 11 + 1.5 * math.sin(3 * th) + .8 * u) * (1 - fr) + .0100 * fr * math.sin(ang / 360 * 2 * math.pi * 34))
            if j == 0: off = .006
            q = q + d * off; vs.append(Vector((q.x, q.y + cy, z))); us.append((i / na, u))
    for j in range(nz):
        for i in range(na): fs.append((j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i)); mi.append(1 if zs[j + 1] < bot + .045 else 0)
    def w(v):
        l = sm(-.09, .09, v.x); th_ = 1 - sm(up.z - .13, up.z + .04, v.z); lo_ = 1 - sm(kn.z - .07, kn.z + .07, v.z); r = {'Spine': sm(hip.z + .03, hip.z + .12, v.z) * .6}; r['Hips'] = 1 - th_ - r['Spine'] if th_ < .4 else 1 - th_
        if th_ >= .4: r['Spine'] = 0
        for s, x in (('Left', l), ('Right', 1 - l)): r[s + 'UpLeg'] = th_ * (1 - lo_) * x; r[s + 'Leg'] = th_ * lo_ * x
        return r
    o = new(p, 'skirt', vs, fs, [rgb, border], w, us, mi); del o['acc']
    cs = o.modifiers.new('soft', 'SMOOTH'); cs.factor = .5; cs.iterations = 4; s = o.modifiers.new('th', 'SOLIDIFY'); s.thickness = .004; s.offset = 1; return o


def dress(p, saree, blouse, border=(.80, .50, .10), hair=(.012, .009, .008), **k):
    from fam import cloth
    for o in list(p.rig.children_recursive):
        if o.type == 'MESH' and 'skirt' in o.name.lower(): bpy.data.objects.remove(o)
    for o in p.rig.children_recursive:
        if o.type == 'MESH' and 't-shirt' in o.name.lower(): o.data.materials.clear(); o.data.materials.append(cloth(p.name + '_blouse', blouse))
    S = cloth(p.name + '_saree', saree); G = mat(p.name + '_zari', border, .42, .35, spec=.6)
    for m in (S,): m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0; m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .62
    p.skirt = skirt(p, S, G); p.pallu = drape(p, S, G); hairdo(p, hair, **{a: b for a, b in k.items() if a in ('plait', 'bun', 'sindoor')}); jewels(p, **{a: b for a, b in k.items() if a in ('bindi', 'bangles', 'chain')})
