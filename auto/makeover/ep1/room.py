"""The 10 x 10 ft room of makeover reel 1: before, the build pieces, after. Metres; the front (-Y) side is open to the camera."""
import os, math, json, random
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
from fam import cloth, COL, B
A = os.environ.get('ASSETS', '/home/user/assets')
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


def fam_of(o): return [o] + list(o.children_recursive)


# ------------------------------------------------------------------ animation
def fc(o):
    a = o.animation_data.action
    import mocap
    return list(mocap._fcurves(a))


def show(o, f0=None, f1=None):
    """Visible only from f0 (and until f1)."""
    for x in fam_of(o):
        for f, v in (((1, True), (f0, False)) if f0 and f0 > 1 else ()):
            x.hide_render = v; x.keyframe_insert('hide_render', frame=f)
        if f1: 
            x.hide_render = False; x.keyframe_insert('hide_render', frame=max(1, f1 - 1)); x.hide_render = True; x.keyframe_insert('hide_render', frame=f1)
        if x.animation_data and x.animation_data.action:
            for c in fc(x):
                if c.data_path == 'hide_render':
                    for k in c.keyframe_points: k.interpolation = 'CONSTANT'


def ease(o, path, keys, interp='BEZIER'):
    """keys: [(frame, value or vector, interpolation after)]"""
    for k in keys:
        setattr(o, path, k[1]); o.keyframe_insert(path, frame=k[0])
    for c in fc(o):
        if c.data_path == path:
            for kp in c.keyframe_points:
                for k in keys:
                    if abs(kp.co.x - k[0]) < .5: kp.interpolation = k[2] if len(k) > 2 else interp


CUES = []
def drop(o, f, d=(0, 0, 1.1), dur=8, spin=0.0):
    """The piece flies in along d and lands on frame f with a tiny bounce."""
    f = max(3, int(f)); CUES.append(('soft' if any(k in o.name for k in ('mat', 'dm', 'lm', 'wm', 'wq', 'wp', 'lq', 'lp', 'dp', 'fmat')) else 'wood', f)); s = max(1, f - dur); L = o.location.copy(); d = Vector(d); n = d.normalized()
    show(o, s)
    ease(o, 'location', [(s, L + d, 'QUAD'), (f, L.copy(), 'SINE'), (f + 2, L + n * .014, 'SINE'), (f + 5, L.copy())])
    for c in fc(o):
        if c.data_path == 'location':
            c.keyframe_points[0].easing = 'EASE_IN'
    if spin:
        r = o.rotation_euler.copy(); ease(o, 'rotation_euler', [(s, (r.x + spin, r.y, r.z)), (f, r)])
        o.rotation_euler = r
    o.location = L
    return o


def pop(o, f, dur=6):
    CUES.append(('pop', f)); S = o.scale.copy(); show(o, f); ease(o, 'scale', [(f, S * .05), (f + dur, S * 1.12), (f + dur + 3, S.copy())]); o.scale = S; return o


# ------------------------------------------------------------------ the shell
def shell(new=False, window='old', ext=False, ceiling=True):
    """Floor, three walls (front open), ceiling. window: 'old' small barred window, 'big' opening for the window bed."""
    out = []
    if new:
        w = tex('wall_new', 'beige_wall_001', 1.2, tint=(1.0, .94, .84), val=2.05, sat=.6, rough=.9); fl = tex('floor_new', 'laminate_floor_02', 1.3, val=1.05, rough=.35, rot=(0, 0, math.pi / 2)); low = None
    else:
        w = tex('wall_old', 'painted_plaster_wall', 1.6, tint=(.93, .90, .78), val=1.25, rough=.9); fl = tex('floor_old', 'floor_tiles_06', 1.25, val=1.35, rough=.4, tint=(1, .93, .85))
        low = tex('wall_low', 'painted_plaster_wall', 1.6, tint=(.30, .55, .52), val=1.1, rough=.45)
    T = .12
    if ext: out += [box('floorx', (0, -R - 1.5, -.05), (2 * R + .3, 3.0, .1), fl, 0), box('wrx', (R + T / 2, -R - 1.5, H / 2), (T, 3.0, H), w, 0)]
    out.append(box('floor', (0, 0, -.05), (2 * R + .3, 2 * R + .02, .1), fl, 0))
    def wall(n, c, s):
        out.append(box(n, c, s, w, 0))
    wall('w_left', (-R - T / 2, 0, H / 2), (T, 2 * R, H)); wall('w_back', (0, R + T / 2, H / 2), (2 * R + 2 * T, T, H))
    if ceiling: out += [box('ceil', (0, 0, H + .05), (2 * R + .3, 2 * R, .1), plain('ceil', (.85, .83, .78), .95), 0), box('ceilf', (0, -R - .01, H + .05), (2 * R + .3, .02, .12), plain('cut', (.22, .16, .12), .9), 0), *([] if ext else [box('floorf', (0, -R - .02, -.05), (2 * R + .3, .02, .12), plain('cut', (.22, .16, .12), .9), 0)])]
    y0, y1, z0, z1 = (WY[0], WY[1], WZ[0], WZ[1]) if window == 'big' else (-.62, .28, .95, 2.05)
    x = R + T / 2
    wall('wr1', (x, (-R + y0) / 2, H / 2), (T, y0 + R, H)); wall('wr2', (x, (y1 + R) / 2, H / 2), (T, R - y1, H))
    wall('wr3', (x, (y0 + y1) / 2, z0 / 2), (T, y1 - y0, z0)); wall('wr4', (x, (y0 + y1) / 2, (z1 + H) / 2), (T, y1 - y0, H - z1))
    if low:
        hh = 1.15; e = .006
        out += [box('low1', (-R + e / 2, 0, hh / 2), (e, 2 * R, hh), low, 0), box('low2', (0, R - e / 2, hh / 2), (2 * R, e, hh), low, 0),
                box('low3', (R - e / 2, 0, z0 / 2 if z0 < hh else hh / 2), (e, 2 * R, min(z0, hh)), low, 0)]
        st = plain('stripe', (.20, .10, .07), .5)
        out += [box('st1', (-R + .005, 0, hh), (.012, 2 * R, .03), st, 0), box('st2', (0, R - .005, hh), (2 * R, .012, .03), st, 0)]
        for (a, b) in ((-R, y0), (y1, R)):
            out += [box('low4', (R - e / 2, (a + b) / 2, hh / 2), (e, b - a, hh), low, 0), box('st3', (R - .005, (a + b) / 2, hh), (.012, b - a, .03), st, 0)]
    else:
        sk = W('x')
        out += [box('sk1', (0, R - .008, .05), (2 * R, .016, .1), sk), box('sk2', (-R + .008, 0, .05), (.016, 2 * R, .1), W('y')), box('sk3', (R - .008, 0, .05), (.016, 2 * R, .1), W('y'))]
    if window == 'old':
        out.append(old_window(y0, y1, z0, z1))
    return out


