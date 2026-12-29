"""Frames + sound + captions -> clip. usage: compose.py FRAMES OUT [step]"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
src,out=sys.argv[1],sys.argv[2]; step=int(sys.argv[3]) if len(sys.argv)>3 else 1; W,H=1080,1920
F=lambda s:ImageFont.truetype('/home/user/auto/assets/fonts/Poppins-SemiBold.ttf',s)
CAP=[(2.08,3.62,'Har saal hum is jheel mein'),(3.62,5.45,'sau diye bahaate hain...'),(5.80,7.05,'aur har subah...'),(7.28,9.15,'ek sau ek milte hain.')]
def cap(t):
    for a,b,s in CAP:
        if a<=t<b:
            k=min(1,(t-a)/.12,(b-t)/.10); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); f=F(60); w=d.textlength(s,font=f); x,y=(W-w)/2,1500+(1-k)*14; sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((x,y+3),s,font=f,fill=(20,4,24,255),stroke_width=5,stroke_fill=(20,4,24,255)); sh=sh.filter(ImageFilter.GaussianBlur(5)); L=Image.alpha_composite(L,sh); d=ImageDraw.Draw(L)
            if 'ek sau ek' in s: p1='ek sau ek'; d.text((x,y),p1,font=f,fill=(255,205,96,255)); d.text((x+d.textlength(p1,font=f),y),s[len(p1):],font=f,fill=(255,250,240,255))
            else: d.text((x,y),s,font=f,fill=(255,250,240,255))
            L.putalpha(L.getchannel('A').point(lambda v:int(v*k))); return L
yy,xx=np.mgrid[:H,:W]; vig=1-.20*np.clip(((xx/W-.5)**2*1.1+(yy/H-.47)**2*1.0)*2.2,0,1)**1.3; vig=vig[...,None].astype(np.float32)
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(24/step),'-i','-','-i','/home/user/out/mix.wav','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','10',out],stdin=subprocess.PIPE)
for f in range(1,241,step):
    I=Image.open(f'{src}/{f:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS); a=np.asarray(I).astype(np.float32)
    s=I.resize((W//4,H//4),Image.BILINEAR); b=np.asarray(s).astype(np.float32); m=np.clip((b.max(2)-205)/50,0,1)[...,None]; g=Image.fromarray((b*m).astype('uint8')); g=np.asarray(g.filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BILINEAR)).astype(np.float32)*.42+np.asarray(g.filter(ImageFilter.GaussianBlur(30)).resize((W,H),Image.BILINEAR)).astype(np.float32)*.42   # glow round the flames
    a=255-(255-a)*(1-np.clip(g*np.array([1.,.72,.42]),0,255)/255); a*=vig; rng=np.random.default_rng(f); a+=rng.normal(size=(H//2,W//2,1)).repeat(2,0).repeat(2,1)*1.5; I=Image.fromarray(np.clip(a,0,255).astype('uint8')); c=cap((f-1)/24)
    if c is not None: I.paste(c,(0,0),c)
    p.stdin.write(I.tobytes())
p.stdin.close(); p.wait(); print('ok')
