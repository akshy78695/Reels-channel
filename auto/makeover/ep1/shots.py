"""Every shot of makeover reel 1. usage: python shots.py <shot> <out_dir> <frame,frame,...|a-b/step> [--n frames]"""
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler, Quaternion
import fam, toon
from fam import make, soften_shoulders, face, B, COL, cloth
from room import *

NIGHT = (1.0, .8, .58)

def spin(o, n, v=.21):
    z = o.rotation_euler.z; ease(o, 'rotation_euler', [(1, (0, 0, z)), (n + 5, (0, 0, z + v * (n + 4)))], 'LINEAR'); return o

def crowded(who, n):
    """The before room at night with the sleepers asked for."""
    shell(False, 'old'); bed, bz = old_bed(); al, ah = almirah(); tb, tz = table(); cl = clutter(); city(True); light_night(); P = {}
    spin(prop('ceiling_fan', (.15, -.15, H - .52), 20, 1.0), n)
    pil = cloth('oldpil', (.80, .74, .62))
    soft('op1', (-1.18, 1.22, bz + .02), (.48, .34, .11), pil); soft('op2', (-.60, 1.22, bz + .02), (.42, .32, .10), pil)
    if 'dadi' in who:
        p = P['dadi'] = make('dadi', eye_closure=1); p.place((0, 0)); static(p); rest(p); belly(p); lie(p, (-1.18, .58), 0, 0, bz + .01); breathe(p, n)
    if 'gudiya' in who:
        p = P['gudiya'] = make('gudiya', eye_closure=1); p.place((0, 0)); static(p); rest(p); arms_down(p); bend(p, LeftUpLeg=(24, 0, 10), LeftLeg=(-36, 0, 0)); lie(p, (-.60, .76), 4, 25, bz - .01); breathe(p, n, phase=.3)
    if 'dadi' in P: blanket('bk1', [P[k] for k in ('dadi', 'gudiya') if k in P], (-1.47, -.30, -.40, .90), bz, stripe('chadar', (.46, .10, .10), (.80, .62, .30), 6, 0, (.12, .2, .3)), n)
    if 'papa' in who:
        box('mat', (-.88, .05, .012), (.80, 1.95, .02), stripe('chatai', (.62, .50, .26), (.35, .12, .10), 14, 1), .004)
        soft('op3', (-.88, -.86, .07), (.46, .30, .11), pil)
        p = P['papa'] = make('papa', eye_closure=1, mouth_open=.5); p.place((0, 0)); static(p); rest(p); belly(p); lie(p, (-.88, -.02), 180, 0, .03); breathe(p, n, 2.2, 80)
    if 'chhotu' in who:
        p = P['chhotu'] = make('chhotu', eye_closure=1); p.place((0, 0)); static(p); rest(p); curl(p, 1.0); lie(p, (1.12, 1.20), 86, -78, tz); breathe(p, n, phase=.5)
        soft('op4', (.66, 1.18, tz + .05), (.24, .36, .09), pil)
    if 'rohan' in who:
        p = P['rohan'] = make('rohan', eye_closure=1); p.place((0, 0)); static(p); rest(p); belly(p); bend(p, LeftUpLeg=(12, 0, 6), RightUpLeg=(4, 0, -4), LeftLeg=(-88, 0, 0), RightLeg=(-80, 0, 0)); lie(p, (.32, 1.20), 90, 0, ah); bpy.context.view_layer.update(); p.rig.location.z += ah + .125 - (p.rig.matrix_world @ p.rig.pose.bones[B + 'Hips'].head).z; breathe(p, n, phase=.7)
        soft('op5', (-.22, 1.2, ah + .05), (.24, .40, .10), pil)
    ch = prop('plastic_monobloc_chair_01', (.92, -.12, 0), CH, 1.0); P['chair'] = ch
    if 'maa' in who: P['maa'] = maa_chair(n)
    return P

CH = -24
def arms_down(p):
    """From the A-shaped straight pose: arms along the body, elbows a little bent."""
    bend(p, LeftArm=(31, 0, 0), RightArm=(31, 0, 0), LeftForeArm=(10, 0, 0), RightForeArm=(10, 0, 0)); return p

def belly(p):
    """Hands resting on the stomach."""
    bend(p, LeftArm=(7, 0, -4), RightArm=(5, 0, 4), LeftForeArm=(66, 0, -4), RightForeArm=(72, 0, 4)); return p

def curl(p, k=1.0):
    bend(p, LeftUpLeg=(74 * k, 0, -9), RightUpLeg=(62 * k, 0, 9), LeftLeg=(-92 * k, 0, 0), RightLeg=(-80 * k, 0, 0), Spine=(12 * k, 0, 0), Spine1=(10 * k, 0, 0), Neck=(14 * k, 0, 0),
         LeftArm=(30, 0, 22), RightArm=(30, 0, -30), LeftForeArm=(40, 0, 20), RightForeArm=(50, 0, -40)); return p

def sit_pose(p, lean=4, knees=86, spread=6, lap=True):
    """A still seated body (asleep or posed), built from the straight pose."""
    static(p); rest(p); bend(p, LeftUpLeg=(88, 0, spread), RightUpLeg=(88, 0, -spread), LeftLeg=(-knees, 0, 0), RightLeg=(-knees, 0, 0), Spine=(lean, 0, 0))
    if lap: bend(p, LeftArm=(27, 0, 7), RightArm=(27, 0, -7), LeftForeArm=(10, 0, -6), RightForeArm=(10, 0, 6))
    return p

def seat_at(p, z):
    """Put the hip joints of a seated body about 9 cm above a seat of height z."""
    bpy.context.view_layer.update(); p.rig.location.z += z + .095 - (p.rig.matrix_world @ p.rig.pose.bones[B + 'Hips'].head).z; bpy.context.view_layer.update(); return p

def maa_chair(n):
    """Asleep sitting up on the plastic chair, hands in her lap."""
    p = make('maa', eye_closure=1); p.place((.92, -.10), CH); sit_pose(p); seat_at(p, .45); breathe(p, n + 8, 2.0, 95); return p

