"""Naina and Maa, and the lantern, for "Teesri awaaz"."""
from chars import *
import attire, math
from kit import plain, link
from night import lathe, torus, cyl
SKIN['naina'] = 'tara/tara.png'
LOOKS['naina'] = dict(LOOKS['woman_young'], cup=.15, age=.46, weight=.46, race={'asian': .34, 'caucasian': .40, 'african': .26})
MVA = MV + ('mouth_upward_retraction',)


def make_naina():
    p = person('naina', look='naina', outfit='kurta_pyjama', outfit_color=(.40, .20, .02), hair=None, tone=(1, 1, 1))
    sliders(p, dict(head_round=.35, eye_scale_incr=.75, chin_width_decr=.15, mouth_lowerlip_volume_incr=.25, mouth_upperlip_volume_incr=.35, nose_scale_horiz_decr=.05), MV)
    p.co = rest(p.mesh); eyes(p); br = {k: p.eye[k] for k in 'LR'}; eyes(p, 'blind'); p.white = p.eye; p.eye = br; m = geo_paint(p); paint(p, 'eyedark', m ** 1.8 * .50); paint(p, 'lipdark', np.zeros(len(m)))
    for k, e in p.white.items(): e.name = 'naina_white' + k; e.hide_render = True
    skin(p, 'naina', (.70, .50, .38), sss=.11, rough=.50); p.hair_name = '~none~'; attire.hairdo(p, plait=True, bun=False, sindoor=False); parted_hair(p, 42000, grey=0, face=200)
    from fam import two_piece; two_piece(p, (.46, .21, .020), (.42, .36, .26)); T = bpy.data.materials['naina_top']; folds(T, 6, .022)
    for o in p.rig.children_recursive:
        if o.type == 'MESH' and 'shift' in o.name: o.data.materials.clear(); o.data.materials.append(T)
    return p


def make_maa(name='maa', grey=.20):
    p = person(name, look='maa', clothes=['toigo_basic_tucked_t-shirt'], hair=None, tone=(1, 1, 1))
    sliders(p, dict(head_round=.25, eye_scale_incr=.45, chin_width_decr=.2, mouth_lowerlip_volume_incr=.3), MVA); p.co = rest(p.mesh); eyes(p); br = {k: p.eye[k] for k in 'LR'}; eyes(p, 'blind'); p.white = p.eye; p.eye = br; m = geo_paint(p); paint(p, 'eyedark', m ** 1.3 * .5); paint(p, 'lipdark', np.zeros(len(m)))
    for k, e in p.white.items(): e.name = name + '_white' + k; e.hide_render = True
    skin(p, 'maa', (.80, .60, .47)); p.hair_name = '~none~'; attire.dress(p, (.30, .020, .045), (.05, .12, .10), (.62, .38, .10), plait=True, sindoor=False, bun=False, bangles=((.50, .02, .03), (.8, .5, .12)))
    folds(bpy.data.materials[name + '_blouse'], 7, .020); parted_hair(p, 42000, grey=grey, face=260); return p


def lantern():
    """A tin hurricane lantern about 27 cm tall. Everything hangs on the empty 'lantern' (its foot)."""
    tin = plain('ltin', (.16, .05, .03), .42, .7); wire = plain('lwire', (.20, .19, .17), .35, 1.0); E = bpy.data.objects.new('lantern', None); link(E); g = []
    g.append(lathe('lfoot', [(0, 0), (.066, 0), (.070, .006), (.070, .020), (.062, .034), (.060, .052), (.034, .062), (.030, .070), (0, .070)], (0, 0, 0), tin, 48))
    gl = bpy.data.materials.new('lglass'); gl.use_nodes = True; b = gl.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = .06; b.inputs['IOR'].default_value = 1.06; b.inputs['Base Color'].default_value = (1, .93, .80, 1)
    o = lathe('lchimney', [(.029, .070), (.044, .095), (.047, .115), (.042, .140), (.030, .168), (.028, .172)], (0, 0, 0), gl, 48); o.visible_shadow = False; g.append(o)
    g.append(lathe('lcap', [(0, .214), (.016, .212), (.022, .200), (.040, .190), (.041, .184), (.030, .176), (.031, .168), (0, .168)], (0, 0, 0), tin, 48)); g.append(cyl('lburn', (0, 0, .070), (0, 0, .084), .011, tin))
    for s in (-1, 1): g.append(cyl('ltube', (s * .058, 0, .045), (s * .058, 0, .190), .005, tin)); g.append(cyl('ltube2', (s * .058, 0, .190), (s * .034, 0, .200), .005, tin))
    for z in (.100, .132): g.append(torus('lguard', (0, 0, z), .050, .0012, wire)); g[-1].rotation_euler = (0, 0, 0)
    n = 20; pts = [(.060 * math.cos(math.pi * i / n), 0, .190 + .085 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for a, c in zip(pts, pts[1:]): g.append(cyl('lbail', a, c, .0016, wire, 8))
    fm = bpy.data.materials.new('lflame'); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .46, .12, 1); e.inputs[1].default_value = 28; u = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], u.inputs[0])
    f = lathe('lflame', [(0, 0), (.006, .002), (.0095, .012), (.007, .026), (.002, .040), (0, .043)], (0, 0, .084), fm, 24); f.visible_shadow = False; g.append(f)
    for o in g: o.parent = E
    l = bpy.data.lights.new('lanternl', 'POINT'); l.energy = 9; l.color = (1, .50, .20); l.shadow_soft_size = .016; q = link(bpy.data.objects.new('lanternl', l)); q.location = (0, 0, .110); q.parent = E; return E
