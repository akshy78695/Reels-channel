"""Finish the stills: a soft glow round bright things, a slight vignette, and the look's number in the corner."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob
D='/home/user/out/L/'; O='/mnt/project-files/reels/hanuman-test/'; F=ImageFont.truetype(sorted(glob.glob('/home/user/font/*.ttf'))[0],64)
def fin(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)/255; b=np.clip(a-.72,0,1)*1.6; g=sum(np.asarray(Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)/255*w for r,w in((8,.35),(28,.30),(70,.22))); a=1-(1-a)*(1-np.clip(g,0,1)*.55)
    h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; v=1-.20*np.clip(np.hypot((x/w-.5)*1.1,(y/h-.5))*1.35,0,1)**3; return Image.fromarray((np.clip(a*v[:,:,None],0,1)*255).astype(np.uint8))
def tag(im,k):
    d=ImageDraw.Draw(im); d.ellipse((36,36,136,136),fill=(20,16,30),outline=(236,190,90),width=4); d.text((86,86),str(k),font=F,fill=(255,238,205),anchor='mm'); return im
C,W=[],[]
for k in (1,2,3):
    c=tag(fin(D+f'C{k}.png'),k); f=tag(fin(D+f'F{k}.png'),k); c.save(O+f'Look {k} - close-up.png'); f.save(O+f'Look {k} - full body.png'); C.append(c); W.append(f)
s=Image.new('RGB',(1080*3,1374)); [s.paste(q,(1080*i,0)) for i,q in enumerate(C)]; s.resize((1890,802),Image.LANCZOS).save('/home/user/out/L/sheetC.png'); s=Image.new('RGB',(1080*3,1920)); [s.paste(q,(1080*i,0)) for i,q in enumerate(W)]; s.resize((1620,960),Image.LANCZOS).save('/home/user/out/L/sheetF.png')
