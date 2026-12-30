import numpy as np
from PIL import Image,ImageFilter
J='/home/user/st/jf/'; r=[]
for i in range(1,16):
    im=Image.open(J+f'{i:04d}.png').convert('RGB'); a=np.array(im).astype(float); b=a[:75,:80]; m=np.zeros(b.shape[:2],bool); m[16:49,12:45]=b[16:49,12:45].min(2)>165
    if m.sum()>4:
        M=np.array(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(11)))>0; q=b.copy(); q[M]=b[8:14,8:40].mean((0,1))
        for _ in range(2500): n=np.pad(q,((1,1),(1,1),(0,0)),'edge'); n=(n[:-2,1:-1]+n[2:,1:-1]+n[1:-1,:-2]+n[1:-1,2:])/4; q[M]=n[M]
        a[:75,:80]=q; r.append(i)
    Image.fromarray(a.clip(0,255).astype('uint8')).save(J+f'{i:04d}.png')
print(r); s=Image.new('RGB',(1920,210))
for k,i in enumerate((1,3,5,8,10,12,14,15)): s.paste(Image.open(J+f'{i:04d}.png').crop((0,0,80,75)).resize((224,210)),(240*k,0))
s.save('/home/user/st/v/m.png')
