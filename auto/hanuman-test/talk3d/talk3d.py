"""The 10-second test. usage: scene.py SHOT WIDTH SAMPLES OUTDIR [frames...]   shots: A 1..80, B 81..240"""
import bpy,sys,os,math,time,numpy as np
sys.path.insert(0,'/home/user/ht'); bpy.ops.wm.read_factory_settings(use_empty=True)
from han import *; import dress as DR, coat as CT, pose as PO, walk as K, place as PL
kv=PO.kv
CUT={'S':(1,125)}; FPS=16
# ---------------- acting. times in seconds
T0=3.3; V1,V2,V3=4.00,5.25,8.02
SYL=[(V1+.25,.34,.75,0,0),(V1+.62,.62,.45,0,0),(V1+.79,.42,.5,0,0),(V1+.95,.30,.8,0,0),(V2+.13,.46,.55,0,0),(V2+.27,1.0,.15,0,0),(V2+.43,.80,.30,0,0),(6.22,.50,.05,0,0),(V3+.09,.28,.75,0,0),(V3+.29,.28,.85,0,0),(V3+.42,.46,.45,0,1),(V3+.58,.70,.15,0,0),(V3+.73,.34,.8,0,0),(V3+.92,.62,.45,0,0)]
SLIP=5.95; LAND=7.17; FALL=6.02
def bump(t,c,a,b): return math.exp(-((t-c)/(a if t<c else b))**2)
BLK=[3.55,5.02,7.88,9.35,10.6]
def lidc(t):
    v=0
    for c in BLK: d=t-c; v=max(v,min(1,max(0,1+d/.09)) if d<0 else min(1,max(0,1-(d-.045)/.16)))
    return v*v*(3-2*v)
def vals(f):
    t=T0+(f-1)/FPS; op=wi=pr=0
    for i,(c,o,w,p,cl) in enumerate(SYL):
        nx=SYL[i+1][0]-c if i+1<len(SYL) else .3; pv=c-SYL[i-1][0] if i else .3; g=bump(t,c,min(.12,pv*.5),min(.15,nx*.5)); op=max(op,g*o); wi=max(wi,g*w)
        if cl: q=math.exp(-((t-(c-.09))/.045)**2); op*=1-.95*q; pr=max(pr,q)
    sm_=kv(t,[(3.3,.35),(3.8,.45),(4.6,.55),(5.1,.65),(5.8,1.1),(6.0,.4),(6.3,.05),(7.0,.15),(7.4,.10),(7.9,.5),(9.0,.65),(9.35,1.15),(10,1.25),(11.1,1.2)])
    up=kv(t,[(3.3,.8),(3.7,.55),(4.15,.95),(4.8,.55),(5.2,.7),(5.8,.8),(6.05,1.25),(6.7,.95),(7.15,.8),(7.4,1.1),(7.9,.5),(8.4,.9),(8.7,.6),(9.3,.85),(10,.7),(11,.6)]); inn=kv(t,[(3.3,.5),(4.0,.95),(4.9,.7),(5.7,.2),(6.1,.75),(7.3,.4),(8.0,.95),(9.2,.8),(10,.5),(11,.4)])
    b=lidc(t); G=gaze(f); dn=max(0,-(G[1]+G[3])/2)/30*.55; wd=.40+.3*bump(t,LAND+.05,.25,.45)+0*max(0,(G[1]+G[3])/2)/24*.6+max(0,up-.75)*.8+.6*bump(t,SLIP+.12,.08,.35)+.5*bump(t,LAND+.12,.08,.5)
    return dict(open=min(1.25,op*1.2)+.10*bump(t,9.7,.35,9),wide=wi*.5,press=pr*.5,smile=sm_*(1-.25*op),browUpL=up,browUpR=up*.92,browInL=inn,browInR=inn,blinkL=max(b,dn*.55),blinkR=max(b,dn*.55),wideL=wd*(1-b),wideR=wd*(1-b),part=.12*sm_)
