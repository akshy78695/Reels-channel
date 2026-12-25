"""The family of makeover reel 1: six people, one colour each."""
import os, sys, math, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, bmesh
from mathutils import Vector
import people
from people import person, LOOKS, B

LOOKS['kid_boy'] = dict(LOOKS['boy'], age=0.2, weight=0.5, height=0.45)
LOOKS['kid_girl'] = dict(LOOKS['girl'], age=0.165, weight=0.5, height=0.4)
LOOKS['son'] = dict(LOOKS['man_young'], age=0.44, weight=0.48, muscle=0.5, height=0.42)
COL = {'maa': (0.50, 0.03, 0.06), 'dadi': (0.60, 0.50, 0.78), 'papa': (0.10, 0.22, 0.50),
       'rohan': (0.03, 0.30, 0.27), 'chhotu': (0.90, 0.45, 0.03), 'gudiya': (0.88, 0.24, 0.38)}
SPEC = {
    'maa':    dict(look='woman_middle', clothes=['toigo_long_full_skirt', 'toigo_basic_tucked_t-shirt'], hair='braid01'),
    'dadi':   dict(look='woman_old', clothes=['toigo_long_full_skirt', 'toigo_basic_tucked_t-shirt'], hair='braid01'),
    'papa':   dict(look='man_middle', clothes=['male_casualsuit06'], hair='short01', facial='moustache', hair_color=(0.06, 0.055, 0.05)),
    'rohan':  dict(look='son', clothes=['male_casualsuit04'], hair='short02'),
    'chhotu': dict(look='kid_boy', clothes=['male_casualsuit04'], hair='short04'),
    'gudiya': dict(look='kid_girl', clothes=['female_casualsuit01'], hair='ponytail01'),
}
SUIT = {'papa': ((0.86, 0.85, 0.80), COL['papa']), 'rohan': (COL['rohan'], (0.30, 0.31, 0.33)),
        'chhotu': (COL['chhotu'], (0.16, 0.22, 0.36)), 'gudiya': (COL['gudiya'], (0.85, 0.72, 0.74))}


