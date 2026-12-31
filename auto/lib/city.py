"""Detailed Mumbai street sets: real-looking apartment buildings and chawls, a street with shops, rickshaws,
wires and a real sky.

Every building is made of the details people recognise at a glance (see auto/ANIMATION-BENCHMARK.md, point 1):
stained plaster that darkens under each slab, floor bands, windows with grills and sunshades, small balconies
with clothes drying and plants, AC boxes, drain pipes, water tanks and antennas on the roof, shops with shutters
and signboards on the ground floor.

    from city import *
    sky('evening')                      # 'day', 'evening' or 'night'
    street(length=40)                    # road, kerb, footpath, lamps, wires
    b = building((0, 6), floors=7, bays=5, color='peach', seed=1)
    rickshaw((-3, 1.5), face=90)
"""
import json, math, os, random
import bpy
from mathutils import Vector
from mathutils import Matrix, Euler
from toon import plane, light, sag, MATS, finish
import bmesh

# Fast versions of toon.box / toon.cyl: they build the mesh directly instead of through bpy.ops, which gets
# slower with every object already in the scene (a street has thousands of parts).


def box(name, loc, size, m, bevel=0.015, outline=0.0, rot=(0, 0, 0)):
    sx, sy, sz = (size[0] / 2, size[1] / 2, size[2] / 2)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return finish(o, m, bevel, 0.0)


def cyl(name, loc, r, depth, m, rot=(0, 0, 0), verts=24, outline=0.0, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return finish(o, m, bevel, 0.0)


def sph(name, loc, r, m, scale=(1, 1, 1), outline=0.0, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if m is not None:
        me.materials.append(m)
    return o


def torus(name, loc, R, r, m, rot=(0, 0, 0)):
    import math as _m
    v, f = [], []
    nM, nm = 20, 10
    for i in range(nM):
        a = 2 * _m.pi * i / nM
        for j in range(nm):
            b = 2 * _m.pi * j / nm
            v.append(((R + r * _m.cos(b)) * _m.cos(a), (R + r * _m.cos(b)) * _m.sin(a), r * _m.sin(b)))
    for i in range(nM):
        for j in range(nm):
            a = i * nm + j; b = ((i + 1) % nM) * nm + j; c = ((i + 1) % nM) * nm + (j + 1) % nm; d = i * nm + (j + 1) % nm
            f.append((a, b, c, d))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; me.materials.append(m)
    return o

# free CC0 Poly Haven models, textures and skies (the "scene-assets" branch, see auto/scene/fetch_ph.py)
ASSETS = next((p for p in (os.environ.get('SCENE_ASSETS', ''),
                           os.path.join(os.path.dirname(__file__), '..', '..', 'scene-assets'),
                           '/home/claude/sa') if p and os.path.exists(os.path.join(p, 'index.json'))), None)
INDEX = json.load(open(os.path.join(ASSETS, 'index.json'))) if ASSETS else {'models': {}, 'textures': {}, 'hdris': {}}

COLORS = {'peach': (0.86, 0.62, 0.45), 'cream': (0.85, 0.78, 0.62), 'pink': (0.82, 0.55, 0.55),
          'blue': (0.55, 0.66, 0.74), 'yellow': (0.88, 0.74, 0.40), 'green': (0.58, 0.70, 0.55),
          'white': (0.84, 0.83, 0.80), 'grey': (0.62, 0.62, 0.62)}
CLOTH = [(0.75, 0.1, 0.12), (0.1, 0.25, 0.6), (0.95, 0.75, 0.15), (0.15, 0.5, 0.3), (0.9, 0.9, 0.88),
         (0.55, 0.15, 0.45), (0.95, 0.45, 0.1), (0.2, 0.2, 0.22)]


# ------------------------------------------------------------------ materials

def _principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    return m, nt, b


def plaster(name, col, dirt=0.4, scale=1.0):
    """Painted plaster that has weathered in Mumbai rains: blotchy fading, dark rain streaks running down,
    darker near the ground, and a slightly rough surface."""
    key = f'plaster_{name}'
    if key in MATS:
        return MATS[key]
    m, nt, b = _principled(key)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tex = INDEX['textures'].get('painted_plaster_wall')
    # blotches
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.6 / scale
    n1.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
    # vertical rain streaks: noise squashed sideways, stretched down
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.7 / scale, 0.7 / scale, 0.08 / scale)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 3.0; n2.inputs['Detail'].default_value = 4
    nt.links.new(mp.outputs[0], n2.inputs['Vector'])
    r2 = nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = 0.4
    r2.color_ramp.elements[1].position = 0.75
    nt.links.new(n2.outputs['Fac'], r2.inputs['Fac'])
    r1 = nt.nodes.new('ShaderNodeValToRGB'); r1.color_ramp.elements[0].position = 0.35
    r1.color_ramp.elements[1].position = 0.7
    nt.links.new(n1.outputs['Fac'], r1.inputs['Fac'])
    base = nt.nodes.new('ShaderNodeRGB'); base.outputs[0].default_value = (*col, 1)
    dark = nt.nodes.new('ShaderNodeRGB'); dark.outputs[0].default_value = (col[0] * 0.32, col[1] * 0.3, col[2] * 0.27, 1)
    faded = nt.nodes.new('ShaderNodeRGB'); faded.outputs[0].default_value = (min(1, col[0] * 1.08 + 0.05),
                                                                             min(1, col[1] * 1.08 + 0.05),
                                                                             min(1, col[2] * 1.06 + 0.05), 1)
    mx1 = nt.nodes.new('ShaderNodeMix'); mx1.data_type = 'RGBA'
    nt.links.new(r1.outputs['Color'], mx1.inputs['Factor']); nt.links.new(base.outputs[0], mx1.inputs[6])
    nt.links.new(faded.outputs[0], mx1.inputs[7])
    # streak strength
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = dirt
    nt.links.new(r2.outputs['Color'], mul.inputs[0])
    mx2 = nt.nodes.new('ShaderNodeMix'); mx2.data_type = 'RGBA'
    nt.links.new(mul.outputs[0], mx2.inputs['Factor']); nt.links.new(mx1.outputs[2], mx2.inputs[6])
    nt.links.new(dark.outputs[0], mx2.inputs[7])
    final = mx2.outputs[2]
    if tex:          # real photographed plaster (cracks, patches, brush marks), tinted to the paint colour
        img = _img_node(nt, tex['color'], tc, 2.5 * scale)
        hsv = nt.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = 0.0
        hsv.inputs['Value'].default_value = 1.35
        nt.links.new(img.outputs['Color'], hsv.inputs['Color'])
        mul3 = nt.nodes.new('ShaderNodeMix'); mul3.data_type = 'RGBA'; mul3.blend_type = 'MULTIPLY'
        mul3.inputs['Factor'].default_value = 1.0
        nt.links.new(final, mul3.inputs[6]); nt.links.new(hsv.outputs[0], mul3.inputs[7])
        final = mul3.outputs[2]
        if 'normal' in tex:
            nimg = _img_node(nt, tex['normal'], tc, 2.5 * scale, colour=False)
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.8
            nt.links.new(nimg.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    nt.links.new(final, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.92
    if tex and 'normal' in tex:
        MATS[key] = m
        return m
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.15
    n3 = nt.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 60; n3.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], n3.inputs['Vector']); nt.links.new(n3.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs[0], b.inputs['Normal'])
    MATS[key] = m
    return m


def _img_node(nt, rel, tc, meters, colour=True):
    """An image texture projected on all sides of an object (box projection), repeating every `meters`."""
    im = bpy.data.images.load(os.path.join(ASSETS, rel), check_existing=True)
    if not colour:
        im.colorspace_settings.name = 'Non-Color'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / meters,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.projection = 'BOX'; t.projection_blend = 0.2
    nt.links.new(mp.outputs[0], t.inputs['Vector'])
    return t


def pbr(tex_id, meters=2.0, tint=None, name=None):
    """A real photographed material from the Poly Haven set (e.g. 'floor_tiles_06', 'asphalt_02', 'red_brick',
    'cracked_concrete_wall', 'wood_floor', 'grey_plaster'), repeating every `meters`, optionally tinted."""
    key = f'pbr_{name or tex_id}'
    if key in MATS:
        return MATS[key]
    tex = INDEX['textures'].get(tex_id)
    if not tex:
        return simple(key, tint or (0.6, 0.6, 0.6), 0.8)
    m, nt, b = _principled(key)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    c = _img_node(nt, tex['color'], tc, meters)
    out = c.outputs['Color']
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0; mx.inputs[7].default_value = (*tint, 1)
        nt.links.new(out, mx.inputs[6]); out = mx.outputs[2]
    nt.links.new(out, b.inputs['Base Color'])
    if 'rough' in tex:
        r = _img_node(nt, tex['rough'], tc, meters, colour=False); nt.links.new(r.outputs['Color'], b.inputs['Roughness'])
    if 'normal' in tex:
        n = _img_node(nt, tex['normal'], tc, meters, colour=False)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs[0], b.inputs['Normal'])
    MATS[key] = m
    return m


