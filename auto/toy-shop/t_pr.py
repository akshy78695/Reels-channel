import sys,os,time; sys.path.insert(0,'/home/user/ts'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from props import *; from small import Small; import light,bear as BR
w=sys.argv[1]; light.studio(); O='/home/user/out/'
if w=='small':
    for i,k in enumerate(('rabbit','cat','pig','fox')): s=Small(k,.7); s.pose({'root':T4(rot('z',(-12,8,-5,14)[i]),(-2.1+1.4*i,0,-.2))},dict(gaze=[(0,0)]*2,lids=[(48,-44,0)]*2))
    light.cam((0,-10.5,2.4),(0,0,1.2),62); r=(960,480)
elif w=='mirror':
    BR.tag_img(O+'tag_front.png',['NOT','FOR','SALE'],None); reflection(O+'refl.png'); m=Mirror(O+'refl.png'); m.pose(T4(None,(-.8,0,1.4))); m.slide(0,.55); m2=Mirror(); m2.pose(T4(rot('z',30),(.8,0,1.4))); light.cam((0,-6,1.5),(0,0,1.1),70); r=(720,480)
elif w=='box':
    b=FriBox(); b.pose(T4(None,(0,0,-.2))); h=Hand(); h.pose(T4(rot('z',0),(.1,-b.d,b.h-.12))); light.cam((.6,-10.5,3.0),(0,0,1.1),62); r=(720,600)
light.render(O+f'pr_{w}.png',*r,24)
