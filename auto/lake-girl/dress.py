"""Her clothes: a teal blouse cut from her own shape, the pleated lower saree, and the drape that crosses to the left shoulder and hangs behind. The last two are real cloth simulations."""
from girl import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree
TX='/home/user/lk/tex/'
TWT=sum(S.W(P+b) for b in('Spine','Spine1','Spine2','Hips','LeftUpLeg','RightUpLeg','LeftShoulder','RightShoulder','Neck'))[BI]
NR=np.zeros_like(CO)
for f in FACES: n=np.cross(CO[f[1]]-CO[f[0]],CO[f[2]]-CO[f[0]]); NR[list(f)]+=n
NR/=np.linalg.norm(NR,axis=1)[:,None]+1e-12
def img(x,f,nc=False,vec=None,ext='REPEAT'):
    t=x.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(TX+f+'.png',check_existing=True); t.extension=ext
    if nc: t.image.colorspace_settings.name='Non-Color'
    if vec is not None: x.l(vec,t.inputs['Vector'])
    return t.outputs['Color']
def silk(x,col,zari,fine=True,trans=.12):
    """silk with metal thread: base colour, sheen, woven gold that glints"""
    uv=x.n('ShaderNodeUVMap').outputs[0]; w=x.n('ShaderNodeTexWave'); w.inputs['Scale'].default_value=260; x.l(uv,w.inputs['Vector']); g=x.mix(zari,col,(.95,.60,.20),'MULTIPLY'); gold=x.mix(zari,col,(.86,.53,.17))
    x.set(Base_Color=gold,Metallic=x.math('MULTIPLY',zari,.85),Roughness=x.math('SUBTRACT',.46,x.math('MULTIPLY',zari,.16)),Sheen_Weight=.25,Sheen_Roughness=.4,Specular_IOR_Level=.45,Normal=x.bump(x.math('ADD',x.math('MULTIPLY',zari,1.0),x.math('MULTIPLY',w.outputs['Fac'],.12)),.35,.0009)); x.put(x.b.inputs['Sheen Tint'],(1,.80,.5))
    if trans:
        t=x.n('ShaderNodeBsdfTranslucent'); x.put(t.inputs[0],gold); m=x.n('ShaderNodeMixShader'); m.inputs[0].default_value=trans; x.l(x.b.outputs[0],m.inputs[1]); x.l(t.outputs[0],m.inputs[2]); x.l(m.outputs[0],x.out.inputs[0])
    return x.m
def comb(x,a,b): c=x.n('ShaderNodeCombineXYZ'); x.put(c.inputs[0],a); x.put(c.inputs[1],b); return c.outputs[0]
def saree_mat(name,edges,pallu=None,B_=.085):
    """uv.x across the cloth in metres, uv.y along it. edges: positions (attribute 'e' = distance to the nearest woven edge, metres)."""
    x=NT(name); uv=x.n('ShaderNodeUVMap').outputs[0]; s=x.n('ShaderNodeSeparateXYZ'); x.l(uv,s.inputs[0]); u,v=s.outputs[0],s.outputs[1]
    vb=comb(x,x.math('DIVIDE',u,.17),x.math('DIVIDE',v,.17)); c,z=img(x,'body',vec=vb),img(x,'body_m',True,vb)
    e=x.attr('e'); al=v if edges=='v' else u; ve=comb(x,x.math('DIVIDE',e,B_),x.math('DIVIDE',al,B_*2)); k=x.math('LESS_THAN',e,B_*.985); c=x.mix(k,c,img(x,'border',vec=ve)); z=x.math('MULTIPLY_ADD',k,0,z) if False else x.mix(k,z,img(x,'border_m',True,ve))
    if pallu: pe=x.attr('pe'); vp=comb(x,x.math('DIVIDE',u,.21),x.math('SUBTRACT',1,x.math('DIVIDE',pe,.21))); k2=x.math('MULTIPLY',x.math('LESS_THAN',pe,.2095),x.math('GREATER_THAN',e,B_*.13)); c=x.mix(k2,c,img(x,'pallu',vec=vp)); z=x.mix(k2,z,img(x,'pallu_m',True,vp))
    bw=x.n('ShaderNodeRGBToBW'); x.l(z,bw.inputs[0]); return silk(x,c,bw.outputs[0])
