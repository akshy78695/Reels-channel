"""Shots of the "Chappal" reel. python shots.py SHOT FIRST LAST STEP OUTDIR  (frames count from 0 inside each shot, 24 a second)"""
import os, sys, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
try: import bpy
except ImportError: bpy = None
import numpy as np
if bpy: from mathutils import Vector, Matrix, Quaternion, Euler
B = 'mixamorig:'; FPS = 24
# name: (start, end) in seconds on the reel's clock
TL = [('a1', 0, 3.5), ('a2', 3.5, 6.4), ('a3', 6.4, 9.9), ('a4', 9.9, 15.2), ('a5', 15.2, 19.0), ('a6', 19.0, 22.5), ('a7', 22.5, 24.3), ('a8', 24.3, 26.4), ('a9', 26.4, 28.9), ('a10', 28.9, 32.0), ('a11', 32.0, 36.4), ('a12', 36.4, 39.9), ('a13', 39.9, 42.0), ('a14', 42.0, 46.0), ('a15', 46.4, 50.9), ('a16', 50.9, 54.1), ('a17', 54.1, 57.6), ('a18', 57.6, 60.2), ('a19', 60.2, 63.0), ('a20', 63.0, 63.5)]
LEN = {n: round(b * FPS) - round(a * FPS) for n, a, b in TL}
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - a) / (b - a))))
D = bpy.data if bpy else None


class P:
    def __init__(s, name): s.name = name; s.rig = D.objects[name]; s.kids = [o for o in s.rig.children_recursive]; s.mesh = D.objects[name + '_body']; s.eye = {k: D.objects[f'{name}_eye{k}'] for k in 'LR'}; s.e0 = {k: e.location.copy() for k, e in s.eye.items()}; s.base = {b.name: b.matrix_basis.copy() for b in s.rig.pose.bones}
    def ex(s, **w):
        for k, v in w.items():
            k = k.replace('_', '-')
            if k == 'eye-closure':          # the eyeball sits back a little under a closed lid, so it never pokes through
                for q, e in s.eye.items(): e.location = s.e0[q] + Vector((0, .0060, 0)) * min(1, max(0, v)); e.scale = (1 - .05 * min(1, max(0, v)),) * 3
            for o in [s.mesh] + s.kids:
                if o.type == 'MESH' and o.data.shape_keys:
                    for kb in o.data.shape_keys.key_blocks:
                        n = kb.name.split('.')[0]; q = n.replace('-left', '').replace('-right', '')
                        if n == k or q == k or n in ('l-' + k, 'r-' + k): kb.value = v * (.74 if k == 'mouth-open' and 'teeth' in o.name else 1)
    def gaze(s, yaw=0, pitch=0):
        for e in s.eye.values(): e.rotation_euler = (math.radians(-pitch), 0, math.radians(yaw))
    def hide(s, h=True):
        for o in [s.mesh] + s.kids:
            if any(q in o.name for q in ('low-poly', '_fall_', 'white')) or o.hide_viewport: continue
            o.hide_render = h
    def reset(s):
        for b in s.rig.pose.bones: b.matrix_basis = s.base[b.name]
        bpy.context.view_layer.update()


class Follow:
    """The blanket goes along with the bodies under it: every point of it is tied to the nearest skin and shirt."""
    def __init__(s, people, name='chadar'):
        s.o = D.objects[name]; s.me = s.o.data; n = len(s.me.vertices); s.b = np.empty(n * 3, np.float32); s.me.vertices.foreach_get('co', s.b); s.b = s.b.reshape(-1, 3); s.p = people; s.r = s.get(); s.flat = 0
        from mathutils.kdtree import KDTree
        k = KDTree(len(s.r)); [k.insert(Vector(c), i) for i, c in enumerate(s.r)]; k.balance(); s.i = np.zeros((n, 8), int); s.w = np.zeros((n, 8)); s.f = np.zeros(n)
        for v in range(n):
            q = k.find_n(Vector(s.b[v]), 8); s.i[v] = [a[1] for a in q]; d = np.array([a[2] for a in q]); w = 1 / (d + .01) ** 2; s.w[v] = w / w.sum(); s.f[v] = 1 - sm(.05, .30, d.min())
        e = np.empty(len(s.me.edges) * 2, int); s.me.edges.foreach_get('vertices', e); s.e = e.reshape(-1, 2); s.deg = np.bincount(s.e.ravel(), minlength=n)[:, None]
    def get(s):
        dg = bpy.context.evaluated_depsgraph_get(); out = []
        for q in s.p:
            ms = [m for m in q.mesh.modifiers if m.type == 'MASK']; st = [m.show_viewport for m in ms]
            for m in ms: m.show_viewport = False
            bpy.context.view_layer.update(); e = q.mesh.evaluated_get(dg); me = e.to_mesh(); c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); M = np.array(e.matrix_world); out.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); e.to_mesh_clear()
            for m, v in zip(ms, st): m.show_viewport = v
        return np.concatenate(out)
    def smooth(s, d, k):
        for _ in range(k): a = np.zeros_like(d); np.add.at(a, s.e[:, 0], d[s.e[:, 1]]); np.add.at(a, s.e[:, 1], d[s.e[:, 0]]); d = .4 * d + .6 * a / s.deg
        return d
    def go(s, extra=None):
        d = (s.get() - s.r); d = (d[s.i] * s.w[..., None]).sum(1) * s.f[:, None]; d = s.smooth(d, 10)
        if extra is not None: d = d + extra(s.b)
        s.me.vertices.foreach_set('co', (s.b + d).astype(np.float32).ravel()); s.me.update()


def link(o): bpy.context.scene.collection.objects.link(o); return o


def light(kind, name, energy, col, loc, to=None, **k):
    l = D.lights.new(name, kind); l.energy = energy; l.color = col
    for a, b in k.items(): setattr(l, a, b)
    o = link(D.objects.new(name, l)); o.location = loc
    if to is not None: o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def key_nodes(sc):
    w = D.worlds.new('night'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .020, .040, 1)


def cam_set(co, p, t, up, lens, focus=None, f=2.2, roll=0):
    p, t = Vector(p), Vector(t); z = (p - t).normalized(); u = Vector(up).normalized(); x = u.cross(z).normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z'); M.translation = p; co.matrix_world = M; c = co.data; c.lens = lens; c.dof.use_dof = focus is not None
    if focus is not None: c.dof.focus_distance = (Vector(focus) - p).length; c.dof.aperture_fstop = f


def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))


def shake(t, a=.0015, seed=0): return Vector((a * math.sin(t * 1.7 + seed) + a * .5 * math.sin(t * 4.1 + 2 * seed), a * math.sin(t * 1.3 + 1 + seed), a * math.sin(t * 2.1 + 2 + seed)))


