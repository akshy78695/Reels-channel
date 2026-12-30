import numpy as np,sys,os
from PIL import Image,ImageFilter
O='/home/user/st/c14'; os.makedirs(O,exist_ok=True)
for i in range(13,53):
    im=Image.open(f'/home/user/st/k14/{i:04d}.png').convert('RGB'); a=np.array(im).astype(float)
    if i>=45:
        y1=262; r=a[:y1,120:190]; m=(r[...,1]>np.maximum(r[...,0]*1.02+14,r[...,2]*.96))
        yy,xx=np.mgrid[:y1,120:190]; m&=~((yy>245)); M=np.array(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(15)))>0
        if m.sum()>3:
            b=r.copy(); med=np.median(r[~M],0); b[M]=med
            for _ in range(3000): n=(np.roll(b,1,0)+np.roll(b,-1,0)+np.roll(b,1,1)+np.roll(b,-1,1))/4; b[M]=n[M]
            b[M]+=np.random.default_rng(i).normal(0,.8,(M.sum(),1)); a[:y1,120:190]=b
    Image.fromarray(a.clip(0,255).astype('uint8')).save(f'{O}/{i:04d}.png')
