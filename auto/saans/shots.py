"""Shots of the "Saans" test. python shots.py SHOT FIRST LAST STEP OUTDIR  (frames count from 0 inside each shot, 24 a second)"""
import os, sys, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
try: import bpy
except ImportError: bpy = None
import numpy as np
if bpy: from mathutils import Vector, Matrix, Quaternion, Euler
B = 'mixamorig:'; FPS = 24
# name: (start, end) in seconds on the reel's clock
TL = [('s1', 0, 4.6), ('s2', 4.6, 9.5), ('s3', 9.5, 10.6), ('s4', 10.6, 12.1), ('s5', 12.1, 16.8), ('s6', 16.8, 21.1), ('s7', 21.1, 25.2), ('s8', 25.2, 31.2), ('s9', 31.2, 35.8)]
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


def open_set(samples, w, h):
    bpy.ops.wm.open_mainfile(filepath=os.environ.get('MASTER', '/home/user/master.blend')); sc = bpy.context.scene
    import addon_utils; addon_utils.enable('cycles'); sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 20; c.caustics_reflective = False; c.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'; sc.render.fps = FPS
    key_nodes(sc); cd = D.cameras.new('cam'); co = link(D.objects.new('cam', cd)); sc.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .01
    S = dict(sc=sc, cam=co, ro=P('rohan'), th=P('thing'), ma=P('maa'))
    S['moon'] = light('SUN', 'moon', 5.0, (.50, .70, 1), (0, 0, 3), angle=math.radians(.7)); S['moon'].rotation_euler = Vector((1, .65, -.42)).to_track_quat('-Z', 'Y').to_euler()
    S['sky'] = light('AREA', 'sky', 26, (.32, .52, 1), (-2.12, .25, 1.56), shape='RECTANGLE', size=1.1, size_y=1.1); S['sky'].rotation_euler = (0, math.radians(-90), 0)
    S['bulbm'] = D.materials['bulbm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; S['bulb'] = light('POINT', 'bulbl', 0, (1, .56, .24), (1.16, 1.76, 1.83), shadow_soft_size=.034); S['bulbm'].default_value = 0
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


def fan_turn(S, deg):
    e = D.objects['ceiling_fan']; e.rotation_euler = (0, 0, math.radians(deg))


# ------------------------------------------------------------------ the shots: setup(S) once, then frame(S, f, t)
def s1_setup(S):
    S['ma'].hide(); light('AREA', 'fill', 1.5, (.45, .6, 1), (-1.0, .7, 1.9), (-.37, 1.4, .75), size=.8); light('AREA', 'rim', 1.6, (1, .55, .3), (1.5, 1.6, 1.4), (-.3, 1.4, .75), size=.3); S['m'] = dust(160, (-.9, .5, .9, 1.8, .8, 1.5))
def s1(S, f, t):
    r = S['ro']; u = sm(0, 4.6, t); p = lerp((-.335, 1.33, 1.60), (-.345, 1.37, 1.30), u); cam_set(S['cam'], Vector(p) + shake(t), lerp((-.315, 1.355, .7), (-.345, 1.385, .7), u), (.04, 1, 0), 42, (-.36, 1.40, .80), 2.0)
    strain = sm(.5, 4.3, t); tr = .06 * math.sin(t * 21) * strain
    r.ex(eye_opened_up=.75 + .35 * sm(2.2, 2.5, t), mouth_compression=.45 + .25 * strain + tr, mouth_depression=.35 + .35 * strain, cheek_volume_incr=.5 + .8 * strain, nose_dilatation=.4 * strain, eyebrows_inner_up=.55 + .4 * strain, eyebrows_up=.3 * sm(2.2, 2.5, t), neck_platysma=.5 * strain, eye_closure=max(math.exp(-((t - 1.55) / .055) ** 2), 0) * .95)
    y = 24 * sm(2.25, 2.40, t) - 30 * sm(3.1, 3.25, t) + 6 * sm(3.9, 4.05, t); r.gaze(y, 3 - 5 * sm(3.1, 3.25, t)); r.reset(); spin(r, 'Head', 3 * sm(2.3, 3.0, t) - 2 * sm(3.2, 3.9, t)); drift(S['m'], t)


def s2_setup(S): S['ma'].hide(); S['sc'].render.use_motion_blur = True; S['sc'].render.motion_blur_shutter = .4; S['m'] = dust(120, (-1.5, 1.6, -1.6, 1.6, .5, 2.4), r=(.0008, .0018)); S['ro'].gaze(0, 0); S['ro'].ex(eye_closure=1)
OFF = 3.40                                              # the light goes this many seconds into shot 2
def fan_angle(t):                                       # full speed until OFF, then slows down over 4 s
    w = 420.0; return w * t if t < OFF else w * OFF + w * 4.4 / 2 * (1 - (1 - min(1, (t - OFF) / 4.4)) ** 2)
def s2(S, f, t):
    u = sm(0, 4.9, t); cam_set(S['cam'], Vector(lerp((1.28, -2.18, 2.16), (.98, -1.86, 1.98), u)) + shake(t, .002), lerp((-.12, .95, .98), (-.10, 1.0, .86), u), (0, 0, 1), 19.5)
    on = 1.0 if t < OFF - .55 else (0 if t >= OFF else (1 if math.sin((t - OFF) * 47) > -.2 else .12)); after = .10 * math.exp(-(t - OFF) * 5) if t >= OFF else 0
    S['bulb'].data.energy = 17 * on; S['bulbm'].default_value = 110 * on + 40 * after; S['sc'].view_settings.exposure = .25 + .75 * sm(OFF, OFF + 1.0, t)
    for d in (-1, 0, 1): e = D.objects['ceiling_fan']; e.rotation_euler = (0, 0, math.radians(fan_angle(t + d / FPS))); e.keyframe_insert('rotation_euler', frame=f + 1 + d)
    drift(S['m'], t)


def s3_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = 1.9; light('AREA', 'fanl', 3.0, (.45, .65, 1), (-1.6, .1, 1.7), (.1, .3, 2.25), size=.4); S['sc'].render.use_motion_blur = True; S['m'] = dust(70, (-.6, .8, -.5, .9, 1.2, 2.1))
def s3(S, f, t):
    T = t + 5.6                                         # carries on from the slowing fan in shot 2
    cam_set(S['cam'], Vector(lerp((-.05, .62, 1.05), (.0, .58, 1.12), t / 1.1)) + shake(t), (.10, .30, 2.3), (0, 1, .2), 30, roll=lerp((8,), (4,), t / 1.1)[0])
    for d in (-1, 0, 1): e = D.objects['ceiling_fan']; e.rotation_euler = (0, 0, math.radians(fan_angle(T + d / FPS))); e.keyframe_insert('rotation_euler', frame=f + 1 + d)
    drift(S['m'], t)


def s4_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = 1.75; light('AREA', 'low', 5, (.4, .6, 1), (-1.6, -.2, .16), (.3, .1, .12), size=.3); S['m'] = dust(500, (-.65, .75, -1.1, 1.0, .02, .33), r=(.0006, .0016)); D.materials['mote'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .25
def s4(S, f, t):
    u = sm(0, 1.6, t); cam_set(S['cam'], Vector(lerp((.05, -1.50, .10), (.05, -.95, .115), u)) + shake(t), (.05, .8, .24), (0, 0, 1), 24, (0, 0, .2), 3.0); drift(S['m'], t, ((0, .7, .15), .10 * math.sin(t * 2 * math.pi / 1.5 - .6)), 1.0)


def s5_setup(S): S['ma'].hide(); S['sc'].view_settings.exposure = .9; light('AREA', 'fill', 3.0, (.4, .55, 1), (-1.3, .3, 1.9), (0, 1.2, .7), size=1.0); S['m'] = dust(130, (-.9, .9, .6, 1.8, .8, 1.7)); S['ro'].ex(eye_opened_up=.4, eyebrows_inner_up=.4)
def s5(S, f, t):
    u = sm(-.6, 5.2, t); cam_set(S['cam'], Vector(lerp((.0, 1.02, 2.72), (.05, 1.24, 2.10), u)) + shake(t), lerp((0, 1.03, .6), (.05, 1.25, .6), u), (.0, 1, 0), 24, roll=-5 + 8 * u)
    r = S['ro']; r.reset(); spin(r, 'Head', 34 * sm(1.4, 2.6, t)); spin(r, 'Neck', 12 * sm(1.4, 2.6, t)); r.gaze(14 * sm(1.1, 1.5, t), 0); r.ex(eye_closure=math.exp(-((t - 3.4) / .06) ** 2)); drift(S['m'], t)


def s6_setup(S):
    S['ma'].hide(); S['sc'].view_settings.exposure = 1.95; th = S['th']; light('AREA', 'fill', .55, (.45, .62, 1), (1.25, 1.75, 1.15), (.48, 1.38, .74), size=.35); light('AREA', 'fill2', .22, (.7, .75, 1), (1.3, .9, .7), (.48, 1.35, .74), size=.4); th.ex(eye_closure=1.25)
    import stage_tools as st; S['st'] = st; S['lip'] = st.lips(th); S['ro'].rig.location.x += .46; S['ro'].mesh.modifiers['handmask'].show_render = False; S['ro'].mesh.modifiers['handmask'].show_viewport = False; bpy.context.view_layer.update()
def s6(S, f, t):
    L, out, up = S['lip']; side = Vector((0, 0, -1)); cam_set(S['cam'], L + out * lerp((.46,), (.41,), sm(0, 4.3, t))[0] - up * .05 + Vector((0, 0, .03)) + shake(t, .0008), L - up * .014, up, 118, L + out * .012, 4.0)
    r = S['ro']; r.reset(); k = 1 - sm(.35, 1.35, t); jit = Vector((0, .0009 * math.sin(t * 27), .0009 * math.sin(t * 33 + 1))); tip = L + up * .0125 + out * .0255 + Vector((0, .02, .15)) * k + jit
    fg = Vector((0, .05, -1)).normalized(); S['st'].point_finger(r, 'Left', tip, fg, palm=-out, pole=Vector((.1, .9, 1.5)))


def s7_setup(S): S['sc'].view_settings.exposure = 1.2; S['uf'] = light('AREA', 'uf', 0, (.4, .6, 1), (-1.5, 1.0, .10), (0, 1.3, .2), size=.25); S['m'] = dust(220, (-1.0, .3, .8, 1.8, .03, 1.2)); S['ro'].ex(eye_opened_up=.9, mouth_compression=.9, cheek_volume_incr=.9, eyebrows_inner_up=.8)
def s7(S, f, t):
    u = sm(1.25, 3.5, t); p = lerp((-1.32, 1.36, .90), (-1.22, 1.33, .135), u); q = lerp((-.36, 1.40, .80), (.0, 1.33, .185), u); cam_set(S['cam'], Vector(p) + shake(t), q, (0, 0, 1), 40, lerp((-.40, 1.4, .8), (-.02, 1.33, .19), u), 2.8)
    r = S['ro']; r.reset(); r.gaze(0, -20 * sm(1.0, 1.2, t) - 14 * sm(1.8, 2, t)); m = S['ma']; S['uf'].data.energy = 3.4 * sm(3.0, 3.9, t); b = sm(3.62, 3.74, t); m.ex(eye_closure=1 - b, eye_opened_up=.9 * b, eyebrows_inner_up=1); drift(S['m'], t, ((-.02, 1.3, .18), .05 * math.sin(t * 4.2)))


def s8_setup(S): S['sc'].view_settings.exposure = 1.15; S['uf'] = light('AREA', 'uf', 2.6, (.42, .62, 1), (-1.0, .75, .08), (0, 1.33, .2), size=.18); light('AREA', 'uf2', .45, (1, .6, .35), (-.5, 1.9, .10), (0, 1.33, .2), size=.15); S['m'] = dust(160, (-.7, .1, 1.0, 1.7, .03, .33), r=(.0003, .0008)); S['th'].hide(False)
def s8(S, f, t):
    u = sm(-1, 6.6, t); cam_set(S['cam'], Vector(lerp((-.70, 1.27, .125), (-.44, 1.30, .165), u)) + shake(t, .0012), lerp((0, 1.335, .185), (0, 1.35, .20), u), (0, .55, .85), 46, (-.035, 1.35, .2), 2.6)
    m = S['ma']; up_ = sm(2.75, 2.95, t) - sm(4.35, 4.5, t); trem = .10 * math.sin(t * 17) + .06 * math.sin(t * 29); m.gaze(-2 + 26 * up_, 2 + 3 * up_ + .6 * math.sin(t * 9)); bl = sum(math.exp(-((t - b) / .06) ** 2) for b in (1.0, 2.6, 5.5))
    m.ex(eye_closure=min(1, bl), eye_opened_up=1.0 + .25 * up_, eyebrows_inner_up=1.1 + trem * .3, eyebrows_up=.3); m.reset(); spin(m, 'Head', 1.2 * math.sin(t * 11) * .3 + 3 * up_, (0, 1, 0)); drift(S['m'], t, ((-.05, 1.31, .18), .03 * math.sin(t * 4.2)))


def old_teeth(p):
    """Long-dead teeth: yellow-brown, uneven stains, dark gums."""
    o = next(k for k in p.kids if 'teeth' in k.name); m = o.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 130; n.inputs['Detail'].default_value = 5; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[0].color = (.10, .055, .025, 1); r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (.62, .47, .27, 1); nt.links.new(n.outputs['Fac'], r.inputs[0])
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(src, x.inputs[6]); nt.links.new(r.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .22


def s9_setup(S): old_teeth(S['th']); S['ma'].hide(); S['sc'].view_settings.exposure = .55; S['moon'].data.energy = 2.6; light('AREA', 'key', .5, (.55, .72, 1), (-.75, .95, 1.35), (.40, 1.40, .75), size=.25); light('AREA', 'rim', .5, (.4, .6, 1), (.9, 1.85, 1.3), (.42, 1.40, .75), size=.2); S['m'] = dust(90, (-.2, .4, 1.1, 1.7, .75, 1.1), r=(.0003, .0008))
def s9(S, f, t):
    h = S['th']; h.reset(); a = 48 * sm(.55, .74, t) + 7 * sm(.74, 1.02, t) + 52 * sm(1.10, 1.30, t) + 8 * sm(1.3, 1.6, t) + 52 * sm(1.68, 2.15, t); jit = 1.6 * math.sin(t * 60) * (math.exp(-((t - .74) / .07) ** 2) + math.exp(-((t - 1.3) / .07) ** 2)); a = -(a + jit)
    lun = sm(3.95, 4.24, t); st = sm(3.55, 4.15, t); h.rig.data.bones[B + 'Head'].inherit_scale = 'NONE'
    spin(h, 'Spine2', a * .04); spin(h, 'Neck', a * .42); h.rig.pose.bones[B + 'Neck'].scale = (1, 1 + .55 * st, 1); bpy.context.view_layer.update(); spin(h, 'Head', a * .54)
    q = h.rig.pose.bones[B + 'Head']; ax = q.matrix.to_3x3() @ Vector((1, 0, 0)); spin(h, 'Head', -16 * st, ax)                          # chin comes up and forward as the mouth opens
    if t > 3.0: spin(h, 'Head', -9 * sm(3.0, 3.6, t), q.matrix.to_3x3() @ Vector((0, 0, 1)))                                               # slow tilt
    h.rig.location = S.setdefault('loc', h.rig.location.copy()) + Vector((-.20, .0, .05)) * lun
    op = sm(2.72, 2.80, t); smi = sm(2.95, 3.6, t); big = sm(3.72, 4.12, t)
    h.ex(eye_closure=1.2 * (1 - op), eye_opened_up=1.5 * op, eyebrows_inner_up=.2 * op, mouth_corner_puller=1.2 * smi - .95 * big, mouth_retraction=.45 * smi - .45 * big, mouth_open=.08 * smi + 1.02 * big, cheek_inner_decr=.8, cheek_volume_decr=.6 + .4 * big, nose_dilatation=.5 * op); h.gaze(1.5 * math.sin(t * 3), 1)
    bpy.context.view_layer.update(); ey = (h.eye['L'].matrix_world.translation + h.eye['R'].matrix_world.translation) / 2 if t > .02 else Vector((.42, 1.45, .78)); w = sm(1.0, 2.4, t); tg = Vector((.42, 1.43, .765)).lerp(ey + Vector((0, -.055, 0)), w)
    c = lerp((-.335, 1.385, .895), (-.25, 1.41, .865), sm(0, 3.6, t)); cam_set(S['cam'], Vector(c) + shake(t, .0012), tg, (0, 1, .05), 47, ey if w > .5 else (.33, 1.4, .77), 2.8); drift(S['m'], t)


def main():
    shot, a, b, st, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; w = int(os.environ.get('W', 720)); S = open_set(int(os.environ.get('SAMPLES', 40)), w, w * 16 // 9); g = globals(); g[shot + '_setup'](S); os.makedirs(out, exist_ok=True); frames = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else range(a, min(b, LEN[shot]), st)
    for f in frames:
        t0 = time.time(); S['sc'].frame_set(f + 1); S['sc'].cycles.seed = f; g[shot](S, f, f / FPS); bpy.context.view_layer.update(); S['sc'].render.filepath = os.path.join(out, f'{shot}_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FRAME', shot, f, round(time.time() - t0, 1), flush=True)


if __name__ == '__main__': main()