def old_window(y0, y1, z0, z1):
    g = []; fr = plain('winframe', (.16, .33, .36), .5); T = .12; x = R + T / 2
    for a, b in (((x, (y0 + y1) / 2, z0 + .025), (T + .05, y1 - y0, .05)), ((x, (y0 + y1) / 2, z1 - .025), (T + .05, y1 - y0, .05)),
                 ((x, y0 + .025, (z0 + z1) / 2), (T + .05, .05, z1 - z0)), ((x, y1 - .025, (z0 + z1) / 2), (T + .05, .05, z1 - z0)), ((x, (y0 + y1) / 2, (z0 + z1) / 2), (.05, .04, z1 - z0))):
        g.append(box('wf', a, b, fr))
    iron = plain('iron', (.12, .11, .10), .5, .6)
    for i in range(1, 9):
        y = y0 + (y1 - y0) * i / 9; g.append(cyl('bar', (x + .04, y, z0), (x + .04, y, z1), .006, iron, 8))
    return group('old_window', g)


def city(night=True):
    """Buildings across the lane, seen through the window."""
    rng = random.Random(4); out = []
    m = bpy.data.materials.new('bld'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, math.pi / 2)
    sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0]); nt.links.new(sx.outputs[1], cb.inputs[0]); nt.links.new(sx.outputs[2], cb.inputs[1])
    nt.links.new(cb.outputs[0], br.inputs['Vector']); br.offset = 0; br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 1.7; br.inputs['Row Height'].default_value = 1.6; br.inputs['Mortar Size'].default_value = .42; br.inputs['Bias'].default_value = -.35 if night else 0
    if night:
        br.inputs['Color1'].default_value = (.010, .013, .022, 1); br.inputs['Color2'].default_value = (1, .55, .2, 1); br.inputs['Mortar'].default_value = (.010, .013, .022, 1)
        b.inputs['Base Color'].default_value = (.03, .04, .06, 1); nt.links.new(br.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.5
    else:
        br.inputs['Color1'].default_value = (.10, .13, .15, 1); br.inputs['Color2'].default_value = (.16, .2, .22, 1); br.inputs['Mortar'].default_value = (.62, .50, .36, 1)
        nt.links.new(br.outputs[0], b.inputs['Base Color'])
    for i in range(9):
        h = rng.uniform(8.5, 13); y = -16 + i * 4.3; x = rng.uniform(11, 17)
        out.append(box('bld', (x + 2, y, h / 2 - 8), (4, 3.7, h), m, 0))
    return out


# ------------------------------------------------------------------ light
def area(loc, tgt, power, size, col, shape='SQUARE', sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = col
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False; return o


def point(loc, power, col, r=.04):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = col; l.shadow_soft_size = r
    o = link(bpy.data.objects.new('p', l)); o.location = loc; return o


def world(col, k, back=None):
    """Light from all around (col, k); what the camera itself sees behind the room is the plain backdrop colour."""
    w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; n = nt.nodes['Background']; n.inputs[0].default_value = (*col, 1); n.inputs[1].default_value = k
    if back:
        o = nt.nodes['World Output']; b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (*back, 1); m = nt.nodes.new('ShaderNodeMixShader'); lp = nt.nodes.new('ShaderNodeLightPath')
        mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MAXIMUM'; nt.links.new(lp.outputs['Is Camera Ray'], mm.inputs[0]); nt.links.new(lp.outputs['Is Glossy Ray'], mm.inputs[1]); nt.links.new(mm.outputs[0], m.inputs[0]); nt.links.new(n.outputs[0], m.inputs[1]); nt.links.new(b2.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], o.inputs[0])


def light_night(fill=1.0):
    world((.14, .19, .34), .9, (.012, .018, .045))
    s = bpy.data.lights.new('moon', 'SUN'); s.energy = 2.2; s.color = (.55, .70, 1); s.angle = .03; o = link(bpy.data.objects.new('moon', s)); o.rotation_euler = Vector((-1, .25, -.62)).to_track_quat('-Z', 'Y').to_euler()
    area((-.2, -3.4, 2.9), (0, .2, .9), 85 * fill, 2.2, (1, .82, .62))                  # soft warm key from the open side
    area((R + .5, -.2, 1.7), (0, 0, .8), 16 * fill, 1.0, (.5, .68, 1))
    return o


def light_day(k=1.0):
    world((.72, .84, 1.0), 1.0, (.62, .78, .95))
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 6.5; s.color = (1, .86, .66); s.angle = .02; o = link(bpy.data.objects.new('sun', s)); o.rotation_euler = Vector((-1, .42, -.75)).to_track_quat('-Z', 'Y').to_euler()
    area((-.3, -3.8, 3.0), (0, .3, .9), 95 * k, 2.6, (1, .93, .84)); area((0, 0, H - .04), (0, 0, 0), 22 * k, 2.0, (1, .92, .8))
    return o


# ------------------------------------------------------------------ before: the crowded room
def old_bed():
    m = tex('oldwood', 'wood_cabinet_worn_long', 1.0, val=.9, rough=.5); g = []
    x0, x1, y0, y1 = -1.5, -.28, -.42, 1.46; z = .66
    for x in (x0 + .04, x1 - .04):
        for y in (y0 + .04, y1 - .04):
            g.append(box('leg', (x, y, .37), (.07, .07, .5), m))
            for k in range(2): g.append(box('brick', (x, y, .035 + k * .07), (.11, .2, .066), tex('brick', 'tiled_floor_001', .8, tint=(1, .55, .4), val=1.4, rough=.9)))
    g += [box('side1', (x1 - .02, (y0 + y1) / 2, z - .07), (.04, y1 - y0, .14), m), box('side2', (x0 + .02, (y0 + y1) / 2, z - .07), (.04, y1 - y0, .14), m),
          box('end1', ((x0 + x1) / 2, y0 + .02, z - .07), (x1 - x0, .04, .14), m), box('head', ((x0 + x1) / 2, y1 - .02, z + .16), (x1 - x0, .045, .6), m),
          box('ply', ((x0 + x1) / 2, (y0 + y1) / 2, z - .01), (x1 - x0 - .06, y1 - y0 - .06, .02), m)]
    g.append(soft('oldmat', ((x0 + x1) / 2, (y0 + y1) / 2 - .02, z + .06), (x1 - x0 - .05, y1 - y0 - .08, .13), stripe('oldmat', (.75, .70, .62), (.35, .42, .55), 11, 0), .15))
    return group('old_bed', g), z + .125


def almirah():
    m = plain('steel_alm', (.24, .30, .33), .42, .35); d = plain('steel_dark', (.12, .15, .17), .4, .5); c = plain('chrome', (.75, .75, .75), .25, 1.0)
    x, y, w, dp, h = .10, 1.24, .82, .5, 1.88
    g = [box('alm', (x, y, h / 2), (w, dp, h), m, .01), box('gap', (x, y - dp / 2 - .001, h / 2), (.008, .006, h - .1), d, 0)]
    for s in (-1, 1): g.append(box('door', (x + s * w / 4, y - dp / 2 - .006, h / 2 + .01), (w / 2 - .02, .012, h - .1), m, .004))
    g += [box('hnd', (x + .05, y - dp / 2 - .03, 1.0), (.02, .03, .13), c), box('mir', (x - w / 4, y - dp / 2 - .014, 1.25), (w / 2 - .12, .004, .8), plain('mirror', (.9, .9, .9), .03, 1.0), 0)]
    return group('almirah', g), h


def table():
    m = tex('oldwood', 'wood_cabinet_worn_long', 1.0, val=.9, rough=.5); x, y, w, dp, h = 1.02, 1.17, .92, .62, .74
    g = [box('top', (x, y, h - .015), (w, dp, .03), m)] + [box('tl', (x + a * (w / 2 - .05), y + b * (dp / 2 - .05), (h - .03) / 2), (.05, .05, h - .03), m) for a in (-1, 1) for b in (-1, 1)]
    return group('table', g), h


def clutter():
    """Everything a family of six owns, on every free bit of wall."""
    g = []
    g.append(prop('vintage_suitcase', (-1.16, 1.17, .70 + .55), 0, .01)); g[-1].hide_render = True
    # clothes line across the room with washing
    r = plain('rope', (.75, .70, .55), .9); a, b = Vector((-1.5, .72, 2.42)), Vector((1.5, .72, 2.42)); pts = [a.lerp(b, t / 12) - Vector((0, 0, .16 * math.sin(math.pi * t / 12))) for t in range(13)]
    for p, q in zip(pts, pts[1:]): g.append(cyl('rope', p, q, .004, r, 6))
    cols = [COL['papa'], (.85, .82, .74), COL['chhotu'], COL['maa'], COL['gudiya'], COL['rohan'], (.8, .74, .62)]
    for i, c in enumerate(cols):
        t = (i + .7) / 7.6; x = -1.5 + 3 * t; z = 2.42 - .16 * math.sin(math.pi * t)
        if abs(x - .1) < .35: continue
        g.append(hang(f'wash{i}', x, .72, z, .30 if i % 2 else .24, .42 + .1 * (i % 3), cloth(f'wash{i}', c), i))
    g.append(box('shelf', (-.9, 1.42, 2.02), (1.1, .2, .025), tex('oldwood', 'wood_cabinet_worn_long', 1.0, val=.9, rough=.5)))
    for i, (n, x, s) in enumerate((('brass_pot_02', -1.25, .8), ('jug_01', -1.0, .9), ('brass_vase_01', -.75, .42), ('brass_goblets', -.52, .5))): g.append(prop(n, (x, 1.42, 2.033), i * 40, s))
    cal = box('cal', (-.55, R - .012, 1.62), (.26, .008, .36), plain('paper', (.88, .85, .76), .8), 0); g.append(cal)
    g.append(box('cal2', (-.55, R - .018, 1.70), (.26, .006, .19), plain('calpic', (.75, .30, .12), .7), 0))
    for i in range(5):
        for j in range(4): g.append(box('cd', (-.655 + i * .052, R - .018, 1.575 - j * .036), (.03, .004, .018), plain('ink', (.15, .12, .12), .8), 0))
    tb = plain('tube', (.95, .95, .92), .4); g += [box('tubeb', (.75, R - .025, 2.62), (1.1, .035, .05), tb), cyl('tubel', (.24, R - .06, 2.62), (1.26, R - .06, 2.62), .014, tb)]
    g.append(prop('mantel_clock_01', (.1, 1.2, 1.88), 0, .01)); g[-1].hide_render = True
    g.append(prop('cardboard_box_01', (-1.28, -1.02, 0), 14)); g.append(prop('wicker_basket_01', (-1.28, -1.02, .345), 40, .9)); g.append(prop('football', (-.92, -1.25, 0), 0, .8))
    g.append(prop('Television_01', (1.17, 1.32, .74), -160, .01)); g[-1].hide_render = True
    sw = plain('sw', (.85, .83, .76), .5); g.append(box('switch', (-1.5, -.75, 1.35), (.02, .2, .13), sw, .004))
    for k in range(3): g.append(box('swb', (-1.488, -.81 + k * .06, 1.36), (.012, .026, .05), plain('swd', (.25, .2, .17), .4), .003))
    return g


def hang(name, x, y, z, w, h, m, seed=0):
    rng = random.Random(seed); n = 10; k = 12; me = bpy.data.meshes.new(name); v = []; f = []
    for j in range(k + 1):
        for i in range(n + 1):
            u = i / n - .5; t = j / k
            v.append((u * w * (1 - .12 * t), .02 * math.sin(u * 22 + seed) * (0.3 + t) + .008 * math.sin(t * 9 + i), -t * h - .012 * math.cos(u * 22 + seed) * t))
    for j in range(k):
        for i in range(n): a = j * (n + 1) + i; f.append((a, a + 1, a + n + 2, a + n + 1))
    me.from_pydata(v, [], f)
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.location = (x, y, z); me.materials.append(m)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .006; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; return o


# ------------------------------------------------------------------ after: the pieces, each a separate object so it can drop in
def loft():
    P = {}; z = LOFT; w = LX + R; cx = (-R + LX) / 2
    P['posts'] = [box('post', (LX - .035, y, z / 2 + (.26 if 1 else 0)), (.07, .07, z + .52), W('z')) for y in (-1.48, .02)]
    P['frame'] = [box('beam', (LX - .02, 0, z - .07), (.05, 3.03, .14), W('y')), box('beam2', (-R + .02, 0, z - .07), (.04, 3.03, .14), W('y'))]
    P['slats'] = [box('slat', (cx, -1.42 + i * .315, z - .012), (w - .06, .16, .022), W('x')) for i in range(10)]
    P['mats'] = [soft('lm1', (cx - .01, -.72, z + .065), (w - .09, 1.46, .13), cloth('sheet_w', (.86, .82, .74)), .12), soft('lm2', (cx - .01, .78, z + .065), (w - .09, 1.42, .13), cloth('sheet_w', (.86, .82, .74)), .12)]
    P['quilts'] = [soft('lq1', (cx, -.98, z + .14), (w - .06, .85, .06), stripe('q_rohan', COL['rohan'], (.75, .72, .62), 7, 1), .3), soft('lq2', (cx, .52, z + .14), (w - .06, .80, .06), stripe('q_chhotu', COL['chhotu'], (.86, .80, .66), 7, 1), .3)]
    P['pillows'] = [soft('lp1', (cx, -.22, z + .17), (.5, .32, .12), cloth('pr', COL['rohan'])), soft('lp2', (cx, 1.3, z + .17), (.5, .32, .12), cloth('pc', COL['chhotu']))]
    P['rail'] = [box('rail', (LX - .02, y, z + .34), (.035, L, .05), W('y')) for y, L in ((-1.13, .66), (.86, .28))]
    P['rail'] += [box('rp', (LX - .02, y, z + .15), (.035, .05, .36), W('z')) for y in (-.82, .74, .98)]
    P['curtain'] = [hang_y('curt', cx, .03, z + 1.12, w - .04, .98, cloth('curt', (.80, .66, .42)))]
    P['rod'] = [cyl('rod', (-R, .03, z + 1.13), (LX, .03, z + 1.13), .010, plain('brass', (.75, .52, .20), .3, 1.0))]
    P['lamps'] = [lamp((-R + .05, -.12, z + .62)), lamp((-R + .05, 1.36, z + .62))]
    return P


def hang_y(name, x, y, z, w, h, m):
    o = hang(name, x, y, z, w, h, m, 3); return o


def lamp(loc):
    g = [cyl('lb', loc, Vector(loc) + Vector((.09, 0, 0)), .012, plain('brass', (.75, .52, .20), .3, 1.0)), cyl('ls', Vector(loc) + Vector((.09, 0, -.05)), Vector(loc) + Vector((.09, 0, .05)), .045, plain('lampglow', (1, .72, .38), .5, 0, 3.0))]
    return group('lamp', g)


def dadi_bed():
    """Under the loft: a wide, high mattress, a pull-up handle and a bell."""
    x0, x1, y0, y1 = -1.5, LX - .085, -.50, 1.0; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2; w = x1 - x0; L = y1 - y0; P = {}
    y1 = 1.46; cy = (y0 + y1) / 2; L = y1 - y0
    P['base'] = [box('db', (cx, cy, .12), (w, L, .24), W('y'), .008)]
    P['drawers'] = [box('dd', (x1 + .008, y0 + .33 + i * .64, .12), (.02, .58, .18), W('y'), .006) for i in range(2)]
    P['mat1'] = [soft('dm1', (cx, cy, .305), (w - .03, L - .04, .13), cloth('sheet_w', (.86, .82, .74)), .10)]
    P['mat2'] = [soft('dm2', (cx, cy, .425), (w - .03, L - .04, .13), stripe('q_dadi', COL['dadi'], (.88, .86, .90), 6, 1), .12)]
    P['pillow'] = [soft('dp', (cx, y0 + .25, .54), (.5, .34, .13), cloth('pd', (.90, .88, .93)))]
    P['bell'] = [bell((LX + .03, .17, .98))]
    P['handle'] = [cyl('hd', (LX - .04, 1.00, .40), (LX - .04, 1.00, .86), .017, plain('brass', (.75, .52, .20), .3, 1.0)), cyl('hd2', (LX - .04, 1.00, .86), (LX - .04, .76, .86), .017, plain('brass', (.75, .52, .20), .3, 1.0)), cyl('hd3', (LX - .04, .76, .86), (LX - .04, .76, .40), .017, plain('brass', (.75, .52, .20), .3, 1.0))]
    return P


def bell(loc):
    br = plain('brass', (.75, .52, .20), .3, 1.0); me = bpy.data.meshes.new('bell'); bm = bmesh.new(); prof = [(.0, .09), (.02, .088), (.032, .07), (.038, .04), (.05, .012), (.062, 0)]; N = 24; rings = []
    for r, z in prof: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z)) for i in range(N)])
    for a, b in zip(rings, rings[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new('bell', me)); me.materials.append(br); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .004
    e = link(bpy.data.objects.new('bellroot', None)); e.location = Vector(loc) + Vector((0, 0, .10)); o.parent = e; o.location = (0, 0, -.10)
    c = cyl('clap', (0, 0, -.09), (0, 0, -.115), .012, br); c.parent = e
    k = cyl('cord', (0, 0, 0), (0, 0, LOFT - .14 - loc[2] - .10), .003, plain('redcord', (.6, .05, .05), .8), 6); k.parent = e
    return e


FX0, FX1 = .62, 1.47
def fold_bed():
    """Papa's bed: a panel that stands in the wall (a small table on it by day) and comes down on a hinge."""
    w = FX1 - FX0; cx = (FX0 + FX1) / 2; L = 1.86; P = {}
    P['case'] = [box('c1', (FX0 - .015, 1.36, 1.02), (.03, .32, 2.04), W('z')), box('c2', (FX1 + .015, 1.36, 1.02), (.03, .32, 2.04), W('z')), box('c3', (cx, 1.36, 2.055), (w + .06, .32, .03), W('x')), box('c4', (cx, 1.36, .10), (w, .32, .20), W('x'))]
    h = link(bpy.data.objects.new('hinge', None)); h.location = (cx, 1.24, .30)
    pan = box('panel', (0, -.02, L / 2), (w - .01, .035, L), W('z'), .005, h); mat = soft('fmat', (0, .075, L / 2), (w - .07, .14, L - .06), cloth('sheet_w', (.86, .82, .74)), 0); mat.parent = h; mat.location = (0, .075, L / 2)
    q = box('fq', (0, .155, L * .36), (w - .06, .045, L * .62), stripe('q_papa', COL['papa'], (.72, .72, .66), 7, 2), .02, h)
    pl = box('fp', (0, .17, L - .22), (.52, .09, .32), cloth('pp', COL['papa']), .04, h)
    tb = link(bpy.data.objects.new('tablehinge', None)); tb.parent = h; tb.location = (0, -.04, .46)
    top = box('ttop', (0, -.24, 0), (w - .12, .48, .025), W('x'), .005, tb); lh = link(bpy.data.objects.new('leghinge', None)); lh.parent = tb; lh.location = (0, -.45, -.012); leg = box('tleg', (0, 0, -.365), (w - .3, .028, .73), W('z'), .005, lh)
    kn = cyl('fh', (-.12, -.045, L - .12), (.12, -.045, L - .12), .010, plain('brass', (.75, .52, .20), .3, 1.0)); kn.parent = h
    P['bed'] = [h]; P['hinge'] = h; P['tablehinge'] = tb; P['leghinge'] = lh; tb.rotation_euler.x = -math.pi / 2; lh.rotation_euler.x = math.pi / 2
    return P


SX0, SX1, SY0, SY1 = -.70, .55, 1.02, 1.50; NS = 5; RISE = LOFT / NS; RUN = (SX1 - SX0) / NS
def stairs():
    """Five steps up to the loft. Each is a drawer; the lowest is one long drawer: Gudiya's bed."""
    P = {'steps': [], 'fronts': [], 'treads': []}; cy = (SY0 + SY1) / 2; d = SY1 - SY0
    pink = plain('gfront', (.80, .33, .40), .5)
    P['steps'].append(box('sb', ((SX0 + SX1) / 2, cy, RISE / 2), (SX1 - SX0, d, RISE - .004), W('x'), .005))
    for i in range(1, NS):
        x1 = SX1 - i * RUN; P['steps'].append(box('sb', ((SX0 + x1) / 2, cy, RISE * (i + .5)), (x1 - SX0, d, RISE - .004), W('x'), .005))
        dr = link(bpy.data.objects.new('dr', None)); dr.location = (x1 - RUN * .5, SY0 - .012, RISE * (i + .5))
        fr = box('df', (0, 0, 0), (RUN - .02, .022, RISE - .03), W('z'), .005, dr); kn = cyl('kn', (0, -.012, .05), (0, -.035, .05), .014, plain('brass', (.75, .52, .20), .3, 1.0)); kn.parent = dr
        bx = box('dbx', (0, .2, -.02), (RUN - .05, .38, RISE - .08), plain('dbox', (.45, .34, .22), .7), 0, dr)
        for q in range(3): c = box('fold', (0, .10 + q * .11, RISE / 2 - .055), (RUN - .08, .10, .05), cloth(f'fold{(i + q) % 5}', list(COL.values())[(i + q) % 6]), .02, dr)
        P['fronts'].append(dr)
    bed = link(bpy.data.objects.new('gbed', None)); bed.location = ((SX0 + SX1) / 2, SY0, 0); w = SX1 - SX0
    box('gf', (0, -.012, RISE / 2), (w - .02, .024, RISE - .03), pink, .006, bed)
    for s in (-1, 1): k = cyl('gk', (s * .3, -.02, RISE / 2), (s * .3, -.045, RISE / 2), .016, plain('brass', (.75, .52, .20), .3, 1.0)); k.parent = bed
    box('gb', (0, .33, .08), (w - .06, .64, .05), W('x'), .004, bed)
    m = soft('gm', (0, .33, .17), (w - .08, .62, .12), stripe('q_gud', COL['gudiya'], (.90, .82, .80), 8, 0), .12); m.parent = bed; m.location = (0, .33, .17)
    p = soft('gp', (-.45, .33, .26), (.28, .42, .10), cloth('pg', COL['gudiya'])); p.parent = bed; p.location = (-.45, .33, .26)
    P['bed'] = bed; return P


def window_bed(glow=True, parts=False):
    """Maa's bed: a box window pushed 2.5 ft out of the wall. Built so the whole box can slide out as one piece."""
    y0, y1 = WY; z0, z1 = WZ; cy = (y0 + y1) / 2; L = y1 - y0; x0 = R; x1 = R + WD + .12; root = link(bpy.data.objects.new('winbox', None)); P = {'root': root}; g = []
    wd = WD + .12; cx = (x0 + x1) / 2
    g += [box('wbf', (cx, cy, z0 - .05), (wd, L + .10, .10), W('y')), box('wbt', (cx, cy, z1 + .04), (wd + .06, L + .12, .08), W('y')),
          box('wbs1', (cx, y0 - .02, (z0 + z1) / 2), (wd, .05, z1 - z0), W('z')), box('wbs2', (cx, y1 + .02, (z0 + z1) / 2), (wd, .05, z1 - z0), W('z'))]
    for y in (y0 + .02, y0 + L / 3, y0 + 2 * L / 3, y1 - .02): g.append(box('mul', (x1 - .03, y, (z0 + z1) / 2), (.05, .045, z1 - z0), W('z')))
    g.append(box('mulh', (x1 - .03, cy, z0 + .24), (.05, L, .04), W('y'))); gl = box('gl', (x1 - .03, cy, (z0 + z1) / 2), (.006, L, z1 - z0), glass(), 0); gl.visible_shadow = False; g.append(gl)
    P['trim'] = [box('tr1', (R - .012, cy, z1 + .06), (.03, L + .22, .09), W('y')), box('tr2', (R - .012, cy, z0 - .06), (.05, L + .22, .07), W('y')), box('tr3', (R - .012, y0 - .06, (z0 + z1) / 2), (.03, .09, z1 - z0 + .2), W('z')), box('tr4', (R - .012, y1 + .06, (z0 + z1) / 2), (.03, .09, z1 - z0 + .2), W('z'))]
    for o in g: o.parent = root
    bx = R + .38
    P['mat'] = [soft('wm', (bx, cy, z0 + .075), (WD - .02, L - .04, .15), cloth('sheet_w', (.86, .82, .74)), .12)]
    P['quilt'] = [soft('wq', (bx, cy - .35, z0 + .16), (WD - .01, 1.0, .06), stripe('q_maa', COL['maa'], (.85, .66, .30), 6, 1), .3)]
    P['pillow'] = [soft('wp', (bx, y1 - .20, z0 + .20), (.52, .32, .14), cloth('pm', (.90, .74, .50))), soft('wp2', (bx - .1, y1 - .47, z0 + .21), (.34, .13, .30), cloth('pm2', COL['maa']))]
    P['plants'] = [prop('potted_plant_04', (x1 - .16, y0 + .12, z0 + .15), 20, .95), prop('potted_plant_04', (x1 - .17, y0 + .33, z0 + .15), 130, .8)]
    P['radio'] = [prop('cassette_player', (x1 - .15, y1 - .10, z0 + .15), 200, .01)]
    fl = []; wm = plain('fairy', (1, .62, .22), .5, 0, 14.0)
    for i in range(22):
        t = i / 21; p = (x1 - .08, y0 + .05 + (L - .1) * t, z1 - .05 - .10 * abs(math.sin(t * math.pi * 4))); s = bpy.data.meshes.new('f'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.011); bm.to_mesh(s); bm.free(); o = link(bpy.data.objects.new('f', s)); o.location = p; s.materials.append(wm); fl.append(o)
        if i:
            fl.append(cyl('fw', fl_prev, p, .0018, plain('fwire', (.1, .08, .05), .6), 5))
        fl_prev = p
    P['fairy'] = [group('fairy', fl)]
    return P


def finished(windowbed=True, down=False, gbed=False):
    """The whole finished room, nothing moving."""
    a = loft(), dadi_bed(), fold_bed(), stairs()
    if down: a[2]['hinge'].rotation_euler.x = math.pi / 2
    if gbed: a[3]['bed'].location.y -= .62
    w = window_bed() if windowbed else None
    under = [prop('wooden_stool_01', (-1.18, -1.10, 0), 10), prop('brass_pot_02', (-1.18, -1.10, .44), 0, .8)]
    return a + (w, under)


# ------------------------------------------------------------------ people in beds
def static(p, frame=1):
    """Freeze the pose of a frame as a fixed pose (sleepers), so bones can be adjusted by hand."""
    for sd in 'LR': p.grip(sd, frame, .8)
    bpy.context.scene.frame_set(frame); bpy.context.view_layer.update()
    q = {pb.name: (pb.matrix_basis.to_quaternion(), pb.location.copy()) for pb in p.rig.pose.bones}
    for pb in p.rig.pose.bones:
        for c in pb.constraints: c.driver_remove if 0 else None
    p.rig.animation_data_clear()
    for pb in p.rig.pose.bones:
        for c in pb.constraints: c.influence = 0; c.mute = True
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion, pb.location = q[pb.name]
    p.hips0 = p.rig.pose.bones[B + 'Hips'].location.copy()
    return p


def clamp_floor(p, z=0.0):
    """Cloth of someone sitting on the floor (or a bed) spreads on it instead of sinking through."""
    for o in p.rig.children_recursive:
        if o.type != 'MESH' or not any(k in o.name.lower() for k in ('skirt', 'suit', 'pallu')): continue
        ng = bpy.data.node_groups.new('clamp', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        N = ng.nodes; a = N.new('NodeGroupInput'); b = N.new('NodeGroupOutput'); sp = N.new('GeometryNodeSetPosition'); po = N.new('GeometryNodeInputPosition'); sx = N.new('ShaderNodeSeparateXYZ'); cb = N.new('ShaderNodeCombineXYZ'); mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 16; ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY_ADD'; ml.inputs[1].default_value = .03; ml.inputs[2].default_value = z - p.rig.location.z + .004
        L = ng.links.new; L(a.outputs[0], sp.inputs['Geometry']); L(po.outputs[0], sx.inputs[0]); L(no.outputs[0], ml.inputs[0]); L(sx.outputs[0], cb.inputs[0]); L(sx.outputs[1], cb.inputs[1]); L(sx.outputs[2], mx.inputs[0]); L(ml.outputs[0], mx.inputs[1]); L(mx.outputs[0], cb.inputs[2]); L(cb.outputs[0], sp.inputs['Position']); L(sp.outputs[0], b.inputs[0])
        m = o.modifiers.new('clamp', 'NODES'); m.node_group = ng


def bend(p, **deg):
    """bend(p, LeftUpLeg=(x, y, z)): extra turn in degrees about the bone's own axes."""
    for k, v in deg.items():
        pb = p.rig.pose.bones[B + k]; pb.rotation_quaternion = pb.rotation_quaternion @ Euler([math.radians(a) for a in v]).to_quaternion()


def rest(p, arms=True):
    """Straight body, arms by the sides: the base for a sleeping pose."""
    for pb in p.rig.pose.bones:
        n = pb.name.replace(B, '')
        if 'Hand' in n and n not in ('LeftHand', 'RightHand'): continue
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    return p


def lie(p, at, head_yaw, roll=0, z=0.0):
    """Lay the person down: at = where the hips are (x, y); head_yaw = direction the head points (0 = +Y, 90 = -X);
    roll = turn about the body's own length (0 = on the back, 90 / -90 = on a side)."""
    hip = p.rig.data.bones[B + 'Hips'].head_local
    M = Matrix.Rotation(math.radians(head_yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    p.rig.rotation_mode = 'QUATERNION'; p.rig.rotation_quaternion = M.to_quaternion()
    p.rig.location = Vector((at[0], at[1], 0)) - (M.to_3x3() @ hip)
    bpy.context.view_layer.update(); lo = low(p); p.rig.location.z += z - lo; bpy.context.view_layer.update(); return p


def verts(p, dep=None):
    dep = dep or bpy.context.evaluated_depsgraph_get(); out = []
    for o in [p.mesh] + [x for x in p.rig.children_recursive if x.type == 'MESH']:
        if o.hide_render or o.get('acc'): continue
        e = o.evaluated_get(dep); m = e.to_mesh(); n = len(m.vertices); a = np.empty(n * 3); m.vertices.foreach_get('co', a); e.to_mesh_clear()
        M = np.array(o.matrix_world); out.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    return np.concatenate(out)


def low(p):
    v = verts(p); return float(np.percentile(v[:, 2], 1.0))


def breathe(p, n, amp=1.6, period=100, phase=0.0):
    pb = p.rig.pose.bones[B + 'Spine1']; q = pb.rotation_quaternion.copy()
    for f in range(1, n + 12, 10):
        a = amp * math.sin(2 * math.pi * (f / period + phase)); pb.rotation_quaternion = q @ Euler((math.radians(-a), 0, 0)).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)


def blanket(name, ps, rect, z, m, n=0, res=.028, off=.022, phase=0.0, over=None):
    """A cotton sheet laid over sleeping people: heights are read off their bodies, then smoothed. over: how far edges hang (x0,x1,y0,y1)."""
    x0, x1, y0, y1 = rect; nx = int((x1 - x0) / res) + 1; ny = int((y1 - y0) / res) + 1
    hgt = np.full((nx, ny), z, float)
    for p in ps:
        v = verts(p); ix = np.round((v[:, 0] - x0) / res).astype(int); iy = np.round((v[:, 1] - y0) / res).astype(int)
        ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny); np.maximum.at(hgt, (ix[ok], iy[ok]), v[ok, 2])
    def nb(a, f):
        P = np.pad(a, 1, mode='edge'); return f(np.stack([P[1 + i:P.shape[0] - 1 + i, 1 + j:P.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)]))
    h = nb(nb(hgt, lambda s: s.max(0)), lambda s: s.max(0)); base = h.copy()
    for k in range(14): h = np.maximum(nb(h, lambda s: s.mean(0)), z)
    h = np.maximum(h, nb(hgt, lambda s: s.max(0)))
    for k in range(3): h = nb(h, lambda s: s.mean(0))
    rng = np.random.default_rng(abs(hash(name)) % 999); X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij')
    h = h + off + .006 * np.sin(X * 31 + 9 * np.sin(Y * 4)) + .005 * np.sin(Y * 27 + 7 * np.sin(X * 5))
    vs = np.stack([X.ravel(), Y.ravel(), h.ravel()], 1); fs = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs)
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); me.materials.append(m)
    if n:
        o.shape_key_add(name='b'); k = o.shape_key_add(name='breath'); w = (h - z - off).ravel(); w = np.clip(w / max(.05, w.max()), 0, 1)
        for i, d in enumerate(k.data): d.co.z += .012 * w[i]
        for f in range(1, n + 12, 10): k.value = .5 + .5 * math.sin(2 * math.pi * (f / 100 + phase)); k.keyframe_insert('value', frame=f)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .018; s.offset = -1; return o


