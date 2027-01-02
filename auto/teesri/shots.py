"""Shots of "Teesri awaaz". python shots.py SHOT FIRST LAST STEP OUTDIR  (frames count from 0 inside each shot, 24 a second)"""
from common import *
import stage_tools as st
from tl import TL
LEN = {n: round(b * FPS) - round(a * FPS) for n, a, b in TL}; T0 = {n: a for n, a, b in TL}
VO = None
def loud(t):
    """How open the mouth is at reel time t, from the recorded voices."""
    global VO
    if VO is None: p = os.path.join(HERE, 'mouth.npy'); VO = np.load(p) if os.path.exists(p) else np.zeros(2000)
    return float(VO[min(len(VO) - 1, max(0, int(round(t * FPS))))])


def open_set(samples, w, h, shot=''):
    bpy.ops.wm.open_mainfile(filepath=os.environ.get('MASTER', '/home/user/teesri.blend')); sc = bpy.context.scene
    import addon_utils; addon_utils.enable('cycles'); sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.use_adaptive_sampling = True; c.adaptive_threshold = float(os.environ.get('NOISE', .02)); c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 20; c.caustics_reflective = False; c.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'; sc.render.fps = FPS
    key_nodes(sc); cd = D.cameras.new('cam'); co = link(D.objects.new('cam', cd)); sc.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .01
    S = dict(sc=sc, cam=co, na=P('naina'), ma=P('maa'), la=D.objects['lantern'], ll=D.objects['lanternl'])
    S['moon'] = light('SUN', 'moon', 1.6, (.50, .70, 1), (0, 0, 3), angle=math.radians(.7)); S['moon'].rotation_euler = Vector((1, .65, -.42)).to_track_quat('-Z', 'Y').to_euler()
    S['sky'] = light('AREA', 'sky', 9, (.32, .52, 1), (-2.12, .25, 1.56), shape='RECTANGLE', size=1.1, size_y=1.1); S['sky'].rotation_euler = (0, math.radians(-90), 0)
    next(x for x in D.materials['lflame'].node_tree.nodes if x.type == 'EMISSION').inputs[1].default_value = 7
    D.materials['bulbm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
    printed('naina_top', (.016, .034, .110), (.60, .47, .26), D.objects['naina_body'].dimensions)          # deep blue with a small cream print: a plain surface looked like bare skin, then like plastic
    for o in D.objects:
        if o.name.startswith('lguard'): o.rotation_euler = (0, 0, 0)
    return S


def printed(nm, base, dot, dim):
    nt = D.materials[nm].node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; old = b.inputs['Base Color'].links[0].from_node if b.inputs['Base Color'].links else None
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = tuple(dim); L(tc.outputs['Generated'], mp.inputs['Vector']); mx = None
    for sc_, off, lo, hi, prev in ((30, 0, .15, .19, None), (30, .0166, .07, .10, 1)):
        m2 = N('ShaderNodeVectorMath'); m2.inputs[1].default_value = (off, 0, off); L(mp.outputs[0], m2.inputs[0]); v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc_; v.inputs['Randomness'].default_value = 0; L(m2.outputs[0], v.inputs['Vector']); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; r.inputs[3].default_value = 1; r.inputs[4].default_value = 0; L(v.outputs['Distance'], r.inputs[0])
        if prev: a = N('ShaderNodeMath'); a.operation = 'MAXIMUM'; L(mx, a.inputs[0]); L(r.outputs[0], a.inputs[1]); mx = a.outputs[0]
        else: mx = r.outputs[0]
    c = N('ShaderNodeMix'); c.data_type = 'RGBA'; c.inputs[6].default_value = (*base, 1); c.inputs[7].default_value = (*dot, 1); L(mx, c.inputs[0])
    if old and old.type == 'MIX': L(c.outputs[2], old.inputs[6])
    else: L(c.outputs[2], b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = .05


def flick(S, t, e=9): S['ll'].data.energy = e          # the flicker is added when the pictures are joined


def keep(p):
    for b in p.rig.pose.bones: p.base[b.name] = b.matrix_basis.copy()


def cover(m, n, side='Right', d=0.0, curlup=14):
    """m's hand lies over n's mouth. d 0 = pressed on, 1 = fallen away."""
    L_, out, up = st.lips(n); right = up.cross(out).normalized(); k = 1 if side == 'Left' else -1; fg = (right * (-k) * .99 + up * .10).normalized()
    tg = L_ + out * (.026 + .05 * d) - up * (.019 + .12 * d) - fg * .088; st.reach(m, side, tg, L_ + out * .45 - up * .75 + right * k * .45, palm=-out, fingers=fg)
    close(m, side, curlup)


def close(m, side, curl=10, tog=.8):
    """Bends the fingers toward the palm by curl degrees a joint and draws them together (tog 1 = side by side)."""
    pb = m.rig.pose.bones; q = lambda n: pb[B + side + 'Hand' + n]; f = (q('Middle1').head - pb[B + side + 'Hand'].head).normalized(); ac = q('Index1').head - q('Pinky1').head; pl = f.cross(ac).normalized() * (1 if side == 'Left' else -1); ax = f.cross(pl).normalized()
    for nm, a in (('Index', .85), ('Middle', .95), ('Ring', 1.05), ('Pinky', 1.15)):
        v = q(nm + '1').vector.normalized(); v = (v - pl * v.dot(pl)).normalized(); an = math.degrees(math.atan2(v.cross(f).dot(pl), v.dot(f))); st.rot(m, f'{side}Hand{nm}1', pl, an * tog)
        for j in (1, 2, 3): st.rot(m, f'{side}Hand{nm}{j}', ax, curl * a)
    bpy.context.view_layer.update()


SIT = -.60; NP = (1.22, -.62)
def together(S):
    """Naina in front, Maa close behind her right shoulder, both looking at the door."""
    n, m = S['na'], S['ma']; stand(n, *NP, SIT, 4); stand(m, NP[0] - .15, NP[1] + .11, SIT + .035, 12)
    st.rot(m, 'Spine1', (1, 0, 0), 5); st.rot(m, 'Neck', (0, 1, 0), -7); keep(m); keep(n)


def t1_setup(S):
    S['sc'].view_settings.exposure = .75; together(S); S['la'].location = (NP[0] + .20, NP[1] - .30, .46); S['ma'].ex(eye_closure=.06, eyebrows_inner_up=.35, mouth_compression=.3)
    light('AREA', 'kick', 5, (1, .55, .26), (NP[0] + .5, NP[1] - .75, .62), (NP[0], NP[1], .95), size=.35); light('AREA', 'rim', 5, (.45, .62, 1), (NP[0] - .7, NP[1] + .6, 1.5), (NP[0], NP[1], .95), size=.5)
def t1(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); chest(n, 1.4 * math.sin(t * 7)); spin(n, 'Head', 1.2 * math.sin(t * 9)); n.ex(eye_closure=math.exp(-((t - .55) / .05) ** 2), eye_opened_up=.55 + .35 * sm(2.44, 2.52, t), eyebrows_inner_up=1.0, eyebrows_up=.35, nose_dilatation=.5 + .3 * math.sin(t * 7)); n.gaze(18 - 22 * sm(.9, 1.0, t) - 8 * sm(2.44, 2.5, t), -2); m.gaze(3, -2); cover(m, n); flick(S, t)
    h = Vector((NP[0] - .060, NP[1], .815)); cam_set(S['cam'], h + Vector((.16, -.86, .10)), h, (0, 0, 1), 46, h + Vector((.04, -.08, 0)), 2.8)


def feet(S):
    """Two legs outside the door that cut the light under it."""
    import bmesh
    S['ft'] = []
    for x in (1.29, 1.45):
        me = D.meshes.new('leg'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.047, radius2=.05, depth=1.0); bm.to_mesh(me); bm.free(); o = link(D.objects.new('leg', me)); o.location = (x, -2.62, .5); S['ft'].append(o)
    S['pass'] = light('AREA', 'pass', 40, (1, .56, .26), (1.37, -3.3, .30), (1.37, -2.3, .02), size=.06)
def walkf(S, x0, x1, t, a, b): u = sm(a, a + (b - a) * .6, t); v = sm(a + (b - a) * .4, b, t); S['ft'][0].location.x = 1.29 + x0 + (x1 - x0) * u; S['ft'][1].location.x = 1.45 + x0 + (x1 - x0) * v
def planks(S): S['pk'] = [(o, o.location.copy()) for o in D.objects if o.name.startswith(('plank', 'batten', 'kplate', 'kring', 'kundi')) and o.name not in ('kring2', 'kundih')]
def jolt(S, t, hits, amp=.006):
    j = sum(amp * math.exp(-(t - h) * 16) * math.cos((t - h) * 95) for h in hits if t >= h)
    for o, l in S['pk']: o.location = l + Vector((0, j, 0))
def nobody(S): S['na'].hide(); S['ma'].hide()


def t2_setup(S): nobody(S); feet(S); S['sc'].view_settings.exposure = 1.5; S['la'].location = (.55, -1.2, 0); S['ll'].data.energy = 2.0; light('AREA', 'sk2', 1.0, (.42, .60, 1), (1.3, -.6, 1.6), (1.3, -2.0, .2), size=.6)
def t2(S, f, t): walkf(S, .62, 0, t, .35, 1.3); cam_set(S['cam'], (1.30, -1.02, .21), (1.37, -2.35, .235), (0, 0, 1), 40, (1.37, -2.3, .02), 3.5)


def t3_setup(S): feet(S); S['sc'].view_settings.exposure = 1.0; together(S); S['la'].location = (NP[0] + .42, NP[1] - .62, 0); S['ll'].data.energy = 14; cover_back(S); light('AREA', 'rimb', 4, (.45, .62, 1), (.2, .3, 1.7), (1.2, -.5, .9), size=.5)
def cover_back(S): cover(S['ma'], S['na']); keep(S['ma'])
def t3(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); chest(n, 1.0 * math.sin(t * 7)); spin(n, 'Head', .8 * math.sin(t * 8)); flick(S, t, 14); cam_set(S['cam'], (1.02, .42, 1.06), (1.27, -1.6, .80), (0, 0, 1), 34, (1.15, -.5, .9), 3.2)


def t4_setup(S): t1_setup(S); S['ma'].rig.location += Vector((-.030, .030, .004)); bpy.context.view_layer.update(); S['sc'].view_settings.exposure = .8; light('AREA', 'prof', 1.6, (1, .58, .30), (NP[0] - .35, NP[1] - .7, .75), (NP[0] - .15, NP[1], .87), size=.25)
def t4(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); T = T0['t4'] + t; o = loud(T); spin(m, 'Head', 20); spin(m, 'Neck', 5); chest(n, 1.2 * math.sin(t * 7)); n.ex(eye_closure=.0 + math.exp(-((t - 1.1) / .06) ** 2), eye_opened_up=.55, eyebrows_inner_up=1.0, eyebrows_up=.3); n.gaze(-20 * sm(.5, .6, t), -3); m.ex(eye_closure=.25, mouth_open=.42 * o, mouth_retraction=.10 * o, eyebrows_inner_up=.3, mouth_compression=0); m.gaze(20, -6); cover(m, n); flick(S, t)
    h = Vector((NP[0] - .085, NP[1] - .02, .855)); cam_set(S['cam'], h + Vector((-.16, -.52, .03)), h, (0, 0, 1), 52, h + Vector((-.02, -.05, 0)), 2.4)


def t5_setup(S): nobody(S); planks(S); S['sc'].view_settings.exposure = 2.2; S['moon'].data.energy = 0; S['la'].location = (1.05, -1.45, 1.0); S['ll'].data.energy = 2.6; light('AREA', 'pass', 26, (1, .58, .28), (1.37, -3.0, .7), (1.37, -2.3, .8), size=.8); [setattr(o, 'hide_render', True) for o in S['la'].children if o.type == 'MESH']
def t5(S, f, t): jolt(S, t, (HIT5,)); cam_set(S['cam'], (1.30, -1.72, 1.36), (1.13, -2.33, 1.215), (0, 0, 1), 44, (1.12, -2.33, 1.22), 3.2)
HIT5 = 2.25


def t6_setup(S): t1_setup(S)
def t6(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); T = T0['t6'] + t; o = loud(T); k = sm(1.5, 3.2, t); spin(m, 'Head', 14 * k); spin(m, 'Head', 4 * k, (0, 1, 0)); chest(n, 1.0 * math.sin(t * 5)); n.ex(eye_closure=math.exp(-((t - 1.0) / .06) ** 2), eye_opened_up=.45, eyebrows_inner_up=1.0, eyebrows_up=.2); n.gaze(4 - 26 * sm(3.2, 3.3, t), -3); m.ex(eye_closure=.10, mouth_open=.42 * o, mouth_corner_puller=.18 + .50 * k, mouth_retraction=.12 * k, eyebrows_inner_up=.3 * (1 - k), mouth_compression=0); m.gaze(3 + 12 * k, -3 - 4 * k); cover(m, n); flick(S, t)
    h = Vector((NP[0] - .100, NP[1], .865)); cam_set(S['cam'], h + Vector((.05, -.66, .04)), h, (0, 0, 1), 50, h + Vector((-.06, -.05, 0)), 2.4)


def t7_setup(S): t1_setup(S); S['sc'].view_settings.exposure = .85; S['bg'] = [o for o in S['ma'].kids if 'bangles' in o.name]
def t7(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); chest(n, 1.0 * math.sin(t * 5)); n.ex(eye_closure=.10 + .22 * sm(1.6, 1.8, t) + math.exp(-((t - 1.2) / .06) ** 2) + math.exp(-((t - 3.9) / .06) ** 2), eye_opened_up=.45, eyebrows_inner_up=1.0, eyebrows_up=.2); n.gaze(-8 * sm(1.6, 1.75, t), -4 - 24 * sm(1.6, 1.75, t) + 22 * sm(4.0, 4.1, t)); w = .10 * sm(2.0, 2.5, t) * (1 - sm(3.0, 3.5, t)) + .10 * sm(3.6, 4.0, t) * (1 - sm(4.4, 4.8, t)); cover(m, n, d=w); flick(S, t)
    h = Vector((NP[0] - .03, NP[1] - .05, .80)); cam_set(S['cam'], h + Vector((-.12, -.46, -.03)), h, (0, 0, 1), 46, h + Vector((.0, -.05, 0)), 2.8)


def t8_setup(S): nobody(S); planks(S); feet(S); S['sc'].view_settings.exposure = 1.7; S['la'].location = (.80, -1.25, 0); S['ll'].data.energy = 11; light('AREA', 'sk2', 2.2, (.42, .60, 1), (1.4, .9, 2.3), (1.3, -1.2, 0), size=1.0)
HIT8 = (.25, .55, .85)
def t8(S, f, t): walkf(S, 0, 0, t, 0, 1); jolt(S, t, HIT8, .012); flick(S, t, 5); cam_set(S['cam'], (1.10, -.62, .78), (1.37, -2.3, .95), (0, 0, 1), 30, (1.37, -2.3, .9), 4)


def t9_setup(S): t1_setup(S)
def t9(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); m.ex(eye_closure=.0, mouth_corner_puller=.55, mouth_compression=.2); m.gaze(18, -3); spin(m, 'Head', 16); chest(n, 2.0 * math.sin(t * 9)); n.ex(eye_closure=math.exp(-((t - .5) / .05) ** 2), eye_opened_up=.75, eyebrows_inner_up=1.2, eyebrows_up=.45, nose_dilatation=.7); n.gaze(2 - 34 * sm(1.0, 1.35, t), -2); cover(m, n); flick(S, t)
    h = Vector((NP[0] + .000, NP[1] - .05, .850)); cam_set(S['cam'], h + Vector((.03, -.44, .02)), h, (0, 0, 1), 56, h + Vector((.03, -.04, 0)), 2.4)


def face_cam(S, dist, lens, dz=0, dx=0):
    h = Vector((1.05, -.50, .865)); cam_set(S['cam'], h + Vector((.10 + dx, -dist, .035 + dz)), h + Vector((0, 0, dz)), (0, 0, 1), lens, h + Vector((0, -.08, 0)), 2.6)
def t10_setup(S):
    S['na'].hide(); m = S['ma']; stand(m, 1.05, -.50, SIT + .03, 6); st.rot(m, 'Neck', (1, 0, 0), 3); keep(m); S['sc'].view_settings.exposure = .55; S['la'].location = (1.30, -.86, .44); S['ll'].data.energy = 7; light('AREA', 'kick', 2.2, (1, .55, .26), (1.35, -1.25, .50), (1.05, -.5, .86), size=.3); light('AREA', 'rim', 6, (.45, .62, 1), (.35, .1, 1.5), (1.05, -.5, .9), size=.5); [setattr(o, 'hide_render', True) for o in S['la'].children if o.type == 'MESH']
def t10(S, f, t): m = S['ma']; m.reset(); m.ex(eye_closure=0, eye_opened_up=.38, mouth_corner_puller=.72, mouth_retraction=.22, mouth_compression=.1, eyebrows_down=.35); m.gaze(-7, 2 + 5 * sm(2.5, 4.0, t)); spin(m, 'Head', 8 * sm(2.5, 4.0, t), (0, 1, 0)); flick(S, t, 7); face_cam(S, .72, 50)


def front_teeth(p, k=.60):
    """Hide the back of the gums, which came through the cheek when the mouth opened wide."""
    o = next(q for q in p.kids if 'teeth' in q.name); xs = [v.co.x for v in o.data.vertices]; c = (max(xs) + min(xs)) / 2; w = (max(xs) - min(xs)) / 2; g = o.vertex_groups.new(name='front'); g.add([v.index for v in o.data.vertices if abs(v.co.x - c) < w * k], 1, 'REPLACE'); md = o.modifiers.new('front', 'MASK'); md.vertex_group = 'front'
def t11_setup(S): t10_setup(S); old_teeth(S['ma']); front_teeth(S['ma'])
def t11(S, f, t):
    m = S['ma']; m.reset(); a = sm(.3, 1.5, t); b = sm(1.6, 3.6, t); m.ex(eye_closure=0, eye_opened_up=.25 * a + .35 * b, mouth_corner_puller=.62 - .5 * b, mouth_retraction=.15, mouth_open=.55 * a + .42 * b, cheek_inner_decr=.35 * b, mouth_compression=0); wh = t > 2.9
    for q in 'LR': w = D.objects[f'maa_white{q}']; w.hide_render = not wh; D.objects[f'maa_eye{q}'].hide_render = wh; w.location = m.e0[q] + Vector((0, .0030, 0)); w.scale = (.965,) * 3
    m.gaze(-7, 1); spin(m, 'Head', 7 + 10 * b, (0, 1, 0)); spin(m, 'Head', .7 * math.sin(t * 21) * b, (1, 0, 0)); flick(S, t, 6); face_cam(S, .58, 50, -.02)


def t12_setup(S): nobody(S); planks(S); S['k'] = D.objects['kundi']; S['k0'] = S['k'].location.copy(); S['sc'].view_settings.exposure = 1.7; S['la'].location = (1.0, -1.5, .9); S['ll'].data.energy = 2.4; light('AREA', 'pass', 26, (1, .58, .28), (1.37, -3.0, .7), (1.37, -2.3, .8), size=.8); [setattr(o, 'hide_render', True) for o in S['la'].children if o.type == 'MESH']
def t12(S, f, t): S['k'].location = S['k0'] + Vector((.118 * sm(.12, .30, t), 0, 0)); cam_set(S['cam'], (1.22, -1.86, 1.30), (1.12, -2.33, 1.22), (0, 0, 1), 44, (1.12, -2.33, 1.22), 3.2)


def outside(S):
    wm = D.materials['oldwall']; import kit
    kit.box('yardwall', (1.3, -5.6, .55), (9, .2, 1.1), wm, 0); kit.box('hut', (-.6, -6.8, 1.1), (2.6, 1.6, 2.2), wm, 0); kit.box('yard', (1.3, -4.9, -.06), (9, 6, .1), D.materials['floor'], 0); r = kit.box('roof', (-.6, -6.7, 2.35), (3.3, 2.2, .12), kit.plain('thatch', (.035, .028, .018), .95), 0); r.rotation_euler.x = .18
    em = D.materials.new('star'); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.75, .85, 1, 1); e.inputs[1].default_value = 1.6; u = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], u.inputs[0]); R_ = random.Random(4)
    for _ in range(70): kit.box('star', (1.3 + R_.uniform(-7, 7), -14, R_.uniform(1.6, 9)), (R_.uniform(.012, .030),) * 3, em, 0)
    D.worlds['night'].node_tree.nodes['Background'].inputs[0].default_value = (.006, .014, .034, 1); light('AREA', 'yardl', 26, (.45, .62, 1), (3.4, -4.2, 3.6), (.8, -5.8, .6), size=1.5)


