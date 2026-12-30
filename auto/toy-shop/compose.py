"""Frames + sound + captions -> clip. usage: compose.py FRAMES OUT NFRAMES"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src,out,NF=sys.argv[1],sys.argv[2],int(sys.argv[3]); W,H=1080,1920; only=[int(x) for x in sys.argv[4:]]
F=lambda s,f='Poppins-Bold':ImageFont.truetype(f'/home/user/font/{f}.ttf',s)
Y=(255,214,74); WH=(255,252,244); LV=(226,208,255)
# (start, end, [(words, colour)...])
CAP=eval(open('/home/user/ts/captions.txt').read())
def cap(t):
    for a,b,ws in CAP:
        if a<=t<b:
            k=min(1,(t-a)/.10); s=1+.10*(1-k)**2; f=F(int(82*s)); d0=ImageDraw.Draw(Image.new('L',(8,8))); sp=d0.textlength(' ',font=f); w=sum(d0.textlength(x,font=f) for x,_ in ws)+sp*(len(ws)-1); L=Image.new('RGBA',(W,H),(0,0,0,0)); S=Image.new('RGBA',(W,H),(0,0,0,0)); x=(W-w)/2; y=1556-41*s; pos=[]
            for tx,c in ws: pos.append((x,tx,c)); x+=d0.textlength(tx,font=f)+sp
            d=ImageDraw.Draw(S); [d.text((x,y+5),tx,font=f,fill=(20,8,4,255),stroke_width=9,stroke_fill=(20,8,4,255)) for x,tx,c in pos]; L=Image.alpha_composite(L,S.filter(ImageFilter.GaussianBlur(4))); d=ImageDraw.Draw(L); [d.text((x,y),tx,font=f,fill=(*c,255),stroke_width=5,stroke_fill=(30,12,6,255)) for x,tx,c in pos]; return L
def banner():
    """a strip of tag paper with the rule on it"""
    f=F(62,'PermanentMarker'); s='YOUR TAG SAYS WHY.'; d=ImageDraw.Draw(Image.new('L',(8,8))); w=int(d.textlength(s,font=f)); bw,bh=w+150,112; I=Image.new('RGBA',(bw+60,bh+60),(0,0,0,0)); q=ImageDraw.Draw(I); c=30; P=[(30+c,30),(30+bw,30),(30+bw,30+bh),(30+c,30+bh),(30,30+bh-c),(30,30+c)]; sh=I.copy(); ImageDraw.Draw(sh).polygon([(x,y+7) for x,y in P],fill=(0,0,0,150)); I=Image.alpha_composite(I,sh.filter(ImageFilter.GaussianBlur(8))); q=ImageDraw.Draw(I); q.polygon(P,fill=(230,196,146,255)); q.ellipse([58,30+bh/2-13,84,30+bh/2+13],fill=(60,34,20,255)); q.ellipse([52,30+bh/2-19,90,30+bh/2+19],outline=(196,150,86,255),width=6); b=q.textbbox((0,0),s,font=f); q.text((30+100,30+(bh-(b[3]-b[1]))/2-b[1]),s,font=f,fill=(32,22,20,255)); I=I.rotate(1.2,Image.BICUBIC,expand=True); return I
B=banner(); yy,xx=np.mgrid[:H,:W]; vig=(1-.26*np.clip(((xx/W-.5)**2*1.1+(yy/H-.46)**2*1.0)*2.2,0,1)**1.3)[...,None].astype(np.float32)
def frame(f):
    I=Image.open(f'{src}/{f:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS); a=np.asarray(I).astype(np.float32); s=I.resize((W//4,H//4),Image.BILINEAR); b=np.asarray(s).astype(np.float32); m=np.clip((b.max(2)-215)/40,0,1)[...,None]; g=Image.fromarray((b*m).astype('uint8')); g=np.asarray(g.filter(ImageFilter.GaussianBlur(7)).resize((W,H),Image.BILINEAR)).astype(np.float32)*.30+np.asarray(g.filter(ImageFilter.GaussianBlur(26)).resize((W,H),Image.BILINEAR)).astype(np.float32)*.38
    a=255-(255-a)*(1-np.clip(g*np.array([1.,.76,.48]),0,255)/255); l=a@np.array([.3,.59,.11]); a=l[...,None]+(a-l[...,None])*1.10; a=(a-128)*1.04+131; a*=vig; rng=np.random.default_rng(f); a+=rng.normal(size=(H//2,W//2,1)).repeat(2,0).repeat(2,1)*1.4; I=Image.fromarray(np.clip(a,0,255).astype('uint8')); I.paste(B,((W-B.width)//2,150),B); c=cap((f-1)/24)
    if c is not None: I.paste(c,(0,0),c)
    return I
if only: [frame(f).save(f'{out}_{f:04d}.png') for f in only]; sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i','/home/user/out/mix.wav','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-r','24','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{NF/24:.4f}',out],stdin=subprocess.PIPE)
for f in range(1,NF+1): p.stdin.write(frame(f).tobytes())
p.stdin.close(); p.wait(); print('ok')
