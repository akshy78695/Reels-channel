"""Voices, night camp, the mountain's rumble, the slip, the leaf, a drone and a few plucked notes. All made here except the voices."""
import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; D=10.0; N=int(SR*D); t=np.arange(N)/SR; rng=np.random.default_rng(4)
bp=lambda x,a,b,o=2: sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a,o=2: sosfilt(butter(o,a,'low',fs=SR,output='sos'),x); hp=lambda x,a,o=2: sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(-1),np.int16)/32768.
VO=np.zeros(N); VH=np.zeros(N); rms=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean())
for p,at,b,g in(('v0',.35,VO,.92),('v1',4.0,VH,1.),('v2',5.25,VH,1.),('v3',8.02,VH,1.)):
    v=hp(rd(f'/home/user/out/{p}.wav'),75); v*=.16/rms(v)*g; i=int(at*SR); n=min(len(v),N-i); b[i:i+n]+=v[:n]
ir=rng.normal(size=int(.7*SR))*np.exp(-np.arange(int(.7*SR))/SR*8); ir=bp(ir,250,4800); ir/=np.sqrt((ir**2).sum()); V=VO*.95+fftconvolve(VO,ir)[:N]*.16+VH+fftconvolve(VH,ir)[:N]*.06
L=np.zeros((N,2))
def add(x,at,g,pan=0.):
    i=int(at*SR); n=min(len(x),N-i); 
    if n>0: L[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.41; L[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.41
for f,p,pan in((4200,.0,-.7),(4650,.37,.6),(3900,.6,.1)): e=(np.sin(2*np.pi*t*16+p)>0)*((t*.85+p)%1<.45); add(np.sin(2*np.pi*f*t)*lp(e.astype(float),60),0,.0032,pan)
fire=np.zeros(N); 
for k in range(150): i=int(rng.random()*N); q=np.arange(int(.012*SR))/SR; b=rng.normal(size=len(q))*np.exp(-q*rng.uniform(250,900))*rng.uniform(.1,1)**2; n=min(len(b),N-i); fire[i:i+n]+=b[:n]
add(bp(fire,900,7000),0,.10,-.5); add(lp(rng.normal(size=N),320)*(.8+.3*np.sin(t*7)),0,.018,-.3)
wind=bp(rng.normal(size=N),160,700)*(.55+.45*np.sin(2*np.pi*t*.17+1)); add(wind,0,.020,.3)
# the weight of the mountain, and its first big moment
rum=lp(rng.normal(size=N),70,3); rum/=np.abs(rum).max(); add(rum*np.interp(t,[0,.15,1.4,3.3,3.5,10],[1,.95,.45,.4,.22,.20]),0,.24)
q=np.arange(int(2.2*SR))/SR; add(np.sin(2*np.pi*(46+26*np.exp(-q*9))*q)*np.exp(-q*2.3),.02,.34)
for k in range(14): f=rng.choice([1567.98,1760,2093,2349.3,2637,3136]); q=np.arange(int(1.6*SR))/SR; add(np.sin(2*np.pi*f*q)*np.exp(-q*rng.uniform(3,6)),.15+k*.11+rng.random()*.06,.010,rng.uniform(-.8,.8))
# the slip: a groan of rock and falling pebbles
q=np.arange(int(.75*SR))/SR; gr=bp(rng.normal(size=len(q)),90,420)*np.exp(-q*4.5)*(1+.8*np.sin(2*np.pi*23*q)); add(gr/np.abs(gr).max(),5.94,.30)
for k in range(26): at=6.0+rng.exponential(.28); q=np.arange(int(.03*SR))/SR; b=np.sin(2*np.pi*rng.uniform(900,2600)*q)*np.exp(-q*rng.uniform(120,260)); add(b,at,.030*rng.uniform(.3,1),rng.uniform(-.7,.5))
# the leaf: a soft falling shimmer, then a tiny ting on his nose
q=np.arange(int(1.13*SR))/SR; sh=np.sin(2*np.pi*(2300*q-560*q*q+14*np.sin(2*np.pi*3*q)))*(.5+.5*np.sin(2*np.pi*11*q))*np.sin(np.pi*q/1.13)**1.3; add(sh,6.05,.020,.1); add(hp(rng.normal(size=len(q)),5200)*np.sin(np.pi*q/1.13)**2,6.05,.004)
q=np.arange(int(1.1*SR))/SR; add(sum(g*np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,g,d in((1661,1,5),(3322,.4,8),(4983,.18,12))),7.17,.060)
# drone and plucked notes
S0=146.8; dr=np.zeros(N)
for f,g in((S0/2,.55),(S0*.75,.40),(S0,.5),(S0*1.003,.35),(S0*1.5,.14)):
    for h in range(1,7): dr+=g/h**1.5*np.sin(2*np.pi*f*h*t+h*1.7)*(1+.25*np.sin(2*np.pi*t*(.11+.04*h)+h))
dr=lp(dr,900)*np.clip(t/.8,0,1)*np.clip((D-t)/.7,0,1); add(dr/np.abs(dr).max(),0,.055)
def pluck(f,dur=2.2):
    q=np.arange(int(dur*SR))/SR; x=np.zeros(len(q))
    for h,g in((1,1),(2,.55),(3,.34),(4,.2),(5.02,.12),(6.05,.08)):
        for det in(-.0012,.0009): x+=g*.5*np.sin(2*np.pi*f*h*(1+det)*q)*np.exp(-q*(1.9+1.0*h))
    x[:int(.002*SR)]*=np.linspace(0,1,int(.002*SR)); return x
s=lambda n:S0*2*2**(n/12)
for at,n,g in((3.36,7,.5),(3.62,4,.5),(4.98,2,.35),(5.72,0,.5),(7.40,7,.4),(7.62,6,.45),(9.12,4,.75),(9.27,7,.7),(9.42,12,.95)): add(pluck(s(n)),at,.060*g,.35*np.sin(at*3))
for at,g in((9.12,.6),(9.42,1.)): q=np.arange(int(.35*SR))/SR; add(np.sin(2*np.pi*(150+70*np.exp(-q*30))*q)*np.exp(-q*13),at,.12*g)
rv=np.stack([fftconvolve(L[:,c],np.roll(ir,c*37))[:N] for c in(0,1)],1); L=L+rv*.18
ev=lp(np.abs(V),8); ev=np.clip(ev/ev.max()*1.8,0,1); L*=(1-.42*ev)[:,None]; M=L*1.05+np.stack([V,V],1)*1.75; M*=np.clip((D-t)/.10,0,1)[:,None]; M=np.tanh(M*1.25)/1.25; M*=.86/np.abs(M).max()
o=wave.open('/home/user/out/mix.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M*32767).astype('<i2').tobytes()); print('ok',np.abs(M).max())
