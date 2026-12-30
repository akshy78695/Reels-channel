"""Trim the pauses, set pace and size of each voice; writes one wav per line. pitch>1 = smaller speaker (pitch and tone move together)."""
import wave,numpy as np,subprocess,os,json
D='/home/claude/reels-channel/auto/toy-shop/voice/'; O='/home/user/out/vo/'; os.makedirs(O,exist_ok=True); os.makedirs(D+'final',exist_ok=True)
def rd(p): w=wave.open(p); return np.frombuffer(w.readframes(-1),np.int16)/32768.,w.getframerate()
def wr(p,x,sr): w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
def cut(src,parts,gaps,name,pitch=1.,tempo=1.):
    x,sr=rd(D+f'out/{src}.wav'); y=[]
    for (a,b),g in zip(parts,gaps+[0]): s=x[max(0,int((a-.03)*sr)):int((b+.07)*sr)].copy(); n=int(.012*sr); s[:n]*=np.linspace(0,1,n); m=int(.04*sr); s[-m:]*=np.linspace(1,0,m); y+=[s,np.zeros(int(g*sr))]
    wr(O+'t.wav',np.concatenate(y),sr); subprocess.run(['ffmpeg','-y','-v','error','-i',O+'t.wav','-af',f'asetrate={int(sr*pitch)},atempo={tempo/pitch:.4f},aresample=48000:resampler=soxr' if 0 else f'asetrate={int(sr*pitch)},aresample=48000,atempo={tempo/pitch:.4f}',O+name+'.wav'],check=True); z,s2=rd(O+name+'.wav'); return len(z)/s2
T={}
for v,src,P in(('d','barley_d',[[(0,.67),(1.11,3.06)],[(3.86,4.64),(5.16,6.28)],[(7.14,8.05),(8.41,9.43)],[(10.29,11.43)]]),('c','barley_c',[[(.01,.53),(1.04,3.07)],[(3.78,4.56),(5.02,5.83)],[(6.85,7.95),(8.53,9.3)],[(9.99,11.0)]])):
    pit={'d':1.02,'c':1.20}[v]
    for i,(p,g) in enumerate(zip(P,([.18],[.14],[.10],[]))): T[f'b{v}{i}']=round(cut(src,p,g,f'b{v}{i}',pit,(1.20,1.24,1.24,1.06)[i]),2)
T['nd']=round(cut('nana_d',[(.07,1.29),(2.07,4.22)],[.24],'nd',.92,1.22),2); T['nc']=round(cut('nana_c',[(0,1.18),(1.86,3.85)],[.24],'nc',.84,1.18),2); print(T)
import sys
if len(sys.argv)<2: sys.exit()
T['nf']=round(cut('nana_f',[(.11,1.30),(1.95,3.94)],[.24],'nf',.97,1.10),2); print(T)
