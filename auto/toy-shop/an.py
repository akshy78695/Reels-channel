import wave,numpy as np,sys
for p in sys.argv[1:]:
    w=wave.open(p); sr=w.getframerate(); x=np.frombuffer(w.readframes(-1),np.int16)/32768.; h=int(.01*sr); e=np.array([np.sqrt((x[i:i+h*2]**2).mean()) for i in range(0,len(x)-h*2,h)]); on=e>.012; print(p.split('/')[-1],round(len(x)/sr,2),'s'); 
    i=0; seg=[]
    while i<len(on):
        if on[i]:
            j=i; g=0
            while j<len(on) and g<14: g=0 if on[j] else g+1; j+=1
            seg.append((i*.01,(j-g)*.01)); i=j
        else: i+=1
    f0=[]
    for i in range(0,len(x)-2048,512):
        s=x[i:i+2048]
        if np.sqrt((s**2).mean())<.03: continue
        s=s-s.mean(); a=np.correlate(s,s,'full')[2047:]; lo,hi=int(sr/500),int(sr/90); k=lo+a[lo:hi].argmax()
        if a[k]>.45*a[0]: f0.append(sr/k)
    print('  segs',[(round(a,2),round(b,2)) for a,b in seg],' median pitch',round(np.median(f0)) if f0 else None)