def open_set(samples, w, h, shot=''):
    bpy.ops.wm.open_mainfile(filepath=os.environ.get('MASTER', '/home/user/chappal.blend')); sc = bpy.context.scene
    import addon_utils; addon_utils.enable('cycles'); sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 20; c.caustics_reflective = False; c.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'; sc.render.fps = FPS
    key_nodes(sc); cd = D.cameras.new('cam'); co = link(D.objects.new('cam', cd)); sc.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .01
    S = dict(sc=sc, cam=co, ta=P('tara'), go=P('golu'))
    gt = D.materials['golu_top'].node_tree          # light blue T-shirt: the first orange one looked like bare skin
    for nd in gt.nodes:
        if nd.type == 'MIX' and nd.blend_type == 'MULTIPLY': nd.inputs[6].default_value = (.20, .40, .62, 1)
    gt.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.20, .40, .62, 1)
    S['moon'] = light('SUN', 'moon', 5.0, (.50, .70, 1), (0, 0, 3), angle=math.radians(.7)); S['moon'].rotation_euler = Vector((1, .65, -.42)).to_track_quat('-Z', 'Y').to_euler()
    S['sky'] = light('AREA', 'sky', 26, (.32, .52, 1), (-2.12, .25, 1.56), shape='RECTANGLE', size=1.1, size_y=1.1); S['sky'].rotation_euler = (0, math.radians(-90), 0)
    S['bulbm'] = D.materials['bulbm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; S['bulb'] = light('POINT', 'bulbl', 0, (1, .56, .24), (1.16, 1.76, 1.83), shadow_soft_size=.034); S['bulbm'].default_value = 0
    if shot in ('a1', 'a2', 'a5', 'a8', 'a14', 'a19'):          # the arms under the blanket are never seen
        for q in [S['ta'].mesh] + [k for k in S['ta'].kids if 'casualsuit' in k.name]:
            fv = {x.index for x in q.vertex_groups if 'ForeArm' in x.name or 'Hand' in x.name}; g_ = q.vertex_groups.new(name='farm'); g_.add([v.index for v in q.data.vertices if sum(w.weight for w in v.groups if w.group in fv) > .35], 1, 'REPLACE'); m_ = q.modifiers.new('farm', 'MASK'); m_.vertex_group = 'farm'; m_.invert_vertex_group = True; m_.show_viewport = False
    S['fo'] = Follow([S['ta'], S['go']]) if shot in ('a2', 'a14') else None
    S['ch'] = [D.objects['chL'], D.objects['chR']]; S['gk'] = [D.objects['gkL'], D.objects['gkR']]
    for q in S['ta'].kids:
        if q.name.startswith('tara_fall_'): q.hide_render = '_bed_' not in q.name
    for q in S['ta'].kids:
        if 'shift' in q.name and shot not in ('a17', 'a18', 'a20'): q.hide_viewport = q.hide_render = True
    fallv = [q for q in S['ta'].kids if q.name.startswith('tara_white')]; [setattr(q, 'hide_render', True) for q in fallv]
    S['fan'] = [o for o in D.objects['ceiling_fan'].children_recursive if o.type == 'MESH']
    return S


def dust(*a, **k): return []          # the dust is added when the frames are joined
def dust3(n, box, seed=1, r=(.0004, .0011)):
    """Fine dust hanging in the air: little spheres that catch the light."""
    rng = random.Random(seed); me = D.meshes.new('mote'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(me); bm.free(); m = D.materials.new('mote'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.8, .8, .8, 1); b.inputs['Emission Color'].default_value = (.5, .65, 1, 1); b.inputs['Emission Strength'].default_value = .05; me.materials.append(m); out = []
    for i in range(n):
        o = link(D.objects.new('mote', me)); p = Vector([rng.uniform(box[2 * k], box[2 * k + 1]) for k in range(3)]); s = rng.uniform(*r); o.scale = (s,) * 3; out.append((o, p, [rng.random() * 6.28 for _ in range(3)], rng.random()))
    return out


def drift(M, t, breath=None, k=1.0):
    for o, p, ph, q in M:
        d = Vector((math.sin(t * .5 + ph[0]) * .02, math.sin(t * .4 + ph[1]) * .02, math.sin(t * .3 + ph[2]) * .02 - t * .003)) * k
        if breath: src, a = breath; v = p - Vector(src); L = v.length; d += v.normalized() * a * math.exp(-L * 1.1)
        o.location = p + d


def spin(p, bone, deg, axis=(0, 0, 1)):
    pb = p.rig.pose.bones[B + bone]; M = pb.matrix.copy(); h = M.translation.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()


def chest(r, up=0.0, turn=0.0, sh=0.0):
    """up: ribs lift with a held breath (degrees), turn: upper body rolls to his left, sh: shoulders pulled up."""
    spin(r, 'Spine1', -up, (1, 0, 0)); spin(r, 'Neck', up * .8, (1, 0, 0))
    if turn: spin(r, 'Spine1', turn * .5, (0, 0, 1)); spin(r, 'Spine2', turn * .5, (0, 0, 1))
    if sh:
        for q, k in (('Left', 1), ('Right', -1)): spin(r, q + 'Shoulder', k * sh, (0, 1, 0) if False else tuple(r.rig.pose.bones[B + 'Spine2'].matrix.to_3x3() @ Vector((0, 0, 1))))


def fan_turn(S, deg):
    e = D.objects['ceiling_fan']; e.rotation_euler = (0, 0, math.radians(deg))



# ------------------------------------------------------------------ slippers that walk
def val(o, **w):
    for c in o.children:
        ks = getattr(c.data, 'shape_keys', None)
        if ks:
            for k, v in w.items():
                if k in ks.key_blocks: ks.key_blocks[k].value = v


def put(o, x, y, yaw, z=0, heel=0, toe=0, roll=0):
    """Slipper on the floor. yaw 0 = toe to +Y (degrees, left turn positive). heel / toe: degrees it is tipped up at that end."""
    L_ = .262 if o.name.startswith('ch') else .185; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    if heel: M = M @ Matrix.Translation((0, L_ * .22, 0)) @ Matrix.Rotation(math.radians(-heel), 4, 'X') @ Matrix.Translation((0, -L_ * .22, 0))
    if toe: M = M @ Matrix.Translation((0, -L_ * .42, 0)) @ Matrix.Rotation(math.radians(toe), 4, 'X') @ Matrix.Translation((0, L_ * .42, 0))
    if roll: M = M @ Matrix.Rotation(math.radians(roll), 4, 'Y')
    o.matrix_world = M


def walk(o, t, keys, dur=.42):
    """keys: [(time the slipper lands, x, y, yaw)]; the first one is where it starts. Heel lifts, it swings, the heel lands, the sole slaps down."""
    cur = keys[0]
    for k in keys[1:]:
        t1 = k[0]; t0 = t1 - dur
        if t >= t1 + .30: cur = k; continue
        if t < t0 - .16: break
        a = sm(t0 - .16, t0, t); b = sm(t0, t1, t); lift = math.sin(math.pi * min(1, max(0, (t - t0) / dur))) ** .8; lx, ly, lw = (cur[q] + (k[q] - cur[q]) * b for q in (1, 2, 3)); heel = 34 * a * (1 - sm(t0 + .02, t0 + dur * .55, t)); toe = 15 * sm(t0 + dur * .5, t1 - .02, t) * (1 - sm(t1, t1 + .06, t)); put(o, lx, ly, lw, .040 * lift, heel, toe); hit = math.exp(-((t - t1 - .05) / .05) ** 2); val(o, worn=1, press=max(0, 1 - lift * 1.6) * .75 + .5 * hit); return t1
    put(o, *cur[1:]); val(o, worn=1, press=.75); return None


def ang(a, b): return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))          # yaw that points from a to b


