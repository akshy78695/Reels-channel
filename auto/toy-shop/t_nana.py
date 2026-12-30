import sys,os,time; sys.path.insert(0,'/home/user/ts'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from nana import *; import nana,light
t=time.time(); b=Nana(float(os.environ.get('FD','.6'))); print('built',time.time()-t)
op=float(os.environ.get('OP','0')); prm=dict(open=op,smile=.4,gaze=[(0,0),(0,0)],lids=[(26,-30,8),(26,-30,-8)],brows=[(.03,12),(.03,12)])
P={}
for n,q in(('L',1),('R',-1)): A,F_,_=ik(SH(q),EL(q),WR(q),(q*.75,-1.25,1.05),(q*2.2,-.2,.9)); P['arm'+n]=A; P['fore'+n]=F_
b.pose(P,prm,hang); light.studio(); light.cam((float(os.environ.get('CX','1.')),-13,3.2),(0,0,2.2),70); light.render(sys.argv[1],int(sys.argv[2]),int(sys.argv[2])*5//4,int(sys.argv[3])); print('total',time.time()-t)
