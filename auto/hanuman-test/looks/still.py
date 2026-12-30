"""One finished still of one look. usage: LOOK=1..3 still.py close|full|test WIDTH SAMPLES OUT.png"""
import bpy,sys,os,math,time,numpy as np
sys.path.insert(0,'/home/user/hl'); bpy.ops.wm.read_factory_settings(use_empty=True)
from han import *; import dress as DR, coat as CT, pose as PO, walk as K, place as PL, mane as MN, cloth as CL
from han import body as body_
kind,W_,SP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; Q=float(os.environ.get('Q','1')); ENV=os.environ.get('ENV','1')=='1'; hs=LK['HS']; t0=time.time()
sc=bpy.context.scene; r=build_rig(); b=body_(r); E=eyes(r); lashes(r,plain('lashm',(.012,.006,.004),.4)); teeth(r); DR.all(r); DR.hide(b); SK=Skin(b); riders=[Rider(o,SK) for o in bpy.data.objects if o.name.startswith(('mala','janeu'))]
ch,fm=CT.coat(r,int(60000*Q),int(160000*Q)); tl=CT.Tail(fm,int(42000*max(Q,.2)))
HEAD=dict(close=(9,2,5),full=(-3,-5,-3),test=(9,2,5))[kind]
M=PO.body(30,HEAD); K.apply(r,[(1,M)]); r.animation_data_clear()
for bn,m in K.basis_mats(M).items():
    pb=r.pose.bones[P+bn]; mm=Matrix(m.tolist()); pb.rotation_quaternion=mm.to_quaternion()
    if bn=='Hips': pb.location=mm.to_translation()
V=dict(smile=.46,wide=.20,browInL=.38,browInR=.36,browUpL=.18,browUpR=.14,wideL=.42,wideR=.42,part=.10,**({} )); V.update({k_:v for k_,v in LK.get('expr',{}).items()}); face(allkeys(),**V); bpy.context.view_layer.update(); SK.update(r,V); [c.update(r,V,SK) for c in ch]; [q.update() for q in riders]
Hw=M['Head']@np.linalg.inv(K.RM['Head']); hp=M['Hips']@np.linalg.inv(K.RM['Hips'])
MN.build(SK,M['Head'],np.linalg.inv(K.RM['Head']),MN.hair_shader(),n=int(95000*Q),length=LK['hairlen'],wave=LK['hairwave'],vol=LK['hairvol'],front=LK['hairfront'])
tb=(hp@np.array([0,.105,DR.WZ-.01,1]))[:3]; C=[(0,0,0),(-.03,.10,-.07),(-.20,.24,-.06),(-.42,.26,.06),(-.57,.25,.28),(-.58,.24,.52),(-.60,.23,.73),(-.72,.22,.86),(-.86,.22,.82),(-.90,.22,.70)]; tl.update([tb+np.array(c)*np.array([1.,1.,1.05]) for c in C])
CL.dress_up(r,b,SK)
pc,pn,_=PO.palm(M); root=link(bpy.data.objects.new('mroot',None)); root.location=pc+np.array([-.005,0,.020]); root.rotation_euler=(0,0,.35); root.scale=(LK.get('mscale',.56),)*3
g=DR.gada(); n='Left'; p=lambda q:M[q][:3,3]; R=M[n+'Hand'][:3,:3]@K.RM[n+'Hand'][:3,:3].T; nz=lambda v:v/np.linalg.norm(v); pm=nz(R@K.palm0(n)); kn=nz(p(n+'HandIndex1')-p(n+'HandPinky1')); g.rotation_mode='QUATERNION'; g.location=(p(n+'HandIndex1')+p(n+'HandPinky1')+p(n+'HandMiddle1')*2)/4*.80+p(n+'Hand')*.20+pm*.030; g.rotation_quaternion=Vector(kn).to_track_quat('Z','Y'); g.scale=(1.12,)*3
ey=np.array([(Hw@np.append(EYES[s][0],1))[:3] for s in 'lr']).mean(0)
def look(tg,ease=.55):
    for s,o in E.items(): l=Hw[:3,:3].T@(np.asarray(tg)-(Hw@np.append(EYES[s][0],1))[:3]); ya=math.degrees(math.atan2(l[0],-l[1])); pi=math.degrees(math.atan2(l[2],math.hypot(l[0],l[1]))); o.rotation_quaternion=Quaternion((0,0,1),math.radians(np.clip(ya,-24,24)))@Quaternion((1,0,0),math.radians(-np.clip(pi,-15,20)))
