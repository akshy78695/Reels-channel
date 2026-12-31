import sys,subprocess,numpy as np,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920; F=lambda s:ImageFont.truetype('/home/user/font/Poppins-SemiBold.ttf',s)
CAP=[(.35,1.12,'Hanuman...'),(1.22,3.02,'maine ek patti maangi thi.'),(4.05,5.18,'Ji, vaidya ji...'),(5.28,6.0,'le aaya.'),(8.02,9.55,'Isi mein kahin hai.')]
def cap(t):
    for a,b,s in CAP:
        if a<=t<b:
            k=min(1,(t-a)/.12,(b-t)/.10); L=Image.new('RGBA',(W,H),(0,0,0,0)); f=F(62); d=ImageDraw.Draw(L); w=d.textlength(s,font=f); x,y=(W-w)/2,1490+(1-k)*14; sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((x,y+3),s,font=f,fill=(12,6,10,255),stroke_width=6,stroke_fill=(12,6,10,255)); L=sh.filter(ImageFilter.GaussianBlur(5)); d=ImageDraw.Draw(L); d.text((x,y),s,font=f,fill=(255,214,120,255) if a>3.5 else (255,250,240,255)); L.putalpha(L.getchannel('A').point(lambda v:int(v*k))); return L
yy,xx=np.mgrid[:H,:W]; vig=(1-.16*np.clip(((xx/W-.5)**2*1.1+(yy/H-.5)**2)*2.2,0,1)**1.3)[...,None].astype(np.float32); na=len(glob.glob('A/*.png'))
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',sys.argv[2] if len(sys.argv)>2 else '/home/user/out/mix.wav','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','10',sys.argv[1]],stdin=subprocess.PIPE)
for f in range(1,241):
    n=f'A/{min(f,na):04d}.png' if f<=80 else f'R/{f:04d}.png'; a=np.asarray(Image.open(n).convert('RGB')).astype(np.float32)*vig; a+=np.random.default_rng(f).normal(size=(H,W,1))*1.6; I=Image.fromarray(np.clip(a,0,255).astype('uint8')); c=cap((f-1)/24)
    if c is not None: I.paste(c,(0,0),c)
    p.stdin.write(I.tobytes())
p.stdin.close(); p.wait(); print('ok',na)
