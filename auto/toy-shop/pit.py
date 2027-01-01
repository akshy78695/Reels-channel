import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
def f(p):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32); L=len(x)/48000; e=np.abs(x); on=np.argmax(e>.1*e.max()); y=x[on+4800:on+4800+32768]
    if len(y)<8192: return p,L,on/48000,0
    y=y*np.hanning(len(y)); F=np.fft.rfft(y,262144); r=np.fft.irfft(np.abs(F)**1.0); lo,hi=int(48000/4500),int(48000/35); s=r[lo:hi]; c=[i for i in range(1,len(s)-1) if s[i]>s[i-1] and s[i]>s[i+1] and s[i]>.8*s[int(48000/2000):].max() and i+lo>=10]; k=(c[0] if c else int(s.argmax()))+lo; return p,L,on/48000,69+12*np.log2(48000/k/440)
for p,L,o,m in T(3).map(f,sys.argv[1:]): print(p.split('/')[-1].ljust(30),f'{L:5.1f}s on {o:.3f} midi {m:.2f}')
