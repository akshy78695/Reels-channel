import numpy as np, wave
sr=44100; D=34.7; N=int(sr*D); t=np.arange(N)/sr; rng=np.random.default_rng(8)
def env(t0,t1,f=0.5): return np.clip((t-t0)/f,0,1)*np.clip((t1-t)/f,0,1)
def lp(x,k):
    c=np.cumsum(np.insert(x,0,0)); y=(c[k:]-c[:-k])/k; return np.pad(y,(0,len(x)-len(y)))
def hit(t0,fs,dec,amp):
    d=t-t0; m=d>=0; s=np.zeros(N)
    for f in fs: s[m]+=np.sin(2*np.pi*f*d[m])
    s[m]*=np.exp(-d[m]*dec); return amp*s/len(fs)
def saw(f):
    ph=(f*t)%1.0; return 2*ph-1
S=[0,5.3,11.1,16.6,21.3,28.7,34.7]
TW=S[4]   # twist: music drops
out=np.zeros(N)
rise=np.clip(t/TW,0,1)
# low drone + filtered string swell (D minor) building until the twist
dr=np.sin(2*np.pi*36.7*t)+0.8*np.sin(2*np.pi*73.4*t)+0.4*np.sin(2*np.pi*73.9*t)
out+=0.18*dr*(0.4+0.6*rise)*env(0,TW,0.05)
strings=sum(lp(saw(f),int(40-25*0)) for f in (146.8,174.6,220.0,293.7))
out+=0.05*lp(strings,30)*rise**1.5*env(0.5,TW,0.05)*(0.8+0.2*np.sin(2*np.pi*5*t))
# pulsing ostinato, speeding up
tt=0.3; gap=0.55
while tt<TW-0.1:
    out+=hit(tt,(73.4,146.8),12,0.45); tt+=gap; gap=max(0.27,gap*0.985)
# braams at scene cuts
for b in (0.0,S[1],S[2],S[3]): out+=hit(b,(36.7,55,73.4),2.6,0.8)+0.06*lp(rng.standard_normal(N),12)*8*np.exp(-((t-b)/0.12)**2)
# sample taken: glassy ting
out+=hit(S[1]+4.1,(2093,3136),7,0.25)
# dying samples: three soft falling tones
for i in range(3): out+=hit(S[2]+1.6+0.5*i,(392-40*i,),5,0.25)
# rocket rumble
out+=0.25*lp(rng.standard_normal(N),60)*6*env(S[3]+2.9,TW,0.3)
# twist: near silence, soft rain, sparse low piano notes
out+=0.035*lp(rng.standard_normal(N),3)*env(TW,S[5],0.6)
for tn,f in ((TW+0.3,146.8),(TW+1.6,174.6),(TW+2.9,130.8),(TW+4.2,146.8),(TW+5.8,110.0)):
    out+=hit(tn,(f,f*2,f*3.01),1.6,0.45)
# reveal: warm swell and a big low hit on "HeLa"
sw=np.sin(2*np.pi*146.8*t)+np.sin(2*np.pi*220*t)+np.sin(2*np.pi*293.7*t)+0.5*np.sin(2*np.pi*440*t)
out+=0.08*sw*env(S[5]+0.2,D,1.0)
out+=hit(S[5]+1.25,(36.7,73.4,146.8),1.8,0.9)
for k in range(5): out+=hit(S[5]+1.3+k*0.18,(1174.7*(1+k*0.12),),6,0.12)
L=int(sr*2.0); ir=rng.standard_normal(L)*np.exp(-np.arange(L)/sr*2.8); ir[0]=0
wet=np.fft.irfft(np.fft.rfft(out,N+L)*np.fft.rfft(ir,N+L))[:N]
out=out+0.3*wet/np.abs(wet).max()*np.abs(out).max()
out*=env(0,D,0.05); out=np.tanh(out*1.25); out/=np.abs(out).max()*1.1
st=np.stack([out,np.roll(out,80)],1)
w=wave.open('sfx4.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