# ------------------------------------------------------------ blouse
def finer(co,nr,fs,w):
    """split every face once so cut lines follow a smooth curve"""
    co,nr=[*co],[*nr]; w=[dict(q) for q in w]; E={}; out=[]
    def avg(ix):
        q={}
        for i in ix:
            for k,v in w[i].items(): q[k]=q.get(k,0)+v/len(ix)
        co.append(np.mean([co[i] for i in ix],0)); nr.append(np.mean([nr[i] for i in ix],0)); w.append(q); return len(co)-1
    for f in fs:
        n=len(f); e=[E.setdefault(tuple(sorted((f[i],f[(i+1)%n]))),None) for i in range(n)]; m=[]
        for i in range(n):
            k=tuple(sorted((f[i],f[(i+1)%n])))
            if E[k] is None: E[k]=avg(k)
            m.append(E[k])
        c=avg(f); out+=[(f[i],m[i],c,m[i-1]) for i in range(n)]
    nr=np.array(nr); return np.array(co),nr/np.linalg.norm(nr,axis=1)[:,None],out,w
UNDER=[]
def blouse(r):
    arm=S.D['bones']; bz=[{k:v for k,v in S.body['w'][i].items() if k.startswith(P)} for i in BI]; armw=np.array([sum(q.get(P+s+b,0) for s in('Left','Right') for b in('Arm','ForeArm')) for q in bz]); A,B_=arm[P+'LeftArm']['h'],arm[P+'LeftForeArm']['h']; ax=(B_-A)/np.linalg.norm(B_-A)
    def cutf(C):          # metres inside the garment's edge
        X=np.abs(C[:,0]); t=(np.stack([X,C[:,1],C[:,2]],1)-A)@ax; fz=1.166+1.12*(np.sqrt(np.maximum(0,X-.006)**2+.030**2)-.030)+1.1*np.maximum(0,X-.070); bzk=1.205+.90*(np.sqrt(X**2+.04**2)-.04)+.9*np.maximum(0,X-.075); m=sm(-.030,.004,C[:,1]); neck=(fz*(1-m)+bzk*m-C[:,2])*.74; return np.minimum(np.minimum(.118-t,neck),C[:,2]-.945),t
    cut,t=cutf(CO); UNDER.clear(); UNDER.extend(np.nonzero((cut>.046)&(HD<.3)&(t<.085))[0].tolist()); keep=(cut>-.020)&~((armw>.02)&(t>.14))&(HD<.3); k=[f for f in FACES if keep[list(f)].all()]; u=sorted({i for f in k for i in f}); m={a:b for b,a in enumerate(u)}
    C1,N1,fs,W1=finer(CO[u],NR[u],[[m[i] for i in f] for f in k],[bz[i] for i in u]); T1=np.array([sum(q.get(P+b,0) for b in('Spine','Spine1','Spine2','Hips')) for q in W1]); cut,_=cutf(C1)
    ad=[set() for _ in C1]
    for f in fs:
        for a,b in zip(f,f[1:]+f[:1]): ad[a].add(b); ad[b].add(a)
    ad=[np.array(list(a)) for a in ad]
    for sg in(1,-1):          # one smooth, plain shape under the cloth
        q=np.nonzero((C1[:,0]*sg>.02)&(C1[:,2]>1.03)&(C1[:,2]<1.17)&(np.abs(C1[:,0])<.13))[0]; tip=C1[q[np.argmin(C1[q,1])]]; near=np.nonzero(np.linalg.norm(C1-tip,axis=1)<.058)[0]; wt=1-sm(.030,.058,np.linalg.norm(C1[near]-tip,axis=1))
        for _ in range(160): C1[near]+=(np.array([C1[ad[i]].mean(0) for i in near])-C1[near])*wt[:,None]*.9
    N1=np.zeros_like(C1)
    for f in fs: nn=np.cross(C1[f[1]]-C1[f[0]],C1[f[2]]-C1[f[0]]); N1[list(f)]+=nn
    N1/=np.linalg.norm(N1,axis=1)[:,None]+1e-12; co=C1+N1*.0055
    # let the cloth bridge the hollows
    adj=[[] for _ in co]
    for f in fs:
        f=list(f)
        for a,b in zip(f,f[1:]+f[:1]): adj[a].append(b); adj[b].append(a)
    lo=co.copy()
    for _ in range(34):
        q=np.array([lo[a].mean(0) for a in adj]); w=(T1>.6)[:,None]*.6; lo=lo+(q-lo)*w
    out=((lo-co)*N1).sum(1); co=co+N1*np.maximum(0,out)[:,None]
    # slide the edge vertices onto the exact cut line so the hem is clean
    c=cut
    x=NT('blouse'); uvn=x.n('ShaderNodeUVMap').outputs[0]; col,z=img(x,'blouse',vec=uvn),img(x,'blouse_m',True,uvn); cu=x.attr('cut'); band=x.math('MULTIPLY',x.math('GREATER_THAN',cu,-.001),x.math('LESS_THAN',cu,.0125)); st=x.math('MULTIPLY',x.math('GREATER_THAN',cu,.015),x.math('LESS_THAN',cu,.0175)); g=x.math('MAXIMUM',band,st); bw=x.n('ShaderNodeRGBToBW'); x.l(z,bw.inputs[0]); mt=silk(x,x.mix(g,col,(.70,.42,.12)),x.math('MAXIMUM',bw.outputs[0],g),trans=0)
    al=x.math('GREATER_THAN',cu,-.0005); x.set(Alpha=al)
    o=mesh('blouse',co,fs,[mt]); fattr(o,'cut',c); uv=o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        n=p.normal
        for li,v in zip(p.loop_indices,p.vertices): q=co[v]; aa=math.atan2(q[0],-(q[1]+.03)); uv.data[li].uv=(aa*.125/.075,q[2]/.075) if abs(q[0])<.135 else ((q-A)@ax/.075 if q[0]>0 else (np.array([-q[0],q[1],q[2]])-A)@ax/.075,q[1]/.075)
    rigged(o,r,W1); s=o.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=1; s=o.modifiers.new('th','SOLIDIFY'); s.thickness=.002; s.offset=1; return o
