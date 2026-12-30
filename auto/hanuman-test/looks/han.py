"""Builds Hanuman: body, eyes, lids, teeth, face sliders. Fur and clothes in their own files."""
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
import stylise as S
from stylise import sm, P
def link(o,col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mesh(name,vs,fs,mats=(),smooth=True,mi=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in vs],[],[tuple(map(int,f)) for f in fs]); o=link(bpy.data.objects.new(name,me))
    for m in mats: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if mi is not None: me.polygons.foreach_set('material_index',list(mi))
    me.update(); return o
class NT:
    """tiny node helper"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.nt=s.m.node_tree; s.b=s.nt.nodes['Principled BSDF']; s.out=s.nt.nodes['Material Output']
    def n(s,t,**k):
        x=s.nt.nodes.new(t)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def l(s,a,b): s.nt.links.new(a,b)
    def put(s,sock,v):
        if hasattr(v,'is_output'): s.l(v,sock)
        elif isinstance(v,(tuple,list)) and len(v)==3 and sock.type=='RGBA': sock.default_value=(*v,1)
        else: sock.default_value=v
    def math(s,op,a,b=None,c=None,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):
            if v is not None: s.put(x.inputs[i],v)
        return x.outputs[0]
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
    def bump(s,h,strength=.5,dist=.001,normal=None):
        b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; s.l(h,b.inputs['Height'])
        if normal is not None: s.l(normal,b.inputs['Normal'])
        return b.outputs[0]
    def set(s,**k):
        for a,v in k.items(): s.put(s.b.inputs[a.replace('_',' ')],v)
        return s
def plain(name,rgb,rough=.5,metal=0,**k):
    x=NT(name).set(Base_Color=rgb,Roughness=rough,Metallic=metal,**k); return x.m
def fattr(o,name,vals): a=o.data.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(vals,np.float32))
# ---------------------------------------------------------------- numbers
def _bones():
    a=bpy.data.armatures.new('tmp'); r=bpy.data.objects.new('tmp',a); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active=r; r.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n,b in S.BONES.items(): e=a.edit_bones.new(n); e.head=b['h']; e.tail=b['t']; e.roll=b['roll']
    for n,b in S.BONES.items():
        if b['p']: a.edit_bones[n].parent=a.edit_bones[b['p']]
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,b in S.BONES.items(): b['m']=np.array(a.bones[n].matrix_local); b['c']=False
    bpy.data.objects.remove(r); bpy.data.armatures.remove(a); S.D['bones']=S.BONES
_bones()
BI=S.G['body']; new=-np.ones(S.N,int); new[BI]=np.arange(len(BI)); CO=S.BODY[BI]; HD=S.hd[BI]
FACES=[tuple(new[list(f)]) for f in S.body['faces'] if all(new[i]>=0 for i in f)]
TREE=BVHTree.FromPolygons([tuple(c) for c in CO],FACES)
HEAD=TREE; EYES=S.EYES
KEYS={  # our face sliders, each made from the base sliders
 'blinkL':[('ex:eye-left-closure',1.62),('ex:eye-left-opened-up',-.75)],'blinkR':[('ex:eye-right-closure',1.62),('ex:eye-right-opened-up',-.75)],'wideL':[('ex:eye-left-opened-up',1)],'wideR':[('ex:eye-right-opened-up',1)],
 'browUpL':[('ex:eyebrows-left-up',1)],'browUpR':[('ex:eyebrows-right-up',1)],'browInL':[('ex:eyebrows-left-inner-up',1)],'browInR':[('ex:eyebrows-right-inner-up',1)],'browDn':[('ex:eyebrows-left-down',1),('ex:eyebrows-right-down',1)],
 'open':[('ex:mouth-open',1)],'smile':[('ex:mouth-corner-puller',1)],'wide':[('ex:mouth-retraction',1)],'pucker':[('ex:mouth-pursing',.6),('ex:mouth-protusion',.7)],'press':[('ex:mouth-compression',1)],'upper':[('ex:mouth-elevation',1)],'part':[('ex:mouth-parling',1)]}
def lipmask():
    m=np.zeros(S.N)
    for k in ('mouth-upperlip-volume-incr','mouth-lowerlip-volume-incr'):
        i,v=S.T[k]; q=np.zeros(S.N); q[i]=np.linalg.norm(v,axis=1); m=np.maximum(m,q/q.max())
    return m[BI]
def eyelid_blink_fix(co,d,s):
    """push closing lids out over the (enlarged) ball so the eyeball never shows through"""
    c,r=EYES[s]; q=co+d; v=q-c; L=np.linalg.norm(v,axis=1); near=(L<r*1.06)&(np.linalg.norm(co-c,axis=1)<r*1.6)&(q[:,1]<c[1]); q=q.copy(); q[near]=c+v[near]/L[near][:,None]*r*1.06; return q-co
DELTA={}
for k,v in KEYS.items():
    d=S.key(v)[BI]
    if k.startswith('blink'): d=eyelid_blink_fix(CO,d,k[-1].lower())
    DELTA[k]=d
LK=S.LK; SKIN,FURC,CREAM=LK['SKIN'],LK['FURC'],LK['CREAM']
def skin_mat():
    x=NT('skin'); tc=x.n('ShaderNodeTexCoord').outputs['Object']
    base=x.mix(x.math('MULTIPLY',x.noise(tc,9,3),.35),SKIN,tuple(v*.86 for v in SKIN)); base=x.mix(x.attr('muzz'),base,LK['MUZ']); base=x.mix(x.attr('fur'),base,tuple(v*.62 for v in FURC)); base=x.mix(x.attr('cream'),base,tuple(v*.75 for v in CREAM)); base=x.mix(x.attr('scalp'),base,tuple(v*.55 for v in LK['HAIR']))
    c=x.mix(x.attr('blush'),base,(.70,.20,.135)); c=x.mix(x.attr('nosec'),c,(.50,.165,.125)); c=x.mix(x.math('MULTIPLY',x.attr('lip'),.85),c,tuple(a*b for a,b in zip(LK['SKIN'],(.86,.66,.70)))); c=x.mix(x.attr('lidd'),c,(.36,.135,.075)); c=x.mix(x.attr('inner'),c,(.12,.014,.014)); c=x.mix(x.attr('nostril'),c,(.040,.010,.007))
    fine=x.noise(tc,520,2); vo=x.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=620; x.l(tc,vo.inputs['Vector']); pore=vo.outputs['Distance']; big=x.noise(tc,26,3); c=x.mix(x.math('MULTIPLY',big,.22),c,tuple(a*b for a,b in zip(LK['SKIN'],(1.02,.72,.66)))); x.set(Base_Color=c,Roughness=x.math('ADD',x.math('MULTIPLY',fine,.12),x.mix(x.attr('lip'),(.46,)*3,(.38,)*3)),Subsurface_Weight=.24,Subsurface_Scale=.007,Coat_Weight=.10,Coat_Roughness=.30,Specular_IOR_Level=x.math('MULTIPLY',x.math('SUBTRACT',1.,x.attr('fur')),.4),Normal=x.bump(pore,.22,.0006,x.bump(fine,.10,.0004)))
    x.b.inputs['Subsurface Radius'].default_value=(1,.35,.18); return x.m
def surf(p,up=.0):
    h,n,_,_=TREE.find_nearest(Vector(p)); return np.array(h),np.array(n)
def transfer(o,co,anchor=None,skip=(),extra=None):
    """give an accessory the same sliders and head weight as the skin nearest to it"""
    from scipy.spatial import cKDTree
    t=cKDTree(CO); anc=co if anchor is None else anchor; d,i=t.query(anc,k=6); w=1/(d+1e-4)**2; w/=w.sum(1)[:,None]
    o.shape_key_add(name='Basis')
    for k,dl in DELTA.items():
        if k in skip: continue
        q=(dl[i]*w[:,:,None]).sum(1)
        if extra is not None and k.startswith('blink'): q=q+extra
        if np.abs(q).max()<2e-4: continue
        sk=o.shape_key_add(name=k,from_mix=False); sk.value=0; sk.slider_max=2; sk.slider_min=-1; sk.data.foreach_set('co',(co+q).astype(np.float32).ravel())
def build_rig():
    a=bpy.data.armatures.new('rig'); r=link(bpy.data.objects.new('girl',a)); bpy.context.view_layer.objects.active=r; r.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n,b in S.D['bones'].items():
        e=a.edit_bones.new(n); e.head=b['h']; e.tail=b['t']; e.matrix=Matrix(b['m'].tolist())
        e.length=max(1e-3,float(np.linalg.norm(b['t']-b['h'])))
    for n,b in S.D['bones'].items():
        if b['p']: a.edit_bones[n].parent=a.edit_bones[b['p']]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in r.pose.bones: pb.rotation_mode='QUATERNION'
    return r
def rigged(o,r,w=None):
    """w: list of {bone:weight} per vertex, or a bone name"""
    if isinstance(w,str): w=[{w:1.}]*len(o.data.vertices)
    g={}
    for i,q in enumerate(w):
        for k,v in q.items():
            if k.startswith(P) and v>1e-4: (g.setdefault(k,o.vertex_groups.new(name=k) if k not in g else None) or g[k]).add([i],v,'REPLACE')
    o.parent=r; m=o.modifiers.new('arm','ARMATURE'); m.object=r; m.use_deform_preserve_volume=False; return o
def near_weights(co,k=4,only=None):
    from scipy.spatial import cKDTree
    d,i=cKDTree(CO).query(co,k=k); w=1/(d+1e-4)**2; w/=w.sum(1)[:,None]; out=[]
    for a,b in zip(i,w):
        q={}
        for j,x in zip(a,b):
            for n,v in S.body['w'][BI[j]].items():
                if n.startswith(P): q[n]=q.get(n,0)+v*x
        t=sum(q.values()) or 1; out.append({n:v/t for n,v in q.items()})
    return out
def eye_mat():
    x=NT('eye'); a=x.attr('ang'); tc=x.n('ShaderNodeTexCoord').outputs['Object']; rad=x.attr('spoke'); 
    n=x.noise(None,1); ns=x.nt.nodes[-1]; ns.noise_dimensions='2D'; cb=x.n('ShaderNodeCombineXYZ'); x.l(x.math('MULTIPLY',rad,38),cb.inputs[0]); x.l(x.math('MULTIPLY',a,3),cb.inputs[1]); x.l(cb.outputs[0],ns.inputs['Vector']); ns.inputs['Scale'].default_value=1
    iris=x.ramp(a,[(0,(.055,.018,.006)),(.30,(.060,.020,.006)),(.42,(.24,.088,.016)),(.545,(.42,.19,.040)),(.60,(.05,.016,.006))])
    iris=x.mix(x.math('MULTIPLY',ns.outputs['Fac'],.55),iris,(.035,.010,.004)); 
    white=(.80,.77,.74); c=x.mix(x.ramp(a,[(.585,(0,)*3),(.63,(1,)*3)]),iris,white); c=x.mix(x.ramp(a,[(.285,(1,)*3),(.315,(0,)*3)]),c,(.003,.002,.002))
    x.set(Base_Color=c,Roughness=.12,Coat_Weight=1.,Coat_Roughness=.02,Specular_IOR_Level=.5,Subsurface_Weight=.08,Subsurface_Scale=.004); return x.m
IRIS=.60
def eyes(r):
    m=eye_mat(); out={}
    for s in 'lr':
        c,R=EYES[s]; R=R*.985; vs,fs=[],[]; nu,nv=48,40           # pole looks to -Y; slight cornea bump
        for j in range(nv+1):
            t=math.pi*j/nv; rr=R*(1+.045*max(0,1-(t/ .50)**2))
            for i in range(nu): p=2*math.pi*i/nu; vs.append((rr*math.sin(t)*math.cos(p),-rr*math.cos(t),rr*math.sin(t)*math.sin(p)))
        for j in range(nv):
            for i in range(nu): a=j*nu+i; b=j*nu+(i+1)%nu; fs.append((a,b,b+nu,a+nu))
        o=mesh('eye_'+s,vs,fs,[m]); fattr(o,'ang',[min(1,math.pi*(k//nu)/nv) for k in range(len(vs))]); sp=[abs(((k%nu)/nu)*2-1) for k in range(len(vs))]; fattr(o,'spoke',sp)
        o.parent=r; o.parent_type='BONE'; o.parent_bone=P+'Head'; bpy.context.view_layer.update()
        o.matrix_world=Matrix.Translation(Vector(c)); bpy.context.view_layer.update(); o.rotation_mode='XYZ'
        piv=o.matrix_basis.copy(); o.matrix_parent_inverse=o.matrix_parent_inverse@Matrix.Identity(4); o['rest']=[*piv.to_translation()]; out[s]=o
        # keep the rest matrix so gaze = small turn about the ball's own centre
        o.delta_location=piv.to_translation(); o.location=(0,0,0); o.delta_rotation_quaternion=piv.to_quaternion(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(1,0,0,0)
    bpy.context.view_layer.update()
    return out
def lid_edge(s,upper=True):
    """points along the edge of the upper / lower lid, from the inner to the outer corner"""
    c=S.BODY[S.G[f'helper-{s}-eyelashes-{1 if upper else 2}']]; return c
def tube(path,rad,name,mat,nseg=8,flat=1.,nrm=None):
    """tube along path with radius function; flat squashes it along the normal"""
    path=np.asarray(path); n=len(path); vs,fs=[],[]
    for i in range(n):
        t=path[min(n-1,i+1)]-path[max(0,i-1)]; t/=np.linalg.norm(t)+1e-9; u=np.asarray(nrm[i]) if nrm is not None else np.array([0,-1,0.]); u=u-t*u.dot(t); u/=np.linalg.norm(u)+1e-9; v=np.cross(t,u); R=rad(i/(n-1))
        for k in range(nseg): a=2*math.pi*k/nseg; vs.append(path[i]+(u*math.cos(a)*flat+v*math.sin(a))*R)
    for i in range(n-1):
        for k in range(nseg): a=i*nseg+k; b=i*nseg+(k+1)%nseg; fs.append((a,b,b+nseg,a+nseg))
    fs.append(tuple(range(nseg))[::-1]); fs.append(tuple((n-1)*nseg+k for k in range(nseg))); return np.array(vs),fs
def edge_curve(s,upper):
    """the visible lid edge: where a ray from the front stops hitting the eyeball and starts hitting the lid"""
    c,R=EYES[s]; sg=1 if s=='l' else -1; out=[]
    from scipy.interpolate import UnivariateSpline
    for x in np.linspace(-R*.97,R*1.02,46):
        hit=lambda z:(lambda h:h[0] is not None and h[0].y<c[1]-math.sqrt(max(0,R*R-x*x-(z-c[2])**2))+.0004)(TREE.ray_cast(Vector((c[0]+sg*x,-.6,z)),Vector((0,1,0)),.62+c[1]))
        mid=c[2]-R*.12
        if hit(mid): continue
        lo,hi=mid,c[2]+(R*1.02 if upper else -R*1.02)
        for _ in range(16): m=(lo+hi)/2; lo,hi=(lo,m) if hit(m) else (m,hi)
        h=TREE.ray_cast(Vector((c[0]+sg*x,-.6,hi+(.0006 if upper else -.0006))),Vector((0,1,0))); out.append(np.array(h[0]))
    out=np.array(out); t=np.linspace(0,1,len(out)); return np.stack([UnivariateSpline(t,out[:,i],k=3,s=1.2e-5 if i!=1 else 2e-5)(np.linspace(0,1,40)) for i in range(3)],1)
def lid_move(e,s,upper):
    """how each point of a lid edge moves in a blink, taken from the lid's own margin and smoothed along the edge"""
    d=DELTA['blink'+s.upper()]; L=np.linalg.norm(d,axis=1); c,R=EYES[s]; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d
    k=np.nonzero((np.linalg.norm(CO-c,axis=1)<R*1.22)&(CO[:,1]<c[1])&((d[:,2]<-.12*L.max()) if upper else (d[:,2]>-.05*L.max())))[0]
    q,i=cKDTree(CO[k]).query(e,k=3); w=1/(q+4e-4)**2; w/=w.sum(1)[:,None]; m=(d[k][i]*w[:,:,None]).sum(1); return gaussian_filter1d(m,2.0,axis=0,mode='nearest')
