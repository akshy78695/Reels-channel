"""Her hair: centre-parted strands drawn back to the nape, loose tendrils at the temples, a long plait that comes over her right shoulder, jasmine (gajra)."""
from girl import *
Hc=np.array([0.,S.HJ[1]-.004,0]); ez=float(EYES['l'][0][2]); top=float(CO[:,2].max()); U=top-ez; hk=S.HS/1.36
LINE=[(0,.66),(25,.63),(42,.55),(56,.38),(66,.18),(76,-.02),(84,-.10),(92,.10),(104,.12),(116,-.06),(130,-.36),(150,-.58),(180,-.64)]
CY=float((CO[HD>.9][:,1].min()+CO[HD>.9][:,1].max())/2)
def hl(c):
    ph=np.degrees(np.arctan2(np.abs(c[...,0]),-(c[...,1]-CY))); t=(c[...,2]-ez)/U; return t-np.interp(ph,[a for a,_ in LINE],[b for _,b in LINE])
NAPE=np.array([-.012,CO[(HD>.5)&(np.abs(CO[:,0])<.02)&(np.abs(CO[:,2]-(ez-.075*hk))<.02)][:,1].max()+.018,ez-.085*hk])
def head_roots(n,seed=5):
    rng=np.random.default_rng(seed); T=[]
    for f in FACES:
        f=list(f)
        if HD[f].min()<.5 or hl(CO[f].mean(0))<-.10: continue
        T.append(f[:3]); 
        if len(f)==4: T.append([f[0],f[2],f[3]])
    T=np.array(T); A,B_,C=CO[T[:,0]],CO[T[:,1]],CO[T[:,2]]; nr=np.cross(B_-A,C-A); ar=np.linalg.norm(nr,axis=1); nr/=ar[:,None]; out,on=[],[]
    while sum(map(len,out))<n:
        i=rng.choice(len(T),20000,p=ar/ar.sum()); u,v=rng.random((2,20000)); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; q=A[i]+(B_[i]-A[i])*u[:,None]+(C[i]-A[i])*v[:,None]; k=hl(q)+.018*np.sin(np.arctan2(q[:,0],-q[:,1]+CY)*13); ok=k>0; out.append(q[ok]); on.append(nr[i][ok])
    return np.concatenate(out)[:n],np.concatenate(on)[:n],rng
def strands(name,S_,mat,r,r0=.00022,r1=.00010):
    c=bpy.data.hair_curves.new(name); c.add_curves([len(s) for s in S_]); pts=np.concatenate(S_).astype(np.float32); c.position_data.foreach_set('vector',pts.ravel())
    rad=np.concatenate([np.concatenate([[r0*.75],np.linspace(r0,r1,len(s)-1)]) for s in S_]).astype(np.float32); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',rad); c.materials.append(mat); o=link(bpy.data.objects.new(name,c))
    hb=r.data.bones[P+'Head']; o.parent=r; o.parent_type='BONE'; o.parent_bone=P+'Head'; o.matrix_parent_inverse=(hb.matrix_local@Matrix.Translation((0,hb.length,0))).inverted(); return o