def hinge(S):
    S['hg'] = link(D.objects.new('hinge', None)); S['hg'].location = (1.72, -2.27, 0); bpy.context.view_layer.update(); iv = S['hg'].matrix_world.inverted()
    for o in D.objects:
        if o.name.startswith(('plank', 'batten', 'kplate', 'kring', 'kundi')) and o.name not in ('kring2', 'kundih'): mw = o.matrix_world.copy(); o.parent = S['hg']; o.matrix_parent_inverse = iv; o.matrix_world = mw
def swing(S, a): S['hg'].rotation_euler = (0, 0, math.radians(-a))
def holdlamp(S, m, p, side='Right'): S['la'].location = Vector(p) - Vector((0, 0, .275)); st.reach(m, side, Vector(p) + Vector((0, -.088, .022)), Vector(p) + Vector((.15, -.45, -.25)), palm=(0, 0, -1), fingers=(-.2, 1, -.25)); close(m, side, 68, 1); bpy.context.view_layer.update()
DP = (1.34, -2.72)
def t13_setup(S): S['na'].hide(); hinge(S); outside(S); m = S['ma']; stand(m, *DP, -.02, 180); keep(m); S['sc'].view_settings.exposure = .55; S['ll'].data.energy = 16; light('AREA', 'out', 10, (.45, .62, 1), (1.0, -3.9, 2.3), (1.34, -2.7, 1.2), size=.8); light('AREA', 'in', 2, (.45, .6, 1), (1.0, -.6, 1.9), (1.3, -2.2, 1.0), size=.8)
def t13(S, f, t): m = S['ma']; m.reset(); swing(S, 82 * sm(.0, .55, t) + 3 * math.sin(t * 9) * math.exp(-t * 2)); m.ex(eye_closure=0, eye_opened_up=.5, eyebrows_inner_up=1.1, eyebrows_up=.3, mouth_open=.15); m.gaze(0, 0); holdlamp(S, m, (1.56, DP[1] + .14 + .20 * sm(.15, .8, t), 1.34 + .02 * math.sin(t * 3))); flick(S, t, 16); cam_set(S['cam'], (1.30, -.98, 1.34), (1.36, -2.4, 1.26), (0, 0, 1), 34, (1.34, -2.6, 1.4), 3.5)


