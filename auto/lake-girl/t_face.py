import bpy, sys, os, math, time
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,'/home/user/lk'); from girl import *; import hair as HR
r=build_rig(); b=body(r); E=eyes(r); dk=plain('lashm',(.006,.004,.004),.35); br=plain('browm',(.018,.009,.006),.6); lashes(r,dk); brows(r,br); teeth(r); hm=HR.hair_mat('hairm',(.020,.0095,.0065)); HR.scalp_hair(r,hm); HR.scalp_cap(r,plain('capm',(.012,.006,.004),.7))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=440; sc.render.resolution_y=540; sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.30,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
def area(loc,to,size,e,col): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((.9,-1.2,2.0),(0,0,1.45),.7,22,(1,.85,.7)); area((-1,.8,1.9),(0,0,1.45),.5,18,(.7,.75,1))
cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('c'))); sc.camera=cam; cam.data.lens=84
def shot(name,loc,to,**kw):
    face(allkeys(),**{k:0 for k in KEYS}); face(allkeys(),**kw); cam.location=loc; cam.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/user/out/{name}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print(name,round(time.time()-t,1))
F=(0,-1.3,1.52); Q=(.80,-1.05,1.52); C=(0,-.05,1.50)
shot('f1',(0,-1.2,1.75),C); shot('f2',Q,C,smile=.6); shot('f3',F,C,open=.5,smile=.4,browUpL=.7,browUpR=.7); shot('f4',F,C,blinkL=1,blinkR=1)
from PIL import Image; I=[Image.open(f'/home/user/out/f{i}.png') for i in (1,2,3,4)]; s=Image.new('RGB',(440*4,540)); [s.paste(q,(440*i,0)) for i,q in enumerate(I)]; s.save('/home/user/out/face.png')
