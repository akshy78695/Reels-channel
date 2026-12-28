"""The night room of "Chappal" (built from the Saans room). Metres. Bed's head is at the back wall (+Y); the barred window is on the left wall (-X), so moonlight crosses the bed."""
import os, sys, math, random
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")]
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from kit import tex, plain, box, soft, cyl, prop, link, A
from fam import cloth, B
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(HERE, 'gen'); os.makedirs(GEN, exist_ok=True)
X0, X1, Y0, Y1, H = -1.85, 1.95, -2.35, 1.95, 2.85
BX, BY = .78, (-.13, 1.86); MT = .56                 # bed half width, foot and head, top of the mattress
WY = (-.35, .85); WZ = (1.0, 2.12)                    # window opening on the left wall


def pics():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    f = lambda s: ImageFont.truetype(os.path.join(HERE, '..', 'assets', 'fonts', 'Poppins-Medium.ttf'), s)
    p = os.path.join(GEN, 'clock.png')
    if not os.path.exists(p):
        S = 1024; im = Image.new('RGB', (S, S), (226, 218, 196)); d = ImageDraw.Draw(im); c = S / 2
        for i in range(60):
            a = math.radians(i * 6); r1 = 470; r0 = 430 if i % 5 == 0 else 455; w = 12 if i % 5 == 0 else 4
            d.line([c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)], fill=(24, 22, 20), width=w)
        for h in range(1, 13): a = math.radians(h * 30); d.text((c + 365 * math.sin(a), c - 365 * math.cos(a)), str(h), font=f(96), fill=(24, 22, 20), anchor='mm')
        im.save(p)
    p = os.path.join(GEN, 'chadar.png')                 # a block-printed cotton razai: cream ground, madder flowers, indigo leaves
    if not os.path.exists(p):
        W = 2048; im = Image.new('RGB', (W, W), (188, 170, 132)); d = ImageDraw.Draw(im); md, ind, oc = (122, 26, 22), (26, 40, 70), (178, 112, 30)
        def flower(x, y, r):
            for i in range(8): a = i * math.pi / 4; cx, cy = x + r * .62 * math.cos(a), y + r * .62 * math.sin(a); d.ellipse([cx - r * .34, cy - r * .34, cx + r * .34, cy + r * .34], fill=md)
            d.ellipse([x - r * .34, y - r * .34, x + r * .34, y + r * .34], fill=oc); d.ellipse([x - r * .15, y - r * .15, x + r * .15, y + r * .15], fill=md)
            for i in range(4):
                a = i * math.pi / 2 + math.pi / 4; ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux; d.polygon([(x + ux * r * 1.05, y + uy * r * 1.05), (x + ux * r * 1.45 + vx * r * .22, y + uy * r * 1.45 + vy * r * .22), (x + ux * r * 1.95, y + uy * r * 1.95), (x + ux * r * 1.45 - vx * r * .22, y + uy * r * 1.45 - vy * r * .22)], fill=ind)
        n_ = 8; st = W // n_
        for j in range(n_):
            for i in range(-1, n_ + 1): flower(i * st + st / 2 + (st / 2 if j % 2 else 0), j * st + st / 2, 44)
        for k in range(0, W, W // 2): d.rectangle([0, k, W, k + 58], fill=md); d.rectangle([0, k + 10, W, k + 16], fill=oc); d.rectangle([0, k + 42, W, k + 48], fill=oc)
        n = np.asarray(im).astype(np.float32); t = np.random.default_rng(1).normal(0, 9, (W, W, 1)); n += t; n[::4] *= .88; n[:, ::4] *= .92
        Image.fromarray(np.clip(n, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)).save(p)
    for nm, base, stain in (('sole_w.png', (216, 214, 204), (92, 80, 62)), ('sole_k.png', (222, 176, 60), (110, 74, 24))):      # the footbed: pale rubber, darkened where the foot has worn it
        p = os.path.join(GEN, nm)
        if os.path.exists(p): continue
        W, Hh = 700, 1400; im = Image.new('RGB', (W, Hh), base); m = Image.new('L', (W, Hh), 0); d = ImageDraw.Draw(m)
        d.ellipse([200, 1010, 500, 1340], fill=235); d.ellipse([150, 330, 560, 640], fill=220); d.polygon([(330, 600), (520, 600), (480, 1060), (360, 1060)], fill=130)
        for x, y, r in ((215, 190, 74), (345, 150, 50), (430, 175, 44), (500, 220, 40), (555, 285, 36)): d.ellipse([x - r, y - r * 1.25, x + r, y + r * 1.25], fill=215)
        m = m.filter(ImageFilter.GaussianBlur(26)); r_ = np.random.default_rng(3); blot = Image.fromarray((r_.random((28, 14)) * 255).astype(np.uint8)).resize((W, Hh), Image.BICUBIC); a_ = np.asarray(m).astype(np.float32) / 255 * (.55 + .6 * np.asarray(blot).astype(np.float32) / 255) * .8; n = np.asarray(im).astype(np.float32) * (1 - a_[..., None]) + np.array(stain) * a_[..., None]
        yy, xx = np.mgrid[0:Hh, 0:W]; n *= (.93 + .07 * (((xx // 9 + yy // 9) % 2) > 0))[..., None]; n += r_.normal(0, 5, (Hh, W, 1)); Image.fromarray(np.clip(n, 0, 255).astype(np.uint8)).save(p)
    p = os.path.join(GEN, 'calendar.png')
    if not os.path.exists(p):
        W, Hh = 700, 1000; im = Image.new('RGB', (W, Hh), (222, 214, 190)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 520], fill=(150, 62, 30)); d.ellipse([210, 110, 490, 390], fill=(226, 168, 60)); 
        for i in range(24): a = i * math.pi / 12; d.line([350 + 150 * math.cos(a), 250 + 150 * math.sin(a), 350 + 215 * math.cos(a), 250 + 215 * math.sin(a)], fill=(226, 168, 60), width=10)
        d.text((350, 575), 'DECEMBER', font=f(58), fill=(150, 30, 24), anchor='mm')
        for i in range(31): d.text((70 + (i + 1) % 7 * 94, 660 + (i + 1) // 7 * 66), str(i + 1), font=f(38), fill=(150, 30, 24) if (i + 1) % 7 == 5 else (30, 28, 26), anchor='mm')
        im.save(p)


def imgmat(name, file, rough=.6, uv=True, bump=0, scale=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(GEN, file), check_existing=True)
    u = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; nt.links.new(u.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if bump:
        bw = nt.nodes.new('ShaderNodeRGBToBW'); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .002; nt.links.new(t.outputs[0], bw.inputs[0]); nt.links.new(bw.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def wallmat():
    """Old two-tone distemper: teal-green below, dull cream above, peeling to grey cement, damp near the top."""
    m = bpy.data.materials.new('oldwall'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = nt.nodes['Principled BSDF']
    g = N('ShaderNodeNewGeometry'); pos = g.outputs['Position']; sp = N('ShaderNodeSeparateXYZ'); L(pos, sp.inputs[0])
    def im(folder, f, sc, nc=False):
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{A}/textures/{folder}/{f}.jpg', check_existing=True); t.projection = 'BOX'; t.projection_blend = .1; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc,) * 3; L(pos, mp.inputs[0]); L(mp.outputs[0], t.inputs[0])
        if nc: t.image.colorspace_settings.name = 'Non-Color'
        return t.outputs[0]
    def noise(sc, det=6, dis=0): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dis; L(pos, n.inputs['Vector']); return n.outputs['Fac']
    def ramp(s, a, c): r = N('ShaderNodeMapRange'); r.inputs[1].default_value = a; r.inputs[2].default_value = c; L(s, r.inputs[0]); return r.outputs[0]
    def mix(a, c, f, mode='MIX'):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
        for s, v in ((x.inputs[6], a), (x.inputs[7], c), (x.inputs[0], f)):
            if hasattr(v, 'is_output'): L(v, s)
            else: s.default_value = (*v, 1) if isinstance(v, tuple) else v
        return x.outputs[2]
    def ma(op, a, c): x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = True; [L(v, s) if hasattr(v, 'is_output') else setattr(s, 'default_value', v) for s, v in zip(x.inputs, (a, c))]; return x.outputs[0]
    pl = im('white_plaster_02', 'color', .55); low = ramp(sp.outputs[2], 1.082, 1.078)
    paint = mix(mix((.60, .56, .43), (.235, .085, .070), low), pl, .55, 'MULTIPLY'); paint = mix(paint, (1.9, 1.9, 1.9), 1.0, 'MULTIPLY')
    line = ma('MULTIPLY', ramp(sp.outputs[2], 1.066, 1.070), ramp(sp.outputs[2], 1.096, 1.092)); paint = mix(paint, (.05, .035, .03), line)
    grime = ma('MULTIPLY', noise(1.6, 8, .6), .75); paint = mix(paint, (.20, .18, .14), ma('SUBTRACT', grime, .22))
    n1 = noise(2.3, 9, .35); peel = ramp(n1, .605, .612); edge = ma('SUBTRACT', ramp(n1, .588, .600), peel)
    col = mix(paint, im('cracked_concrete_wall', 'color', .7), peel); col = mix(col, (.55, .53, .46), ma('MULTIPLY', edge, .45))
    damp = ma('MULTIPLY', ramp(sp.outputs[2], 1.9, 2.9), ramp(noise(1.1, 5, 1), .42, .62)); col = mix(col, (.10, .11, .09), ma('MULTIPLY', damp, .65)); L(col, b.inputs['Base Color'])
    L(ma('ADD', ma('MULTIPLY', im('white_plaster_02', 'rough', .55, True), .35), .42), b.inputs['Roughness'])
    h = ma('ADD', ma('MULTIPLY', ma('SUBTRACT', 1.0, peel), .6), ma('MULTIPLY', noise(38, 6), .16)); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .006; L(h, bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m


def curtain(name, y, z0, z1, w, m, seed=0, x=X0 + .09):
    ny, nz = 90, 40; vs, uv = [], []
    for j in range(nz + 1):
        t = j / nz; z = z1 + (z0 - z1) * t
        for i in range(ny + 1):
            u = i / ny; a = u * 2 * math.pi * 6 + seed; pin = 1 - .18 * math.exp(-((t - .55) / .25) ** 2)
            vs.append((x + .032 * math.sin(a) * (.6 + .5 * t) + .010 * math.sin(a * 2.3 + t * 5 + seed), y + (u - .5) * w * pin, z)); uv.append((u, t))
    fs = [(j * (ny + 1) + i, j * (ny + 1) + i + 1, (j + 1) * (ny + 1) + i + 1, (j + 1) * (ny + 1) + i) for j in range(nz) for i in range(ny)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = link(bpy.data.objects.new(name, me)); me.materials.append(m)
    for f in me.polygons: f.use_smooth = True
    s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .002; return o


def disc(name, c, r, n, m, t=.002, uvm=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.verify(); vs = [bm.verts.new((r * math.cos(2 * math.pi * i / 64), 0, r * math.sin(2 * math.pi * i / 64))) for i in range(64)]; f = bm.faces.new(vs)
    for l in f.loops: l[uvl].uv = (l.vert.co.x / r / 2 + .5, l.vert.co.z / r / 2 + .5)
    bm.normal_update()
    if f.normal.y > 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.location = c; me.materials.append(m); return o


def torus(name, c, R, r, m, sy=1.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=72, minor_segments=14, location=c, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.name = name; o.scale = (1, 1, sy); o.data.materials.append(m)
    for f in o.data.polygons: f.use_smooth = True
    return o


def lathe(name, prof, c, m, seg=48):
    vs = [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for r, z in prof for i in range(seg)]; fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = link(bpy.data.objects.new(name, me)); o.location = c; me.materials.append(m)
    for f in me.polygons: f.use_smooth = True
    return o


def build():
    pics(); R = {}
    wm = wallmat(); fl = tex('floor', 'floor_tiles_06', 1.15, val=.62, sat=.8); wood = tex('bedwood', 'wood_table_worn', .9, val=.42, sat=.95, rough=.42); woodz = tex('bedwoodz', 'wood_table_worn', .9, val=.42, sat=.95, rough=.42, rot=(0, math.pi / 2, 0))
    T = .12
    box('floorb', ((X0 + X1) / 2, (Y0 + Y1) / 2, -.05), (X1 - X0 + .4, Y1 - Y0 + .4, .1), fl, 0)
    box('ceil', ((X0 + X1) / 2, (Y0 + Y1) / 2, H + .05), (X1 - X0 + .4, Y1 - Y0 + .4, .1), tex('ceiling', 'plaster_grey_04', 1.6, val=.55, rough=.9), 0)
    box('backw', ((X0 + X1) / 2, Y1 + T / 2, H / 2), (X1 - X0 + .3, T, H), wm, 0); box('rightw', (X1 + T / 2, (Y0 + Y1) / 2, H / 2), (T, Y1 - Y0 + .3, H), wm, 0); box('frontw', ((X0 + X1) / 2, Y0 - T / 2, H / 2), (X1 - X0 + .3, T, H), wm, 0)
    cx = X0 - T / 2
    box('lw1', (cx, (Y0 + WY[0]) / 2, H / 2), (T, WY[0] - Y0, H), wm, 0); box('lw2', (cx, (Y1 + WY[1]) / 2, H / 2), (T, Y1 - WY[1], H), wm, 0); box('lw3', (cx, sum(WY) / 2, WZ[0] / 2), (T, WY[1] - WY[0], WZ[0]), wm, 0); box('lw4', (cx, sum(WY) / 2, (WZ[1] + H) / 2), (T, WY[1] - WY[0], H - WZ[1]), wm, 0)
    sk = plain('skirting', (.07, .035, .03), .5)
    for n, c, s in (('s1', ((X0 + X1) / 2, Y1 - .008, .05), (X1 - X0, .016, .1)), ('s2', (X1 - .008, (Y0 + Y1) / 2, .05), (.016, Y1 - Y0, .1)), ('s3', (X0 + .008, (Y0 + Y1) / 2, .05), (.016, Y1 - Y0, .1))): box(n, c, s, sk, .003)
    # window: frame, shutters' centre post, iron grill with a simple ornament row
    fr = plain('winframe', (.05, .075, .075), .45); ir = plain('iron', (.03, .032, .035), .45, .6); ym = sum(WY) / 2; zm = sum(WZ) / 2; hh = WZ[1] - WZ[0]; ww = WY[1] - WY[0]
    for c, s in (((X0 - .05, WY[0] + .025, zm), (.07, .05, hh)), ((X0 - .05, WY[1] - .025, zm), (.07, .05, hh)), ((X0 - .05, ym, WZ[0] + .025), (.07, ww, .05)), ((X0 - .05, ym, WZ[1] - .025), (.07, ww, .05)), ((X0 - .05, ym, zm), (.05, .045, hh))): box('wf', c, s, fr, .004)
    for i in range(1, 12): y = WY[0] + ww * i / 12; cyl('gb', (X0 - .035, y, WZ[0] + .03), (X0 - .035, y, WZ[1] - .03), .0055, ir, 10)
    for z in (WZ[0] + .32, WZ[1] - .32, WZ[1] - .10): box('gh', (X0 - .035, ym, z), (.012, ww - .06, .014), ir, .002)
    for i in range(12):
        y = WY[0] + ww * (i + .5) / 12; zc = WZ[1] - .21
        for a, b in (((y - .045, zc), (y, zc + .10)), ((y, zc + .10), (y + .045, zc)), ((y + .045, zc), (y, zc - .10)), ((y, zc - .10), (y - .045, zc))): cyl('gd', (X0 - .035, a[0], a[1]), (X0 - .035, b[0], b[1]), .004, ir, 8)
    box('sill', (X0 + .02, ym, WZ[0] - .02), (.16, ww + .12, .035), tex('sillm', 'marble_01', .8, val=.6, rough=.4), .006)
    cm = cloth('curtain', (.12, .17, .20)); curtain('cur1', WY[0] - .05, .55, WZ[1] + .14, .34, cm, 0); curtain('cur2', WY[1] + .06, .55, WZ[1] + .14, .30, cm, 2); cyl('rod', (X0 + .09, WY[0] - .3, WZ[1] + .15), (X0 + .09, WY[1] + .3, WZ[1] + .15), .011, ir)
    # bed: turned posts, slatted headboard, side rails, mattress with ticking
    ch = []
    for sx in (-1, 1):
        for y, hgt in ((BY[1] - .02, 1.18), (BY[0] + .02, .74)):
            prof = [(0, 0), (.028, 0), (.034, .02), (.026, .06), (.040, .10), (.040, .46), (.034, .50), (.040, .54), (.036, hgt - .16), (.026, hgt - .13), (.040, hgt - .09), (.022, hgt - .06), (.040, hgt - .03), (.034, hgt - .005), (0, hgt)]; lathe('post', prof, (sx * (BX + .01), y, 0), woodz, 32)
        box('rail', (sx * (BX + .005), sum(BY) / 2, .37), (.035, BY[1] - BY[0] - .05, .15), tex('bedwoody', 'wood_table_worn', .9, val=.42, sat=.95, rough=.42, rot=(0, 0, math.pi / 2)), .006)
    box('footr', (0, BY[0] + .02, .37), (2 * BX, .035, .15), wood, .006); box('headr', (0, BY[1] - .02, 1.02), (2 * BX, .035, .14), wood, .012); box('headr2', (0, BY[1] - .02, .56), (2 * BX, .03, .12), wood, .006)
    for i in range(9): x = -BX + 2 * BX * (i + .5) / 9; lathe('spin', [(.010, .60), (.018, .66), (.012, .72), (.020, .79), (.012, .86), (.017, .92), (.010, .97)], (x, BY[1] - .02, 0), woodz, 20)
    box('ply', (0, sum(BY) / 2, .425), (2 * BX - .03, BY[1] - BY[0] - .06, .02), tex('plyd', 'plywood', 1, val=.5), .002)
    R['mat'] = soft('mattress', (0, sum(BY) / 2, .50), (2 * BX - .05, BY[1] - BY[0] - .10, .135), tex('ticking', 'beige_wall_001', 1, tint=(.80, .80, .84), rough=.95), .10)
    pm = cloth('pillow', (.52, .50, .46)); pm.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .1
    for s in (-1, 1): R['pil' + 'L R'[s + 1]] = pillow('pillow', (s * .37, 1.475, MT + .040), (.64, .42, .14), pm, s)
    # ceiling fan
    fan = prop('ceiling_fan', (.10, .30, H - .62), 0, 1.0); R['fan'] = fan
    # wall: clock, calendar, switchboard with bulb, hook with a shirt
    cw = tex('clockwood', 'dark_wood', .5, val=.5, rough=.35); cc = Vector((.02, Y1 - .035, 2.02)); disc('clockface', cc + Vector((0, -.004, 0)), .150, 64, imgmat('clockf', 'clock.png', .35)); torus('clockrim', cc, .158, .018, cw)
    bk = plain('hand', (.01, .01, .01), .4)
    def hand(l, w, ang, m, y): o = box('hand', (0, 0, 0), (w, .003, l), m, .001); o.location = cc + Vector((math.sin(ang) * l * .4, y, math.cos(ang) * l * .4)); o.rotation_euler = (0, ang, 0); return o
    R['hh'] = hand(.088, .011, math.radians(90), bk, -.010); R['mh'] = hand(.130, .008, 0, bk, -.013); cyl('pin', cc + Vector((0, -.018, 0)), cc, .006, plain('brass', (.6, .4, .12), .3, 1)); R['cc'] = cc
    0 and box('cal', (-1.02, Y1 - .006, 1.62), (.30, .004, .43), plain('paperb', (.7, .68, .6), .8), 0)
    sb = Vector((1.16, Y1 - .02, 1.34)); box('sboard', sb, (.24, .035, .15), plain('bakelite', (.30, .26, .20), .45), .006)
    for i in range(4): box('sw', sb + Vector((-.075 + i * .05, -.022, .02)), (.026, .012, .045), plain('switch', (.62, .58, .48), .35), .003)
    cyl('sock', sb + Vector((0, -.018, -.045)), sb + Vector((0, -.022, -.045)), .02, plain('sockm', (.05, .05, .05), .5)); cyl('wire1', sb + Vector((0, 0, .07)), (1.16, Y1 - .012, 1.80), .006, plain('wire', (.35, .32, .26), .6)); cyl('wire2', (1.16, Y1 - .012, 1.84), (1.16, Y1 - .012, H), .006, plain('wire', (.35, .32, .26), .6))
    cyl('holder', (1.16, Y1 - .005, 1.83), (1.16, Y1 - .085, 1.83), .022, plain('holderm', (.04, .03, .028), .4)); bc = Vector((1.16, Y1 - .125, 1.83)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.034, location=bc, segments=32, ring_count=20); bl = bpy.context.object; bl.name = 'bulb'
    bm_ = bpy.data.materials.new('bulbm'); bm_.use_nodes = True; bb = bm_.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (.5, .45, .35, 1); bb.inputs['Roughness'].default_value = .08; bb.inputs['Emission Color'].default_value = (1, .55, .20, 1); bl.data.materials.append(bm_); R['bulb'] = bb; R['bc'] = bc
    for f in bl.data.polygons: f.use_smooth = True
    # side stool with a steel glass and a phone; Maa's bag; slippers; a steel trunk
    st = prop('wooden_stool_01', (1.14, 1.42, 0), 20, 1.0); R['stool'] = st
    steel = plain('steel', (.62, .62, .62), .22, 1.0); zt = top_of(st); lathe('glass', [(0, .001), (.026, .001), (.029, .01), (.036, .115), (.034, .115), (.027, .012), (0, .010)], (1.08, 1.45, zt), steel, 40)
    box('phone', (1.21, 1.38, zt + .005), (.075, .155, .009), plain('phoneb', (.012, .012, .014), .12), .003)
    bag = prop('vintage_suitcase', (1.55, -.35, 0), 84, .62); R['bag'] = bag
    door(); R['chap'] = [pair('ch', .262, (.86, .86, .82), (.035, .10, .26), 'sole_w.png'), pair('gk', .185, (.80, .50, .10), (.62, .035, .03), 'sole_k.png')]
    return R


def disc_rect(name, c, w, h, m):
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
    for l, q in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
    o = link(bpy.data.objects.new(name, me)); o.location = c; me.materials.append(m); return o


def top_of(e):
    bpy.context.view_layer.update(); return max((o.matrix_world @ Vector(c)).z for o in e.children_recursive if o.type == 'MESH' for c in o.bound_box)


def pillow(name, c, s, m, seed=0):
    n = 44; me = bpy.data.meshes.new(name); bm = bmesh.new(); rng = random.Random(seed); ph = [rng.random() * 6 for _ in range(6)]
    grid = {}
    for sgn in (1, -1):
        for j in range(n + 1):
            for i in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1; edge = i in (0, n) or j in (0, n)
                if edge and sgn == -1: grid[(sgn, i, j)] = grid[(1, i, j)]; continue
                f = (max(0, 1 - abs(u) ** 2.6) * max(0, 1 - abs(v) ** 2.6)) ** .5; pin = 1 - .10 * (u * u * v * v); x, y = u * pin * s[0] / 2, v * pin * s[1] / 2
                w = .006 * math.sin(9 * u + 5 * v + ph[0]) + .005 * math.sin(-7 * u + 11 * v + ph[1]) + .004 * math.sin(17 * u * v + ph[2]); z = sgn * (f * s[2] / 2 + w * f * 1.4) if not edge else 0
                grid[(sgn, i, j)] = bm.verts.new((x, y, z))
        for j in range(n):
            for i in range(n): q = [grid[(sgn, i, j)], grid[(sgn, i + 1, j)], grid[(sgn, i + 1, j + 1)], grid[(sgn, i, j + 1)]]; bm.faces.new(q if sgn == 1 else q[::-1])
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me)); o.location = c; me.materials.append(m)
    for f in me.polygons: f.use_smooth = True
    return o


def sole_half(t):
    """Half widths (outer, inner side) of a slipper sole; t 0 = heel, 1 = toe."""
    P = [(0, .000, .000), (.012, .012, .012), (.05, .0225, .0225), (.12, .0305, .0300), (.22, .0325, .0310), (.38, .0335, .0270), (.52, .0385, .0280), (.66, .0450, .0350), (.76, .0465, .0400), (.86, .0420, .0400), (.93, .0325, .0345), (.98, .0180, .0210), (1, .000, .000)]
    for (a, u, v), (b, x, y) in zip(P, P[1:]):
        if t <= b: k = (t - a) / (b - a); k = k * k * (3 - 2 * k) if .05 < t < .93 else k ** .75 if t < .5 else k; return u + (x - u) * k, v + (y - v) * k
    return 0, 0


def slipper(name, L_, side, top, blue, img):
    """A rubber hawai chappal. Toe points to +Y. Sliders: worn (a foot fills the straps), press (the sole gives way)."""
    k = L_ / .262; e = link(bpy.data.objects.new(name, None)); n = 64; ts = [(1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]; ring = []
    for t in ts: ring.append((side * sole_half(t)[0], t))
    for t in ts[-2:0:-1]: ring.append((-side * sole_half(t)[1], t))
    def layer(nm, z0, z1, m, inset=0, uv=False, bev=.0016):
        me = bpy.data.meshes.new(nm); bm = bmesh.new(); V = []
        for zi, z in enumerate((z0, z1)): V.append([bm.verts.new((x * k * (1 - inset), ((t - .5) * (1 - inset * .4)) * L_, z * k + (.010 * k * max(0, (t - .72) / .28) ** 2))) for x, t in ring])
        N_ = len(ring); f0 = bm.faces.new(V[0][::-1]); f1 = bm.faces.new(V[1]); [bm.faces.new((V[0][i], V[0][(i + 1) % N_], V[1][(i + 1) % N_], V[1][i])) for i in range(N_)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        for _ in range(3): bmesh.ops.subdivide_edges(bm, edges=[q for q in bm.edges if q.calc_length() > .014 * k], cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        ul = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops: l[ul].uv = (l.vert.co.x * side / k / .105 + .47, l.vert.co.y / L_ + .5)
        bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(nm, me)); me.materials.append(m); o.parent = e; b = o.modifiers.new('b', 'BEVEL'); b.width = bev * k; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = .9; me.shade_smooth(); o.modifiers.new('n', 'WEIGHTED_NORMAL')
        o.shape_key_add(name='Basis'); s = o.shape_key_add(name='press')
        for v, q in zip(me.vertices, s.data):
            t = v.co.y / L_ + .5; w = max(math.exp(-((t - .15) / .13) ** 2), math.exp(-((t - .70) / .13) ** 2)) * math.exp(-(v.co.x / (.040 * k)) ** 2); q.co = v.co + Vector((v.co.x * .035, 0, -(v.co.z - z0 * k * 0) * .30 * (.35 + .65 * w) if v.co.z > .004 * k else 0))
        return o
    rb = lambda nm, c, r: (lambda m: m)(plain(nm, c, r)); bl = rb(name[:2] + '_blue', blue, .62); wh = rb(name[:2] + '_mid', top, .7); layer(name + '_bot', 0, .0085, bl); layer(name + '_mid', .0085, .0170, wh, .004); tm = imgmat(name + '_bed', img, .72); layer(name + '_top', .0168, .0188, tm, .014, True, .0008)
    post = Vector((-side * .006, .076 * 1.0, .0175)); out = []
    for sg in (1, -1):
        w = sole_half(.44)[0 if sg == 1 else 1]; end = Vector((side * sg * (w - .004), -.016, .0155)); M_, K_ = 30, 12
        def path(u, worn):
            c1 = post + Vector((side * sg * .004, -.012, .034 + .010 * worn)); c2 = Vector((end.x * (1.02 + .10 * worn), .030, .040 + .014 * worn)); a = 1 - u; return post * a ** 3 + c1 * 3 * a * a * u + c2 * 3 * a * u * u + end * u ** 3
        def verts(worn):
            vs = []
            for i in range(M_ + 1):
                u = i / M_; c = path(u, worn); tn = (path(min(1, u + .01), worn) - path(max(0, u - .01), worn)).normalized(); nr = Vector((0, 0, 1)) + Vector((c.x * 12, 0, 0)); nr = (nr - tn * nr.dot(tn)).normalized(); bi = tn.cross(nr); wd = .0032 + .0052 * min(1, u * 4) * (1 - .25 * u); th = .0026
                for j in range(K_): a = 2 * math.pi * j / K_; ca, sa = math.cos(a), math.sin(a); vs.append((c + bi * wd * abs(ca) ** .7 * (1 if ca > 0 else -1) + nr * th * abs(sa) ** .8 * (1 if sa > 0 else -1)) * k)
            return vs
        v0, v1 = verts(0), verts(1); fs = [(i * K_ + j, i * K_ + (j + 1) % K_, (i + 1) * K_ + (j + 1) % K_, (i + 1) * K_ + j) for i in range(M_) for j in range(K_)] + [tuple(range(K_))[::-1], tuple(M_ * K_ + j for j in range(K_))]; me = bpy.data.meshes.new(name + '_st'); me.from_pydata(v0, [], fs); o = link(bpy.data.objects.new(name + '_strap', me)); me.materials.append(rb(name[:2] + '_strap', blue, .38)); o.parent = e; me.shade_smooth(); o.shape_key_add(name='Basis'); s = o.shape_key_add(name='worn'); [setattr(q, 'co', c) for q, c in zip(s.data, v1)]
    cyl(name + '_post', post * k + Vector((0, 0, -.004 * k)), post * k + Vector((0, -.002 * k, .012 * k)), .0032 * k, bpy.data.materials[name[:2] + '_strap'], 14).parent = e; return e


def pair(name, L_, top, blue, img): return [slipper(name + 'L', L_, -1, top, blue, img), slipper(name + 'R', L_, 1, top, blue, img)]


DX = (.98, 1.76)                                      # the door, in the front wall
def door():
    """An old plank door with an iron kundi; a thin gap at the floor lets the passage light in."""
    w = bpy.data.objects['frontw']; bpy.data.objects.remove(w); wm = bpy.data.materials['oldwall']; T = .12; cy = Y0 - T / 2; hd_ = 2.02
    box('fw1', ((X0 - .15 + DX[0]) / 2, cy, H / 2), (DX[0] - X0 + .15, T, H), wm, 0); box('fw2', ((DX[1] + X1 + .15) / 2, cy, H / 2), (X1 + .15 - DX[1], T, H), wm, 0); box('fw3', (sum(DX) / 2, cy, (H + hd_) / 2), (DX[1] - DX[0], T, H - hd_), wm, 0)
    fr = tex('doorframe', 'wood_table_worn', .8, val=.30, sat=.9, rough=.5, rot=(0, math.pi / 2, 0)); pl = tex('doorplank', 'old_planks_02', 1.1, val=.42, sat=.7, rough=.6, rot=(0, math.pi / 2, 0)); ir = bpy.data.materials['iron']
    for x in DX: box('df', (x, Y0 + .005, hd_ / 2), (.07, .15, hd_), fr, .006)
    box('df', (sum(DX) / 2, Y0 + .005, hd_), (DX[1] - DX[0] + .07, .15, .07), fr, .006); g = []; w_ = (DX[1] - DX[0] - .075) / 5; x0 = DX[0] + .0375
    for i in range(5): g.append(box('plank', (x0 + w_ * (i + .5), Y0 - .035, .022 + (hd_ - .06) / 2), (w_ - .004, .030, hd_ - .06), pl, .004))
    for z in (.32, 1.02, 1.72): g.append(box('batten', (sum(DX) / 2, Y0 - .010, z), (DX[1] - DX[0] - .10, .022, .10), pl, .005))
    zk = 1.22; xk = DX[0] + .05
    for dx in (.05, .14): g.append(box('kplate', (xk + dx, Y0 - .012, zk), (.030, .012, .046), ir, .002)); torus('kring', (xk + dx, Y0 + .002, zk), .013, .0032, ir)
    b = cyl('kundi', (xk - .075, Y0 + .002, zk), (xk + .19, Y0 + .002, zk), .0065, ir); h = cyl('kundih', (xk + .165, Y0 + .002, zk), (xk + .165, Y0 + .030, zk - .034), .0052, ir); h.parent = b; bpy.context.view_layer.update(); h.matrix_parent_inverse = b.matrix_world.inverted(); torus('kring2', (DX[0] - .012, Y0 + .002, zk), .013, .0032, ir)
    box('passage', (sum(DX) / 2, Y0 - 1.0, -.055), (2.4, 1.9, .1), bpy.data.materials['floor'], 0)


# ------------------------------------------------------------------ people in bed
def clear_pose(p):
    p.rig.animation_data_clear()
    for pb in p.rig.pose.bones:
        for c in list(pb.constraints): pb.constraints.remove(c)
        pb.rotation_mode = 'QUATERNION'; pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def rot(p, bone, axis, deg, frame=None):
    """Turn a bone about an axis given in the body's rest directions (X = their left, -Y = front, Z = up), on top of its pose."""
    pb = p.rig.pose.bones[B + bone]; M = pb.matrix.copy(); h = M.translation.copy(); q = Matrix.Rotation(math.radians(deg), 4, Vector(axis)); pb.matrix = Matrix.Translation(h) @ q @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()
    if frame is not None: pb.keyframe_insert('rotation_quaternion', frame=frame)


def aim(p, bone, d):
    """Point a bone along a direction given in rest directions."""
    pb = p.rig.pose.bones[B + bone]; cur = (pb.tail - pb.head).normalized(); q = cur.rotation_difference(Vector(d).normalized()); M = pb.matrix.copy(); h = M.translation.copy(); pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()


def curl(p, side, amt=30, spread=0):
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for k in (1, 2, 3): pb = p.rig.pose.bones[B + f'{side}Hand{f}{k}']; pb.rotation_quaternion = Euler((math.radians(amt), 0, 0)).to_quaternion() @ pb.rotation_quaternion
    bpy.context.view_layer.update()


def lay(p, at, roll=0, head_to='+Y', z=.62):
    """Lie down. roll 0 = on the back; +90 = on the side facing +X; 180 = face down. at = (x, y) of the hips."""
    M = Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Rotation(math.radians(-90), 4, 'X')
    if head_to == '-Y': M = Matrix.Rotation(math.pi, 4, 'Z') @ M
    p.rig.rotation_mode = 'QUATERNION'; p.rig.rotation_quaternion = M.to_quaternion(); p.rig.location = (0, 0, 0); bpy.context.view_layer.update()
    h = p.rig.matrix_world @ p.rig.pose.bones[B + 'Hips'].head; p.rig.location = Vector((at[0], at[1], z)) - h; bpy.context.view_layer.update()


def evalmesh(objs, name='col'):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in objs:
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return link(bpy.data.objects.new(name, me))


def blanket(cols, rect, z, name='chadar', frames=70, res=.018, hem=None):
    """Drop a cotton chadar over the sleepers once, then keep the settled shape."""
    x0, x1, y0, y1 = rect; nx, ny = int((x1 - x0) / res), int((y1 - y0) / res); vs = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z + .004 * math.sin(i * .7) * math.sin(j * .5)) for j in range(ny + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); u = me.uv_layers.new()
    for l in me.loops: v = vs[l.vertex_index]; u.data[l.index].uv = ((v[0] - x0) / 1.9, (v[1] - y0) / 1.9)
    o = link(bpy.data.objects.new(name, me))
    for c in cols: m = c.modifiers.new('col', 'COLLISION'); c.collision.thickness_outer = .006; c.collision.cloth_friction = 12
    c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 7; s.mass = .35; s.tension_stiffness = 18; s.compression_stiffness = 18; s.shear_stiffness = 8; s.bending_stiffness = .6; s.air_damping = 2; c.collision_settings.collision_quality = 3; c.collision_settings.distance_min = .006; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .004
    sc = bpy.context.scene; c.point_cache.frame_start = 1; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = new; sc.frame_set(1)
    for f in new.polygons: f.use_smooth = True
    so = o.modifiers.new('th', 'SOLIDIFY'); so.thickness = .005; so.offset = 1; sb = o.modifiers.new('sub', 'SUBSURF'); sb.levels = 0; sb.render_levels = 1
    new.materials.clear(); m = imgmat('chadarm', 'chadar.png', .9, bump=.35); m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .15; new.materials.append(m); return o
