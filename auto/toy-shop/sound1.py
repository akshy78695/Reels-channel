"""Part 1 sound: the voices plus a hand-made track (music box, clock, tin, paper, footsteps, box). All made here except the voices."""
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0,'/home/user/ts'); import act1
END=1.6; SR=48000; D=act1.DUR+END; N=int(SR*D); t=np.arange(N)/SR; rng=np.random.default_rng(6); ST=act1.ST; S=lambda n,o=0.:ST[n][0]+o
bp=lambda x,a,b,o=2: sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a,o=2: sosfilt(butter(o,a,'low',fs=SR,output='sos'),x); hp=lambda x,a,o=2: sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
rd=lambda p:(lambda w:np.frombuffer(w.readframes(-1),np.int16)/32768.)(wave.open(p)); rms=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean())
V=np.zeros(N); GAIN=dict(b_turn=.80,b_dont=.85,b_tmrw=.78,b_bad=.86,s_tell=1.12,s_fri=.80,c_fri=1.05,n_did=.95,b_what=1.)
for w,f,at,sh,d in act1.LINES:
    v=rd('/home/user/out/vo1/'+f+'.wav'); v=hp(v,95 if w=='b' else 70)
    if w=='s':                                       # a tin chest: short metal resonances, and a small speaker's band
        q=np.arange(int(.05*SR))/SR; r=sum(g*np.sin(2*np.pi*fr*q)*np.exp(-q*dd) for fr,g,dd in((410,1,70),(930,.8,90),(1720,.6,120),(2650,.35,150))); r/=np.sqrt((r**2).sum()); k=.42 if f=='s_tell' else .25; v=v*(1-k*.5)+bp(fftconvolve(v,r)[:len(v)],250,4800)*k; v=np.tanh(v/np.abs(v).max()*(2.2 if f=='s_tell' else 1.2))*.6
    v=v*.17/rms(v)*GAIN.get(f,1.); i=int(at*SR); n=min(len(v),N-i); V[i:i+n]+=v[:n]