def moon(S, src, to, e=5.0): S['moon'].data.energy = e; S['moon'].rotation_euler = (Vector(to) - Vector(src)).to_track_quat('-Z', 'Y').to_euler()


def stand(p, x, y, z=0, yaw=0):
    """Straighten the body up. yaw 0 = facing -Y."""
    p.rig.rotation_mode = 'QUATERNION'; p.rig.rotation_quaternion = Matrix.Rotation(math.radians(yaw), 4, 'Z').to_quaternion()
    for b in p.rig.pose.bones: b.matrix_basis = Matrix()
    bpy.context.view_layer.update(); import stage_tools as st
    for s_, k in (('Left', 1), ('Right', -1)): st.aim(p, s_ + 'Arm', (k * .20, .02, -1)); st.aim(p, s_ + 'ForeArm', (k * .06, -.10, -1)); st.aim(p, s_ + 'UpLeg', (k * -.035, -.01, -1)); st.aim(p, s_ + 'Leg', (k * -.01, .03, -1)); st.aim(p, s_ + 'Foot', (k * .12, -1, -.55))
    p.rig.location = (x, y, z); bpy.context.view_layer.update()
    for m in p.mesh.modifiers:
        if m.name == 'handmask': m.show_render = m.show_viewport = False
    for b in p.rig.pose.bones: p.base[b.name] = b.matrix_basis.copy()


def bedhair(S, on):
    for q in S['ta'].kids:
        if q.name.startswith('tara_fall_'): q.hide_render = ('_bed_' in q.name) != on


def white(S, k):
    """Her brown eyes swap for white ones."""
    t = S['ta']
    for q in 'LR': w = D.objects[f'tara_white{q}']; w.hide_render = not k; D.objects[f'tara_eye{q}'].hide_render = bool(k); w.location = t.e0[q] + Vector((0, .0030, 0)); w.scale = (.965,) * 3


def back_feet(S):
    """Cut the feet off under the hem and turn them round: heels forward."""
    p = S['ta']; bpy.context.view_layer.update(); me = p.mesh.data; g = {v.index: v.name for v in p.mesh.vertex_groups}; zc = .235
    ms = [(m, m.show_viewport) for m in p.mesh.modifiers if m.type == 'MASK']
    for m, _ in ms: m.show_viewport = False
    bpy.context.view_layer.update(); e = p.mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = D.meshes.new_from_object(e); m2.transform(p.mesh.matrix_world)
    for m, v in ms: m.show_viewport = v
    body = p.mesh.vertex_groups['body'].index; keep = {v.index for v in me.vertices if any(x.group == body for x in v.groups)}; import bmesh; bm = bmesh.new(); bm.from_mesh(m2); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > zc or v.index not in keep], context='VERTS'); X = p.rig.location.x
    for sd in (1, -1):
        vs = [v for v in bm.verts if (v.co.x - X) * sd > 0]; an = [v.co for v in vs if .09 < v.co.z < .20]; c = sum((Vector(q) for q in an), Vector()) / len(an)
        for v in vs: v.co.x = 2 * c.x - v.co.x; v.co.y = 2 * c.y - v.co.y
        S.setdefault('ank', []).append(c.copy())
    for q in list(p.kids):
        if 'casualsuit' in q.name:
            m3 = D.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); m3.transform(q.matrix_world); b3 = bmesh.new(); b3.from_mesh(m3)
            for z, up in ((.150, True), (.80, False)): bmesh.ops.bisect_plane(b3, geom=b3.verts[:] + b3.edges[:] + b3.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=up, clear_outer=not up)
            b3.to_mesh(m3); b3.free(); o3 = link(D.objects.new('trousers', m3)); m3.shade_smooth(); so = o3.modifiers.new('t', 'SOLIDIFY'); so.thickness = .003
            hg = q.vertex_groups.new(name='hem'); dg = q.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; hg.add([i for i, v in enumerate(dg.vertices) if (q.matrix_world @ v.co).z < .66 and abs((q.matrix_world @ v.co).x - X) < .22], 1, 'REPLACE') if len(dg.vertices) == len(q.data.vertices) else print('suit count differs', len(dg.vertices), len(q.data.vertices)); hm = q.modifiers.new('hem', 'MASK'); hm.vertex_group = 'hem'; hm.invert_vertex_group = True
    bm.to_mesh(m2); bm.free(); o = link(D.objects.new('backfeet', m2)); m2.shade_smooth(); D.materials[p.name + '_skin']; vg = p.mesh.vertex_groups.new(name='shin'); vg.add([i for i in range(len(me.vertices)) if (p.mesh.matrix_world @ me.vertices[i].co).z < .30 and i in keep], 1, 'REPLACE'); hv = [x.index for x in p.mesh.vertex_groups if any(q in x.name for q in ('Foot', 'Toe', 'LeftLeg', 'RightLeg'))]
    vg.add([v.index for v in me.vertices if sum(q.weight for q in v.groups if q.group in hv) > .6], 1, 'REPLACE'); m = p.mesh.modifiers.new('noshin', 'MASK'); m.vertex_group = 'shin'; m.invert_vertex_group = True; return o