_PROTO = {}


def prop(model_id, loc, rot_z=0.0, height=None, name=None, scale=1.0):
    """Place a real 3D model from the Poly Haven set (see INDEX['models'], e.g. 'plastic_monobloc_chair_01',
    'exterior_aircon_unit', 'street_lamp_01', 'potted_plant_01', 'Television_01', 'ceiling_fan'), standing on
    the floor at loc, turned rot_z degrees. height: resize so it is this tall (metres). Returns its empty."""
    info = INDEX['models'].get(model_id)
    if not info:
        print('no such model', model_id); return None
    if model_id not in _PROTO:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, info['file']))
        new = [o for o in bpy.data.objects if o not in before]
        meshes = [o for o in new if o.type == 'MESH']
        coll = bpy.data.collections.new(f'proto_{model_id}')
        for o in new:
            for c in o.users_collection:
                c.objects.unlink(o)
            coll.objects.link(o)
        bpy.context.view_layer.update()
        lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
        for o in meshes:
            for v in o.bound_box:
                w = o.matrix_world @ Vector(v); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        coll.instance_offset = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
        _PROTO[model_id] = (coll, hi.z - lo.z)
    coll, h = _PROTO[model_id]
    e = bpy.data.objects.new(name or f'{model_id}_i', None); bpy.context.collection.objects.link(e)
    e.instance_type = 'COLLECTION'; e.instance_collection = coll
    k = (height / h if height and h > 0 else 1.0) * scale
    e.scale = (k, k, k); e.location = loc; e.rotation_euler = (0, 0, math.radians(rot_z))
    return e


def simple(name, col, rough=0.6, metal=0.0, emit=0.0, emit_col=None):
    key = f'c_{name}'
    if key in MATS:
        return MATS[key]
    m, nt, b = _principled(key)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*(emit_col or col), 1); b.inputs['Emission Strength'].default_value = emit
    MATS[key] = m
    return m


def asphalt():
    key = 'asphalt'
    if key in MATS:
        return MATS[key]
    m, nt, b = _principled(key)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 0.8; n.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (0.05, 0.05, 0.055, 1); r.color_ramp.elements[1].color = (0.16, 0.155, 0.15, 1)
    nt.links.new(n.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.3
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 300
    nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); nt.links.new(n2.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs[0], b.inputs['Normal'])
    MATS[key] = m
    return m


def striped(name, c1, c2, period, axis=0):
    """Hard stripes (kerb black/yellow, shutter slats) along world axis 0=x, 1=y, 2=z."""
    key = f's_{name}'
    if key in MATS:
        return MATS[key]
    m, nt, b = _principled(key)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = period
    nt.links.new(sep.outputs[axis], d.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(d.outputs[0], fr.inputs[0])
    g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs[0], g.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1)
    nt.links.new(g.outputs[0], mx.inputs['Factor']); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6
    MATS[key] = m
    return m


def label(name, text, loc, size, col=(1, 1, 1), rot=(math.radians(90), 0, 0), emit=0.0, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = 0.004
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    cu.materials.append(simple(f'txt_{name}', col, 0.4, emit=emit))
    return o


# ------------------------------------------------------------------ sky and light

HDRI = {'day': 'kloofendal_48d_partly_cloudy_puresky', 'evening': 'belfast_sunset_puresky', 'night': 'moonless_golf'}


def sky(kind='day', sun_angle=None, photo=True, turn=0.0):
    """A real sky: a photographed Poly Haven sky (photo=True, when the asset set is there) or Blender's physical
    sky, with a matching sun (day, evening) or a dark blue night with moonlight."""
    w = bpy.context.scene.world or bpy.data.worlds.new('World')
    bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
    nt.links.new(bg.outputs[0], out.inputs[0])
    elev = {'day': 50, 'evening': 12, 'night': -10}[kind] if sun_angle is None else sun_angle
    vs = bpy.context.scene.view_settings
    vs.exposure = {'day': -0.2, 'evening': 0.0, 'night': 0.6}[kind]
    for look in ('AgX - Punchy', 'AgX - Medium High Contrast', 'AgX - High Contrast'):
        try:
            vs.look = look; break
        except TypeError:
            continue
    try:
        s = nt.nodes.new('ShaderNodeTexSky')
        for t in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
            try:
                s.sky_type = t; break
            except TypeError:
                continue
        s.sun_elevation = math.radians(max(elev, 1)); s.sun_rotation = math.radians(200)
        if hasattr(s, 'altitude'):
            s.altitude = 50
        nt.links.new(s.outputs[0], bg.inputs[0])
        bg.inputs['Strength'].default_value = {'day': 0.06, 'evening': 0.09, 'night': 0.02}[kind]
    except Exception:
        bg.inputs['Color'].default_value = {'day': (0.55, 0.7, 0.95, 1), 'evening': (0.95, 0.6, 0.4, 1),
                                            'night': (0.02, 0.03, 0.08, 1)}[kind]
        bg.inputs['Strength'].default_value = 0.8
    hd = INDEX['hdris'].get(HDRI[kind]) if photo else None
    if hd:
        env = nt.nodes.new('ShaderNodeTexEnvironment')
        env.image = bpy.data.images.load(os.path.join(ASSETS, hd['file']), check_existing=True)
        mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0, 0, math.radians(turn))
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], env.inputs['Vector'])
        nt.links.new(env.outputs[0], bg.inputs[0])
        bg.inputs['Strength'].default_value = {'day': 0.6, 'evening': 0.8, 'night': 1.5}[kind]
    if kind == 'night':
        bg.inputs['Strength'].default_value = 0.0 if not hd else bg.inputs['Strength'].default_value
        if not hd:
            bg2 = nt.nodes.new('ShaderNodeBackground'); bg2.inputs['Color'].default_value = (0.02, 0.035, 0.09, 1)
            bg2.inputs['Strength'].default_value = 1.0; nt.links.new(bg2.outputs[0], out.inputs[0])
        moon = light('SUN', (0, 0, 20), 0.25, (0.55, 0.65, 1.0), rot=(math.radians(55), 0, math.radians(30)))
        moon.data.angle = math.radians(1)
    else:
        col = (1.0, 0.95, 0.88) if kind == 'day' else (1.0, 0.62, 0.35)
        sun = light('SUN', (0, 0, 20), 1.1 if kind == 'day' else 0.9, col,
                    rot=(math.radians(90 - max(elev, 5)), 0, math.radians(-55)))   # from the left, raking across the front
        sun.data.angle = math.radians(1.5)
    return w