ir=rng.normal(size=int(.45*SR))*np.exp(-np.arange(int(.45*SR))/SR*13); ir=bp(ir,300,5200); ir/=np.sqrt((ir**2).sum()); V=V+fftconvolve(V,ir)[:N]*.07
L=np.zeros((N,2)); M_=np.zeros((N,2))
def add(x,at,g,pan=0.,B=None):
    B=L if B is None else B; i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: B[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.41; B[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.41
Q=lambda d:np.arange(int(d*SR))/SR; nz=lambda n:rng.normal(size=n); nt=lambda n:440*2**((n-69)/12)
add(lp(nz(N),240),0,.016); add(bp(nz(N),500,1800)*(.6+.4*np.sin(t*.8)),0,.0035,.4)
black=S('fri',ST['fri'][1]-.12)
for k in range(int(D)+1):                                                                                        # the shop clock; louder when nobody breathes
    for o,g in((.18,1.),(.68,.72)):
        a=k+o; 
        if a>black: continue
        n_=act1.where(a)[0]; b=.075 if n_ in('idid','door','box','tmrw','fri') else .045 if n_ in('sneak','look','who','not2') else .024; q=Q(.05); add((np.sin(2*np.pi*(2300 if g==1. else 1850)*q)+.6*bp(nz(len(q)),1500,6000))*np.exp(-q*150),a,b*g,.55)
def cel(f,d=1.8): q=Q(d); return sum(g*np.sin(2*np.pi*f*h*q)*np.exp(-q*(2.4+1.7*h)) for h,g in((1,1.),(2.0,.30),(4.02,.16),(6.7,.05)))*np.minimum(1,q/.002)
def pz(f,d=.7): q=Q(d); return sum(np.sin(2*np.pi*f*h*q)*np.exp(-q*(7+3.5*h))/h**1.3 for h in(1,2,3,4,5))*np.minimum(1,q/.003)   # plucked string
def mel(a0,seq,g=.034,pan=.2,f=cel,d=1.8): [add(f(nt(n),d),a0+a,g,pan*np.sin(a*4),M_) for a,n in seq]
def pad(ns,a,b,g=.042,fc=900,trem=0.):
    x=np.zeros(N); e=np.clip((t-a)/.7,0,1)*np.clip((b-t)/.6,0,1); i,j=max(0,int((a-.1)*SR)),min(N,int((b+.1)*SR)); T=t[i:j]
    for n,gg in ns:
        for h in range(1,6): x[i:j]+=gg/h**1.7*np.sin(2*np.pi*nt(n)*h*(1+.0009*np.sin(T*5+h))*T+h)
    x[i:j]*=e[i:j]*(1-trem*.5*(1+np.sin(T*2*np.pi*6.5))); y=x.copy(); y[i:j]=lp(x[i:j],fc)/3; add(y,0,g,0,M_)
# 1 a tiny waltz while he asks (D major) -> it turns minor when she says don't
W=[(0,74),(.32,78),(.64,81),(.96,78),(1.28,76),(1.60,79),(1.92,83),(2.24,79),(2.56,74),(2.88,78),(3.20,81),(3.52,86),(3.84,85),(4.16,81),(4.48,78),(4.80,81),(5.12,86),(5.44,83),(5.76,79),(6.08,76),(6.40,74),(6.72,81)]
e1=S('hug'); mel(0,[q for q in W if q[0]<e1-.1]); mel(0,[(a,n) for a,n in((0,50),(.96,57),(1.92,55),(2.88,50),(3.84,57),(4.8,55),(5.76,57),(6.72,50)) if a<e1],.035,-.2)
mel(e1,((.25,74),(.62,78),(.98,81),(1.5,79),(2.1,77),(2.7,74),(3.35,70),(3.9,69),(4.5,65)),.032); pad(((50,.5),(57,.4),(62,.3)),e1,e1+1.8); pad(((50,.5),(53,.4),(58,.35),(38,.6)),e1+1.5,S('tell')+.15)
# 2 Sarge blurts, the shelves say shh, a light upstairs
a=S('tell'); wt=[l for l in act1.LINES if l[1]=='s_tell'][0][2]
for k in range(10): q=Q(.02); add(bp(nz(len(q)),1800,7000)*np.exp(-q*320),a+k*.022,.09,-.4)
q=Q(1.1); add(sum(g*np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,g,d in((2093,1,5),(2093*2.76,.45,9),(2093*5.4,.2,15))),wt,.075,-.3); q=Q(.75); add(np.sin(2*np.pi*(190*q+38*np.sin(2*np.pi*15*q)*np.exp(-q*4)/8))*np.exp(-q*5.2),wt+.10,.07,-.3)
for k in(.12,.62,.95): q=Q(.12); add((bp(nz(len(q)),700,3200)+np.sin(2*np.pi*910*q))*np.exp(-q*42),wt+k,.045,-.3)
s=S('shh')
for i,(o,pn,fc) in enumerate(((.10,-.5,2600),(.155,.5,3300),(.21,.4,3000),(.265,-.4,3700))): q=Q(.78-.05*i); e=np.minimum(1,q/.05)*np.clip((q[-1]-q)/.25,0,1); add(bp(nz(len(q)),fc,min(fc*2.6,11000))*e*(1+.12*np.sin(q*70+i)),s+o,.085,pn); q=Q(.12); add(lp(nz(len(q)),700)*np.exp(-q*40),s+o-.04,.10,pn)
c=s+1.02; q=Q(.03); add(bp(nz(len(q)),1200,6000)*np.exp(-q*220)+np.sin(2*np.pi*320*q)*np.exp(-q*160),c,.30,.6); add(bp(nz(len(q)),900,4000)*np.exp(-q*260),c+.055,.16,.6); q=Q(1.0); add(sum(np.sin(2*np.pi*f*q) for f in(60,120,180))*np.minimum(1,q/.02)*np.exp(-q*1.5),c,.018,.6)
for o in(.18,.40): q=Q(.2); add(np.sin(2*np.pi*(70+30*np.exp(-q*40))*q)*np.exp(-q*22)+.2*lp(nz(len(q)),500)*np.exp(-q*30),c+o,.11,.5)   # a floorboard overhead
# 3 Friday
a=S('lean'); f=S('friday'); pad(((38,.6),(45,.4),(50,.35),(53,.3)),a+.3,f+.4,.040,600); mel(a,((1.0,62),(1.9,65),(2.8,62),(3.7,58)),.026,-.2); q=Q(1.9); add(np.sin(2*np.pi*(41+26*np.exp(-q*9))*q)*np.exp(-q*2.0),f+.05,.26); pad(((38,.6),(39,.35),(45,.4),(51,.3)),f,S('bed')+.4,.060,700,.35); add(bp(nz(len(q)),200,1400)*np.sin(np.pi*np.clip(q/1.9,0,1))**2*.5,f,.04)
# 4 bed
a=S('bed'); mel(a,((.3,74),(.75,70),(1.2,69),(1.9,65),(2.4,62),(2.95,57)),.030); pad(((50,.4),(53,.35),(57,.3)),a+.2,S('sneak')+.2,.034); q=Q(.16)
for o in(.5,1.05): add(hp(nz(len(q)),2600)*np.exp(-((q-.05)/.035)**2),a+o,.018,-.2)
q=Q(.6); add(np.interp(q,[0,.6],[260,70])*0+np.sin(2*np.pi*np.cumsum(np.interp(q,[0,.6],[240,80]))/SR)*np.exp(-q*3)*.5,a+ST['bed'][1]-.72,.030,-.5)
# 5 tiptoe: plucked strings on his steps, and the mirror's handle scraping
a,d=ST['sneak']; stp=1/act1.WK
for k in range(int(d/stp)+1):
    for h,n in((0,(50,53,57,53)[k%4]),(.5,(62,65,69,65)[k%4])): add(pz(nt(n)),a+(k+h)*stp,.075,-.2,M_)
    q=Q(.10); add(lp(nz(len(q)),420)*np.exp(-q*45)+.8*np.sin(2*np.pi*92*q)*np.exp(-q*50),a+k*stp+.02,.12,-.2); add(lp(nz(len(q)),420)*np.exp(-q*45)+.8*np.sin(2*np.pi*84*q)*np.exp(-q*50),a+(k+.5)*stp+.02,.10,-.1)
q=Q(d-.1); add(bp(nz(len(q)),1500,3800)*(.35+.65*np.abs(np.sin(np.pi*q/stp*1.))**2)*np.clip((q[-1]-q)/.2,0,1),a,.013,-.4)
a=S('look'); [add(pz(nt(n)),a+o,.06,-.1,M_) for o,n in((.05,57),(.65,60),(1.3,62),(1.95,65),(2.45,69))]; q=Q(.5); add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*9) for f in(3100,4720,6350))/3,a+.72,.030,-.3); q=Q(.16); add(hp(nz(len(q)),2600)*np.exp(-((q-.05)/.035)**2),a+ST['look'][1]-.75,.028)
# 6 the puzzle: three notes up, then the same three turned round
def letters(f,seq,ns):
    at=[l for l in act1.LINES if l[1]==f][0][2]
    for o,n in zip(seq,ns): add(cel(nt(n),1.6),at+o,.055,.1,M_); add(cel(nt(n+12),1.0),at+o,.014,.3,M_)
