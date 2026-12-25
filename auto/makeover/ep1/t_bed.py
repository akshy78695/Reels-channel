import sys; sys.path.insert(0,'.')
from shots import *
s=toon.reset(6); s.render.resolution_x,s.render.resolution_y=520,700; s.render.resolution_percentage=100; s.render.use_motion_blur=False
world((1,.95,.9),.8); area((-1.5,-3,3),(0,0,1),90,2,(1,1,1))
bed,bz=old_bed()
p=make('dadi',eye_closure=1); p.place((0,0)); static(p); rest(p); belly(p); lie(p,(-1.18,.46),0,0,bz-.01)
q=make('gudiya',eye_closure=1); q.place((0,0)); static(q); rest(q); arms_down(q); bend(q,LeftUpLeg=(24,0,10),LeftLeg=(-36,0,0)); lie(q,(-.60,.72),4,25,bz-.01)
for x in (p,q): print(x.name,'head',x.rig.matrix_world@x.rig.pose.bones[B+'Head'].head,'hip',x.rig.matrix_world@x.rig.pose.bones[B+'Hips'].head)
c=cam([(1,(-.4,-1.6,2.6),(-.9,.6,.8)),],24); s.frame_set(1); s.render.filepath='/home/user/o/tb0.png'; bpy.ops.render.render(write_still=True)
c=cam([(1,(-.9,.6,3.4),(-.9,.62,.8)),],24); s.render.filepath='/home/user/o/tb1.png'; bpy.ops.render.render(write_still=True)
