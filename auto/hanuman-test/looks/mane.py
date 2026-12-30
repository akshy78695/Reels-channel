"""Long hair in thick wavy locks: guides that fall over the posed head, shoulders and back, then many strands gathered round each guide."""
from fur import *
def hairline(p):
    return SC_AT(p)
def build(skin,M_head,rest_inv,mat,n=70000,length=.44,wave=.012,front=.5,seed=4,vol=1.,taper=.75,name='mane'):
    """M_head: 4x4 numpy, rest head space -> world. Hair is grown in world space on the posed body."""
    rng=np.random.default_rng(seed); hs=LK['HS']; T=M_head@rest_inv; R=T[:3,:3]; w=lambda p:p@R.T+T[:3,3]
    # posed collision surface
    Y=skin.Y; tr=BVHTree.FromPolygons([tuple(c) for c in Y],FACES)
    F=[f for f in FACES if SCALP[list(f)].max()>.4]; Tn=[]
    for f in F: Tn.append(f[:3]); Tn+= [(f[0],f[2],f[3])] if len(f)==4 else []
    Tn=np.array(Tn); A,B_,C=CO[Tn[:,0]],CO[Tn[:,1]],CO[Tn[:,2]]; ar=np.linalg.norm(np.cross(B_-A,C-A),axis=1)
    def sample(k):
        i=rng.choice(len(Tn),k*2,p=ar/ar.sum()); u,v=rng.random((2,k*2)); q=u+v>1; u[q],v[q]=1-u[q],1-v[q]; bc=np.stack([1-u-v,u,v],1); s=(SCALP[Tn[i]]*bc).sum(1); ok=np.nonzero(s>.35+.4*rng.random(k*2))[0][:k]; return (CO[Tn[i[ok]]]*bc[ok][:,:,None]).sum(1),(NRM[Tn[i[ok]]]*bc[ok][:,:,None]).sum(1)
    ng=420; st=30; Gp,Gn=sample(ng); ng=len(Gp); G=np.zeros((ng,st+1,3)); up=np.array([0,0,1.]); cy=S.HJ[1]
    for g in range(ng):
        p0,nr=Gp[g],Gn[g]/np.linalg.norm(Gn[g]); side=np.sign(p0[0]) or 1; hz=(p0[2]-EZ)/hs; fr=sm(cy-.01,cy-.09*hs,p0[1]); L=length*(.82+.30*rng.random())
        # combed back from the brow, out over the ears, then down
        d=np.array([side*(.25+.5*(1-fr)*sm(.0,.05,abs(p0[0]))),.95,.30*fr+.10]); d=d-nr*d.dot(nr)*.7+nr*.45*vol; d/=np.linalg.norm(d); q=w(p0); v=R@d; G[g,0]=q; ph=rng.random()*6.3; amp=wave*(.7+.6*rng.random()); s1=L/st; off=(.010+.016*rng.random())*vol
        for j in range(1,st+1):
            t=j/st; v=v+np.array([0,0,-1.])*(.13+.30*sm(.05,.4,t))+R@np.array([side*.05*(1-t),.03*(1-fr*front),0]); v/=np.linalg.norm(v); q=q+v*s1
            h,nn,_,dist=tr.find_nearest(Vector(q)); 
            if h is not None:
                h=np.array(h); nn=np.array(nn); dd=(q-h)@nn; need=off*min(1,t*7)+.002
                if dd<need and np.linalg.norm(q-h)<.12: q=q+nn*(need-dd); v=v-nn*min(0,v@nn)*.9; v/=np.linalg.norm(v)
            l=R.T@(q-T[:3,3]); xm=.081*hs                      # never across the face or in front of the throat
            if l[1]<cy-.030*hs and abs(l[0])<xm and l[2]<EZ+.055*hs: l[0]+=(side*xm-l[0])*min(1,.35+t*3); q=R@l+T[:3,3]
            G[g,j]=q
        # waves
        t=np.linspace(0,1,st+1); tg=np.gradient(G[g],axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9; a=np.cross(tg,up+np.array([0,.3,0])); a/=np.linalg.norm(a,axis=1)[:,None]+1e-9; b=np.cross(tg,a); G[g]+=(a*np.sin(ph+t*L*42)[:,None]+b*np.cos(ph+t*L*42)[:,None]*.6)*(amp*sm(.08,.55,t))[:,None]
    P0,N0=sample(n); n=len(P0); from scipy.spatial import cKDTree
    d,i=cKDTree(Gp).query(P0,k=3); pick=(rng.random(n)<.80); gi=np.where(pick,i[:,0],i[:,1]); D0=w(P0)-G[gi,0]; t=np.linspace(0,1,st+1)
    X=G[gi]+D0[:,None]*(1-.80*sm(.0,.65,t))[None,:,None]; rr=rng.normal(size=(n,3))*.0048*vol; X+=rr[:,None]*(sm(0,.25,t)*(1-taper*sm(.5,1,t)))[None,:,None]; fz=rng.normal(size=(n,3)); fly=(rng.random(n)<.05)*.018; X+=fz[:,None]*(fly[:,None]*t[None]**2*(np.abs(P0[:,0])>.03)[:,None])[:,:,None]
    # uneven ends
    cut=.80+.20*rng.random(n); m=np.linspace(0,1,24); X=np.stack([np.stack([X[:,:,c][np.arange(n)[:,None],np.clip((m[None]*cut[:,None]*st).astype(int),0,st-1)]*(1-((m[None]*cut[:,None]*st)%1))+X[:,:,c][np.arange(n)[:,None],np.clip((m[None]*cut[:,None]*st).astype(int)+1,0,st)]*((m[None]*cut[:,None]*st)%1) for c in range(3)],2)],0)[0]
    gc=rng.normal(size=ng)[gi]; col=np.array(LK['HAIR'])*(1+.20*gc[:,None]+.22*rng.normal(size=n)[:,None]); col=np.clip(col,.002,1); return curves(name,list(X),col,mat,.00040)
def hair_shader():
    m=hair_mat(); h=[x for x in m.node_tree.nodes if x.type=='BSDF_HAIR_PRINCIPLED'][0]; h.inputs['Roughness'].default_value=.26; h.inputs['Radial Roughness'].default_value=.42; h.inputs['Coat'].default_value=.1 if 'Coat' in h.inputs else 0; m.name='manem'; return m
