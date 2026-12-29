"""Do her feet slide or sink? Tracks sole points of the posed mesh while they are on the ground."""
import numpy as np, act as A, walk as K, stylise as S
P=S.P; w=S.body['w']; body=S.W('body')>0; names=K.ORDER
idx=[i for i in np.nonzero(body)[0] if S.BODY[i,2]<.012 and any(k.endswith(('Foot','ToeBase')) for k in w[i])]
W=np.array([[w[i].get(P+b,0) for b in names] for i in idx]); C=np.c_[S.BODY[idx],np.ones(len(idx))]; L=S.BODY[idx][:,0]>0; Q=[]
for f in range(1,138): M=A.walk_pose(f); T=np.stack([M[b]@np.linalg.inv(K.RM[b]) for b in names]); Q.append(np.einsum('vb,bij,vj->vi',W,T,C)[:,:3])
Q=np.array(Q); z=Q[...,2]; print('lowest point over the walk (mm)',round(z.min()*1000,1)); d=np.linalg.norm(np.diff(Q,axis=0)[...,:2],axis=2); on=(z[:-1]<.004)&(z[1:]<.004); print('sideways/forward slip of points touching the ground, per frame: median %.2f mm, 95%% %.2f mm, max %.1f mm; body moves %.1f mm a frame'%(np.median(d[on])*1000,np.percentile(d[on],95)*1000,d[on].max()*1000,2*A.G.step/A.G.T/24*1000))
g=[(z[f][L].min()*1000,z[f][~L].min()*1000) for f in range(137)]; print('higher of the two feet at least touching every frame:',max(min(a) for a in g).__round__(1),'mm')
import sys
if len(sys.argv)>1:
    for f in range(4,34):
        zl,zr=z[f][L],z[f][~L]; print(f+1,'L %.0f R %.0f'%(zl.min()*1000,zr.min()*1000),'slipL %.0f slipR %.0f'%tuple(max([0]+list((d[f][s]*1000)[on[f][s]])) for s in(L,~L)),'phase %.2f'%(((f/24+A.PH0)/A.G.T)%1), 'where', S.BODY[idx][L][zl.argmin()].round(2), S.BODY[idx][~L][zr.argmin()].round(2))