def nod(p, keys):
    """Head and neck droop. keys: [(frame, degrees forward, degrees sideways, turn)]"""
    for b, k in (('Neck', .45), ('Head', .55)):
        pb = p.rig.pose.bones[B + b]; q = pb.rotation_quaternion.copy()
        for f, a, s, t in keys:
            pb.rotation_quaternion = q @ Euler((math.radians(a * k), math.radians(t * k), math.radians(s * k))).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=max(1, int(f)))

# ---------------------------------------------------------------- shots
def s01(n):
    P = crowded(['maa', 'dadi', 'gudiya', 'chhotu', 'papa', 'rohan'], n)
    nod(P['maa'], [(1, 6, 4, -14), (n * .28, 44, 16, -8), (n * .35, 2, -2, -16), (n * .50, 8, -6, -16), (n * .88, 46, -16, -10), (n + 5, 48, -17, -10)])
    cam([(1, (.38, -1.25, 1.22), (.90, -.12, 1.05)), (n, (.02, -2.05, 1.40), (.72, -.02, .98))], 26, 4.0)

ALL = ['maa', 'dadi', 'gudiya', 'chhotu', 'papa', 'rohan']
def s02(n):
    P = crowded(ALL, n); nod(P['maa'], [(1, 40, 14, -10), (n * .5, 44, 16, -8), (n + 5, 40, 12, -10)])
    cam([(1, (-.55, -5.0, 2.15), (0, .3, 1.28)), (n, (.22, -3.75, 1.85), (0, .3, 1.24))], 25)
    a = cue('s02', 0) + 6; dim((-R, -R - .05, .05), (R, -R - .05, .05), '10 FEET', a, n + 9, (0, -R - .05, .24), .24, .010); dim((R - .06, -R, .05), (R - .06, R - .05, .05), '10 FEET', a + 9, n + 9, (R - .55, .1, .22), .20, .010)

def s03a(n):
    crowded(['dadi', 'gudiya'], n); [setattr(x, 'hide_render', True) for o in bpy.data.objects if o.name.startswith(('wash', 'rope')) for x in [o]]; area((-.3, -.3, 2.6), (-.9, 1.0, .8), 26, .8, (1, .82, .62))
    cam([(1, (-.40, .22, 2.25), (-.89, .98, .82)), (n, (-.62, .48, 1.98), (-.89, 1.06, .84))], 25)
def gone(*names): [setattr(x, 'hide_render', True) for o in bpy.data.objects if o.name.startswith(names) for x in fam_of(o)]
def s03b(n):
    crowded(['dadi', 'gudiya', 'papa'], n); gone('football'); cam([(1, (-.55, -2.15, .62), (-.86, -.40, .32)), (n, (-.68, -1.85, .60), (-.88, -.36, .27))], 26)
def s03c(n):
    crowded(['chhotu', 'rohan'], n); gone('plastic'); cam([(1, (.75, -.60, 1.35), (.98, 1.15, .84)), (n, (.90, -.45, 1.30), (.98, 1.15, .86))], 24)
def s03d(n):
    crowded(['chhotu', 'rohan'], n); cam([(1, (.75, -1.15, 1.35), (.25, 1.2, 1.55)), (n, (.55, -1.05, 2.2), (.15, 1.2, 2.0))], 23)

CAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'captions.json'))); TIM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timing.json')))
def cue(shot, i, end=False):
    """Frame in the shot on which phrase i starts (or ends)."""
    t0 = 0
    for k, v in TIM.items():
        if k == shot: break
        t0 += v / 30
    c = [x for x in CAP if x[3] == shot][i]; return int(round((c[1 if end else 0] - t0) * 30))

def lips(p, shot, i, amp=.75):
    """Open and close the mouth with the loudness of that phrase in the voice track."""
    import wave, numpy as np
    w = wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice', 'voice.wav')); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.; sr = w.getframerate()
    c = [x for x in CAP if x[3] == shot][i]; f0 = cue(shot, i); f1 = cue(shot, i, True)
    kb = next(k for k in p.mesh.data.shape_keys.key_blocks if 'mouth-open' in k.name); kb.value = 0; kb.keyframe_insert('value', frame=1); kb.keyframe_insert('value', frame=max(2, f0 - 1))
    for f in range(f0, f1 + 1, 2):
        t = c[0] + (f - f0) / 30; seg = a[int(t * sr):int((t + .066) * sr)]; v = float(np.sqrt((seg ** 2).mean())) if len(seg) else 0; kb.value = min(1, v / .16) * amp; kb.keyframe_insert('value', frame=f)
    kb.value = 0; kb.keyframe_insert('value', frame=f1 + 3)

def on_loft(who, y, n, ph=0):
    p = make(who, mouth_corner_puller=1.0, eyebrows_up=.45, mouth_part_later=.3); p.place((LX - .10, y), 90); sit_pose(p, 2, 78, 5); seat_at(p, LOFT + .13); breathe(p, n, phase=ph)
    for sd, k in (('Left', 0), ('Right', .5)):
        pb = p.rig.pose.bones[B + sd + 'Leg']; q = pb.rotation_quaternion.copy()
        for f in range(1, n + 10, 8): pb.rotation_quaternion = q @ Euler((math.radians(11 * math.sin(2 * math.pi * (f / 52 + k + ph))), 0, 0)).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)
    return p

def appear(p, f):
    show(p.rig, f)

