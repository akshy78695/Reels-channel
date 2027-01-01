# puts the patch with the clearer N into the finished pictures (originals kept in film N0)
from PIL import Image,ImageFilter; import numpy as np,glob,os,shutil,sys
os.makedirs('/home/user/filmN0',exist_ok=True)
for p in sorted(glob.glob('/home/user/filmN/*.png')):
    b=os.path.basename(p); q=f'/home/user/filmhd/{b}'; o=f'/home/user/filmN0/{b}'
    if not os.path.exists(o): shutil.copy2(q,o)
    A=Image.open(o).convert('RGB'); B=Image.open(p).convert('RGB'); x0,y0=round(.54*1080),1920-round(.4635*1920); a=np.asarray(A).astype(float); c=np.asarray(B).astype(float); h,w=c.shape[:2]
    best=min(((np.abs(a[y0+dy:y0+dy+h,x0+dx:x0+dx+w][20:60,20:60]-c[20:60,20:60]).mean(),dx,dy) for dx in(-1,0,1) for dy in(-1,0,1))); _,dx,dy=best
    m=np.ones((h,w)); r=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None],np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]); m=np.clip((r-6)/26,0,1)[...,None]; s=a[y0+dy:y0+dy+h,x0+dx:x0+dx+w]; s[:]=s*(1-m)+c*m; Image.fromarray(np.clip(a+.5,0,255).astype('uint8')).save(q if len(sys.argv)<2 else sys.argv[1]+b)
    if len(sys.argv)>1: print(b,best)
