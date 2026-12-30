"""All his fur, moved every frame with the skin under it; the tail; the brows."""
from fur import *
from han import _w
import dress as DR
CLOTH=lambda: (_w('Hips','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','Spine')>.5)&(CO[:,2]<DR.WZ)&(CO[:,2]>.375*LK['legk'])
BN=[P+b for b in ()]
class Coat:
    def __init__(s,obj,S_,tri,bc):
        s.o=obj; s.k=len(S_[0]); s.R=np.concatenate(S_).astype(np.float64); s.tri=tri; s.bc=bc; names=sorted({k for i in np.unique(tri) for k in S.W0[BI[i]] if k.startswith(P)}); ix={n:i for i,n in enumerate(names)}; W=np.zeros((len(CO),len(names)),np.float32)
        for i in np.unique(tri):
            for k,v in S.W0[BI[i]].items():
                if k.startswith(P): W[i,ix[k]]=v
        W/=W.sum(1)[:,None]+1e-9; w=(W[tri]*bc[:,:,None]).sum(1); s.names=names; s.w=w/w.sum(1)[:,None]
        s.D={k:np.stack([(d[tri]*bc[:,:,None]).sum(1)]*1)[0] for k,d in DELTA.items()}; s.D={k:v for k,v in s.D.items() if np.abs(v).max()>3e-4}
    def update(s,rig,vals,skin=None):
        X=s.R.reshape(-1,s.k,3).copy()
        for k,d in s.D.items():
            v=vals.get(k,0)
            if abs(v)>1e-4: X+=(d*v)[:,None]
        A=np.zeros((len(s.names),3,4))
        for i,n in enumerate(s.names): pb=rig.pose.bones[n]; A[i]=np.array(pb.matrix@pb.bone.matrix_local.inverted())[:3]
        M=np.tensordot(s.w,A,1); Y=np.einsum('nij,nkj->nki',M[:,:,:3],X)+M[:,None,:,3]
        if skin is not None: Y=Y+(skin.off[s.tri]*s.bc[:,:,None]).sum(1)[:,None]
        s.o.data.position_data.foreach_set('vector',Y.astype(np.float32).ravel()); s.o.data.update_tag()
def bodylen(p,fd):
    l=.0060; z=p[2]; chest=math.exp(-((p[0])/.075)**2)*sm(.86,.98,z)*sm(1.24,1.16,z)*(1 if p[1]<0 else 0); l+=.003*chest; l+=.003*sm(.30,.42,abs(p[0]))*(1-sm(.50,.55,abs(p[0]))); return l
def coat(r,nh=90000,nb=150000):
    m=hair_mat(); out=[]
    if nh and LK['beard']: S_,c,_,t,b=grow(nh,HD>.5,3,True,headlen); out.append(Coat(curves('furh',S_,c,m,.00042),S_,t,b))
    if nb and LK['bodyfur']:
        cl=CLOTH(); S_,c,_,t,b=grow(nb,(HD<=.5)&~cl,5,False,bodylen,st=4); out.append(Coat(curves('furb',S_,c,m,.00046),S_,t,b))
    # brows
    S_,c,t,b=[],[],[],[]; rng=np.random.default_rng(8); from scipy.spatial import cKDTree; tr=cKDTree(CO)
    for sg in(1,-1):
        for i in range(LK['browL'][5]):
            u=rng.random(); bl=LK['browL']; x=sg*(bl[0]+bl[1]*u)*HSF; z=EZ+ER*1.02+.0075+bl[2]*(u/.62 if u<.62 else 1-((u-.62)/.38)**1.6*1.9)+rng.normal()*bl[3]*(1.0-.78*u)*(.70+.30*sm(0,.2,u))*.85-(.007*(1-u) if LK['brow'] else 0); h=TREE.ray_cast(Vector((x,-.8,z)),Vector((0,1,0))); p=np.array(h[0]); n=np.array(h[1]); d=np.array([sg*(.55+.5*u),0,.55-1.0*u])+rng.normal(size=3)*.12; d-=n*d.dot(n); d/=np.linalg.norm(d); L=bl[4]*(1-.35*u)*(.7+.5*rng.random()); q=p-n*.0004; s_=[q.copy()]
            for j in range(5): v=d+n*(.42-.13*j); v/=np.linalg.norm(v); q=q+v*L/5; s_.append(q.copy())
            S_.append(np.array(s_)); c.append(np.array(LK['browC'])*(.8+.5*rng.random())); dd,ii=tr.query(p,k=3); w=1/(dd+1e-4)**2; t.append(ii); b.append(w/w.sum())
    out.append(Coat(curves('browf',S_,np.array(c),m,.00052),S_,np.array(t),np.array(b))); return out,m
