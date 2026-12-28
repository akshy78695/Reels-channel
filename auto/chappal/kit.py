"""The 10 x 10 ft room of makeover reel 1: before, the build pieces, after. Metres; the front (-Y) side is open to the camera."""
import os, math, json, random
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
from fam import cloth, B
A = os.environ.get('ASSETS', '/home/user/sa')
IDX = json.load(open(A + '/index.json'))
R = 1.525; H = 3.0
LOFT = 1.55; LX = -0.72           # loft bed height and its inner edge
WY = (-1.35, 0.48); WZ = (0.55, 1.9); WD = 0.76       # window bed: along y, up z, how far it sticks out


def link(o): bpy.context.collection.objects.link(o); return o


def tex(name, folder, size=1.0, tint=None, rot=(0, 0, 0), rough=None, sat=1.0, val=1.0, bump=0.6):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / size,) * 3; mp.inputs['Rotation'].default_value = rot
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    def im(f, nc):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{A}/textures/{folder}/{f}.jpg', check_existing=True)
        t.projection = 'BOX'; t.projection_blend = 0.05
        if nc: t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs[0], t.inputs[0]); return t
    c = im('color', False); out = c.outputs[0]
    h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val
    nt.links.new(out, h.inputs['Color']); out = h.outputs[0]
    if tint:
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        x.inputs[7].default_value = (*tint, 1); nt.links.new(out, x.inputs[6]); out = x.outputs[2]
    nt.links.new(out, b.inputs['Base Color'])
    if rough is None: nt.links.new(im('rough', True).outputs[0], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough
    return m


def plain(name, rgb, rough=0.6, metal=0.0, emit=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m


def glass():
    m = bpy.data.materials.get('glass')
    if m: return m
    m = bpy.data.materials.new('glass'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.08
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.02
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m


def stripe(name, c1, c2, scale=9.0, axis=0, c3=None):
    """A striped cotton chadar."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = cloth(name, c1); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = scale; nt.links.new(sp.outputs[axis], mu.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(mu.outputs[0], fr.inputs[0])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    e[0].color = (*c1, 1); e[1].position = 0.55; e[1].color = (*c2, 1); x = e.new(0.75); x.color = (*(c3 or c1), 1); y = e.new(0.82); y.color = (*c2, 1)
    nt.links.new(fr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); return m


W = lambda ax: tex('oak_' + ax, 'oak_veneer_01', 0.9, rough=0.45, sat=1.05, val=1.25,
                   rot={'z': (0, 0, 0), 'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0)}[ax])


def box(name, c, s, m, bev=0.006, parent=None):
    """Box with its centre at c and full size s (each a hair different, so touching faces never fight)."""
    box.k = (getattr(box, 'k', 0) + 7) % 23; s = tuple(v + .0002 + .00012 * ((box.k + 5 * i) % 23) for i, v in enumerate(s))
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = c; me.materials.append(m)
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(s) * 0.45); b.segments = 2
    if parent: o.parent = parent
    return o


def soft(name, c, s, m, puff=0.35):
    """A mattress, pillow or cushion: a rounded box."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=5, use_grid_fill=True)
    for v in bm.verts:
        x, y, z = v.co * 2
        f = max(0, 1 - x ** 6) ** .5 * max(0, 1 - y ** 6) ** .5
        v.co.z *= (1 - puff) + puff * f
    bmesh.ops.scale(bm, vec=s, verts=bm.verts); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.location = c; me.materials.append(m)
    b = o.modifiers.new('b', 'BEVEL'); b.width = min(s) * 0.25; b.segments = 3; b.angle_limit = 0.9
    u = o.modifiers.new('s', 'SUBSURF'); u.levels = u.render_levels = 1
    return o


def cyl(name, a, b, r, m, verts=16):
    a, b = Vector(a), Vector(b); d = b - a
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = link(bpy.data.objects.new(name, me)); o.location = (a + b) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); me.materials.append(m); return o


def prop(model, loc, yaw=0, scale=1.0, tip=(0, 0)):
    """A Poly Haven model standing at loc."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{A}/{IDX['models'][model]['file']}")
    new = [o for o in bpy.data.objects if o not in before]
    e = link(bpy.data.objects.new(model, None)); mn = Vector((9, 9, 9)); mx = -mn
    bpy.context.view_layer.update()
    for o in new:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    off = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in new:
        if o.parent is None: o.parent = e; o.location -= off
    e.location = loc; e.rotation_euler = (tip[0], tip[1], math.radians(yaw)); e.scale = (scale,) * 3
    return e


def group(name, objs):
    e = link(bpy.data.objects.new(name, None))
    for o in objs:
        if o.parent is None: o.parent = e
    return e


