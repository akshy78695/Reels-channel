"""One shot, ready to draw. usage: scene.build('A'|'B'|'C'); global frame 1..240"""
import bpy, sys, os, math, json, struct, numpy as np
sys.path.insert(0,'/home/user/lk'); from girl import *; import hair as HR, dress as DR, act as A, walk as K, place as PL
CA=os.environ.get('CACHE','/home/user/cache')+'/'
CUT={'A':(1,77,'walk',0),'B':(78,137,'walk',0),'C':(138,240,'stand',137)}       # first, last, act, frames to subtract
def cached(o,path,first):
    for m in list(o.modifiers): o.modifiers.remove(m)
    o.vertex_groups.clear(); o.parent=None; m=o.modifiers.new('mc','MESH_CACHE'); m.cache_format='PC2'; m.filepath=path; m.frame_start=first; m.interpolation='LINEAR' if hasattr(m,'interpolation') else m.interpolation; return o
def pc2(path,a): a=np.asarray(a,np.float32); open(path,'wb').write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,a.shape[1],0.,1.,a.shape[0])+a.tobytes())
GOLD=None
def gold():
    global GOLD
    if GOLD is None or GOLD.name not in bpy.data.materials: GOLD=plain('gold',(.83,.52,.17),.24,1.)
    return GOLD
def ringmesh(name,c,ax,R_,r_,mat,n=40,k=8,ell=1.,up=None):
    ax=ax/np.linalg.norm(ax); u=np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [0,1.,0]); u/=np.linalg.norm(u); v=np.cross(ax,u); pts=[c+(u*math.cos(t)+v*math.sin(t)*ell)*R_ for t in np.linspace(0,2*math.pi,n,endpoint=False)]; vs,fs=[],[]
    for i in range(n):
        t=2*math.pi*i/n; o=(pts[i]-c); o/=np.linalg.norm(o)
        for j in range(k): a=2*math.pi*j/k; vs.append(pts[i]+(o*math.cos(a)+ax*math.sin(a))*r_)
    for i in range(n):
        for j in range(k): a=i*k+j; b=i*k+(j+1)%k; q=((i+1)%n)*k; fs.append((a,q+j,q+(j+1)%k,b))
    return mesh(name,vs,fs,[mat])
def ball(name,c,r_,mat,sc=(1,1,1)):
    o=PL.lathe(name,[(r_*math.sin(t),-r_*math.cos(t)) for t in np.linspace(0,math.pi,9)],[mat],12)
    for v in o.data.vertices: v.co=Vector((v.co.x*sc[0]+c[0],v.co.y*sc[1]+c[1],v.co.z*sc[2]+c[2]))
    return o
def join(name,obs):
    vs,fs,mi,ms=[],[],[],[]; 
    for o in obs:
        k=len(vs); m=o.data.materials[0]; 
        if m not in ms: ms.append(m)
        vs+=[v.co[:] for v in o.data.vertices]; fs+=[tuple(i+k for i in p.vertices) for p in o.data.polygons]; mi+=[ms.index(m)]*len(o.data.polygons); d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    return mesh(name,vs,fs,ms,True,mi)