def lashes(r,mat):
    """a dark, tapering upper lash line with a wing, plus separate lash points; a thin line below"""
    for s in 'lr':
        sg=1 if s=='l' else -1; e=edge_curve(s,True); c,R=EYES[s]; e=e+(e-c)/np.linalg.norm(e-c,axis=1)[:,None]*.0008
        vs,fs=tube(e,lambda t:.0010+.0008*sm(0,.6,t)-.0009*sm(.85,1,t),'',None,8); V=[vs]; F=[fs]; off=len(vs)
        lo=edge_curve(s,False); lo=lo+(lo-c)/np.linalg.norm(lo-c,axis=1)[:,None]*.0004; a,b=tube(lo[4:-1],lambda t:.00035+.0004*t,'',None,6); V.append(a); F.append([tuple(i+off for i in f) for f in b]); off+=len(a)
        anc=[vs.copy(),V[1].copy()]; ex=[np.zeros_like(vs),np.zeros_like(V[1])]; rng=np.random.default_rng(4)
        for k in range(13):
            t=.30+.70*(k/12); i=t*39; j=int(min(38,i)); p=e[j]+(e[min(39,j+1)]-e[j])*(i-j); out=(p-c)/np.linalg.norm(p-c); L=(.0014+.0010*t**2)*(1+.10*rng.normal()); side=np.array([sg*(-.15+.7*t),0,0]); d=out*.70+side*.75+np.array([0,-.25,.10]); d/=np.linalg.norm(d); pts=[p]
            for q in range(1,7): u=q/6; pts.append(p+d*L*u+np.array([0,0,1.])*L*.50*u**2)
            a,b=tube(pts,lambda u:.0009*(1-u)**.8+.00005,'',None,5); V.append(a); F.append([tuple(x+off for x in f) for f in b]); off+=len(a); anc.append(np.repeat(p[None],len(a),0)); u=np.clip(np.linalg.norm(a-p,axis=1)/L,0,1.3); ex.append(np.stack([0*u,-u*L*.25,-u*L*1.15],1))
        V=np.concatenate(V); o=mesh('lash_'+s,V,[f for g in F for f in g],[mat]); A=np.concatenate(anc); X=np.concatenate(ex); bk='blink'+s.upper(); transfer(o,V,A,skip=(bk,))
        from scipy.spatial import cKDTree
        mu,ml=lid_move(e,s,True),lid_move(lo,s,False); n1=len(anc[0]); n2=len(anc[1]); mv=np.concatenate([mu[cKDTree(e).query(A[:n1])[1]],ml[cKDTree(lo).query(A[n1:n1+n2])[1]],mu[cKDTree(e).query(A[n1+n2:])[1]]])
        sk=o.shape_key_add(name=bk,from_mix=False); sk.value=0; sk.slider_max=2; sk.data.foreach_set('co',(V+mv+X).astype(np.float32).ravel()); rigged(o,r,P+'Head')
