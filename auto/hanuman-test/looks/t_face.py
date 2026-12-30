import sys,time; sys.path.insert(0,'/home/user/hl'); import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from han import *; import fur as FR, coat as CT
FURN=int(os.environ.get('FURN','60000'))
r=build_rig(); b=body(r); SK=Skin(b); print('nostril points',NOSTR); E=eyes(r); dk=plain('lashm',(.02,.010,.006),.4); lashes(r,dk); teeth(r)
if FURN: ch,fm=CT.coat(r,FURN,0); bpy.context.view_layer.update()
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=520; sc.render.resolution_y=600; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.33,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
def area(loc,to,size,e,col): l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
C=np.array([0,EYES['l'][0][1]+.05,EZ-.01])
area(C+[.8,-1.2,.6],C,.7,26,(1,.88,.74)); area(C+[-1,.8,.6],C,.5,24,(.7,.78,1))
cam=link(bpy.data.objects.new('cam',bpy.data.cameras.new('c'))); sc.camera=cam; cam.data.lens=70
def shot(name,off,**kw):
    face(allkeys(),**{k:0 for k in KEYS}); face(allkeys(),**kw); cam.location=C+off; cam.rotation_euler=(Vector(C)-Vector(C+off)).to_track_quat('-Z','Y').to_euler(); SK.update(r,kw); [q.update(r,kw,SK) for q in ch] if FURN else None; sc.render.filepath=f'/home/user/out/{name}_'+os.environ.get('LOOK','1')+'.png'; t=time.time(); bpy.ops.render.render(write_still=True); print(name,round(time.time()-t,1),flush=True)
L=[('f1',[0,-1.15,.0],dict(smile=.3)),('f2',[.75,-.88,.05],dict(smile=.6)),('f3',[-.15,-1.13,-.1],dict(open=.5,smile=.5,browUpL=.7,browUpR=.7)),('f4',[0,-1.15,0],dict(blinkL=1,blinkR=1))]
sel=sys.argv[1:] or ['f1','f2','f3','f4']
for n,o,k in L:
    if n in sel: shot(n,np.array(o),**k)
from PIL import Image; I=[Image.open(f'/home/user/out/{i}_'+os.environ.get('LOOK','1')+'.png') for i in sel]; s=Image.new('RGB',(520*len(I),600)); [s.paste(q,(520*i,0)) for i,q in enumerate(I)]; s.save('/home/user/out/face%s.png'%os.environ.get('LOOK','1')+'')
