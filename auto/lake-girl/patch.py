"""redraws only the part of a frame round the plait (old and new place) and blends it into the finished picture"""
import sys,os,time,numpy as np; sys.path.insert(0,'/home/user/lk'); import scene as SC, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
from PIL import Image
from scipy.ndimage import gaussian_filter
sh=sys.argv[1]; SC.build(sh,True,720,24); print('built',flush=True); sc=bpy.context.scene; f0,f1,kind,sub=SC.CUT[sh]; O=np.load('/home/user/out/old_plait.npz')['X']; N=np.load(SC.CA+kind+'_plait.npz')['X']; os.makedirs('/home/user/final2',exist_ok=True)
for f in ([int(x) for x in sys.argv[2:]] or range(f0,f1+1)):
    p=f'/home/user/final2/{f:04d}.png'
    if os.path.exists(p): continue
    t=time.time(); sc.frame_set(f); P=np.array([w2c(sc,sc.camera,Vector(v))[:2] for v in np.concatenate([O[f-1-sub],N[f-1-sub],N[f-1-sub][-1:]+[[0,0,-.05]]])])*[720,1280]; m=62 if sh=='A' else 105
    x0,y0=np.floor(P.min(0)-m); x1,y1=np.ceil(P.max(0)+m); x0,y0=max(0,x0),max(0,y0); x1,y1=min(720,x1),min(1280,y1); r=sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/720,x1/720,y0/1280,y1/1280
    r.filepath='/home/user/out/patch.png'; bpy.ops.render.render(write_still=True); new=np.array(Image.open(r.filepath).convert('RGB')).astype(float); old=np.array(Image.open(f'/home/user/final/{f:04d}.png').convert('RGB')).astype(float)
    yy,xx=np.mgrid[0:1280,0:720]; yb=1279-yy; e=999.; d=np.minimum.reduce([xx-x0 if x0>0 else e+0*xx, x1-1-xx if x1<720 else e+0*xx, yb-y0 if y0>0 else e+0*xx, y1-1-yb if y1<1280 else e+0*xx]); a=np.clip((d-3)/22,0,1); a=(a*a*(3-2*a))[...,None]
    Image.fromarray(np.clip(old*(1-a)+new*a+.5,0,255).astype(np.uint8)).save(p); print('patched',f,int(x1-x0),int(y1-y0),round(time.time()-t,1),flush=True)
