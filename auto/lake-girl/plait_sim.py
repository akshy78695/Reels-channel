"""The plait swings by itself: a chain hung from the nape, lying over her right shoulder, sliding on her moving body."""
import sys, numpy as np, struct
sys.path.insert(0,'/home/user/lk'); import bpy
from girl import *; import hair as HR, act as A, walk as K
from scipy.interpolate import CubicSpline
kind=sys.argv[1]; n=A.NW if kind=='walk' else A.NS; fn=A.walk_pose if kind=='walk' else A.stand_pose
names=[b for b in K.ORDER]; WM=np.zeros((len(BI),len(names)),np.float32); ix={b:i for i,b in enumerate(names)}
for a,i in enumerate(BI):
    for k,v in S.body['w'][i].items():
        if k.startswith(P): WM[a,ix[k[len(P):]]]=v
CH=np.concatenate([CO,np.ones((len(CO),1))],1)
def skin(M): T=np.stack([M[b]@np.linalg.inv(K.RM[b]) for b in names]); return np.einsum('vb,bij,vj->vi',WM,T,CH)[:,:3],T
keep=np.array([HD[i]<.99 or True for i in range(len(CO))]); arm=WM[:,[ix[b] for b in names if 'Arm' in b or 'Hand' in b]].sum(1); FB=[f for f in FACES if arm[list(f)].max()<.35]
# start shape, in the rest pose: nape, round the right of the neck, over the collarbone, down the front
G0=np.array([HR.NAPE,HR.NAPE+[-.022,.012,-.030],(-.058,.030,1.315),(-.080,-.022,1.292),(-.082,-.084,1.235),(-.076,-.142,1.150),(-.073,-.165,1.05),(-.073,-.170,.95),(-.074,-.172,.84),(-.075,-.172,.73),(-.076,-.172,.62)],float)
cs=CubicSpline(np.linspace(0,1,len(G0)),G0); q=cs(np.linspace(0,1,400)); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); LEN=.80; N=30; tgt=np.linspace(0,min(LEN,L[-1]),N); X0=np.stack([np.interp(tgt,L,q[:,i]) for i in range(3)],1); seg=tgt[1]-tgt[0]
rad=lambda k:(.0215+(.0085-.0215)*(k/(N-1))**1.2)*.80+.006
RAD=np.array([rad(k) for k in range(N)])
VEL=np.array([0,-(2*A.G.step)/A.G.T/24,0]) if kind=='walk' else np.zeros(3)
def pose_at(af):
    M=dict(fn(af)); 
    for b in names: M[b]=M[b].copy(); M[b][:3,3]-=VEL*af          # work in a frame that travels with her
    return M
def arm_of(M):
    a,b,c=[M[x][:3,3] for x in('RightArm','RightForeArm','RightHand')]; return np.stack([a,b,c,c+(c-b)/np.linalg.norm(c-b)*.16])
INW=np.array([.80,-.60,0])
def push(X,J):        # her own arm swings against the plait and moves it, always to the chest side
    for (p,q),R in zip(((J[0],J[1]),(J[1],J[2]),(J[2],J[3])),(.056,.044,.040)):
        t=np.clip(((X-p)@(q-p))/((q-p)@(q-p)),0,1); d=X-(p+t[:,None]*(q-p)); ax=(q-p)/np.linalg.norm(q-p); d-=ax*(d@ax)[:,None]; l=np.linalg.norm(d,axis=1)+1e-9; need=R+RAD+.003; w=INW-ax*(INW@ax); w/=np.linalg.norm(w)
        for j in np.nonzero((l<need)&(np.arange(N)>3)&(t>0.02))[0]:
            u=d[j]/l[j]; u=u+w*max(0,.55-u@w)*2; u/=np.linalg.norm(u); b_=d[j]@u; m=-b_+math.sqrt(max(b_*b_-l[j]**2+need[j]**2,0)); X[j]+=u*m; yield j,u*m
PRE=70; X=None; V=None; out=[]; Fr=[]
first=pose_at(1 if kind=='stand' else 1-PRE); vs,T=skin(first); 
def tie(T):      # where the root and the shoulder point want to be
    H_=T[ix['Head']]; C=T[ix['Spine2']]; h=lambda M,p:(M@np.append(p,1))[:3]; return h(H_,X0[0]),h(H_,X0[1]),h(C,X0[5]),h(C,X0[6])
C=T[ix['Spine2']]; X=(C@np.concatenate([X0,np.ones((N,1))],1).T).T[:,:3]; Xp=X.copy(); SUB=8; dt=1/24/SUB; prevv=vs; prevT=T; prevJ=arm_of(first)
for k in range(-PRE,n):
    af=k+1; af=max(af,1) if kind=='stand' else (max(af,1-PRE)); Mk=pose_at(af); vs,T=skin(Mk); J=arm_of(Mk)
    for s in range(SUB):
        u=(s+1)/SUB; v=prevv*(1-u)+vs*u; Tu=prevT*(1-u)+T*u; tree=BVHTree.FromPolygons(v.tolist(),FB) if s%4==0 else tree
        vel=(X-Xp)*.982; Xp=X.copy(); X=X+vel+np.array([0,0,-9.8])*dt*dt; a,b,c5,c6=tie(Tu); Ju=prevJ*(1-u)+J*u
        for it in range(14):
            X[0]=a; X[1]=b
            X[5]+=(c5-X[5])*.05; X[6]+=(c6-X[6])*.035
            for j in range(N-1):
                d=X[j+1]-X[j]; l=np.linalg.norm(d); e=(l-seg)/l*d; 
                if j==0: X[1]-=e*0
                elif j==1: X[2]-=e
                else: X[j]+=e*.5; X[j+1]-=e*.5
            for j in range(N-2):          # it is thick, so it bends only gently
                d=X[j+2]-X[j]; l=np.linalg.norm(d); mn=2*seg*.965
                if l<mn: e=d/l*(mn-l)*.5; X[j+2]+=e*(1 if j<1 else .5)*.6; X[j]-=e*.5*.6*(j>1)
            if it%3==2:
                for j in range(2,N):
                    h,nn,_,dist=tree.find_nearest(Vector(X[j]),.12)
                    if h is None: continue
                    r_=RAD[j]+.004+(.007 if X[j][2]<1.18 else 0); d=np.array(Vector(X[j])-h); sd=d.dot(np.array(nn)); 
                    if sd<r_: X[j]+=np.array(nn)*(r_-sd); Xp[j]+=(X[j]-Xp[j])*.25
                for j,m in push(X,Ju): Xp[j]+=m*.6
    prevv=vs; prevT=T; prevJ=J
    if k>=0: 
        fr=[]
        for j in range(N): h,nn,_,_=tree.find_nearest(Vector(X[j])); fr.append(np.array(nn)*.75+np.array([0,-.35,0]))
        fr=np.array(fr); 
        for _ in range(4): fr[1:-1]=(fr[:-2]+fr[1:-1]*2+fr[2:])/4
        out.append(X+VEL*(k+1)); Fr.append(fr)
out=np.array(out); Fr=np.array(Fr)
# take out tiny frame-to-frame jitter
f=lambda a:np.concatenate([a[:1],(a[:-2]+2*a[1:-1]+a[2:])/4,a[-1:]]); out=f(out); Fr=f(f(Fr)); np.savez(os.environ.get('CACHE','/home/user/cache')+f'/{kind}_plait.npz',X=out,F=Fr); print(kind,out.shape,'step',np.abs(np.diff(out,axis=0)).max().round(3),'end',out[0,-1].round(2))