def old_teeth(p, a=(.10, .055, .025), b_=(.62, .47, .27)):
    """Long-dead teeth: yellow-brown, uneven stains, dark gums."""
    o = next(k for k in p.kids if 'teeth' in k.name); m = o.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 130; n.inputs['Detail'].default_value = 5; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (*b_, 1); nt.links.new(n.outputs['Fac'], r.inputs[0])
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(src, x.inputs[6]); nt.links.new(r.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .22


VO = None
def loud(t):
    """How open the mouth is at reel time t, from the recorded voices."""
    global VO
    if VO is None: VO = np.load(os.path.join(HERE, 'mouth.npy'))
    return float(VO[min(len(VO) - 1, max(0, int(round(t * FPS))))])


T0 = {n: a for n, a, b in TL}
# ------------------------------------------------------------------ the shots: setup(S) once, then frame(S, f, t)
RP = (1.36, -.62)                                       # where her slippers stand on the right side of the bed
def bothhide(S): S['ta'].hide(); S['go'].hide()
def floor_right(S, ex=.8, e=6.0): S['sc'].view_settings.exposure = ex; moon(S, (-1.85, .25, 1.55), (1.40, -.55, 0), e); S['key'] = light('AREA', 'fillr', 3.0, (.42, .60, 1), (1.75, .7, 1.9), (1.2, -.4, .1), size=.7)


def a1_setup(S): floor_right(S, 1.35); S['m'] = dust(130, (.7, 1.9, -1.3, .6, .02, .9)); [q.__setattr__('hide_render', True) for o in S['gk'] for q in o.children]; S['ta'].ex(eye_closure=1)
def a1(S, f, t, face=None):
    cam_set(S['cam'], (1.56, -1.62, .40), (1.20, -.35, .23), (0, 0, 1), 31, (RP[0], RP[1], .03), 3.2); k = sm(.45, 2.5, t); w = 178 - (178 - 52) * (.10 * sm(.45, .7, t) + .35 * sm(.95, 1.35, t) + .55 * sm(1.65, 2.35, t)) if face is None else face
    j = .6 * math.sin(t * 70) * (k > .02) * (k < .99); c = Vector((*RP, 0)); 
    for o, s_ in zip(S['ch'], (-1, 1)): d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .062, 0, 0)); put(o, c.x + d.x, c.y + d.y, w + j + s_ * -4); val(o, worn=0, press=0)
    drift(S['m'], t)


def a2_setup(S):
    S['sc'].view_settings.exposure = .70; S['moon'].data.energy = 4; light('AREA', 'fill', 1.0, (.45, .6, 1), (1.3, .7, 1.5), (.37, 1.38, .8), size=.5); light('AREA', 'rim', .9, (1, .58, .32), (1.5, 1.75, 1.2), (.4, 1.4, .8), size=.3); S['go'].ex(eye_closure=1.0); S['m'] = dust(120, (-.2, 1.1, .9, 1.8, .8, 1.4))
def a2(S, f, t):
    r = S['ta']; r.reset(); chest(r, 1.6 * math.sin(t * 2.3)); k = sm(.9, 1.6, t); spin(r, 'Head', 13 * k); spin(r, 'Neck', 4 * k); r.gaze(6 + 24 * sm(.75, .9, t), -4 - 12 * sm(.75, .9, t)); r.ex(eye_closure=math.exp(-((t - .62) / .06) ** 2) + math.exp(-((t - 2.2) / .06) ** 2), eye_opened_up=.35 + .25 * k, eyebrows_inner_up=.7, mouth_compression=.3); S['fo'].go(); cam_set(S['cam'], (1.02, 1.02, 1.36), (.40, 1.36, .79), (-.15, .3, 1), 46, (.40, 1.36, .84), 2.2); drift(S['m'], t)


def a3_setup(S): floor_right(S, 1.15); bothhide(S); S['m'] = dust(150, (.9, 1.8, -1.1, .1, .02, .5), r=(.0003, .0009)); [q.__setattr__('hide_render', True) for o in S['gk'] for q in o.children]
def a3(S, f, t):
    w = 52; c = Vector((*RP, 0)); cam_set(S['cam'], (1.62, -1.10, .20), (1.325, -.555, .045), (0, 0, 1), 46, (1.34, -.62, .04), 3.5)
    for o, s_, t0 in zip(S['ch'], (-1, 1), (.75, 1.55)):
        d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .062, 0, 0)); p_ = Vector((c.x + d.x, c.y + d.y)); a = sm(t0, t0 + .30, t); b = sm(t0 + .25, t0 + .42, t); fw = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((0, .20, 0)); slide = .010 * a * (1 - b * .4); u = fw.normalized() * slide
        if s_ == 1: walk(o, t, [(0, p_.x + u.x, p_.y + u.y, w - 4), (3.02, p_.x + fw.x, p_.y + fw.y, w - 4)]) if t > 2.3 else put(o, p_.x + u.x, p_.y + u.y, w - 4, 0, 5 * math.sin(math.pi * a) if a < 1 else 0)
        else: put(o, p_.x + u.x, p_.y + u.y, w + 4, 0, 5 * math.sin(math.pi * a) if a < 1 else (9 * sm(2.7, 3.1, t)))
        if not (s_ == 1 and t > 2.3): val(o, worn=a, press=b * .8 + .3 * math.exp(-((t - t0 - .42) / .06) ** 2))
    drift(S['m'], t)


NIGHT = [(1.36, -1.80), (1.33, -1.22), (1.24, -.52)]
def a4_setup(S): S['sc'].view_settings.exposure = 1.45; bothhide(S); moon(S, (-1.85, .25, 1.60), (1.35, -1.1, 0), 5.5); S['pl'] = light('AREA', 'pass', 26, (1, .58, .28), (1.37, -3.0, .5), (1.37, -2.3, .05), size=.6); light('AREA', 'sk2', 5, (.42, .60, 1), (1.4, .9, 2.3), (1.3, -1.2, 0), size=1.0); S['m'] = dust(130, (.6, 1.9, -2.2, .3, .05, 1.7)); [q.__setattr__('hide_render', True) for o in S['gk'] for q in o.children]; D.objects['vintage_suitcase'].location = (1.72, -.1, 0)
def a4(S, f, t):
    n = 0 if t < 2.25 else 1 if t < 4.62 else 2; x, y = NIGHT[n]; w0 = (6, 8, 14)[n]; cam_set(S['cam'], (.92, .80, .98), (1.33, -1.85, .60), (0, 0, 1), 27, (1.3, -1.2, .05), 5.6); w = w0 if n else 178 - (178 - w0) * sm(.75, 1.7, t)
    for o, s_ in zip(S['ch'], (-1, 1)): d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .062, 0, 0)); put(o, x + d.x + (s_ == 1) * n * .03, y + d.y + (s_ == 1) * n * .05, w - 4 * s_); val(o, worn=n > 0, press=.7 * (n > 0))
    drift(S['m'], t)


