"""Compare our knee / hip / ankle curves with recorded real walks (CMU 02_01, 07_01, 07_04, 08_04)."""
import numpy as np, math
from scipy.spatial.transform import Rotation as Ro
import walk as K
def bvh(fn):
    L=open(fn).read().split('\n'); names,off,par,ch=[],[],[],[]; st=[]; i=0
    while not L[i].startswith('MOTION'):
        q=L[i].split()
        if q and q[0] in('ROOT','JOINT'): names.append(q[1]); par.append(st[-1] if st else -1); st.append(len(names)-1)
        elif q and q[0]=='End': st.append(-9)
        elif q and q[0]=='OFFSET' and st[-1]>=0: off.append([float(x) for x in q[1:]])
        elif q and q[0]=='CHANNELS': ch.append(q[2:])
        elif q and q[0]=='}': st.pop()
        i+=1
    n=int(L[i+1].split()[1]); dt=float(L[i+2].split()[2]); D=np.array([[float(x) for x in l.split()] for l in L[i+3:i+3+n] if l.strip()]); k=0; pos={}; R={}
    for j,nm in enumerate(names):
        c=ch[j]; d=D[:,k:k+len(c)]; k+=len(c); r=''.join(x[0] for x in c if 'rot' in x); q=Ro.from_euler(r,d[:,-3:],degrees=True)
        p=np.array(off[j])[None].repeat(n if len(D)==n else len(D),0)
        if len(c)==6: p=p*0+d[:,:3]
        if par[j]>=0: a=names[par[j]]; pos[nm]=pos[a]+R[a].apply(p); R[nm]=R[a]*q
        else: pos[nm]=p; R[nm]=q
    return pos,dt
def cycles(pos,dt):
    out=[]
    for s in('Left','Right'):
        h,k,a,t=(pos[s+n][1:] for n in('UpLeg','Leg','Foot','ToeBase')); v=pos['Hips'][-1]-pos['Hips'][1]; v[1]=0; fw=v/np.linalg.norm(v); up=np.array([0,1,0])
        th=np.degrees(np.arctan2((k-h)@fw,-(k-h)[:,1])); sh=np.degrees(np.arctan2((a-k)@fw,-(a-k)[:,1])); kn=th-sh; rel=(a-pos['Hips'][1:])@fw
        from scipy.signal import find_peaks
        pk,_=find_peaks(rel,distance=int(.7/dt),prominence=.3*np.ptp(rel))
        for x,y in zip(pk,pk[1:]): u=np.linspace(x,y,101); I=lambda q:np.interp(u,np.arange(len(q)),q); out.append((I(kn),I(th),(y-x)*dt,np.linalg.norm((pos['Hips'][y]-pos['Hips'][x])*[1,0,1])/np.abs((h-a)[:,1]).max()))
    return out
R=[]
for f in('02_01','07_01','07_04','08_04'):
    c=cycles(*bvh(f'../auto/assets/mocap/{f}.bvh')); print(f,len(c),'cycles',[(round(q[2],2),round(q[3],2)) for q in c]); R+=c
kn=np.array([q[0] for q in R]); th=np.array([q[1] for q in R])

def ours(n=101):
    g=K.Gait(); mk,mt,ov=[],[],0
    for u in np.linspace(0,1,n):
        M=K.pose(g,g.T*(u+1)); a,k,f=(M['Left'+n_][:3,3] for n_ in('UpLeg','Leg','Foot')); t=math.degrees(math.atan2(-(k-a)[1],-(k-a)[2])); s=math.degrees(math.atan2(-(f-k)[1],-(f-k)[2])); mt.append(t); mk.append(t-s)
        for s_ in('Left','Right'):
            h,f2=(M[s_+n_][:3,3] for n_ in('UpLeg','Foot')); L=np.linalg.norm(K.g_foot(g,s_[0],g.T*(u+1))-h) if hasattr(K,'g_foot') else 0; ov+=max(0,L-.7345)*2000
    return np.array(mk),np.array(mt),ov
K.g_foot=lambda g,s,t: g.foot(s,t)[0]
KM,TM=kn.mean(0),th.mean(0)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        from scipy.optimize import minimize
        P0=[0.33,-.022,.014,.30,-.005,.6,-9,-27,-50,-58,-38,-6,12]
        def setp(p):
            K.Q[:]=list(p[:6]); K.PITCH[4:11]=[(.45,p[6]),(.54,p[7]),(.62,p[8]),(.68,p[9]),(.76,p[10]),(.85,p[11]),(.93,p[12])]
        def cost(p):
            setp(p); a,b,ov=ours(26); i=(np.linspace(0,100,26)+3).astype(int)%100; lim=max(0,.010-p[2])*3e4+max(0,p[2]-.022)*3e4+max(0,abs(p[4])-.015)*3e4
            return ((a-KM[i])**2).mean()+1.3*((b-TM[i])**2).mean()+ov+lim+.02*sum((np.array(p[6:])-np.array(P0[6:]))**2)
        r=minimize(cost,P0,method='Nelder-Mead',options=dict(maxfev=420,initial_simplex=np.array([P0]+[[v+(d if i==j else 0) for j,v in enumerate(P0)] for i,d in enumerate([.1,.012,.004,.05,.005,.8,6,6,6,6,6,6,6])]))); print(r.fun,[round(x,4) for x in r.x]); setp(r.x)
    mk,mt,ov=ours(); print('over',ov,'\nphase knee: real mean lo hi | ours || thigh real | ours')
    for i in range(0,101,5): j=(i+3)%100; print(f'{i/100:.2f}  {KM[j]:5.1f} {kn[:,j].min():5.1f} {kn[:,j].max():5.1f} | {mk[i]:5.1f} || {TM[j]:5.1f} | {mt[i]:5.1f}')
