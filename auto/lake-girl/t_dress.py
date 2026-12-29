import bpy, sys, os, math, time
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,'/home/user/lk'); from girl import *; import hair as HR, dress as DR
t0=time.time(); r=build_rig(); b=body(r); E=eyes(r); dk=plain('lashm',(.006,.004,.004),.35); br=plain('browm',(.018,.009,.006),.6); lashes(r,dk); brows(r,br)
print('face',time.time()-t0); DR.blouse(r); DR.skirt(r); DR.drape(r); print('dress',time.time()-t0)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x=440; sc.render.resolution_y=800; sc.view_settings.view_transform='AgX'; sc.render.use_persistent_data=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.30,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.
def area(loc,to,size,e,col): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((1.6,-2.4,2.6),(0,0,.9),1.,110,(1,.85,.7)); area((-2,2,2.4),(0,0,.9),1,90,(.7,.75,1))
cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('c'))); sc.camera=cam; cam.data.lens=62
from PIL import Image; I=[]
for n,loc in(('a',(0,-4,1.1)),('b',(2.6,-3,1.1)),('c',(-2.6,-3,1.1)),('d',(1.5,3.7,1.2))):
    cam.location=loc; cam.rotation_euler=(Vector((0,0,.86))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/user/out/d_{n}.png'; bpy.ops.render.render(write_still=True); I.append(Image.open(sc.render.filepath))
s=Image.new('RGB',(1760,800)); [s.paste(q,(440*i,0)) for i,q in enumerate(I)]; s.save('/home/user/out/dress.png')