def face_fill(target, strength=60, side=-1):
    """A soft fill light from the camera side onto a person's face and front, so nobody reads as a silhouette even
    in a dark or night shot. target: (x, y, z) of the face; side -1 puts it left of the camera, +1 right."""
    x, y, z = target
    o = light('AREA', (x + side * 1.2, y - 2.2, z + 0.4), strength, (1.0, 0.95, 0.88), 1.2)
    c = o.constraints.new('TRACK_TO'); e = bpy.data.objects.new('face_fill_t', None)
    bpy.context.collection.objects.link(e); e.location = target; c.target = e
    c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return o


# ------------------------------------------------------------------ clothes drying

def cloth(name, top, width, length, mat, kind='towel', seed=0, face=0.0):
    """A piece of washing hanging from a line at `top` (x, y, z of the middle of its top edge), facing -Y:
    kind 'towel' (a rectangle with soft folds), 'shirt' (T shape with sleeves), 'saree' (a long cloth folded over
    the line, hanging on both sides, the ends uneven), 'pants'. Real folds and a little sag, plus two pegs."""
    import bmesh
    rnd = random.Random(seed)
    nx, nz = 10, 12
    verts, faces = [], []

    def panel(y0, w_at, L, phase):
        base = len(verts)
        for j in range(nz + 1):
            v = j / nz; z = -v * L
            hw = w_at(v) / 2
            for i in range(nx + 1):
                u = i / nx; x = -hw + u * 2 * hw
                fold = 0.025 * math.sin(u * math.pi * rnd.uniform(2.5, 3.5) + phase) * (0.4 + v)
                y = y0 + fold + 0.01 * math.sin(v * 7 + u * 3)
                zz = z - 0.03 * math.sin(u * math.pi) * (1 - v) * 0.5      # top edge sags between the pegs
                verts.append((x, y, zz))
        for j in range(nz):
            for i in range(nx):
                a = base + j * (nx + 1) + i
                faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    if kind == 'shirt':
        panel(0.0, lambda v: width * (1.6 if v < 0.28 else 1.0), length, 0.3)
    elif kind == 'pants':
        panel(0.0, lambda v: width * (1.0 - 0.25 * v), length, 1.1)
    elif kind == 'saree':
        panel(-0.03, lambda v: width, length, 0.2)
        panel(0.03, lambda v: width * 0.98, length * rnd.uniform(0.6, 0.85), 0.2)
    else:
        panel(0.0, lambda v: width, length, rnd.uniform(0, 3))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = top; o.rotation_euler = (0, 0, math.radians(face))
    me.materials.append(mat)
    so = o.modifiers.new('th', 'SOLIDIFY'); so.thickness = 0.004
    peg = simple(f'peg{seed % 3}', [(0.9, 0.2, 0.2), (0.2, 0.5, 0.9), (0.95, 0.85, 0.2)][seed % 3], 0.4)
    out = [o]
    for dx in (-width / 2 + 0.03, width / 2 - 0.03):
        fr = math.radians(face)                           # pegs sit on the line, turned with the cloth
        pg = box(f'{name}_peg{dx:.2f}', (top[0] + dx * math.cos(fr), top[1] + dx * math.sin(fr), top[2] + 0.01),
                 (0.015, 0.02, 0.06), peg, bevel=0, outline=0)
        pg.rotation_euler = (0, 0, fr); out.append(pg)
    return out


def breeze(n, amount=5.0, seed=0):
    """Let every piece of washing in the scene sway gently in the wind over frames 1..n (each on its own beat)."""
    rnd = random.Random(seed)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.modifiers.get('th') and '_cl' in o.name:
            ph = rnd.uniform(0, 6.28); per = rnd.uniform(40, 70); a = math.radians(amount * rnd.uniform(0.6, 1.2))
            base = o.rotation_euler.copy()
            for f in range(1, n + 1, 6):
                o.rotation_euler = (base.x + a * math.sin(f / per * 6.28 + ph), base.y, base.z + 0.3 * a * math.sin(f / per * 4 + ph))
                o.keyframe_insert('rotation_euler', frame=f)


def fabric(name, col):
    """Cotton cloth: the colour with a faint woven bump and soft sheen."""
    key = f'fab_{name}'
    if key in MATS:
        return MATS[key]
    m, nt, b = _principled(key)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.85
    try:
        b.inputs['Sheen Weight'].default_value = 0.5
    except KeyError:
        pass
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 400
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.2
    nt.links.new(n.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs[0], b.inputs['Normal'])
    MATS[key] = m
    return m


# ------------------------------------------------------------------ doors

DOOR_PAINT = [(0.42, 0.26, 0.14), (0.55, 0.36, 0.2), (0.2, 0.32, 0.38), (0.75, 0.72, 0.66), (0.35, 0.2, 0.12)]


def balcony_door(name, base, lit, rnd):
    """A balcony door as built in Mumbai flats: a painted wooden frame, two leaves each with a frosted glass panel
    on top and a raised wooden panel below, a brass handle; when the room light is on the glass glows warm.
    base: (x, y, z) of the middle of the door's foot on the wall face (wall at y)."""
    x, y, z = base
    paint = simple(f'doorpaint{rnd.randint(0, len(DOOR_PAINT) - 1)}', DOOR_PAINT[rnd.randint(0, len(DOOR_PAINT) - 1)], 0.55)
    glass = (simple('door_glass_lit', (1.0, 0.8, 0.55), 0.4, emit=2.5, emit_col=(1.0, 0.75, 0.45)) if lit
             else simple('door_glass', (0.55, 0.6, 0.62), 0.25))
    brass = simple('brass', (0.8, 0.6, 0.25), 0.3, 0.9)
    W, H = 1.1, 2.05
    out = [box(f'{name}_frame', (x, y - 0.03, z + H / 2), (W + 0.16, 0.06, H + 0.08), paint, bevel=0.01, outline=0),
           box(f'{name}_dark', (x, y - 0.035, z + H / 2), (W, 0.06, H), simple('door_gap', (0.05, 0.04, 0.03), 0.9),
               bevel=0, outline=0)]
    lw = W / 2 - 0.01
    for i, sx in enumerate((-1, 1)):
        cx = x + sx * W / 4
        out.append(box(f'{name}_leaf{i}', (cx, y - 0.07, z + H / 2), (lw, 0.04, H - 0.02), paint, bevel=0.006, outline=0))
        out.append(box(f'{name}_gl{i}', (cx, y - 0.092, z + H * 0.7), (lw - 0.14, 0.01, H * 0.42), glass, bevel=0, outline=0))
        for j, zz in enumerate((H * 0.47, H * 0.25)):
            out.append(box(f'{name}_pn{i}{j}', (cx, y - 0.095, z + zz), (lw - 0.16, 0.012, H * 0.17), paint, bevel=0.012,
                           outline=0))
        out.append(box(f'{name}_mid{i}', (cx, y - 0.093, z + H * 0.48), (lw - 0.1, 0.012, 0.05), paint, bevel=0.004, outline=0))
    out.append(cyl(f'{name}_handle', (x - 0.06, y - 0.12, z + 1.0), 0.012, 0.16, brass, outline=0))
    out.append(cyl(f'{name}_handle2', (x + 0.06, y - 0.12, z + 1.0), 0.012, 0.16, brass, outline=0))
    return out


