"""Voices plus a small hand-made soundtrack: shop clock, music box, Sarge's spring and bell, paper, the trunk's soft hug. All made here except the voices."""
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0,'/home/user/ts'); import lips
SR=48000; D=float(sys.argv[1]) if len(sys.argv)>1 else 11.333; N=int(SR*D); t=np.arange(N)/SR; rng=np.random.default_rng(6)
bp=lambda x,a,b,o=2: sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a,o=2: sosfilt(butter(o,a,'low',fs=SR,output='sos'),x); hp=lambda x,a,o=2: sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
V=np.zeros(N); rms=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean())
for w,f,at in lips.LINES:
    v,_=lips.rd(lips.O+f+'.wav'); v=hp(v,95 if w=='b' else 70); v*=.17/rms(v)*({'bd3':.86}.get(f,1.)); i=int(at*SR); n=min(len(v),N-i); V[i:i+n]+=v[:n]
ir=rng.normal(size=int(.45*SR))*np.exp(-np.arange(int(.45*SR))/SR*13); ir=bp(ir,300,5200); ir/=np.sqrt((ir**2).sum()); V=V+fftconvolve(V,ir)[:N]*.07
L=np.zeros((N,2))
def add(x,at,g,pan=0.):
    i=int(at*SR); n=min(len(x),N-i)
    if n>0: L[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.41; L[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.41
q_=lambda d:np.arange(int(d*SR))/SR
add(lp(rng.normal(size=N),240),0,.016); add(bp(rng.normal(size=N),500,1800)*(.6+.4*np.sin(t*.8)),0,.0035,.4)          # room, street far away
for k in range(int(D)+1):                                                                                          # the shop clock
    for o,g in((.18,1.),(.68,.72)): q=q_(.05); add((np.sin(2*np.pi*(2300 if g==1. else 1850)*q)+.6*bp(rng.normal(size=len(q)),1500,6000))*np.exp(-q*150),k+o,(.030 if k+o<10.8 else .062)*g,.55)
def cel(f,d=1.8):
    q=q_(d); return sum(g*np.sin(2*np.pi*f*h*q)*np.exp(-q*(2.4+1.7*h)) for h,g in((1,1.),(2.0,.30),(4.02,.16),(6.7,.05)))*np.minimum(1,q/.002)
nt=lambda n:440*2**((n-69)/12)
MEL=[(.0,74),(.32,78),(.64,81),(.96,78),(1.28,76),(1.60,79),(1.92,83),(2.24,79),(2.60,74),(2.92,78),(3.24,81),(3.56,86),(3.88,85),(4.20,81)]            # a tiny waltz on a music box, D major
for a,n in MEL: add(cel(nt(n)),a,.034,.25*np.sin(a*4))
for a,n in((.0,50),(.96,57),(1.92,55),(2.60,50),(3.56,57)): add(cel(nt(n),2.4)+.4*np.sin(2*np.pi*nt(n)*q_(2.4))*np.exp(-q_(2.4)*2),a,.035,-.2)
for a,n in((6.55,74),(6.90,78),(7.25,81),(7.75,79),(8.30,77),(8.85,74),(9.55,70),(10.05,69)): add(cel(nt(n),2.6),a,.032,-.2)                                 # it turns minor when she says don't
pad=np.zeros(N)
for n,g,a,b in((50,.5,6.3,8.2),(57,.4,6.3,8.2),(62,.3,6.3,8.2),(50,.5,7.9,12),(53,.4,7.9,12),(58,.35,7.9,12),(38,.6,8.2,12)):
    e=np.clip((t-a)/.7,0,1)*np.clip((b-t)/.6,0,1)
    for h in range(1,6): pad+=e*g/h**1.7*np.sin(2*np.pi*nt(n)*h*(1+.0009*np.sin(t*5+h))*t+h)
add(lp(pad,900)/3,0,.042)
# paper tags
for a,g in((.40,.6),(1.55,.35),(2.95,1.),(3.35,.5),(9.05,.35)): q=q_(.16); add(hp(rng.normal(size=len(q)),2600)*np.exp(-((q-.05)/.035)**2)*(.6+.4*np.sin(q*420)),a,.022*g,-.2)
# Sarge: winds up, springs, rings, clanks
for k in range(12): q=q_(.02); add(bp(rng.normal(size=len(q)),1800,7000)*np.exp(-q*320),4.86+k*.042,.10,-.55)
q=q_(.75); add(np.sin(2*np.pi*(190*q+38*np.sin(2*np.pi*15*q)*np.exp(-q*4)/8))*np.exp(-q*5.2)*(1+.4*np.sin(2*np.pi*15*q)),5.40,.085,-.5)
q=q_(1.1); add(sum(g*np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,g,d in((2093,1,5),(2093*2.76,.45,9),(2093*5.4,.2,15))),5.42,.085,-.5)
for a in(5.50,6.02): q=q_(.12); add((bp(rng.normal(size=len(q)),700,3200)+np.sin(2*np.pi*910*q))*np.exp(-q*42),a,.045,-.5)
# trunk: a soft sweep, then a plush pat, and two small squeezes
q=q_(.75); add(bp(rng.normal(size=len(q)),260,1300)*np.sin(np.pi*np.clip(q/.75,0,1))**2,6.30,.050,-.1)
for a,g in((7.12,1.),(7.90,.45),(8.40,.45),(10.05,.4)): q=q_(.16); add(np.sin(2*np.pi*(88+60*np.exp(-q*45))*q)*np.exp(-q*24)+.25*lp(rng.normal(size=len(q)),900)*np.exp(-q*30),a,.16*g,-.3)
# the last look away
q=q_(.6); [add(np.sin(2*np.pi*(48+22*np.exp(-q*22))*q)*np.exp(-q*8),a,.20,0) for a in(10.93,)]
rv=np.stack([fftconvolve(L[:,c],np.roll(ir,c*41))[:N] for c in(0,1)],1); L=L+rv*.22
ev=lp(np.abs(V),7); ev=np.clip(ev/ev.max()*1.8,0,1); L*=(1-.45*ev)[:,None]; M=L*1.15+np.stack([V,V],1)*1.75; M*=np.clip((D-t)/.14,0,1)[:,None]; M=np.tanh(M*1.2)/1.2; M*=.86/np.abs(M).max()
o=wave.open('/home/user/out/mix.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M*32767).astype('<i2').tobytes()); print('ok',D)