def s04a(n):
    c = cue('s04a', 1, True) - 2                       # she lands on "gayi"
    P = crowded(['maa', 'chhotu'], n); m = P['maa']; nod(m, [(1, 30, 6, -8), (c * .55, 46, 24, -6), (c, 50, 34, -4)])
    r = m.rig.rotation_euler.copy(); L = m.rig.location.copy()
    ease(m.rig, 'rotation_euler', [(1, r), (c * .30, r), (c * .58, (r.x, r.y - .08, r.z)), (c, (r.x, r.y - .62, r.z))]); fw = Vector((math.sin(r.z), -math.cos(r.z), 0)); ease(m.rig, 'location', [(1, L), (c * .28, L), (c * .56, L + fw * .20), (c, L + fw * .30 + Vector((-.20, .0, -.05)))]); show(m.rig, None, c)
    ch = P['chair']; cr = ch.rotation_euler.copy(); ease(ch, 'rotation_euler', [(1, cr), (c * .6, cr), (c, (cr.x, cr.y - .30, cr.z))]); show(ch, None, c)
    c2 = prop('plastic_monobloc_chair_01', (1.10, -.42, .30), 62, 1.0, (0, -1.45)); show(c2, c)
    q = make('maa', eyebrows_inner_up=.9, mouth_open=.25); q.place((.45, .10), -12); static(q); rest(q); bend(q, LeftUpLeg=(93, 0, 12), RightUpLeg=(122, 0, -8), LeftLeg=(-5, 0, 0), RightLeg=(-86, 0, 0), Spine=(6, 0, 0), LeftArm=(-6, 0, -34), RightArm=(26, 0, -30), RightForeArm=(56, 0, -10)); seat_at(q, .0); clamp_floor(q); show(q.rig, c)
    nod(q, [(1, 4, 0, 0), (c + 4, 18, 6, 0), (c + 14, 2, -4, 18), (n, 6, 0, 10)])
    st = plain('steel', (.78, .78, .80), .22, 1.0); g = cyl('glass', (0, -.045, .036), (0, .045, .036), .034, st); g.location = (.2, -.5, .036); ease(g, 'location', [(c, (.55, -.35, .036)), (n, (-.35, -.95, .036), 'SINE')], 'SINE'); show(g, c)
    r0 = g.rotation_euler.copy(); ease(g, 'rotation_euler', [(c, (r0.x, r0.y, .8)), (n, (r0.x, r0.y + 14, .3))], 'SINE')
    k = cam([(1, (.05, -1.75, 1.25), (.80, -.05, .95)), (c - 1, (.10, -1.65, 1.15), (.72, -.02, .90)), (c, (-.10, -2.05, .55), (.52, .0, .42)), (c + 3, (-.08, -2.02, .60), (.52, .0, .46)), (c + 6, (-.10, -2.04, .56), (.52, .0, .43)), (n, (-.02, -1.90, .58), (.52, .0, .46))], 25)
    for ob in (k, k.constraints[0].target):
        for cc in fc(ob):
            for kp in cc.keyframe_points:
                if abs(kp.co.x - (c - 1)) < .5: kp.interpolation = 'CONSTANT'

def s04b(n):
    shell(False, 'old'); bed, bz = old_bed(); al, ah = almirah(); tb, tz = table(); light_day(); city(False); cl = clutter(); fan = spin(prop('ceiling_fan', (.15, -.15, H - .52), 20), n)
    ch = prop('plastic_monobloc_chair_01', (.92, -.12, 0), CH); mt = box('mat', (-.88, .05, .012), (.80, 1.95, .02), stripe('chatai', (.62, .50, .26), (.35, .12, .10), 14, 1), .004)
    pl = [soft('op1', (-1.18, 1.22, bz + .02), (.48, .34, .11), cloth('oldpil', (.80, .74, .62))), soft('op2', (-.60, 1.22, bz + .02), (.42, .32, .10), cloth('oldpil', (.80, .74, .62)))]
    cl = [o for o in cl if not o.hide_render]; cal = [o for o in cl if o.name.startswith(('cal', 'cd'))]; cl = [o for o in cl if o not in cal] + [group('calg', cal)]; rope = [o for o in cl if o.name.startswith('rope')]; wall = [o for o in cl if o.name.startswith(('switch', 'swb', 'tube'))]; rest_ = [o for o in cl if o not in rope and o not in wall]
    f0 = cue('s04b', 1) - 4; order = [ch, mt] + pl + rest_ + [group('ropeg', rope), tb, bed, al]; rng = random.Random(2)
    for i, o in enumerate(order):
        f = int(f0 + i * (n - f0 - 26) / len(order)); L = o.location.copy(); R0 = o.rotation_euler.copy()
        ease(o, 'location', [(f, L, 'CUBIC'), (f + 13, L + Vector((rng.uniform(-.5, .5) - L.x * .3, -8.0, rng.uniform(.9, 1.8))))])
        for cc in fc(o):
            for kp in cc.keyframe_points: kp.easing = 'EASE_IN'
        ease(o, 'rotation_euler', [(f, R0), (f + 13, (R0.x + rng.uniform(-.5, .3), R0.y + rng.uniform(-.4, .4), R0.z + rng.uniform(-.7, .7)))]); show(o, None, f + 13)
    cam([(1, (-.25, -4.3, 1.75), (0, .3, 1.25)), (n, (.05, -3.7, 1.65), (0, .3, 1.25))], 24)

def built(*names):
    """The finished pieces that are already in the room before this shot."""
    D = {}
    if 'loft' in names: D['loft'] = loft()
    if 'dadi' in names: D['dadi'] = dadi_bed(); D['under'] = [prop('wooden_stool_01', (-1.18, -1.10, 0), 10), prop('brass_pot_02', (-1.18, -1.10, .44), 0, .8)]
    if 'fold' in names: D['fold'] = fold_bed()
    if 'stairs' in names: D['stairs'] = stairs()
    return D

def seq(objs, f, step, **k):
    for i, o in enumerate(objs): drop(o, f + i * step, **k)

def cut_cam(o, f):
    for ob in (o, o.constraints[0].target):
        for cc in fc(ob):
            for kp in cc.keyframe_points:
                if abs(kp.co.x - f) < .5: kp.interpolation = 'CONSTANT'