# ------------------------------------------------------------------ the building

def building(origin, floors=7, bays=5, bay_w=3.2, depth=9.0, floor_h=3.0, color='peach', seed=0, shops=True,
             evening_lights=0.3, face=0.0, balconies=0.45, ac=0.35, laundry=0.7):
    """A Mumbai apartment block (the kind on every street: 1970s-90s, 5 to 9 floors). Its front faces -Y.
    origin: (x, y) of the front-left ground corner. Returns the parent empty (move or turn the whole building)."""
    rnd = random.Random(seed)
    ox, oy = origin
    W = bays * bay_w; H = floors * floor_h + 1.2
    root = bpy.data.objects.new(f'bld{seed}', None); bpy.context.collection.objects.link(root)
    root.location = (ox, oy, 0)
    kids = []

    def add(o):
        kids.append(o); return o
    col = COLORS.get(color, color) if isinstance(color, str) else color
    wall = plaster(f'{seed}', col)
    trim = plaster(f'{seed}t', tuple(min(1, c * 1.1 + 0.05) for c in col), dirt=0.4)
    glass = simple('glass', (0.05, 0.07, 0.09), 0.08, metal=0.0)
    lit = simple('glass_lit', (1.0, 0.75, 0.45), 0.3, emit=3.0, emit_col=(1.0, 0.72, 0.42))
    grill = simple(f'grill{seed % 3}', [(0.12, 0.14, 0.16), (0.2, 0.35, 0.3), (0.4, 0.4, 0.42)][seed % 3], 0.45, 0.6)
    frame = simple('win_frame', (0.82, 0.82, 0.8), 0.5)
    ac_m = simple('ac', (0.88, 0.88, 0.86), 0.4)
    ac_fan = simple('ac_fan', (0.1, 0.1, 0.1), 0.6)
    pipe = simple('pipe', (0.25, 0.25, 0.27), 0.5)
    tank = simple('tank', (0.06, 0.06, 0.06), 0.55)
    # main body (slightly set back behind the floor bands)
    z_body = floor_h if shops else 0.0
    add(box(f'b{seed}_body', (ox + W / 2, oy + depth / 2, (H + z_body) / 2), (W, depth, H - z_body), wall, bevel=0, outline=0))
    # floor bands and parapet
    for f in range(1, floors + 1):
        add(box(f'b{seed}_band{f}', (ox + W / 2, oy - 0.08, f * floor_h), (W + 0.3, 0.3, 0.22), trim, bevel=0, outline=0))
    add(box(f'b{seed}_parapet', (ox + W / 2, oy + depth / 2, H + 0.45), (W + 0.3, depth + 0.3, 0.9), trim, bevel=0, outline=0))
    add(box(f'b{seed}_roof', (ox + W / 2, oy + depth / 2, H + 0.05), (W - 0.3, depth - 0.3, 0.1),
            simple('roof_tar', (0.18, 0.17, 0.16), 0.9), bevel=0, outline=0))
    curtains = [simple(f'cur{i}', c, 0.95) for i, c in enumerate([(0.8, 0.3, 0.2), (0.25, 0.4, 0.7), (0.9, 0.85, 0.6),
                                                                    (0.5, 0.2, 0.4), (0.3, 0.55, 0.35)])]
    clothes = [simple(f'cloth{i}', c, 0.95) for i, c in enumerate(CLOTH)]
    plant = simple('leaf', (0.13, 0.38, 0.12), 0.6); pot = simple('pot', (0.55, 0.25, 0.12), 0.8)
    first = 1 if shops else 0
    for f in range(first, floors):
        z0 = f * floor_h
        for k in range(bays):
            x = ox + k * bay_w + bay_w / 2
            is_balc = rnd.random() < balconies
            if is_balc:
                # balcony: slab, railing with bars, a door behind, clothes on a line, a plant
                add(box(f'b{seed}_bs{f}_{k}', (x, oy - 0.55, z0 + 0.1), (bay_w - 0.35, 1.1, 0.16), trim, bevel=0, outline=0))
                add(box(f'b{seed}_br{f}_{k}', (x, oy - 1.08, z0 + 1.05), (bay_w - 0.35, 0.05, 0.05), grill, bevel=0, outline=0))
                add(box(f'b{seed}_brb{f}_{k}', (x, oy - 1.08, z0 + 0.25), (bay_w - 0.35, 0.05, 0.05), grill, bevel=0, outline=0))
                bars = add(box(f'b{seed}_bb{f}_{k}', (x - (bay_w - 0.4) / 2, oy - 1.08, z0 + 0.65), (0.025, 0.025, 0.8), grill,
                               bevel=0, outline=0))
                am = bars.modifiers.new('arr', 'ARRAY'); am.use_relative_offset = False; am.use_constant_offset = True
                am.constant_offset_displace = (0.12, 0, 0); am.count = int((bay_w - 0.4) / 0.12) + 1
                for s in (-1, 1):
                    add(box(f'b{seed}_bside{f}_{k}{s}', (x + s * (bay_w - 0.4) / 2, oy - 0.6, z0 + 0.65), (0.04, 1.0, 0.8),
                            grill, bevel=0, outline=0))
                lit_here = rnd.random() < evening_lights
                for o in balcony_door(f'b{seed}_door{f}_{k}', (x, oy, z0 + 0.2), lit_here, rnd):
                    add(o)
                if rnd.random() < laundry:
                    # the line is tied to two poles standing on the side railings (never strung across nothing)
                    ex = (bay_w - 0.4) / 2
                    for s in (-1, 1):
                        add(cyl(f'b{seed}_lp{f}_{k}{s}', (x + s * ex, oy - 0.9, z0 + 1.65), 0.015, 1.2, grill, outline=0))
                    pts = sag(Vector((x - ex, oy - 0.9, z0 + 2.2)), Vector((x + ex, oy - 0.9, z0 + 2.2)), 0.06)
                    from toon import wire
                    add(wire(f'b{seed}_line{f}_{k}', pts, 0.006, simple('rope', (0.85, 0.85, 0.8))))
                    # hang pieces left to right with a gap between them, so no two ever pass through each other
                    cx = x - bay_w / 2 + 0.35; c = 0; used = []
                    while c < 4:
                        kind = rnd.choice(['towel', 'shirt', 'saree', 'pants', 'towel'])
                        wid = {'towel': 0.5, 'shirt': 0.45, 'saree': 0.7, 'pants': 0.4}[kind] * rnd.uniform(0.85, 1.15)
                        L = {'towel': 0.75, 'shirt': 0.7, 'saree': 1.3, 'pants': 0.95}[kind] * rnd.uniform(0.85, 1.1)
                        span = wid * (1.6 if kind == 'shirt' else 1.0)
                        if cx + span > x + bay_w / 2 - 0.35:
                            break
                        cx += span / 2
                        col = rnd.choice([cc for cc in CLOTH if cc not in used] or CLOTH); used.append(col)
                        for o in cloth(f'b{seed}_cl{f}_{k}_{c}', (cx, oy - 0.9, z0 + 2.2), wid, L,
                                       fabric(f'{CLOTH.index(col)}', col), kind, seed * 100 + f * 10 + k + c):
                            add(o)
                        cx += span / 2 + rnd.uniform(0.08, 0.2); c += 1
                if rnd.random() < 0.6:
                    add(cyl(f'b{seed}_pot{f}_{k}', (x + bay_w / 2 - 0.5, oy - 0.85, z0 + 0.32), 0.14, 0.28, pot, outline=0))
                    for i in range(5):
                        a = i * 1.3
                        add(box(f'b{seed}_lf{f}_{k}_{i}', (x + bay_w / 2 - 0.5 + 0.08 * math.cos(a), oy - 0.85 + 0.08 * math.sin(a),
                                                          z0 + 0.6), (0.06, 0.18, 0.35), plant, bevel=0, outline=0,
                                rot=(0.4 * math.sin(a), 0.4 * math.cos(a), a)))
            else:
                # window: recess, frame, glass (some lit), curtain, grill box, chajja (sunshade) above
                ww = rnd.choice([1.4, 1.6, 1.8]); wh = 1.35
                zc = z0 + 1.45
                lit_here = rnd.random() < evening_lights
                add(box(f'b{seed}_gl{f}_{k}', (x, oy - 0.01, zc), (ww, 0.04, wh), lit if lit_here else glass, bevel=0, outline=0))
                if rnd.random() < 0.6:
                    add(box(f'b{seed}_ct{f}_{k}', (x - ww / 4, oy - 0.03, zc), (ww / 2.2, 0.02, wh * 0.95),
                            rnd.choice(curtains), bevel=0, outline=0))
                for dz in (-wh / 2, wh / 2):
                    add(box(f'b{seed}_wf{f}_{k}{dz:.1f}', (x, oy - 0.05, zc + dz), (ww + 0.12, 0.08, 0.07), frame, bevel=0, outline=0))
                for dx in (-ww / 2, 0, ww / 2):
                    add(box(f'b{seed}_wv{f}_{k}{dx:.1f}', (x + dx, oy - 0.05, zc), (0.06, 0.08, wh), frame, bevel=0, outline=0))
                # grill box sticking out 0.3 m, vertical bars every 10 cm
                gw = ww + 0.25
                gb = add(box(f'b{seed}_gv{f}_{k}', (x - gw / 2, oy - 0.32, zc), (0.02, 0.02, wh + 0.1), grill, bevel=0, outline=0))
                am = gb.modifiers.new('arr', 'ARRAY'); am.use_relative_offset = False; am.use_constant_offset = True
                am.constant_offset_displace = (0.1, 0, 0); am.count = int(gw / 0.1) + 1
                for dz in (-(wh + 0.1) / 2, 0, (wh + 0.1) / 2):
                    add(box(f'b{seed}_gh{f}_{k}{dz:.1f}', (x, oy - 0.32, zc + dz), (gw, 0.03, 0.03), grill, bevel=0, outline=0))
                for s in (-1, 1):
                    add(box(f'b{seed}_gs{f}_{k}{s}', (x + s * gw / 2, oy - 0.17, zc), (0.03, 0.3, wh + 0.1), grill, bevel=0, outline=0))
                add(box(f'b{seed}_gt{f}_{k}', (x, oy - 0.17, zc + (wh + 0.1) / 2), (gw, 0.32, 0.025), grill, bevel=0, outline=0))
                # chajja: thin concrete sunshade
                add(box(f'b{seed}_ch{f}_{k}', (x, oy - 0.3, zc + wh / 2 + 0.25), (ww + 0.6, 0.6, 0.07), trim, bevel=0, outline=0))
                # AC box under some windows
                if rnd.random() < ac:
                    axx = x + rnd.choice([-0.45, 0.45]); azz = zc - wh / 2 - 0.65
                    a = prop('exterior_aircon_unit', (axx, oy - 0.3, azz), 180, height=0.6) if INDEX['models'] else None
                    if a is None:
                        add(box(f'b{seed}_ac{f}_{k}', (axx, oy - 0.3, azz + 0.3), (0.8, 0.45, 0.55), ac_m, bevel=0.02, outline=0))
                    else:
                        add(a)
                        add(box(f'b{seed}_acb{f}_{k}', (axx, oy - 0.3, azz - 0.02), (0.9, 0.5, 0.04), grill, bevel=0, outline=0))
    # drain pipes down the front
    for k in (0, bays):
        x = ox + k * bay_w + (0.15 if k == 0 else -0.15)
        add(cyl(f'b{seed}_pipe{k}', (x, oy - 0.12, H / 2), 0.055, H, pipe, outline=0))
    # roof: black water tanks, a dish, antennas, a stair room
    for i in range(rnd.randint(2, 4)):
        tx = ox + 1.2 + i * 1.5
        add(cyl(f'b{seed}_tank{i}', (tx, oy + depth - 2.0, H + 0.75), 0.6, 1.3, tank, outline=0))
        add(cyl(f'b{seed}_tlid{i}', (tx, oy + depth - 2.0, H + 1.45), 0.25, 0.1, tank, outline=0))
    add(box(f'b{seed}_stair', (ox + W - 2.0, oy + depth / 2, H + 1.3), (3.0, 3.5, 2.6), wall, bevel=0, outline=0))
    for i in range(3):
        add(cyl(f'b{seed}_ant{i}', (ox + 2 + i * 3.1, oy + 1.5, H + 1.6), 0.02, 2.2, pipe, outline=0))
        add(box(f'b{seed}_antx{i}', (ox + 2 + i * 3.1, oy + 1.5, H + 2.5), (0.9, 0.02, 0.02), pipe, bevel=0, outline=0))
    if shops:
        shop_front(ox, oy, W, bays, bay_w, floor_h, rnd, seed, add, trim)
    bpy.context.view_layer.update()
    inv = root.matrix_world.inverted()
    for o in kids:
        o.parent = root; o.matrix_parent_inverse = inv
    root.rotation_euler = (0, 0, math.radians(face))
    return root