def brows(r,mat):
    for s in 'lr':
        sg=1 if s=='l' else -1; c,R=EYES[s]; pts=[]; nn=[]
        for u in np.linspace(0,1,26):
            x=sg*(.0205+.0720*u); z=c[2]+R*1.03+.0150+.0105*math.sin(math.pi*min(1,u*.78+.05))-.0085*sm(.66,1,u); h=TREE.ray_cast(Vector((x,-.4,z)),Vector((0,1,0))); 
            pts.append(np.array(h[0])-np.array([0,.0004,0])); nn.append(np.array(h[1]))
        V,F=tube(pts,lambda t:(.0014+.0042*sm(0,.14,t))*(1-.72*sm(.30,1,t)),'',None,10,flat=.26,nrm=nn); o=mesh('brow_'+s,V,F,[mat]); transfer(o,V); rigged(o,r,P+'Head'); x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=1
EZ=EYES['l'][0][2]; EX=EYES['l'][0][0]; ER=EYES['l'][1]; LM=lipmask(); MC=CO[LM>.35].mean(0); MC[0]=0
_k=np.nonzero((HD>.9)&(np.abs(CO[:,0])<.012)&(CO[:,2]<EZ-.015)&(CO[:,2]>MC[2]+.012))[0]; NOSE=CO[_k[np.argmin(CO[_k,1])]].copy()
HSF=LK['HS']/1.62
def face_d(p):
    """<0 on the bare face, >0 where hair or beard grows; metres, roughly"""
    p=np.asarray(p); hs=LK['HS']; x=np.abs(p[...,0]); z=p[...,2]; F=LK['face']; top=EZ+F[1]*hs; bot=MC[2]-F[2]*hs; zc=(top+bot)/2; b=(top-bot)/2; a=F[0]*hs; q=np.sqrt((x/a)**2.4+(np.abs(z-zc)/b)**2.4)**(1/1.2)*a-a; back=(p[...,1]-(EYES['l'][0][1]+F[3]*hs)); return np.maximum(q,back)
