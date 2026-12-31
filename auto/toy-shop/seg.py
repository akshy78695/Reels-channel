import wave,numpy as np,sys
D='/home/claude/reels-channel/auto/toy-shop/voice/out/'
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(-1),np.int16)/32768.,w.getframerate()
def f0(x,sr):
    out=[]
    for i in range(0,len(x)-int(.04*sr),int(.02*sr)):
        s=x[i:i+int(.04*sr)]; 
        if np.sqrt((s**2).mean())<.03: continue
        s=s-s.mean(); a=np.correlate(s,s,'full')[len(s)-1:]; lo,hi=int(sr/600),int(sr/70); k=lo+np.argmax(a[lo:hi])
        if a[k]>.45*a[0]: out.append(sr/k)
    return (np.median(out),np.percentile(out,10),np.percentile(out,90)) if out else 0
for n in sys.argv[1:]:
    x,sr=rd(D+n+'.wav'); h=int(.01*sr); e=np.sqrt(np.convolve(x**2,np.ones(int(.02*sr))/int(.02*sr),'same'))[::h]; th=max(.006,.035*e.max()); on=e>th; S=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j:j+14].any(): j+=1
            if j-i>6: S.append((round(i*.01,2),round(j*.01,2)))
            i=j
        else: i+=1
    print(n,round(len(x)/sr,2),S,'f0',np.round(f0(x,sr)))