HP = (1.33, -2.05)
def hug(S):
    n, m = S['na'], S['ma']; stand(n, HP[0], HP[1], 0, 0); stand(m, HP[0] - .10, HP[1] - .235, .03, 180); st.rot(m, 'Neck', (0, 1, 0), 0); keep(m); keep(n); bpy.context.view_layer.update()
    for sd, x, z in (('Left', .07, 1.16), ('Right', -.10, 1.26)): st.reach(m, sd, (HP[0] + (-x), HP[1] + .108, z), (HP[0] - x * 4, HP[1] - .1, z - .4), palm=(0, -1, 0), fingers=((1 if sd == 'Left' else -1) * .9, .1, .35))
    for sd, x, z in (('Left', .09, 1.22), ('Right', -.07, 1.10)): st.reach(n, sd, (HP[0] - .10 + x, HP[1] - .235 - .116, z), (HP[0] - .10 + x * 4, HP[1] - .1, z - .4), palm=(0, 1, 0), fingers=((-1 if sd == 'Left' else 1) * .55, -.1, .8))
    for p in (m, n):
        for sd in ('Left', 'Right'): close(p, sd, 9, .75)
    keep(m); keep(n)
def t14_setup(S): hinge(S); outside(S); [setattr(o, 'hide_render', True) for o in D.objects if o.name.startswith('star')]; swing(S, 82); hug(S); S['sc'].view_settings.exposure = 1.0; S['la'].location = (HP[0] + .42, HP[1] + .38, .62); S['ll'].data.energy = 11; [setattr(o, 'hide_render', True) for o in S['la'].children if o.type == 'MESH']; light('AREA', 'kick', 3, (1, .55, .26), (HP[0] - .5, HP[1] + .8, 1.0), (HP[0], HP[1] - .2, 1.4), size=.35); light('AREA', 'out', 9, (.45, .62, 1), (1.0, -3.6, 2.2), (1.34, -2.3, 1.4), size=.8)
def t14(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); T = T0['t14'] + t; o = loud(T); k = sm(2.2, 2.6, t); m.ex(eye_closure=.95 * (1 - k), eye_opened_up=.55 * k, eyebrows_inner_up=.9, eyebrows_up=.45 * k, mouth_open=.40 * o + .22 * k, mouth_compression=0); m.gaze(12 * k, -2); chest(n, 1.0 * math.sin(t * 4)); flick(S, t, 11)
    h = Vector((HP[0] - .045, HP[1] - .1, 1.455)); cam_set(S['cam'], h + Vector((-.10, .80, .05)), h, (0, 0, 1), 48, h + Vector((-.06, -.06, 0)), 2.6)


