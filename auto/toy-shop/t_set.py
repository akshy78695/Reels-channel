import sys,os,time; sys.path.insert(0,'/home/user/ts'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from sarge import Sarge; from toy import *; import light,shop
t=time.time(); shop.build(); s=Sarge(); s.pose({'root':T4(rot('z',22),(-2.35,1.2,0))},dict(gaze=[(10,0),(10,0)],lids=[(30,-32,0)]*2)); print('built',time.time()-t)
c=light.cam((.1,-10.5,3.2),(0,0,1.9),58); c.data.dof.use_dof=True; c.data.dof.focus_distance=10.6; c.data.dof.aperture_fstop=.22; light.render(sys.argv[1],int(sys.argv[2]),int(sys.argv[2])*16//9,int(sys.argv[3])); print('total',time.time()-t)