# ------------------------------------------------------------ lower saree with front pleats
def ring(z,n=720):
    """body cross-section at height z as radius by angle (0 = front, + = her left)"""
    a=np.linspace(-math.pi,math.pi,n,endpoint=False); out=[]
    for t in a:
        d=Vector((math.sin(t),-math.cos(t),0)); h=TREEB.ray_cast(Vector((0,CYB,z))+d*.8,-d); out.append((Vector(h[0])-Vector((0,CYB,z))).length if h[0] is not None else 0)
    return a,np.array(out)
CYB=-.03; TREEB=BVHTree.FromPolygons([tuple(c) for c in CO],[f for f in FACES if TWT[list(f)].min()>.4])
WZ=.965; HEM=.082
def skirt(r,nu=200,nv=60):
    z_=[WZ,.93,.90,.86,.82,.78]; rad=[]
    for z in z_: a,q=ring(z); rad.append(np.maximum(q,.06))
    th=np.linspace(-math.pi,math.pi,nu,endpoint=False); base=[]
    from scipy.ndimage import gaussian_filter1d
    for q in rad: q=gaussian_filter1d(q,14,mode='wrap'); base.append(np.interp(th,a,q,period=2*math.pi))
    base=np.array(base)
    pc=.10; np_=9; pw=.74          # pleats a little to her left of centre
    pl=np.clip((th-pc+pw)/(2*pw),0,1); infront=(th>pc-pw)&(th<pc+pw); ph=pl*np_*2*math.pi; fold=np.where(infront,.5-.5*np.cos(ph),0)*np.minimum(1,np.minimum(pl,1-pl)*9)
    side=.5+.5*np.sin(th*7+1.3); vs=[]; Vm=[]; zz=WZ-(WZ-HEM)*np.linspace(0,1,nv)
    hem_a,hem_b=.225,.205
    for z in zz:
        t=(WZ-z)/(WZ-HEM); 
        if z>.78: q=np.array([np.interp(-z,[-x for x in z_],base[:,i]) for i in range(nu)])
        else:
            u=(.78-z)/(.78-HEM); e=1/np.sqrt((np.sin(th)/hem_a)**2+(np.cos(th)/hem_b)**2); q=base[-1]*(1-u)+e*u; q=q+.012*math.sin(math.pi*min(1,u*1.4))
        q=q+.007+fold*(.004+.022*t**.8)+(1-infront)*side*.012*t; sk=np.where(infront,.010*np.sin(ph)*t,0)/q        # folds lean to one side like real pleats
        for i in range(nu): a2=th[i]+sk[i]; vs.append((q[i]*math.sin(a2),CYB-q[i]*math.cos(a2),z))
    vs=np.array(vs); G=vs.reshape(nv,nu,3); fs=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)]
    o=mesh('skirt',vs,fs,[saree_mat('sareeA','u')]); arc=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.concatenate([G[-1],G[-1][:1]]),axis=0),axis=1))]); arc*=round(arc[-1]/.17)*.17/arc[-1]
    uv=o.data.uv_layers.new(name='UVMap'); q=0
    for p in o.data.polygons:
        i=p.vertices[0]%nu; j=p.vertices[0]//nu
        for li,(a_,b_) in zip(p.loop_indices,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): uv.data[li].uv=(arc[a_],zz[b_])
    fattr(o,'e',np.repeat(zz-HEM,nu)); GO=float(os.environ.get('GOAL','.05')); pin=np.repeat(np.maximum(np.where(zz>WZ-.05,1.,np.clip(1-(WZ-.05-zz)/.10,0,1)*.55),GO),nu)
    g=o.vertex_groups.new(name='pin'); [g.add([i],float(v),'REPLACE') for i,v in enumerate(pin) if v>0]
    hipw=[{P+'Hips':1.}]*len(vs); wn=near_weights(vs); t=np.repeat((WZ-zz)/(WZ-HEM),nu); w=[]
    for i in range(len(vs)):
        f=sm(.0,.25,t[i]); q=dict(wn[i]) if t[i]<.22 else {P+'Hips':.5,P+'LeftUpLeg':.25,P+'RightUpLeg':.25}; w.append(q)
    rigged(o,r,w); return o