# where he looks: (yaw,pitch) of each eye in head space, degrees; + yaw = his left, + pitch = up
LOOK=[(0,'up'),(3.6,'cam2'),(5.05,'up'),(5.3,'cam2'),(6.0,'up'),(6.3,'leaf'),(7.75,'cam2'),(8.72,'up'),(9.3,'cam')]
def g1(n,f):
    if n=='up': return (-16,17,-16,17)
    if n=='cam': return AIM(f)
    if n=='cam2': a=AIM(f); return (a[0]+7,a[1]-7,a[2]+7,a[3]-7)
    if n=='leaf': return LEAFEYE(f)
def gaze(f):
    t=T0+(f-1)/FPS; k=max(i for i,q in enumerate(LOOK) if q[0]<=t+1e-6); a=np.array(g1(LOOK[k][1],f),float); d=(t-LOOK[k][0])*FPS
    if k and d<3: u=(d+1)/4; u=u*u*(3-2*u); a=np.array(g1(LOOK[k-1][1],f),float)*(1-u)+a*u
    r=np.random.default_rng(int(t*2.2)+7).normal(size=2)*.6; return a+np.array([r[0],r[1],r[0],r[1]])
def head(f):
    t=T0+(f-1)/FPS
    ya=kv(t,[(3.3,-20),(3.6,-15),(3.95,9),(4.6,12),(5.0,8),(5.2,-14),(5.5,9),(5.85,11),(6.02,-16),(6.4,-10),(7.17,2),(7.7,3),(8.1,12),(8.6,6),(8.85,-15),(9.15,-12),(9.5,4),(10.2,6),(11.1,3)])
    pi=kv(t,[(3.3,-16),(3.6,-13),(3.95,3),(4.15,9),(4.4,2),(4.72,9),(5.0,2),(5.2,-13),(5.5,-1),(5.85,-6),(6.02,-20),(6.4,-19),(6.8,-10),(7.16,-2),(7.24,5),(7.5,3),(7.9,5),(8.2,1),(8.45,6),(8.85,-12),(9.15,-9),(9.5,5),(10.2,7),(11.1,5)])
    ro=kv(t,[(3.3,-3),(3.95,3),(4.7,8),(5.2,0),(5.7,-5),(6.0,-9),(6.4,-7),(7.17,-1),(7.9,2),(8.3,10),(8.85,4),(9.5,11),(10.3,12),(11.1,10)]); return ya,pi,ro