def s05(n):
    shell(True, 'old'); city(False); light_day(); P = loft(); a = cue('s05', 1); b = cue('s05', 2); e = cue('s05', 3)
    seq(P['posts'], 9, 5, d=(0, 0, 1.4)); seq(P['frame'], 20, 5, d=(0, 0, 1.2)); seq(P['slats'], 29, 2, d=(0, 0, .8), dur=6); seq(P['mats'], 53, 6, d=(0, 0, 1.0)); seq(P['quilts'], 65, 5, d=(0, 0, .9)); seq(P['pillows'], 74, 4, d=(0, 0, .8)); seq(P['lamps'], 82, 3, d=(.8, 0, 0)); seq(P['rail'], 86, 3, d=(.8, 0, 0))
    seq(P['rod'], b - 4, 1, d=(.9, 0, 0)); c = P['curtain'][0]; show(c, b + 2); ease(c, 'scale', [(b + 2, (1, 1, .04)), (b + 11, (1, 1, 1.05)), (b + 15, (1, 1, 1))])
    k = e - 5; r = on_loft('rohan', -.46, n); ck = on_loft('chhotu', .42, n, .3); show(r.rig, k); show(ck.rig, k); nod(r, [(1, 0, 0, 10), (k + 12, 0, 0, 34), (n, 4, 0, 30)]); nod(ck, [(1, 0, 0, -10), (k + 16, 0, 0, -36), (n, 6, 0, -30)])
    o = cam([(1, (1.15, -2.7, 1.75), (-.55, .15, 1.35)), (k - 1, (.95, -2.0, 2.15), (-.80, .15, 1.62)), (k, (1.35, -.55, 2.0), (-.85, -.02, 1.92)), (n, (1.10, -.40, 1.98), (-.85, -.02, 1.94))], 24); cut_cam(o, k - 1)
    dim((LX + .10, -.50, .01), (LX + .10, -.50, LOFT - .14), '5 FEET', 26, 64, (LX + .42, -.50, .80), .17)

def s06(n):
    shell(True, 'old'); city(False); light_day(); built('loft'); P = dadi_bed(); g = cue('s06', 1); h = cue('s06', 2)
    seq(P['base'], 9, 1, d=(0, -2.2, 0), dur=9)
    for o in P['drawers']: o.parent = P['base'][0]; o.location -= P['base'][0].location; show(o, 1)
    seq(P['mat1'], g - 2, 1, d=(0, -1.8, .3)); seq(P['mat2'], g + 9, 1, d=(0, -1.8, .3)); seq(P['pillow'], g + 18, 1, d=(0, -1.0, .2)); seq(P['handle'], g + 24, 3, d=(.8, 0, 0)); bl = P['bell'][0]; pop(bl, h - 2)
    k = h + 14; d = make('dadi', mouth_corner_puller=1.0, eyebrows_up=.4); d.place((LX - .10, .46), 90); sit_pose(d, 2, lap=False); bend(d, LeftArm=(25, 0, 16), RightArm=(24, 0, -16), LeftForeArm=(38, 0, 0), RightForeArm=(44, 0, 0)); seat_at(d, .48); breathe(d, n + 5); show(d.rig, k); nod(d, [(1, 0, 0, 0), (k + 12, -4, 0, -26), (n, -2, 5, -10)])
    up = d.rig.pose.bones[B + 'RightArm']; q0 = up.rotation_quaternion.copy(); q1 = Euler((math.radians(-34), 0, math.radians(-26))).to_quaternion(); fa = d.rig.pose.bones[B + 'RightForeArm']; e0 = fa.rotation_quaternion.copy(); e1 = Euler((math.radians(16), 0, math.radians(-14))).to_quaternion()
    for f, u in [(1, 0), (k + 3, 0), (k + 12, 1)] + [(k + 12 + i * 5, 1 - .10 * (i % 2)) for i in range(1, 8)]: up.rotation_quaternion = q0.slerp(q1, u); up.keyframe_insert('rotation_quaternion', frame=f); fa.rotation_quaternion = e0.slerp(e1, u); fa.keyframe_insert('rotation_quaternion', frame=f)
    bpy.context.scene.frame_set(k + 12); bpy.context.view_layer.update(); hand = d.rig.matrix_world @ d.rig.pose.bones[B + 'RightHand'].tail; print('hand', hand); bl.location = (hand.x, hand.y, min(1.02, hand.z - .02)); L_ = LOFT - .14 - bl.location.z; kc = bl.children[2]; kc.scale.z = L_ / (LOFT - .14 - .98 - .10); kc.location.z = L_ / 2
    bpy.context.scene.frame_set(1)
    for i, f in enumerate(range(k + 13, n + 6, 4)): bl.rotation_euler.y = .28 * (-1) ** i * max(.25, 1 - i / 12); bl.keyframe_insert('rotation_euler', frame=f)
    bl.rotation_euler.y = 0; bl.keyframe_insert('rotation_euler', frame=k + 11)
    o = cam([(1, (1.2, -1.9, 1.05), (-1.0, .25, .62)), (k - 1, (.65, -1.45, 1.0), (-1.0, .15, .55)), (k, (.70, -.55, 1.12), (-.80, .34, .86)), (n, (.52, -.42, 1.10), (-.80, .34, .90))], 24); cut_cam(o, k - 1)

def s07(n):
    shell(True, 'old'); city(False); light_day(); built('loft', 'dadi'); P = fold_bed(); w = cue('s07', 1); t = cue('s07', 2); b = cue('s07', 3)
    seq(P['case'], 8, 4, d=(0, 0, 1.0)); h = P['hinge']; drop(h, w + 2, d=(0, -1.6, 0), dur=9); tb, lg = P['tablehinge'], P['leghinge']; q = math.pi / 2
    ease(tb, 'rotation_euler', [(t - 2, (-q, 0, 0)), (t + 8, (.05, 0, 0)), (t + 11, (0, 0, 0)), (b - 9, (0, 0, 0)), (b - 2, (-q, 0, 0))]); ease(lg, 'rotation_euler', [(t - 2, (q, 0, 0)), (t + 8, (-.05, 0, 0)), (t + 11, (0, 0, 0)), (b - 9, (0, 0, 0)), (b - 2, (q, 0, 0))])
    z = .30 + .46 + .015; it = [prop('jug_01', (1.25, .98, z), 30, .75), prop('book_encyclopedia_set_01', (.92, 1.02, z), 0, .5)]
    for i, o in enumerate(it): pop(o, t + 11 + i * 3, 5); show(o, None, b - 10)
    ease(h, 'rotation_euler', [(b - 1, (0, 0, 0), 'QUAD'), (b + 10, (q, 0, 0), 'SINE'), (b + 13, (q - .06, 0, 0), 'SINE'), (b + 16, (q, 0, 0))])
    k = b + 18; p = make('papa', eye_closure=1, mouth_corner_puller=.7); p.place((0, 0)); static(p); rest(p); bend(p, LeftArm=(-62, 0, 0), RightArm=(-62, 0, 0), LeftForeArm=(118, 0, 0), RightForeArm=(118, 0, 0), RightUpLeg=(38, 0, -4), RightLeg=(-62, 0, 0)); lie(p, (1.045, .24), 180, 0, .47); breathe(p, n, 2, 70); show(p.rig, k)
    o = cam([(1, (-.35, -1.75, 1.45), (.85, .95, 1.02)), (b - 1, (-.10, -1.45, 1.45), (.92, .85, .95)), (k - 1, (-.25, -1.95, 1.65), (.85, .5, .70)), (k, (.15, -1.30, 1.55), (1.02, .30, .52)), (n, (.25, -1.15, 1.50), (1.02, .30, .55))], 24); cut_cam(o, k - 1)

