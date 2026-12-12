import numpy as np, wave
sr=44100; D=31.0; N=int(sr*D); t=np.arange(N)/sr; rng=np.random.default_rng(5)
def env(t0,t1,f=0.5): return np.clip((t-t0)/f,0,1)*np.clip((t1-t)/f,0,1)
def lp(x,k):
    c=np.cumsum(np.insert(x,0,0)); y=(c[k:]-c[:-k])/k; return np.pad(y,(0,len(x)-len(y)))
def hit(t0,fs,dec,amp):
    d=t-t0; m=d>=0; s=np.zeros(N)
    for f in fs: s[m]+=np.sin(2*np.pi*f*d[m])
    s[m]*=np.exp(-d[m]*dec); return amp*s/len(fs)
out=np.zeros(N)
CUT=19.42   # the moment he says "false alarm": everything drops
# rising drone until the decision
rise=np.clip(t/CUT,0,1)
dr=np.sin(2*np.pi*49*t)+0.7*np.sin(2*np.pi*49.6*t)+0.5*np.sin(2*np.pi*73.4*t)+0.35*np.sin(2*np.pi*(98+20*rise)*t)
out+=0.2*dr*(0.35+0.65*rise)*env(0,CUT,0.08)
out+=0.05*lp(rng.standard_normal(N),30)*8*rise*env(0,CUT,0.08)
# typewriter clicks for the date
for k in range(17): out+=hit(3.9+0.2+k*2.3/17,(1800,2600),90,0.16)
# klaxon from the launch warning until the decision
kl=np.sign(np.sin(2*np.pi*(520+60*np.sign(np.sin(2*np.pi*1.6*t)))*t))
out+=0.07*lp(kl,8)*((t>7.0)&(t<CUT))*(0.6+0.4*np.sin(2*np.pi*1.6*t)**2)
for i in range(5): out+=hit(3.9+3.1+2.46+i*0.36,(1320,),20,0.22)
# clock ticks + accelerating heartbeat while he decides
tt=11.8
while tt<CUT: out+=hit(tt,(2400,),120,0.12); tt+=0.5
tt=11.9; gap=0.75
while tt<CUT-0.1:
    out+=hit(tt,(52,),16,0.85)+hit(tt+0.15,(44,),18,0.55); tt+=gap; gap=max(0.36,gap-0.04)
# silence, then a single clear tone on "false alarm"
out+=hit(CUT,(196,392,587.3),1.6,0.5)
# twist: airy shimmer
sh=np.sin(2*np.pi*1174.7*t)+np.sin(2*np.pi*1568*t+np.sin(3*t))+np.sin(2*np.pi*880*t)
out+=0.035*sh*env(21.0,25.2,1.0)
out+=hit(22.5,(880,1318.5,1760),3,0.25)
# ending: slow low piano-like notes in D minor, then a deep final note
for tn,f in ((24.9,146.8),(25.9,174.6),(26.9,220),(27.9,174.6),(28.9,146.8)):
    out+=hit(tn,(f,f*2,f*3.01),1.8,0.5)
out+=0.08*(np.sin(2*np.pi*73.4*t)+np.sin(2*np.pi*110*t))*env(24.5,31,1.5)
out+=hit(29.1,(36.7,73.4),1.5,0.8)
L=int(sr*2.2); ir=rng.standard_normal(L)*np.exp(-np.arange(L)/sr*2.6); ir[0]=0
wet=np.fft.irfft(np.fft.rfft(out,N+L)*np.fft.rfft(ir,N+L))[:N]
out=out+0.3*wet/np.abs(wet).max()*np.abs(out).max()
out*=env(0,D,0.3); out=np.tanh(out*1.25); out/=np.abs(out).max()*1.1
st=np.stack([out,np.roll(out,80)],1)
w=wave.open('sfx3.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
