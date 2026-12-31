import sys,os,time; sys.path.insert(0,'/home/user/ts'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from chomp import *; import bear as BR,light
t=time.time(); c=Chomp(.6); print('built',time.time()-t)
O='/home/user/out/'; BR.tag_img(O+'tag_chomp.png',['DOG','ATE','LEG'],'$2'); BR.tag_img(O+'tag_back.png',[],None)
tg=BR.Tag('tc',O+'tag_chomp.png',O+'tag_back.png',.66,.92)
op=float(os.environ.get('OP','0')); c.pose({'root':T4(rot('z',float(os.environ.get('RZ','35')))),'open':op},dict(gaze=[(0,0)]*2,lids=[(14,-34,4),(14,-34,-4)],brows=[(0,4)]*2))
tg.pose(c.M['root']@T4(rot('x',-6),(0,-1.02,1.42)),[c.world('n1',(.2,-.95,1.5)),c.world('n1',(-.2,-.95,1.5))])
light.studio(); light.cam((0,-10.5,2.6),(0,-.4,1.5),82 if not os.environ.get('CU') else 200); 
if os.environ.get('CU'): bpy.context.scene.camera.rotation_euler=((Vector(c.world('head',(0,-1.7,2.65)))-Vector((0,-10.5,2.6))).to_track_quat('-Z','Y').to_euler())
light.render(sys.argv[1],int(sys.argv[2]),int(sys.argv[2]),int(sys.argv[3])); print('total',time.time()-t)
