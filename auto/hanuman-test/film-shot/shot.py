"""The 10-second test. usage: scene.py SHOT WIDTH SAMPLES OUTDIR [frames...]   shots: A 1..80, B 81..240"""
import bpy,sys,os,math,time,numpy as np
sys.path.insert(0,'/home/user/hs'); bpy.ops.wm.read_factory_settings(use_empty=True)
from han import *; import dress as DR, coat as CT, pose as PO, walk as K, place as PL
kv=PO.kv
CUT={'S':(1,81)}; FPS=16
# ---------------- acting. times in seconds
SYL=[]; SLIP=-50.; LAND=2.95; DROP=.0
def bump(t,c,a,b): return math.exp(-((t-c)/(a if t<c else b))**2)
BLK=[3.42]
def lidc(t):
    v=0
    for c in BLK: d=t-c; v=max(v,min(1,max(0,1+d/.09)) if d<0 else min(1,max(0,1-(d-.045)/.16)))
    return v*v*(3-2*v)
def vals(f):
    t=(f-1)/FPS; op=wi=pr=0
    for i,(c,o,w,p,cl) in enumerate(SYL):
        nx=SYL[i+1][0]-c if i+1<len(SYL) else .3; pv=c-SYL[i-1][0] if i else .3; g=bump(t,c,min(.12,pv*.5),min(.15,nx*.5)); op=max(op,g*o); wi=max(wi,g*w)
        if cl: q=math.exp(-((t-(c-.09))/.045)**2); op*=1-.95*q; pr=max(pr,q)
    sm_=kv(t,[(0,.25),(1.6,.15),(2.7,.05),(2.95,.0),(3.3,.10),(3.75,.75),(4.3,1.15),(5.1,1.25)]); up=kv(t,[(0,.7),(2.0,.9),(2.8,1.05),(3.05,1.25),(3.5,.9),(4.0,.75),(5.1,.8)]); inn=kv(t,[(0,.4),(2.0,.5),(2.9,.6),(3.5,.6),(4.0,.9),(5.1,.95)]); op=.55*bump(t,3.12,.16,.35)+.10*sm(3.9,4.4,t)
    b=lidc(t); G=gaze(f); dn=max(0,-(G[1]+G[3])/2)/30*.55; wd=.55+.6*bump(t,LAND+.05,.25,.45)+0*max(0,(G[1]+G[3])/2)/24*.6+max(0,up-.75)*.8+.6*bump(t,SLIP+.12,.08,.35)+.5*bump(t,LAND+.12,.08,.5)
    return dict(open=op*.85+.10*bump(t,9.7,.35,9),wide=wi*.35,press=pr*.5,smile=sm_*(1-.25*op),browUpL=up,browUpR=up*.92,browInL=inn,browInR=inn,blinkL=max(b,dn*.55),blinkR=max(b,dn*.55),wideL=wd*(1-b),wideR=wd*(1-b),part=.12*sm_)
# where he looks: (yaw,pitch) of each eye in head space, degrees; + yaw = his left, + pitch = up
LOOK=[(0,'leaf'),(3.52,'cam')]
def g1(n,f):
    if n=='up': return (-16,17,-16,17)
    if n=='cam': return AIM(f)
    if n=='cam2': a=AIM(f); return (a[0]+7,a[1]-7,a[2]+7,a[3]-7)
    if n=='leaf': return LEAFEYE(f)
def gaze(f):
    t=(f-1)/FPS; k=max(i for i,q in enumerate(LOOK) if q[0]<=t+1e-6); a=np.array(g1(LOOK[k][1],f),float); d=(t-LOOK[k][0])*FPS
    if k and d<3: u=(d+1)/4; u=u*u*(3-2*u); a=np.array(g1(LOOK[k-1][1],f),float)*(1-u)+a*u
    r=np.random.default_rng(int(t*2.2)+7).normal(size=2)*.6; return a+np.array([r[0],r[1],r[0],r[1]])
def head(f):
    t=(f-1)/FPS; return kv(t,[(0,-6),(1.5,-5),(2.4,-2),(2.95,0),(3.5,1),(4.2,5),(5.1,6)]),kv(t,[(0,-30),(1.4,-27),(2.2,-13),(2.8,-3),(2.95,-2),(3.05,2),(3.5,4),(4.2,7),(5.1,6)]),kv(t,[(0,-4),(2.4,-2),(3.0,0),(3.6,3),(4.3,8),(5.1,9)])
def hand_off(f):
    t=(f-1)/FPS; s=t-SLIP; w=0 if s<0 else math.exp(-s*3.4)*math.sin(s*15); return np.array([.012*w,.0,-.030*(w if w>0 else w*.6)]),w