NOSE2=S.BODY[S._f[np.argmin(S.base[S._f,1])]].copy(); NOSE2[0]=0
NRM=np.zeros_like(CO)
for f in FACES: n=np.cross(CO[f[1]]-CO[f[0]],CO[f[2]]-CO[f[0]]); NRM[list(f)]+=n
NRM/=np.linalg.norm(NRM,axis=1)[:,None]+1e-12
def _w(*n): return np.array([sum(S.W0[i].get(P+k,0) for k in n) for i in BI])
HANDS=_w(*[s+'Hand'+k for s in('Left','Right') for k in ['']+[a+str(b) for a in('Thumb','Index','Middle','Ring','Pinky') for b in(1,2,3)]]); FEET=_w('LeftFoot','RightFoot','LeftToeBase','RightToeBase')
EARW=S.EARM[BI]
def furmask():
    f=np.where(HD>.5,sm(-.002,.010,face_d(CO))*sm(.55,.95,HD)*(LK['beard']>0),LK['bodyfur']); 
    f*=1-sm(.3,.75,HANDS)*.0; b=S.BONES; 
    for s in('Left','Right'):          # palms and fingers bare
        i,k,m=b[P+s+'HandIndex1']['h'],b[P+s+'HandPinky1']['h'],b[P+s+'Hand']['h']; pn=np.cross(i-m,k-m); pn/=np.linalg.norm(pn); pn=pn if pn[2]<0 else -pn; w=_w(*[s+'Hand'+k for k in ['']+[a+str(b_) for a in('Thumb','Index','Middle','Ring','Pinky') for b_ in(1,2,3)]]); f*=1-w*sm(-.25,.15,NRM@pn); fi=_w(*[s+'Hand'+a+str(b_) for a in('Thumb','Index','Middle','Ring','Pinky') for b_ in(2,3)]); f*=1-fi*.9
    f*=1-FEET*sm(.2,-.4,NRM[:,2]); f*=1-sm(.25,.6,EARW)*.9; 
    if LK.get('moust'):
        q=CO-MC; hs=LK['HS']; ax=np.abs(q[:,0])/hs; v=q[:,2]/hs+.55*np.maximum(ax-.006,0); m=sm(.0035,.0060,v)*sm(.0160,.0120,v)*sm(.034,.029,ax)*(q[:,1]<.035*hs)*(HD>.9); cn=sm(.021,.026,ax)*sm(.036,.031,ax)*sm(-.026,-.020,q[:,2]/hs)*sm(.004,-.002,q[:,2]/hs)*(q[:,1]<.045*hs)*(HD>.9); f=np.maximum(f,np.maximum(m*(1-np.clip(LM*1.6-.3,0,1)),cn)); print('moust',(m>.4).sum(),(cn>.4).sum())
    return np.clip(f,0,1)
