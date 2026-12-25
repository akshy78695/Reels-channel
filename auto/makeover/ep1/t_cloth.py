import sys; sys.path.insert(0,'.')
from fam import *; import toon
toon.reset(12)
out=sys.argv[1]; look=sys.argv[2]
for i,cs in enumerate(sys.argv[3].split(',')):
    p=person(f'p{i}',look=look,clothes=cs.split('+'),hair=None); p.place((i*0.62,0),0)
s=bpy.context.scene; s.render.resolution_x=1300; s.render.resolution_y=800; s.render.resolution_percentage=80; s.render.use_motion_blur=False
w=s.world; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
cx=(i)*.31; co.location=(cx,-6,1.0); co.rotation_euler=(1.5708,0,0); c.lens=60
s.frame_set(5); s.render.filepath=out; bpy.ops.render.render(write_still=True)
