"""Short golden fur over the body, a cream ruff round the face, longer cheeks and crown."""
from han import *
def hair_mat():
    m=bpy.data.materials.new('furm'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); h=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Roughness'].default_value=.42; h.inputs['Radial Roughness'].default_value=.6
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; i=nt.nodes.new('ShaderNodeHairInfo'); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=.62; r.inputs[4].default_value=1.35; nt.links.new(i.outputs['Intercept'],r.inputs[0]); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; nt.links.new(a.outputs['Color'],mx.inputs[0]); nt.links.new(r.outputs[0],mx.inputs['Scale']); nt.links.new(mx.outputs[0],h.inputs['Color']); nt.links.new(h.outputs[0],o.inputs[0]); return m
def flow(p,n,head):
    """which way the fur lies"""
    if head:
        c=np.array([0,NOSE[1],NOSE[2]]); d=np.array([np.sign(p[0])*.10,.25,-1.0]) if p[2]<EZ+.03 else (p-c)/np.linalg.norm(p-c); 
    else: d=np.array([0,.05,-1.])
    d=d-n*d.dot(n); return d/(np.linalg.norm(d)+1e-9)
LEN=lambda p,fd: .010+.012*sm(.0,.03,fd)
def roots(n,sel,seed):
    rng=np.random.default_rng(seed); T=[]
    for f in FACES:
        f=list(f)
        if FUR[f].max()<.25 or not sel[f].any(): continue
        T.append(f[:3]); 
        if len(f)==4: T.append([f[0],f[2],f[3]])
    T=np.array(T); A,B_,C=CO[T[:,0]],CO[T[:,1]],CO[T[:,2]]; nr=np.cross(B_-A,C-A); ar=np.linalg.norm(nr,axis=1); i=rng.choice(len(T),n,p=ar/ar.sum()); u,v=rng.random((2,n)); q=u+v>1; u[q],v[q]=1-u[q],1-v[q]; bc=np.stack([1-u-v,u,v],1); f=((FUR*(1-SCALP))[T[i]]*bc).sum(1); k=rng.random(n)<f; i,bc=i[k],bc[k]; pos=(CO[T[i]]*bc[:,:,None]).sum(1); nn=(NRM[T[i]]*bc[:,:,None]).sum(1); nn/=np.linalg.norm(nn,axis=1)[:,None]; return pos,nn,T[i],bc,rng
def grow(n,sel,seed,head,ln,rad=.00034,st=5):
    pos,nn,tri,bc,rng=roots(n,sel,seed); from scipy.spatial import cKDTree
    m=max(20,len(pos)//28); cl=pos[rng.choice(len(pos),m,False)]; ci=cKDTree(cl).query(pos)[1]; cj=rng.normal(size=(m,3)); fd=face_d(pos) if head else np.full(len(pos),.1); fd=np.where(np.isfinite(fd),fd,.1)
    S_=[]; col=[]
    for i in range(len(pos)):
        p,nr=pos[i],nn[i]; d=flow(p,nr,head)+cj[ci[i]]*.13; d-=nr*d.dot(nr); d/=np.linalg.norm(d); L=ln(p,fd[i])*(.75+.5*rng.random()); lift=.52 if head else .50; q=p.copy()-nr*.0006; s=[q.copy()]; v=nr*lift*1.3+d*.8+rng.normal(size=3)*.07
        for j in range(st): v=v+(d*1.0+nr*(lift-.16*(j+1))+np.array([0,0,-.12]))*.45; v/=np.linalg.norm(v); q=q+v*L/st; s.append(q.copy())
        s=np.array(s); t=np.linspace(0,1,st+1)[:,None]; s=s+(cl[ci[i]]-p)*(.42 if head else .26)*t**1.5; S_.append(s)
        c=np.array(FURC)*(.80+.40*rng.random())+cj[ci[i]][0]*.018*np.array([1,.5,.12]); cr=(CRM[tri[i]]*bc[i]).sum() ; c=c*(1-cr)+np.array(CREAM)*(.85+.25*rng.random())*cr; col.append(np.clip(c,.01,1))
    return S_,np.array(col),pos,tri,bc
def curves(name,S_,col,mat,rad):
    c=bpy.data.hair_curves.new(name); c.add_curves([len(s) for s in S_]); c.position_data.foreach_set('vector',np.concatenate(S_).astype(np.float32).ravel()); k=len(S_[0]); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.tile(np.linspace(1,.18,k)*rad,len(S_)).astype(np.float32)); a=c.attributes.new('col','FLOAT_COLOR','CURVE'); a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype(np.float32).ravel()); c.materials.append(mat); return link(bpy.data.objects.new(name,c))
def to_head(o,r):
    hb=r.data.bones[P+'Head']; o.parent=r; o.parent_type='BONE'; o.parent_bone=P+'Head'; o.matrix_parent_inverse=(hb.matrix_local@Matrix.Translation((0,hb.length,0))).inverted(); return o
def headlen(p,fd):
    """a trimmed beard: short at its edge, fuller at the chin"""
    b=LK['beard']
    if LK.get('moust') and fd<.0 : return .0062*LK['HS']
    return b*(.45+.55*sm(.0,.018,fd))+b*.8*sm(.03*HSF,.0,abs(p[0]))*sm(MC[2]-.02,MC[2]-.05,p[2])+LK['ruff']*sm(.07*HSF,.11*HSF,abs(p[0]))
