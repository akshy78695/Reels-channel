"""Part 1: puts the acting in front of the camera. usage: scene1.py WIDTH SAMPLES OUTDIR frames...   (24 fps)"""
import sys,os,time; sys.path.insert(0,'/home/user/run1'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from toy import *; import bear as BR,nana as NN,light,shop; from sarge import Sarge; from chomp import Chomp; from small import Small; import props,act1,act; from scene import pusher
O='/home/user/out/'; FPS=24
def tag_images():
    BR.tag_img(O+'tag_back.png',[],None); BR.tag_img(O+'tag_front.png',['NOT','FOR','SALE'],None); __import__('nfix').front(O+'tag_front.png'); BR.tag_img(O+'tag_nana.png',['SHE','GREW','UP'],'$4'); BR.tag_img(O+'tag_sarge.png',['TOO','LOUD'],'$6'); BR.tag_img(O+'tag_chomp.png',['DOG','ATE','LEG'],'$2'); props.reflection(O+'refl.png')
class Group:
    """everything made while it is open; shown or hidden together"""
    def __init__(s): s.k0=set(bpy.data.objects)
    def close(s): s.o=[o for o in bpy.data.objects if o not in s.k0]; s.on=True; return s
    def show(s,v):
        if v!=s.on: [setattr(o,'hide_render',not v) for o in s.o]; s.on=v
class Show:
    def __init__(s,fd=1.):
        tag_images(); g=Group(); s.set=shop.build(); s.gset=g.close(); s.G={}
        def G(k,f): g=Group(); r=f(); s.G[k]=g.close(); return r
        def mb(): s.b=BR.Bear(fd); s.tb=BR.Tag('tb',O+'tag_back.png',O+'tag_front.png',.62,.92)
        def mn():
            s.n=NN.Nana(fd); s.tn=BR.Tag('tn',O+'tag_nana.png',O+'tag_back.png',.96,1.30); w=NT('tearm'); w.set(Base_Color=(.92,.96,1.),Roughness=.03,IOR=1.33,Transmission_Weight=.93,Specular_IOR_Level=1.,Coat_Weight=1.,Coat_Roughness=.01,Emission_Color=(.75,.88,1.),Emission_Strength=.035); s.tear=mesh('tear',*ballv((0,0,0),(1,1,1),20,14),[w.m]); s.pool=[mesh('pool',*ballv((0,0,0),(1,1,1),20,14),[w.m]) for _ in(0,1)]
        def ms(): s.s=Sarge(); s.ts=BR.Tag('ts',O+'tag_sarge.png',O+'tag_back.png',.80,1.12)
        def mc(): s.c=Chomp(fd); s.tc=BR.Tag('tc',O+'tag_chomp.png',O+'tag_back.png',.66,.92)
        def mm():
            s.m={k:Small(k,fd) for k in('rabbit','cat','pig','fox')}; w=shop.wood('shb',(.34,.16,.07),(.15,.06,.025),0,.45); w2=shop.wood('shb2',(.10,.055,.035),(.05,.026,.016),2,.6)
            for z in(6.0,9.05,12.1): shop.box((0,4.9,z-.14),(2.35,1.35,.12),w,.04)
            for x in(-2.2,2.2): shop.box((x,4.9,8.6),(.12,1.35,3.4),w,.03)
            shop.box((0,6.2,8.6),(2.35,.06,3.4),w2,.01); T=shop.Toys(5); T.ball if 0 else None; shop.ball((-1.75,5.5,6.30),.30,T.m['red']); shop.box((1.78,5.4,9.30),(.22,.22,.25),T.m['teal'],.03,.3); shop.box((1.78,5.4,9.75),(.18,.18,.19),T.m['yel'],.03,-.2); shop.ball((-1.85,5.6,9.28),.23,T.m['blue']); T.tag(0.02,3.62,5.55)
        G('b',mb); G('n',mn); G('s',ms); G('c',mc); G('m',mm)
        s.mir=G('mir',lambda:props.Mirror()); s.mir2=G('mir2',lambda:props.Mirror(O+'refl.png')); s.mir2.map.inputs['Scale'].default_value=(1.05,.63,1); s.box=G('box',lambda:props.FriBox(1.25,.90,1.20,True)); s.hand=G('hand',lambda:props.Hand()); s.door=G('door',lambda:props.Door())
        s.nby=BR.browtab(s.n.headf,.52,3.70,4.15); s.cam=light.cam((0,-10,3),(0,0,2),50); s.cam.data.dof.use_dof=True
        # extra lamps for the later moods, off until a shot asks for them
        light.area('moon',(-6.5,-6.0,8.0),(-1.,0,1.6),2.4,900,(.42,.58,1.),True); light.area('mb',(-1.05,-3.0,.35),(-1.05,-.6,2.0),.7,26,(1.,.80,.50)); light.area('up',(6.5,-3.5,15.),(0,3.5,6.5),1.2,1500,(1.,.80,.50),True); light.area('shk',(-3.6,-2.6,11.5),(0,4.5,8.0),1.8,480,(1.,.76,.50),True); light.area('door',(12.5,-3.8,5.6),(-.8,.2,1.6),1.1,5200,(1.,.70,.38),True); light.area('doorrim',(9.,7.5,5.5),(-.6,.6,2.4),1.6,1500,(1.,.62,.32)); light.area('fk',(10.2,2.0,5.5),(12.1,11.,-7.5),1.6,1500,(1.,.78,.52),True); light.area('dk',(10.,17.,3.),(12.4,11.4,-6.5),2.,700,(.45,.62,1.))
        g=mesh('shade_man',[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],[plain('blk',(0,0,0))],False); g.visible_camera=False; g.visible_glossy=False; g.hide_render=True; s.man=g
        s.base={o.name:o.data.energy for o in bpy.data.objects if o.type=='LIGHT'}; s.mat={}
        for k in('sbulb','shade','street','sign','wl','hall','bulb'):
            m=bpy.data.materials.get(k)
            if m: b=m.node_tree.nodes['Principled BSDF']; s.mat[k]=(b,b.inputs['Emission Strength'].default_value)
        s.bm=bpy.data.materials.get('bulb').node_tree.nodes['Principled BSDF']; s.w0=C.scene.world.node_tree.nodes['Background'].inputs[1].default_value
    def mood(s,M):
        for n,e in s.base.items(): k=n; v=M.get(k,0. if k in('moon','door','doorrim','mb','up','shk','fk','dk') else 1.); o=bpy.data.objects[n]; o.data.energy=e*v; o.hide_render=bool(v<=0)
        for k,(b,e) in s.mat.items():
            if k not in('hall','bulb'): b.inputs['Emission Strength'].default_value=e*M.get(k,1. if k in('street',) else M.get('sbulb',1.))
        C.scene.world.node_tree.nodes['Background'].inputs[1].default_value=s.w0*M.get('world',1.)
    def frame(s,f):
        t=(f-1)/FPS; A=act1.at(t); w=A['who']; b,n,g,c=s.b,s.n,s.s,s.c; act.NOWT=t; [s.G[k].show(k in w) for k in 'bnscm']; s.G['mir'].show('mirror' in A); s.G['mir2'].show('mirror2' in A); s.G['box'].show('box' in A); s.G['hand'].show('hand' in A); s.mood(A['mood']); L=act1.look; hug=None
        s.G['door'].show(A['shot']=='friday')
        if 'n' in w:
            N=dict(A['nana']); n.solve(N)
            for k,q in(('L',1),('R',-1)):
                inv=np.linalg.inv(n.M["chest"]); lt=(inv@np.append(A['nhand'][k],1))[:3]; a,e,_=ik(NN.SH(q),NN.EL(q),NN.WR(q),lt,(q*2.4,-.1,.8)); N['arm'+k]=a; N['fore'+k]=e
            n.solve(N); tl=A['trunk'](n); n.trunkpose(tl); hug=pusher(n.tline,n.trunkrad()*.97); n.update(A['nprm']); op=A['nprm'].get('open',0); n.tongue.matrix_world=Matrix((n.M['head']@T4(rot('x',-6-8*op),(0,-.76,2.70-.20*op))).tolist()); n.tongue.hide_render=bool(op<.12)
            for i,e in enumerate(n.E): e.update(*L(e,A['nlook'],None,None,A.get('njit',(0,0))),*A['nprm']['lids'][i])
            for (o_,q),(up,ang) in zip(n.brows,A['nprm']['brows']): o_.matrix_world=Matrix((n.M['head']@T4(rot('z',q*24)@rot('x',-np.interp(3.86+up,s.nby[0],s.nby[2]))@rot('y',q*ang),(q*.52,np.interp(3.86+up,*s.nby[:2])-.028,3.86+up))).tolist())
            s.tn.pose(A['tagn'](n),[n.world('chest',(.34,-.80,2.42)),n.world('chest',(-.34,-.80,2.42))],.05)
            wt=A.get('wet',0); H=n.M['head']
            for i,q in enumerate((1,-1)): s.pool[i].hide_render=bool(wt<=0); s.pool[i].matrix_world=Matrix((H@T4(rot('z',q*17)@np.diag([.17,.030,.020*max(.1,wt)]),NN.EC(q)+rot('z',q*17)@hs((0,-NN.ER*1.03*math.cos(math.radians(26)),-NN.ER*1.0*math.sin(math.radians(27)))))).tolist())
            k=A.get('tear',0); s.tear.hide_render=bool(k<=0)
            if k>0:
                q=-1; z=3.17-.18*k; x=-.60-.06*k; yy=np.linspace(-1.5,.0,500); d=n.headf(np.stack([0*yy+x,yy,0*yy+z],1)); y=yy[np.argmax(d<0)]; m=min(1,k*6); s.tear.matrix_world=Matrix((H@T4(np.diag([.060*m,.050*m,.088*m]),(x,y-.070,z))).tolist())
        if 'b' in w:
            P=dict(A['bear']); b.solve(P); BH=A['bhand'](b,n)
            for k,q in(('L',1),('R',-1)):
                inv=np.linalg.inv(b.M['chest']); lt=(inv@np.append(BH[k],1))[:3]; a,e,_=ik(BR.SH(q),BR.EL(q),BR.WR(q),lt,(q*A.get('pole',1.7),-.15,.35)); P['arm'+k]=a; P['fore'+k]=e
            b.solve(P); A['bprm']['gaze']=[L(e,A['blook'],b,P,A['bjit']) for e in b.E]; b.pose(P,A['bprm'],hug); s.tb.pose(A['tagb'](b),[b.world('chest',(.21,-.36,1.34)),b.world('chest',(-.21,-.36,1.34))],A.get('bend',.05))
            if 'mirror' in A: s.mir.pose(A['mirror'](b))
            if 'mirror2' in A: s.mir2.pose(A['mirror2'](b)); s.mir2.slide(*A['slide'])
        if 's' in w:
            g.solve(A['sarge']); A['sprm']['gaze']=[L(e,A['slook'],None,None,A.get('sjit',(0,0))) for e in g.E]; g.pose(A['sarge'],A['sprm']); s.ts.pose(A['tags'](g),[g.world('body',(.26,-.30,2.10)),g.world('body',(-.26,-.30,2.10))],.03); s.bm.inputs['Emission Strength'].default_value=2.5*A.get('bulb',1.)
        if 'c' in w:
            if 'chomp' not in A: s.G['c'].show(False)
            else:
                c.solve(A['chomp']); A['cprm']['gaze']=[L(e,A['clook'],None,None,A['cjit']) for e in c.E]; c.pose(A['chomp'],A['cprm']); z=(c.M['n1']@np.array([0,-1.05,1.30,1]))[:3]; Rt=c.M['root'][:3,:3]; M=np.eye(4); M[:3,:3]=Rt@rot('x',-4+2*math.sin(t*2)); M[:3,3]=z; s.tc.pose(M,[c.world('n1',(.24,-.90,1.52)),c.world('n1',(-.24,-.90,1.52))])
        if 'm' in w:
            for k,(P,prm,tg) in A['small'].items(): q=s.m[k]; q.solve(P); prm['gaze']=[L(e,tg,None,None,(0,0)) for e in q.E]; q.pose(P,prm)
        if 'box' in A: s.box.pose(A['box'])
        if 'hand' in A: p,rz,rx=A['hand']; s.hand.pose(T4(rot('z',rz)@rot('x',rx),p))
        u=A.get('shadow'); s.man.hide_render=u is None
        if u is not None: s.man.matrix_world=Matrix(T4(rot('z',70)@np.diag([.55,1,1.7]),(6.2-1.2*u,-4.2+4.4*u,3.6+.12*abs(math.sin(u*9)))).tolist())
        q=A['cam']; s.cam.location=q['loc']; s.cam.rotation_euler=((Vector(q['to'])-Vector(q['loc'])).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(math.radians(q.get('roll',0)),3,'Z')).to_euler(); s.cam.data.lens=q['lens']; s.cam.data.dof.focus_distance=float(np.linalg.norm(np.array(q['foc'])-np.array(q['loc']))); s.cam.data.dof.aperture_fstop=q.get('fs',.25); C.view_layer.update(); return A
hs=np.array
if __name__=='__main__':
    W,spp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; t0=time.time(); S=Show(float(os.environ.get('FD','1'))); light.setup(W,W*16//9,spp); print('built',round(time.time()-t0,1),flush=True); os.makedirs(out,exist_ok=True); fr=[int(x) for x in sys.argv[4:]] or list(range(1,act1.NF+1))
    if os.environ.get('PERSIST','1')=='0': C.scene.render.use_persistent_data=False
    if os.environ.get('DN'): import dn; dn.setup(float(os.environ['DN']))
    bd=os.environ.get('BORDER')
    if bd:
        r=C.scene.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=map(float,bd.split(','))
    for f in fr:
        p=f'{out}/{f:04d}.png'
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        t0=time.time(); A=S.frame(f); a=time.time()-t0; C.scene.cycles.seed=f; C.scene.render.filepath=p; bpy.ops.render.render(write_still=True); print('done',f,A['shot'],round(a,1),round(time.time()-t0,1),flush=True)