def hair_mat(name,rgb,rough=.30):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); h=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Color'].default_value=(*rgb,1); h.inputs['Roughness'].default_value=rough; h.inputs['Radial Roughness'].default_value=.45; nt.links.new(h.outputs[0],o.inputs[0]); return m
def scalp_hair(r,mat,n=17000):
    R,Nn,rng=head_roots(n); R2,N2,_=head_roots(n*3,seed=9); k=(np.abs(R2[:,0])<.022)&(R2[:,1]<CY+.05); R=np.concatenate([R,R2[k]]); Nn=np.concatenate([Nn,N2[k]]); n=len(R); out=[]; nc=260; cl=rng.choice(n,nc); from scipy.spatial import cKDTree
    ci=cKDTree(R[cl]*np.array([1.6,1,1])).query(R*np.array([1.6,1,1]))[1]; cph=rng.random(nc)*6.3; clift=rng.random(nc)
    for i in range(n):
        q=R[i].copy(); side=1 if q[0]>=0 else -1; h0=float(hl(q)); s=[q.copy()]; d=None; tot=np.linalg.norm(NAPE-q)*1.13+.01; st=15; j_=ci[i]
        lift=(.004+.010*sm(.45,1,(q[2]-ez)/U)*sm(.004,.04,abs(q[0]))+.016*sm(0,.25,h0)*sm(.0,.05,abs(q[0])+.6*max(0,q[1]-CY))+.004*clift[j_]+.003*rng.random())*hk
        for j in range(st):
            t=(j+1)/st; aim=NAPE+np.array([side*.018*(1-t),0,0])-q; aim/=np.linalg.norm(aim)+1e-9
            sweep=np.array([side*.95,-.10,-.30])*max(0,1-t*1.75)*(1 if R[i][1]<CY+.02 else .25)*(.42+.58*sm(.004,.03,abs(R[i][0]))); wav=np.array([0,0,1.])*.16*math.sin(cph[j_]+t*7)
            _,n_,_,_=TREE.find_nearest(Vector(q)); n_=np.array(n_); v=aim+sweep+wav; v-=n_*v.dot(n_); v/=np.linalg.norm(v)+1e-9; d=v if d is None else d*.5+v*.5; d/=np.linalg.norm(d); q=q+d*tot/st; h_,n_,_,_=TREE.find_nearest(Vector(q)); n_=np.array(n_)
            if q[1]>CY+.03 and q[2]<ez-.05*hk: pass
            q=np.array(h_)+n_*lift*min(1,t*4)*(1-.35*sm(.75,1,t)); s.append(q.copy())
        s=np.array(s); s[1:]+=(R[cl[j_]]-R[i])*np.linspace(.08,.30,st)[:,None]*np.array([.5,.5,.8]); s[-1]=s[-1]*.4+NAPE*.6; out.append(s)
    # tendrils: two soft locks at each temple, and fine loose hairs along the edge
    for side in (1,-1):
        for lk in range(2):
            ang=math.radians([60,72][lk]); base=Hc*0; zt=np.interp(math.degrees(ang),[a for a,_ in LINE],[b for _,b in LINE])*U+ez+.010
            h=TREE.ray_cast(Vector((side*math.sin(ang)*.4,CY-math.cos(ang)*.4,zt)),Vector((-side*math.sin(ang),math.cos(ang),0))); p0=np.array(h[0]); nn=np.array(h[1]); L=[.105,.150][lk]*hk; ph=rng.random()*6
            for k in range([90,120][lk]):
                q=p0+rng.normal(size=3)*.0016; s=[q.copy()]; 
                for j in range(18):
                    u=(j+1)/18; w=.006*hk*math.sin(ph+u*6.5)*u; spread=rng.normal(size=3)*.00035; c=p0+nn*(.006+.012*math.sin(min(1,u*1.3)*2.0))*hk+np.array([side*(.010*u+w),-.004*u+w*.6,-L*u]); h_,n_,_,_=TREE.find_nearest(Vector(c)); n_=np.array(n_); dd=(c-np.array(h_)).dot(n_)
                    if dd<.005: c=np.array(h_)+n_*.005
                    s.append(c+(s[0]-p0)*(1.6*math.sin(math.pi*min(1,u*.9+.1))+.15)+spread*(1-u))
                out.append(np.array(s))
    for i in np.nonzero((hl(R)<.035)&(R[:,1]<CY+.02))[0][:500]:
        nn=Nn[i]; d=NAPE-R[i]; d-=nn*d.dot(nn); d/=np.linalg.norm(d); d=d*.7+rng.normal(size=3)*.5+nn*.25; q=R[i].copy(); s=[q.copy()]; ln=(.010+.020*rng.random())*hk
        for j in range(5): d=d/np.linalg.norm(d)+rng.normal(size=3)*.12; q=q+d/np.linalg.norm(d)*ln/5; h_,n_,_,_=TREE.find_nearest(Vector(q)); n_=np.array(n_); dd=(q-np.array(h_)).dot(n_); q=q if dd>.001 else np.array(h_)+n_*.0012; s.append(q.copy())
        out.append(np.array(s))
    return strands('hair',out,mat,r)
