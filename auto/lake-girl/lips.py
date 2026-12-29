"""Mouth shapes for the Hindi line, timed to the recording's own loudness peaks."""
import wave, numpy as np, json
from scipy.signal import butter, sosfiltfilt
w=wave.open('/home/user/lkrepo/auto/lake-girl/voice/out/b.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(-1),np.int16).astype(float)/32768; 
if w.getnchannels()==2: x=x[::2]
hop=sr//100; e=np.array([np.sqrt((x[i:i+2*hop]**2).mean()) for i in range(0,len(x)-2*hop,hop)]); v=sosfiltfilt(butter(3,[250,1200],'band',fs=sr,output='sos'),x); ev=np.array([np.sqrt((v[i:i+2*hop]**2).mean()) for i in range(0,len(x)-2*hop,hop)]); ev=np.convolve(ev,np.hanning(7)/np.hanning(7).sum(),'same')
on=e>e.max()*.05; seg=[]; i=0
while i<len(on):
    if on[i]:
        j=i
        while j<len(on) and on[max(0,j-16):j+22].any(): j+=1
        k=j
        while not on[k-1]: k-=1
        seg.append((i,k)); i=j
    i+=1
print('length',len(x)/sr,'segments',[(a/100,b/100) for a,b in seg])
# syllable: (open, wide, pucker, lips closed just before it, length weight)
S1=[('har',.55,.1,0,0,.9),('saal',.95,.1,0,0,1.5),('ham',.55,.1,0,0,1.0),('is',.25,.6,0,1,.8),('jheel',.25,.75,0,0,1.4),('mein',.42,.45,0,1,.9),('sau',.62,0,.55,0,1.3),('dee',.24,.75,0,0,1.0),('ye',.38,.55,0,0,.8),('ba',.45,.1,0,1,.7),('haa',.95,.1,0,0,1.2),('te',.42,.5,0,0,.8),('hain',.55,.35,0,0,1.2)]
S2=[('aur',.60,0,.5,0,1.1),('har',.55,.1,0,0,.9),('su',.22,0,.85,0,.8),('bah',.50,.1,0,1,1.0),('ek',.42,.5,0,0,1.1),('sau',.62,0,.55,0,1.3),('ek',.42,.5,0,0,1.0),('mil',.30,.55,0,1,.9),('te',.42,.5,0,0,.8),('hain',.55,.35,0,0,1.3)]
def split(seg):
    g=[seg[0]]; big=max(range(len(seg)-1),key=lambda i:seg[i+1][0]-seg[i][1]) if len(seg)>1 else 0
    return (seg[0][0],seg[big][1]),(seg[big+1][0],seg[-1][1])
A,B=split(seg); out=[]
B1,B2=[q for q in seg if q[0]>=B[0]][:2]
for (a,b),S in((A,S1),(B1,S2[:4]),(B2,S2[4:])):
    W=np.array([s[5] for s in S]); c=np.cumsum(W)-W/2; exp=a+(b-a)*c/W.sum(); n=b-a; E=ev[a:b]/ev[a:b].max(); T=np.arange(a,b); best=[None]*len(S); prev=None
    for k in range(len(S)):
        loc=1.2*E-((T-exp[k])/13.)**2*.55
        if prev is None: sc=loc; back=None
        else:
            sc=np.full(n,-1e9); back=np.zeros(n,int); mg=int(max(7,(W[k]+W[k-1])/2*n/W.sum()*.50))
            m=np.maximum.accumulate(prev); am=np.array([int(np.argmax(prev[:q+1])) for q in range(n)])
            for q in range(mg,n): sc[q]=loc[q]+m[q-mg]; back[q]=am[q-mg]
        best[k]=back; prev=sc
    q=int(np.argmax(prev)); idx=[q]
    for k in range(len(S)-1,0,-1): q=best[k][q]; idx.append(q)
    for s,q in zip(S,idx[::-1]): out.append(dict(t=float(T[q]/100),s=s[0],open=s[1]*float(.55+.45*min(1,E[q]*1.3)),wide=s[2],pucker=s[3],close=s[4]))
print([(o['s'],round(o['t'],2)) for o in out]); json.dump(dict(syl=out,A=[A[0]/100,A[1]/100],B=[B[0]/100,B[1]/100],env=(ev/ev.max()).round(3).tolist()),open('lips.json','w'))
