"""Builds the whole set once (room, three people in place, blanket) and saves it as one packed file the shots open."""
import os, sys, math, time
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import night
from night import *
from chars import *
t0 = time.time(); log = lambda *a: print('STAGE', round(time.time() - t0), *a, flush=True)
R = build(); folds(bpy.data.materials['pillow'], 6, .022); log('room')


def low(p, bones=None):
    for m in p.mesh.modifiers:
        if m.type == 'MASK': m.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = p.mesh.evaluated_get(dg); me = e.to_mesh(); co = np.array([(e.matrix_world @ v.co)[:] for v in me.vertices]); e.to_mesh_clear()
    for m in p.mesh.modifiers:
        if m.type == 'MASK': m.show_viewport = True
    return co


def settle(p, z, yr):
    """Drop the body so its lowest skin between y-range yr rests at z."""
    c = low(p); s = c[(c[:, 1] > yr[0]) & (c[:, 1] < yr[1])]; p.rig.location.z += z - np.percentile(s[:, 2], .5); bpy.context.view_layer.update()


def head_at(p): return p.rig.matrix_world @ p.rig.pose.bones[B + 'Head'].head


def reach(p, side, target, pole, palm=None, fingers=None):
    """Two-bone arm to a world point. pole: world point the elbow leans to. palm / fingers: world directions for the hand."""
    mw = p.rig.matrix_world; inv = mw.inverted(); T = inv @ Vector(target); P = inv @ Vector(pole); ua, fa, ha = (p.rig.pose.bones[B + side + n] for n in ('Arm', 'ForeArm', 'Hand'))
    S = ua.head.copy(); a = (ua.tail - ua.head).length; b = (fa.tail - fa.head).length; d = T - S; L = min(d.length, (a + b) * .999); d.normalize(); x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0, a * a - x * x)); n = (P - S) - d * (P - S).dot(d); n.normalize(); E = S + d * x + n * h
    aim(p, side + 'Arm', E - S); aim(p, side + 'ForeArm', (S + d * L) - p.rig.pose.bones[B + side + 'ForeArm'].head)
    if fingers is not None:
        f = (inv.to_3x3() @ Vector(fingers)).normalized(); aim(p, side + 'Hand', f)
        if palm is not None:      # twist the hand about its own length until the palm faces the wanted way
            want = (inv.to_3x3() @ Vector(palm)).normalized(); want = (want - f * want.dot(f)).normalized(); pb = p.rig.pose.bones
            idx, pk = pb[B + side + 'HandIndex1'].head, pb[B + side + 'HandPinky1'].head; ac = (idx - pk); pl = f.cross(ac).normalized() * (1 if side == 'Left' else -1); pl = (pl - f * pl.dot(f)).normalized(); an = math.degrees(math.atan2(pl.cross(want).dot(f), pl.dot(want)))
            rot(p, side + 'ForeArm', p.rig.pose.bones[B + side + 'ForeArm'].vector.normalized(), an * .5); aim(p, side + 'Hand', f)
            idx, pk = pb[B + side + 'HandIndex1'].head, pb[B + side + 'HandPinky1'].head; pl = f.cross(idx - pk).normalized() * (1 if side == 'Left' else -1); pl = (pl - f * pl.dot(f)).normalized(); an = math.degrees(math.atan2(pl.cross(want).dot(f), pl.dot(want))); rot(p, side + 'Hand', f, an)


def lips(p, frame_co=None):
    """World point at the middle of the closed lips, and the face's outward and up directions."""
    c = low(p); idx = sorted({v for f in p.mesh.data.polygons if f.material_index == 2 for v in f.vertices}); M = (p.rig.matrix_world @ p.rig.pose.bones[B + 'Head'].matrix).to_3x3(); return Vector(c[idx].mean(0)), (M @ Vector((0, 0, 1))).normalized(), (M @ Vector((0, 1, 0))).normalized()