def t15_setup(S):
    S['ma'].hide(); n = S['na']; stand(n, .62, .30, -.38, 28); keep(n); S['sc'].view_settings.exposure = 1.95; S['la'].location = (1.5, -2.2, .5); S['ll'].data.energy = 8; [setattr(o, 'hide_render', True) for o in S['la'].children if o.type == 'MESH']; S['moon'].data.energy = 3.2; light('AREA', 'face', 4.5, (.5, .68, 1), (-.3, -.7, 1.5), (.62, .3, 1.05), size=.5)
    for s_ in ('Left', 'Right'): st.aim(n, s_ + 'UpLeg', (.12 if s_ == 'Left' else -.12, -1, -.05)); st.aim(n, s_ + 'Leg', (0, -.05, -1))
    keep(n)
def t15(S, f, t):
    n = S['na']; n.reset(); spin(n, 'Head', 13 * math.sin(max(0, t - .8) * 5.2) * sm(.8, 1.1, t) * (1 - sm(3.2, 3.8, t))); chest(n, 1.5 * math.sin(t * 8)); n.ex(eye_closure=math.exp(-((t - .6) / .06) ** 2), eye_opened_up=.6, eyebrows_inner_up=1.2, eyebrows_up=.4); n.gaze(0, 2); cover(n, n, 'Right'); h = Vector((.66, .22, 1.02)); cam_set(S['cam'], h + Vector((.62, -1.25, .10)), h, (0, 0, 1), 50, h, 2.8)


