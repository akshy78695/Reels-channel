"""Shots of the "Saans" reel. python shots.py SHOT FIRST LAST STEP OUTDIR  (frames count from 0 inside each shot, 24 a second)"""
import os, sys, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
try: import bpy
except ImportError: bpy = None
import numpy as np
if bpy: from mathutils import Vector, Matrix, Quaternion, Euler
B = 'mixamorig:'; FPS = 24
# name: (start, end) in seconds on the reel's clock
TL = [('s1', 0, 4.6), ('s2', 4.6, 9.5), ('s3', 9.5, 10.6), ('s4', 10.6, 12.1), ('s5', 12.1, 16.8), ('k1', 16.8, 18.8), ('k2', 18.8, 20.4), ('k3', 20.4, 24.3), ('s6', 24.3, 28.5), ('s7', 28.5, 32.6), ('s8', 32.6, 38.6), ('s9', 38.6, 42.3), ('s10', 42.3, 47.0), ('s11', 47.0, 49.7), ('s12', 49.7, 50.8), ('s13', 50.8, 52.9), ('s14', 52.9, 54.2), ('s15', 54.2, 59.0), ('s16', 59.0, 62.0), ('s17', 64.75, 65.3)]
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
            if 'low-poly' in o.name or 'bangles' in o.name and s.name == 'thing': continue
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
    bpy.ops.wm.open_mainfile(filepath=os.environ.get('MASTER', '/home/user/master.blend')); sc = bpy.context.scene
    import addon_utils; addon_utils.enable('cycles'); sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 20; c.caustics_reflective = False; c.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'; sc.render.fps = FPS
    key_nodes(sc); cd = D.cameras.new('cam'); co = link(D.objects.new('cam', cd)); sc.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .01
    S = dict(sc=sc, cam=co, ro=P('rohan'), th=P('thing'), ma=P('maa'))
    S['moon'] = light('SUN', 'moon', 5.0, (.50, .70, 1), (0, 0, 3), angle=math.radians(.7)); S['moon'].rotation_euler = Vector((1, .65, -.42)).to_track_quat('-Z', 'Y').to_euler()
    S['sky'] = light('AREA', 'sky', 26, (.32, .52, 1), (-2.12, .25, 1.56), shape='RECTANGLE', size=1.1, size_y=1.1); S['sky'].rotation_euler = (0, math.radians(-90), 0)
    S['bulbm'] = D.materials['bulbm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; S['bulb'] = light('POINT', 'bulbl', 0, (1, .56, .24), (1.16, 1.76, 1.83), shadow_soft_size=.034); S['bulbm'].default_value = 0
    S['fo'] = Follow([S['ro'], S['th']]) if shot not in ('s3', 's4', 's6', 's8', 's11', 's12', 's13', 's15', 's17') else None
    S['fan'] = [o for o in D.objects['ceiling_fan'].children_recursive if o.type == 'MESH']
    return S


def dust(n, box, seed=1, r=(.0004, .0011)):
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


# ------------------------------------------------------------------ the shots: setup(S) once, then frame(S, f, t)
def s1_setup(S):
    S['ma'].hide(); S['sc'].view_settings.exposure = .35; light('AREA', 'fill3', .8, (.5, .66, 1), (.3, .5, 1.6), (-.34, 1.4, .8), size=.4); light('AREA', 'fill', 1.5, (.45, .6, 1), (-1.0, .7, 1.9), (-.37, 1.4, .75), size=.8); light('AREA', 'rim', 1.6, (1, .55, .3), (1.5, 1.6, 1.4), (-.3, 1.4, .75), size=.3); S['m'] = dust(160, (-.9, .5, .9, 1.8, .8, 1.5))
def s1(S, f, t):
    r = S['ro']; u = sm(0, 4.6, t); p = lerp((-.335, 1.33, 1.60), (-.345, 1.37, 1.30), u); cam_set(S['cam'], Vector(p) + shake(t), lerp((-.315, 1.355, .7), (-.345, 1.385, .7), u), (.04, 1, 0), 42, (-.36, 1.40, .80), 2.0)
    strain = sm(.5, 4.3, t); tr = .06 * math.sin(t * 21) * strain
    r.ex(eye_opened_up=.45 + .30 * sm(2.2, 2.5, t), mouth_compression=.45 + .25 * strain + tr, mouth_depression=.35 + .35 * strain, cheek_volume_incr=.5 + .8 * strain, nose_dilatation=.4 * strain, eyebrows_inner_up=.55 + .4 * strain, eyebrows_up=.3 * sm(2.2, 2.5, t), neck_platysma=.5 * strain, eye_closure=max(math.exp(-((t - 1.55) / .055) ** 2), 0) * .95)
    y = 24 * sm(2.25, 2.40, t) - 30 * sm(3.1, 3.25, t) + 6 * sm(3.9, 4.05, t); r.gaze(y, 3 - 5 * sm(3.1, 3.25, t)); r.reset(); chest(r, 2.6 * sm(-.2, .5, t) + .5 * strain * math.sin(t * 19) + .7 * strain * math.sin(t * 7.3), 0, 7 * strain); spin(r, 'Head', 7 * sm(2.3, 3.0, t) - 11 * sm(3.15, 3.9, t) + .35 * strain * math.sin(t * 23)); S['fo'].go(); drift(S['m'], t)


def s2_setup(S): S['ma'].hide(); S['sc'].render.use_motion_blur = True; S['sc'].render.motion_blur_shutter = .4; S['m'] = dust(120, (-1.5, 1.6, -1.6, 1.6, .5, 2.4), r=(.0008, .0018)); S['ro'].gaze(0, 0); S['ro'].ex(eye_closure=1)
OFF = 3.40                                              # the light goes this many seconds into shot 2
def fan_angle(t):                                       # full speed until OFF, then slows down over 4 s
    w = 420.0; return w * t if t < OFF else w * OFF + w * 4.4 / 2 * (1 - (1 - min(1, (t - OFF) / 4.4)) ** 2)
def s2(S, f, t):
    u = sm(0, 4.9, t); cam_set(S['cam'], Vector(lerp((1.28, -2.18, 2.16), (.98, -1.86, 1.98), u)) + shake(t, .002), lerp((-.12, .95, .98), (-.10, 1.0, .86), u), (0, 0, 1), 19.5)
    on = 1.0 if t < OFF - .55 else (0 if t >= OFF else (1 if math.sin((t - OFF) * 47) > -.2 else .12)); after = .10 * math.exp(-(t - OFF) * 5) if t >= OFF else 0
    S['bulb'].data.energy = 17 * on; S['bulbm'].default_value = 110 * on + 40 * after; S['sc'].view_settings.exposure = .55 + .75 * sm(OFF, OFF + 1.0, t)
    for d in (-1, 0, 1): e = D.objects['ceiling_fan']; e.rotation_euler = (0, 0, math.radians(fan_angle(t + d / FPS))); e.keyframe_insert('rotation_euler', frame=f + 1 + d)
    r = S['ro']; r.reset(); chest(r, 1.8 * math.sin(t * 2 * math.pi / 3.1)); k = sm(.7, 1.7, t) - .35 * sm(2.2, 3.0, t); spin(r, 'LeftUpLeg', -13 * k, (1, 0, 0)); spin(r, 'LeftLeg', 24 * k, (1, 0, 0)); spin(r, 'Head', 14 * sm(.9, 2.0, t)); w = sm(OFF + .5, OFF + .62, t); r.ex(eye_closure=1 - w, eye_opened_up=.4 * w); S['fo'].go(); drift(S['m'], t)


def s3_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = 1.9; light('AREA', 'fanl', 3.0, (.45, .65, 1), (-1.6, .1, 1.7), (.1, .3, 2.25), size=.4); S['sc'].render.use_motion_blur = True; S['m'] = dust(70, (-.6, .8, -.5, .9, 1.2, 2.1))
def s3(S, f, t):
    T = t + 5.6                                         # carries on from the slowing fan in shot 2
    cam_set(S['cam'], Vector(lerp((-.05, .62, 1.05), (.0, .58, 1.12), t / 1.1)) + shake(t), (.10, .30, 2.3), (0, 1, .2), 30, roll=lerp((8,), (4,), t / 1.1)[0])
    for d in (-1, 0, 1): e = D.objects['ceiling_fan']; e.rotation_euler = (0, 0, math.radians(fan_angle(T + d / FPS))); e.keyframe_insert('rotation_euler', frame=f + 1 + d)
    drift(S['m'], t)


def s4_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = 1.75; light('AREA', 'low', 5, (.4, .6, 1), (-1.6, -.2, .16), (.3, .1, .12), size=.3); S['m'] = dust(500, (-.65, .75, -1.1, 1.0, .02, .33), r=(.0006, .0016)); D.materials['mote'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .25
def s4(S, f, t):
    u = sm(0, 1.6, t); cam_set(S['cam'], Vector(lerp((.05, -1.50, .10), (.05, -.95, .115), u)) + shake(t), (.05, .8, .24), (0, 0, 1), 24, (0, 0, .2), 3.0); drift(S['m'], t, ((0, .7, .15), .10 * math.sin(t * 2 * math.pi / 1.5 - .6)), 1.0)


def s5_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = .95; S['bulb'].data.energy = 13; S['bulbm'].default_value = 90; S['moon'].data.energy = 3.2; light('AREA', 'fill', 1.6, (.4, .55, 1), (-1.3, .3, 1.9), (0, 1.2, .7), size=1.0); S['m'] = dust(130, (-.9, .9, .6, 1.8, .8, 1.7)); S['ro'].ex(eye_opened_up=.4, eyebrows_inner_up=.4)
def s5(S, f, t):
    u = sm(-.6, 5.2, t); cam_set(S['cam'], Vector(lerp((.0, 1.02, 2.72), (.05, 1.24, 2.10), u)) + shake(t), lerp((0, 1.03, .6), (.05, 1.25, .6), u), (.0, 1, 0), 24, roll=-5 + 8 * u)
    r = S['ro']; r.reset(); k = sm(1.2, 2.7, t); chest(r, 1.2 * math.sin(t * 2.1), 13 * k, 2 * k); spin(r, 'LeftUpLeg', -10 * sm(1.6, 3.0, t), (1, 0, 0)); spin(r, 'LeftLeg', 17 * sm(1.6, 3.0, t), (1, 0, 0)); spin(r, 'Head', 26 * k); spin(r, 'Neck', 9 * k); r.gaze(14 * sm(1.0, 1.4, t), 0); r.ex(eye_closure=math.exp(-((t - 3.4) / .06) ** 2)); S['fo'].go(); drift(S['m'], t)


def s6_setup(S):
    S['ma'].hide(); S['sc'].view_settings.exposure = 1.95; th = S['th']; light('AREA', 'fill', .55, (.45, .62, 1), (1.25, 1.75, 1.15), (.48, 1.38, .74), size=.35); light('AREA', 'fill2', .22, (.7, .75, 1), (1.3, .9, .7), (.48, 1.35, .74), size=.4); th.ex(eye_closure=1.25)
    import stage_tools as st; S['st'] = st; S['lip'] = st.lips(th); S['ro'].rig.location.x += .46; S['ro'].mesh.modifiers['handmask'].show_render = False; S['ro'].mesh.modifiers['handmask'].show_viewport = False; bpy.context.view_layer.update()
def s6(S, f, t):
    L, out, up = S['lip']; side = Vector((0, 0, -1)); cam_set(S['cam'], L + out * lerp((.46,), (.41,), sm(0, 4.3, t))[0] - up * .05 + Vector((0, 0, .03)) + shake(t, .0008), L - up * .014, up, 118, L + out * .012, 4.0)
    r = S['ro']; r.reset(); k = 1 - sm(.35, 1.35, t); jit = Vector((0, .0009 * math.sin(t * 27), .0009 * math.sin(t * 33 + 1))); tip = L + up * .0125 + out * .0255 + Vector((0, .02, .15)) * k + jit
    fg = Vector((0, .05, -1)).normalized(); S['st'].point_finger(r, 'Left', tip, fg, palm=-out, pole=Vector((.1, .9, 1.5)))


def s7_setup(S): S['sc'].view_settings.exposure = 1.1; S['moon'].data.energy = 2.6; light('AREA', 'rim', .9, (.5, .68, 1), (.5, 1.9, 1.35), (-.36, 1.38, .8), size=.35); S['uf'] = light('AREA', 'uf', 0, (.4, .6, 1), (-1.5, 1.0, .10), (0, 1.3, .2), size=.25); S['m'] = dust(220, (-1.0, .3, .8, 1.8, .03, 1.2)); S['ro'].ex(eye_opened_up=.6, mouth_compression=.9, cheek_volume_incr=.9, eyebrows_inner_up=.8)
def s7(S, f, t):
    u = sm(1.25, 3.5, t); p = lerp((-1.32, 1.36, .90), (-1.22, 1.33, .135), u); q = lerp((-.36, 1.40, .80), (.0, 1.33, .185), u); cam_set(S['cam'], Vector(p) + shake(t), q, (0, 0, 1), 40, lerp((-.40, 1.4, .8), (-.02, 1.33, .19), u), 2.8)
    r = S['ro']; r.reset(); chest(r, 3.0 + .5 * math.sin(t * 15) * sm(0, 2, t), 0, 5); spin(r, 'Head', -5 * sm(.9, 1.5, t), (1, 0, 0)); r.ex(neck_platysma=.5 + .4 * math.sin(t * 8), eye_closure=math.exp(-((t - .75) / .06) ** 2)); S['fo'].go(); r.gaze(-12 * sm(1.0, 1.2, t), -20 * sm(1.0, 1.2, t) - 14 * sm(1.8, 2, t)); m = S['ma']; S['uf'].data.energy = 3.4 * sm(3.0, 3.9, t); b = sm(3.62, 3.74, t); m.ex(eye_closure=1 - b, eye_opened_up=.35 * b, eyebrows_inner_up=1); drift(S['m'], t, ((-.02, 1.3, .18), .05 * math.sin(t * 4.2)))


def s8_setup(S): S['sc'].view_settings.exposure = 1.4; S['uf'] = light('AREA', 'uf', 2.6, (.42, .62, 1), (-1.0, .75, .08), (0, 1.33, .2), size=.18); light('AREA', 'uf2', .45, (1, .6, .35), (-.5, 1.9, .10), (0, 1.33, .2), size=.15); S['m'] = dust(160, (-.7, .1, 1.0, 1.7, .03, .33), r=(.0003, .0008)); S['th'].hide(False)
def s8(S, f, t):
    u = sm(-1, 6.6, t); cam_set(S['cam'], Vector(lerp((-.70, 1.27, .125), (-.44, 1.30, .165), u)) + shake(t, .0012), lerp((0, 1.335, .185), (0, 1.35, .20), u), (0, .55, .85), 46, (-.035, 1.35, .2), 2.6)
    m = S['ma']; up_ = sm(2.75, 2.95, t) - sm(4.35, 4.5, t); trem = .10 * math.sin(t * 17) + .06 * math.sin(t * 29); m.gaze(-2 + 26 * up_, 2 + 3 * up_ + .6 * math.sin(t * 9)); bl = sum(math.exp(-((t - b) / .06) ** 2) for b in (1.0, 2.6, 5.5))
    m.ex(eye_closure=min(1, bl), eye_opened_up=.34 + .16 * up_, eyebrows_inner_up=1.1 + trem * .3, eyebrows_up=.3); m.reset(); spin(m, 'Spine2', .5 * math.sin(t * 13) + 1.6 * math.sin(t * 2.4), (0, 1, 0)); spin(m, 'Head', 1.2 * math.sin(t * 11) * .3 + 7 * up_ - 3 * sm(4.6, 5.6, t), (0, 1, 0)); drift(S['m'], t, ((-.05, 1.31, .18), .03 * math.sin(t * 4.2)))


def old_teeth(p, a=(.10, .055, .025), b_=(.62, .47, .27)):
    """Long-dead teeth: yellow-brown, uneven stains, dark gums."""
    o = next(k for k in p.kids if 'teeth' in k.name); m = o.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 130; n.inputs['Detail'].default_value = 5; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (*b_, 1); nt.links.new(n.outputs['Fac'], r.inputs[0])
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(src, x.inputs[6]); nt.links.new(r.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .22


def s9_setup(S): old_teeth(S['th']); S['ma'].hide(); S['sc'].view_settings.exposure = .55; S['moon'].data.energy = 2.6; light('AREA', 'key', .5, (.55, .72, 1), (-.75, .95, 1.35), (.40, 1.40, .75), size=.25); light('AREA', 'rim', .5, (.4, .6, 1), (.9, 1.85, 1.3), (.42, 1.40, .75), size=.2); S['m'] = dust(90, (-.2, .4, 1.1, 1.7, .75, 1.1), r=(.0003, .0008))
def s9(S, f, t):
    h = S['th']; h.reset(); a = 48 * sm(.55, .74, t) + 7 * sm(.74, 1.02, t) + 52 * sm(1.10, 1.30, t) + 8 * sm(1.3, 1.6, t) + 52 * sm(1.68, 2.15, t); jit = 1.6 * math.sin(t * 60) * (math.exp(-((t - .74) / .07) ** 2) + math.exp(-((t - 1.3) / .07) ** 2)); a = -(a + jit)
    lun = st = 0; h.rig.data.bones[B + 'Head'].inherit_scale = 'NONE'
    spin(h, 'Spine1', a * .05); spin(h, 'Spine2', a * .08); spin(h, 'Neck', a * .36); h.rig.pose.bones[B + 'Neck'].scale = (1, 1 + .55 * st, 1); bpy.context.view_layer.update(); spin(h, 'Head', a * .51)
    q = h.rig.pose.bones[B + 'Head']; ax = q.matrix.to_3x3() @ Vector((1, 0, 0)); spin(h, 'Head', -16 * st, ax)                          # chin comes up and forward as the mouth opens
    if t > 3.0: spin(h, 'Head', -9 * sm(3.0, 3.6, t), q.matrix.to_3x3() @ Vector((0, 0, 1)))                                               # slow tilt
    h.rig.location = S.setdefault('loc', h.rig.location.copy()) + Vector((-.20, .0, .05)) * lun
    op = sm(2.72, 2.80, t); smi = sm(2.95, 3.6, t); big = 0
    h.ex(eye_closure=1.2 * (1 - op), eye_opened_up=.85 * op, eyebrows_inner_up=.2 * op, mouth_corner_puller=1.2 * smi - .95 * big, mouth_retraction=.45 * smi - .45 * big, mouth_open=.08 * smi + 1.02 * big, cheek_inner_decr=.8, cheek_volume_decr=.6 + .4 * big, nose_dilatation=.5 * op); h.gaze(1.5 * math.sin(t * 3), 1)
    bpy.context.view_layer.update(); ey = (h.eye['L'].matrix_world.translation + h.eye['R'].matrix_world.translation) / 2 if t > .02 else Vector((.42, 1.45, .78)); w = sm(1.0, 2.4, t); tg = Vector((.42, 1.43, .765)).lerp(ey + Vector((0, -.055, 0)), w)
    c = lerp((-.335, 1.385, .895), (-.25, 1.41, .865), sm(0, 3.6, t)); cam_set(S['cam'], Vector(c) + shake(t, .0012), tg, (0, 1, .05), 47, ey if w > .5 else (.33, 1.4, .77), 2.8); S['fo'].go(); drift(S['m'], t)


# ------------------------------------------------------------------ the second half
def warm(S, on, ex=(.25, 1.0), k=1.0): S['bulb'].data.energy = 17 * on * k; S['bulbm'].default_value = 110 * on; S['sc'].view_settings.exposure = ex[0] if on > .3 else ex[1]


def flick(t, off): return 1.0 if t < off - .38 else (0 if t >= off else (1 if math.sin((t - off) * 53) > -.1 else .12))


def look_from(p): h = p.rig.matrix_world @ p.rig.pose.bones[B + 'Head'].matrix; return h.translation, h.to_3x3()


def k1_setup(S):
    S['ma'].hide(); S['m'] = dust(60, (-.4, .5, 1.2, 1.9, 1.7, 2.3)); m = D.materials.new('sec'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .02, .015, 1); me = D.meshes.new('sec'); me.from_pydata([(-.0016, 0, -.03), (.0016, 0, -.03), (.0011, 0, .122), (-.0011, 0, .122)], [], [(0, 1, 2, 3)]); me.materials.append(m); S['sec'] = link(D.objects.new('sec', me)); S['sec'].location = (.02, 1.915 - .0165, 2.02); light('AREA', 'dim', .8, (.45, .62, 1), (-.7, 1.0, 2.2), (.02, 1.9, 2.02), size=.3)
def k1(S, f, t):
    off = 1.5; warm(S, flick(t, off), (.15, 1.35)); s_ = min(t, off); n = math.floor(s_ / .5); a = -18 + 6 * (n - 1 + sm(0, .10, s_ - n * .5)) ; S['sec'].rotation_euler = (0, math.radians(a), 0)
    u = sm(-.3, 2.3, t); cam_set(S['cam'], Vector(lerp((-.20, 1.02, 1.80), (-.12, 1.22, 1.86), u)) + shake(t, .001), (.02, 1.92, 2.01), (0, 0, 1), 50, (.02, 1.915, 2.02), 2.8, roll=-4 + 3 * u); drift(S['m'], t)


def k2_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = .75; S['moon'].data.energy = 4; light('AREA', 'fill', .8, (.45, .6, 1), (.2, .8, 1.5), (-.37, 1.4, .8), size=.5); S['m'] = dust(120, (-.8, .3, 1.0, 1.8, .8, 1.3))
def k2(S, f, t):
    r = S['ro']; r.reset(); g = sm(.02, .16, t) - sm(.36, .46, t); h = sm(.10, .46, t); q = sm(.6, 1.6, t); chest(r, 5.5 * h + .4 * q * math.sin(t * 21), 0, 9 * h); spin(r, 'Head', -9 * g - 3 * h, (1, 0, 0)); spin(r, 'Head', 9 * sm(.7, 1.0, t))
    r.ex(mouth_open=.62 * g, mouth_compression=.75 * sm(.40, .52, t), cheek_volume_incr=1.0 * sm(.40, .56, t), mouth_depression=.7 * sm(.42, .56, t), nose_dilatation=.7 * h, eye_opened_up=.35 + .5 * sm(.02, .14, t), eyebrows_up=.7 * h, eyebrows_inner_up=.8 * h, neck_platysma=.8 * h, eye_closure=0); r.gaze(16 * sm(.72, .82, t), 0); S['fo'].go()
    cam_set(S['cam'], Vector(lerp((-.72, 1.12, 1.17), (-.68, 1.15, 1.11), sm(0, 1.6, t))) + shake(t, .0016), (-.365, 1.375, .80), (.35, .9, .1), 50, (-.37, 1.38, .85), 2.4); drift(S['m'], t)


def k3_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = .85; S['moon'].data.energy = 3.4; light('AREA', 'fill', 1.0, (.45, .6, 1), (.2, .7, 1.5), (.4, 1.4, .8), size=.4); S['m'] = dust(150, (-.7, .9, .9, 1.8, .75, 1.3)); import stage_tools as st; S['st'] = st; S['ro'].ex(mouth_compression=.8, cheek_volume_incr=1.0, eye_opened_up=.6, eyebrows_inner_up=.9)
def k3(S, f, t):
    r = S['ro']; r.reset(); k = sm(.1, .8, t); chest(r, 5 + .5 * math.sin(t * 18), 9 * sm(2.6, 3.8, t), 7); spin(r, 'Head', 30 * k); spin(r, 'Neck', 8 * k); r.gaze(18 * k, 0); r.ex(eye_closure=math.exp(-((t - 1.35) / .06) ** 2)); S['fo'].go()
    if t > 2.35:
        u = sm(2.45, 3.9, t); jit = Vector((0, .0012 * math.sin(t * 27), .0012 * math.sin(t * 33 + 1))); S['st'].point_finger(r, 'Left', Vector(lerp((-.10, 1.02, .80), (.20, 1.30, .93), u)) + jit, Vector((.75, .62, -.05)).normalized(), palm=Vector((.1, -.2, -1)), pole=Vector((.1, .7, .7)))
    u = sm(-.2, 4.0, t); fo = lerp((-.36, 1.38, .84), (.36, 1.36, .82), sm(1.25, 1.85, t)); cam_set(S['cam'], Vector(lerp((-.80, 1.13, 1.10), (-.46, 1.15, 1.07), u)) + shake(t, .0014), lerp((.04, 1.33, .745), (.21, 1.35, .775), u), (0, .15, 1), 34, fo, 2.0); drift(S['m'], t)


def prone(p, tilt):
    M = Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(math.radians(180), 4, 'Y') @ Matrix.Rotation(math.radians(-90), 4, 'X'); p.rig.rotation_mode = 'QUATERNION'; p.rig.rotation_quaternion = M.to_quaternion()
    for b in p.rig.pose.bones: b.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def fall(tag, on=True):
    for o in D.objects:
        if '_fall_' + tag in o.name: o.hide_render = not on


def bangles(S, on):
    for o in S['th'].kids:
        if 'bangles' in o.name: o.hide_render = not on


def crawl(S, roll=18, chin=-30, yaw=0):
    """She is over him on her hands, face down, mouth to mouth."""
    import stage_tools as st; S['st'] = st; h = S['th']; h.mesh.modifiers['handmask'].show_render = False; bangles(S, True); prone(h, 24); st.rot(h, 'Neck', (1, 0, 0), chin * .5); st.rot(h, 'Head', (1, 0, 0), chin * .5); hm = h.rig.pose.bones[B + 'Head']; st.rot(h, 'Head', tuple(hm.matrix.to_3x3() @ Vector((0, 0, 1))), roll); st.rot(h, 'Head', tuple(hm.matrix.to_3x3() @ Vector((0, 1, 0))), yaw)
    for b in h.rig.pose.bones: h.base[b.name] = b.matrix_basis.copy()


def s10_setup(S):
    S['ma'].hide(); S['sc'].view_settings.exposure = .75; S['moon'].data.energy = 2.4; light('AREA', 'rim', 1.1, (.5, .68, 1), (.55, 1.75, 1.25), (-.36, 1.38, .9), size=.3); light('AREA', 'near', .35, (.5, .65, 1), (-1.2, 1.0, 1.0), (-.36, 1.4, .9), size=.3); S['m'] = dust(120, (-.8, .3, 1.1, 1.7, .75, 1.25), r=(.0003, .0009)); old_teeth(S['th']); r = S['ro']; r.reset(); S['fo'] = Follow([r]); chest(r, 5, 0, 7); crawl(S, 14, -30, float(os.environ.get('YAW', 38))); r.ex(mouth_compression=.9, cheek_volume_incr=1.1, eye_opened_up=.75, eyebrows_inner_up=1, neck_platysma=1); S['th'].ex(eye_opened_up=.8, mouth_open=.55, cheek_inner_decr=.8, cheek_volume_decr=.8)
    S['lr'] = S['st'].lips(r)[0]; S['lt'] = S['st'].lips(S['th'])[0]; S['l0'] = S['th'].rig.location.copy(); fall('down_R')
def s10(S, f, t):
    r, h = S['ro'], S['th']; r.reset(); q = sm(1.5, 4.7, t); chest(r, 5 + (.4 + .9 * q) * math.sin(t * 17), 0, 7 + 3 * q); spin(r, 'Head', .5 * q * math.sin(t * 29)); bl = math.exp(-((t - .5) / .05) ** 2) + math.exp(-((t - 2.9) / .05) ** 2); r.ex(eye_closure=min(1, bl) + .0, mouth_compression=.9 + .1 * math.sin(t * 25) * q); r.gaze(-17 - 4 * q, 6 * q)
    d = sm(.1, 3.35, t); st_ = .5 * (1 - math.cos(min(1, d) * math.pi * 6)) * .006 * (1 - d); gap = .20 * (1 - d) ** 1.15 + .050; h.reset(); h.rig.location = S['l0'] + (S['lr'] - S['lt']) + Vector((0, .03 * (1 - d), gap + st_)); bpy.context.view_layer.update(); sn = sm(3.4, 3.6, t)
    ax = h.rig.pose.bones[B + 'Head'].matrix.to_3x3() @ Vector((0, 0, 1)); spin(h, 'Head', 9 * math.sin(max(0, t - 3.5) * 2.2) * sn, ax); h.ex(mouth_open=.30 + .35 * d, nose_dilatation=.5 + .5 * math.sin(t * 9) * sn)
    st = S['st']
    for sd, x in (('Left', -.02), ('Right', -.72)): st.reach(h, sd, (x, 1.06, .665), (x * 1.6 + .35, .9, 1.2), palm=(0, 0, -1), fingers=(.12 if sd == 'Left' else -.12, 1, -.12))
    S['fo'].go(empty_side); L = S['lr']; cam_set(S['cam'], Vector(lerp((-1.10, 1.24, .955), (-.98, 1.29, .925), sm(0, 4.7, t))) + shake(t, .0012), L + Vector((.0, -.01, .055 - .02 * d)), (0, 0, 1), 58, L + Vector((-.02, 0, .02)), 3.2); drift(S['m'], t)


def s11_setup(S): s8_setup(S); old_teeth(S['ma'], (.42, .36, .28), (.72, .66, .56)); S['th'].hide(); import stage_tools as st; S['st'] = st; S['lip'] = st.lips(S['ma'])
def s11(S, f, t):
    m = S['ma']; m.reset(); L_, out, up = S['lip']; side = up.cross(out).normalized(); d = sm(.35, 1.15, t); inh = sm(1.65, 1.85, t) - .55 * sm(2.45, 2.7, t); k = sm(1.6, 2.4, t)
    fg = (-side + up * (.06 - .5 * d)).normalized(); tg = L_ + out * (.036 + .035 * math.sin(math.pi * min(1, d))) - up * (.030 + .135 * d) - fg * .088 + side * .02 * d; S['st'].reach(m, 'Left', tg, L_ + out * .30 - up * .5 + side * .2, palm=-out, fingers=fg)
    spin(m, 'Spine2', 3.2 * k + .4 * math.sin(t * 13), (0, 1, 0)); hx = tuple(m.rig.pose.bones[B + 'Head'].matrix.to_3x3() @ Vector((1, 0, 0))); spin(m, 'Head', -10 * k, hx); bl = math.exp(-((t - .9) / .06) ** 2)
    m.ex(eye_closure=min(1, bl + .55 * sm(1.3, 1.6, t) - .55 * sm(1.7, 1.8, t)), eye_opened_up=.30 + .25 * k, eyebrows_inner_up=1.2, mouth_open=.10 * d + .48 * inh, nose_dilatation=.9 * inh, neck_platysma=1.0 * inh, mouth_depression=.35 * d * (1 - inh)); m.gaze(18 * sm(.2, .4, t) - 16 * sm(2.35, 2.45, t), 3)
    u = sm(-.3, 2.8, t); cam_set(S['cam'], Vector(lerp((-.50, 1.27, .150), (-.39, 1.30, .175), u)) + shake(t, .0014), lerp((0, 1.33, .190), (0, 1.335, .195), u), (0, .55, .85), 46, (-.035, 1.34, .2), 2.6); drift(S['m'], t, ((-.05, 1.31, .18), -.10 * inh))


def pov(S, dist=.36):
    """His eyes: she hangs right above, hair all round."""
    S['ma'].hide(); S['ro'].hide(); D.objects['chadar'].hide_render = True; old_teeth(S['th']); crawl(S, 0, -22); fall('down'); h = S['th']; S['lt'], S['ot'], S['ut'] = S['st'].lips(h); S['l0'] = h.rig.location.copy(); S['c'] = Vector((-.36, 1.40, .80)); S['m'] = dust(60, (-.6, .0, 1.1, 1.7, .85, 1.2), r=(.0003, .0008)); S['ds'] = dist


def s12_setup(S): pov(S); S['sc'].view_settings.exposure = 1.1; S['moon'].data.energy = 2.0; light('AREA', 'key', .35, (.55, .72, 1), (-.85, 1.1, .95), (-.36, 1.40, 1.15), size=.2); light('AREA', 'rim', .8, (.4, .6, 1), (.5, 1.8, 1.5), (-.36, 1.4, 1.2), size=.25)
def s12(S, f, t):
    h = S['th']; h.reset(); j = sm(.30, .37, t); g = sm(.78, 1.02, t); h.rig.location = S['l0'] + S['c'] - S['lt'] - S['ot'] * S['ds'] + Vector((.75 * g, -.10 * g, -.02 * j + .10 * g)); bpy.context.view_layer.update(); hb = h.rig.pose.bones[B + 'Head'].matrix.to_3x3(); spin(h, 'Head', 38 * j + 2 * math.sin(t * 50) * math.exp(-((t - .4) / .08) ** 2), tuple(hb @ Vector((0, 0, 1)))); spin(h, 'Head', 26 * sm(.42, .50, t), tuple(hb @ Vector((0, 1, 0))))
    h.ex(eye_opened_up=.75 + .25 * j, mouth_open=.62 - .55 * sm(.30, .36, t) + .25 * sm(.5, .7, t), cheek_inner_decr=.8, cheek_volume_decr=.8, eyebrows_down=.6 * j); cam_set(S['cam'], S['c'] + shake(t, .002), S['c'] - S['ot'] * 1.0 + S['ut'] * .055, S['ut'], 34, S['c'] - S['ot'] * (S['ds'] - .02), 3.2); drift(S['m'], t)


def s13_setup(S):
    S['ma'].hide(); S['ro'].hide(); S['sc'].view_settings.exposure = 1.15; import stage_tools as st; S['st'] = st; h = S['th']; old_teeth(h); fall('inv'); M = Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Rotation(math.radians(180), 4, 'Y'); h.rig.rotation_mode = 'QUATERNION'; h.rig.rotation_quaternion = M.to_quaternion()
    for b in h.rig.pose.bones: b.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    for sd, k in (('Left', 1), ('Right', -1)): st.aim(h, sd + 'Arm', (k * .5, .1, -1))
    for b in h.rig.pose.bones: h.base[b.name] = b.matrix_basis.copy()
    me = D.meshes.new('under'); me.from_pydata([(-.772, -.10, .297), (.772, -.10, .297), (.772, 1.83, .297), (-.772, 1.83, .297)], [], [(0, 3, 2, 1)]); me.materials.append(D.materials['plyd']); link(D.objects.new('under', me))      # the bed's underside, so her clothes never show through it
    S['lt'], S['ot'], S['ut'] = st.lips(h); S['l0'] = h.rig.location.copy(); light('AREA', 'uf', 1.1, (.5, .68, 1), (.1, .55, .10), (-.8, 1.0, .16), size=.12); light('AREA', 'back', 5, (.4, .6, 1), (-1.75, 1.2, .5), (-.85, 1.0, .1), size=.4); S['m'] = dust(200, (-1.0, .4, .5, 1.5, .02, .30), r=(.0003, .0009))
def s13(S, f, t):
    h = S['th']; h.reset(); dr = sm(.42, .60, t); sw = math.exp(-max(0, t - .6) * 3.2) * math.sin(max(0, t - .6) * 13); sl = sm(1.05, 1.95, t) * .16 + sm(1.92, 2.1, t) * .16; h.rig.location = S['l0'] + Vector((-.93 + sl, 1.0, .155)) - S['lt'] + Vector((0, 0, .50 * (1 - dr) + .012 * sw)); bpy.context.view_layer.update(); hb = h.rig.pose.bones[B + 'Head'].matrix.to_3x3()
    spin(h, 'Head', 7 * sw + 24 * sm(1.0, 1.5, t), tuple(hb @ Vector((0, 0, 1)))); smi = sm(.85, 1.35, t); big = sm(1.6, 2.0, t); h.ex(eye_opened_up=.7 + .3 * big, mouth_corner_puller=1.15 * smi - .5 * big, mouth_retraction=.4 * smi, mouth_open=.10 * smi + .75 * big, cheek_inner_decr=.8, cheek_volume_decr=.7)
    cam_set(S['cam'], Vector(lerp((-.10, .93, .145), (-.17, .95, .150), sm(0, 2.1, t))) + shake(t, .0014), (-.90, 1.0, .165), (0, 0, 1), 40, (-.86 + sl, 1.0, .155), 3.0); drift(S['m'], t)


def empty_side(b):
    """The half of the bed where she lay is flat now."""
    d = np.zeros_like(b); k = np.array([sm(-.06, .16, x) for x in b[:, 0]]) * (np.abs(b[:, 0]) < .80) * (b[:, 1] > -.12); fl = .592 + .006 * np.sin(b[:, 0] * 31 + b[:, 1] * 17) + .005 * np.sin(b[:, 1] * 41 - b[:, 0] * 9); d[:, 2] = np.minimum(0, fl - b[:, 2]) * k; return d


def sit(S, a=1.0):
    """Half sitting, leaning back on his arms."""
    r = S['ro']; r.reset(); spin(r, 'Spine', 34 * a, (1, 0, 0)); spin(r, 'Spine1', 12 * a, (1, 0, 0)); spin(r, 'Neck', -10 * a, (1, 0, 0))


def s14_setup(S): S['ma'].hide(); S['th'].hide(); [setattr(o, 'hide_render', True) for o in S['th'].kids]; S['ro'].mesh.modifiers['handmask'].show_render = False; S['m'] = dust(120, (-1.5, 1.6, -1.6, 1.6, .5, 2.4), r=(.0008, .0018)); S['ro'].ex(eye_opened_up=.8, eyebrows_inner_up=.8, mouth_open=.25)
def s14(S, f, t):
    on = 0 if t < .10 else (1 if t > .42 or math.sin(t * 61) > .1 else .1); warm(S, on, (.6, 1.2)); u = sm(0, 1.4, t); cam_set(S['cam'], Vector(lerp((.95, -1.80, 1.95), (.88, -1.70, 1.90), u)) + shake(t, .002), (-.10, 1.0, .84), (0, 0, 1), 21); a = .92 + .08 * sm(.2, .9, t); sit(S, a); r = S['ro']; spin(r, 'Head', 34 * sm(.45, .85, t), tuple(r.rig.pose.bones[B + 'Head'].matrix.to_3x3() @ Vector((0, 1, 0)))); S['fo'].go(empty_side); fan_turn(S, 40 + 30 * t); drift(S['m'], t)


def s15_setup(S):
    S['ma'].hide(); S['th'].hide(); [setattr(o, 'hide_render', True) for o in S['th'].kids]; warm(S, 1, (.15, 1)); S['moon'].data.energy = 1.5; light('AREA', 'fill', .7, (1, .72, .45), (.7, .8, 1.5), (1.2, 1.4, .5), size=.5); import stage_tools as st; S['st'] = st; ph = D.objects['phone']; bpy.context.view_layer.update(); S['ph'] = ph; S['p0'] = ph.location.copy(); zt = max((ph.matrix_world @ Vector(c)).z for c in ph.bound_box); c = sum(((ph.matrix_world @ Vector(c)) for c in ph.bound_box), Vector()) / 8; S['z'] = zt; S['pc'] = Vector((c.x, c.y, zt)); w, h = .067, .1455
    me = D.meshes.new('scr'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(l, 'uv', q) for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1)))]; m = D.materials.new('scr'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; S['tx'] = nt.nodes.new('ShaderNodeTexImage'); nt.links.new(S['tx'].outputs[0], b.inputs['Emission Color']); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .12; S['em'] = b.inputs['Emission Strength']; S['em'].default_value = 1.3; me.materials.append(m); S['scr'] = link(D.objects.new('scr', me)); S['im'] = {n: D.images.load(os.path.join(HERE, 'gen', n + '.png')) for n in ['ring0', 'ring1'] + [f'call{i}' for i in range(5)]}
    r = S['ro']; r.mesh.modifiers['handmask'].show_render = False; r.rig.location += Vector((1.12, -.42, .10)); D.objects['chadar'].hide_render = False; S['fo'] = None; S['pl'] = light('AREA', 'plight', .10, (.5, .75, 1), S['pc'] + Vector((0, 0, .02)), S['pc'] + Vector((0, 0, 1)), size=.06)
def s15(S, f, t):
    ans = 1.12; ring = t < ans and (t % 1.3) < .95; j = Vector((.0011 * math.sin(t * 190), .0009 * math.sin(t * 151 + 1), 0)) if ring else Vector((0, 0, 0)); rz = math.radians(4 + (3.0 * (t % 1.3) if t < ans else 3.4) + (.4 * math.sin(t * 170) if ring else 0)); S['ph'].location = S['p0'] + j; S['ph'].rotation_euler = (0, 0, rz); S['scr'].location = S['pc'] + j + Vector((0, 0, .0006)); S['scr'].rotation_euler = (0, 0, rz)
    S['tx'].image = S['im'][f'ring{int(t * 3) % 2}'] if t < ans else S['im'][f'call{min(4, int(t - ans))}']; gr = S['pc'] + Matrix.Rotation(rz, 3, 'Z') @ Vector((.0158, -.0475, 0))
    r = S['ro']; r.reset(); k = 1 - sm(.35, 1.02, t) + sm(1.25, 1.9, t); tip = gr + Vector((-.16, -.13, .13)) * k + Vector((.015, .018, .004))
    S['st'].point_finger(r, 'Left', tip, Vector((.62, .62, -.42)).normalized(), palm=Vector((.25, .25, -1)), pole=Vector((.5, .5, 1.3))) if t < 2.1 else r.hide()
    u = sm(-.4, 4.9, t); cam_set(S['cam'], S['pc'] + Vector(lerp((.10, -.27, .30), (.045, -.20, .235), u)) + shake(t, .0012), S['pc'] + Vector((0, .012, 0)), (0, 1, .3), 42, S['pc'] + Vector((0, .01, 0)), 3.6, roll=5 - 3 * u)


def s16_setup(S): s14_setup(S); S['moon'].data.energy = 1.6; light('AREA', 'fill', .5, (1, .66, .40), (.5, .6, 1.5), (-.36, 1.25, 1.1), size=.4); S['m'] = dust(90, (-.8, .3, .7, 1.7, .9, 1.5))
def s16(S, f, t):
    off = 2.78; warm(S, flick(t, off), (.35, .55), .9); sit(S, 1.0); r = S['ro']; h = r.rig.pose.bones[B + 'Head']; dn = sm(1.15, 1.95, t); M3 = h.matrix.to_3x3(); chest_ = .8 * math.sin(t * 7); spin(r, 'Head', 14 - 30 * dn, tuple(M3 @ Vector((0, 1, 0)))); spin(r, 'Head', 12 * dn + chest_ * .3, tuple(M3 @ Vector((1, 0, 0)))); r.gaze(10 - 34 * sm(.95, 1.15, t), -14 * sm(.95, 1.15, t)); bl = math.exp(-((t - .5) / .06) ** 2)
    r.ex(eye_closure=min(1, bl), eye_opened_up=.35 + .55 * sm(.8, 1.3, t), eyebrows_inner_up=.6 + .5 * dn, eyebrows_up=.3 * dn, mouth_open=.10 + .16 * sm(.9, 1.4, t) + .03 * math.sin(t * 9), mouth_depression=.4 * dn); S['fo'].go(empty_side); c, _ = look_from(r); c = c + Vector((0, -.09, .08)); S.setdefault('hc', c.copy()); c = S['hc']; u = sm(-.4, 3.2, t)
    cam_set(S['cam'], c + Vector(lerp((-.16, -.66, .06), (-.12, -.52, .03), u)) + shake(t, .0016), c + Vector((0, 0, .012)), (0, 0, 1), 46, c + Vector((0, -.03, 0)), 2.4); drift(S['m'], t)


def s17_setup(S): pov(S, .42); S['sc'].view_settings.exposure = .75; S['moon'].data.energy = 1.0; light('AREA', 'key', 1.5, (.80, .88, 1), (-.55, 1.02, .86), (-.36, 1.40, 1.15), size=.10); light('AREA', 'rim', 1.2, (.4, .6, 1), (.5, 1.8, 1.5), (-.36, 1.4, 1.2), size=.25)
def s17(S, f, t):
    h = S['th']; h.reset(); g = sm(-.05, .42, t); n = h.rig.pose.bones[B + 'Neck']; h.rig.data.bones[B + 'Head'].inherit_scale = 'NONE'; h.rig.location = S['l0'] + S['c'] - S['lt'] - S['ot'] * (S['ds'] - .19 * g) + Vector((.012 * math.sin(t * 80), .010 * math.sin(t * 67), 0)); bpy.context.view_layer.update(); hb = h.rig.pose.bones[B + 'Head'].matrix.to_3x3(); spin(h, 'Head', -12 * g, tuple(hb @ Vector((1, 0, 0)))); spin(h, 'Head', 9 + 4 * math.sin(t * 60), tuple(hb @ Vector((0, 0, 1))))
    h.ex(eye_opened_up=1.05, mouth_open=.72 + .36 * g, cheek_inner_decr=.8, cheek_volume_decr=1.0, nose_dilatation=.6, eyebrows_down=.5); cam_set(S['cam'], S['c'], S['c'] - S['ot'] * 1.0 + S['ut'] * .045, S['ut'], 30, S['c'] - S['ot'] * (S['ds'] - .19 * g - .02), 4.0); drift(S['m'], t)


def main():
    shot, a, b, st, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; w = int(os.environ.get('W', 720)); S = open_set(int(os.environ.get('SAMPLES', 40)), w, w * 16 // 9, shot); g = globals(); g[shot + '_setup'](S); os.makedirs(out, exist_ok=True); frames = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else range(a, min(b, LEN[shot]), st)
    for f in frames:
        t0 = time.time(); S['sc'].frame_set(f + 1); S['sc'].cycles.seed = f; g[shot](S, f, f / FPS); bpy.context.view_layer.update(); S['sc'].render.filepath = os.path.join(out, f'{shot}_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FRAME', shot, f, round(time.time() - t0, 1), flush=True)


if __name__ == '__main__': main()
