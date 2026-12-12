import numpy as np, wave
sr=44100; N=sr*36; t=np.arange(N)/sr; rng=np.random.default_rng(3)
def env(t0,t1,f=0.6): return np.clip((t-t0)/f,0,1)*np.clip((t1-t)/f,0,1)
def lp(x,k):
    c=np.cumsum(np.insert(x,0,0)); y=(c[k:]-c[:-k])/k; return np.pad(y,(0,len(x)-len(y)))
def hit(t0,fs,dec,amp):
    d=t-t0; m=d>=0; s=np.zeros(N)
    for f in fs: s[m]+=np.sin(2*np.pi*f*d[m])
    s[m]*=np.exp(-d[m]*dec); return amp*s/len(fs)
out=np.zeros(N)
def pad(fs,t0,t1,amp=0.13):
    s=sum(np.sin(2*np.pi*f*t+i)+0.4*np.sin(2*np.pi*f*1.003*t) for i,f in enumerate(fs))/len(fs)
    return amp*s*env(t0,t1,1.2)*(0.8+0.2*np.sin(2*np.pi*0.25*t))
out+=pad((110,220,261.6,329.6),0,17.8)          # A minor: uneasy
out+=pad((87.3,174.6,220,261.6),17.0,24.8)      # F
out+=pad((130.8,196,261.6,329.6,392),24.0,36,0.15)  # C major: relief
# soft tension pulse in the first two scenes
tt=0.6
while tt<9.6: out+=hit(tt,(55,),14,0.5); tt+=0.75
# whooshes at scene changes
for b in (4.0,10.0,17.3,20.7,24.3,28.1,32.5):
    n=rng.standard_normal(N); out+=0.10*lp(n,12)*6*np.exp(-((t-b)/0.16)**2)
# eye pops (scene 1) and crowd (scene 2)
for k in range(14): out+=hit(0.4+k/14*2.2,(900+60*(k%5),),45,0.10)
for k in range(16): out+=hit(7.2+k/22,(700+70*(k%6),),45,0.08)
out+=hit(5.5,(240,180),18,0.3)                  # wrong-word blip
out+=hit(18.6,(880,1320),5,0.35)                # 50% lands
out+=hit(22.2,(98,),6,0.7)+hit(22.2,(659,988),5,0.3)   # 25% lands
out+=hit(26.2,(130.8,261.6,392,523.3,784),2.2,0.8)     # name reveal
out+=hit(33.0,(523.3,659.3,784,1046.5),2.5,0.45)       # end chime
L=int(sr*1.6); ir=rng.standard_normal(L)*np.exp(-np.arange(L)/sr*3.5); ir[0]=0
wet=np.fft.irfft(np.fft.rfft(out,N+L)*np.fft.rfft(ir,N+L))[:N]
out=out+0.3*wet/np.abs(wet).max()*np.abs(out).max()
out*=env(0,36,0.4); out=np.tanh(out*1.2); out/=np.abs(out).max()*1.12
st=np.stack([out,np.roll(out,70)],1)
w=wave.open('sfx2.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