def t16_setup(S):
    hinge(S); swing(S, 82); hug(S); n = S['na']; S['sc'].view_settings.exposure = .75; S['la'].location = (HP[0] + .55, HP[1] - .55, .80); S['ll'].data.energy = 10; [setattr(o, 'hide_render', True) for o in S['la'].children if o.type == 'MESH']; light('AREA', 'kick', 2.2, (1, .55, .26), (HP[0] + .4, HP[1] - 1.1, 1.0), (HP[0], HP[1], 1.45), size=.35); light('AREA', 'room', 8, (.45, .62, 1), (.4, -.9, 1.9), (1.3, -2.0, 1.45), size=.6); old_teeth(n)
def grow(n, g):
    for sd in ('Left', 'Right'):
        for q in ('Index', 'Middle', 'Ring', 'Pinky'):
            for j in (1, 2, 3): n.rig.pose.bones[B + f'{sd}Hand{q}{j}'].scale = (1 - .12 * g, 1 + .85 * g, 1 - .12 * g)
def t16(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); g = sm(.5, 2.4, t); chest(m, .8 * math.sin(t * 4)); grow(n, g); [setattr(D.objects[f'naina_{k}{q}'], 'hide_render', True) for q in 'LR' for k in ('eye', 'white')]; n.ex(eye_closure=1.06, mouth_compression=.2); flick(S, t, 10); h = Vector((HP[0] - .05, HP[1] - .12, 1.30)); cam_set(S['cam'], h + Vector((.12, -.98, .06)), h, (0, 0, 1), 46, h + Vector((-.02, -.14, 0)), 3.0)