FUR=furmask(); SCALP=np.where((HD>.5)&(EARW<.3),sm(EZ-.034*LK['HS'],EZ-.010*LK['HS'],CO[:,2]-.030*LK['HS']*(1-sm(.0,.026*LK['HS'],face_d(CO)))*sm(EZ+.055*LK['HS'],EZ+.02*LK['HS'],CO[:,2])-(-.055*LK['HS'])*sm(.0,.05,CO[:,1]-S.HJ[1]+.02))*sm(.0,.006,face_d(CO)),0)
CRM=np.where(HD>.5,np.exp(-((face_d(CO)-.013)/.013)**2)*sm(EZ+.030,EZ-.030,CO[:,2]),0)*FUR; CRM=np.maximum(CRM,np.where((HD<.6)&(NRM[:,1]<-.1)&(CO[:,2]>.75)&(np.abs(CO[:,0])<.16),.0,0))
NOSTR=[0]
def body(r):
    o=mesh('body',CO,FACES,[skin_mat()]); lm=np.clip(LM*1.9-.35,0,1); fattr(o,'lip',lm)
    fattr(o,'fur',FUR); fattr(o,'cream',CRM); fattr(o,'scalp',SCALP); dm=np.sqrt((CO[:,0]/1.12)**2+((CO[:,2]-MC[2]-.004)/.8)**2)/HSF; fattr(o,'muzz',(1-sm(.040,.066,dm))*LK['mzc']*(HD>.5)*(1-FUR))
    L=[np.array([sg*(EX+.022*HSF),CO[:,1].min(),EZ-.066*HSF]) for sg in (1,-1)]; bl=sum(np.exp(-(((CO-c)*np.array([1,0,1])/(np.array([.026,.05,.019])*HSF))**2).sum(1)) for c in L)*LK['blush']*(1-FUR)*(NRM[:,1]<.1); fattr(o,'blush',np.clip(bl,0,1)*(HD>.5)); fattr(o,'nosec',np.exp(-(((CO-NOSE2-np.array([0,.004,.001]))/(np.array([.021,.022,.0125])*HSF*1.1))**2).sum(1)**1.5)*LK['nosec'])
    ld=np.zeros(len(CO))
    for s in 'lr': c,R=EYES[s]; d=np.linalg.norm(CO-c,axis=1); up=sm(-.002,.012,CO[:,2]-c[2]); ld=np.maximum(ld,(1-sm(R*1.03,R*1.24,d))*(.15+.45*up))
    fattr(o,'lidd',ld)
    ns=np.zeros(len(CO))
    for i in np.nonzero((HD>.5)&(np.linalg.norm((CO-NOSE2-np.array([0,.012,-.006]))*np.array([.9,.6,1.]),axis=1)<.030))[0]:
        hh=TREE.ray_cast(Vector(CO[i]+NRM[i]*.0004),Vector(NRM[i]),.016); ns[i]=1. if hh[0] is not None and CO[i,2]<NOSE2[2]+.010 else 0.
    fattr(o,'nostril',ns); NOSTR[:]=[ns.sum()]
    mc=CO[LM>.3].mean(0); inn=np.zeros(len(CO))
    for i in np.nonzero((HD>.5)&(np.linalg.norm((CO-mc)*np.array([.7,.35,.9]),axis=1)<.055))[0]:
        h=TREE.ray_cast(Vector((CO[i,0],-.8,CO[i,2])),Vector((0,1,0))); inn[i]=1. if h[0] is not None and h[0].y<CO[i,1]-.004 and CO[i,1]>mc[1]+.002 else 0
    fattr(o,'inner',inn)
    x=o.modifiers.new('s','SUBSURF'); x.levels=1; x.render_levels=2; return o