def scalp_cap(r,mat):
    """dark skin under the hair so no scalp shines through"""
    k=[f for f in FACES if HD[list(f)].min()>.4 and hl(CO[list(f)]).min()>.015 and (np.abs(CO[list(f)][:,0]).min()>.017 or CO[list(f)][:,1].mean()>CY+.06)]; u=sorted({i for f in k for i in f}); m={a:b for b,a in enumerate(u)}; nr=np.zeros_like(CO)
    for f in FACES: n=np.cross(CO[f[1]]-CO[f[0]],CO[f[2]]-CO[f[0]]); nr[list(f)]+=n
    nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-12; o=mesh('cap',CO[u]+nr[u]*.0012,[[m[i] for i in f] for f in k],[mat]); rigged(o,r,P+'Head'); return o
def plait_mesh(path,rad,turns,mat,flat=.72,nseg=12,up=None,sub=6):
    """3-strand plait around a centre line. Returns function(path, normals) -> vertices, and faces, so it can be re-posed every frame."""
    pass
class Plait:
    """long plait: a chain of points; 3 woven bundles built around it. verts(path,front) gives the mesh for any chain shape."""
    def __init__(s,n=150,nseg=14,turns=9.5,r0=.0215,r1=.0085): s.n,s.k,s.turns,s.r0,s.r1=n,nseg,turns,r0,r1; s.faces=[]; \
        [s.faces.append((b*n*nseg+i*nseg+k,b*n*nseg+i*nseg+(k+1)%nseg,b*n*nseg+(i+1)*nseg+(k+1)%nseg,b*n*nseg+(i+1)*nseg+k)) for b in range(3) for i in range(n-1) for k in range(nseg)]
    def verts(s,path,front):
        from scipy.interpolate import CubicSpline
        path=np.asarray(path); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); cs=CubicSpline(L/L[-1],path); u=np.linspace(0,1,s.n); C=cs(u); T=cs(u,1); T/=np.linalg.norm(T,axis=1)[:,None]; F=CubicSpline(L/L[-1],front)(u); F-=T*(F*T).sum(1)[:,None]; F/=np.linalg.norm(F,axis=1)[:,None]; W_=np.cross(T,F)
        R=(s.r0+(s.r1-s.r0)*u**1.2)*(1-.75*sm(.90,1,u))*(.60+.40*sm(0,.05,u)); a=np.linspace(0,2*math.pi,s.k,endpoint=False); out=[]
        for b in range(3):
            ph=2*math.pi*(s.turns*u+b/3); cx=R*.95*np.sin(ph); cy=R*.42*np.sin(2*ph); c=C+W_*cx[:,None]+F*cy[:,None]; t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; f=F-t*(F*t).sum(1)[:,None]; f/=np.linalg.norm(f,axis=1)[:,None]; w=np.cross(t,f)
            out.append((c[:,None]+w[:,None]*(np.cos(a)*.80)[None,:,None]*R[:,None,None]+f[:,None]*(np.sin(a)*.62)[None,:,None]*R[:,None,None]).reshape(-1,3))
        return np.concatenate(out)
def plait_mat(name,rgb):
    x=NT(name); uv=x.n('ShaderNodeUVMap').outputs[0]; mp=x.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(46,5,1); x.l(uv,mp.inputs[0]); n=x.noise(mp.outputs[0],1.6,3,.55); c=x.ramp(n,[(.30,tuple(v*.35 for v in rgb)),(.72,tuple(v*1.9 for v in rgb))]); x.set(Base_Color=c,Roughness=.34,Specular_IOR_Level=.55,Anisotropic=.6,Normal=x.bump(n,.85,.0022)); return x.m
def uv_grid(o,n,k,parts=1):
    uv=o.data.uv_layers.new(name='UVMap'); i=0
    for p in o.data.polygons:
        for li,v in zip(p.loop_indices,p.vertices):
            q=v%(n*k); a,b=divmod(q,k); uu=b/k
            uv.data[li].uv=(uu if not (b==0 and max(x%k for x in p.vertices)==k-1) else 1.0,a/n)
