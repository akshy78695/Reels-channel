"""Part 1: frames + sound + captions -> reel. usage: compose1.py FRAMES OUT [stills...]   env SMALL=1 for a quick low check (missing frames hold the last one)"""
import sys,os,subprocess,numpy as np
sys.path.insert(0,'/home/user/ts'); import act1
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,out=sys.argv[1:3]; only=[int(x) for x in sys.argv[3:]]; W,H=1080,1920; NF=act1.NF; TAIL=38; CY=1560
F=lambda s,f='Poppins-Bold':ImageFont.truetype(f'/home/user/font/{f}.ttf',s)
Y=(255,214,74); WH=(255,252,244); LV=(236,222,255); GR=(196,240,150); RD=(255,192,168)
# line -> chunks (share of the line's time where it starts, words); * marks the word that lights up
T=dict(b_hook=[(0,'Nana?'),(.27,"Why's my tag"),(.62,'on *BACKWARDS?')],b_grew=[(0,'Yours says'),(.40,'*"SHE *GREW *UP."')],b_loud=[(0,"Sarge's says"),(.47,'*"TOO *LOUD!"')],n_dont=[(0,'Oh, sweetie.'),(.42,"Don't you *EVER"),(.68,'turn it around.')],b_bad=[(0,'Is it that *BAD?')],
s_tell=[(0,'JUST TELL HIM,'),(.60,'*NANA!')],c_kid=[(0,'Kid.'),(.24,'They only turn a tag'),(.66,'for *ONE *REASON.')],b_reason=[(0,'What reason?')],c_fri=[(0,'*FRIDAY.')],n_bed=[(0,"That's enough."),(.45,'Everybody, *BED.')],b_turn=[(0,"She said *DON'T"),(.60,'*TURN *IT.')],b_dont=[(0,'She never said'),(.52,"*DON'T *LOOK.")],
b_t=[(0,'*T'),(.42,'T *O'),(.76,'T O *N')],b_ton=[(0,'Ton?'),(.40,'I weigh a *TON?')],c_mir=[(0,"It's a mirror, kid."),(.57,'Go the *OTHER *WAY.')],b_n=[(0,'*N'),(.60,'N *O')],b_not=[(0,'N O *T'),(.60,'*NOT.')],b_what=[(0,'Not *WHAT?')],b_who=[(0,'Nana?'),(.38,'*WHO turned it around?')],n_did=[(0,'I did.')],b_tmrw=[(0,'Sarge?'),(.48,"What's *TOMORROW?")],s_fri=[(0,'friday.')])
CAP=[]
for w,f,a,sh,d in act1.LINES:
    ch=T[f]; col=dict(b=WH,n=LV,s=RD,c=GR)[w]; k0=[l for l in act1.LINES if l[2]>a+1e-6]
    for i,(p,tx) in enumerate(ch):
        s=a+p*d; e=a+ch[i+1][0]*d if i+1<len(ch) else min(a+d+.28,(k0[0][2]-.02) if k0 else 1e9, act1.ST[sh][0]+act1.ST[sh][1] if f not in('b_n',) else 1e9)
        CAP.append((s,e,[(x[1:] if x[0]=='*' else x, Y if x[0]=='*' else col) for x in tx.split()],1.45 if f in('b_t','b_n','b_not') and len(tx)<8 else 1.25 if f=='s_tell' else .85 if f=='s_fri' else 1.,150 if f=='n_did' else 0))
g=[c for c in CAP if c[1]>c[0]]
for w in('SHHH!',): a,d=act1.ST['shh']; CAP.append((a+.10,a+.98,[(w,WH)],1.3,0))
def cap(t):
    for a,b,ws,z,dy in CAP:
        if a<=t<b:
            k=min(1,(t-a)/.10); s=(1+.10*(1-k)**2)*z; f=F(int(82*s)); d0=ImageDraw.Draw(Image.new('L',(8,8))); sp=d0.textlength(' ',font=f)*(1.5 if z>1.4 else 1); w=sum(d0.textlength(x,font=f) for x,_ in ws)+sp*(len(ws)-1)
            if w>W-90: f=F(int(82*s*(W-90)/w)); sp=d0.textlength(' ',font=f); w=sum(d0.textlength(x,font=f) for x,_ in ws)+sp*(len(ws)-1)
            S=Image.new('RGBA',(W,H),(0,0,0,0)); x=(W-w)/2; y=CY+dy-41*s; pos=[]
            for tx,c in ws: pos.append((x,tx,c)); x+=d0.textlength(tx,font=f)+sp
            d=ImageDraw.Draw(S); [d.text((x,y+5),tx,font=f,fill=(20,8,4,255),stroke_width=9,stroke_fill=(20,8,4,255)) for x,tx,c in pos]; L=S.filter(ImageFilter.GaussianBlur(4)); d=ImageDraw.Draw(L); [d.text((x,y),tx,font=f,fill=(*c,255),stroke_width=7,stroke_fill=(30,12,6,255)) for x,tx,c in pos]; return L