def teeth(r):
    """an upper and a lower row, made here"""
    tm=plain('teeth',(.95,.92,.86),.3,Emission_Color=(1,.96,.92),Emission_Strength=.05,Subsurface_Weight=.2,Subsurface_Scale=.004); tg=plain('tongue',(.50,.13,.12),.35,Subsurface_Weight=.2,Subsurface_Scale=.005)
    mz=MC[2]; fy=MC[1]+.016
    for nm,zt,zb,ey in(('teethu',mz+.004,mz-.009,0),('teethl',mz-.010,mz-.021,.003)):
        vs,fs=[],[]; n=61
        for i in range(n):
            u=(i/(n-1)*2-1); x=u*.040; y=fy+ey+.030*u*u; g=.0012*(abs(math.sin(u*5*math.pi))<.22)
            for z,dy in((zt,.004),(zt*.5+zb*.5,0),(zb,.0015),(zb,.006)): vs.append((x,y+dy+g,z))
        for i in range(n-1):
            for j in range(3): a=i*4+j; fs.append((a,a+4,a+5,a+1))
        co=np.array(vs); o=mesh(nm,co,fs,[tm]); jaw(o,co,r,nm=='teethl') if nm=='teethl' else rigged(o,r,P+'Head')
    vs,fs=[],[]; n,m=14,16
    for i in range(n):
        for j in range(m): t=math.pi*i/(n-1); p=2*math.pi*j/m; vs.append((.024*math.sin(t)*math.cos(p),fy+.034-.026*math.cos(t),mz-.022+.007*math.sin(t)*math.sin(p)))
    for i in range(n-1):
        for j in range(m): a=i*m+j; b=i*m+(j+1)%m; fs.append((a,b,b+m,a+m))
    co=np.array(vs); o=mesh('tongue',co,fs,[tg]); jaw(o,co,r,True)