letters('b_t',(.0,.98,1.72),(69,74,77)); pad(((50,.4),(57,.3)),S('ton1'),S('ton2')+.3,.028)
b=[l for l in act1.LINES if l[1]=='b_ton'][0][2]; add(pz(nt(45),1.),b+.02,.09,0,M_); add(pz(nt(38),1.2),b+1.55,.11,0,M_); q=Q(.5); add(np.sin(2*np.pi*np.cumsum(np.interp(q,[0,.5],[330,150]))/SR)*np.exp(-q*4)*(1+.3*np.sin(q*70)),S('ton2',ST['ton2'][1]-.62),.030,.1)
a=S('other'); pad(((45,.4),(52,.3)),a,S('not1')+.2,.026,500); q=Q(.3); add(hp(nz(len(q)),1800)*np.exp(-q*14)*.5,a+.1,.012,-.5)
letters('b_n',(.0,.76),(77,74)); letters('b_not',(.0,),(69,)); x=[l for l in act1.LINES if l[1]=='b_not'][0]; n0=x[2]+x[4]-.55; q=Q(2.6); add(np.sin(2*np.pi*(44+24*np.exp(-q*8))*q)*np.exp(-q*1.6),n0,.24); pad(((38,.6),(45,.4),(53,.4),(56,.25)),n0-.3,S('what')+.9,.050,800)
# 7 the trunk covers the glass; the question
a=S('what'); c=a+ST['what'][1]-.95; q=Q(.45); add(bp(nz(len(q)),260,1500)*np.sin(np.pi*np.clip(q/.45,0,1))**2,c-.05,.11,.2); q=Q(.2); add(np.sin(2*np.pi*(80+70*np.exp(-q*45))*q)*np.exp(-q*20)+.3*lp(nz(len(q)),900)*np.exp(-q*30),c+.32,.26); add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*18) for f in(3100,4720))/2,c+.33,.03)
for k,o in enumerate(np.arange(S('who')+.1,S('door')-.1,.86)): 
    for h,g in((0,1.),(.20,.7)): q=Q(.25); add(np.sin(2*np.pi*(46+22*np.exp(-q*35))*q)*np.exp(-q*15),o+h,.12*g)          # a small heart
