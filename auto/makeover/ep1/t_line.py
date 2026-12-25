import sys; sys.path.insert(0,'.')
from fam import *; import toon
toon.reset(24)
xs={}
for i,w in enumerate(sys.argv[2].split(',')):
    p=make(w, **({'eye_closure':1.0} if 'c' in sys.argv[3] else {})); p.place((i*0.75,0),0); soften_shoulders(p); xs[w]=p
s=bpy.context.scene; s.render.resolution_x=960; s.render.resolution_y=1000; s.render.resolution_percentage=80; s.render.use_motion_blur=False
w=s.world; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
toon.light('AREA',(-1.5,-3,3),120,size=2,rot=(.8,0,-.4))
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
n=len(xs); cx=(n-1)*.375
co.location=(cx,-4.3,1.2); co.rotation_euler=(Vector((cx,0,.9))-co.location).to_track_quat('-Z','Y').to_euler(); c.lens=50 if 'z' not in sys.argv[3] else 90
s.frame_set(5); s.render.filepath=sys.argv[1]; bpy.ops.render.render(write_still=True)
