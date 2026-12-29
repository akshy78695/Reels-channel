"""Dress + body for one act; runs the cloth and writes every frame's shape to point caches. usage: sim.py walk|stand"""
import bpy, sys, os, math, time, struct
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,'/home/user/lk'); from girl import *; import dress as DR, act as A, walk as K
kind=sys.argv[1]; n=A.NW if kind=='walk' else A.NS; PRE=A.PRE; t0=time.time(); OUT=os.environ.get('CACHE','/home/user/cache'); os.makedirs(OUT,exist_ok=True)
r=build_rig(); which=sys.argv[2]; sk=DR.skirt(r) if which=='skirt' else None; dr=DR.drape(r) if which=='drape' else None; OB=[o for o in (sk,dr) if o]; col=DR.collider(r,which!='skirt')
fn=A.walk_pose if kind=='walk' else A.stand_pose
# lead-in: from the rest pose, into the first pose, then moving; scene frame = act frame + PRE
from mathutils import Matrix, Quaternion
def basis(M): return {b:(Matrix(m.tolist()).to_quaternion(),Vector(m[:3,3])) for b,m in K.basis_mats(M).items()}
last={}
def key(b,q,loc,f):
    pb=r.pose.bones[P+b]
    if b in last and last[b].dot(q)<0: q=-q
    last[b]=q.copy(); pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=f)
    if b=='Hips': pb.location=loc; pb.keyframe_insert('location',frame=f)
warm=lambda k: 1+(k-PRE) if k>=PRE-14 else None
f0=1-14; B0=basis(fn(f0) if kind=='walk' else fn(1)); hip0=B0['Hips'][1]
for k in range(1,PRE+n):
    af=k-PRE+1                     # act frame
    if kind=='walk' and af>=f0+8: B=basis(fn(af))
    elif kind=='walk' and af>=f0-8:       # ease into the walking speed
        u=(af-(f0-8))/16; B=basis(fn(f0+8*u*u*1.0+0*u)); 
    elif kind=='stand' and af>=1: B=basis(fn(af))
    else:
        u=sm(3,PRE-22 if kind=='walk' else PRE-12,k); B={b:(Quaternion().slerp(q,float(u)),hip0*1.0 if b!='Hips' else Vector((hip0.x*u,hip0.y,hip0.z*u)) if False else loc) for b,(q,loc) in B0.items()}
        B['Hips']=(B['Hips'][0],hip0.lerp(hip0,1))
    for b,(q,loc) in B.items(): key(b,q,loc,k)
# start everything where the walk starts
sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=PRE+n; sc.render.fps=24
if sk: DR.cloth(sk,mass=float(os.environ.get('MASS','.4')),bend=float(os.environ.get('BEND','100')),tension=30,air=float(os.environ.get('AIR','.4')),quality=6)
if dr: DR.cloth(dr,mass=.22,bend=1.2,tension=22,air=.7,quality=6)
for o in OB: c=o.modifiers['cloth'].point_cache; c.frame_start=1; c.frame_end=PRE+n
def pc2(path,frames): 
    a=np.asarray(frames,np.float32); open(path,'wb').write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,a.shape[1],0.,1.,a.shape[0])+a.tobytes())
C={o.name:[] for o in OB}; 
for k in range(1,PRE+n):
    sc.frame_set(k)
    if k>=PRE:
        dg=bpy.context.evaluated_depsgraph_get()
        for o in OB:
            e=o.evaluated_get(dg); me=e.to_mesh(); a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); C[o.name].append(a.reshape(-1,3)); e.to_mesh_clear()
    if k%10==0: print('frame',k,round(time.time()-t0),flush=True)
for k,v in C.items(): pc2(f'{OUT}/{kind}_{k}.pc2',v); a=np.array(v); print(k,a.shape,'max edge step',np.abs(np.diff(a,axis=0)).max().round(3))