def jaw(o,co,r,alllow=False,low=None):
    """lower teeth and tongue drop with the jaw"""
    mz=CO[lipmask()>.3].mean(0)[2]; from scipy.spatial import cKDTree
    ch=np.nonzero((HD>.6)&(np.abs(CO[:,0])<.012)&(CO[:,2]<mz-.02)&(CO[:,1]<MC[1]+.03))[0]; d=DELTA['open'][ch].mean(0); low=np.ones(len(co)) if low is None else low; o.shape_key_add(name='Basis'); sk=o.shape_key_add(name='open',from_mix=False); sk.value=0; sk.slider_max=2
    sk.data.foreach_set('co',(co+(d*1.05+np.array([0,.002,-.010]))*low[:,None]).astype(np.float32).ravel()); rigged(o,r,P+'Head')
def face(objs,**kw):
    for o in objs:
        ks=o.data.shape_keys
        if ks:
            for k,v in kw.items():
                if k in ks.key_blocks: ks.key_blocks[k].value=v
def allkeys(): return [o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys]

class Skin:
    """moves the body with its bones in plain numbers, and keeps the shoulders round where bones alone would crease them"""
    def __init__(s,o):
        import scipy.sparse as sp
        s.o=o; s.names=sorted({k for i in BI for k in S.W0[i] if k.startswith(P)}); ix={n:i for i,n in enumerate(s.names)}; W=np.zeros((len(CO),len(s.names)))
        for a,i in enumerate(BI):
            for k,v in S.W0[i].items():
                if k.startswith(P): W[a,ix[k]]=v
        s.W=W/(W.sum(1)[:,None]+1e-9); i,j=[],[]
        for f in FACES:
            for a,b in zip(f,f[1:]+f[:1]): i+=[a,b]; j+=[b,a]
        A=sp.csr_matrix((np.ones(len(i)),(i,j)),(len(CO),)*2); A.data[:]=1; s.L=sp.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
        m=np.zeros(len(CO))
        for n,rr in (('LeftArm',.21),('RightArm',.21),('Neck',.15),('LeftHand',.085),('RightHand',.085)): d=np.linalg.norm(CO-S.BONES[P+n]['h'],axis=1); m=np.maximum(m,1-sm(rr*.62,rr,d))
        s.m=(m*(HD<.5))[:,None]; s.m=s.L@(s.L@s.m); s.rest=s.smooth(CO)
    def smooth(s,X):
        for _ in range(26): X=X+(s.L@X-X)*s.m*.85
        return X
    def update(s,rig,vals):
        X=CO.copy()
        for k,d in DELTA.items():
            v=vals.get(k,0)
            if abs(v)>1e-4: X+=d*v
        A=np.array([np.array(rig.pose.bones[n].matrix@rig.pose.bones[n].bone.matrix_local.inverted())[:3] for n in s.names]); M=np.tensordot(s.W,A,1); s.M=M; Y0=np.einsum('nij,nj->ni',M[:,:,:3],X)+M[:,:,3]; Ys=s.smooth(Y0); R=M[:,:,:3]; s.Y=Ys+np.einsum('nij,nj->ni',R,(CO-s.rest))+(Y0-(np.einsum('nij,nj->ni',R,CO)+M[:,:,3]))*0
        k=(s.m[:,0]<1e-4); s.Y[k]=Y0[k]; s.off=s.Y-Y0
        s.o.data.vertices.foreach_set('co',s.Y.astype(np.float32).ravel()); s.o.data.update()
class Rider:
    """beads and thread that lie on the skin: same bones, plus the skin's own correction"""
    def __init__(s,o,skin):
        from scipy.spatial import cKDTree
        s.o=o; s.sk=skin; s.R=np.array([v.co[:] for v in o.data.vertices]); d,s.i=cKDTree(CO).query(s.R,k=8); w=1/(d+1e-4)**2; s.w=w/w.sum(1)[:,None]; o.modifiers.clear() if not [m for m in o.modifiers if m.type!='ARMATURE'] else [o.modifiers.remove(m) for m in list(o.modifiers) if m.type=='ARMATURE']; o.parent=None
    def update(s): M=(s.sk.M[s.i]*s.w[:,:,None,None]).sum(1); Y=np.einsum('nij,nj->ni',M[:,:,:3],s.R)+M[:,:,3]+(s.sk.off[s.i]*s.w[:,:,None]).sum(1); s.o.data.vertices.foreach_set('co',Y.astype(np.float32).ravel()); s.o.data.update()