# weight, chest, shoulders, left hand: the body acts too
KV=lambda t,*c:[kv(t,k) for k in c]
def HIP_(t): return KV(t,[(3.3,.0),(4.0,.035),(5.1,.03),(5.6,-.01),(5.95,-.01),(6.12,-.055),(6.5,-.035),(7.2,-.03),(8.0,.02),(8.6,.05),(9.4,.045),(10.2,.0),(11.1,-.02)],[(3.3,0),(4.3,-.035),(5.0,-.02),(5.6,.02),(6.1,.03),(7.0,.0),(8.3,-.03),(9.4,.0),(11,0)],[(3.3,0),(4.2,-.012),(5.0,-.008),(5.6,.012),(5.95,.010),(6.12,-.070),(6.45,-.030),(7.1,-.012),(8.2,-.016),(9.4,.0),(11,0)],[(3.3,-4),(4.2,7),(5.0,5),(5.6,-3),(6.12,-11),(6.6,-6),(7.4,0),(8.3,8),(9.4,3),(11,0)],[(3.3,0),(4.2,4),(5.6,-1),(6.12,-7),(6.7,-3),(8.4,5),(9.6,3),(11,-1)],[(3.3,0),(4.2,3),(5.6,-2),(6.12,4),(7,1),(8.3,2),(11,0)])
def CHE_(t): return KV(t,[(3.3,-7),(4.1,8),(4.9,9),(5.5,-2),(5.9,-4),(6.12,-15),(6.6,-9),(7.3,-1),(8.2,10),(8.9,-3),(9.5,5),(11,2)],[(3.3,-1),(4.2,4),(5.0,3),(5.6,-2),(6.12,-10),(6.6,-5),(7.4,0),(8.3,7),(9.4,4),(11,1)],[(3.3,-2),(4.15,9),(4.45,5),(4.75,9),(5.1,4),(5.55,-8),(5.9,-8),(6.12,5),(6.5,-3),(7.16,0),(7.25,-4),(7.6,1),(8.3,6),(8.9,-3),(9.5,3),(11,1)])
def SHO_(t): return KV(t,[(3.3,0),(4.2,5),(5.0,3),(5.6,-3),(6.12,9),(6.6,4),(7.4,1),(8.25,8),(8.8,3),(9.5,4),(11,0)],[(3.3,0),(4.2,-7),(5.0,-4),(5.6,3),(6.12,-10),(6.6,-4),(7.4,0),(8.25,-15),(8.7,-5),(9.4,-7),(11,-1)])
def LEFT_(t): return np.array(KV(t,[(3.3,0),(4.2,-.02),(5.55,.05),(6.12,.09),(6.6,.04),(7.4,0),(8.3,.05),(9.0,.02),(11,0)],[(3.3,0),(4.2,-.01),(5.55,-.02),(6.12,-.05),(7.0,0),(11,0)],[(3.3,0),(4.2,-.015),(5.0,0),(5.55,.075),(5.9,.06),(6.12,-.045),(6.6,.01),(7.4,0),(8.3,.055),(8.8,.01),(11,0)]))
# Dec 31: the whole body acts half as much again, and never stands still (6.4-7.3 s he sways after the leaf, after 9.6 s he laughs and shifts his weight)
AMP=float(os.environ.get('AMP','1.5')); on=lambda t,a,b,s=.18: 1/(1+math.exp(-(t-a)/s))/(1+math.exp((t-b)/s))
def more(fn,ex): 
    z=np.array(fn(3.3),float)
    def g(t): v=z+AMP*(np.array(fn(t),float)-z)+np.array(ex(t),float); return v if fn is LEFT_ else list(v)
    return g
WL=lambda t:on(t,6.45,7.3); WE=lambda t:on(t,9.6,12); LA=lambda t:WE(t)*abs(math.sin((t-9.6)*7.5))*math.exp(-max(0,t-9.9)*.7)
PO.HIP=more(HIP_,lambda t:[.045*WL(t)*math.sin((t-6.45)*5.2)-.055*WE(t)*math.sin((t-9.6)*2.4),.0,-.018*WE(t)*abs(math.sin((t-9.6)*2.4)),6*WL(t)*math.sin((t-6.45)*5.2)-6*WE(t)*math.sin((t-9.6)*2.4),0,0])
PO.CHE=more(CHE_,lambda t:[-5*WL(t)*math.sin((t-6.45)*3.6)+6*LA(t),5*WL(t)*math.sin((t-6.45)*5.2)-5*WE(t)*math.sin((t-9.6)*2.4),3*WL(t)*math.cos((t-6.45)*4)-3*LA(t)])
PO.SHO=more(SHO_,lambda t:[7*LA(t)+3*WL(t),-7*LA(t)-3*WL(t)]); PO.LEFT=more(LEFT_,lambda t:[.02*WE(t)*math.sin((t-9.6)*2.4),0,.022*LA(t)])
def hand_off(f):
    t=T0+(f-1)/FPS; s=t-SLIP; w=0 if s<0 else math.exp(-s*3.0)*math.sin(s*13); q=kv(t,[(3.3,0),(4.2,-.008),(5.2,-.004),(5.55,.034),(5.9,.028),(6.10,-.050),(6.5,-.012),(7.2,0),(8.3,-.008),(9.4,.004),(11,0)]); h=PO.HIP(t); return np.array([.018*w+h[0]*.75,h[1]*.6,-.026*(w if w>0 else w*.6)+q]),w
_b=PO.body
PO_HOLD=PO.HOLD
def body(f):
    o,_=hand_off(f); PO.HOLD=lambda t:PO_HOLD(t)+o; return _b(1+(T0+(f-1)/FPS)*PO.FPS,head(f))   # Dec 31: the body now follows the same clock as the voice; before, it stood still for the first 5 s
MB={}
def mats(f):
    if f not in MB: MB[f]=body(f)
    return MB[f]