def s08(n):
    shell(True, 'old'); city(False); light_day(); built('loft', 'dadi', 'fold'); P = stairs(); a = cue('s08', 1); b = cue('s08', 2); c = cue('s08', 3)
    for o in P['treads']: pass
    seq(P['steps'], 9, 5, d=(0, -1.9, .35), dur=8)
    for i, o in enumerate(P['fronts']):
        drop(o, 33 + i * 2, d=(0, -.9, 0), dur=6); L = o.location.copy(); f = a + i * 6
        ease(o, 'location', [(f, L), (f + 6, L + Vector((0, -.30, 0))), (b - 12 + i * 2, L + Vector((0, -.30, 0))), (b - 5 + i * 2, L)])
    g = P['bed']; drop(g, 38, d=(0, -.9, 0), dur=6); L = g.location.copy(); ease(g, 'location', [(b + 2, L), (b + 16, L + Vector((0, -.66, 0))), (b + 19, L + Vector((0, -.62, 0)))])
    k = c - 3; q = make('gudiya', mouth_corner_puller=1.0, eyebrows_up=.5); q.place((.05, .74), 0); sit_pose(q, 0, 42, 6, False); bend(q, LeftArm=(-70, 0, 0), RightArm=(-70, 0, 0), LeftForeArm=(14, 0, 0), RightForeArm=(14, 0, 0)); seat_at(q, .24); show(q.rig, k)
    z0 = q.rig.location.z
    for f, d in ((k, .22), (k + 5, .0), (k + 9, .10), (k + 13, 0)): q.rig.location.z = z0 + d; q.rig.keyframe_insert('location', frame=f)
    nod(q, [(1, 0, 0, 0), (k + 10, -6, 6, 0), (k + 20, 0, -6, 0), (n, -4, 5, 0)])
    o = cam([(1, (.75, -2.2, 1.55), (-.15, 1.0, .85)), (b - 1, (.45, -1.75, 1.45), (-.10, 1.0, .75)), (k - 1, (.35, -1.6, 1.35), (-.05, .8, .55)), (k, (.30, -1.35, .95), (.0, .65, .48)), (n, (.18, -1.15, .92), (.0, .65, .50))], 24); cut_cam(o, k - 1)

def five(n, evening=True, papa=True):
    """The finished room with five people in their own beds."""
    shell(True, 'old'); finished(False, True, True); city(evening); Q = {}
    if evening: light_eve()
    else: light_day()
    Q['rohan'] = on_loft('rohan', -.46, n); Q['chhotu'] = on_loft('chhotu', .42, n, .3)
    if papa: p = Q['papa'] = make('papa', mouth_corner_puller=.6); p.place((0, 0)); static(p); rest(p); bend(p, LeftArm=(-62, 0, 0), RightArm=(-62, 0, 0), LeftForeArm=(118, 0, 0), RightForeArm=(118, 0, 0), RightUpLeg=(38, 0, -4), RightLeg=(-62, 0, 0)); lie(p, (1.045, .24), 180, 0, .47); breathe(p, n, 2, 70)
    q = Q['gudiya'] = make('gudiya', mouth_corner_puller=1.0); q.place((.05, .74), 0); sit_pose(q, 0, 42, 6); seat_at(q, .24); breathe(q, n)
    return Q

def light_eve(k=1.0):
    world((.20, .22, .38), .8, (.012, .018, .045)); area((-.2, -3.6, 2.9), (0, .2, .9), 78 * k, 2.4, (1, .80, .58)); area((0, 0, H - .04), (0, 0, 0), 26 * k, 1.6, (1, .78, .52)); area((R + .5, -.2, 1.6), (0, 0, .8), 16 * k, 1.0, (.5, .65, 1))

def s09a(n):
    Q = five(n); d = make('dadi', mouth_corner_puller=1.0, eyebrows_up=.4); d.place((LX - .10, -.86), 62); sit_pose(d, 2, lap=False); bend(d, LeftArm=(25, 0, 16), RightArm=(24, 0, -16), LeftForeArm=(38, 0, 0), RightForeArm=(44, 0, 0)); seat_at(d, .48); breathe(d, n + 5)
    cam([(1, (.55, -4.0, 1.85), (0, .3, 1.25)), (n, (.42, -3.3, 1.70), (-.02, .3, 1.20))], 24)

def s09b(n):
    shell(True, 'old'); finished(False, True, True); city(True); light_eve(.9); area((.5, -1.2, 1.5), (-.8, 0, 1.0), 14, .7, (1, .85, .68))
    d = make('dadi', mouth_open=0, eyebrows_inner_up=.8, eyebrows_up=.4, mouth_corner_puller=.45); d.place((LX - .10, .46), 78); sit_pose(d, 2, lap=False); bend(d, LeftArm=(25, 0, 16), RightArm=(24, 0, -16), LeftForeArm=(38, 0, 0), RightForeArm=(44, 0, 0)); seat_at(d, .48); breathe(d, n + 5); a = cue('s09b', 1); lips(d, 's09b', 1)
    nod(d, [(1, 6, 0, -8), (a - 14, 4, 0, -6), (a - 2, -2, 4, 30), (a + 26, 2, -4, 34), (a + 50, -3, 5, 30), (n + 5, 0, 0, 32)])
    cam([(1, (.55, -.10, 1.20), (-.82, .44, 1.00)), (n, (.28, .0, 1.18), (-.82, .44, 1.02))], 34, 4.0)

