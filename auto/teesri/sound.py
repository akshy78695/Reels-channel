"""Sound of the reel "Teesri awaaz": two recorded voices, and only real CC0 recordings for every effect and note. The echo of a room is the one thing worked out here. usage: sound.py OUTDIR"""
import sys,os,glob,re,subprocess,numpy as np
from scipy.signal import fftconvolve,butter,sosfiltfilt,resample_poly
S='/home/user/snd/'; SR=48000; END=65.2; N=int(SR*(END+3)); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); USED={}
R=S+'isl-vds/public/sfx/real/'; M=S+'molen/content/sounds/audio/'; V=S+'vcsl/Idiophones/Struck Idiophones/'; W_=S+'vcsl/'; O=S+'vsco/'
_c={}
def rd(p):
    if p not in _c: USED[p]=1; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64); assert len(x)>500,p; _c[p]=x
    return _c[p]
def flt(x,lo=None,hi=None,o=2):
    if lo: x=sosfiltfilt(butter(o,lo/(SR/2),'high',output='sos'),x,axis=0)
    if hi: x=sosfiltfilt(butter(o,hi/(SR/2),'low',output='sos'),x,axis=0)
    return x
def rate(x,r):
    if abs(r-1)<1e-4: return x
    n=int(len(x)/r); q=np.arange(n)*r; i=np.minimum(q.astype(int),len(x)-2); f=(q-i)[:,None]; return x[i]*(1-f)+x[i+1]*f
