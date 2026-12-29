import bpy, sys, os
s=open('/home/user/lk/t_face.py').read().split("from PIL import")[0]; s=s[:s.index("F=(0,")]; s=s.replace("HR.scalp_hair(r,hm);","")
exec(s); C=(0,-.15,1.44); F=(0.1,-1.1,1.46); cam.data.lens=150; sc.render.resolution_x=360; sc.render.resolution_y=300
o=bpy.data.objects['teeth']; 
for i,k in enumerate((dict(open=.45,wide=.1),dict(open=1.0),dict(open=.5,pucker=.5),dict(open=.35,wide=.25,smile=.1),dict(),dict(smile=.6))): shot(f'm{i}',F,C,**k)
from PIL import Image; I=[Image.open(f'/home/user/out/m{i}.png') for i in range(6)]; q=Image.new('RGB',(1080,600)); [q.paste(x,(360*(i%3),300*(i//3))) for i,x in enumerate(I)]; q.save('/home/user/out/mouth.png')