def headm(f): M=mats(f); return M['Head']@np.linalg.inv(K.RM['Head'])
CAM={}
def eyeang(f,tg):
    """yaw/pitch each eye needs to look at a world point"""
    H=headm(f); q=[]
    for s in 'lr': l=H[:3,:3].T@(np.asarray(tg)-(H@np.append(EYES[s][0],1))[:3]); q+=[math.degrees(math.atan2(l[0],-l[1])),math.degrees(math.atan2(l[2],math.hypot(l[0],l[1])))]
    return q
def AIM(f):
    q=eyeang(f,CAM[f][0]+np.array([.10,0,-.03])); m=(q[0]+q[2])/2; return (np.clip(m+(q[0]-m)*.5,-22,22),np.clip(q[1],-16,20),np.clip(m+(q[2]-m)*.5,-22,22),np.clip(q[3],-16,20))
_h=TREE.ray_cast(Vector((0,-.8,NOSE2[2]+.010)),Vector((0,1,0))); NB=np.array(_h[0])+np.array(_h[1])*.0085; NBN=np.array(_h[1])          # where the leaf lands, in head rest space
def leafpos(f):
    """glowing leaf: drifts down like a leaf, then sits on his nose"""
    t=T0+(f-1)/FPS; H=headm(f); end=(H@np.append(NB,1))[:3]; Rh=H[:3,:3]
    if t>=LAND: s=t-LAND; return end+Rh@np.array([0,0,.0015*math.exp(-s*6)*math.cos(s*22)]),Rh,(6*math.exp(-s*3)*math.sin(s*17),4*math.exp(-s*3)*math.cos(s*15),0),1
    if t<FALL: return None
    u=(t-FALL)/(LAND-FALL); st=np.array([-.20,-.42,2.32]); e_=u*u*(1.35-.35*u); p=st*(1-e_)+end*e_; sw=math.sin(u*2*math.pi*1.45+.5)*(1-u)**.6; p=p+np.array([.095*sw,-.05*math.sin(math.pi*u),.016*math.cos(u*17)*(1-u)]); return p,None,(26*sw,48*math.cos(u*2*math.pi*1.35+.5)*(1-u),70*(1-u)),u
def LEAFEYE(f):
    L=leafpos(max(f,46)); q=eyeang(f,L[0]+np.array([0,0,.004])); lim=27; return (np.clip(q[0],-24,lim),np.clip(q[1],-24,22),np.clip(q[2],-lim,24),np.clip(q[3],-24,22))
CK=[(3.3,.13,-2.02,1.53,-.07,-.05,1.645,78),(5.9,.10,-1.90,1.54,-.055,-.05,1.645,80),(6.5,.09,-1.90,1.52,-.045,-.05,1.675,79),(7.4,.07,-1.80,1.55,-.03,-.06,1.655,81),(11.1,.04,-1.62,1.58,-.02,-.08,1.645,83)]
def camera(f):
    t=T0+(f-1)/FPS; q=[kv(t,[(k[0],k[i]) for k in CK]) for i in range(1,8)]; n=np.array([.006*math.sin(t*1.3),.0,.005*math.sin(t*1.9+1)]); return np.array(q[:3])+n,np.array(q[3:6])+n*.4,q[6],(0,-.27,1.60),3.2
