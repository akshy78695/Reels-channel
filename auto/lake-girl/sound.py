"""Voice, water, evening insects, anklet bells on every step, a soft drone and a few plucked notes. All made here except the voice."""
import numpy as np, wave
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR=48000; D=10.0; N=int(SR*D); t=np.arange(N)/SR; rng=np.random.default_rng(4)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
w=wave.open('/home/user/lkrepo/auto/lake-girl/voice/out/b.wav'); v=np.frombuffer(w.readframes(-1),np.int16).astype(float)/32768; v=resample_poly(v,SR,w.getframerate()); v=sosfilt(butter(2,70,'high',fs=SR,output='sos'),v); v/=np.abs(v).max()
V=np.zeros(N); i=int(2.0*SR); V[i:i+len(v)]=v[:N-i]
ir=rng.normal(size=int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR*6.5); ir=bp(ir,250,5200); ir/=np.sqrt((ir**2).sum()); V2=V+fftconvolve(V,ir)[:N]*.10
L=np.zeros((N,2))
def add(x,at,g,pan=0.):
    i=int(at*SR); n=min(len(x),N-i); 
    if n>0: L[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4); L[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)
# water lapping
for ch,sd in((0,1),(1,2)):
    r=np.random.default_rng(sd); n=bp(r.normal(size=N),260,1500); e=.45+.35*np.sin(2*np.pi*t*.31+sd)+.25*np.sin(2*np.pi*t*.73+sd*2); L[:,ch]+=n*np.clip(e,.05,2)*.020; 
    for k in range(26): c=r.random()*D; f=r.uniform(420,1100); q=np.arange(int(.07*SR))/SR; b=np.sin(2*np.pi*(f*q+f*3.0*q*q))*np.exp(-q*55)*r.uniform(.004,.014); i=int(c*SR); m=min(len(b),N-i); L[i:i+m,ch]+=b[:m]
# crickets far off
for f,p,pan in((4300,.0,-.7),(4750,.37,.6)): 
    e=(np.sin(2*np.pi*t*17+p)>.0)*((t*.9+p)%1<.45); add(np.sin(2*np.pi*f*t)*lp(e.astype(float),60),0,.0035,pan)
# anklet bells: heel strikes at k*T/2
T=1.10; 
for k in range(1,14):
    at=k*T/2-.34
    if at>5.65 or at<0: continue
    q=np.arange(int(.45*SR))/SR; b=np.zeros(len(q))
    for m in range(16): d=abs(rng.normal())*.035; f=rng.choice([5200,6100,6900,7800,8600])*rng.uniform(.97,1.03); j=int(d*SR); z=q[:len(q)-j]; b[j:]+=np.sin(2*np.pi*f*z)*np.exp(-z*rng.uniform(22,48))*rng.uniform(.3,1)
    add(b,at,.0085*(1.15 if k%2 else .9),.12 if k%2 else -.12); th=lp(rng.normal(size=int(.09*SR))*np.exp(-np.arange(int(.09*SR))/SR*60),420); add(th/np.abs(th).max(),at-.005,.030)
# drone (Sa Pa Sa) and santoor-like notes
S0=138.6; dr=np.zeros(N)
for f,g in((S0/2,.55),(S0*.75,.40),(S0,.5),(S0*1.003,.35),(S0*1.5,.16)):
    for h in range(1,7): dr+=g/h**1.5*np.sin(2*np.pi*f*h*t+h*1.7)*(1+.25*np.sin(2*np.pi*t*(.11+.04*h)+h))
env=np.clip(t/1.2,0,1)*np.clip((D-t)/.9,0,1); dr=lp(dr,900)*env; add(dr/np.abs(dr).max(),0,.050)
def pluck(f,dur=2.4):
    q=np.arange(int(dur*SR))/SR; x=np.zeros(len(q))
    for h,g in((1,1),(2,.55),(3,.34),(4,.2),(5.02,.12),(6.05,.08)):
        for det in(-.0012,.0009): x+=g*.5*np.sin(2*np.pi*f*h*(1+det)*q)*np.exp(-q*(1.5+.9*h))
    x[:int(.002*SR)]*=np.linspace(0,1,int(.002*SR)); return x
s=lambda n:S0*2*2**(n/12)
for at,n,g in((.10,7,.9),(.42,11,.7),(.74,12,.9),(1.25,16,.8),(1.62,14,.6),(3.2,7,.35),(4.3,4,.35),(5.32,2,.5),(6.45,1,.55),(6.80,0,.5),(8.75,12,.7),(9.02,13,.75),(9.35,7,.6)): add(pluck(s(n)),at,.050*g,.35*np.sin(at*3))
# a low breath of sound under "ek sau ek"
q=np.arange(int(3.2*SR))/SR; sw=np.sin(2*np.pi*(52+6*q/3.2)*q)*np.sin(np.pi*np.clip(q/3.2,0,1))**2; add(sw,6.5,.10)
rv=np.stack([fftconvolve(L[:,c],np.roll(ir,c*37))[:N] for c in(0,1)],1); L=L+rv*.22
# the voice sits on top; the bed ducks under it
ev=lp(np.abs(V),8); ev=np.clip(ev/ev.max()*1.8,0,1); L*=(1-.45*ev)[:,None]; M=L*1.25+np.stack([V2,V2],1)*.62; M*=np.clip((D-t)/.12,0,1)[:,None]; M=np.tanh(M*1.15)/1.15; M*=.86/np.abs(M).max()
o=wave.open('/home/user/out/mix.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M*32767).astype('<i2').tobytes()); print('ok',np.abs(M).max())
