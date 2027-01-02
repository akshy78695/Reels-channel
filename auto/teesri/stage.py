"""Builds the lantern-lit room with Naina and Maa once and saves one packed file the shots open."""
import os, sys, time
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import night
from night import *
from cast import *
t0 = time.time(); log = lambda *a: print('STAGE', round(time.time() - t0), *a, flush=True)
R = build(); folds(bpy.data.materials['pillow'], 6, .022); log('room')
for o in list(bpy.data.objects):
    if o.name.startswith(('phone', 'chL', 'chR', 'gkL', 'gkR')): bpy.data.objects.remove(o)
L = lantern(); L.location = (1.70, -1.05, 0); log('lantern')
for n, f in (('naina', make_naina), ('maa', make_maa)):
    p = f(); clear_pose(p); log(n)
    for o in list(p.rig.children_recursive):
        if o.type == 'MESH' and 'shoes' in o.name: bpy.data.objects.remove(o)
mt = R['mat']; sd = mt.modifiers.new('fine', 'SUBSURF'); sd.levels = sd.render_levels = 2; sd.subdivision_type = 'SIMPLE'; me = bpy.data.meshes.new_from_object(mt.evaluated_get(bpy.context.evaluated_depsgraph_get())); mt.modifiers.clear(); mt.data = me
c = evalmesh([mt] + [o for o in bpy.data.objects if o.name.startswith(('rail', 'footr', 'post'))], 'colbed'); blanket([c], (-1.02, 1.02, -.50, 1.05), .78, frames=35); bpy.data.objects.remove(c); log('blanket')
bag = R['bag']; bag.location = (1.62, .30, 0); bag.scale = (.55,) * 3
out = os.environ.get('OUT', '/home/user/teesri.blend'); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); log('saved', os.path.getsize(out) // 1000000, 'MB')