SHOP_NAMES = ['KIRANA', 'XEROX', 'CHAI', 'TAILOR', 'MOBILE', 'SWEETS', 'OPTICAL', 'SALOON', 'ELECTRIC',
              'FRUITS', 'MEDICAL', 'VADA PAV']      # one short word each: long names were unreadable at reel size


def _label(name, c1, c2, scale=6.0):
    """A printed packet or box: two colours in bands with a white label strip, so it reads as packaging, not a block."""
    key = f'lbl_{name}'
    if key in MATS:
        return MATS[key]
    m, nt, b = _principled(key)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = scale; wv.wave_type = 'BANDS'
    wv.bands_direction = 'Z'; wv.inputs['Distortion'].default_value = 0.0
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); r = ramp.color_ramp; r.interpolation = 'CONSTANT'
    r.elements[0].position = 0.0; r.elements[0].color = (*c1, 1)
    r.elements[1].position = 0.55; r.elements[1].color = (*c2, 1)
    e = r.elements.new(0.78); e.color = (0.95, 0.95, 0.92, 1)
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.4
    MATS[key] = m
    return m


def _packet_mats():
    cols = [(0.85, 0.15, 0.12), (0.95, 0.75, 0.1), (0.1, 0.35, 0.75), (0.2, 0.6, 0.25), (0.95, 0.5, 0.1), (0.55, 0.2, 0.55),
            (0.9, 0.9, 0.85), (0.2, 0.2, 0.22)]
    return [_label(f'pk{i}', c, cols[(i + 3) % len(cols)], 5 + i) for i, c in enumerate(cols)]