def strip(s,size,col=(230,196,146),ink=(32,22,20),rz=1.2):
    f=F(size,'PermanentMarker'); d=ImageDraw.Draw(Image.new('L',(8,8))); z=size/62; w=int(d.textlength(s,font=f)); bw,bh=int(w+150*z),int(112*z); I=Image.new('RGBA',(bw+60,bh+60),(0,0,0,0)); c=30*z; P=[(30+c,30),(30+bw,30),(30+bw,30+bh),(30+c,30+bh),(30,30+bh-c),(30,30+c)]; sh=I.copy(); ImageDraw.Draw(sh).polygon([(x,y+7) for x,y in P],fill=(0,0,0,150)); I=Image.alpha_composite(I,sh.filter(ImageFilter.GaussianBlur(8))); q=ImageDraw.Draw(I); q.polygon(P,fill=(*col,255)); hx=30+41*z; q.ellipse([hx-13*z,30+bh/2-13*z,hx+13*z,30+bh/2+13*z],fill=(60,34,20,255)); q.ellipse([hx-19*z,30+bh/2-19*z,hx+19*z,30+bh/2+19*z],outline=(196,150,86,255),width=int(6*z)); b=q.textbbox((0,0),s,font=f); q.text((30+100*z,30+(bh-(b[3]-b[1]))/2-b[1]),s,font=f,fill=(*ink,255)); return I.rotate(rz,Image.BICUBIC,expand=True)
NG=dict(sneak=1.,look=1.,ton1=.4,ton2=1.,other=.7,not1=.4,not2=1.,what=.4,who=.8,idid=.6)
B=strip('YOUR TAG SAYS WHY.',62); yy,xx=np.mgrid[:H,:W]; vig=(1-.26*np.clip(((xx/W-.5)**2*1.1+(yy/H-.46)**2*1.0)*2.2,0,1)**1.3)[...,None].astype(np.float32); P2=strip('PART 2: FRIDAY',104,rz=0); last=[None]
def end(k):
    """black, and a tag that swings in: PART 2: FRIDAY"""
    t=k/24; I=Image.new('RGB',(W,H),(6,4,8)); e=np.exp(-t*4.5); a=-6*e*np.cos(t*11)+1.2; q=P2.rotate(a,Image.BICUBIC,expand=True); u=min(1,t/.14); m=q.split()[3].point(lambda v:int(v*u)); I.paste(q,((W-q.width)//2,int(860-q.height/2-60*e)),m); return I
def frame(f):
    if f>NF: return end(f-NF-1)
    p=f'{src}/{f:04d}.png'
    if os.environ.get('SMALL') and not os.path.exists(p): I=last[0]
    else: I=last[0]=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS)
    if os.environ.get('SH','1')=='1': I=I.filter(ImageFilter.UnsharpMask(radius=1.0,percent=45,threshold=1))
    a=np.asarray(I).astype(np.float32); s=I.resize((W//4,H//4),Image.BILINEAR); b=np.asarray(s).astype(np.float32); m=np.clip((b.max(2)-215)/40,0,1)[...,None]; g=Image.fromarray((b*m).astype('uint8')); g=np.asarray(g.filter(ImageFilter.GaussianBlur(7)).resize((W,H),Image.BILINEAR)).astype(np.float32)*.30+np.asarray(g.filter(ImageFilter.GaussianBlur(26)).resize((W,H),Image.BILINEAR)).astype(np.float32)*.38
    a=255-(255-a)*(1-np.clip(g*np.array([1.,.76,.48]),0,255)/255); l=a@np.array([.3,.59,.11]); a=l[...,None]+(a-l[...,None])*1.10; n_=act1.where((f-1)/24)[0]; k_=NG.get(n_,0.)
    if k_: l=a@np.array([.3,.59,.11]); a=l[...,None]+(a-l[...,None])*(1+.32*k_); a=a*(1+k_*np.array([.075,.02,-.05]))
    a=(a-128)*1.04+131; a*=vig; rng=np.random.default_rng(f); a+=rng.normal(size=(H,W,1))*1.3; I=Image.fromarray(np.clip(a,0,255).astype('uint8')); 
    if n_ not in('ton1','not1','what'): I.paste(B,((W-B.width)//2,150),B)
    c=cap((f-1)/24)
    if c is not None: I.paste(c,(0,0),c)
    return I
if only: [frame(f).save(f'{out}_{f:04d}.png') for f in only]; sys.exit()
from multiprocessing import Pool
def one(f): return frame(f).tobytes()
if __name__=='__main__':
    sz=['-vf','scale=360:-2'] if os.environ.get('SMALL') else []; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',os.environ.get('MIX','/home/user/out/mix2.wav'),*sz,'-c:v','libx264','-crf',os.environ.get('CRF','17'),'-preset','medium' if not sz else 'veryfast','-pix_fmt','yuv420p','-r','24','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f'{(NF+TAIL)/24:.4f}',out],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for b in P.imap(one,range(1,NF+TAIL+1),chunksize=6): p.stdin.write(b)
    p.stdin.close(); p.wait(); print('ok')
