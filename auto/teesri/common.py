"""Shared bits for the shots: people that can be posed, lights, camera, walking bodies."""
import os, sys, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lib')]
try: import bpy
except ImportError: bpy = None
import numpy as np
if bpy: from mathutils import Vector, Matrix, Quaternion, Euler
B = 'mixamorig:'; FPS = 24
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

def spin(p, bone, deg, axis=(0, 0, 1)):
    pb = p.rig.pose.bones[B + bone]; M = pb.matrix.copy(); h = M.translation.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()


def chest(r, up=0.0, turn=0.0, sh=0.0):
    """up: ribs lift with a held breath (degrees), turn: upper body rolls to his left, sh: shoulders pulled up."""
    spin(r, 'Spine1', -up, (1, 0, 0)); spin(r, 'Neck', up * .8, (1, 0, 0))
    if turn: spin(r, 'Spine1', turn * .5, (0, 0, 1)); spin(r, 'Spine2', turn * .5, (0, 0, 1))
    if sh:
        for q, k in (('Left', 1), ('Right', -1)): spin(r, q + 'Shoulder', k * sh, (0, 1, 0) if False else tuple(r.rig.pose.bones[B + 'Spine2'].matrix.to_3x3() @ Vector((0, 0, 1))))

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

def old_teeth(p, a=(.10, .055, .025), b_=(.62, .47, .27)):
    """Long-dead teeth: yellow-brown, uneven stains, dark gums."""
    o = next(k for k in p.kids if 'teeth' in k.name); m = o.data.materials[0]; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 130; n.inputs['Detail'].default_value = 5; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (*b_, 1); nt.links.new(n.outputs['Fac'], r.inputs[0])
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(src, x.inputs[6]); nt.links.new(r.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .22

