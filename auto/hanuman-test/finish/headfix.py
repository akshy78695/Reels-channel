import json,numpy as np,os
from PIL import Image,ImageFilter
P=json.load(open('/home/user/st/proj.json')); J='/home/user/st/jn/'; O='/home/user/st/jf/'; os.makedirs(O,exist_ok=True); SRC=42
S=Image.open(J+f'{SRC:04d}.png').convert('RGB'); sx,sy,ss=P[str(SRC)][:3]
a_=np.array(S).astype(float); yy_,xx_=np.mgrid[:S.height,:S.width]; bad=((a_[...,2]>a_[...,0]*.98)|((a_[...,0]>140)&(a_[...,1]<a_[...,0]*.52)&(yy_<sy-.20*ss)))&(yy_<sy-.085*ss)
AL=Image.fromarray(((~bad)*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
for i in range(1,80):
    im=Image.open(J+f'{i:04d}.png').convert('RGB')
    if 12<=i<=40:
        x,y,s=P[str(i)][:3]; k=s/ss; W={39:.7,40:.4}.get(i,1.)
        # inverse map: out(px)->src
        a=1/k; tr=S.transform(im.size,Image.AFFINE,(a,0,sx-a*x,0,a,sy-a*y),Image.BICUBIC)
        al=np.array(AL.transform(im.size,Image.AFFINE,(a,0,sx-a*x,0,a,sy-a*y),Image.BILINEAR))/255.
        yy,xx=np.mgrid[:im.height,:im.width]; cx,cy=x+.0*s,y-.045*s; r=np.sqrt(((xx-cx)/(.150*s))**2+((yy-cy)/(.205*s))**2); m=np.clip((1.0-r)/.22,0,1); m=m*m*(3-2*m)*al
        A=np.array(im).astype(float); T=np.array(tr).astype(float); w=m[...,None]+1e-6; ga=(A*w).sum((0,1))/w.sum(); gt=(T*w).sum((0,1))/w.sum(); T=T*np.clip(ga/gt,.6,1.25)
        A=A*(1-m[...,None]*W)+T*m[...,None]*W; im=Image.fromarray(A.clip(0,255).astype('uint8'))
    im.save(O+f'{i:04d}.png')
s=Image.new('RGB',(1980,1050))
for q,i in enumerate((14,17,20,22,24,26,28,30,32,33,34,35,36,37,38,39,40,41)):
    im=Image.open(O+f'{i:04d}.png'); x,y=P[str(i)][:2]; y=min(y,560); s.paste(im.crop((int(x-90),int(y-90),int(x+90),int(y+90))).resize((330,330),Image.LANCZOS),(330*(q%6),350*(q//6)))
s.save('/home/user/st/v/q.png')
