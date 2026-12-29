import bpy, sys, time
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,'/home/user/lk'); from girl import *; import walk as K
r=build_rig(); m=plain('clay',(.55,.42,.36),.6); o=mesh('b',CO,FACES,[m]); rigged(o,r,[S.body['w'][i] for i in BI])
g=K.Gait(); n=53; K.apply(r,[(i,K.pose(g,i/24)) for i in range(n)])
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=True; sc.render.use_persistent_data=True; sc.render.resolution_x=270; sc.render.resolution_y=480; sc.cycles.max_bounces=2
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.8,1)
l=bpy.data.lights.new('s','SUN'); l.energy=2.5; l.angle=.2; so=link(bpy.data.objects.new('s',l)); so.rotation_euler=(.7,.3,.4)
ck=NT('fl'); t=ck.n('ShaderNodeTexChecker'); t.inputs['Scale'].default_value=2; tc=ck.n('ShaderNodeTexCoord'); ck.l(tc.outputs['Object'],t.inputs['Vector']); t.inputs[1].default_value=(.3,.3,.3,1); t.inputs[2].default_value=(.4,.4,.4,1); ck.l(t.outputs[0],ck.b.inputs['Base Color']); mesh('floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],[ck.m])
cam=link(bpy.data.objects.new('c',bpy.data.cameras.new('c'))); sc.camera=cam; cam.data.lens=60
view=sys.argv[1]; step=int(sys.argv[2]) if len(sys.argv)>2 else 1
import os; os.makedirs(f'/home/user/out/w_{view}',exist_ok=True)
for i in range(0,n,step):
    y=-2*g.step*(i/24)/g.T+.1; loc={'side':(-4.6,y,.95),'front':(.6,y-4.6,1.1),'q':(-2.9,y-3.6,1.1)}[view]; cam.location=loc; cam.rotation_euler=(Vector((0,y,.80))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.frame_set(i); sc.render.filepath=f'/home/user/out/w_{view}/{i:03d}.png'; bpy.ops.render.render(write_still=True)