# ------------------------------------------------------------ drape: waist -> chest -> left shoulder -> back
def onbody(p,off):
    h,n,_,_=TREEB.find_nearest(Vector(p)); h,n=np.array(h),np.array(n); return h+n*off
def drape(r,nw=44,hang=.80):
    """two guide edges over the body; the cloth is stretched between them"""
    # (upper edge, lower edge) from her right side, across the front, to the left shoulder. x is her left
    up=[(-.160,.030,.995),(-.150,-.090,1.035),(-.085,-.170,1.085),(-.010,-.175,1.135),(.050,-.130,1.195),(.082,-.066,1.250),(.092,-.010,1.272),(.094,.045,1.255)]
    lo=[(-.170,.030,.905),(-.170,-.100,.915),(-.080,-.180,.935),(.050,-.185,.975),(.120,-.160,1.050),(.140,-.105,1.150),(.142,-.018,1.238),(.140,.052,1.205)]
    n1=64; sU,sL=CubicSpline(np.linspace(0,1,8),up),CubicSpline(np.linspace(0,1,8),lo); rows=[]; ss=np.linspace(0,1,n1)
    for s in ss:
        a,b=sU(s),sL(s); row=[]
        for w in np.linspace(0,1,nw): p=a*(1-w)+b*w; row.append(p)
        rows.append(np.array(row))
    G=np.array(rows)
    for it in range(1):
        for i in range(n1):
            for j in range(nw): G[i,j]=onbody(G[i,j],.0115)
    # smooth so it bridges hollows like cloth, never dipping under the blouse
    for it in range(26):
        q=G.copy(); q[1:-1]+= (G[:-2]+G[2:]-2*G[1:-1])*.22; q[:,1:-1]+=(G[:,:-2]+G[:,2:]-2*G[:,1:-1])*.22
        for i in range(n1):
            for j in range(nw):
                h,n,_,_=TREEB.find_nearest(Vector(q[i,j])); d=(Vector(q[i,j])-h).dot(n); 
                if d<.0110: q[i,j]=np.array(h+n*.0110)
        G=q
    # woven folds: soft at the waist, tight pleats on the shoulder
    w=np.linspace(0,1,nw); N_=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); N_/=np.linalg.norm(N_,axis=2)[...,None]+1e-9; 
    ctr=np.array([0,-.04,0]); sg=np.sign(((G-ctr)*N_*np.array([1,1,0])).sum()); N_*=sg
    for i,s in enumerate(ss): amp=.0022+.0050*sm(.25,.85,s); G[i]+=N_[i]*(amp*(1-np.cos(w*2*math.pi*5.0+.5*math.sin(s*5)))*np.minimum(1,np.minimum(w,1-w)*14+.15))[:,None]
    # behind the shoulder: hangs down the back, opening out
    step=np.linalg.norm(np.diff(G[-14:].mean(1),axis=0),axis=1).mean(); n2=int(hang/.0135); last=G[-1]; prev=G[-2]; T=[]; q=last.copy(); d=np.array([0,.010,-.0095]); ctrx=last[:,0].mean()
    for k in range(n2):
        t=(k+1)/n2; dirn=np.array([0,.55*max(0,1-t*9),-1.]); dirn/=np.linalg.norm(dirn); q=q+dirn*.0135; wid=1+2.6*sm(0,.7,t); x=ctrx+(last[:,0]-ctrx)*wid*(1 if True else 1)-.012*t; y=q[:,1]+.0; row=np.stack([x,y,q[:,2]],1); 
        row[:,1]=np.maximum(row[:,1],.0)+.0; row[:,1]+= .004*(1-np.cos(w*2*math.pi*5.0))*(1-.3*t); T.append(row)
    T=np.array(T); 
    for k in range(n2):           # keep it off her back
        for j in range(nw):
            h=TREEB.ray_cast(Vector((T[k,j,0],.6,T[k,j,2])),Vector((0,-1,0))); 
            if h[0] is not None: T[k,j,1]=max(T[k,j,1],h[0].y+.016)
            if T[k,j,2]<1.0: T[k,j,1]=max(T[k,j,1],.115*sm(1.05,.80,T[k,j,2])+.030)
    A=np.concatenate([G,T]); nn=len(A); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A.mean(1),axis=0),axis=1))]); W_=.42
    fs=[(i*nw+j,(i+1)*nw+j,(i+1)*nw+j+1,i*nw+j+1) for i in range(nn-1) for j in range(nw-1)]
    o=mesh('drape',A.reshape(-1,3),fs,[saree_mat('sareeB','v',pallu=True,B_=.062)]); uv=o.data.uv_layers.new(name='UVMap'); w_=np.linspace(0,W_,nw)
    for p in o.data.polygons:
        for li,v in zip(p.loop_indices,p.vertices): uv.data[li].uv=(w_[v%nw],L[v//nw])
    fattr(o,'e',np.tile(np.minimum(w_,W_-w_),nn)); fattr(o,'pe',np.repeat(L[-1]-L,nw)); g=o.vertex_groups.new(name='pin'); 
    pin=np.repeat(np.where(np.arange(nn)<=n1,1.,np.clip(1-(np.arange(nn)-n1)/5,0,1)),nw); [g.add([i],float(v),'REPLACE') for i,v in enumerate(pin) if v>0]
    rigged(o,r,near_weights(A.reshape(-1,3),k=8)); o['n1']=n1; o['nw']=nw; return o
def collider(r,arms=True):
    """a light copy of her body, used only by the cloth"""
    aw=sum(S.W(P+s+b) for s in('Left','Right') for b in('Arm','ForeArm','Hand'))[BI]+np.array([sum(v for q,v in S.body['w'][i].items() if 'Hand' in q) for i in BI]); k=[f for f in FACES if HD[list(f)].min()<.8 and (arms or aw[list(f)].max()<.3)]; u=sorted({i for f in k for i in f}); m={a:b for b,a in enumerate(u)}; o=mesh('col',CO[u],[[m[i] for i in f] for f in k]); rigged(o,r,[S.body['w'][BI[i]] for i in u]); o.hide_render=True
    c=o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.006; o.collision.thickness_inner=.02; o.collision.cloth_friction=8; o.collision.damping=.6; o.collision.use_culling=False; return o
def cloth(o,mass=.22,bend=.35,tension=22,air=1.6,quality=7,selfc=False):
    m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=quality; s.mass=mass; s.tension_stiffness=s.compression_stiffness=tension; s.shear_stiffness=tension*.4; s.bending_model='ANGULAR'; s.bending_stiffness=bend; s.tension_damping=s.compression_damping=6; s.shear_damping=5; s.bending_damping=.6; s.air_damping=air; s.vertex_group_mass='pin'; s.pin_stiffness=4
    c=m.collision_settings; c.use_collision=True; c.distance_min=.005; c.collision_quality=3; c.use_self_collision=selfc; c.self_distance_min=.004; return m
