import bpy, sys, time
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0,'/home/user/lk'); t=time.time(); from girl import *; import place as PL
PL.build(); print('built',time.time()-t,len(bpy.data.objects))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=450; sc.render.resolution_y=800; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_persistent_data=True
cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('c'))); sc.camera=cam; cam.data.lens=34
from PIL import Image; I=[]
for n,loc,to in(('a',(-.35,-6.6,1.15),(.25,0,1.15)),('b',(-.6,-4.5,1.4),(1.4,3,1.3)),('c',(0.2,-6.6,1.35),(-1.3,0,1.2))):
    cam.location=loc; cam.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/user/out/p_{n}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print(n,time.time()-t); I.append(Image.open(sc.render.filepath))
s=Image.new('RGB',(1350,800)); [s.paste(q,(450*i,0)) for i,q in enumerate(I)]; s.save('/home/user/out/place.png')