class Tail:
    """a furry tube along a curve that is set afresh every frame"""
    def __init__(s,m,n=36000,seed=11):
        rng=np.random.default_rng(seed); s.nu,s.nv=22,90; vs=np.zeros((s.nu*s.nv,3)); fs=[(j*s.nu+i,j*s.nu+(i+1)%s.nu,(j+1)*s.nu+(i+1)%s.nu,(j+1)*s.nu+i) for j in range(s.nv-1) for i in range(s.nu)]; s.o=mesh('tail',vs,fs,[plain('tailm',tuple(v*.6 for v in FURC),.7)]); s.u=rng.random(n)**.92; s.a=rng.random(n)*2*math.pi; s.k=5; s.L=(.022+.045*sm(.86,.99,s.u))*(.75+.5*rng.random(n)); nc=n//26; ci=rng.integers(0,nc,n); cu=rng.random(nc); ca=rng.random(nc)*2*math.pi; from scipy.spatial import cKDTree
        ci=cKDTree(np.stack([cu*26,np.cos(ca),np.sin(ca)],1)).query(np.stack([s.u*26,np.cos(s.a),np.sin(s.a)],1))[1]; s.cl=rng.normal(size=(nc,3))[ci]; s.rn=rng.normal(size=(n,3)); s.sp=rng.random(n); col=np.array(FURC)*(.82+.38*s.sp[:,None]); tip=sm(.86,.93,s.u)[:,None]; col=col*(1-tip)+np.array([.30,.085,.015])*tip; s.h=curves('furt',[np.zeros((s.k,3)) for _ in range(n)],col,m,.00048)
    def update(s,ctrl):
        from scipy.interpolate import CubicSpline
        ctrl=np.asarray(ctrl); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(ctrl,axis=0),axis=1))]); cs=CubicSpline(L/L[-1],ctrl); R=lambda u:(.027-.012*u)*(1-sm(.97,1.0,u)*.8)
        U=np.linspace(0,1,s.nv); C=cs(U); T=cs(U,1); T/=np.linalg.norm(T,axis=1)[:,None]; A=np.zeros_like(C); a=np.cross(T[0],[1.,0,0]); a/=np.linalg.norm(a); A[0]=a
        for j in range(1,s.nv): a=A[j-1]-T[j]*A[j-1].dot(T[j]); A[j]=a/np.linalg.norm(a)
        B=np.cross(T,A); th=np.linspace(0,2*math.pi,s.nu,endpoint=False); V=C[:,None]+(A[:,None]*np.cos(th)[None,:,None]+B[:,None]*np.sin(th)[None,:,None])*R(U)[:,None,None]; s.o.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); s.o.data.update()
        f=lambda X:np.stack([np.interp(s.u,U,X[:,i]) for i in range(3)],1); c,t,a,b=f(C),f(T),f(A),f(B); o=a*np.cos(s.a)[:,None]+b*np.sin(s.a)[:,None]; p=c+o*R(s.u)[:,None]*.97; X=np.zeros((len(p),s.k,3)); X[:,0]=p; d=t*.95+(o*(s.cl[:,:1]*.16+.30)+b*s.cl[:,1:2]*.14+a*s.cl[:,2:3]*.14)+s.rn*.06
        for j in range(1,s.k): v=d+o*(.30-.13*j); v/=np.linalg.norm(v,axis=1)[:,None]; X[:,j]=X[:,j-1]+v*(s.L/(s.k-1))[:,None]
        s.h.data.position_data.foreach_set('vector',X.astype(np.float32).ravel()); s.h.data.update_tag()
