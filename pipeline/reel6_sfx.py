import numpy as np, wave
sr=44100; D=38.0; N=int(sr*D); t=np.arange(N)/sr; rng=np.random.default_rng(12)
def env(t0,t1,f=0.5): return np.clip((t-t0)/f,0,1)*np.clip((t1-t)/f,0,1)
def lp(x,k):
    c=np.cumsum(np.insert(x,0,0)); y=(c[k:]-c[:-k])/k; return np.pad(y,(0,len(x)-len(y)))
def hit(t0,fs,dec,amp):
    d=t-t0; m=d>=0; s=np.zeros(N)
    for f in fs: s[m]+=np.sin(2*np.pi*f*d[m])
    s[m]*=np.exp(-d[m]*dec); return amp*s/len(fs)
S=[0,4.9,9.4,14.8,22.2,28.5,34.0,38.0]
out=np.zeros(N)
# warm space pad that turns cold after the darkness
pad=lambda fs: sum(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.004*t) for f in fs)/len(fs)
out+=0.12*pad((65.4,130.8,196,261.6))*env(0,S[3]+1.0,1.0)
out+=0.12*pad((55,110,164.8,207.7))*env(S[3]+0.9,S[6]+0.5,1.5)
out+=0.10*pad((65.4,130.8,196,311.1))*env(S[6],D,1.0)
# sun vanishing: whoomp + ring
out+=hit(1.25,(40,80),3,0.9)+0.12*lp(rng.standard_normal(N),20)*6*np.exp(-((t-1.3)/0.25)**2)
# clock ticks while the timer runs (scenes 2-3)
tt=S[1]+0.3
while tt<S[3]: out+=hit(tt,(2300,),140,0.2); tt+=0.5
# gravity ripples: soft low pulses
for k in range(5): out+=hit(S[2]+0.3+k*1.0,(55,),6,0.4)
# release + darkness hit
out+=hit(S[2]+4.9,(110,220),6,0.3)
out+=hit(S[3]+0.9,(32.7,65.4),1.6,1.0)+0.1*lp(rng.standard_normal(N),40)*6*np.exp(-((t-S[3]-0.95)/0.3)**2)
# cold wind
out+=0.05*lp(rng.standard_normal(N),5)*env(S[4],S[5]+0.3,0.8)*(0.6+0.4*np.sin(2*np.pi*0.3*t))
for k,(tn) in enumerate((S[4]+0.3,S[4]+3.3)): out+=hit(tn,(1318.5,1760),4,0.25)
# deep sea: sonar pings + bubbles
for k in range(3): out+=hit(S[5]+0.4+k*1.6,(880,),3.5,0.35)
for k in range(25): out+=hit(S[5]+rng.uniform(0,5.2),(rng.uniform(300,700),),25,0.08)
# ending chord
out+=hit(S[6],(130.8,196,261.6,311.1),1.2,0.6)
L=int(sr*2.4); ir=rng.standard_normal(L)*np.exp(-np.arange(L)/sr*2.4); ir[0]=0
wet=np.fft.irfft(np.fft.rfft(out,N+L)*np.fft.rfft(ir,N+L))[:N]
out=out+0.32*wet/np.abs(wet).max()*np.abs(out).max()
out*=env(0,D,0.05); out=np.tanh(out*1.25); out/=np.abs(out).max()*1.1
st=np.stack([out,np.roll(out,90)],1)
w=wave.open('sfx6.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