def norm(x): return x/(np.abs(x).max()+1e-9)
STEM={k:np.zeros((N,2)) for k in('place','fx','music')}; SEND={k:np.zeros((N,2)) for k in('room','valley','hall')}
def put(stem,x,t,g=1.,pan=0.,room=0.,valley=0.,hall=0.,a=.002,rel=.01):
    """g in dB"""
    x=x*10**(g/20); n=len(x); k=min(int(a*SR),n//2); x=x.copy(); x[:k]*=np.linspace(0,1,k)[:,None]; k=min(int(rel*SR),n//2); x[n-k:]*=np.linspace(1,0,k)[:,None]; L,Rr=np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414; x=x*np.array([min(1.3,L),min(1.3,Rr)]); i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    e=min(N,i+len(x)); x=x[:e-i]; STEM[stem][i:e]+=x
    for nme,s in(('room',room),('valley',valley),('hall',hall)):
        if s: SEND[nme][i:e]+=x*s
def cut(x,a,b): return x[int(a*SR):int(b*SR)]
def loop(x,T,xf=.6):
    """carry a place on for T seconds with soft joins"""
    k=int(xf*SR); y=x.copy()
    while len(y)<T*SR: w=np.linspace(0,1,k)[:,None]; y=np.concatenate([y[:-k],y[-k:]*np.sqrt(1-w)+x[:k]*np.sqrt(w),x[k:]])
    return y[:int(T*SR)]
def env(x,P):
    """gain in dB by points (seconds from its start)"""
    t=np.arange(len(x))/SR; return x*(10**(np.interp(t,[p[0] for p in P],[p[1] for p in P])/20))[:,None]
def bed(stem,x,t0,t1,P,**k): put(stem,env(loop(norm(x),t1-t0),[(a-t0,b) for a,b in P]),t0,0.,a=.05,rel=.08,**k)
# ------------------------------------------------------------- instruments, by note
NM={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(s): m=re.match(r'([A-G])(#|b)?(-?\d)',s); return 12*(int(m[3])+1)+NM[m[1]]+(1 if m[2]=='#' else -1 if m[2] else 0)
def f0(x,lo,hi):
    y=x[:,0]+x[:,1]; i=int(min(len(y)*.35,1.*SR)); y=y[i:i+32768]; y=y*np.hanning(len(y)); F=np.fft.rfft(y,2**17); a=np.fft.irfft(np.abs(F)**2)[:SR//20]; l0,l1=int(SR/hi),int(SR/lo); k=l0+int(a[l0:l1].argmax()); return SR/k
class Inst:
    def __init__(s,pat,octv=0,skip=None): s.f=[]; [s.f.append((midi(re.search(r'(?:^|_)([A-G]#?-?\d)(?:_|\.)',os.path.basename(p))[1])+12*octv,p)) for p in sorted(glob.glob(glob.escape(S)+pat)) if not(skip and re.search(skip,p))]; assert s.f,pat
    def get(s,n):
        m,p=min(s.f,key=lambda q:(abs(q[0]-n),q[1])); return m,p
    def play(s,n,t,d,g,pan=0.,a=.3,rel=.8,hall=.5,swell=None,stem='music'):
        m,p=s.get(n); x=norm(rd(p)); x=rate(x,2**((n-m)/12)); L=d+rel
        if len(x)<L*SR: b=cut(x,.25,len(x)/SR-.15); x=np.concatenate([x[:int(.25*SR)],loop(b,L-.25,min(.5,len(b)/SR/3))]) if len(b)>SR*.6 else x
        x=x[:int(L*SR)]; 
        if swell: x=env(x,swell)
        put(stem,x,t,g,pan,hall=hall,a=a,rel=min(rel,len(x)/SR*.8))
CB=Inst('vsco/Strings/Solo Contrabass/SusNV/*_v1_*.wav',1); VC=Inst('vsco/Strings/Cello Section/susvib/*_v1_*.wav',1); VT=Inst('vsco/Strings/Cello Section/trem/*.wav',1); VA=Inst('vsco/Strings/Viola Section/susvib/*.wav',1); VN=Inst('vsco/Strings/Violin Section/susVib/*_v1.wav',1); VR=Inst('vsco/Strings/Violin Section/Trem/*.wav',1); HP=Inst('vsco/Strings/Harp/*.wav',0); PN=Inst('vsco/Keys/Upright Nr1/UR1_*_pp_*.wav',0); PS=Inst('vcsl/Chordophones/Zithers/Psaltery, Bowed and Plucked/*LongBow*.wav' if 0 else 'vcsl/Chordophones/Zithers/Psaltery, Bowed and Plucked/**/*LongBow*.wav',1)
BD=W_+'Membranophones/Struck Membranophones/Bass Drum 2/'
def drum(t,g,f='hit_mp1',hall=.5,r=1.): put('music',rate(norm(rd(glob.glob(BD+f'**/bassdrum_{f}.wav',recursive=True)[0])),r),t,g,hall=hall,rel=.3)
def fx(p,t,g,r=1.,lo=None,hi=None,a=None,b=None,**k):
    x=rd(p); x=cut(x,a or 0,b or len(x)/SR); x=norm(flt(rate(x,r),lo,hi)) ; put('fx',x,t,g,**k)
# ------------------------------------------------------------- places
def ir(T,pre,lo,hi,seed,taps=()): r=np.random.default_rng(seed); k=int(T*SR); x=r.normal(size=(k,2))*np.exp(-6.9*np.arange(k)/k)[:,None]; x=flt(x,lo,hi); x/=np.sqrt((x**2).sum(0)); y=np.zeros((k+int(pre*SR),2)); y[int(pre*SR):]=x; [y.__setitem__(slice(int(t*SR),int(t*SR)+1),y[int(t*SR):int(t*SR)+1]+g) for t,g in taps]; return y
M_=M; WH=lambda i:M+f'impact/wood-heavy-{i}.mp3'; SF=M+'impact/soft-2.mp3'; cy=glob.glob(glob.escape(V)+'Suspended Cymbal 1/**/*cresc_1.5s.wav',recursive=True)[0]; G1=glob.glob(glob.escape(V)+'Gong 1/gong_f.wav')[0]; dc=rd(R+'door-creak.mp3'); hb=rd(R+'heartbeat-slow.mp3'); n=midi
wg=lambda k,t,d,g:put('music',norm(rd(glob.glob(W_+f'Idiophones/Friction Idiophones/Wine Glasses/**/{k}*Slow*ain.wav',recursive=True)[0]))[:int(d*SR)],t,g,hall=.9,a=.5,rel=.3)
def creak(t,a,b,g,r=.7,lo=150,hi=2600,**k): put('fx',flt(rate(norm(cut(dc,a,b)),r),lo,hi),t,g,a=.04,rel=.15,**k)
def heart(a,b,g0,g1,r=1.): bed('fx',flt(rate(hb,r),25,230),a,b,[(a,-50),(a+.3,g0),(b-.05,g1),(b,-60)])
# ------------------------------------------------------------- the place: a village night, heard through walls, dead silent after the third call
NG=[(0,-27),(29.6,-28),(30.2,-44),(32.5,-44),(32.8,-30),(36.0,-30),(36.12,-80),(48.1,-80),(48.35,-22),(54.0,-24),(54.1,-36),(57.5,-36),(60.4,-38),(60.5,-80),(62.9,-80),(63.3,-28),(65.2,-28)]
bed('place',flt(rd(M+'world/insects-asia-482920.mp3'),250,6000),0,END,NG); bed('place',flt(rd(M+'world/night-asia-109441.mp3'),150,7000),0,END,[(a,b-5) for a,b in NG])
bed('place',flt(rd(R+'night-dogs.mp3'),200,3000),0,END,[(a,b-3) for a,b in NG],pan=-.4); bed('place',flt(rd(M+'world/wind-global-573207.mp3'),60,2500),0,END,[(a,b+2) for a,b in NG])
bed('place',flt(rd(R+'fire-crackle.mp3'),400,6000),0,36.1,[(0,-40),(36.0,-40),(36.1,-60)])
# ------------------------------------------------------------- what happens
TK=rd(R+'wall-clock.mp3')
for k in range(33): put('fx',flt(cut(TK,0,.10) if k%2==0 else cut(TK,1.0-.01,1.10),300,7000),2.95+k,-25 if 5<k<12 else -29,-.35,room=.5)
RT=flt(rd(M+'world/wind-global-573207.mp3'),40,600); bed('place',RT,0,END,[(0,-38),(65,-38)])          # the air of the room never stops
fx(M+'street/dog-2.mp3',8.9,-24,.9,lo=200,hi=2500,valley=.8,pan=-.6); fx(R+'owl.mp3',25.6,-29,.9,lo=250,hi=2500,b=1.,valley=.8,pan=.6)
for t_,g_,i_ in((9.9,-20,3),(10.55,-19,4),(11.2,-18,2)): fx(M+f'footstep/dirt-{i_}.mp3',t_,g_,.7,hi=2200,room=.6)          # it walks along the door while she tells the rule
def bangle(t,g,seed):
    r_=np.random.default_rng(seed)
    for k in range(5): fx(M+f'impact/glass-{1 if k%2 else 4}.mp3',t+k*.055+r_.uniform(0,.03),g-k*1.5-r_.uniform(0,3),r_.uniform(1.15,1.6),lo=1500,hi=11000,room=.3,pan=r_.uniform(-.2,.3))
bangle(50.28,-15,1); bangle(50.95,-17,2); bangle(51.9,-20,3); bangle(32.84,-22,4); bangle(33.44,-20,5)
BR=rd(R+'breath-sigh.mp3')
def nose(t,g,r=1.5,a=.25,b=1.2): put('fx',flt(rate(norm(cut(BR,a,b)),r),500,6500),t,g-2,a=.05,rel=.1)          # her breath through the nose, hand on her mouth
for t,g in((.0,-15),(.78,-19),(2.9,-17),(5.55,-20),(7.48,-22),(9.15,-22),(11.75,-21),(14.68,-19),(17.9,-20),(20.25,-17),(23.85,-21),(25.6,-19),(27.84,-20),(29.5,-21)): nose(t,g,1.45+.1*((t*7)%1))
heart(0,2.9,-21,-16,1.15)
fx(SF,2.345,-20,.6,hi=900,room=.5)
for t,g,i in((3.36,-16,1),(3.74,-14,2),(4.13,-12,4),(4.24,-15,5)): fx(M+f'footstep/dirt-{i}.mp3',t,g,.72,hi=2600,room=.5); drum(t,g-4,'hit_pp1',.5,.8)          # somebody walks up to the door
creak(7.0,.4,1.5,-24,.8,room=.5); creak(13.45,2.0,2.9,-17,.8,room=.5); fx(M+'footstep/dirt-3.mp3',13.5,-20,.7,hi=2400,room=.4)
fx(R+'cloth.mp3',14.72,-22,.9); fx(R+'cloth.mp3',21.0,-24,.9)
fx(R+'latch.mp3',20.35,-6,.7,a=.34,b=.9,room=.5); fx(R+'padlock.mp3',20.36,-5,.75,lo=100,a=.62,b=1.1,room=.5); fx(WH(2),20.35,-10,.7,hi=2500,room=.6); drum(20.35,-6,'hit_mf1',.5,.9)
fx(R+'cloth.mp3',29.9,-20,.8); fx(R+'cloth.mp3',31.0,-22,.8)          # only her sleeve: the bangles make no sound
for t,g,r in((32.85,-7,.62),(33.15,-6,.60),(33.45,-4,.56)): fx(R+'wood-knock.mp3',t-.005,g-1,.62,room=.8,hall=.25,a=.28,b=.58) if False else fx(R+'wood-knock.mp3',t-.005,g-1,.66,room=.8,valley=.15,b=.26); fx(WH(2),t,g-3,r,room=.7); fx(WH(4),t+.006,g-3,r*.85,room=.6); drum(t,g-2,'hit_f',.6,.8); fx(R+'chain-jingle.mp3',t,g-17,.8,lo=300,room=.4,b=.5); fx(R+'latch.mp3',t+.01,g-10,.7,a=.34,b=.7,room=.4)
heart(36.15,42.6,-14,-10,1.0); nose(36.3,-13,1.3); nose(38.45,-15,1.35)
creak(43.0,.3,1.3,-15,.72,120,2600,room=.3); creak(44.1,1.0,2.1,-9,.62,120,2600,room=.3); [fx(M+'foley/creak-3.mp3',t_,g_,r_,lo=150,hi=3500,room=.3) for t_,g_,r_ in((43.45,-13,.8),(44.35,-10,.72),(44.95,-7,.62),(45.25,-6,.55))]          # a jaw that keeps opening
fx(R+'padlock.mp3',47.50,-3,.85,lo=120,a=.62,b=1.1,room=.5); fx(R+'latch.mp3',47.52,-5,.8,a=.34,b=.9,room=.5); fx(M+'foley/latch.mp3',47.66,-9,.7,room=.4); nose(47.15,-12,1.5)
fx(M+'foley/door-open-2.mp3',48.02,-10,.8,room=.5); creak(48.12,.45,1.9,-6,1.05,150,5000,room=.6); fx(WH(4),48.78,-13,.7,hi=2500,room=.6); fx(R+'cloth.mp3',50.2,-13,.9,room=.2); fx(R+'cloth.mp3',50.75,-17,.75); nose(50.25,-14,1.2)
nose(54.15,-12,1.5,.25,1.4); fx(R+'cloth.mp3',54.9,-22,1.1); heart(52.6,57.6,-20,-12,1.05)
for t,g,r in((58.15,-16,.9),(58.55,-15,.8),(58.95,-13,.72),(59.35,-12,.66),(59.7,-10,.6)): fx(M+'foley/creak-1.mp3',t,g,r,lo=200,hi=4000,room=.3)          # her fingers grow
heart(57.7,60.5,-14,-7,1.15); fx(R+'cloth.mp3',60.1,-18,.8)
for t,g in((63.72,-7),(64.16,-5)): fx(R+'wood-knock.mp3',t,g,.74,room=.9,valley=.2,b=.26); fx(WH(2),t,g-8,.68,hi=3500,room=.7); drum(t,g-4,'hit_mf2',.5,.9)          # two knocks. Only two.
# ------------------------------------------------------------- music
CB.play(n('D2'),0,5.6,-16,a=.02,rel=1.); drum(0.02,-6,'hit_f',.5,.9); VT.play(n('D3'),0,2.3,-25,a=.05,rel=.4,swell=[(0,2),(1.,-4),(2.3,3)]); VR.play(n('G#5'),.0,2.3,-27,a=.2,rel=.1,swell=[(0,-4),(2.2,5)])
PN.play(n('D2'),2.36,2.6,-8,a=.002,hall=.9); wg('glass1_D#4',2.5,3.,-24)
for t,k,g in((5.85,'D4',-13),(7.65,'F4',-14),(9.35,'E4',-13),(11.0,'A3',-14),(12.85,'D#4',-12)): PN.play(n(k),t,2.4,g,a=.002,hall=.9)
VC.play(n('D3'),5.7,4.6,-22,-.2,a=1.2); VA.play(n('F4'),7.6,4.2,-26,.2,a=1.2); VC.play(n('A#2'),10.0,4.6,-22,a=1.); VT.play(n('D3'),12.0,2.7,-26,a=1.,rel=.2,swell=[(0,-6),(2.7,5)]); CB.play(n('D2'),9.2,5.5,-17,a=1.5,rel=.4)
PS.play(n('A5'),14.8,2.4,-28,a=.4,rel=.8,hall=.9); CB.play(n('C#2'),14.8,3.2,-17,a=.6,rel=.3)
VR.play(n('D5'),18.1,2.2,-27,a=.8,rel=.03,swell=[(0,-6),(2.2,4)]); PN.play(n('D2'),20.36,2.2,-7,a=.002,hall=.8)
# her smile: a sweet major third that bends wrong
HP.play(n('D5'),21.5,2.,-17,a=.002,hall=.8); HP.play(n('F#5'),22.4,2.,-17,a=.002,hall=.8); HP.play(n('A5'),23.0,2.,-18,a=.002,hall=.8); HP.play(n('G#5'),25.5,1.6,-18,a=.002,hall=.9); wg('glass4_D5',22.6,3.2,-24); CB.play(n('D2'),22.5,3.3,-16,a=1.2,rel=.3); VR.play(n('D#5'),23.6,2.2,-28,a=.8,rel=.2)
VC.play(n('D3'),25.9,3.8,-21,a=1.); VC.play(n('D#3'),27.6,4.7,-24,a=1.,rel=.1); VR.play(n('A5'),29.7,2.85,-28,a=1.,rel=.03,swell=[(0,-6),(2.8,6)]); CB.play(n('D2'),29.7,2.9,-14,a=1.,rel=.03,swell=[(0,-4),(2.9,4)])
VT.play(n('D3'),33.5,2.55,-17,a=.3,rel=.02,hall=.2,swell=[(0,-6),(2.5,6)]); VT.play(n('G#3'),33.6,2.45,-19,a=.4,rel=.02,hall=.2,swell=[(0,-6),(2.4,6)]); VR.play(n('D6'),34.5,1.55,-26,a=.4,rel=.02,hall=.2,swell=[(0,-6),(1.5,6)]); drum(33.46,-4,'hit_ff',.5,.9)
CB.play(n('D2'),38.5,4.1,-15,a=1.5,rel=.2); wg('glass4_D5',40.9,2.2,-25)
# the mouth opens: everything climbs, then stops dead on the white eyes
CB.play(n('D2'),42.6,2.9,-6,a=.6,rel=.02,hall=.2); VT.play(n('D#3'),42.8,2.7,-12,a=.8,rel=.02,hall=.25,swell=[(0,-8),(2.7,7)])
for k,t in(('D4',42.9),('F4',43.4),('G#4',43.9),('B4',44.3),('D#5',44.6)): VR.play(n(k),t,45.5-t,-16,a=.25,rel=.02,hall=.25,swell=[(0,-7),(45.5-t,6)])
put('music',norm(rd(cy)),44.02,-17,hall=.2,rel=.05); drum(45.5,-2,'hit_ff',.6,.85); PN.play(n('D2'),45.5,1.9,-8,a=.002,hall=.9); PN.play(n('D#2'),45.5,1.9,-11,a=.002,hall=.9); put('music',rate(norm(rd(G1)),.66)[:int(1.9*SR)],45.52,-14,hall=.4,rel=.8)
VR.play(n('A5'),46.6,.85,-22,a=.2,rel=.02,swell=[(0,-6),(.85,7)])
# mother: warm
for I,k,t,g in((VC,'F3',48.3,-18),(VC,'C3',48.3,-20),(VA,'A4',48.5,-20),(VN,'C5',49.2,-19),(VN,'F5',50.2,-21)): I.play(n(k),t,52.45-t,g,a=.6,rel=.15,hall=.7)
for t,k in((48.4,'F4'),(48.9,'A4'),(49.4,'C5'),(50.3,'F5')): HP.play(n(k),t,2.2,-15,a=.002,hall=.8)
# over her shoulder
CB.play(n('C#2'),52.45,5.1,-10,a=.1,rel=.2); PN.play(n('C#2'),52.48,2.2,-6,a=.002,hall=.9); VR.play(n('G5'),52.5,1.5,-25,a=.3,rel=.3,swell=[(0,-4),(1.5,4)]); VT.play(n('C#3'),55.4,2.2,-24,a=.8,rel=.1,swell=[(0,-6),(2.2,5)]); PS.play(n('D5'),56.4,1.2,-27,a=.3,rel=.6,hall=.9)
# the fingers, the eyes
CB.play(n('D2'),57.6,2.9,-9,a=.4,rel=.02,hall=.2); VT.play(n('D3'),57.8,2.7,-18,a=.6,rel=.02,hall=.25,swell=[(0,-7),(2.7,6)]); VR.play(n('G#5'),58.6,1.9,-23,a=.5,rel=.02,hall=.25,swell=[(0,-7),(1.9,7)]); put('music',norm(rd(cy)),59.02,-16,hall=.2,rel=.05)
drum(60.6,0,'hit_ff',.6,.85); PN.play(n('D2'),60.6,2.2,-3,a=.002,hall=.9); PN.play(n('D#2'),60.6,2.2,-6,a=.002,hall=.9)
for k in('D5','D#5','A5'): VR.play(n(k),60.6,1.9,-18,a=.01,rel=.35,swell=[(0,3),(.5,-4),(1.9,4)])
CB.play(n('D2'),60.6,2.2,-9,a=.05,rel=.05); put('music',rate(norm(rd(G1)),.62)[:int(2.4*SR)],62.82,-9,hall=.5,rel=1.2); drum(62.82,-4,'hit_f',.6,.8)
# ------------------------------------------------------------- voices
from cuts import CUTS
VO={k:np.zeros((N,2)) for k in('near','out')}
import wave
def voice(k): x=rd(os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice','out',k+'.wav')); USED.pop(os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice','out',k+'.wav'),None); return x
VR_={}
for k,a,b,t in CUTS:
    x=cut(voice(k),a,b).copy(); e=int(.012*SR); x[:e]*=np.linspace(0,1,e)[:,None]; e=int(.05*SR); x[-e:]*=np.linspace(1,0,e)[:,None]; w=x[:,0]; act=w[np.abs(w)>.02*np.abs(w).max()]; x*=.10/np.sqrt((act**2).mean()); i=int(t*SR)
    if k=='maa_out' and t<48: x=flt(flt(x,170,1700,1),None,2900,2)*1.9; q='out'; VR_.setdefault('door',np.zeros((N,2)))[i:i+len(x)]+=x
    elif k=='maa_in2': x=flt(x,90)*np.array([.80,1.18])*1.05; q='near'; VR_.setdefault('close',np.zeros((N,2)))[i:i+len(x)]+=x*.5
    else: x=flt(x,85); q='near'; VR_.setdefault('close',np.zeros((N,2)))[i:i+len(x)]+=x*(2.2 if k=='maa_out' else 1.2 if k=='naina_live' else .8)
    VO[q][i:i+len(x)]+=x
IR=dict(room=ir(.7,.006,150,6000,1),valley=ir(2.6,.09,200,3200,2),hall=ir(2.4,.02,120,6500,3)); WET=dict(room=.30,valley=.34,hall=.26); G=dict(place=10**(7/20),fx=10**(5/20),music=1.)
def low(x): q=flt(x,None,95); return x-q*.45          # phones can't play the very low part, and it eats the loudness
STEM['music']=flt(low(STEM['music']),42); SEND['hall']=flt(low(SEND['hall']),60); STEM['fx']=flt(STEM['fx'],38); STEM={k:v*G[k] for k,v in STEM.items()}; SEND['room']*=G['fx']; SEND['valley']*=G['fx']
wets={k:np.stack([fftconvolve(SEND[k][:,c],IR[k][:,c])[:N] for c in(0,1)],1)*WET[k] for k in SEND}
t=np.arange(N)/SR; gate=np.ones(N)
for a,b in((36.10,36.6),(45.49,45.5),(60.50,60.6)): gate*=1-np.clip((t-a)/.10,0,1)*(t<b)
back=sum(STEM.values())+sum(wets.values())*gate[:,None]
if os.environ.get('STEMS'): [subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-b:a','96k',OUT+f'/p_{k}.mp3'],input=(v_[int(47.4*SR):int(52.6*SR)]*(.5/max(1e-6,np.abs(v_[int(47.4*SR):int(52.6*SR)]).max()))).astype(np.float32).tobytes(),check=True) for k,v_ in STEM.items()]
v=VO['near']+VO['out']; ve=np.stack([fftconvolve(VR_['door'][:,c],ir(.9,.012,150,2600,7)[:,c])[:N]*.42+fftconvolve(VR_['close'][:,c],ir(.45,.004,200,5000,8)[:,c])[:N]*.06 for c in(0,1)],1)
sp=np.sqrt(np.clip(sosfiltfilt(butter(2,3/(SR/2),output='sos'),(v**2).mean(1)),0,None)); duck=1-.78*np.clip(sp/.05,0,1)
def rms(x,a,b): return 20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)
BG=float(os.environ.get('BG',.68)); back=back*BG*duck[:,None]; full=flt(back+v+ve,28)[:int(END*SR)]; full[-int(.2*SR):]*=np.linspace(1,0,int(.2*SR))[:,None]
def save(p,x): subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_s24le',p],input=x.astype(np.float32).tobytes(),check=True)
y=np.tanh(full*1.5/.95)*.95; save(OUT+'/mix.wav',y); save(OUT+'/voice.wav',(v+ve)[:int(END*SR)]*1.5); save(OUT+'/back.wav',back[:int(END*SR)]*1.5); open(OUT+'/used.txt','w').write('\n'.join(sorted(p.replace(S,'') for p in USED)))
for a in range(0,65,3): print(a,'all',round(rms(y,a,a+3),1),'peak',round(np.abs(y[int(a*SR):int((a+3)*SR)]).max(),2))
b1,b2=(flt(z,300,4000) for z in(v+ve,back))
for k,a,b,t_ in CUTS: print(k,t_,'voice over the rest, dB',round(rms(b1,t_,t_+b-a)-rms(b2,t_,t_+b-a),1))