def jewels(r):
    g=gold(); ruby=plain('ruby',(.36,.006,.02),.12,0,Coat_Weight=1.); pearl=plain('pearl',(.86,.80,.72),.22,Coat_Weight=.6); teal=plain('tealb',(.01,.16,.17),.18,Coat_Weight=1.); mar=plain('marb',(.32,.012,.035),.2,Coat_Weight=1.)
    BO=S.D['bones']
    for s,n in(('L','Left'),('R','Right')):
        e,h=BO[P+n+'ForeArm']['h'],BO[P+n+'Hand']['h']; ax=h-e; L=np.linalg.norm(ax); ax=ax/L; obs=[]
        t_=(CO-e)@ax; near=(np.linalg.norm(CO-e-t_[:,None]*ax,axis=1)); w=np.array([S.body['w'][i].get(P+n+'ForeArm',0) for i in BI])>.5
        for k,(d,m,rr) in enumerate(((.020,g,.0021),(.0255,mar,.0017),(.030,teal,.0017),(.0345,mar,.0017),(.0395,g,.0021))):
            q=w&(np.abs(t_-(L-d))<.008); R_=np.percentile(near[q],96)+.0022; c=e+ax*(L-d)+(CO[q].mean(0)-e-((CO[q].mean(0)-e)@ax)*ax); obs.append(ringmesh('b',c,ax,R_,rr,m,40))
        rigged(join('bangles'+s,obs),r,P+n+'ForeArm')
        # anklet with little bells
        a=BO[P+n+'Foot']['h']+np.array([0,0,.020]); w=np.array([S.body['w'][i].get(P+n+'Foot',0)+S.body['w'][i].get(P+n+'Leg',0) for i in BI])>.5; q=w&(np.abs(CO[:,2]-a[2])<.007); c=CO[q].mean(0); R_=np.linalg.norm((CO[q]-c)[:,:2],axis=1).max()+.002; obs=[ringmesh('a',c,np.array([0,.12,1.]),R_,.0017,pearl if False else g)]
        for i in range(14): t=2*math.pi*i/14; obs.append(ball('x',c+np.array([math.cos(t)*R_,math.sin(t)*R_,-.0045-.12*math.sin(t)*R_]),.0032,g))
        rigged(join('anklet'+s,obs),r,P+n+'Leg')
        # jhumka earring: hangs from the lobe
        sg=1 if s=='L' else -1; ear=CO[(HD>.9)&(CO[:,0]*sg>np.abs(CO[HD>.9][:,0]).max()*.86)]; lob=ear[np.argmin(ear[:,2])]+np.array([sg*.001,-.004,.004]); obs=[ball('s',lob+np.array([sg*.003,-.003,0]),.0052,g),ball('s2',lob+np.array([sg*.006,-.006,0]),.0028,ruby)]
        j=PL.lathe('j',[(.0015,0),(.004,-.002),(.011,-.007),(.0145,-.014),(.0150,-.019),(.0135,-.019),(.010,-.010),(0,-.006)],[g],20); [setattr(v,'co',v.co+Vector(lob)+Vector((sg*.004,-.003,-.010))) for v in j.data.vertices]; obs.append(j)
        for i in range(9): t=2*math.pi*i/9; obs.append(ball('p',lob+np.array([sg*.004+.0135*math.cos(t),-.003+.0135*math.sin(t),-.0325]),.0022,pearl))
        o=join('ear'+s,obs); e=link(bpy.data.objects.new('earp'+s,None)); hb=r.data.bones[P+'Head']; e.parent=r; e.parent_type='BONE'; e.parent_bone=P+'Head'; e.matrix_parent_inverse=(hb.matrix_local@Matrix.Translation((0,hb.length,0))).inverted(); e.location=lob; o.parent=e; o.matrix_parent_inverse=Matrix.Translation(-Vector(lob)); EAR[s]=e
    # bindi, nose stud
    def front(x,z): h=TREE.ray_cast(Vector((x,-.6,z)),Vector((0,1,0))); return np.array(h[0]),np.array(h[1])
    ez=EYES['l'][0][2]; R=EYES['l'][1]; p,n=front(0,ez+R*1.16); o=ball('bindi',p,.0042,plain('bindi',(.34,.008,.03),.35),(1,.35,1.25)); rigged(o,r,P+'Head'); transfer_head(o)
    nose=CO[np.argmin(np.where((HD>.8)&(np.abs(CO[:,0])<.01)&(CO[:,2]<ez-.02),CO[:,1],9))]; h=TREE.ray_cast(Vector((-.4,nose[1]+.013,nose[2]-.001)),Vector((1,0,0))); 
    if h[0]: o=ball('stud',np.array(h[0])+np.array([-.0004,0,0]),.0020,g); rigged(o,r,P+'Head')
    # necklace: a fine gold chain of beads lying on the collarbones
    obs=[]; pts=[]
    for a in np.linspace(-1.75,1.75,58):
        d=np.array([math.sin(a),-math.cos(a),0]); z=1.292-.062*max(0,math.cos(a))**1.5; h=TREE.ray_cast(Vector((d[0]*.4,-.02+d[1]*.4,z)),Vector(-d)); 
        if h[0] is not None and h[0].z<1.33: q=np.array(h[0]+h[1]*.0022); pts.append(q); obs.append(ball('n',q,.0026,g))
    m=pts[len(pts)//2]; obs.append(ball('np',m+np.array([0,-.003,-.008]),.0062,ruby,(1,.6,1.3))); obs.append(ball('np2',m+np.array([0,-.003,-.018]),.0028,pearl)); o=join('neck',obs); co=np.array([v.co[:] for v in o.data.vertices]); rigged(o,r,near_weights(co))
    # belt over the top of the pleats
    a,q=DR.ring(.958); q=np.maximum(q,.06); from scipy.ndimage import gaussian_filter1d; q=gaussian_filter1d(q,16,mode='wrap')+.0165; c=np.stack([q*np.sin(a),DR.CYB-q*np.cos(a),np.full(len(a),.958)],1)[::6]; n=len(c); vs,fs=[],[]
    for i in range(n):
        o_=c[i]-np.array([0,DR.CYB,.958]); o_/=np.linalg.norm(o_)
        for dz,do in((-.011,0),(-.009,.0030),(.009,.0030),(.011,0)): vs.append(c[i]+o_*do+np.array([0,0,dz]))
    for i in range(n):
        for j in range(3): k=((i+1)%n)*4; fs.append((i*4+j,k+j,k+j+1,i*4+j+1))
    o=mesh('belt',vs,fs,[g]); rigged(o,r,near_weights(np.array(vs),k=8))
EAR={}
def transfer_head(o): pass
def plait(r,kind,first,hm):
    d=np.load(CA+kind+'_plait.npz'); X,F=d['X'],d['F']; pl=HR.Plait(); V=[pl.verts(x,f) for x,f in zip(X,F)]; o=mesh('plait',V[0],pl.faces,[HR.plait_mat('plaitm',(.020,.0095,.0065))]); HR.uv_grid(o,pl.n,pl.k); pc2(CA+kind+'_plait.pc2',V); cached(o,CA+kind+'_plait.pc2',first); x=o.modifiers.new('s','SUBSURF'); x.levels=0; x.render_levels=1
    # jasmine string round the top of the plait, and a red-gold tassel tie near the end
    ja=plain('jasmine',(.90,.88,.80),.55,Subsurface_Weight=.4,Subsurface_Scale=.006); bud=[]; rng=np.random.default_rng(6); bv=[(.0056*math.sin(t)*(1-.25*math.cos(t)),.0088*-math.cos(t)) for t in np.linspace(0,math.pi,6)]; B0=[(a*math.cos(p),a*math.sin(p),z) for a,z in bv for p in np.linspace(0,2*math.pi,6,endpoint=False)]; BF=[(j*6+i,j*6+(i+1)%6,j*6+6+(i+1)%6,j*6+6+i) for j in range(5) for i in range(6)]; B0=np.array(B0)
    N=150; U=.105+.115*np.arange(N)/N+rng.normal(size=N)*.002; PH=np.arange(N)*2.399+rng.normal(size=N)*.2; TL_=[rng.normal(size=3) for _ in range(N)]; Vj=[]; Vt=[]; tU=.905; 
    from scipy.interpolate import CubicSpline
    def frame_at(x,f,u): 
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))]); s=L/L[-1]; cs=CubicSpline(s,x); c=cs(u); t=cs(u,1); t/=np.linalg.norm(t,axis=-1)[...,None]; ff=CubicSpline(s,f)(u); ff-=t*(ff*t).sum(-1)[...,None]; ff/=np.linalg.norm(ff,axis=-1)[...,None]; return c,t,ff,np.cross(t,ff)
    tz=np.linspace(0,1,14); tp=np.where(tz<.12,.0125,np.where(tz<.2,.0095,.0095+.0085*np.sin(np.clip((tz-.2)/.8,0,1)*2.6)))*np.where(tz>.97,.75,1); 
    for x,f in zip(X,F):
        c,t,ff,w=frame_at(x,f,U); rr=.0275-.012*U**1.2; o_=(ff*np.sin(PH)[:,None]*.72+w*np.cos(PH)[:,None]); p=c+o_*rr[:,None]; z=o_*1.0+t*.35+np.array(TL_)*.22; z/=np.linalg.norm(z,axis=1)[:,None]; a=np.cross(z,t); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(z,a); Vj.append((p[:,None]+a[:,None]*B0[None,:,0:1]+b[:,None]*B0[None,:,1:2]+z[:,None]*B0[None,:,2:3]).reshape(-1,3))
        c,t,ff,w=frame_at(x,f,np.array([tU,1.])); dn=t[1]; rows=[]
        for q,rd in zip(tz,tp): 
            cc=c[0]+(c[1]-c[0])*min(1,q*1.2)+dn*max(0,q-.83)*.10; rows+= [cc+(ff[1]*math.sin(g)+w[1]*math.cos(g))*rd*(1+.10*math.cos(9*g)*(q>.2)) for g in np.linspace(0,2*math.pi,36,endpoint=False)]
        Vt.append(np.array(rows))
    jf=[tuple(i+36*k for i in f) for k in range(N) for f in BF]; o=mesh('gajra',Vj[0],jf,[ja]); pc2(CA+kind+'_gajra.pc2',Vj); cached(o,CA+kind+'_gajra.pc2',first)
    tf=[(j*36+i,j*36+(i+1)%36,j*36+36+(i+1)%36,j*36+36+i) for j in range(13) for i in range(36)]; o=mesh('tassel',Vt[0],tf,[plain('tass',(.34,.012,.035),.55,Sheen_Weight=.5),gold()],True,[1 if j<2 else 0 for j in range(13) for i in range(36)]); pc2(CA+kind+'_tassel.pc2',Vt); cached(o,CA+kind+'_tassel.pc2',first)