def dent(pil, p, gap=.004):
    """Press the pillow down where the head lies on it."""
    c = low(p); P = [tuple(f.vertices) for f in p.mesh.data.polygons if p.hd[list(f.vertices)].min() > .3]; t = BVHTree.FromPolygons([tuple(q) for q in c], P); me = pil.data; mw = pil.matrix_world; inv = mw.inverted(); n = len(me.vertices); d = np.zeros(n); w = np.array([(mw @ v.co)[:] for v in me.vertices]); zb = w[:, 2].min()
    for i in range(n):
        h = t.ray_cast(Vector((w[i, 0], w[i, 1], zb - .3)), Vector((0, 0, 1)))
        if h[0] and h[0].z - gap < w[i, 2]: d[i] = w[i, 2] - (h[0].z - gap)
    from scipy.spatial import cKDTree
    k = cKDTree(w[:, :2]); hard = d.copy(); q = k.query_ball_point(w[:, :2], .05); s = d.copy()
    for _ in range(3): s = np.array([np.mean(s[j]) for j in q]); s = np.maximum(s, hard * .0 + s)
    f = np.maximum(s, hard)
    for i, v in enumerate(me.vertices):
        t_ = (w[i, 2] - zb) / max(1e-6, (w[:, 2].max() - zb)); v.co = inv @ Vector((w[i, 0], w[i, 1], max(zb + .004 * t_, w[i, 2] - f[i] * (1 if hard[i] else min(1, t_ * 1.4)))))


