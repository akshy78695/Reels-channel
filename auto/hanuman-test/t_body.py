import sys,time; sys.path.insert(0,'/home/user/hn'); import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from han import *; import dress as DR, coat as CT, pose as PO, walk as K
r=build_rig(); b=body(r); E=eyes(r); dk=plain('lashm',(.02,.010,.006),.4); lashes(r,dk); teeth(r); DR.all(r); DR.hide(b)
F=float(os.environ.get('FUR','.3')); ch,m=CT.coat(r,int(90000*F),int(150000*F)); tl=CT.Tail(m,int(36000*max(F,.05)))
if os.environ.get('POSE','1')=='1':
    M=PO.body(20,(0,0,0)); K.apply(r,[(1,M)]); print('over',M['_over'],'palm',PO.palm(M)[:2])
sc=bpy.context.scene; sc.frame_set(1); bpy.context.view_layer.update(); V=dict(smile=.5); face(allkeys(),**V); [c.update(r,V) for c in ch]
hp=np.array(r.pose.bones[P+'Hips'].matrix@r.pose.bones[P+'Hips'].bone.matrix_local.inverted()); tb=(hp@np.array([0,.10,.74,1]))[:3]
tl.update([tb,tb+[.03,.10,-.05],tb+[.14,.24,.02],tb+[.30,.28,.24],tb+[.38,.24,.52],tb+[.32,.20,.78],tb+[.40,.18,.98],tb+[.53,.16,.95],tb+[.55,.15,.84],tb+[.47,.15,.79]])
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; W_,H_=[int(q) for q in os.environ.get('RES','440x700').split('x')]; sc.render.resolution_x=W_; sc.render.resolution_y=H_; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.33,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
def area(loc,to,size,e,col): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((1.6,-2.4,2.4),(0,0,1),1.2,120,(1,.88,.74)); area((-1.6,1.8,2.2),(0,0,1),1,110,(.7,.78,1))
cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('c'))); sc.camera=cam
Q=dict(a=((0,-5.6,1.1),(0,0,1.0),70),b=((3.6,-4.2,1.1),(0,0,1.0),70),c=((0,-2.0,1.35),(0,0,1.33),60),h=((-.75,-1.3,1.45),(-.30,-.13,1.68),70),d=((-2.6,4.5,1.2),(0,0,1.0),70),g=((1.2,-1.5,1.3),(.25,-.1,1.15),60))
nm=sys.argv[1:] or ['a','b','c','h']; I=[]
from PIL import Image
for n in nm:
    l,t,f=Q[n]; cam.data.lens=f; cam.location=l; cam.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/user/out/b_{n}.png'; t0=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-t0,1),flush=True); I.append(Image.open(sc.render.filepath))
s=Image.new('RGB',(W_*len(I),H_)); [s.paste(q,(W_*i,0)) for i,q in enumerate(I)]; s.save('/home/user/out/body.png')