def area(name,loc,to,size,e,col,gl=True): l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new(name,l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=gl; return o
cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))); sc.camera=cam; cd=cam.data; cd.sensor_width=36; cd.sensor_fit='HORIZONTAL'; cd.dof.use_dof=True; fo=link(bpy.data.objects.new('foc',None)); cd.dof.focus_object=fo
CAM=os.environ.get('CAM')
if CAM: cl,to,cd.lens,cd.dof.aperture_fstop=eval(CAM); cl,to=np.array(cl,float),np.array(to,float)
elif kind=='full': cl,to,cd.lens,cd.dof.aperture_fstop=np.array([.50,-5.6,.55]),np.array([-.17,0,2.02]),78.,2.8
else: cl,to,cd.lens,cd.dof.aperture_fstop=ey+np.array([.36,-2.05,.02]),ey+np.array([-.012,.05,-.012]),136.,3.2
cam.location=cl; cam.rotation_euler=(Vector(to)-Vector(cl)).to_track_quat('-Z','Y').to_euler(); fo.location=ey+np.array([0,-.05,0]); look(cl+np.array([.20,-2.5,.12]) if kind!='full' else np.array([.6,-4.,1.5]))
if ENV: PL.world(sc); PL.mountain(root); fires=PL.camp(); PL.moon((6.6,62,38.) if kind=='full' else (-6.,60,26.),4.8); [f[0].update(1.3+i*3.1) for i,f in enumerate(fires)]
else: w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.11,1)
h=ey; full=kind=='full'
# film light: one warm shaped key from the fires' side, a cool moon rim, a warm rim low behind, soft bounce, a small eye light
if not full:
    area('key',h+np.array([-1.25,-1.30,.62]),h+np.array([0,0,-.05]),.50,40,(1.,.72,.46)); area('fill',h+np.array([1.7,-1.9,.1]),h,1.8,6.5,(.50,.64,1.)); area('rim',h+np.array([1.15,1.5,1.0]),h+np.array([0,0,-.1]),.7,90,(.52,.68,1.)); area('rim2',h+np.array([-1.4,1.3,.25]),h+np.array([0,0,-.3]),.6,48,(1.,.48,.18)); area('eye',cl+np.array([-.25,.15,.42]),h,.26,4.2,(1.,.9,.78))
else:
    m_=np.array([0,0,1.15]); area('key',m_+np.array([-2.5,-1.5,1.9]),m_+np.array([0,0,.10]),.45,170,(1.,.70,.42)); area('fill',m_+np.array([3.0,-3.4,.2]),m_,2.4,15,(.48,.62,1.)); area('rim',m_+np.array([2.0,2.2,1.5]),m_+np.array([0,0,.1]),1.,260,(.52,.68,1.)); area('rim2',m_+np.array([-2.2,2.0,-.2]),m_,.9,150,(1.,.48,.18)); area('eye',h+np.array([.2,-1.9,.1]),h,.5,3.5,(1.,.88,.74))
for nm,e,a,c_,d_ in(('moonl',1.4,.03,(.62,.74,1.),(3.4,4.0,5.2)),('moonf',.45,.2,(.55,.66,1.),(-3.,-5.,4.))): l=bpy.data.lights.new(nm,'SUN'); l.energy=e; l.angle=a; l.color=c_; o=link(bpy.data.objects.new(nm,l)); o.rotation_euler=(-Vector(d_)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.max_bounces=8; cy.diffuse_bounces=3; cy.glossy_bounces=4; cy.transmission_bounces=6; cy.transparent_max_bounces=14; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=4
sc.render.resolution_x=W_; sc.render.resolution_y=W_*(16 if kind=='full' else 14)//(9 if kind=='full' else 11); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45; sc.render.filepath=OUT; print('built',round(time.time()-t0,1),flush=True); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0,1),flush=True)