# ------------------------------------------------------------------ camera
def cam(keys, lens=24, dof=None, shake=0.0):
    """keys: [(frame, position, target)] ; smooth between them."""
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); s = bpy.context.scene; s.camera = o; c.lens = lens; c.clip_start = .02
    t = link(bpy.data.objects.new('aim', None)); k = o.constraints.new('TRACK_TO'); k.target = t; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    for f, p, q in keys:
        o.location = p; o.keyframe_insert('location', frame=f); t.location = q; t.keyframe_insert('location', frame=f)
    for ob in (o, t):
        for cc in fc(ob):
            for kp in cc.keyframe_points: kp.interpolation = 'SINE'; kp.easing = 'EASE_IN_OUT'
    if dof: c.dof.use_dof = True; c.dof.focus_object = t; c.dof.aperture_fstop = dof
    return o


# ------------------------------------------------------------------ measurements drawn in the room
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Poppins-Bold.ttf')
def dim(a, b, text, f0, f1, at=None, size=.16, r=.006, col=(1, 1, 1)):
    """A white measuring line from a to b with end ticks and its size, always facing the camera, growing from a at frame f0."""
    a, b = Vector(a), Vector(b); m = plain('dimw', col, .5, 0, 2.2); L = (b - a).length; d = (b - a).normalized()
    e = link(bpy.data.objects.new('dim', None)); e.location = a; e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    c = cyl('dl', (0, 0, 0), (0, 0, L), r, m, 8); c.parent = e
    for z in (0, L): s = cyl('dt', (-.05, 0, z), (.05, 0, z), r, m, 8); s.parent = e; s = cyl('dt', (0, -.05, z), (0, .05, z), r, m, 8); s.parent = e
    ease(e, 'scale', [(f0, (1, 1, .02)), (f0 + 9, (1, 1, 1))]); show(e, f0, f1)
    cu = bpy.data.curves.new('dtxt', 'FONT'); cu.body = text; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.extrude = .002
    t = link(bpy.data.objects.new('dtxt', cu)); t.location = at or (a + b) / 2 + Vector((0, 0, .13)); cu.materials.append(m)
    k = t.constraints.new('COPY_ROTATION'); k.target = bpy.context.scene.camera; show(t, f0 + 4, f1); CUES.append(('pop', f0 + 4)); return e