def _stock_prop(model, xy, z, h, rot=0.0, add=None):
    """A real model on a shelf board (its bottom on the board); None when the asset set is missing."""
    o = prop(model, (xy[0], xy[1], z), rot, height=h)
    if o is not None and add:
        add(o)
    return o


def shop_stock(name, shop, x, y, bay_w, shelf_m, rnd, add):
    """Fill a shop's back wall with what it sells, so a kirana, a tailor, a medical shop and a sweet shop each look
    like themselves: packets and steel dabbas and sacks; rolls of cloth; small white medicine boxes; trays of
    round sweets; fruit in crates; phones and covers; bulbs and wire coils."""
    s = shop.upper(); w = bay_w - 0.7
    kind = ('tailor' if 'TAILOR' in s else 'medical' if 'MEDICAL' in s or 'OPTIC' in s else 'sweets' if 'SWEET' in s or 'VADA' in s
            else 'fruit' if 'FRUIT' in s else 'mobile' if 'MOBILE' in s or 'XEROX' in s else 'electric' if 'ELECTRIC' in s
            else 'salon' if 'SALOON' in s or 'SALON' in s else 'chai' if 'CHAI' in s else 'kirana')
    pk = _packet_mats(); steel = simple('steel2', (0.78, 0.78, 0.8), 0.25, 1.0)
    rows = 0 if kind == 'salon' else 3 if kind == 'tailor' else 4      # a tailor's top row is the clothes rail
    for r in range(rows):
        z = 0.5 + r * 0.55
        add(box(f'{name}_shelf{r}', (x, y, z), (bay_w - 0.6, 0.35, 0.03), shelf_m, bevel=0, outline=0))
        i = 0; px = x - w / 2
        while px < x + w / 2 - 0.1:
            if kind == 'kirana':
                c = rnd.random()
                real = INDEX['models'] and c < 0.7
                if real:                         # real cans, jars, boxes and baskets between the packets
                    mdl, h, step = rnd.choice([('russian_food_cans_01', 0.11, 0.2), ('ceramic_vase_04', 0.2, 0.16),
                                               ('jug_01', 0.17, 0.2), ('cardboard_box_01', 0.2, 0.2),
                                               ('wicker_basket_01', 0.12, 0.34), ('brass_pot_02', 0.1, 0.34)])
                    o = _stock_prop(mdl, (px + step / 2, y), z + 0.015, h, rnd.uniform(-10, 10))
                    if o is None:
                        real = False
                if real:
                    pass
                elif c < 0.25:
                    o = cyl(f'{name}_d{r}_{i}', (px + 0.06, y, z + 0.11), 0.06, 0.2, steel, outline=0); step = 0.14
                elif c < 0.4 and r == 0:
                    o = box(f'{name}_sack{i}', (px + 0.15, y, z + 0.2), (0.3, 0.28, 0.38), fabric('sack', (0.8, 0.72, 0.55)),
                            bevel=0.08, outline=0); o.modifiers['bv'].segments = 4; step = 0.34
                else:                            # a facing row of one product, as shops line them up
                    h = rnd.uniform(0.16, 0.26); m = rnd.choice(pk); cnt = rnd.randint(3, 5)
                    for q in range(cnt):
                        pq = box(f'{name}_p{r}_{i}_{q}', (px + 0.04 + q * 0.075, y + rnd.uniform(-0.01, 0.01), z + h / 2 + 0.015),
                                 (0.065, 0.12, h), m, bevel=0.006, outline=0)
                        pq.rotation_euler = (0, rnd.uniform(-0.03, 0.03), rnd.uniform(-0.06, 0.06))
                        if q < cnt - 1:
                            add(pq)
                    o = pq; step = 0.075 * cnt + 0.05
            elif kind == 'tailor':
                col = rnd.choice(CLOTH)
                o = cyl(f'{name}_bolt{r}_{i}', (px + 0.08, y, z + 0.09), 0.075, 0.3, fabric(f'{CLOTH.index(col)}', col),
                        rot=(math.radians(90), 0, 0), outline=0); step = 0.17
            elif kind == 'medical':
                h = rnd.uniform(0.05, 0.1)
                o = box(f'{name}_m{r}_{i}', (px + 0.04, y, z + h / 2 + 0.015), (0.07, 0.12, h),
                        _label(f'med{i % 3}', (0.95, 0.95, 0.95), [(0.1, 0.45, 0.8), (0.85, 0.2, 0.2), (0.2, 0.6, 0.35)][i % 3], 9),
                        bevel=0.003, outline=0); step = 0.085
            elif kind == 'sweets':
                o = box(f'{name}_tray{r}_{i}', (px + 0.2, y, z + 0.03), (0.38, 0.3, 0.03), steel, bevel=0.005, outline=0)
                sw = rnd.choice([(0.95, 0.7, 0.2), (0.85, 0.85, 0.75), (0.95, 0.55, 0.15), (0.6, 0.35, 0.15)])
                for a in range(6):
                    add(sph(f'{name}_sw{r}_{i}_{a}', (px + 0.07 + (a % 3) * 0.12, y - 0.06 + (a // 3) * 0.12, z + 0.08), 0.045,
                            simple(f'sweet{sw[0]:.2f}', sw, 0.5)))
                step = 0.42
            elif kind == 'fruit':
                o = box(f'{name}_crate{r}_{i}', (px + 0.2, y, z + 0.08), (0.38, 0.3, 0.14), pbr('wood_planks', 0.6, (0.9, 0.75, 0.55)),
                        bevel=0.005, outline=0)
                fc = rnd.choice([(0.95, 0.5, 0.05), (0.8, 0.1, 0.1), (0.3, 0.6, 0.15), (0.95, 0.85, 0.2)])
                for a in range(8):
                    add(sph(f'{name}_fr{r}_{i}_{a}', (px + 0.06 + (a % 4) * 0.09, y - 0.06 + (a // 4) * 0.12, z + 0.17), 0.05,
                            simple(f'fruit{fc[0]:.2f}', fc, 0.45)))
                step = 0.42
            elif kind == 'mobile':
                o = box(f'{name}_ph{r}_{i}', (px + 0.04, y + 0.1, z + 0.09), (0.07, 0.01, 0.15),
                        simple(f'cover{i % 4}', [(0.05, 0.05, 0.05), (0.7, 0.1, 0.2), (0.1, 0.3, 0.7), (0.85, 0.85, 0.85)][i % 4], 0.4),
                        bevel=0.004, outline=0); step = 0.11
            elif kind == 'electric':
                if i % 2:
                    o = sph(f'{name}_bulb{r}_{i}', (px + 0.06, y, z + 0.08), 0.055, simple('bulb', (0.95, 0.95, 0.9), 0.2, emit=0.5))
                else:
                    o = torus(f'{name}_coil{r}_{i}', (px + 0.08, y, z + 0.1), 0.07, 0.022,
                              simple(f'wire{i % 3}', [(0.8, 0.1, 0.1), (0.1, 0.1, 0.8), (0.1, 0.6, 0.2)][i % 3], 0.4))
                    o.rotation_euler = (math.radians(90), 0, 0)
                step = 0.17
            else:   # chai: glasses and kettles
                o = cyl(f'{name}_gls{r}_{i}', (px + 0.04, y, z + 0.06), 0.03, 0.1, simple('chai_glass', (0.75, 0.55, 0.3), 0.1),
                        outline=0); step = 0.08
            add(o); px += step; i += 1
    if kind == 'tailor':          # stitched clothes hanging on a rail above the cloth bolts
        add(cyl(f'{name}_rail', (x, y - 0.05, 2.62), 0.015, bay_w - 0.6, simple('rail', (0.7, 0.7, 0.72), 0.3, 0.9),
                rot=(0, math.radians(90), 0), outline=0))
        for k in range(max(2, int((bay_w - 0.8) / 0.5))):
            for o in cloth(f'{name}_garment{k}', (x - (bay_w - 0.9) / 2 + k * 0.5, y - 0.05, 2.61), 0.36, 0.5,
                           fabric(f'g{k % 5}', CLOTH[(k * 3) % len(CLOTH)]), kind='shirt', seed=k):
                add(o)
    if kind == 'salon':
        add(box(f'{name}_mirror', (x, y + 0.12, 1.5), (bay_w - 0.8, 0.02, 1.0), simple('mirror', (0.85, 0.88, 0.9), 0.02, 1.0),
                bevel=0, outline=0))
        o = prop('BarberShopChair_01', (x, y - 0.9, 0.2), 180, height=1.1)
        if o:
            add(o)


def shop_front(ox, oy, W, bays, bay_w, floor_h, rnd, seed, add, trim):
    """Ground-floor shops you can see into: a lit room 2.5 m deep behind each opening, shelves of goods, a
    counter, a rolling shutter pulled part way down, a signboard and a tin awning; pillars between shops."""
    shutter = striped(f'shutter{seed % 2}', (0.55, 0.56, 0.58), (0.42, 0.43, 0.45), 0.06, axis=2)
    inner = simple('shop_wall', (0.93, 0.9, 0.82), 0.8)
    floor = pbr('floor_tiles_06', 0.8, (0.9, 0.88, 0.85)) if INDEX['textures'] else simple('shop_floor', (0.7, 0.68, 0.62))
    goods = [simple(f'goods{i}', c, 0.5) for i, c in enumerate([(0.85, 0.2, 0.15), (0.95, 0.8, 0.2), (0.2, 0.5, 0.8),
                                                                 (0.25, 0.65, 0.3), (0.95, 0.95, 0.9), (0.6, 0.3, 0.6)])]
    counter_m = simple('counter', (0.45, 0.3, 0.18), 0.6)
    sign_cols = [(0.75, 0.1, 0.1), (0.1, 0.2, 0.55), (0.95, 0.75, 0.1), (0.1, 0.45, 0.25), (0.95, 0.95, 0.95)]
    names = SHOP_NAMES[:]; rnd.shuffle(names)
    d = 2.6
    add(box(f'b{seed}_shfloor', (ox + W / 2, oy + d / 2, 0.21), (W, d, 0.02), floor, bevel=0, outline=0))
    add(box(f'b{seed}_shback', (ox + W / 2, oy + d + 0.05, floor_h / 2), (W, 0.1, floor_h), inner, bevel=0, outline=0))
    add(box(f'b{seed}_shceil', (ox + W / 2, oy + d / 2, floor_h - 0.02), (W, d, 0.04), inner, bevel=0, outline=0))
    for k in range(bays + 1):
        x = ox + k * bay_w
        add(box(f'b{seed}_pil{k}', (x, oy + d / 2, floor_h / 2), (0.35, d + 0.1, floor_h), trim, bevel=0, outline=0))
    for k in range(bays):
        x = ox + k * bay_w + bay_w / 2
        # tube light inside
        add(box(f'b{seed}_tube{k}', (x, oy + d - 0.1, floor_h - 0.4), (1.2, 0.05, 0.05),
                simple('tube', (1, 1, 1), 0.3, emit=12, emit_col=(0.95, 0.98, 1.0)), bevel=0, outline=0))
        lamp = light('POINT', (x, oy + 1.2, floor_h - 0.5), 60, (1.0, 0.93, 0.85), 0.3)
        # shelves on the back wall, stocked for what this shop sells
        shop_stock(f'b{seed}_g{k}', names[k % len(names)], x, oy + d - 0.2, bay_w, counter_m, rnd, add)
        add(box(f'b{seed}_ctr{k}', (x, oy + 0.6, 0.65), (bay_w - 0.8, 0.5, 0.9), counter_m, bevel=0.01, outline=0))
        up = rnd.uniform(0.0, 0.25)       # shutter mostly rolled up, a little showing
        add(box(f'b{seed}_shut{k}', (x, oy - 0.02, floor_h - 0.45 - up * 0.6), (bay_w - 0.35, 0.06, 0.5 + up * 1.2), shutter,
                bevel=0, outline=0))
        sc = rnd.choice(sign_cols)
        # signboard hung in front of the floor band, facing the street, lit by its own tube light
        add(box(f'b{seed}_sign{k}', (x, oy - 0.3, floor_h - 0.02), (bay_w - 0.25, 0.06, 0.75),
                simple(f'sign{sign_cols.index(sc)}', sc, 0.5, emit=0.6, emit_col=sc), bevel=0.01, outline=0))
        tc = (0.05, 0.05, 0.05) if sum(sc) > 2.0 else (1, 1, 1)
        nm = names[k % len(names)]
        add(label(f'b{seed}_st{k}', nm, (x, oy - 0.34, floor_h - 0.02), min(0.42, (bay_w - 0.5) / (0.62 * len(nm))), tc,
                  emit=0.8 if tc[0] > 0.5 else 0.0))
        add(box(f'b{seed}_awn{k}', (x, oy - 0.85, floor_h - 0.5), (bay_w - 0.1, 1.0, 0.03),
                simple(f'awn{k % 3}', [(0.25, 0.4, 0.55), (0.6, 0.15, 0.1), (0.3, 0.3, 0.3)][k % 3], 0.5, 0.4),
                bevel=0, outline=0, rot=(math.radians(-12), 0, 0)))


# ------------------------------------------------------------------ street

def street(x0=-30, x1=30, y_front=0.0, width=10.0, lamps=True):
    """Road along X in front of buildings whose fronts are at y=y_front: footpath with the black-and-yellow kerb,
    asphalt with worn white lane lines, street lamps, overhead cables."""
    L = x1 - x0; xc = (x0 + x1) / 2
    fp = simple('footpath', (0.55, 0.53, 0.5), 0.85)
    box('footpath', (xc, y_front - 1.5, 0.1), (L, 3.0, 0.2), pbr('large_floor_tiles_02', 1.2, (0.85, 0.8, 0.75)) if INDEX['textures'] else fp, bevel=0, outline=0)
    box('kerb', (xc, y_front - 3.05, 0.12), (L, 0.18, 0.25), striped('kerb', (0.05, 0.05, 0.05), (0.95, 0.8, 0.1), 0.5, 0),
        bevel=0.01, outline=0)
    box('road', (xc, y_front - 3.0 - width / 2, -0.01), (L, width, 0.02), pbr('asphalt_02', 4.0) if INDEX['textures'] else asphalt(), bevel=0, outline=0)
    lane = simple('lane', (0.85, 0.85, 0.8), 0.6)
    for i in range(int(L / 4)):
        box(f'lane{i}', (x0 + 1 + i * 4, y_front - 3.0 - width / 2, 0.005), (2.0, 0.12, 0.01), lane, bevel=0, outline=0)
    pole = simple('pole', (0.3, 0.32, 0.33), 0.5, 0.6)
    if lamps:
        for i, x in enumerate(range(int(x0) + 4, int(x1), 12)):
            cyl(f'lamp{i}', (x, y_front - 2.8, 4.0), 0.07, 8.0, pole, outline=0)
            box(f'lamparm{i}', (x, y_front - 3.6, 7.9), (0.08, 1.6, 0.08), pole, bevel=0, outline=0)
            box(f'lamphead{i}', (x, y_front - 4.35, 7.8), (0.25, 0.5, 0.12), simple('lamphead', (1, 0.9, 0.7), 0.4, emit=4,
                                                                                    emit_col=(1, 0.8, 0.5)), bevel=0, outline=0)
    cable = simple('cable', (0.03, 0.03, 0.03), 0.6)
    from toon import wire
    for j in range(5):
        a = Vector((x0, y_front - 2.2 - j * 0.15, 6.5 + j * 0.25)); b = Vector((x1, y_front - 2.0 - j * 0.2, 6.3 + j * 0.3))
        wire(f'cable{j}', sag(a, b, 0.6 + j * 0.15, n=40), 0.012, cable)


def _round(o, segs=6, smooth=True):
    """Make a bevelled box soft and rounded (more bevel segments, smooth shading)."""
    if 'bv' in o.modifiers:
        o.modifiers['bv'].segments = segs; o.modifiers['bv'].limit_method = 'NONE'
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def rickshaw(xy, face=0.0, name='rick'):
    """A Mumbai auto-rickshaw, its nose toward -X: rounded black-and-yellow body, the curved black-yellow hood on
    two posts, a round headlight on the front fairing, a handlebar, a bench seat, three wheels with hubs."""
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    yellow = simple('rick_y', (0.95, 0.72, 0.04), 0.35); black = simple('rick_k', (0.03, 0.04, 0.03), 0.4)
    hood_m = simple('rick_hood', (0.03, 0.035, 0.03), 0.8)
    tyre = simple('tyre', (0.02, 0.02, 0.02), 0.85); rim = simple('rim', (0.75, 0.75, 0.77), 0.25, 0.9)
    seat = simple('rick_seat', (0.12, 0.1, 0.09), 0.7); glass = simple('glass2', (0.3, 0.35, 0.38), 0.05)
    head = simple('headlamp', (1, 0.95, 0.8), 0.2, emit=2.0)
    P = []
    P.append(_round(box(f'{name}_floor', (0.05, 0, 0.42), (2.05, 1.3, 0.22), black, bevel=0.09)))
    P.append(_round(box(f'{name}_rear', (0.62, 0, 0.82), (0.95, 1.32, 0.68), yellow, bevel=0.2)))
    P.append(_round(box(f'{name}_rearlow', (0.62, 0, 0.5), (0.97, 1.34, 0.18), black, bevel=0.07)))
    P.append(_round(box(f'{name}_cowl', (-0.92, 0, 0.75), (0.3, 0.85, 0.95), yellow, bevel=0.14)))
    P.append(sph(f'{name}_fairing', (-1.0, 0, 0.5), 0.3, black, scale=(1.1, 1.3, 1.0), outline=0))
    P.append(cyl(f'{name}_lamp', (-1.18, 0, 0.92), 0.09, 0.08, head, rot=(0, math.radians(90), 0), outline=0))
    P.append(cyl(f'{name}_lampring', (-1.15, 0, 0.92), 0.11, 0.06, rim, rot=(0, math.radians(90), 0), outline=0))
    # the hood: a flattened half-cylinder along X, black with a yellow band
    hood = cyl(f'{name}_hood', (0.05, 0, 1.6), 0.7, 2.05, hood_m, rot=(0, math.radians(90), 0), verts=40, outline=0)
    hood.dimensions = (0.55, 1.38, 2.05)       # local x is height after the turn, z its length
    for p in hood.data.polygons:
        p.use_smooth = True
    P.append(hood)
    P.append(_round(box(f'{name}_band', (0.05, 0, 1.36), (2.08, 1.39, 0.1), yellow, bevel=0.03)))
    P.append(_round(box(f'{name}_hoodback', (1.02, 0, 1.15), (0.06, 1.3, 0.7), hood_m, bevel=0.03)))
    P.append(_round(box(f'{name}_seat', (0.4, 0, 0.66), (0.55, 1.1, 0.14), seat, bevel=0.05)))
    P.append(_round(box(f'{name}_seatb', (0.66, 0, 0.98), (0.12, 1.1, 0.5), seat, bevel=0.05)))
    P.append(_round(box(f'{name}_driver', (-0.5, 0, 0.72), (0.35, 0.4, 0.12), seat, bevel=0.04)))
    P.append(box(f'{name}_screen', (-0.95, 0, 1.38), (0.03, 0.85, 0.42), glass, bevel=0, outline=0))
    P.append(cyl(f'{name}_hb', (-0.78, 0, 1.1), 0.02, 0.75, rim, rot=(math.radians(90), 0, 0), outline=0))
    P.append(_round(box(f'{name}_meter', (-0.82, 0.32, 1.22), (0.12, 0.1, 0.15), simple('meter', (0.85, 0.1, 0.1), 0.4), bevel=0.02)))
    for sd in (-1, 1):
        P.append(cyl(f'{name}_post{sd}', (-0.88, sd * 0.62, 1.32), 0.02, 0.7, rim, outline=0))
        P.append(torus(f'{name}_tb{sd}', (0.6, sd * 0.68, 0.25), 0.19, 0.075, tyre))
        P[-1].rotation_euler = (math.radians(90), 0, 0)
        P.append(cyl(f'{name}_hubb{sd}', (0.6, sd * 0.7, 0.25), 0.12, 0.05, rim, rot=(math.radians(90), 0, 0), outline=0))
        P.append(_round(box(f'{name}_mir{sd}', (-0.9, sd * 0.5, 1.72), (0.03, 0.13, 0.09), rim, bevel=0.02)))
        P.append(_round(box(f'{name}_mudg{sd}', (0.6, sd * 0.68, 0.48), (0.55, 0.12, 0.06), black, bevel=0.03)))
    P.append(torus(f'{name}_tf', (-1.0, 0, 0.25), 0.19, 0.075, tyre)); P[-1].rotation_euler = (math.radians(90), 0, 0)
    P.append(cyl(f'{name}_hubf', (-1.0, 0, 0.25), 0.12, 0.17, rim, rot=(math.radians(90), 0, 0), outline=0))
    P.append(label(f'{name}_plate', 'MH 02 AB 4512', (-1.25, 0, 0.42), 0.07, (0.05, 0.05, 0.05),
                   rot=(math.radians(90), 0, math.radians(-90))))
    P.append(box(f'{name}_platebg', (-1.24, 0, 0.42), (0.01, 0.42, 0.11), simple('plate', (0.95, 0.95, 0.92), 0.4),
                 bevel=0, outline=0))
    for o in P:
        o.parent = root
    root.location = (xy[0], xy[1], 0); root.rotation_euler = (0, 0, math.radians(face))
    return root


def tree(xy, h=6.0, seed=0):
    """A roadside gulmohar-like tree: trunk, branches and clumps of leaves."""
    rnd = random.Random(seed)
    bark = simple('bark', (0.25, 0.18, 0.12), 0.9); leaf = simple('tleaf', (0.12, 0.33, 0.1), 0.7)
    leaf2 = simple('tleaf2', (0.18, 0.42, 0.12), 0.7)
    cyl(f'trunk{seed}', (xy[0], xy[1], h * 0.3), 0.18, h * 0.6, bark, outline=0)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.5, 2.2); z = h * rnd.uniform(0.6, 1.0)
        sph(f'clump{seed}_{i}', (xy[0] + r * math.cos(a), xy[1] + r * math.sin(a), z), rnd.uniform(0.7, 1.2),
            rnd.choice([leaf, leaf2]), scale=(1, 1, 0.7), outline=0)