def a5_setup(S): S['sc'].view_settings.exposure = 1.3; moon(S, (-1.85, .25, 1.72), (1.30, .60, 0), 0); light('SPOT', 'mn', 95, (.55, .74, 1), (.2, -1.6, 2.6), (1.25, .55, 0), spot_size=.42, spot_blend=.25, shadow_soft_size=.02); light('AREA', 'fillr', 5.0, (.42, .60, 1), (1.7, .2, 2.0), (1.2, .7, 0), size=.7); S['go'].hide(); S['ta'].ex(eye_closure=0, eye_opened_up=.5); S['m'] = dust(90, (.8, 1.6, .2, 1.2, .05, 1.1)); [q.__setattr__('hide_render', True) for o in S['gk'] for q in o.children]
def a5(S, f, t):
    cam_set(S['cam'], (.74, 1.02, 1.62), (1.13, .70, 0), (-.25, .9, 0), 27, (1.2, .66, 0), 4.0); A = (1.42, .46); B_ = (1.17, .62); w = 62
    for o, s_, tl in zip(S['ch'], (-1, 1), (3.48, 2.70)):
        d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .062, 0, 0)); walk(o, t, [(0, A[0] + d.x, A[1] + d.y, w - 4 * s_), (tl, B_[0] + d.x, B_[1] + d.y, w + 6 - 4 * s_)])
    drift(S['m'], t)


def a6_setup(S): S['sc'].view_settings.exposure = 2.2; bothhide(S); S['moon'].data.energy = 0; light('AREA', 'k', 2.6, (.48, .66, 1), (.55, -1.5, 1.75), (1.08, -2.3, 1.22), size=.35); light('AREA', 'pass', 26, (1, .58, .28), (1.37, -3.0, .7), (1.37, -2.3, .8), size=.8); k = D.objects['kundi']; S['k0'] = k.location.copy(); S['pk'] = [(o, o.location.copy()) for o in D.objects if o.name.startswith(('plank', 'batten', 'kplate', 'kring'))]; S['m'] = dust(70, (.8, 1.5, -2.3, -1.6, .9, 1.6), r=(.0003, .0008))
def a6(S, f, t):
    cam_set(S['cam'], (1.30, -1.72, 1.36), (1.13, -2.33, 1.215), (0, 0, 1), 44, (1.12, -2.33, 1.22), 3.2); a = sm(1.72, 1.90, t); S['kd'] = 0; j = .0025 * math.exp(-((t - 1.93) / .05) ** 2) + .004 * max(0, math.sin(t * 90)) * math.exp(-((t - 3.0) / .10) ** 2)
    D.objects['kundi'].location = S['k0'] + Vector((.105 * (1 - a), j, 0)); D.objects['kundi'].rotation_euler.x = S.setdefault('kr', D.objects['kundi'].rotation_euler.x)
    for o, l in S['pk']:
        if o.name != 'kring2': o.location = l + Vector((0, j, 0))
    drift(S['m'], t)


def a7_setup(S): bothhide(S); S['sc'].view_settings.exposure = 1.45; S['moon'].data.energy = 0; m = D.materials.new('sec'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .02, .015, 1); me = D.meshes.new('sec'); me.from_pydata([(-.0016, 0, -.03), (.0016, 0, -.03), (.0011, 0, .122), (-.0011, 0, .122)], [], [(0, 1, 2, 3)]); me.materials.append(m); S['sec'] = link(D.objects.new('sec', me)); S['sec'].location = (.02, 1.915 - .0165, 2.02); light('AREA', 'dim', 1.3, (.45, .62, 1), (-.7, 1.0, 2.2), (.02, 1.9, 2.02), size=.3); S['m'] = dust(50, (-.4, .5, 1.2, 1.9, 1.7, 2.3))
def a7(S, f, t):
    n = math.floor(t / .5); a = -12 + 6 * (n - 1 + sm(0, .10, t - n * .5)); S['sec'].rotation_euler = (0, math.radians(a), 0); cam_set(S['cam'], (-.16, 1.12, 1.84), (.02, 1.92, 2.01), (0, 0, 1), 46, (.02, 1.915, 2.02), 2.8, roll=-3); drift(S['m'], t)


def a8_setup(S): S['go'].hide(); S['sc'].view_settings.exposure = .80; S['moon'].data.energy = 3.0; light('AREA', 'fill', .9, (.45, .6, 1), (.55, .75, 1.6), (.37, 1.38, .8), size=.4); S['m'] = dust(100, (-.1, .9, 1.0, 1.8, .8, 1.3))
def a8(S, f, t):
    r = S['ta']; r.reset(); w = sm(.32, .40, t); chest(r, 1.2 * math.sin(t * 2.2) + 4 * sm(.34, .6, t) + .4 * math.sin(t * 19) * w); r.ex(eye_closure=1.0 * (1 - w), eye_opened_up=.75 * w, eyebrows_inner_up=.9 * w, eyebrows_up=.4 * w, mouth_open=.10 * w, nose_dilatation=.4 * w); r.gaze(26 * sm(.85, .95, t) - 40 * sm(1.55, 1.65, t), 6 - 20 * sm(.85, .95, t)); spin(r, 'Head', 6 * sm(.9, 1.3, t) - 8 * sm(1.6, 2.0, t)); cam_set(S['cam'], (.41, 1.27, 1.47), (.37, 1.385, .79), (.10, 1, 0), 43, (.37, 1.38, .86), 2.0); drift(S['m'], t)


def a9_setup(S):
    S['sc'].view_settings.exposure = 1.5; bothhide(S); moon(S, (-1.85, .25, 1.60), (1.35, -1.1, 0), 1.2); light('AREA', 'pass', 40, (1, .56, .26), (1.37, -3.1, .35), (1.37, -2.3, .02), size=.35); light('AREA', 'sk2', 1.0, (.42, .60, 1), (1.3, -.6, 1.6), (1.3, -2.0, .2), size=.6); S['m'] = dust(110, (.9, 1.8, -2.3, -1.2, .01, .6), r=(.0003, .001)); [q.__setattr__('hide_render', True) for o in S['gk'] + S['ch'] for q in o.children]
    S['ft'] = [cylx(x) for x in (1.29, 1.45)]
def cylx(x): me = D.meshes.new('leg'); import bmesh; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.047, radius2=.05, depth=1.0); bm.to_mesh(me); bm.free(); o = link(D.objects.new('leg', me)); o.location = (x, -2.62, .5); return o
def a9(S, f, t):
    cam_set(S['cam'], (1.30, -1.02, .21), (1.37, -2.35, .235), (0, 0, 1), 40, (1.37, -2.3, .02), 3.5); a = sm(.35, .62, t); b = sm(.62, .90, t); c = sm(1.95, 2.15, t); d = sm(2.12, 2.35, t); S['ft'][0].location.x = 1.29 + .62 * (1 - a) - .75 * c; S['ft'][1].location.x = 1.45 + .62 * (1 - b) - .75 * d; drift(S['m'], t)