a=S('idid'); at=[l for l in act1.LINES if l[1]=='n_did'][0]; mel(at[2]+at[4]+.12,((0,74),(.42,70),(.84,65),(1.3,62)),.036); pad(((46,.45),(50,.4),(53,.4),(58,.3)),at[2]+at[4]-.15,S('door')+.05,.055)
# 8 the back door: latch, creak, steps, the box
a=S('door'); q=Q(.05); add(bp(nz(len(q)),900,5000)*np.exp(-q*110)+np.sin(2*np.pi*640*q)*np.exp(-q*90),a+.02,.30,.7); add(bp(nz(len(q)),700,3000)*np.exp(-q*130),a+.11,.20,.7)
q=Q(1.15); fr=np.interp(q,[0,.3,.7,1.15],[210,330,260,420])*(1+.02*np.sin(q*31)); saw=2*((np.cumsum(fr)/SR)%1)-1; add(bp(saw,500,2600)*(.25+.75*np.abs(np.sin(q*17))**3)*np.sin(np.pi*np.clip(q/1.15,0,1))**.7,a+.16,.050,.7)
q=Q(.16); [add(lp(nz(len(q)),1100)*np.exp(-q*36),a+o,.10,p) for o,p in((.44,-.2),(.52,.2),(.60,-.4))]       # everyone drops into place
def step(at,g,p): q=Q(.28); add(np.sin(2*np.pi*(58+45*np.exp(-q*50))*q)*np.exp(-q*17)+.35*lp(nz(len(q)),1300)*np.exp(-q*60),at,g,p); q=Q(.05); add(bp(nz(len(q)),900,3500)*np.exp(-q*120),at+.085,g*.22,p)
for i,o in enumerate((.85,1.38,1.90,2.42)): step(a+o,.15+.05*i,.75-.18*i)
b=S('box'); th=b+.62; q=Q(.4); add(bp(nz(len(q)),300,2200)*np.sin(np.pi*np.clip(q/.4,0,1)),b+.22,.035,.4); q=Q(.4); add(np.sin(2*np.pi*(62+60*np.exp(-q*40))*q)*np.exp(-q*12)+.5*lp(nz(len(q)),900)*np.exp(-q*26),th,.36,.2); [add(bp(nz(int(.08*SR)),1500,6000)*np.exp(-Q(.08)*60),th+o,.05,.4) for o in(.05,.13)]
for o in(.95,1.45): step(b+.62+o,.16,.5)
pad(((38,.6),(39,.45),(45,.3)),S('door')+.3,black,.042,420,.5)
q=Q(.2); add(np.interp(q,[0,.2],[1,0])*np.sin(2*np.pi*np.cumsum(np.interp(q,[0,.2],[900,180]))/SR),[l for l in act1.LINES if l[1]=='s_fri'][0][2]+.92,.03,-.3)
q=Q(1.7); add(np.sin(2*np.pi*(38+40*np.exp(-q*10))*q)*np.exp(-q*2.4),black-.02,.42); mel(black+.35,((0,81),(.28,86)),.040,.2); mel(black+.35,((0,57),),.030,.2)
L=L*1.25+M_*2.4; rv=np.stack([fftconvolve(L[:,k],np.roll(ir,k*41))[:N] for k in(0,1)],1); L=L+rv*.22
ev=lp(np.abs(V),7); ev=np.clip(ev/ev.max()*1.8,0,1); L*=(1-.45*ev)[:,None]; M=L*1.35+np.stack([V,V],1)*1.75; M*=np.clip((D-t)/.25,0,1)[:,None]; M=np.tanh(M*1.2)/1.2; M*=.86/np.abs(M).max()
o=wave.open('/home/user/out/mix1.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M*32767).astype('<i2').tobytes()); print('ok',D,'peak M',np.abs(L).max())