def cloth(name, rgb, rough=0.85):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = 0.25
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 14; n.inputs['Detail'].default_value = 3
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.02
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def _parts(o):
    """Loose pieces of a garment, as lists of polygon indices, lowest first."""
    me = o.data; par = list(range(len(me.vertices)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges:
        a, b = f(e.vertices[0]), f(e.vertices[1])
        if a != b: par[a] = b
    g = {}
    for pl in me.polygons: g.setdefault(f(pl.vertices[0]), []).append(pl.index)
    z = lambda ps: sum(me.vertices[me.polygons[i].vertices[0]].co.z for i in ps) / len(ps)
    return sorted(g.values(), key=z)


def two_piece(p, top, bottom):
    for o in p.rig.children_recursive:
        if o.type == 'MESH' and 'casualsuit' in o.name.lower():
            o.data.materials.clear()
            o.data.materials.append(cloth(p.name + '_top', top)); o.data.materials.append(cloth(p.name + '_bot', bottom))
            ps = _parts(o); big = [q for q in ps if len(q) > 40]
            low = set(big[0]) if len(big) > 1 else set()
            zs = [o.data.vertices[v].co.z for i in low for v in o.data.polygons[i].vertices]
            cut = max(zs) if zs else 0.5
            for q in ps:
                if set(q) == low or (len(q) <= 40 and o.data.vertices[o.data.polygons[q[0]].vertices[0]].co.z < cut): 
                    for i in q: o.data.polygons[i].material_index = 1


def saree(p, rgb, border):
    """Skirt and blouse in one family of colour, and a pallu cut from the torso's own surface so it always fits."""
    for o in p.rig.children_recursive:
        n = o.name.lower()
        if o.type != 'MESH': continue
        if 'skirt' in n: o.data.materials.clear(); o.data.materials.append(cloth(p.name + '_saree', rgb))
        if 't-shirt' in n: o.data.materials.clear(); o.data.materials.append(cloth(p.name + '_blouse', border))
    src = p.mesh; bpy.context.view_layer.update()
    hb = {b.name: b.head_local for b in p.rig.data.bones}
    sh = hb[B + 'LeftArm']; hip = hb[B + 'Hips']; mid = hb[B + 'Spine2']
    side = 1 if sh.x > 0 else -1
    dep = bpy.context.evaluated_depsgraph_get()
    keys = src.data.shape_keys                          # body shape lives in shape keys: read the mixed shape
    ob = src.copy(); ob.data = src.data.copy(); bpy.context.collection.objects.link(ob); ob.name = p.name + '_pallu'
    if keys:
        ob.shape_key_add(name='mix', from_mix=True)
        co = [k.co.copy() for k in ob.data.shape_keys.key_blocks['mix'].data]
        ob.shape_key_clear()
        for v, c in zip(ob.data.vertices, co): v.co = c
    for m in list(ob.modifiers):
        if m.type != 'ARMATURE': ob.modifiers.remove(m)
    toR = p.rig.matrix_world.inverted() @ src.matrix_world
    names = {g.index: g.name for g in src.vertex_groups}
    armish = [i for i, n in names.items() if any(k in n for k in ('ForeArm', 'Hand', 'RightArm', 'Head', 'UpLeg', 'Leg', 'Foot'))]
    la = [i for i, n in names.items() if n.endswith('LeftArm')]
    # diagonal band on the front from right hip to left shoulder; straight down behind the left shoulder
    a = Vector((-side * 0.17, hip.z - 0.02)); b = Vector((side * abs(sh.x) * 0.72, sh.z + 0.06)); d = (b - a).normalized(); nrm = Vector((-d.y, d.x))
    keep = {}
    me = ob.data
    for v in me.vertices:
        c = toR @ v.co
        w = {g.group: g.weight for g in v.groups}
        if sum(w.get(i, 0) for i in armish) > 0.35 or sum(w.get(i, 0) for i in la) > 0.45: continue
        if c.z < hip.z - 0.06 or c.z > sh.z + 0.10: continue
        yaxis = mid.y
        if c.y < yaxis + 0.015:
            t = (Vector((c.x, c.z)) - a).dot(nrm)
            if -0.075 < t < 0.105: keep[v.index] = abs(t - 0.015) > 0.068
        else:
            t = c.x * side - abs(sh.x) * 0.62
            if -0.085 < t < 0.075: keep[v.index] = abs(t + 0.005) > 0.06
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    dl = [v for v in bm.verts if v.index not in keep]
    bmesh.ops.delete(bm, geom=dl, context='VERTS')
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(cloth(p.name + '_saree', rgb))
    for pl in me.polygons: pl.material_index = 0; pl.use_smooth = True
    sb = ob.modifiers.new('sub', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1
    sm = ob.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 12
    di = ob.modifiers.new('out', 'DISPLACE'); di.strength = 0.026; di.mid_level = 0.0
    so = ob.modifiers.new('th', 'SOLIDIFY'); so.thickness = 0.004; so.offset = 1
    return ob


def grey(p, val=0.55):
    for o in p.rig.children_recursive:
        if o.type == 'MESH' and (p.hair_name in o.name.lower() or 'eyebrow' in o.name.lower()):
            for sl in o.material_slots:
                nt = sl.material.node_tree
                bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                tx = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image), None)
                if not bs or not tx: continue
                h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = 0; h.inputs['Value'].default_value = 3.5
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = 0.5
                mx.inputs[7].default_value = (val, val * .98, val * .95, 1)
                nt.links.new(tx.outputs['Color'], h.inputs['Color']); nt.links.new(h.outputs['Color'], mx.inputs[6])
                nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
                for l in list(bs.inputs['Roughness'].links): nt.links.remove(l)
                bs.inputs['Roughness'].default_value = .85; bs.inputs['Specular IOR Level'].default_value = .2


def face(p, **w):
    """Set expression sliders by name, e.g. face(p, eye_closure=1, mouth_corner_puller=.5); refits lashes and brows."""
    TS = importlib.import_module('bl_ext.user_default.mpfb.services.targetservice').TargetService
    CS = importlib.import_module('bl_ext.user_default.mpfb.services.clothesservice').ClothesService
    LS = importlib.import_module('bl_ext.user_default.mpfb.services.locationservice').LocationService
    base = os.path.join(LS.get_mpfb_data('targets'), 'expression', 'units', 'asian')
    for k, v in w.items():
        k = k.replace('_', '-')
        for f in sorted(os.listdir(base)):
            n = f.split('.')[0]
            if n == k or n.replace('-left', '').replace('-right', '') == k:
                TS.load_target(p.mesh, os.path.join(base, f), weight=v)
    for o in p.rig.children_recursive:
        n = o.name.lower()
        if o.type == 'MESH' and ('eyelash' in n or 'eyebrow' in n):
            try: CS.fit_clothes_to_human(o, p.mesh)
            except Exception as e: print('refit', n, e)


def shape(p, **w):
    """Set head-shape sliders by name (both sides), e.g. shape(p, head_round=.4, eye_scale_incr=.4)."""
    TS = importlib.import_module('bl_ext.user_default.mpfb.services.targetservice').TargetService
    CS = importlib.import_module('bl_ext.user_default.mpfb.services.clothesservice').ClothesService
    LS = importlib.import_module('bl_ext.user_default.mpfb.services.locationservice').LocationService
    base = LS.get_mpfb_data('targets'); D = [os.path.join(base, d, f) for d in ('head', 'chin', 'cheek', 'eyes', 'mouth', 'nose', 'neck', 'forehead', 'eyebrows') for f in sorted(os.listdir(os.path.join(base, d)))]
    for k, v in w.items():
        k = k.replace('_', '-'); hit = [f for f in D if os.path.basename(f).split('.')[0] in (k, 'l-' + k, 'r-' + k)]
        if not hit: print('Error: no slider', k)
        for f in hit: TS.load_target(p.mesh, f, weight=v)
    for o in p.rig.children_recursive:
        if o.type == 'MESH' and any(q in o.name.lower() for q in ('eyelash', 'eyebrow', 'low-poly', 'teeth', 'tongue')):
            try: CS.fit_clothes_to_human(o, p.mesh)
            except Exception as e: print('refit', o.name, e)


SHAPE = {'maa': dict(head_round=.35, head_fat_incr=.25, chin_width_decr=.45, chin_height_decr=.35, chin_prominent_decr=.3, eye_scale_incr=.55, mouth_lowerlip_volume_incr=.7, mouth_upperlip_volume_incr=.7, cheek_volume_incr=.25, neck_scale_horiz_decr=.6, nose_scale_horiz_decr=.3)}


def make(who, **face_w):
    s = dict(SPEC[who]); p = person(who, **s)
    if who in SHAPE: shape(p, **SHAPE[who])
    if face_w: face(p, **face_w)
    if who in SUIT: two_piece(p, *SUIT[who])
    if who in ('maa', 'dadi'):
        import attire
        if who == 'maa': attire.dress(p, COL['maa'], (0.55, 0.30, 0.04))
        else: grey(p); attire.dress(p, COL['dadi'], (0.80, 0.76, 0.86), (.62, .58, .66), (.42, .41, .40), plait=False, sindoor=False, chain=False, bangles=((.80, .78, .74), (.8, .55, .2)))
    for o in p.rig.children_recursive:
        for m in getattr(o, 'modifiers', []):
            if m.type == 'ARMATURE': m.use_deform_preserve_volume = False
    return p


def soften_shoulders(p, amt=0.35):
    """Motion capture shrugs the shoulders; keep only part of that turn so sleeves sit naturally."""
    from mathutils import Quaternion
    act = p.rig.animation_data.action
    import mocap
    for fc in mocap._fcurves(act):
        if ('LeftShoulder' in fc.data_path or 'RightShoulder' in fc.data_path) and 'rotation' in fc.data_path:
            rest = 1.0 if (fc.array_index == 0 and 'quaternion' in fc.data_path) else 0.0
            for k in fc.keyframe_points: k.co.y = rest + (k.co.y - rest) * amt; 
