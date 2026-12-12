import numpy as np, wave, sys
part=sys.argv[1]; sr=44100
D=29.8 if part=='p1' else 29.3
N=int(sr*D); t=np.arange(N)/sr; rng=np.random.default_rng(4)
def env(t0,t1,f=0.5): return np.clip((t-t0)/f,0,1)*np.clip((t1-t)/f,0,1)
def hit(t0,fs,dec,amp):
    d=t-t0; m=d>=0; s=np.zeros(N)
    for f in fs: s[m]+=np.sin(2*np.pi*f*d[m])
    s[m]*=np.exp(-d[m]*dec); return amp*s/len(fs)
def click(t0,a=0.35):
    d=t-t0; m=(d>=0)&(d<0.03); s=np.zeros(N); s[m]=rng.standard_normal(m.sum())*np.exp(-d[m]*200); return a*s
out=np.zeros(N)
beat=60/108
# playful marimba-style loop: A minor for the riddle, C major for the answer
prog=[(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7),(164.8,207.7,246.9)] if part=='p1' else \
     [(261.6,329.6,392),(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7)]
pat=[0,2,1,2,0,2,1,2]
endm=D-0.3
k=0; tt=0.0
while tt<endm:
    ch=prog[(k//8)%4]; f=ch[pat[k%8]]*2
    out+=hit(tt,(f,f*3.98),9,0.16)
    if k%4==0: out+=hit(tt,(ch[0]/2,),5,0.35)
    tt+=beat/2; k+=1
ev={'p1':dict(clicks=[10.1+i/6 for i in range(12)]+[20.2],buzz=[16.75,18.5],ticks=(21.2,22.7),ding=[23.0],sting=[0.0,24.5]),
    'p2':dict(clicks=[10.1,13.8,14.8],buzz=[],ticks=(11.5,12.6),ding=[18.15,20.7,23.3],sting=[0.0,9.6,25.3])}[part]
for c0 in ev['clicks']: out+=click(c0)
for b in ev['buzz']:
    d=t-b; m=(d>=0)&(d<0.45); out[m]+=0.3*np.sign(np.sin(2*np.pi*110*d[m]))*np.sin(2*np.pi*2*d[m]+1)
a,b=ev['ticks']; tt=a
while tt<b: out+=hit(tt,(2400,),140,0.3); tt+=0.12
for d0 in ev['ding']: out+=hit(d0,(1046.5,1568,2093),5,0.45)
for s0 in ev['sting']: out+=hit(s0,(130.8,196,261.6,329.6),3,0.5)
if part=='p2':
    for k in range(6): out+=hit(25.4+k*0.09,(784*(1+0.25*k),),6,0.18)
L=int(sr*1.2); ir=rng.standard_normal(L)*np.exp(-np.arange(L)/sr*4.5); ir[0]=0
wet=np.fft.irfft(np.fft.rfft(out,N+L)*np.fft.rfft(ir,N+L))[:N]
out=out+0.22*wet/np.abs(wet).max()*np.abs(out).max()
out*=env(0,D,0.05); out=np.tanh(out*1.2); out/=np.abs(out).max()*1.1
st=np.stack([out,np.roll(out,60)],1)
w=wave.open(f'sfx_{part}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