if __name__ == '__main__':
    only = os.environ.get('ONLY', 'rohan,thing,maa').split(',')
    P = {}
    if 'rohan' in only:
        p = P['rohan'] = make_rohan(); log('rohan'); clear_pose(p); lay(p, (-.37, .80), 0)
        rot(p, 'Neck', (1, 0, 0), 14); rot(p, 'Head', (1, 0, 0), 8)       # chin toward the chest: the pillow lifts the head
        for s, x in (('Left', 1), ('Right', -1)): aim(p, s + 'Arm', (x * .28, -.05, -1)); aim(p, s + 'ForeArm', (x * -.02, -.30, -1)); rot(p, s + 'UpLeg', (0, 1, 0), 0)
        settle(p, MT - .006, (.6, 1.2)); log('rohan laid', head_at(p)[:])
    if 'thing' in only:
        p = P['thing'] = make_maa(True, 'thing', .22); log('thing'); clear_pose(p); lay(p, (.36, .80), 90)
        rot(p, 'Spine1', (1, 0, 0), 8); rot(p, 'Neck', (1, 0, 0), 10); rot(p, 'Neck', (0, 1, 0), 4); rot(p, 'Head', (0, 1, 0), 4)
        aim(p, 'LeftArm', (.10, -.75, -.65)); aim(p, 'LeftForeArm', (-.10, -.80, -.45)); aim(p, 'RightArm', (-.10, -.45, -1)); aim(p, 'RightForeArm', (.35, -.75, -.35))
        for s, a in (('Left', 28), ('Right', 40)): rot(p, s + 'UpLeg', (1, 0, 0), -a); rot(p, s + 'Leg', (1, 0, 0), a * 1.5)
        settle(p, MT - .012, (.6, 1.2)); log('thing laid', head_at(p)[:])
    if 'maa' in only:
        p = P['maa'] = make_maa(False, 'maa', .16); log('maa'); clear_pose(p); lay(p, (.12, .78), -90)
        rot(p, 'Neck', (1, 0, 0), 8); rot(p, 'Neck', (0, 1, 0), 10); rot(p, 'Head', (0, 1, 0), 8)
        for s, a in (('Left', 62), ('Right', 55)): rot(p, s + 'UpLeg', (1, 0, 0), -a); rot(p, s + 'Leg', (1, 0, 0), a * 1.7)
        aim(p, 'RightArm', (.25, -.80, -.55)); aim(p, 'RightForeArm', (.10, -.75, .45)); aim(p, 'LeftArm', (.2, -.5, -.8)); aim(p, 'LeftForeArm', (0, -.8, -.2))
        settle(p, .004, (.6, 1.6))
        L_, out, up = lips(p); print('lips', L_[:], out[:], up[:]); side = up.cross(out).normalized()      # side = her left when she faces us
        fg = (-side * 1.0 + up * .06).normalized(); reach(p, 'Left', L_ + out * .036 - up * .030 - fg * .088, L_ + out * .30 - up * .5 + side * .2, palm=-out, fingers=fg); curl(p, 'Left', 7)
        log('maa laid', head_at(p)[:])
    if 'rohan' in only and 'thing' in only:
        bpy.context.view_layer.update()
        dent(bpy.data.objects['pillow'], P['rohan']); dent(bpy.data.objects['pillow.001'], P['thing'])
        body = lambda p: [p.mesh] + [o for o in p.rig.children_recursive if o.type == 'MESH' and any(q in o.name for q in ('casualsuit', 't-shirt', '_skirt', '_pallu'))]
        cols = [evalmesh(body(P['rohan']) + body(P['thing']), 'colbody'), evalmesh([bpy.data.objects['mattress']] + [o for o in bpy.data.objects if o.name.startswith(('rail', 'footr', 'post'))], 'colbed')]
        for c in cols: c.modifiers.new('rm', 'REMESH').voxel_size = .016; bpy.context.view_layer.objects.active = c; bpy.ops.object.modifier_apply({'object': c} if False else {}, modifier='rm') if False else None
        cols = [evalmesh([c], c.name + 'r') for c in cols]; log('colliders', [len(c.data.vertices) for c in cols])
        bl = blanket(cols, (-1.02, 1.02, -.40, 1.31), 1.02, frames=int(os.environ.get('CF', 60))); log('blanket')
        sw = bl.modifiers.new('sw', 'SHRINKWRAP'); sw.target = cols[0]; sw.wrap_method = 'PROJECT' if False else 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'OUTSIDE'; sw.offset = .010; bl.modifiers.move(len(bl.modifiers) - 1, 0); dg = bpy.context.evaluated_depsgraph_get(); keep = [m.show_viewport for m in bl.modifiers]
        for m in bl.modifiers: m.show_viewport = m.name == 'sw'
        bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(bl.evaluated_get(bpy.context.evaluated_depsgraph_get())); bl.modifiers.remove(bl.modifiers['sw']); bl.data = me2
        for m in bl.modifiers: m.show_viewport = True
        for o in list(bpy.data.objects):
            if o.name.startswith('col'): bpy.data.objects.remove(o)
    for n in ('rohan', 'thing'):
        if n not in P: continue
        o = P[n].mesh; g = o.vertex_groups.new(name='hands'); hv = {x.index for x in o.vertex_groups if 'Hand' in x.name or 'Foot' in x.name or 'Toe' in x.name}
        for v in o.data.vertices:
            if sum(q.weight for q in v.groups if q.group in hv) > .5: g.add([v.index], 1, 'REPLACE')
        if n == 'thing':          # skin under the blouse never shows through the cloth
            bn = P[n].rig.data.bones; nz = bn[B + 'Neck'].head_local.z; ax_ = abs(bn[B + 'LeftArm'].head_local.x); tv = {x.index for x in o.vertex_groups if x.name.startswith(B) and any(k in x.name for k in ('LeftArm', 'RightArm', 'Spine', 'Shoulder'))}; co = P[n].co
            for v in o.data.vertices:
                if sum(q.weight for q in v.groups if q.group in tv) > .6 and co[v.index][2] < nz - .035 and abs(co[v.index][0]) < ax_ + .10: g.add([v.index], 1, 'REPLACE')
        m = o.modifiers.new('handmask', 'MASK'); m.vertex_group = 'hands'; m.invert_vertex_group = True
    for o in list(P['thing'].rig.children_recursive) if 'thing' in P else []:
        if 'bangles' in o.name: o.hide_render = True
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ.get('OUT', '/home/user/master.blend')), compress=True); log('saved', os.path.getsize(os.environ.get('OUT', '/home/user/master.blend')) // 1000000, 'MB')