GP = (-1.24, .42)
def gk_moon(S, e=6): moon(S, (-1.85, .30, 1.55), (-1.22, .80, 0), e); S['sky'].data.energy = 12
def hidech(S): [q.__setattr__('hide_render', True) for o in S['ch'] for q in o.children]
def a10_setup(S): S['sc'].view_settings.exposure = 1.35; gk_moon(S, 5); hidech(S); S['ta'].hide(); S['go'].ex(eye_closure=1); light('AREA', 'fl', 1.6, (.45, .62, 1), (-1.4, 1.3, 1.9), (-1.1, .6, .2), size=.6); S['m'] = dust(100, (-1.7, -.6, .1, 1.2, .05, 1.1))
def a10(S, f, t):
    cam_set(S['cam'], (-.70, 1.22, 1.44), (-1.12, .84, 0), (.25, .9, 0), 30, (-1.2, .8, 0), 4.0); w = -58; x, y = -1.29, .70
    for o, s_ in zip(S['gk'], (-1, 1)): d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .048, 0, 0)); put(o, x + d.x, y + d.y, w - 4 * s_, 0, 0); val(o, worn=1, press=.7 + .25 * math.sin(t * 3 + s_))
    drift(S['m'], t)


def a11_setup(S): S['sc'].view_settings.exposure = 1.45; gk_moon(S, 5); hidech(S); S['ta'].ex(eye_closure=0, eye_opened_up=.6); S['go'].ex(eye_closure=1); light('AREA', 'fl', 1.6, (.45, .62, 1), (-1.6, -.4, 1.3), (-.9, .8, .4), size=.6); light('AREA', 'fg', .5, (.7, .75, 1), (-1.3, 1.2, 1.2), (-.4, 1.4, .75), size=.3); S['m'] = dust(130, (-1.8, -.5, -.6, 1.2, .02, 1.0))
def a11(S, f, t):
    cam_set(S['cam'], (-1.78, .22, .62), (-.86, 1.18, .37), (0, 0, 1), 23, (-1.15, .85, .1), 5.0); w = -46; A, B1, C = (-1.36, .66), (-1.24, .80), (-1.08, .95)
    for o, s_, k in zip(S['gk'], (-1, 1), ((1.50, 3.62), (2.05, 4.15))):
        d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .048, 0, 0)); walk(o, t, [(0, A[0] + d.x, A[1] + d.y, w - 4 * s_), (k[0], B1[0] + d.x, B1[1] + d.y, w - 4 * s_), (k[1], C[0] + d.x, C[1] + d.y, w - 4 * s_)], .36)
    r = S['go']; r.reset(); spin(r, 'Spine1', 1.0 * math.sin(t * 1.9), (0, 1, 0)); drift(S['m'], t)


def moonr(S): S['moon'].data.energy = 0; light('SPOT', 'mn', 120, (.55, .74, 1), (.6, -2.0, 2.5), (1.15, .35, 0), spot_size=.36, spot_blend=.2, shadow_soft_size=.02)
def a12_setup(S):
    S['sc'].view_settings.exposure = 1.45; S['go'].hide(); moonr(S); light('AREA', 'fillr', 2.4, (.42, .60, 1), (1.75, .3, 1.5), (1.2, .5, .1), size=.5); hidech(S); r = S['ta']; import stage_tools as st; S['st'] = st; r.reset(); r.rig.location += Vector((.52, -.50, -.19)); bpy.context.view_layer.update()
    for m in r.mesh.modifiers:
        if m.name == 'handmask': m.show_render = m.show_viewport = False
    S['m'] = dust(110, (.8, 1.7, -.3, 1.0, .02, .7))
def a12(S, f, t):
    cam_set(S['cam'], (1.56, -.44, .30), (1.13, .47, .085), (0, 0, 1), 42, (1.16, .40, .05), 3.4); r = S['ta']; dn = sm(.15, .95, t); up_ = sm(2.25, 3.2, t); h = .34 * (1 - dn); w = -150 + 215 * sm(1.05, 1.95, t); c = Vector((1.17, .36, 0)); g = 0 if t < 1.0 or t > 2.0 else .012
    for o, s_ in zip(S['gk'], (-1, 1)): d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * (.032 + .012 * sm(1.7, 1.95, t)), 0, 0)); put(o, c.x + d.x, c.y + d.y, w - 3 * s_, h + g + .018 * (1 - sm(.88, 1.0, t))); val(o, worn=0, press=0)
    fw = Matrix.Rotation(math.radians(w * .22 + 8), 3, 'Z') @ Vector((0, -.15, -1)); tg = Vector((c.x - .012, c.y + .035, h + g + .128 + .5 * up_)) + Vector((-.12 * up_, .1 * up_, 0))
    for b in r.rig.pose.bones:
        if b.name.startswith(B + 'Left') and any(q in b.name for q in ('Arm', 'Hand')): b.matrix_basis = r.base[b.name]
    bpy.context.view_layer.update(); S['st'].reach(r, 'Left', tg, (1.55, .75, .8), palm=(-.9, -.25, -.1), fingers=fw)
    for f_ in ('Index', 'Middle', 'Ring', 'Pinky'):
        for q in (1, 2, 3): pb = r.rig.pose.bones[B + f'LeftHand{f_}{q}']; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Euler((math.radians((20 - 12 * up_)), 0, 0)).to_quaternion()
    drift(S['m'], t)


def a13_setup(S): S['sc'].view_settings.exposure = 1.45; bothhide(S); moonr(S); light('AREA', 'fillr', 2.4, (.42, .60, 1), (1.75, .3, 1.5), (1.2, .5, .1), size=.5); hidech(S); S['m'] = dust(110, (.8, 1.7, -.3, 1.0, .02, .7))
def a13(S, f, t):
    cam_set(S['cam'], (1.56, -.44, .30), (1.13, .47, .085), (0, 0, 1), 42, (1.16, .40, .05), 3.4); w = 65; A = (1.17, .36); C = (1.02, .43)
    for o, s_, k in zip(S['gk'], (-1, 1), (.72, 1.42)): d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .044, 0, 0)); walk(o, t, [(0, A[0] + d.x, A[1] + d.y, w - 3 * s_), (k, C[0] + d.x, C[1] + d.y, w - 3 * s_)], .36)
    drift(S['m'], t)


