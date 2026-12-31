"""Cuts the voice takes into lines, fits the shots round them, writes the plan and the mouth movement."""
import numpy as np,wave,subprocess,os
from scipy.signal import butter,sosfiltfilt
D='/home/claude/reels-channel/auto/toy-shop/voice/out/'; O='/home/user/out/vo1/'; os.makedirs(O,exist_ok=True); FPS=24
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(-1),np.int16)/32768.,w.getframerate()
def wr(p,x,sr): w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
def cut(name,src,parts,gaps=(),pitch=1.,tempo=1.):
    x,sr=rd(D+src+'.wav'); y=[]
    for (a,b),g in zip(parts,list(gaps)+[0]): s=x[max(0,int((a-.03)*sr)):int((b+.07)*sr)].copy(); n=int(.012*sr); s[:n]*=np.linspace(0,1,n); m=int(.045*sr); s[-m:]*=np.linspace(1,0,m); y+=[s,np.zeros(int(g*sr))]
    wr(O+'t.wav',np.concatenate(y),sr); subprocess.run(['ffmpeg','-y','-v','error','-i',O+'t.wav','-af',f'asetrate={int(sr*pitch)},aresample=48000,atempo={tempo/pitch:.4f}',O+name+'.wav'],check=True); z,s2=rd(O+name+'.wav'); return len(z)/s2
has=lambda n:os.path.exists(D+n+'.wav')
B=dict(pitch=1.02); N=dict(pitch=.97,tempo=1.06)
C={}
def c(name,*a,**k): C[name]=cut(name,*a,**k)
c('b_hook','barley_d',[(0,.67),(1.11,3.06)],[.20],tempo=1.10,**B); c('b_grew','barley_d',[(3.86,4.64),(5.16,6.28)],[.12],tempo=1.08,**B); c('b_loud','barley_d',[(7.14,8.05),(8.41,9.43)],[.10],tempo=1.10,**B); c('b_bad','barley_d',[(10.29,11.43)],tempo=1.0,**B)
c('n_dont','nana_f',[(.11,1.30),(1.95,3.94)],[.30],**N)
c('b_reason','p1_b1',[(.01,1.1)],tempo=1.08,**B)
c('b_t','p1_b1',[(2.88,3.43),(3.82,4.24),(4.42,4.79)],[.40,.34],**B); c('b_ton','p1_b1',[(5.5,6.02),(6.93,7.41),(7.74,8.29)],[.26,.04],tempo=1.05,**B)
c('b_n','p1_b1',[(9.51,10.01),(10.34,10.74)],[.28],tempo=1.0,**B); c('b_not','p1_b1',[(11.07,11.5),(12.21,12.72)],[.42],**B); c('b_what','p1_b1',[(13.56,14.3)],**B); c('b_who','p1_b1',[(15.30,15.82),(16.46,17.75)],[.30],tempo=1.02,**B)
c('b_turn','p1_bw',[(.37,1.89)],tempo=1.05,**B); c('b_dont','p1_bw',[(2.91,4.41)],tempo=1.02,**B); c('b_tmrw','p1_bw',[(5.76,6.33),(6.78,7.62)],[.22],tempo=1.0,**B)
CH=dict(pitch=.95); c('c_kid','p1_c2',[(.19,.76),(1.32,3.68)],[.28],tempo=1.06,**CH); c('c_fri','p1_c2',[(4.70,5.32)],**CH); c('c_mir','p1_c2',[(6.28,7.46),(8.11,8.92)],[.26],tempo=1.06,**CH)
if has('p1_n2'): c('n_bed','p1_n2',[(.05,1.0),(1.78,2.56),(3.02,3.56)],[.26,.16],pitch=.97,tempo=1.06); c('n_did','p1_n2',[(4.78,5.43)],pitch=.95,tempo=.95)
else: c('n_bed','p1_n1',[(0,1.05),(1.42,3.01)],[.25],pitch=.86); c('n_did','p1_n1',[(4.09,4.68)],pitch=.86)
if has('p1_s2'): c('s_tell','p1_s2',[(.09,.48),(.64,1.69)],[.02],pitch=.78,tempo=1.05)
else: c('s_tell','p1_s1',[(.01,1.38)],pitch=.72,tempo=.95)
c('s_fri','p1_sw',[(.06,.68)],pitch=.80,tempo=.85)
# shot: lines (who, wav, start) and what is left after the last one
PLAN=[('hook',[('b','b_hook',.10)],.12),('grew',[('b','b_grew',.04)],.10),('loud',[('b','b_loud',.04)],.12),('hug',[('n','n_dont',.18),('b','b_bad','+.30')],.42),('tell',[('s','s_tell',.16)],.18),('shh',[],1.62),
('lean',[('c','c_kid',.30),('b','b_reason','+.22')],.30),('friday',[('c','c_fri',.72)],.62),('bed',[('n','n_bed',.32)],.72),('sneak',[('b','b_turn',.95)],.40),('look',[('b','b_dont',.95)],.62),
('ton1',[('b','b_t',.42)],.38),('ton2',[('b','b_ton',.18)],.62),('other',[('c','c_mir',.42)],.30),('not1',[('b','b_n',.12)],.18),('not2',[('b','b_not',.10)],.85),('what',[('b','b_what',.30)],1.02),
('who',[('b','b_who',.55)],.55),('idid',[('n','n_did',1.15)],1.25),('door',[],2.55),('box',[],2.55),('tmrw',[('b','b_tmrw',.30)],.30),('fri',[('s','s_fri',.55)],.85)]
SH=[];L=[];T=0
for n,ls,tail in PLAN:
    e=0
    for w,f,at in ls: a=e+float(at) if isinstance(at,str) else at; L.append((w,f,T+a,n,C[f])); e=a+C[f]
    d=round((e+tail)*FPS)/FPS; SH.append((n,d)); T+=d
np.save('/home/user/out/timing.npy',dict(shots=SH,lines=L),allow_pickle=True); print('film',round(T,2),[(n,round(d,2)) for n,d in SH])
N_=int(T*FPS)+2; out={k:np.zeros((N_,2)) for k in 'bnsc'}
for who,f,at,_,_d in L:
    x,sr=rd(O+f+'.wav'); bp=lambda a,b:sosfiltfilt(butter(3,[a,b],'band',fs=sr,output='sos'),x); env=lambda y:np.sqrt(np.convolve(y**2,np.hanning(int(.05*sr))/np.hanning(int(.05*sr)).sum(),'same')); lo,hi=(300,1100) if who in 'cs' else (500,1400); a,b,q=env(bp(lo,hi)),env(bp(150,450)),env(bp(1900,4200)); ref=np.percentile(a,95); refc=np.percentile(q,95)
    for i in range(N_):
        t=i/FPS-at+.035
        if 0<=t<len(x)/sr: k=int(t*sr); o=min(1.1,(a[k]/ref)**.75); o=max(0,o-.10)/.9; w=np.clip(q[k]/refc-.5*a[k]/ref,0,1); out[who][i]=np.maximum(out[who][i],(max(o,.16*w),w))
for k in out:
    y=out[k]; z=y.copy(); z[1:-1]=.25*y[:-2]+.5*y[1:-1]+.25*y[2:]; out[k]=np.where(y>z,.6*y+.4*z,z)
np.savez('/home/user/out/lips1.npz',**out)