def area(name,loc,to,size,e,col,gl=False): l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new(name,l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=gl; return o
class Show:
    def __init__(s,W_=720,samples=24,fur=1.,env=True):
        sc=s.sc=bpy.context.scene; sc.render.fps=FPS; r=s.r=build_rig(); b=body_(r); s.E=eyes(r); lashes(r,plain('lashm',(.02,.010,.006),.4)); teeth(r); DR.all(r); DR.hide(b); s.skin=Skin(b); s.riders=[Rider(o,s.skin) for o in bpy.data.objects if o.name.startswith(('mala','janeu'))]
        s.coats,m=CT.coat(r,int(95000*fur),int(260000*fur)); s.tail=CT.Tail(m,int(40000*max(fur,.15))); s.keys=allkeys()
        g=s.gada=DR.gada(); s.root=link(bpy.data.objects.new('mroot',None)); s.fires=[]
        s.root.scale=(2.5,)*3
        if env: PL.world(sc); PL.mountain(s.root); s.fires=PL.camp(); PL.moon((15.,62,30),4.8)
        vs,fs=DR.ballv((0,0,0),1.,(1,1,1),28,18); vs=[np.array(v)*np.array([.150,.105,.225])*(1+.05*math.sin(9*math.atan2(v[1],v[0])))+np.array([0,S.HJ[1]+.075,EZ-.055]) for v in vs]; mo=mesh('manev',vs,fs,[plain('manem',LK['HAIR'],.5)]); rigged(mo,r,P+'Head')
        s.leaf(); s.motes()
        c=s.cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); sc.camera=c; c.data.sensor_width=36; c.data.sensor_fit='HORIZONTAL'; c.data.dof.use_dof=True; s.foc=link(bpy.data.objects.new('foc',None)); c.data.dof.focus_object=s.foc
        # firelight on his face, moonlight behind him
        s.key=area('key',(-1.7,-2.3,1.35),(0,0,1.35),.9,62,(1.,.66,.38),True); s.fill=area('fill',(1.9,-2.4,2.0),(0,0,1.4),1.6,17,(.55,.68,1.)); s.rim=area('rim',(1.7,2.0,2.7),(0,0,1.35),1.0,125,(.55,.70,1.)); s.rim2=area('rim2',(-1.7,1.6,1.7),(0,0,1.2),.8,52,(1.,.50,.22))
        s.catch=area('catch',(-.42,-2.2,2.25),(0,0,1.45),.34,5.5,(1.,.86,.70),True)
        l=bpy.data.lights.new('moonl','SUN'); l.energy=1.5; l.angle=.03; l.color=(.62,.74,1.); o=link(bpy.data.objects.new('moonl',l)); o.rotation_euler=(Vector((0,0,0))-Vector((3.4,4.0,5.2))).to_track_quat('-Z','Y').to_euler()
        l=bpy.data.lights.new('moonf','SUN'); l.energy=.55; l.angle=.2; l.color=(.55,.66,1.); o=link(bpy.data.objects.new('moonf',l)); o.rotation_euler=(Vector((0,0,0))-Vector((-3.,-5.0,4.0))).to_track_quat('-Z','Y').to_euler()
        sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=samples; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=3; cy.transmission_bounces=3; cy.transparent_max_bounces=14; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=3; cy.light_sampling_threshold=.02
        sc.render.use_persistent_data=True; sc.render.resolution_x=W_; sc.render.resolution_y=W_*832//480; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.95; sc.render.image_settings.file_format='PNG'
    def leaf(s):
        x=NT('gleaf'); a=x.attr('vein'); x.set(Base_Color=x.mix(a,(.035,.33,.075),(.20,.62,.22)),Emission_Color=x.mix(a,(.03,.75,.16),(.35,1.,.5)),Emission_Strength=x.math('ADD',.16,x.math('MULTIPLY',a,.45)),Roughness=.35); vs,fs=[],[]; nu,nv=17,34
        for j in range(nv):
            v=j/(nv-1); w=.0165*math.sin(math.pi*min(1,v*.94+.03))**.8*(1-.25*v)+.0004
            for i in range(nu): u=i/(nu-1)*2-1; vs.append((u*w,-.036+.072*v,.0045*u*u-.010*(v-.5)**2*4*.8+.0008*math.cos(v*40-abs(u)*4)))
        for j in range(nv-1):
            for i in range(nu-1): a=j*nu+i; fs.append((a,a+1,a+nu+1,a+nu))
        V,F=tube([np.array([0,-.030-.004*k,-.010+.001*k]) for k in range(4)],lambda t:.0010,'',None,6); k=len(vs); vs+=[tuple(q) for q in V]; fs+=[tuple(i+k for i in f) for f in F]
        s.lf=mesh('gleaf',vs,fs,[x.m]); fattr(s.lf,'vein',[1. if i<nu*nv and (i%nu==nu//2 or ((i//nu)+abs(i%nu-nu//2))%4==0) else 0. for i in range(len(vs))]); m=s.lf.modifiers.new('t','SOLIDIFY'); m.thickness=.0008; l=bpy.data.lights.new('lfl','POINT'); l.color=(.25,1.,.5); l.energy=.022; l.shadow_soft_size=.02; s.lfl=link(bpy.data.objects.new('lfl',l)); s.lf.rotation_mode='QUATERNION'
    def motes(s):
        """tiny glowing specks and bits of earth that drift down off the mountain"""
        rng=np.random.default_rng(3); a=NT('mote'); a.set(Base_Color=(0,0,0),Emission_Color=(.35,1.,.6),Emission_Strength=7.); e=plain('dirt',(.10,.05,.025),.9); s.mt=[]
        for k in range(64):
            g=k<40; o=mesh('mt',*DR.ballv((0,0,0),1,(1,1,1),8,6),[a.m if g else e]); o.scale=((rng.uniform(.0022,.005) if g else rng.uniform(.003,.010)),)*3; s.mt.append((o,rng.uniform(-1.3,1.1),rng.uniform(-1.6,.8),rng.random()*3.2,rng.uniform(.10,.24) if g else rng.uniform(1.3,2.),rng.random()*6.3,g))
    def frame(s,f):
        sc=s.sc; sc.frame_set(f); t=T0+(f-1)/FPS; CAM[f]=camera(f); M=mats(f); K.apply(s.r,[(1,M)]); 
        if s.r.animation_data: s.r.animation_data_clear()
        for b,m in K.basis_mats(M).items():
            pb=s.r.pose.bones[P+b]; mm=Matrix(m.tolist()); pb.rotation_quaternion=mm.to_quaternion(); 
            if b=='Hips': pb.location=mm.to_translation()
        V=vals(f); face(s.keys,**V); G=gaze(f)
        for q,o in s.E.items(): j=0 if q=='l' else 2; o.rotation_quaternion=Quaternion((0,0,1),math.radians(G[j]))@Quaternion((1,0,0),math.radians(-G[j+1]))
        bpy.context.view_layer.update(); s.skin.update(s.r,V); [c.update(s.r,V,s.skin) for c in s.coats]; [q.update() for q in s.riders]
        hp=M['Hips']@np.linalg.inv(K.RM['Hips']); tb=(hp@np.array([0,.105,DR.WZ-.01,1]))[:3]; w=lambda k,a,T_=2.6: a*math.sin(2*math.pi*t/T_-k*.55); fl=.10*bump(t,SLIP+.25,.12,.5)
        C=[(0,0,0),(-.03,.10,-.07),(-.20,.24,-.06),(-.42,.26,.06),(-.57,.25,.28),(-.58,.24,.52),(-.60,.23,.73),(-.72,.22,.86),(-.86,.22,.82),(-.90,.22,.70)]; s.tail.update([tb+np.array(c)+np.array([w(k,.0085*k)+fl*k*.10,w(k+2,.004*k),w(k+1,.004*k,2.1)+fl*k*.06]) for k,c in enumerate(C)])
        pc,pn,_=PO.palm(M); _,wob=hand_off(f); s.root.location=pc+np.array([-.005,.0,.020]); s.root.rotation_euler=(math.radians(.7*math.sin(t*1.9)+1.2*wob),math.radians(.8*math.sin(t*1.5+1)+2.6*wob),.35)
        # gada in the left fist, its head over the shoulder
        n='Left'; p=lambda q:M[q][:3,3]; R=M[n+'Hand'][:3,:3]@K.RM[n+'Hand'][:3,:3].T; pm=nrm_(R@K.palm0(n)); kn=nrm_(p(n+'HandIndex1')-p(n+'HandPinky1')); c=(p(n+'HandIndex1')+p(n+'HandPinky1')+p(n+'HandMiddle1')*2)/4*.80+p(n+'Hand')*.20+pm*.030; s.gada.rotation_mode='QUATERNION'; s.gada.location=c; s.gada.rotation_quaternion=Vector(kn).to_track_quat('Z','Y')
        L=leafpos(f); on=L is not None; s.lf.hide_render=s.lfl.hide_render=not on
        if on:
            q,Rh,e,u=L; base=Vector((0,0,1)).rotation_difference(Vector(NBN/np.linalg.norm(NBN)))@Quaternion((0,0,1),math.radians(68)); qe=Quaternion((0,1,0),math.radians(e[0]))@Quaternion((1,0,0),math.radians(e[1]))@Quaternion((0,0,1),math.radians(e[2])); s.lf.location=q; k_=1.25; s.lf.scale=(k_,)*3; s.lf.rotation_quaternion=(Matrix(Rh.tolist()).to_quaternion() if Rh is not None else Quaternion())@qe@base; s.lfl.location=q+np.array([0,-.03,.022])
        for o,x,y,ph,sp,a,g in s.mt: z=3.0-((ph+t*sp+ (0 if g else (bump(t,SLIP+.5,.3,.8)*.0)))%3.2); o.location=(x+.10*math.sin(t*.9+a),y+.06*math.cos(t*.7+a),z)
        [setattr(q_[0],'hide_render',True) for q_ in s.mt]          # this bit of earth falls right in front of his face
        for i,(o,l,e) in enumerate(s.fires): k=1+.10*math.sin(t*9.3+i*2)+.07*math.sin(t*15.1+i); l.energy=e*k; o.update(t+i*3.1)
        s.key.data.energy=(62 if False else 44)*(1+.045*math.sin(t*9.3)+.03*math.sin(t*15.7)); s.fill.data.energy=17 if False else 14; s.rim.data.energy=125 if False else 95
        l,to,ln,fo,fs=CAM[f] if not os.environ.get('CAMX') else eval(os.environ['CAMX']); s.cam.location=l; s.cam.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler(); s.cam.data.lens=ln; s.cam.data.dof.aperture_fstop=fs; s.foc.location=fo; bpy.context.view_layer.update()
def nrm_(v): return v/np.linalg.norm(v)
from han import body as body_

def depth_mat():
    x=NT('depthm'); g=x.n('ShaderNodeCameraData').outputs['View Z Depth']; inv=x.math('DIVIDE',1.,g); v=x.math('SUBTRACT',x.math('MULTIPLY',inv,1/(1/1.05-1/45)),(1/45)/(1/1.05-1/45)); v=x.math('POWER',x.math('MAXIMUM',x.math('MINIMUM',v,1.),0.),.75); m=x.m; nt=m.node_tree; e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(v,e.inputs['Color']); o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; nt.links.new(e.outputs[0],o.inputs['Surface']); return m
if __name__=='__main__':
    W_,sp_,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; a,b_,st=[int(v) for v in sys.argv[4].split(':')]; t0=time.time(); S_=Show(W_,sp_,float(os.environ.get('FUR','.12')),True); sc=S_.sc; print('built',round(time.time()-t0,1),flush=True); os.makedirs(out+'/rgb',exist_ok=True); os.makedirs(out+'/dep',exist_ok=True); vl=sc.view_layers[0]; dm=depth_mat(); wo=sc.world; bw=bpy.data.worlds.new('blk'); bw.use_nodes=True; bw.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); sc.cycles.max_bounces=3
    for f in range(a,b_+1,st):
        t0=time.time(); S_.frame(f); vs_=(sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure)
        if not os.environ.get('NORGB') and not os.path.exists(f'{out}/rgb/{f:04d}.png'): sc.render.filepath=f'{out}/rgb/{f:04d}.png'; bpy.ops.render.render(write_still=True)
        vl.material_override=dm; sc.world=bw; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.view_settings.exposure=0; sc.cycles.samples=6; sc.cycles.use_denoising=False; dof=S_.cam.data.dof.use_dof; S_.cam.data.dof.use_dof=False; sc.render.filepath=f'{out}/dep/{f:04d}.png'; bpy.ops.render.render(write_still=True)
        vl.material_override=None; sc.world=wo; sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure=vs_; sc.cycles.samples=sp_; sc.cycles.use_denoising=True; S_.cam.data.dof.use_dof=dof; print('done',f,round(time.time()-t0,1),flush=True)