def a14_setup(S):
    S['sc'].view_settings.exposure = 1.35; S['go'].ex(eye_closure=1); S['moon'].data.energy = 3.2; light('AREA', 'fill', .8, (.45, .6, 1), (-.3, .8, 1.5), (.37, 1.3, .8), size=.4); light('AREA', 'rim', .9, (.5, .68, 1), (1.75, 1.35, 1.35), (.7, .8, .6), size=.35); S['m'] = dust(120, (-.1, 1.2, .5, 1.7, .7, 1.3)); mt = D.objects['mattress']; S['mt'] = mt; S['mb'] = np.array([v.co[:] for v in mt.data.vertices]); S['mw'] = np.array(mt.matrix_world)
def a14(S, f, t):
    r = S['ta']; r.reset(); s1 = sm(1.55, 1.95, t); s2 = sm(2.65, 2.95, t); q = sm(0, 1.2, t); chest(r, 4.5 + .5 * math.sin(t * 19) + .5 * math.sin(t * 7), -3 * s1, 6); r.gaze(-4 + 32 * sm(1.65, 1.75, t), -2 - 10 * sm(1.65, 1.75, t) + 14 * sm(3.0, 3.1, t)); spin(r, 'Head', -4 * sm(.2, 1, t) + .4 * math.sin(t * 23)); r.ex(eye_closure=math.exp(-((t - 1.2) / .05) ** 2), eye_opened_up=.42 + .22 * s1, eyebrows_inner_up=1.0, eyebrows_up=.3 * s1, mouth_compression=.5 * (1 - s2), mouth_open=.12 * s2, nose_dilatation=.5, neck_platysma=.6)
    def dent_(b): d1 = np.exp(-(((b[:, 0] - .75) / .11) ** 2 + ((b[:, 1] - .72) / .17) ** 2)) * .115 * s1; d2 = np.exp(-(((b[:, 0] - .70) / .09) ** 2 + ((b[:, 1] - 1.12) / .10) ** 2)) * .085 * s2; o = np.zeros_like(b); o[:, 2] = -(d1 + d2); return o
    S['fo'].go(dent_); w = S['mb'] @ S['mw'][:3, :3].T + S['mw'][:3, 3]; k = np.clip((w[:, 2] - .45) / .1, 0, 1)[:, None]; nb = S['mb'] + (dent_(w) * k * 1.05) @ np.linalg.inv(S['mw'][:3, :3]).T; S['mt'].data.vertices.foreach_set('co', nb.astype(np.float32).ravel()); S['mt'].data.update()
    cam_set(S['cam'], (1.28, .52, 1.06), (.52, 1.14, .735), (0, .1, 1), 34, (.40, 1.34, .82), 3.2); drift(S['m'], t)


def day(S, ex=.1):
    ex += .55
    S['sc'].view_settings.exposure = ex; D.worlds['night'].node_tree.nodes['Background'].inputs[0].default_value = (.32, .36, .42, 1); S['moon'].data.color = (1, .82, .60); S['moon'].data.energy = 9; S['moon'].data.angle = .012; S['sky'].data.color = (.85, .9, 1); S['sky'].data.energy = 26; light('AREA', 'amb', 9, (1, .86, .7), (1.2, -1.9, 2.4), (.8, .3, .6), size=1.6)
def a15_setup(S): bothhide(S); day(S, .0); moon(S, (-1.85, .25, 1.55), (1.40, -.55, 0), 9); [q.__setattr__('hide_render', True) for o in S['gk'] for q in o.children]; S['m'] = dust(160, (.7, 1.9, -1.3, .6, .02, 1.0))
def a15(S, f, t):
    cam_set(S['cam'], (1.56, -1.62, .40), (1.20, -.35, .23), (0, 0, 1), 31, (RP[0], RP[1], .03), 3.2); c = Vector((*RP, 0)); w = 178
    for o, s_ in zip(S['ch'], (-1, 1)): d = Matrix.Rotation(math.radians(w), 3, 'Z') @ Vector((s_ * .062, 0, 0)); put(o, c.x + d.x, c.y + d.y, w - 4 * s_); val(o, worn=0, press=0)
    drift(S['m'], t)


def a16_setup(S): S['ta'].hide(); day(S, .15); stand(S['go'], -.30, .95, -.02, 35); D.objects['chadar'].hide_render = True; S['go'].rig.location.z = .02; light('AREA', 'key', 2.6, (1, .86, .70), (-1.3, -.2, 1.7), (-.3, .95, 1.1), size=.6); S['m'] = dust(100, (-.9, .3, .2, 1.4, .8, 1.5))
def a16(S, f, t):
    r = S['go']; r.reset(); T = T0['a16'] + t; o = loud(T); hd = r.rig.matrix_world @ r.rig.pose.bones[B + 'Head'].head; fw = Matrix.Rotation(math.radians(35), 3, 'Z') @ Vector((0, -1, 0)); dn = sm(.55, 1.15, t) - .0; spin(r, 'Head', 9 * dn, (1, 0, 0)); spin(r, 'Head', 1.5 * math.sin(t * 3.1)); r.gaze(3, -3 - 13 * sm(.45, .55, t) + 15 * sm(2.55, 2.65, t)); r.ex(mouth_open=.62 * o, mouth_retraction=.15 * o, eye_opened_up=.02 + .16 * sm(.5, .7, t), eyebrows_inner_up=.6 + .6 * sm(.5, .8, t), eyebrows_up=.4 * sm(.5, .8, t), eye_closure=math.exp(-((t - .40) / .05) ** 2) + math.exp(-((t - 2.5) / .05) ** 2)); cam_set(S['cam'], hd + fw * .78 + Vector((.05, 0, .02)), hd + Vector((0, 0, .055)), (0, 0, 1), 50, hd + fw * .10 + Vector((0, 0, .08)), 2.4); drift(S['m'], t)


ST = (1.30, .10)
def a17_setup(S): S['go'].hide(); day(S, .35); moon(S, (-1.85, .25, 1.55), (1.40, -.10, .1), 7); stand(S['ta'], ST[0], ST[1], 0, 0); bedhair(S, False); back_feet(S); D.objects['chadar'].hide_render = False; D.objects['vintage_suitcase'].location = (1.72, .75, 0); [q.__setattr__('hide_render', True) for o in S['gk'] + S['ch'] for q in o.children]; S['m'] = dust(140, (.8, 1.9, -1.0, .6, .02, 1.7)); S['ta'].ex(eye_closure=1.0, mouth_compression=.2); light('AREA', 'fk', 3.0, (1, .85, .7), (.7, -1.2, 1.3), (1.3, .1, .9), size=.6)
def a17(S, f, t):
    r = S['ta']; r.reset(); spin(r, 'Neck', 9, (1, 0, 0)); spin(r, 'Head', 14, (1, 0, 0)); spin(r, 'Spine1', .6 * math.sin(t * 1.3), (0, 1, 0)); u = sm(1.25, 3.3, t); cam_set(S['cam'], lerp((1.62, -.52, .30), (1.38, -.92, 1.18), u), lerp((1.30, .12, .09), (1.30, .06, 1.33), u), (0, 0, 1), lerp((40,), (46,), u)[0], lerp((1.30, .06, .06), (1.30, -.02, 1.38), u), 3.2); drift(S['m'], t)