def maa_stand(n, xy=(1.02, -.62), face_=-48, **w):
    p = make('maa', **w); p.place(xy, face_); static(p); rest(p); bend(p, LeftArm=(24, 0, 10), RightArm=(24, 0, -10), LeftForeArm=(58, 0, 10), RightForeArm=(64, 0, -10), LeftUpLeg=(4, 0, 2), LeftLeg=(-8, 0, 0)); breathe(p, n + 5); return p

def s09c(n):
    shell(True, 'old'); finished(False, True, True); city(True); light_eve(.9); area((.1, -2.0, 1.7), (1.0, -.5, 1.3), 14, .7, (1, .85, .68))
    p = maa_stand(n, mouth_open=0, mouth_corner_puller=.7, eyebrows_inner_up=.6); lips(p, 's09c', 0, .6); a = cue('s09c', 0)
    nod(p, [(1, 2, 0, 0), (a + 14, -2, 6, -10), (a + 34, 10, -5, 6), (a + 60, 4, 4, -4), (n + 5, 12, 6, 4)])
    cam([(1, (.22, -1.75, 1.46), (1.0, -.60, 1.30)), (n, (.36, -1.58, 1.44), (1.0, -.60, 1.32))], 34, 4.0)

def s10a(n):
    shell(True, 'old'); finished(False, False, False); city(False); light_day(); r = make('rohan'); r.place((.10, -.30), 150); r.idle(1, n + 5); soften_shoulders(r, .4); b = cue('s10a', 1); r.turn(b - 12, b + 6, 96)
    cam([(1, (-.95, -2.9, 1.60), (.15, .5, 1.15)), (b - 6, (-.90, -2.6, 1.55), (.30, .4, 1.15)), (b + 14, (-.85, -1.75, 1.45), (1.35, -.05, 1.42)), (n, (-.65, -1.45, 1.45), (1.45, -.10, 1.45))], 24)

