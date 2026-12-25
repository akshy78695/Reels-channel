import sys; sys.path.insert(0,'.')
from shots import *
s=toon.reset(6); s.render.resolution_x,s.render.resolution_y=360,420; s.render.resolution_percentage=100; s.render.use_motion_blur=False
world((1,.95,.9),.8); area((-1.5,-3,3),(0,0,1),90,2,(1,1,1))
who=sys.argv[1]; p=make(who); p.place((0,0),0); static(p); 
co=cam([(1,(1.6,-3.4,1.3),(0,0,.85))],50)
i=0
for spec in sys.argv[2:]:
    rest(p); bend(p, **eval('dict(%s)'%spec)); s.frame_set(1); s.render.filepath=f'/home/user/o/tp_{who}_{i}.png'; bpy.ops.render.render(write_still=True); i+=1