_b=PO.body
PO_HOLD=PO.HOLD
def body(f):
    o,_=hand_off(f); PO.HOLD=lambda t:PO_HOLD(t)+o; return _b(f,head(f))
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
    t=(f-1)/FPS; H=headm(f); end=(H@np.append(NB,1))[:3]; Rh=H[:3,:3]
    if t>=LAND: s=t-LAND; return end+Rh@np.array([0,0,.0015*math.exp(-s*6)*math.cos(s*22)]),Rh,(6*math.exp(-s*3)*math.sin(s*17),4*math.exp(-s*3)*math.cos(s*15),0),1
    u=t/LAND; st=np.array([-.25,-2.95,5.05]); e_=u*u*(1.6-.6*u); p=st*(1-e_)+end*e_; p[1]=st[1]+(end[1]-st[1])*sm(.15,1.,u); sw=math.sin(u*2*math.pi*1.9+.5)*(1-u)**.6; p=p+np.array([(.26*(1-u)+.05)*sw,-.05*math.sin(math.pi*u),.012*math.cos(u*17)*(1-u)]); return p,None,(22*sw,48*math.cos(u*2*math.pi*1.35+.5)*(1-u),70*(1-u)),u
def LEAFEYE(f):
    L=leafpos(f); q=eyeang(f,L[0]+np.array([0,0,.004])); lim=27; return (np.clip(q[0],-24,lim),np.clip(q[1],-24,22),np.clip(q[2],-lim,24),np.clip(q[3],-24,22))
CK=[(0,.30,-4.35,4.62,-.18,-2.75,4.95,42),(.9,.62,-4.75,3.70,-.12,-2.0,4.15,38),(1.7,.66,-4.0,2.35,-.14,-.6,2.75,38),(2.4,.40,-2.75,1.72,-.10,-.15,1.86,46),(3.0,.17,-2.05,1.56,-.02,-.12,1.70,70),(5.1,.05,-1.60,1.62,.0,-.10,1.705,98)]
def camera(f):
    t=(f-1)/FPS; q=[kv(t,[(k[0],k[i]) for k in CK]) for i in range(1,8)]; z=np.array(q[:3]); L=leafpos(f)[0]; return z,np.array(q[3:6]),q[6],tuple(L if t<2.2 else (0,-.25,1.62)),4.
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
        sc=s.sc; sc.frame_set(f); t=(f-1)/FPS; CAM[f]=camera(f); M=mats(f); K.apply(s.r,[(1,M)]); 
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
        L=leafpos(f); on=True; s.lf.hide_render=s.lfl.hide_render=not on
        if on:
            q,Rh,e,u=L; base=Vector((0,0,1)).rotation_difference(Vector(NBN/np.linalg.norm(NBN)))@Quaternion((0,0,1),math.radians(68)); qe=Quaternion((0,1,0),math.radians(e[0]))@Quaternion((1,0,0),math.radians(e[1]))@Quaternion((0,0,1),math.radians(e[2])); s.lf.location=q; k_=1+2.2*(1-sm(1.6,2.7,(f-1)/FPS))*1.2; s.lf.scale=(k_,)*3; s.lf.rotation_quaternion=(Matrix(Rh.tolist()).to_quaternion() if Rh is not None else Quaternion())@qe@base; s.lfl.location=q+np.array([0,-.03,.022])
        for o,x,y,ph,sp,a,g in s.mt: z=3.0-((ph+t*sp+ (0 if g else (bump(t,SLIP+.5,.3,.8)*.0)))%3.2); o.location=(x+.10*math.sin(t*.9+a),y+.06*math.cos(t*.7+a),z)
        s.mt[59][0].hide_render=True          # this bit of earth falls right in front of his face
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
        if not os.path.exists(f'{out}/rgb/{f:04d}.png'): sc.render.filepath=f'{out}/rgb/{f:04d}.png'; bpy.ops.render.render(write_still=True)
        vl.material_override=dm; sc.world=bw; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.view_settings.exposure=0; sc.cycles.samples=6; sc.cycles.use_denoising=False; dof=S_.cam.data.dof.use_dof; S_.cam.data.dof.use_dof=False; sc.render.filepath=f'{out}/dep/{f:04d}.png'; bpy.ops.render.render(write_still=True)
        vl.material_override=None; sc.world=wo; sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure=vs_; sc.cycles.samples=sp_; sc.cycles.use_denoising=True; S_.cam.data.dof.use_dof=dof; print('done',f,round(time.time()-t0,1),flush=True)
