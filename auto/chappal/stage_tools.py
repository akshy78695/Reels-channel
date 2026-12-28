"""Pose helpers shared by the set builder and the shots."""
import math, bpy, numpy as np
from mathutils import Vector, Matrix, Quaternion
B = 'mixamorig:'


def rot(p, bone, axis, deg):
    pb = p.rig.pose.bones[B + bone]; M = pb.matrix.copy(); h = M.translation.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()


def aim(p, bone, d):
    pb = p.rig.pose.bones[B + bone]; cur = (pb.tail - pb.head).normalized(); q = cur.rotation_difference(Vector(d).normalized()); M = pb.matrix.copy(); h = M.translation.copy(); pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M; bpy.context.view_layer.update()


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



def point_finger(p, side, tip, fg, palm, pole):
    """Index finger straight, other fingers folded, fingertip at a world point."""
    pb = p.rig.pose.bones; hand = pb[B + side + 'Hand']; rest_len = (p.rig.data.bones[B + side + 'HandIndex3'].tail_local - p.rig.data.bones[B + side + 'Hand'].head_local).length
    wrist = Vector(tip) - Vector(fg) * rest_len
    for it in range(4):
        for b in pb:
            if b.name.startswith(B + side) and any(k in b.name for k in ('Arm', 'Hand')): b.matrix_basis = p.base[b.name]
        bpy.context.view_layer.update(); reach(p, side, wrist, pole, palm=palm, fingers=fg); axis = (p.rig.matrix_world.inverted().to_3x3() @ Vector(palm)).cross(p.rig.matrix_world.inverted().to_3x3() @ Vector(fg)).normalized()
        for f, amt in (('Middle', 48), ('Ring', 62), ('Pinky', 66)):
            for k in (1, 2, 3): rot(p, f'{side}Hand{f}{k}', axis, -amt)
        for k, amt in ((1, 3), (2, -5), (3, -9)): aim(p, f'{side}HandIndex{k}', Matrix.Rotation(math.radians(amt), 3, axis) @ (p.rig.matrix_world.inverted().to_3x3() @ Vector(fg)))
        now = p.rig.matrix_world @ pb[B + side + 'HandIndex3'].tail; wrist += Vector(tip) - now
