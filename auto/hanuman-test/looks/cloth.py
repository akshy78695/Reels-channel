"""Real cloth: the dhoti, its pleated front, the sash ends and the shawl are let fall on the posed body with a cloth solver before the picture is taken."""
import time
from han import *
import dress as DR
def _bake(o):
    """the object as it stands now, in world space, with only the bones applied"""
    for m in o.modifiers: m.show_viewport=m.type in('ARMATURE',)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); return me
def _new(name,me,like=None):
    o=link(bpy.data.objects.new(name,me)); return o
def _collider(o,t=.004):
    o.modifiers.new('col','COLLISION'); c=o.collision; c.thickness_outer=t; c.thickness_inner=.02; c.cloth_friction=12; return o
def _vg(o,name,w):
    g=o.vertex_groups.new(name=name)
    for i,x in enumerate(w):
        if x>0: g.add([i],float(x),'REPLACE')
def sim(o,pin,frames=34,shrink=0.,quality=7,mass=.22,bend=.6,stiff=14,wind=None):
    sc=bpy.context.scene; _vg(o,'pin',pin); m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=quality; s.mass=mass; s.tension_stiffness=s.compression_stiffness=stiff; s.shear_stiffness=stiff*.35; s.bending_stiffness=bend; s.air_damping=1.5; s.vertex_group_mass='pin'; s.pin_stiffness=1.; s.shrink_min=shrink; c=m.collision_settings; c.use_collision=True; c.collision_quality=4; c.distance_min=.005; c.use_self_collision=False; m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    if hasattr(s,'tension_damping'): s.tension_damping=s.compression_damping=8
    for f in range(1,frames+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.remove(m); old=o.data; o.data=me; sc.frame_set(1); return o
def finish(o,th=.0035,lv=1):
    x=o.modifiers.new('t','SOLIDIFY'); x.thickness=th; x.offset=0; x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=lv; [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
def subdiv(o,k=1):
    x=o.modifiers.new('sub','SUBSURF'); x.subdivision_type='SIMPLE' if k<0 else 'CATMULL_CLARK'; x.levels=abs(k); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def pts(o): a=np.zeros(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def dress_up(r,b,SK):
    t0=time.time(); bc=mesh('bodycol',SK.Y,FACES,[]); bc.hide_render=True; _collider(bc)
    D={n:bpy.data.objects[n] for n in ('dhoti','front','sash1','sash2') if n in bpy.data.objects}; out={}
    o=D['dhoti']; rz=CO0Z(o); q=_new('dhoti_s',_bake(o)); w0=rz; lo=LK['dlo']*DR.KK
    # hold the waist and the gathered lower edge
    fz=q.data.attributes.new('rz','FLOAT','POINT'); fz.data.foreach_set('value',rz.astype(np.float32)); subdiv(q,1); z=np.zeros(len(q.data.vertices),np.float32); q.data.attributes['rz'].data.foreach_get('value',z)
    pin=np.maximum(sm(DR.WZ-.030,DR.WZ-.012,z),sm(lo+.014,lo-.004,z)*(1. if LK['dlo']>.25 else .0)); sim(q,pin,frames=int(os.environ.get('CF','30')),shrink=-.10*LK['dfull'],bend=.25); finish(q); o.hide_render=True; _collider(q,.005); print('dhoti',len(z),round(time.time()-t0,1),flush=True)
    for n in [x for x in ('front','sash1') if x in D]:
        o=D[n]; nv=40; nu=len(o.data.vertices)//nv; q=_new(n+'_s',_bake(o)); v=np.repeat(np.arange(nv)/(nv-1),nu); sim(q,(v<.05)*1.,frames=26,bend=1.2 if n=='front' else .5,stiff=18); finish(q,.0028); o.hide_render=True; _collider(q,.003)
    print('panels',round(time.time()-t0,1),flush=True)
    if LK['shawl']: shawl(SK); print('shawl',round(time.time()-t0,1),flush=True)
    if LK['garland']: garland(r,SK)
def CO0Z(o): return pts(o)[:,2]
def shawl(SK):
    """a silk angavastra over his left shoulder: pleated band, one end down the front, the longer one behind"""
    Y=SK.Y; tr=BVHTree.FromPolygons([tuple(c) for c in Y],FACES); sh=None
    from walk import P as PP
    i=np.nonzero((HD<.2)&(CO[:,0]>.085)&(CO[:,0]<.150)&(NRM[:,2]>.6)&(CO[:,2]>1.2))[0]; top=Y[i].mean(0); W_=.105; nu,nl=41,120; Lf,Lb=.62,.86; vs,bd=[],[]
    for j in range(nl):
        s=-Lf+(Lf+Lb)*j/(nl-1); k=min(1,abs(s)/.10); a=.10; yo=(-1 if s<0 else 1)*(a*math.sin(min(1,abs(s)/(a*1.57))*1.57)); zd=max(0,abs(s)-a*.57)*1. ; zz=(a*(math.cos(min(1,abs(s)/(a*1.57))*1.57)-1))-max(0,abs(s)-a*1.57)
        for u_ in range(nu):
            u=u_/(nu-1); w=W_*(1+.9*min(1,abs(s)/.6)); pl=math.cos(u*6*2*math.pi)*.010*(.5+.9*min(1,abs(s)/.4)); vs.append(top+np.array([(u-.5)*w,yo*1.25+np.sign(yo or 1)*(.030+pl*(1 if abs(s)>.1 else 0)),.045+zz+(pl if abs(s)<=.12 else 0)])); bd.append(1. if u<.04 or u>.96 or j<4 or j>nl-5 else 0.)
    fs=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nl-1) for i in range(nu-1)]; o=mesh('shawl',vs,fs,[bpy.data.materials['sashm']]); fattr(o,'bord',bd); sim(o,np.zeros(len(vs)),frames=34,bend=.5,mass=.18,stiff=16); finish(o,.0025)
def garland(r,SK):
    """fresh marigold and jasmine garland laid on the chest"""
    pass