def facade():
    """The outside of the building around the window."""
    m = tex('facade', 'painted_plaster_wall', 2.2, tint=(.95, .60, .34), val=1.0, rough=.9); x = R + .12; y0, y1 = WY; z0, z1 = WZ; T = .14
    for a, b, c, d in ((-7, y0, -4, 8), (y1, 7, -4, 8), (y0, y1, -4, z0), (y0, y1, z1, 8)): box('fa', (x + T / 2 - .06, (a + b) / 2, (c + d) / 2), (T, b - a, d - c), m, 0)
    wh = plain('band', (.88, .82, .70), .8); fr = plain('winframe', (.16, .33, .36), .5); dk = plain('darkwin', (.05, .07, .08), .08); ir = plain('iron', (.12, .11, .10), .5, .6)
    for z in (-.35, 2.75, 5.85): box('bnd', (x + .10, 0, z), (.16, 14, .14), wh)
    for wy in (-4.0, -.45, 3.1):
        for wz in (-1.7, 1.45, 4.5):
            if wy == -.45 and wz == 1.45: continue
            box('w', (x + .085, wy, wz), (.03, 1.0, 1.15), dk, 0)
            for a, b in (((x + .10, wy, wz + .6), (.08, 1.16, .08)), ((x + .13, wy, wz - .6), (.16, 1.2, .07)), ((x + .10, wy - .54, wz), (.08, .08, 1.2)), ((x + .10, wy + .54, wz), (.08, .08, 1.2)), ((x + .10, wy, wz), (.05, .05, 1.15))): box('wf', a, b, fr)
            box('chh', (x + .30, wy, wz + .80), (.50, 1.5, .06), wh)
            for i in range(9): cyl('br', (x + .14, wy - .44 + i * .11, wz - .56), (x + .14, wy - .44 + i * .11, wz + .56), .007, ir, 6)
    for i, (wy, c) in enumerate(((2.75, COL['dadi']), (3.1, (.85, .8, .7)), (3.45, COL['papa']), (-4.2, COL['gudiya']), (-3.8, COL['chhotu']))): hang(f'fw{i}', 0, 0, 0, .3, .5, cloth(f'fw{i}', c), i).matrix_world = Matrix.Translation((x + .52, wy, .80)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')
    for yy in (2.75 - .35, -4.0): cyl('ln', (x + .52, yy - .3, .80), (x + .52, yy + 1.5, .80), .005, ir, 6)
    cyl('pipe', (x + .16, 1.45, -4), (x + .16, 1.45, 8), .05, plain('pipe', (.45, .36, .28), .7)); prop('potted_plant_02', (x + .30, -4.2, -2.3 + .02), 0, .5)

def s10b(n):
    c = cue('s10b', 1, True) - 7; shell(True, 'big'); facade(); W_ = window_bed(); root = W_['root']; world((.62, .78, 1.0), .7, (.60, .78, .96))
    for k in ('mat', 'quilt', 'pillow', 'plants', 'radio', 'fairy'):
        for o in W_[k]: show(o, 9999); [setattr(x, 'hide_render', True) for x in fam_of(o)]
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 4.2; s.color = (1, .84, .62); s.angle = .02; so = link(bpy.data.objects.new('sun', s)); so.rotation_euler = Vector((-1, .55, -.62)).to_track_quat('-Z', 'Y').to_euler(); area((-.2, -1.0, 2.6), (.8, -.4, .8), 60, 1.2, (1, .8, .6))
    ease(root, 'location', [(1, (-WD - .05, 0, 0)), (c - 12, (-WD - .05, 0, 0)), (c - 9, (-WD - .12, 0, 0), 'CUBIC'), (c, (.05, 0, 0), 'SINE'), (c + 4, (-.015, 0, 0), 'SINE'), (c + 8, (0, 0, 0))])
    root.location = (-WD - .05, 0, 0)
    for i, f in enumerate(range(c - 34, c - 14, 3)): root.delta_location = (0, .012 * (-1) ** i, .008 * (-1) ** (i // 2)); root.keyframe_insert('delta_location', frame=f)
    root.delta_location = (0, 0, 0); root.keyframe_insert('delta_location', frame=c - 36); root.keyframe_insert('delta_location', frame=c - 12)
    r = make('rohan', mouth_compression=.6); r.place((.55, -.45), 90); static(r); rest(r); bend(r, LeftArm=(6, 0, 66), RightArm=(6, 0, -66), LeftForeArm=(8, 0, 8), RightForeArm=(8, 0, -8), LeftUpLeg=(34, 0, 0), LeftLeg=(-22, 0, 0), RightUpLeg=(-16, 0, 0), RightLeg=(-10, 0, 0), Spine=(14, 0, 0))
    L = r.rig.location.copy(); ease(r.rig, 'location', [(1, L), (c - 12, L + Vector((-.06, 0, -.03))), (c, L + Vector((.42, 0, -.03)))])
    dust = plain('dust', (.80, .72, .60), 1.0); rg = random.Random(3)
    for i in range(26):
        y = rg.uniform(WY[0], WY[1]); z = WZ[0] - .1 if i % 2 else WZ[1] + .1; d = box('d', (0, 0, 0), (.03 * rg.uniform(.4, 1.2),) * 3, dust, 0); show(d, c - 7); a = Vector((R + .25, y, z)); v = Vector((rg.uniform(.3, 1.1), rg.uniform(-.4, .4), rg.uniform(-.1, .5)))
        for f in range(c - 7, n + 1, 4): t = (f - c + 7) / 30; d.location = a + v * t + Vector((0, 0, -4.9 * t * t)); d.keyframe_insert('location', frame=f)
    cam([(1, (5.3, -2.9, 1.0), (1.7, -.35, 1.30)), (c - 9, (5.0, -2.75, 1.05), (1.7, -.35, 1.28)), (c + 3, (4.7, -2.55, 1.10), (1.95, -.40, 1.25)), (n, (4.4, -2.35, 1.15), (1.95, -.40, 1.25))], 30)

def s11(n):
    shell(True, 'big', True); finished(False, False, False); city(False); light_day(); P = window_bed(); a = cue('s11', 0); b = cue('s11', 1); c = cue('s11', 2)
    seq(P['mat'], a + 4, 1, d=(-1.2, 0, .5)); seq(P['quilt'], a + 14, 1, d=(-1.0, 0, .6)); seq(P['pillow'], b, 5, d=(-1.0, 0, .5)); pop(P['plants'][0], b + 14); pop(P['plants'][1], b + 18); pop(P['radio'][0], b + 23); show(P['fairy'][0], c)
    cam([(1, (-.75, -1.75, 1.62), (1.75, -.35, 1.05)), (c, (-.35, -1.45, 1.55), (1.80, -.40, 1.05)), (n, (-.05, -1.25, 1.50), (1.85, -.42, 1.08))], 24)
    x = R - .06; dim((x, WY[1] - .02, WZ[0] + .22), (x, WY[0] + .02, WZ[0] + .22), '6 FEET', a, c - 4, (x - .02, -.80, WZ[0] + .40), .20, .009); dim((R + .0, -.17, WZ[0] + .26), (R + WD - .02, -.17, WZ[0] + .26), '2.5 FEET', b, c - 4, (R + .44, -.17, WZ[0] + .60), .19, .009)

def maa_sleep(n, z=WZ[0] + .15, x=R + .36, roll=0, **w):
    p = make('maa', **dict(dict(eye_closure=1, mouth_corner_puller=.75), **w)); p.place((0, 0)); static(p); rest(p); belly(p); bend(p, LeftUpLeg=(9, 0, 4), LeftLeg=(-15, 0, 0), RightUpLeg=(5, 0, -2), RightLeg=(-9, 0, 0)); [setattr(o, 'hide_render', True) for o in p.rig.children_recursive if 'skirt' in o.name.lower()]; lie(p, (x, -.38), 0, roll, z); breathe(p, n + 5, 2.4, 105); return p

def s12(n):
    shell(True, 'big', True); finished(False, False, False); city(True); P = window_bed(); [setattr(x, 'hide_render', True) for x in P['quilt'] + P['pillow'][1:]]; world((.12, .17, .36), .8, (.012, .02, .06))
    s = bpy.data.lights.new('moon', 'SUN'); s.energy = 1.6; s.color = (.55, .70, 1); s.angle = .03; so = link(bpy.data.objects.new('moon', s)); so.rotation_euler = Vector((-1, .30, -.75)).to_track_quat('-Z', 'Y').to_euler()
    area((-.6, -1.9, 2.4), (1.8, -.2, .8), 26, 1.4, (1, .74, .48)); point((R + .55, .30, 1.62), 5, (1, .66, .34), .08); area((R - .45, -.25, 1.75), (R + .38, .22, .85), 5, .35, (1, .80, .62)); m = bpy.data.objects.new('mn', bpy.data.meshes.new('mn')); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.42); bm.to_mesh(m.data); bm.free(); link(m); m.location = (19, 3.4, 5.6); m.data.materials.append(plain('moonm', (.95, .95, .85), .5, 0, 5.0))
    for o in bpy.data.objects:
        if o.name.startswith('bld'): o.location.z -= 4.6
    p = maa_sleep(n); nod(p, [(1, 4, 0, -20), (n, 6, 3, -24)]); blanket('wbk', [p], (R + .01, R + WD - .02, WY[0] + .03, -.16), WZ[0] + .15, stripe('q_maa', COL['maa'], (.85, .66, .30), 6, 1), n + 5)
    cam([(1, (-.55, -1.70, 1.75), (1.78, -.30, .98)), (n, (.62, -.72, 1.55), (1.86, .10, .88))], 26)

def pile(n, wake=False):
    shell(True, 'big', True); finished(False, False, False); city(False); light_day(.9); P = window_bed(); [setattr(x, 'hide_render', True) for x in P['quilt'] + P['plants'] + P['pillow'][1:]]; z = WZ[0] + .15; Q = {}
    m = Q['maa'] = maa_sleep(n, z, R + .50); nod(m, [(1, 6, 0, -16), (n, 8, 2, -18)])
    g = Q['gudiya'] = make('gudiya', eye_closure=1, mouth_corner_puller=.5); g.place((0, 0)); static(g); rest(g); curl(g, .45); lie(g, (R + .17, -.42), 0, -70, z); breathe(g, n, phase=.3)
    d = Q['dadi'] = make('dadi', eye_closure=1); d.place((R + .20, WY[0] + .26), 180); static(d); rest(d); belly(d); bend(d, LeftUpLeg=(93, 0, 3), RightUpLeg=(93, 0, -3), LeftLeg=(-5, 0, 0), RightLeg=(-5, 0, 0)); seat_at(d, z - .02); clamp_floor(d, z); breathe(d, n, phase=.6); nod(d, [(1, 24, 12, 0), (n * .5, 32, 15, 0), (n, 26, 12, 0)])
    bk = blanket('pbk', [m, g, d], (R + .01, R + WD - .02, WY[0] + .52, -.12), z, stripe('q_maa', COL['maa'], (.85, .66, .30), 6, 1), n + 5)
    c = Q['chhotu'] = make('chhotu', eye_closure=1, mouth_open=.4); c.place((0, 0)); static(c); rest(c); curl(c, 1.4); lie(c, (R + .36, -.50), 176, 62, z + .16); breathe(c, n, phase=.5)
    p = Q['papa'] = make('papa', eye_closure=1, mouth_open=.7); p.place((R - .22, -.10), -90); static(p); rest(p); bend(p, LeftUpLeg=(93, 0, 10), RightUpLeg=(93, 0, -8), LeftLeg=(-5, 0, 0), RightLeg=(-5, 0, 0), LeftArm=(27, 0, 6), RightArm=(27, 0, -6), LeftForeArm=(50, 0, 4), RightForeArm=(56, 0, -4), Spine=(-6, 0, 0)); seat_at(p, .0); breathe(p, n, 2.6, 72); nod(p, [(1, -26, 10, 0), (n * .5, -32, 12, 0), (n, -26, 10, 0)])
    r = Q['rohan'] = make('rohan', eye_closure=1); r.place((R - .22, -.66), -90); static(r); rest(r); bend(r, LeftUpLeg=(128, 0, 8), RightUpLeg=(94, 0, -10), LeftLeg=(-90, 0, 0), RightLeg=(-5, 0, 0), LeftArm=(26, 0, 14), RightArm=(26, 0, -14), LeftForeArm=(40, 0, 8), RightForeArm=(40, 0, -8), Spine=(2, 0, 0)); seat_at(r, .0); breathe(r, n, phase=.8); nod(r, [(1, 10, 30, 0), (n, 13, 34, 0)])
    return Q

def s13(n):
    k = cue('s13', 1) - 4; Q = pile(n)
    for w in ('papa', 'rohan'): show(Q[w].rig, k)
    o = cam([(1, (.75, -1.2, 1.95), (-.85, .1, 1.55)), (k - 1, (.55, -1.5, 1.75), (-.55, .5, .80)), (k, (-.30, -1.90, 2.05), (1.48, -.36, .66)), (n, (-.12, -1.62, 2.02), (1.52, -.34, .70))], 24); cut_cam(o, k - 1)

def s14(n):
    Q = pile(n); m = Q['maa']
    for kb in m.mesh.data.shape_keys.key_blocks:
        if 'closure' in kb.name:
            for f, v in ((1, 1), (int(n * .45), 1), (int(n * .52), .15), (n, .1)): kb.value = v; kb.keyframe_insert('value', frame=f)
    cam([(1, (-.12, -1.62, 2.02), (1.52, -.34, .70)), (int(n * .40), (.02, -1.38, 2.06), (1.56, -.40, .62)), (int(n * .75), (.28, -1.08, 2.12), (1.66, -.44, .58)), (n, (.30, -1.05, 2.12), (1.66, -.44, .58))], 23)

SH = {k: v for k, v in globals().items() if k[0] == 's' and k[1:3].isdigit()}

if __name__ == '__main__':
    shot, out, fr = sys.argv[1:4]; T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timing.json'))); n = T[shot]
    s = toon.reset(int(os.environ.get('SAMPLES', 24))); s.render.resolution_x, s.render.resolution_y = 720, 1280; s.render.resolution_percentage = int(os.environ.get('PCT', 100))
    s.view_settings.look = 'AgX - Medium High Contrast' if False else 'AgX - High Contrast'; s.view_settings.exposure = .35
    s.render.use_motion_blur = os.environ.get('BLUR', '1') == '1' and shot in ('s04a', 's04b', 's05', 's06', 's07', 's08', 's10b', 's11'); s.cycles.diffuse_bounces = 2; s.cycles.max_bounces = 5; s.cycles.adaptive_threshold = .03
    t = time.time(); globals()[shot](n); print('SETUP', shot, round(time.time() - t, 1), flush=True)
    if fr == 'cues':
        json.dump(sorted(CUES, key=lambda c: c[1]), open(os.path.join(out, shot + '.json'), 'w')); sys.exit()
    fs = [f for part in fr.split(',') for f in (range(int(part.split('-')[0]), min(n, int(part.split('-')[1].split('/')[0])) + 1, int(part.split('/')[1])) if '-' in part else [int(part) if '.' not in part else max(1, round(float(part) * n))])]
    os.makedirs(out, exist_ok=True)
    for f in fs:
        q = os.path.join(out, f'{shot}_{f:04d}.png')
        if os.path.exists(q) or os.path.exists(q[:-3] + 'jpg'): continue
        t = time.time(); s.frame_set(f); s.render.filepath = q; bpy.ops.render.render(write_still=True); print('FRAME', shot, f, round(time.time() - t, 1), flush=True)