def a18_setup(S): a17_setup(S); S['sc'].view_settings.exposure = .62; r = S['ta']; white(S, 1); S['wh'] = 1; old_teeth(r); light('AREA', 'low', .9, (.6, .75, 1), (1.3, -.5, .9), (1.3, .0, 1.4), size=.25)
def a18(S, f, t):
    r = S['ta']; r.reset(); T = T0['a18'] + t; o = loud(T); up_ = sm(.10, .75, t); spin(r, 'Neck', 9 - 9 * up_, (1, 0, 0)); spin(r, 'Head', 14 - 14 * up_ + 1.0 * math.sin(t * 9) * up_, (1, 0, 0)); q = r.rig.pose.bones[B + 'Head']; spin(r, 'Head', -15 * sm(1.0, 2.2, t), q.matrix.to_3x3() @ Vector((0, 0, 1))); op = sm(.55, .62, t); sml = sm(1.9, 2.4, t); r.ex(eye_closure=1.0 * (1 - op), eye_opened_up=.38 * op, mouth_open=.55 * o + .10 * sml, mouth_corner_puller=.62 * sml + .2 * op, mouth_retraction=.25 * sml, cheek_inner_decr=.5 * op, eyebrows_down=.5 * op, mouth_compression=0)
    hd = Vector((ST[0], ST[1] - .02, 1.40)); cam_set(S['cam'], hd + Vector((.05, -.74 + .16 * sm(0, 2.6, t), .00)), hd + Vector((0, 0, -.005)), (0, 0, 1), 50, hd + Vector((0, -.08, .0)), 2.6); drift(S['m'], t)


def a19_setup(S): a1_setup(S); S['ta'].hide()
def a19(S, f, t): a1(S, f, t, 52 + 116 * (.12 * sm(.5, .75, t) + .33 * sm(1.0, 1.4, t) + .55 * sm(1.65, 2.3, t)))


def a20_setup(S): a18_setup(S); D.worlds['night'].node_tree.nodes['Background'].inputs[0].default_value = (.01, .02, .04, 1); S['moon'].data.energy = 0; S['sky'].data.energy = 4; [setattr(D.lights[n], 'energy', 0) for n in ('amb', 'fk')]; D.lights['low'].energy = 5; S['sc'].view_settings.exposure = .3
def a20(S, f, t):
    r = S['ta']; r.reset(); u = sm(-.05, .30, t); spin(r, 'Neck', -6, (1, 0, 0)); spin(r, 'Head', 6 * math.sin(t * 60), (0, 1, 0)); r.ex(eye_closure=0, eye_opened_up=.55, mouth_open=1.0, mouth_retraction=.3, cheek_inner_decr=.8, eyebrows_down=.9, nose_dilatation=.8, mouth_corner_puller=0); hd = Vector((ST[0], ST[1] - .02, 1.375)); cam_set(S['cam'], hd + Vector((.03, -.62 + .26 * u, .02)), hd, (0, 0, 1), 42, hd + Vector((0, -.08, .02)), 3.5); drift(S['m'], t)


# moving part of each frame: (left, bottom, right, top) as parts of the picture; None = the whole picture is rendered
BOX = {'a1': (.34, .16, .86, .43), 'a19': (.34, .16, .86, .43), 'a3': (0, .10, 1, .64), 'a4': (.34, .28, .70, .46), 'a5': (.34, .26, .84, .62), 'a7': (.14, .24, .80, .80), 'a9': (0, 0, 1, .42), 'a11': (.28, .02, .86, .44), 'a12': (.05, .14, .78, 1), 'a13': (.14, .14, .80, .64)}
# only the T-shirt again, laid over frames already made (PATCH=1)
PATCH = {'a14': (0, .55, .22, .80), 'a16': (0, 0, 1, .36)}
# when something moves in a shot (seconds); outside these times the last drawn frame is held
MOVE = {'a1': [(.42, 2.56)], 'a19': [(.46, 2.36)], 'a3': [(.72, 1.20), (1.52, 2.0), (2.40, 3.40)], 'a4': [(.72, 1.75), (2.25, 2.27), (4.62, 4.64)], 'a5': [(2.10, 3.80)], 'a6': [(1.70, 2.12), (2.80, 3.24)], 'a7': [(0, .12), (.48, .62), (.98, 1.12), (1.48, 1.62)], 'a9': [(.33, .92), (1.93, 2.37)], 'a10': [(0, .03)], 'a11': [(.96, 2.37), (3.08, 4.40)], 'a12': [(.12, 3.22)], 'a13': [(.18, 1.74)], 'a15': [(0, .03)]}
def drawn(n):
    """Which rendered frame each frame of shot n shows."""
    if n not in MOVE: return list(range(LEN[n]))
    out, last = [], None; mv = [f for f in range(LEN[n]) if any(a <= f / FPS <= b for a, b in MOVE[n])]
    for f in range(LEN[n]): last = f if f in mv else last; out.append(last if last is not None else mv[0])
    if n == 'a4': out = [f if f / FPS < 2.25 else min(q for q in mv if q / FPS >= 2.25) if f / FPS < 4.62 else min(q for q in mv if q / FPS >= 4.62) for f in out]
    return out
if __name__ == '__main__':
    n, a, b, st_ = sys.argv[1], *map(int, sys.argv[2:5]); out = sys.argv[5]; os.makedirs(out, exist_ok=True); W_ = int(os.environ.get('W', 720)); S = open_set(int(os.environ.get('SAMPLES', 26)), W_, W_ * 16 // 9, n); globals()[n + '_setup'](S); fr = [int(q) for q in os.environ['FR'].split(',')] if os.environ.get('FR') else sorted(set(drawn(n)))[a:b or None:st_ or 1]; sc = S['sc']
    plate = os.environ.get('PLATE'); bx = PATCH[n] if os.environ.get('PATCH') else BOX.get(n) if not plate else None
    if bx: sc.render.use_border = True; sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = bx
    for f in fr:
        p = os.path.join(out, f'{n}_{f:04d}.png')
        if os.path.exists(p): continue
        t0 = time.time(); sc.frame_set(f + 1); globals()[n](S, f, f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, f, round(time.time() - t0, 1), flush=True)