def t17_setup(S): t16_setup(S); S['sc'].view_settings.exposure = .9
def t17(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); grow(n, 1); op = sm(.35, .45, t); sml = sm(.9, 1.9, t); spin(n, 'Head', -6 * sm(.3, 1.2, t))
    for q in 'LR': w = D.objects[f'naina_white{q}']; w.hide_render = op < .05; D.objects[f'naina_eye{q}'].hide_render = op >= .05; w.location = n.e0[q] + Vector((0, .0030, 0)); w.scale = (.965,) * 3
    n.ex(eye_closure=1.06 * (1 - op), eye_opened_up=.35 * op, mouth_corner_puller=.60 * sml, mouth_open=.22 * sm(1.5, 2.1, t), cheek_inner_decr=.5 * op, eyebrows_down=.4 * op); flick(S, t, 10); h = Vector((HP[0] + .03, HP[1] - .12, 1.44)); cam_set(S['cam'], h + Vector((.12, -.60, .03)), h, (0, 0, 1), 46, h + Vector((.05, .06, 0)), 2.8)


def t18_setup(S): t3_setup(S); S['ma'].ex(eye_closure=.06); S['sc'].view_settings.exposure = 1.25; S['la'].location = (NP[0] + .36, NP[1] - .78, 0); [setattr(o, 'hide_render', True) for o in S['ft']]; light('AREA', 'kick', 5, (1, .55, .26), (NP[0] + .5, NP[1] - .95, .5), (NP[0], NP[1], .8), size=.35)
def t18(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); chest(n, 1.4 * math.sin(t * 7)); spin(n, 'Head', .8 * math.sin(t * 8)); n.ex(eye_closure=math.exp(-((t - 1.3) / .06) ** 2), eye_opened_up=.6, eyebrows_inner_up=1.0, eyebrows_up=.3); n.gaze(-4, -3); m.gaze(0, -3); cover(m, n); flick(S, t, 14); cam_set(S['cam'], (1.46, -2.10, .50), (1.20, -.6, .93), (0, 0, 1), 62, (1.2, -.7, .8), 3.5)


