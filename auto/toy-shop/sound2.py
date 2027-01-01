"""Part 1 sound, real recordings only (all CC0): the voices plus a recorded clock, doors, steps, cloth, a harp, glockenspiel and string section. Nothing here is made by code except where each sound sits and the room echo."""
import numpy as np, wave, sys, subprocess, glob, os, functools
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly, istft, stft
sys.path.insert(0,'/home/user/ts'); import act1
B_='/home/claude/snd/'; R=B_+'isl-vds/public/sfx/real/'; F=B_+'molen/content/sounds/audio/'; V2=B_+'vsco-2-ce/Strings/'; VC=B_+'vcsl/'
END=1.6; SR=48000; D=act1.DUR+END; N=int(SR*D); t=np.arange(N)/SR; rng=np.random.default_rng(6); ST=act1.ST; S=lambda n,o=0.:ST[n][0]+o
bp=lambda x,a,b,o=2: sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a,o=2: sosfilt(butter(o,a,'low',fs=SR,output='sos'),x); hp=lambda x,a,o=2: sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
rd=lambda p:(lambda w:np.frombuffer(w.readframes(-1),np.int16)/32768.)(wave.open(p)); rms=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean()); used=set()
V=np.zeros(N); GAIN=dict(b_turn=.80,b_dont=.85,b_tmrw=.78,b_bad=.86,s_tell=1.12,s_fri=.80,c_fri=1.05,n_did=.95,b_what=1.)
can=None
@functools.lru_cache(None)
def L_(p):
    used.add(p); assert os.path.exists(p),p
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def clip(p,a=0.,d=None,rate=1.,fi=.003,fo=.05):
    """a piece of a recording, faded at the ends, loudest 10 ms set to 1"""
    x=L_(p)[int(a*SR):int((a+d)*SR) if d else None].copy()
    if rate!=1.: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    n=len(x); i=min(int(fi*SR),n//3); o=min(int(fo*SR),n//2); x[:i]*=np.linspace(0,1,i); x[n-o:]*=np.linspace(1,0,o); return x/np.sqrt(np.convolve(x*x,np.ones(480)/480,'same').max()+1e-12)
for w,f,at,sh,d in act1.LINES:
    v=rd('/home/user/out/vo1/'+f+'.wav'); v=hp(v,95 if w=='b' else 70)
    if w=='s':                                                      # his tin chest, rung by a real tap on metal
        r=L_(F+'impact/metal-light-1.mp3')[:int(.06*SR)].copy(); r*=np.exp(-np.arange(len(r))/SR*45); r/=np.sqrt((r**2).sum()); k=.42 if f=='s_tell' else .25; v=v*(1-k*.5)+bp(fftconvolve(v,r)[:len(v)],250,4800)*k; v=np.tanh(v/np.abs(v).max()*(2.2 if f=='s_tell' else 1.2))*.6
    v=v*.17/rms(v)*GAIN.get(f,1.); i=int(at*SR); n=min(len(v),N-i); V[i:i+n]+=v[:n]
ir=rng.normal(size=int(.45*SR))*np.exp(-np.arange(int(.45*SR))/SR*13); ir=bp(ir,300,5200); ir/=np.sqrt((ir**2).sum()); V=V+fftconvolve(V,ir)[:N]*.07
L=np.zeros((N,2)); M_=np.zeros((N,2))
def add(x,at,g,pan=0.,B=None):
    B=L if B is None else B; i=int(at*SR)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: B[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.41; B[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.41
NN=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def bank(pat,cut,off): return {NN[k[0]]+12*(int(k[1:])+1)+off:p for p in glob.glob(pat) for k in [cut(os.path.basename(p))]}
HARP=bank(V2+'Harp/*.wav',lambda b:b.split('_')[1],0); PIZ=[bank(V2+f'Cello Section/pizzT/*v1_RR{i}.wav',lambda b:b.split('_')[1],12) for i in(1,2)]; CEL=bank(V2+'Cello Section/susvib/*v1_1.wav',lambda b:b.split('_')[1],12); VIO=bank(V2+'Viola Section/susvib/*v1_1.wav',lambda b:b.split('_')[2],12); GLK=bank(VC+'Idiophones/Struck Idiophones/Glockenspiel/glock_soft*.wav',lambda b:b.split('_')[2],12)
@functools.lru_cache(None)
def note(bk,m,d,fo=.3,fi=.002):
    b={'h':HARP,'p0':PIZ[0],'p1':PIZ[1],'c':CEL,'v':VIO,'g':GLK}[bk]; k=min(b,key=lambda q:abs(q-m)); r=2**((m-k)/12); x=L_(b[k]); on=np.argmax(np.abs(x)>.08*np.abs(x).max())/SR; on=max(0,on-.004) if bk not in 'cv' else .03; return clip(b[k],on,min(d*r,len(x)/SR-on),r,fi,min(fo,d*.6))
def mel(a0,seq,g=.05,pan=.2,low=False):                             # a harp plays, a quiet glockenspiel doubles it an octave up: a music box
    for a,n in seq:
        h=rng.normal()*.006; v=1+.12*rng.normal(); p=pan*np.sin(a*4); add(note('h',n,2.4,1.2),a0+a+h,g*v,p,M_)
        if not low: add(note('g',n+12 if n<84 else n,2.0,1.0),a0+a+h,g*.24*v,p,M_)
PAD=float(os.environ.get('PAD','.5'))
def pad(ns,a,b,g=.05,fc=2500,trem=False):                           # held strings
    d=b-a
    for n,gg in ns:
        x=note('c' if n<56 else 'v',n,min(d,7.5),.7,.45); add(lp(x,fc),a,g*gg*PAD,(.25 if n<56 else -.25),M_)
pz=lambda n,at,g,pan=0.: add(note('p%d'%(int(at*7)%2),n,1.4,.5),at,g,pan,M_)
# the street outside, and the shop clock: one real tick, louder when nobody breathes
st_=L_(F+'ambience/city-traffic.mp3'); st_=np.tile(st_,3)[:N]; add(lp(st_/np.sqrt((st_**2).mean()),420)*np.clip(t/.3,0,1),0,.010,.3)
black=S('fri',ST['fri'][1]-.12); ck=L_(R+'wall-clock.mp3'); ek=np.sqrt(np.convolve(ck*ck,np.ones(240)/240,'same')); pk=[]
for i in np.argsort(-ek):
    if all(abs(i-j)>.3*SR for j in pk): pk.append(i)
    if len(pk)==3: break
TK=[clip(R+'wall-clock.mp3',max(0,i/SR-.012),.13) for i in pk if ek[i]>.25*ek.max()]
for k in range(int(D)+1):
    for o,g in((.18,1.),(.68,.72)):
        a=k+o
        if a>black: continue
        n_=act1.where(a)[0]; b=.085 if n_ in('idid','door','box','tmrw','fri') else .050 if n_ in('sneak','look','who','not2') else .026; add(TK[(2*k+(g<1))%len(TK)],a,b*g,.55)
CL=lambda a,d,r=1.:hp(clip(R+'cloth.mp3',a,d,r,.02,.08),300)
SF=lambda i,r=1.:clip(F+f'impact/soft-{i}.mp3',rate=r); WD=lambda i,r=1.:clip(F+f'footstep/wood-{i}.mp3',rate=r); ML=lambda i,r=1.:clip(F+f'impact/metal-light-{i}.mp3',rate=r); CP=lambda i,r=1.:clip(F+f'footstep/carpet-{i}.mp3',rate=r); DR=lambda k:clip(VC+f'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_{k}.wav',0,3.,1.,.001,1.5)
# 1 a tiny waltz while he asks (D major), then minor when she says don't
W=[(0,74),(.32,78),(.64,81),(.96,78),(1.28,76),(1.60,79),(1.92,83),(2.24,79),(2.56,74),(2.88,78),(3.20,81),(3.52,86),(3.84,85),(4.16,81),(4.48,78),(4.80,81),(5.12,86),(5.44,83),(5.76,79),(6.08,76),(6.40,74),(6.72,81)]
e1=S('hug'); mel(0,[q for q in W if q[0]<e1-.1]); mel(0,[(a,n) for a,n in((0,50),(.96,57),(1.92,55),(2.88,50),(3.84,57),(4.8,55),(5.76,57),(6.72,50)) if a<e1],.045,-.2,True)
mel(e1,((.25,74),(.62,78),(.98,81),(1.5,79),(2.1,77),(2.7,74),(3.35,70),(3.9,69),(4.5,65)),.047); pad(((50,.5),(57,.4),(62,.3)),e1,e1+1.9); pad(((50,.5),(53,.4),(58,.35),(38,.6)),e1+1.5,S('tell')+.2)
add(CL(.05,.45),.75,.030,-.3); add(CL(.25,.5,.9),S('grew')+.35,.035,.1); add(CL(.05,.55,.8),e1+.25,.045,-.1); add(SF(2,.9),e1+.75,.05,-.1)
# 2 Sarge blurts, the shelves say shh, a light upstairs
a=S('tell'); wt=[l for l in act1.LINES if l[1]=='s_tell'][0][2]; rt=VC+'Idiophones/Struck Idiophones/Ratchet/'
add(clip(rt+'Ratchet1_Crank_rr1_Mid.wav',0,.40),a+.01,.060,-.4); add(clip(F+'impact/bell-2.mp3',0,1.5,1.35),wt,.060,-.3); add(hp(clip(VC+'Idiophones/Struck Idiophones/Flexatone/flexatone_fast.wav',0,.9),400),wt+.08,.028,-.3)
for k,i in((.12,1),(.62,4),(.95,3)): add(ML(i),wt+k,.055,-.3)
s=S('shh'); hs_=L_(R+'sizzle.mp3'); q=rd('/home/user/out/vo1/b_turn.wav'); f_=np.fft.rfftfreq(1024,1/SR)     # four shushes: a recorded hiss of steady air, coloured like the "sh" when Barley says "She"
W_=[np.abs(np.fft.rfft(q[k:k+1024]*np.hanning(1024)))**2 for k in range(0,int(.6*SR),256)]; z=[(w[(f_>2000)&(f_<8000)].sum()/(w[f_<900].sum()+1e-9))*min(1,w.sum()/max(x.sum() for x in W_)*8) for w in W_]; k=int(np.argmax(z)); sh=np.sqrt(np.mean(W_[max(0,k-3):k+4],0)); sh=np.convolve(sh,np.ones(9)/9,'same'); sh/=sh.max(); print('sh centre',round((f_*sh**2).sum()/(sh**2).sum()),'at',k*256/SR)
for i,(o,pn,r) in enumerate(((.10,-.5,.84),(.155,.5,1.02),(.21,.4,.94),(.265,-.4,1.14))):
    a0=int((17.5+.45*i)*SR); g=hs_[a0:a0+int(.85*SR)]; f2,_,Z=stft(g,SR,nperseg=1024); sp=np.abs(Z).mean(1); sp=np.convolve(sp,np.ones(9)/9,'same')+1e-9; _,y=istft(Z*(np.interp(f2/r,f_,sh)/sp)[:,None],SR,nperseg=1024); n=int((.74-.05*i)*SR); y=y[:n]; q_=np.arange(len(y))/SR; y*=np.minimum(1,q_/.06)**.8*np.clip((q_[-1]-q_)/.34,0,1)**1.4*(1-.25*np.minimum(1,q_/.5)); y/=np.sqrt(np.convolve(y*y,np.ones(2400)/2400,'same').max()); add(y,s+o,.075,pn); add(CP(1+i%3),s+o-.04,.09,pn)
c=s+1.02; add(clip(F+'foley/latch.mp3',.03,.25),c,.16,.6); add(lp(clip(F+'foley/creak-1.mp3',.15,.5),900),c+.14,.05,.5)
for o,i in((.18,1),(.40,4)): add(lp(WD(i,.75),380),c+o,.20,.5)                 # a floorboard overhead
# 3 Friday
a=S('lean'); f=S('friday'); pad(((38,.7),(45,.4),(50,.35),(53,.3)),a+.3,f+.4,.055,1500); mel(a,((1.0,62),(1.9,65),(2.8,62),(3.7,58)),.040,-.2); add(CL(.05,.6,.8),a+.15,.035,-.4); add(DR('mf1'),f+.03,.30); pad(((38,.7),(39,.35),(45,.4),(51,.3)),f,S('bed')+.4,.075,1400); add(lp(clip(R+'breeze.mp3',0,1.9,1.,.6,.9),1200),f,.022)
# 4 bed
a=S('bed'); mel(a,((.3,74),(.75,70),(1.2,69),(1.9,65),(2.4,62),(2.95,57)),.045); pad(((50,.4),(53,.35),(57,.3)),a+.2,S('sneak')+.2,.045)
for o in(.5,1.05): add(CL(.1,.30,1.1),a+o,.030,-.2)
add(clip(rt+'Ratchet2_Slow_rr1_Mid.wav',0,.7,.8),a+ST['bed'][1]-.78,.018,-.5); add(clip(F+'foley/latch.mp3',.03,.25,.9),a+ST['bed'][1]-.75,.06,.4)
# 5 tiptoe: plucked cellos on his steps, and the mirror's handle scraping
a,d=ST['sneak']; stp=1/act1.WK
for k in range(int(d/stp)+1):
    for h,n in((0,(50,53,57,53)[k%4]),(.5,(62,65,69,65)[k%4])): pz(n,a+(k+h)*stp,.075,-.2)
    add(lp(CP(1+k%3,.9),2200),a+k*stp+.02,.13,-.2); add(lp(CP(1+(k+1)%3,1.),2200),a+(k+.5)*stp+.02,.11,-.1); add(lp(WD(1+k%5,.9),600),a+k*stp+.02,.06,-.2)
x=clip(R+'grind.mp3',.15,1.3,1.25,.08,.2); [add(hp(x,900),a+o,.020,-.4) for o in np.arange(.02,d-1.0,.85)]
a=S('look'); [pz(n,a+o,.065,-.1) for o,n in((.05,57),(.65,60),(1.3,62),(1.95,65),(2.45,69))]; add(clip(F+'impact/glass-2.mp3',0,.4,.9),a+.72,.045,-.3); add(WD(3,.9),a+.70,.06,-.3); add(CL(.1,.35),a+ST['look'][1]-.80,.035); add(clip(R+'paper.mp3',.12,.5),a+ST['look'][1]-.62,.035,.1)
# 6 the puzzle: three notes up, then the same three turned round
def letters(f,seq,ns):
    at=[l for l in act1.LINES if l[1]==f][0][2]
    for o,n in zip(seq,ns): add(note('g',n+12,2.,1.),at+o,.040,.1,M_); add(note('h',n,2.,1.),at+o,.055,.2,M_)
letters('b_t',(.0,.98,1.72),(69,74,77)); pad(((50,.4),(57,.3)),S('ton1'),S('ton2')+.3,.036); add(clip(R+'paper.mp3',.10,.8,.9),S('ton1')+.05,.040,.1)
b=[l for l in act1.LINES if l[1]=='b_ton'][0][2]; pz(45,b+.02,.10); pz(38,b+1.55,.13); add(clip(F+'foley/creak-3.mp3',.04,.28,1.15),S('ton2',ST['ton2'][1]-.62),.022,.1); add(CL(.1,.4),S('ton2')+.1,.03)
a=S('other'); pad(((45,.4),(52,.3)),a,S('not1')+.2,.036,1300); add(CL(.05,.6,.75),a+.05,.030,-.5)
letters('b_n',(.0,.76),(77,74)); letters('b_not',(.0,),(69,)); add(clip(R+'paper.mp3',.10,.7,.95),S('not1')+.05,.040,.1); x=[l for l in act1.LINES if l[1]=='b_not'][0]; n0=x[2]+x[4]-.55; add(DR('mf1'),n0,.27); pad(((38,.7),(45,.4),(53,.4),(56,.25)),n0-.3,S('what')+.9,.066,1600)
# 7 the trunk covers the glass; the question
a=S('what'); c=a+ST['what'][1]-.95; add(CL(.02,.55,.7),c-.10,.11,.2); add(SF(1,.8),c+.32,.20); add(clip(F+'impact/glass-1.mp3',0,.3,.8),c+.33,.045)
hb=L_(R+'heartbeat-slow.mp3'); eh=np.sqrt(np.convolve(hb*hb,np.ones(960)/960,'same')); i0=int(eh.argmax()); H_=clip(R+'heartbeat-slow.mp3',max(0,i0/SR-.10),.62,1.,.03,.15)
for o in np.arange(S('who')+.1,S('door')-.1,.86): add(lp(H_,260),o,.15)
a=S('idid'); at=[l for l in act1.LINES if l[1]=='n_did'][0]; mel(at[2]+at[4]+.12,((0,74),(.42,70),(.84,65),(1.3,62)),.052); pad(((46,.5),(50,.4),(53,.4),(58,.3)),at[2]+at[4]-.15,S('door')+.05,.072); add(CL(.05,.5,.8),a+.5,.03,.2)
# 8 the back door: latch, creak, steps, the box
a=S('door'); add(clip(F+'foley/door-open-1.mp3',.03,.6),a+.0,.20,.7); add(clip(R+'door-creak.mp3',.45,1.5,1.15,.08,.35),a+.16,.085,.7)
for o,p,i in((.44,-.2,1),(.52,.2,3),(.60,-.4,5)): add(SF(i,1.15),a+o,.085,p)     # everyone drops into place
def step(at,g,p,i): add(WD(1+i%5,.78),at,g,p); add(lp(SF(1+i%5,.8),500),at,g*.6,p); add(CP(1+i%3,.9),at+.085,g*.22,p)
for i,o in enumerate((.85,1.38,1.90,2.42)): step(a+o,.15+.05*i,.75-.18*i,i)
add(lp(clip(F+'foley/creak-2.mp3',.45,.36),1800),a+1.95,.045,.3)
b=S('box'); th=b+.62; add(CL(.05,.5,.8),b+.18,.05,.4); add(clip(F+'impact/wood-heavy-2.mp3',0,.31,.7),th,.28,.2); add(SF(4,.7),th,.26,.2); add(DR('mp1'),th,.12,.2); [add(clip(R+'paper.mp3',.15,.2,.8),th+o,.05,.4) for o in(.04,.13)]
for i,o in enumerate((.95,1.45)): step(b+.62+o,.16,.5,i+1)
pad(((38,.7),(39,.45),(45,.3)),S('door')+.3,S('door')+6.9,.055,1100); pad(((38,.7),(39,.45),(45,.3)),S('door')+6.3,black+.05,.055,1100)
x=[l for l in act1.LINES if l[1]=='s_fri'][0][2]+.92; add(clip(rt+'Ratchet1_Slow_rr1_Mid.wav',0,.35),x,.022,-.3)
add(DR('f'),black-.02,.50); pad(((26+12,.8),),black-.02,black+1.5,.05,700); mel(black+.35,((0,81),(.28,86)),.060,.2); mel(black+.35,((0,57),),.045,.2,True)
L=L*1.25+M_*float(os.environ.get('MUS','1.35')); rv=np.stack([fftconvolve(L[:,k],np.roll(ir,k*41))[:N] for k in(0,1)],1); L=L+rv*.22
ev=lp(np.abs(V),7); ev=np.clip(ev/ev.max()*1.8,0,1); L*=(1-.45*ev)[:,None]; M=L*1.35+np.stack([V,V],1)*1.75; M*=np.clip((D-t)/.25,0,1)[:,None]; M=np.tanh(M*1.2)/1.2; M*=.86/np.abs(M).max()
def save(p,M): o=wave.open(p,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(M,-1,1)*32767).astype('<i2').tobytes())
save('/home/user/out/mix2.wav',M); save('/home/user/out/bed2.wav',L*1.6); open('/home/user/out/used.txt','w').write('\n'.join(sorted(used)))
for n,(a,d) in ST.items():
    i,j=int(a*SR),int((a+d)*SR); q=lambda x:20*np.log10(np.sqrt((x[i:j]**2).mean())+1e-6); print(n.ljust(7),'bed',round(q(L*1.35),1),'voice',round(q(V*1.75),1),end=' | ')
print('ok')
