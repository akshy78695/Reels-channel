"""Blender helpers for the cel-shaded cartoon look (toon materials, black outlines, camera, keys).
Used by each reel's shots.py: from toon import *
"""
import bpy, math, random
from mathutils import Vector

FPS = 30
W, H = 1080, 1920


def reset(samples=None):
    import os
    samples = samples or int(os.environ.get('SAMPLES', 8))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.05
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 1
    s.cycles.glossy_bounces = 1
    s.cycles.transmission_bounces = 1
    s.cycles.transparent_max_bounces = 8
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.blur_glossy = 1.0
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.resolution_percentage = 100
    s.render.fps = FPS
    s.render.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'AgX'
    try:
        s.view_settings.look = 'AgX - High Contrast'
    except Exception:
        pass
    s.render.film_transparent = False
    s.render.use_persistent_data = True
    s.render.use_motion_blur = True          # people and cameras move smoothly, like a filmed shot
    s.render.motion_blur_shutter = 0.5
    s.view_settings.exposure = 0.55
    s.render.resolution_percentage = int(__import__('os').environ.get('PCT', 75))
    w = bpy.data.worlds.new('W'); s.world = w
    MATS.clear()
    return s


def world(col, strength=1.0):
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*col, 1)
    bg.inputs['Strength'].default_value = strength
    return bg


MATS = {}


def mat(name, col, rough=0.75, emit=0.0, metal=0.0, emit_col=None):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*(emit_col or col), 1)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m
    return m


def emis(name, col, strength):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1)
    e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    MATS[name] = m
    return m


def stripes(name, c1, c2, scale=8.0, axis='Z', rough=0.6, metal=0.3):
    """Two-colour bands along an axis (shutters, police tape)."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = scale
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (*c1, 1); mix.inputs[7].default_value = (*c2, 1)
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    nt.links.new(sep.outputs[axis], mul.inputs[0])
    nt.links.new(mul.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    MATS[name] = m
    return m


def outline_mat():
    if 'Outline' in MATS:
        return MATS['Outline']
    m = bpy.data.materials.new('Outline'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mix = nt.nodes.new('ShaderNodeMixShader')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.004, 0.004, 0.006, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    lp = nt.nodes.new('ShaderNodeLightPath')
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs['Backfacing'], inv.inputs[1])
    nt.links.new(inv.outputs[0], mm.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mm.inputs[1])
    nt.links.new(mm.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs[0])
    m.use_backface_culling = False
    MATS['Outline'] = m
    return m


def finish(o, m, bevel=0.0, outline=0.0, smooth=False):
    if m is not None:
        o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'
    if outline and not __import__('os').environ.get('NOOL'):
        n = len(o.data.materials)
        o.data.materials.append(outline_mat())
        so = o.modifiers.new('ol', 'SOLIDIFY'); so.thickness = outline; so.offset = 1
        so.use_flip_normals = True; so.material_offset = n; so.use_rim = False
    return o


def _apply_scale(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)


def box(name, loc, size, m, bevel=0.015, outline=0.012, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; _apply_scale(o)
    return finish(o, m, bevel, outline)


def cyl(name, loc, r, depth, m, rot=(0, 0, 0), verts=24, outline=0.01, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return finish(o, m, bevel, outline)


def sph(name, loc, r, m, scale=(1, 1, 1), outline=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale; _apply_scale(o)
    return finish(o, m, 0, outline, smooth=True)


def cone(name, loc, r1, r2, depth, m, rot=(0, 0, 0), outline=0.008):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return finish(o, m, 0, outline, smooth=True)


def plane(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1); _apply_scale(o)
    o.data.materials.append(m)
    return o


def torus(name, loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=16, minor_segments=8,
                                     location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def wire(name, pts, r, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, xyz in zip(sp.points, pts):
        p.co = (*xyz, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    return o


def sag(a, b, drop, n=16):
    a, b = Vector(a), Vector(b)
    return [tuple(a.lerp(b, i / (n - 1)) - Vector((0, 0, drop * 4 * (i / (n - 1)) * (1 - i / (n - 1))))) for i in range(n)]


def light(kind, loc, energy, col=(1, 1, 1), size=0.1, rot=(0, 0, 0), name=None):
    ld = bpy.data.lights.new(name or kind, kind)
    ld.energy = energy; ld.color = col
    if kind in ('POINT', 'SPOT'):
        ld.shadow_soft_size = size
    elif kind == 'AREA':
        ld.size = size
    elif kind == 'SUN':
        ld.angle = size
    o = bpy.data.objects.new(name or kind, ld); o.location = loc; o.rotation_euler = rot
    bpy.context.collection.objects.link(o)
    return o


def camera(lens=30):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.clip_end = 400; cd.clip_start = 0.05
    o = bpy.data.objects.new('Cam', cd); bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    tgt = bpy.data.objects.new('Tgt', None); bpy.context.collection.objects.link(tgt)
    c = o.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return o, tgt


def key(obj, path, frame, value, index=-1, interp='BEZIER'):
    if index >= 0:
        getattr(obj, path)[index] = value
    else:
        setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=frame, index=index)


def smoothstep(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
