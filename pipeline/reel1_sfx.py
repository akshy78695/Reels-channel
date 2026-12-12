import numpy as np, wave
sr=44100; N=sr*317//10; t=np.arange(N)/sr; rng=np.random.default_rng(7)
def env(t0,t1,fade=0.3):
    return np.clip((t-t0)/fade,0,1)*np.clip((t1-t)/fade,0,1)
def lp(x,k):
    c=np.cumsum(np.insert(x,0,0)); y=(c[k:]-c[:-k])/k; return np.pad(y,(0,len(x)-len(y)))
out=np.zeros(N)
# drone, swelling through the story, cut at the end card
dr=np.sin(2*np.pi*55*t)+0.7*np.sin(2*np.pi*55.7*t)+0.5*np.sin(2*np.pi*82.4*t+np.sin(t*0.5))
out+=0.16*dr*env(0,27.7,1.5)*(0.5+0.5*t/27.7)
out+=0.05*lp(rng.standard_normal(N),40)*8*env(0,27.7,2)
# phone vibration 0.5s..10.8s
on=((t-0.5)%1.0<0.6)&(t>0.5)&(t<9.4)
buzz=np.sign(np.sin(2*np.pi*155*t))*0.5+np.sin(2*np.pi*310*t)*0.3
out+=0.22*lp(buzz*on,6)*np.where(t>5.0,1.0,0.6)
# pickup click
def burst(t0,f,dec,amp,noise=0.0):
    d=t-t0; m=d>=0
    s=np.zeros(N); s[m]=np.exp(-d[m]*dec)*(np.sin(2*np.pi*f*d[m])+noise*rng.standard_normal(m.sum()))
    return amp*s
out+=burst(9.45,900,60,0.25,0.5)
# stinger when the voice speaks (13.1) + whisper bed under the line
st=np.sin(2*np.pi*466*t)+np.sin(2*np.pi*494*t)+0.6*np.sin(2*np.pi*988*t+3*np.sin(6*t))
out+=0.07*st*env(13.0,15.6,0.8)
wh=rng.standard_normal(N)-lp(rng.standard_normal(N),30)*5
out+=0.0*lp(wh,3)*env(14.4,16.6,0.25)*(0.6+0.4*np.sin(2*np.pi*4*t))
# knocks
for k in (17.0,17.45,17.9):
    out+=burst(k,85,14,0.9,0.0)+burst(k,180,40,0.5,0.6)
# heartbeat in the dilemma scene, speeding up
tt=21.0
while tt<27.4:
    out+=burst(tt,50,18,0.75)+burst(tt+0.16,42,20,0.5)
    tt+=0.62-0.022*(tt-21.0)
out+=0.06*st*env(23,27.7,2.5)
# final boom on the end card
out+=burst(27.7,38,2.2,0.9,0.0)+burst(27.7,120,10,0.3,0.8)
# reverb
L=int(sr*1.8); ir=rng.standard_normal(L)*np.exp(-np.arange(L)/sr*3.2); ir[0]=0
wet=np.fft.irfft(np.fft.rfft(out,N+L)*np.fft.rfft(ir,N+L))[:N]
out=out+0.25*wet/np.abs(wet).max()*np.abs(out).max()
out=np.tanh(out*1.3); out/=np.abs(out).max()*1.12
st2=np.stack([out,np.roll(out,90)],1)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st2*32767).astype('<i2').tobytes()); w.close()