def face_anim(shot,a0,a1,E,eyekeys):
    """lips from lips.json, blinks, brows, gaze. frames are global"""
    d=json.load(open('/home/user/lk/lips.json')); T0=2.0; n=a1-a0+1; t=(np.arange(a0,a1+1)-1)/24; g=lambda c,w:np.exp(-((t-c)/w)**2)
    op=np.zeros(n); wi=np.zeros(n); pu=np.zeros(n); pr=np.zeros(n)
    sy=d['syl']
    for i,s in enumerate(sy):
        c=s['t']+T0; nx=sy[i+1]['t']+T0-c if i+1<len(sy) else .3; pv=c-(sy[i-1]['t']+T0) if i else .3; wl,wr=min(.13,pv*.50),min(.15,nx*.50); G=np.where(t<c,g(c,wl),g(c,wr)); op=np.maximum(op,G*s['open']); wi=np.maximum(wi,G*s['wide']); pu=np.maximum(pu,G*s['pucker'])
        if s['close']: q=np.exp(-((t-(c-min(.10,pv*.45)))/.045)**2); op*=1-.95*q; pr=np.maximum(pr,q)
    talk=((t>T0+d['A'][0]-.05)&(t<T0+d['A'][1]+.05))|((t>T0+d['B'][0]-.05)&(t<T0+d['B'][1]+.05)); 
    smile=np.interp(t,[0,1.7,2.1,5.0,5.5,8.5,9.0,10],[.42,.40,.08,.08,.05,.06,.50,.60]); up=np.interp(t,[0,3.4,3.9,4.6,5.3,7.1,7.45,8.8,9.2,10],[.05,.05,.30,.12,.05,.12,.75,.55,.32,.28]); inn=np.interp(t,[0,5.4,6.2,7.2,7.6,10],[0,0,.35,.30,.10,.05])
    bl=np.zeros(n)
    for c in(.9,2.95,4.95,6.55,8.72): 
        dt=t-c; bl=np.maximum(bl,np.where(dt<0,np.clip(1+dt/.085,0,1),np.clip(1-(dt-.04)/.15,0,1)))
    bl=bl*bl*(3-2*bl)
    # gaze: towards real things (the camera, the diya in her hand, the lake), with quick eye jumps between them
    ang={}
    fn=A.walk_pose if a1<=137 else A.stand_pose; sub=0 if a1<=137 else 137; HM=[fn(f-sub) for f in range(a0,a1+1)]
    for nm in('cam','diya','lake','path'):
        rows=[]
        for i,M in enumerate(HM):
            Hw=M['Head']@np.linalg.inv(K.RM['Head']); y=M['Hips'][1,3]
            tg={'cam':CAMP[a0+i],'diya':M['LeftHandMiddle1'][:3,3]+np.array([0,-.05,.05]),'lake':np.array([3.2,y-4.5,.7]),'path':np.array([-.1,y-3.2,.25])}[nm]; q=[]
            for s in 'lr': l=Hw[:3,:3].T@(tg-(Hw@np.append(EYES[s][0],1))[:3]); q+=[math.degrees(math.atan2(l[0],-l[1])),math.degrees(math.atan2(-l[2],math.hypot(l[0],l[1])))]
            m=(q[0]+q[2])/2; rows.append((np.clip(m+(q[0]-m)*.6,-26,26),np.clip(q[1],-14,20),np.clip(m+(q[2]-m)*.6,-26,26),np.clip(q[3],-14,20)))
        ang[nm]=np.array(rows)
    GZ=np.zeros((n,4)); ek=eyekeys
    for i in range(n):
        f=a0+i; k=max(j for j,e in enumerate(ek) if e[0]<=f); cur=ang[ek[k][1]][i]; 
        if k and f-ek[k][0]<4: u=(f-ek[k][0]+1)/5; u=u*u*(3-2*u); cur=ang[ek[k-1][1]][i]*(1-u)+cur*u
        GZ[i]=cur
    dn=np.clip(np.convolve(np.pad((GZ[:,1]+GZ[:,3])/2,2,'edge'),[.1,.2,.4,.2,.1],'valid')/30,0,1)*.5
    rng=np.random.default_rng(3); sac=np.repeat(rng.normal(size=(n//11+2,2)),11,0)[:n]*np.array([.7,.45])
    V=dict(open=op*.80,wide=wi*.30*(1-pu),pucker=pu*.85,press=pr*.55,smile=smile*(1-.4*pu),browUpL=up,browUpR=up*.88,browInL=inn,browInR=inn,blinkL=np.maximum(bl*1.13,dn),blinkR=np.maximum(bl*1.13,dn),wideL=np.clip(up-.35,0,1)*.5,wideR=np.clip(up-.35,0,1)*.5)
    for o in allkeys():
        kb=o.data.shape_keys.key_blocks
        for k,v in V.items():
            if k in kb:
                for f in range(n): kb[k].value=float(v[f]); kb[k].keyframe_insert('value',frame=a0+f)
    for s,o in E.items():
        j=0 if s=='l' else 2
        for f in range(n): o.rotation_quaternion=Quaternion((0,0,1),math.radians(GZ[f,j]+sac[f,0]))@Quaternion((1,0,0),math.radians(GZ[f,j+1]+sac[f,1]+4*bl[f])); o.keyframe_insert('rotation_quaternion',frame=a0+f)
EYEK={'A':[(1,'lake'),(27,'path'),(44,'cam')],'B':[(78,'cam'),(100,'lake'),(117,'cam')],'C':[(138,'cam'),(144,'diya'),(173,'cam'),(214,'lake'),(224,'cam')]}
CAMP={}
def area(name,loc,to,size,e,col,cam=False): l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new(name,l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=cam; return o
def follow(o,f0,f1,fn):
    for f in range(f0,f1+1):
        loc,to=fn(f); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
def girl_y(f): return -(2*A.G.step)*((f-1)/24+A.PH0)/A.G.T
def build(shot,env=True,W_=720,samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True); global GOLD; GOLD=None; EAR.clear()
    f0,f1,kind,sub=CUT[shot]; first=sub+1; sc=bpy.context.scene; sc.render.fps=24; sc.frame_start,sc.frame_end=f0,f1
    r=build_rig(); b=body(r); E=eyes(r); dk=plain('lashm',(.006,.004,.004),.35); br=plain('browm',(.020,.010,.007),.95,Specular_IOR_Level=.1); lashes(r,dk); brows(r,br); teeth(r); hm=HR.hair_mat('hairm',(.020,.0095,.0065)); HR.scalp_hair(r,hm); HR.scalp_cap(r,plain('capm',(.012,.006,.004),.7)); DR.blouse(r); jewels(r)
    # hide skin that is under cloth
    hide=((DR.TWT>.55)&(CO[:,2]<1.10)&(CO[:,2]>.30))|((CO[:,2]<.62)&(CO[:,2]>.30)); hide[DR.UNDER]=True; g=b.vertex_groups.new(name='under'); [g.add([int(i)],1,'REPLACE') for i in np.nonzero(hide)[0]]; m=b.modifiers.new('mask','MASK'); m.vertex_group='under'; m.invert_vertex_group=True; b.modifiers.move(len(b.modifiers)-1,0)
    sk,dr=DR.skirt(r),DR.drape(r)
    for o in(sk,dr): cached(o,CA+f'{kind}_{o.name}.pc2',first); x=o.modifiers.new('s','SUBSURF'); x.levels=0; x.render_levels=1; x=o.modifiers.new('t','SOLIDIFY'); x.thickness=.0014; x.offset=0
    plait(r,kind,first,hm)
    fn=A.walk_pose if kind=='walk' else A.stand_pose; K.apply(r,[(f,fn(f-sub)) for f in range(f0-1,f1+2)])
    CAMP.clear(); CAMP.update(camera(shot,f0,f1,True)); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('cam','foc'))]; face_anim(shot,f0,f1,E,EYEK[shot])
    # the diya in her palm, with the light it gives
    PL.PARTS=None; PL.FL.clear(); c_=bpy.data.collections.new('env0'); sc.collection.children.link(c_); PL.COL['env']=c_; hd,hf=PL.diya((0,0,0),0,1.05,False); PL.FL.append((hf,.80,3.)); hd.data=hd.data.copy()
    x=NT('reddiya'); oc=x.n('ShaderNodeTexCoord').outputs['Object']; sp_=x.n('ShaderNodeSeparateXYZ'); x.l(oc,sp_.inputs[0]); z=sp_.outputs[2]; an=x.math('ARCTAN2',sp_.outputs[0],sp_.outputs[1]); dt=x.math('ADD',x.math('POWER',x.math('DIVIDE',x.math('SUBTRACT',z,.0155),.0030),2.),x.math('POWER',x.math('MULTIPLY',x.math('SUBTRACT',x.math('FRACT',x.math('MULTIPLY',an,18/6.2832)),.5),4.2),2.)); gl=x.math('MAXIMUM',x.math('GREATER_THAN',z,.0235),x.math('LESS_THAN',dt,1.)); x.set(Base_Color=x.mix(gl,(.30,.012,.018),(.86,.55,.18)),Metallic=x.math('MULTIPLY',gl,.8),Roughness=.36,Emission_Color=(1.,.25,.05),Emission_Strength=x.math('MULTIPLY',x.attr('glow'),.16)); hd.data.materials[0]=x.m; wk=PL.inst(PL.PARTS[2],(0,0,0),(0,0,0),1.05); lp=bpy.data.lights.new('dl','POINT'); lp.color=(1.,.50,.17); lp.shadow_soft_size=.035; lo=link(bpy.data.objects.new('dl',lp)); rng=np.random.default_rng(8)
    for f in range(f0-1,f1+2):
        M=fn(f-sub); p=lambda q:M[q][:3,3]; c=(p('LeftHandMiddle1')*.55+p('LeftHand')*.33+p('LeftHandIndex1')*.12); pn=K.palm0('Left'); R_=M['LeftHand'][:3,:3]@K.RM['LeftHand'][:3,:3].T; up=R_@pn; c=c+up*.0175+np.array([0,0,.0035]); up=up*.35+np.array([0,0,1.]); up/=np.linalg.norm(up); q=Vector(up).to_track_quat('Z','Y'); q=Vector((0,0,1)).rotation_difference(Vector(up))
        for o in(hd,hf,wk): o.rotation_mode='QUATERNION'; o.location=c; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        t=f/24; lo.location=c+np.array([0,-.056,.095]); lp.energy=(1.0 if shot!='C' else .42)*(1+.09*math.sin(t*9.1)+.07*math.sin(t*17.3+1)+.05*math.sin(t*5.2)); lo.keyframe_insert('location',frame=f); lp.keyframe_insert('energy',frame=f)
    # earrings swing
    for s,e in EAR.items():
        for f in range(f0-1,f1+2): t=f/24; k=1. if kind=='walk' else .25; e.rotation_euler=(math.radians(9*k*math.sin(4*math.pi*t/A.G.T+.8)),math.radians(7*k*math.sin(2*math.pi*t/A.G.T+.3)),0); e.keyframe_insert('rotation_euler',frame=f)
    if env:
        fl=list(PL.FL); keep=PL.PARTS; PL.build(); PL.FL.extend(fl); PL.flicker(f0,f1); PL.drift(1,241)
        if shot=='A': PL.motes(26,((-1.6,-6,.3),(3.,6,1.9)),f0,f1)
        elif shot=='B': PL.motes(26,((-1.5,-5.6,.8),(2.4,4,1.8)),f0,f1,2)
        else: PL.motes(30,((-1.6,-5.2,.9),(2.2,3,1.8)),f0,f1,3)
    else:
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.40,.50,1); mesh('fl',[(-9,-19,0),(9,-19,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],[plain('g',(.3,.3,.3),.6)])
    lights(shot,f0,f1); camera(shot,f0,f1)
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=samples; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=3; cy.transmission_bounces=2; cy.transparent_max_bounces=6; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4; cy.sample_clamp_direct=0; cy.light_sampling_threshold=.02; cy.seed=1; cy.use_animated_seed=True if hasattr(cy,'use_animated_seed') else False
    sc.render.use_persistent_data=True; sc.render.resolution_x=W_; sc.render.resolution_y=W_*16//9; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; sc.render.image_settings.file_format='PNG'
    sc.render.use_motion_blur=False; return r
def lights(shot,f0,f1):
    if shot in 'AB':
        k=area('key',(0,0,0),(0,0,1),1.3,62,(1.,.72,.49),True); follow(k,f0,f1,lambda f:((-1.5,girl_y(f)-2.1,1.95),(0,girl_y(f),1.15)))
        q=area('rim',(0,0,0),(0,0,1),1.2,85,(1.,.50,.34)); follow(q,f0,f1,lambda f:((1.9,girl_y(f)+2.0,2.0),(0,girl_y(f),1.1)))
        h=area('rim2',(0,0,0),(0,0,1),1.0,36,(.55,.45,1.)); follow(h,f0,f1,lambda f:((-1.8,girl_y(f)+1.7,2.3),(0,girl_y(f),1.2)))
    else:
        y=A.ST_Y; area('key',(-.95,y-1.5,1.85),(0,y,1.38),.9,22,(1.,.73,.50),True); area('rim',(1.3,y+1.4,1.9),(0,y,1.35),.9,34,(1.,.50,.34)); area('rim2',(-1.2,y+1.2,2.0),(0,y,1.4),.8,17,(.55,.45,1.)); area('fill',(.55,y-1.9,1.25),(0,y,1.42),1.1,6.5,(1.,.70,.52))
def camera(shot,f0,f1,only=False):
    c=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); bpy.context.scene.camera=c; d=c.data; d.dof.use_dof=True; d.sensor_width=36; d.sensor_fit='HORIZONTAL'; e=link(bpy.data.objects.new('foc',None)); d.dof.focus_object=e
    from scipy.interpolate import PchipInterpolator as Pc
    n=f1-f0
    if shot=='A':      # full body, camera drifting back ahead of her
        d.lens=85; d.dof.aperture_fstop=2.8; fn=lambda f:((-1.02+.16*(f-f0)/n,girl_y(f)-3.05+.12*(f-f0)/n,.98),(.10,girl_y(f),.90)); ff=lambda f:(0,girl_y(f)-.05,1.2)
    elif shot=='B':
        d.lens=106; d.dof.aperture_fstop=3.6; fn=lambda f:((-.62+.14*(f-f0)/n,girl_y(f)-1.95,1.40),(.045,girl_y(f),1.335)); ff=lambda f:(0,girl_y(f)-.14,1.5)
    else:
        y=A.ST_Y; d.lens=90; d.dof.aperture_fstop=4.5; s=lambda f:sm(0,1,(f-f0)/n); fn=lambda f:((-.26+.12*s(f),y-1.42+.24*s(f),1.45),(.02,y,1.352+.030*s(f))); ff=lambda f:(0,y-.155,1.46)
    if only: return {f:np.array(fn(f)[0]) for f in range(f0,f1+1)}
    follow(c,f0,f1,fn)
    for f in range(f0,f1+1): e.location=ff(f); e.keyframe_insert('location',frame=f)
if __name__=='__main__':
    # usage: scene.py SHOT WIDTH SAMPLES OUTDIR frames...   (env 0/1 by ENV)
    import time; sh,W_,sp_,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; t=time.time(); build(sh,os.environ.get('ENV','1')=='1',W_,sp_); print('built',round(time.time()-t,1),flush=True); os.makedirs(out,exist_ok=True); sc=bpy.context.scene; f0,f1=CUT[sh][:2]
    fr=[int(x) for x in sys.argv[5:]] if len(sys.argv)>5 else range(f0,f1+1)
    for f in fr:
        p=f'{out}/{f:04d}.png'
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        t=time.time(); sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True); print('done',f,round(time.time()-t,1),flush=True)
