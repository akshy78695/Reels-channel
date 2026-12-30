"""Shared toy kit: materials, a light skinning rig worked in numpy, fur that follows the skin, living eyes."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from sdf import *
C=bpy.context
def link(o): C.scene.collection.objects.link(o); return o
def mesh(name,v,f,mats=(),smooth=True,mi=None):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32); 
    if isinstance(f,np.ndarray) and f.shape[1]==3:
        me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f])
    o=link(bpy.data.objects.new(name,me)); [me.materials.append(m) for m in mats]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if mi is not None: me.polygons.foreach_set('material_index',list(mi))
    me.update(); return o
class NT:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.nt=s.m.node_tree; s.b=s.nt.nodes['Principled BSDF']; s.out=s.nt.nodes['Material Output']
    def n(s,t,**k):
        x=s.nt.nodes.new(t); [setattr(x,a,v) for a,v in k.items()]; return x
    def l(s,a,b): s.nt.links.new(a,b)
    def put(s,q,v):
        if hasattr(v,'is_output'): s.l(v,q)
        elif isinstance(v,(tuple,list)) and len(v)==3 and q.type=='RGBA': q.default_value=(*v,1)
        else: q.default_value=v
    def math(s,op,a,b=None,c=None,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); [s.put(x.inputs[i],v) for i,v in enumerate((a,b,c)) if v is not None]; return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def attr(s,n,o='Fac'): return s.n('ShaderNodeAttribute',attribute_name=n).outputs[o]
    def ramp(s,f,st,interp='LINEAR'):
        r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements; r.color_ramp.interpolation=interp
        while len(e)<len(st): e.new(.5)
        for q,(x,c) in zip(e,st): q.position=x; q.color=(*c,1) if len(c)==3 else c
        s.put(r.inputs[0],f); return r.outputs[0]
    def noise(s,vec,scale,detail=3,rough=.5,dist=0):
        n=s.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist
        if vec is not None: s.l(vec,n.inputs['Vector'])
        return n.outputs['Fac']
    def co(s,w='Object'): return s.n('ShaderNodeTexCoord').outputs[w]
    def bump(s,h,strength=.5,dist=.01,normal=None):
        b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; s.l(h,b.inputs['Height'])
        if normal is not None: s.l(normal,b.inputs['Normal'])
        return b.outputs[0]
    def set(s,**k): [s.put(s.b.inputs[a.replace('_',' ')],v) for a,v in k.items()]; return s
def plain(name,rgb,rough=.5,metal=0,**k): return NT(name).set(Base_Color=rgb,Roughness=rough,Metallic=metal,**k).m
def attr(o,name,vals,col=False):
    vals=np.asarray(vals,np.float32)
    if col: a=o.data.attributes.new(name,'FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([vals,np.ones((len(vals),1),np.float32)],1).ravel())
    else: a=o.data.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',vals)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def ballv(c,r,n=24,m=16):
    v=[(0,0,1)]+[(math.sin(math.pi*j/m)*math.cos(2*math.pi*i/n),math.sin(math.pi*j/m)*math.sin(2*math.pi*i/n),math.cos(math.pi*j/m)) for j in range(1,m) for i in range(n)]+[(0,0,-1)]
    f=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n) for j in range(m-2) for i in range(n)]+[(1+(m-2)*n+i,1+(m-1)*n,1+(m-2)*n+(i+1)%n) for i in range(n)]
    return np.array(v)*np.array(r)+np.array(c),f
def tube(P,R,k=10):
    P=np.asarray(P,float); n=len(P); R=np.broadcast_to(R,(n,)); T=nrm(np.gradient(P,axis=0)); u=np.array([1.,0,0]) if abs(T[0][0])<.8 else np.array([0,1.,0]); V=[]
    for i in range(n):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u); a=np.arange(k)*2*np.pi/k; V.append(P[i]+R[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    V=np.concatenate(V); F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((n-1)*k+j for j in range(k))]; return V,F
# ------------------------------------------------------------------ rig
def T4(R=None,t=None,p=None):
    """rotate R about pivot p, then move by t"""
    M=np.eye(4); 
    if R is not None: M[:3,:3]=R
    p=np.zeros(3) if p is None else np.asarray(p,float); M[:3,3]=p-M[:3,:3]@p+(0 if t is None else np.asarray(t,float)); return M
def E(x=0,y=0,z=0): return rot('z',z)@rot('y',y)@rot('x',x)
class Char:
    def __init__(s,name): s.name=name; s.B={}; s.order=[]; s.parts=[]; s.hairs=[]; s.rigid=[]; s.M={}
    def bone(s,n,parent,pivot): s.B[n]=(parent,np.array(pivot,float)); s.order.append(n)
    def solve(s,pose):
        for n in s.order:
            pa,pv=s.B[n]; q=pose.get(n); L=np.eye(4) if q is None else (q if getattr(q,'shape',None)==(4,4) else T4(*q[:2],pv)); s.M[n]=(s.M[pa] if pa else np.eye(4))@L
    def world(s,b,p): return (s.M[b]@np.append(p,1))[:3]
    def part(s,name,v,f,nr,w,mats,disp=None,squish=True):
        """w: dict bone -> weight per vertex"""
        o=mesh(s.name+name,v,f,mats); names=list(w); W=np.stack([w[k] for k in names],1).astype(np.float32); W/=W.sum(1,keepdims=True)
        P=dict(o=o,v=np.asarray(v),f=np.asarray(f),n=nr,names=names,W=W,disp=disp,squish=squish); s.parts.append(P); return P
    def ride(s,o,bone,M=None): s.rigid.append((o,bone,np.eye(4) if M is None else M)); return o
    def update(s,prm,push=None):
        """push: function on world points -> moved world points (soft contact)"""
        for P in s.parts:
            d=P['disp'](P['v'],prm) if P['disp'] else None; v=P['v'] if d is None else P['v']+d; A=np.einsum('nb,bij->nij',P['W'],np.stack([s.M[k] for k in P['names']])[:,:3,:]); x=np.einsum('nij,nj->ni',A[:,:,:3],v)+A[:,:,3]
            q=push(x) if push is not None and P['squish'] else x; P['x']=q; P['A']=A; P['d']=np.zeros_like(P['v']) if d is None else d; P['px']=q-x
            P['o'].data.vertices.foreach_set('co',q.astype(np.float32).ravel()); P['o'].data.update()
        for h in s.hairs:
            P=h['P']; t,b=h['t'],h['b']; A=(P['A'][t]*b[:,:,None,None]).sum(1); d=(P['d'][t]*b[:,:,None]).sum(1); px=(P['px'][t]*b[:,:,None]).sum(1); x=np.einsum('nij,nkj->nki',A[:,:,:3],h['H']+d[:,None])+A[:,None,:,3]+px[:,None]
            if 'after' in h: x=h['after'](x,prm)
            if push is not None: x=push(x.reshape(-1,3),.012).reshape(x.shape)
            h['o'].data.position_data.foreach_set('vector',x.astype(np.float32).ravel()); h['o'].data.update_tag()
        for o,b,M in s.rigid: o.matrix_world=Matrix((s.M[b]@M).tolist())
def soft(prims,p,tau):
    """bone weights from named soft shapes"""
    d={}; 
    for b,f in prims: q=f(p); d[b]=np.minimum(d[b],q) if b in d else q
    m=np.min(np.stack(list(d.values())),0); return {b:np.exp(-(q-m)/tau) for b,q in d.items()}
# ------------------------------------------------------------------ fur
def hair_mat(name='fur',rough=.45,lo=.6,hi=1.25,sheen=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); h=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Roughness'].default_value=rough; h.inputs['Radial Roughness'].default_value=.7
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; i=nt.nodes.new('ShaderNodeHairInfo'); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=lo; r.inputs[4].default_value=hi; nt.links.new(i.outputs['Intercept'],r.inputs[0]); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; nt.links.new(a.outputs['Color'],mx.inputs[0]); nt.links.new(r.outputs[0],mx.inputs['Scale']); nt.links.new(mx.outputs[0],h.inputs['Color']); nt.links.new(h.outputs[0],o.inputs[0]); return m
def fur(ch,P,n,seed,mat,length,colour,flow,keep=None,rad=.0042,st=4,clump=.35,messy=.35,lift=.8,after=None):
    """length(p), colour(p), keep(p) -> per root; flow(p,n) -> lay direction"""
    rng=np.random.default_rng(seed); v,f,nr=P['v'],P['f'],P['n']; a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1); i=rng.choice(len(f),n,p=ar/ar.sum()); u,w=rng.random((2,n)); q=u+w>1; u[q],w[q]=1-u[q],1-w[q]; bc=np.stack([1-u-w,u,w],1); t=f[i]; p=(v[t]*bc[:,:,None]).sum(1); nn=nrm((nr[t]*bc[:,:,None]).sum(1))
    if keep is not None: k=rng.random(n)<keep(p,nn); t,bc,p,nn=t[k],bc[k],p[k],nn[k]
    n=len(p); L=length(p)*(.72+.5*rng.random(n)); d=flow(p,nn)*np.ones((n,3)); d=nrm(d-nn*(d*nn).sum(1)[:,None]); m=max(8,n//22); from scipy.spatial import cKDTree
    cid=rng.choice(n,m,False); ci=cid[cKDTree(p[cid]).query(p)[1]]; jit=rng.normal(size=(n,3))*messy; d=nrm(d+jit[ci]*.8+rng.normal(size=(n,3))*messy*.45); H=[p-nn*.004]; x=p-nn*.004; g=nn*lift+d*.6
    for j in range(st): g=nrm(g+d*.42+np.array([0,0,-.10])); x=x+g*(L/st)[:,None]; H.append(x)
    H=np.stack(H,1); tip=H[ci]-H; s=(np.linspace(0,1,st+1)**1.6)[None,:,None]; near=np.exp(-(np.linalg.norm(p[ci]-p,axis=1)/.05)**2)[:,None,None]; H=H+tip*s*clump*near
    col=np.clip(colour(p,nn)*(.86+.28*rng.random(n))[:,None]*(1+jit[ci][:,:1]*.22),.004,1)
    cv=bpy.data.hair_curves.new(ch.name+'fur'); cv.add_curves([st+1]*n); cv.position_data.foreach_set('vector',H.astype(np.float32).ravel()); A=cv.attributes.get('radius') or cv.attributes.new('radius','FLOAT','POINT'); A.data.foreach_set('value',np.tile(np.linspace(1,.25,st+1)*rad,n).astype(np.float32)); A=cv.attributes.new('col','FLOAT_COLOR','CURVE'); A.data.foreach_set('color',np.concatenate([col,np.ones((n,1))],1).astype(np.float32).ravel()); cv.materials.append(mat); o=link(bpy.data.objects.new(ch.name+'fur',cv)); h=dict(P=P,t=t,b=bc,H=H,o=o); 
    if after: h['after']=after
    ch.hairs.append(h); return h
# ------------------------------------------------------------------ eyes
def eye_mat(name,iris,iris2,pup=.30,ir=.66):
    x=NT(name); s=x.n('ShaderNodeSeparateXYZ'); x.l(x.co(),s.inputs[0]); X,Y,Z=s.outputs; ny=x.math('MULTIPLY',Y,-1.); an=x.math('ARCCOSINE',ny); th=x.math('ARCTAN2',Z,X)
    st=x.noise(None,1.); nn=st.node; cb=x.n('ShaderNodeCombineXYZ'); x.put(cb.inputs[0],x.math('MULTIPLY',th,3.2)); x.put(cb.inputs[1],x.math('MULTIPLY',an,1.6)); x.l(cb.outputs[0],nn.inputs['Vector']); nn.inputs['Scale'].default_value=3.; nn.inputs['Detail'].default_value=4.
    u=x.math('DIVIDE',an,ir); c=x.mix(x.ramp(u,[(.42,(0,0,0)),(.95,(1,1,1))]),iris2,iris); c=x.mix(x.math('MULTIPLY',st,.55),c,tuple(v*.45 for v in iris)); low=x.math('MULTIPLY_ADD',Z,-1.1,.35,clamp=True); c=x.mix(x.math('MULTIPLY',low,.55),c,tuple(min(1,v*2.4+.04) for v in iris2)); 
    ring=x.ramp(u,[(.80,(0,0,0)),(.97,(1,1,1))]); c=x.mix(x.math('MULTIPLY',ring,.75),c,tuple(v*.12 for v in iris)); pu=x.ramp(x.math('DIVIDE',an,pup),[(.93,(1,1,1)),(1.,(0,0,0))]); c=x.mix(pu,c,(.004,.003,.003)); wh=x.mix(x.ramp(an,[(.75,(0,0,0)),(1.6,(1,1,1))]),(.86,.85,.83),(.62,.50,.47)); c=x.mix(x.ramp(u,[(.98,(0,0,0)),(1.,(1,1,1))]),c,wh)
    x.set(Base_Color=c,Roughness=.22,Specular_IOR_Level=.4,Coat_Weight=1.,Coat_Roughness=.015,Coat_IOR=1.5); x.b.inputs['Subsurface Weight'].default_value=.0; x.pupil=pu.node; return x.m
class Eye:
    """ball + two soft lids that really close round it"""
    def __init__(s,ch,bone,c,R,mat,lidmat,hmat,fcol,side,lash=.0,n=1500,lashcol=(.02,.012,.008),seed=1,flen=.05,yaw=0):
        s.ch,s.bone,s.c,s.R,s.side,s.yaw=ch,bone,np.array(c,float),R,side,yaw; v,f=ballv((0,0,0),1,40,28); s.ball=mesh('eye',v,f,[mat]); s.lids=[]
        for up in (1,-1):
            v,f=ballv((0,0,0),1,44,30); z=v[:,2]*up; k=z>-.02; idx=-np.ones(len(v),int); idx[k]=np.arange(k.sum()); v2=v[k]; f2=[tuple(idx[list(q)]) for q in f if all(k[i] for i in q)]; e=v2[:,2]*up; r=1.055+.050*np.exp(-(e/.10)**2); v2=v2*r[:,None]; o=mesh('lid',v2,f2,[lidmat]); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.03; m.offset=1; s.lids.append(o)
            rng=np.random.default_rng(seed+up); q=nrm(rng.normal(size=(n*3,3))); q=q[(q[:,2]*up>.015)&(q[:,1]<.35)][:n]; rr=1.055+.05*np.exp(-((q[:,2]*up)/.10)**2)+.02; p=q*rr[:,None]; d=np.array([0,-.25,-up*1.0]) if up>0 else np.array([0,-.2,-.5]); d=d-q*(q@d)[:,None]; d=nrm(d+rng.normal(size=q.shape)*.25); L=flen/R*(.6+.6*rng.random(len(p)))*np.clip(.35+abs(q[:,2])*2.2,0,1); H=np.stack([p+(q*.35*t+d*t*(1-.2*t))*L[:,None] for t in (0,.33,.66,1.)],1); s.curve(H,np.clip(np.array(fcol)*(.8+.35*rng.random(len(p)))[:,None],0,1),hmat,.0040/R,o)
        if lash:
            H=[]; K=13
            for i in range(K):
                a=math.radians(-62+124*i/(K-1)); ed=np.array([math.sin(a),-math.cos(a),0.]); L=lash*(.65+.45*abs(math.sin(a))+(.25 if a*side>.4 else 0)); out=nrm(ed*1.+np.array([math.sin(a)*.5,0,.25])); H.append([ed*1.12+np.array([0,0,.01]),ed*1.12+out*L*.4+np.array([0,0,-.02]),ed*1.12+out*L*.75+np.array([0,0,.05*L*4]),ed*1.12+out*L+np.array([0,0,.12*L*4])])
            s.curve(np.array(H),np.tile(lashcol,(K,1)),hmat,.011/R*.6,s.lids[0])
    def curve(s,H,col,mat,rad,parent):
        if len(H)==0: return None
        n,k=H.shape[:2]; cv=bpy.data.hair_curves.new('lidf'); cv.add_curves([k]*n); cv.position_data.foreach_set('vector',H.astype(np.float32).ravel()); A=cv.attributes.get('radius') or cv.attributes.new('radius','FLOAT','POINT'); A.data.foreach_set('value',np.tile(np.linspace(1,.2,k)*rad,n).astype(np.float32)); A=cv.attributes.new('col','FLOAT_COLOR','CURVE'); A.data.foreach_set('color',np.concatenate([col,np.ones((n,1))],1).astype(np.float32).ravel()); cv.materials.append(mat); o=link(bpy.data.objects.new('lidf',cv)); o.parent=parent; return o
    def update(s,gx,gy,up,lo,roll):
        """gaze degrees (+x = toward the character's left, +y = up); up/lo = lid edge height in degrees; roll = slant"""
        B=s.ch.M[s.bone]@T4(rot('z',s.yaw),s.c); D=np.diag([s.R,s.R,s.R,1.]); s.ball.matrix_world=Matrix((B@T4(rot('z',gx)@rot('x',-gy))@D).tolist())
        for o,a in zip(s.lids,(up,lo)): o.matrix_world=Matrix((B@T4(rot('y',roll)@rot('x',-a))@D).tolist())
    def aim(s,target):
        """degrees that point this eye at a world point"""
        B=s.ch.M[s.bone]@T4(rot('z',s.yaw),s.c); l=B[:3,:3].T@(np.asarray(target,float)-B[:3,3]); return math.degrees(math.atan2(l[0],-l[1])),math.degrees(math.atan2(l[2],math.hypot(l[0],l[1])))
def ik(a,b,c,target,pole):
    """rotations that bring a 2-part limb (rest joints a,b,c) to target; returns two world matrices about the joints"""
    a,b,c,t,pole=[np.asarray(q,float) for q in (a,b,c,target,pole)]; l1=np.linalg.norm(b-a); l2=np.linalg.norm(c-b); d=t-a; D=np.linalg.norm(d); k=1.
    if D>(l1+l2)*.985: k=D/((l1+l2)*.985); l1*=k; l2*=k
    u=d/D; x=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-x*x)); p=pole-a; p=p-u*(p@u); p/=np.linalg.norm(p); e=a+u*x+p*h
    def fr(v,w): v=v/np.linalg.norm(v); w=w-v*(v@w); w/=np.linalg.norm(w); return np.stack([v,w,np.cross(v,w)],1)
    rp=(b-a)/np.linalg.norm(b-a); q0=np.cross(b-a,c-b); q0=q0 if np.linalg.norm(q0)>1e-6 else np.cross(rp,[1,0,0]); q1=np.cross(e-a,t-e)
    R1=fr(e-a,q1)@fr(b-a,q0).T; R2=fr(t-e,q1)@fr(c-b,q0).T; S=lambda R,ax:(R@(np.eye(3)+(k-1)*np.outer(ax,ax)))
    M1=np.eye(4); M1[:3,:3]=S(R1,rp); M1[:3,3]=a-M1[:3,:3]@a; r2=(c-b)/np.linalg.norm(c-b); M2=np.eye(4); M2[:3,:3]=S(R2,r2); M2[:3,3]=e-M2[:3,:3]@b; return M1,M2,e
