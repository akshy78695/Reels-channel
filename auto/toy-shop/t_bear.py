import sys,os,time; sys.path.insert(0,'/home/user/ts'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from bear import *; import light
t=time.time(); b=Bear(float(os.environ.get('FD','.6'))); print('built',time.time()-t)
tag_img('/home/user/out/tag_back.png',[],None); tag_img('/home/user/out/tag_front.png',['NOT','FOR','SALE'],None)
tg=Tag('tag','/home/user/out/tag_back.png','/home/user/out/tag_front.png')
op=float(os.environ.get('OP','0')); prm=dict(open=op,smile=.2,gaze=[(0,0),(0,0)],lids=[(34,-34,6),(34,-34,-6)],brows=[(.03,10),(.03,10)])
P={'head':(np.eye(3)*1.10,None)}
for n,q in(('L',1),('R',-1)): A,F_,_=ik(SH(q),EL(q),WR(q),(q*.36,-.92,.86),(q*1.6,-.2,.4)); P['arm'+n]=A; P['fore'+n]=F_
b.pose(P,prm); M=T4(rot('x',-14),(0,-.92,1.22)); tg.pose(M,[b.world('chest',(.2,-.33,1.36)),b.world('chest',(-.2,-.33,1.36))])
light.studio(); cam=light.cam((float(os.environ.get('CX','.5')),-7.2,1.9),(0,0,1.35),70); light.render(sys.argv[1],int(sys.argv[2]),int(sys.argv[2])*5//4,int(sys.argv[3])); print('total',time.time()-t)