def t19_setup(S): t2_setup(S); S['sc'].view_settings.exposure = 1.7
def t19(S, f, t): S['ft'][0].location.z = .5 + .02 * sm(1.5, 1.7, t) * (1 - sm(1.9, 2.0, t)); S['ft'][0].location.x = 1.27 + .03 * sm(.5, .9, t); S['ft'][1].location.x = 1.46 - .02 * sm(.9, 1.3, t); cam_set(S['cam'], (1.22, -1.50, .10), (1.38, -2.35, .10), (0, 0, 1), 44, (1.37, -2.3, .02), 3.0)


def t20_setup(S): t7_setup(S); S['bb'] = [(o, o.matrix_basis.copy()) for o in S['bg']]
def t20(S, f, t):
    n, m = S['na'], S['ma']; n.reset(); m.reset(); chest(n, 1.0 * math.sin(t * 5)); n.ex(eye_closure=.30, eyebrows_inner_up=1.0); n.gaze(-8, -26); w = .07 * sm(.5, .8, t) * (1 - sm(1.0, 1.3, t)) + .09 * sm(1.4, 1.7, t) * (1 - sm(2.0, 2.4, t)); cover(m, n, d=w); flick(S, t); b = D.objects[S['bg'][0].name]
    h = m.rig.matrix_world @ m.rig.pose.bones[B + 'RightHand'].head; h = Vector((1.19, -.78, .70)) if os.environ.get('FIXW') else S.setdefault('wr', h.copy()); cam_set(S['cam'], h + Vector((-.10, -.38, .02)), h + Vector((.02, 0, .03)), (0, 0, 1), 50, h, 2.8)


from parts import BOX, MOVE, drawn


if __name__ == '__main__':
    n, a, b, st_ = sys.argv[1], *map(int, sys.argv[2:5]); out = sys.argv[5]; os.makedirs(out, exist_ok=True); W_ = int(os.environ.get('W', 1080)); S = open_set(int(os.environ.get('SAMPLES', 12)), W_, W_ * 16 // 9, n); globals()[n + '_setup'](S); fr = [int(q) for q in os.environ['FR'].split(',')] if os.environ.get('FR') else sorted(set(drawn(n)))[a:b or None:st_ or 1]; sc = S['sc']
    plate = os.environ.get('PLATE'); bx = BOX.get(n) if not plate else None
    if bx: sc.render.use_border = True; sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = bx
    for f in fr:
        p = os.path.join(out, f'{n}_{f:04d}.png')
        if os.path.exists(p) and not os.environ.get('AGAIN'): continue
        t0 = time.time(); sc.frame_set(f + 1); globals()[n](S, f, f / FPS); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, f, round(time.time() - t0, 1), flush=True)
