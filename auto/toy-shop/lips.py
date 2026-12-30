"""Mouth opening for each frame, read from the voices themselves."""
import wave,numpy as np; from scipy.signal import butter,sosfiltfilt
FPS=24; O='/home/user/out/vo/'
LINES=[('b','bd0',.12),('b','bd1',2.60),('b','bd2',4.46),('n','nf',6.45),('b','bd3',9.80)]; END=11.5
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(-1),np.int16)/32768.,w.getframerate()
if __name__=='__main__':
    N=int(END*FPS)+2; out={k:np.zeros((N,2)) for k in 'bn'}
    for who,f,at in LINES:
        x,sr=rd(O+f+'.wav'); bp=lambda a,b:sosfiltfilt(butter(3,[a,b],'band',fs=sr,output='sos'),x); env=lambda y:np.sqrt(np.convolve(y**2,np.hanning(int(.05*sr))/np.hanning(int(.05*sr)).sum(),'same')); a,b,c=env(bp(500,1400)),env(bp(150,450)),env(bp(1900,4200)); ref=np.percentile(a,95); refc=np.percentile(c,95)
        for i in range(N):
            t=i/FPS-at+.035
            if 0<=t<len(x)/sr: k=int(t*sr); o=min(1.1,(a[k]/ref)**.75); o=max(0,o-.10)/.9; w=np.clip(c[k]/refc-.5*a[k]/ref,0,1); out[who][i]=np.maximum(out[who][i],(max(o,.16*w),w))
        print(f,at,round(at+len(x)/sr,2))
    for k in out:
        y=out[k]; z=y.copy(); z[1:-1]=.25*y[:-2]+.5*y[1:-1]+.25*y[2:]; pk=y>z*1.0; z=np.where(y>z,.6*y+.4*z,z); out[k]=z; print(k,np.round(z[:,0],2)[::2].tolist())
    np.savez('/home/user/out/lips.npz',**out)
