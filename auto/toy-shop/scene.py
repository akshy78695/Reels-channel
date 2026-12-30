"""Barley, Nana and Sarge on the counter. usage: scene.py WIDTH SAMPLES OUTDIR frames...   (24 fps)"""
import sys,os,time; sys.path.insert(0,'/home/user/ts'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from toy import *; import bear as BR,nana as NN,light,shop; from sarge import Sarge; import act
FPS=24
def near(P,R,x):
    """closest point on a chain, its radius, and distance"""
    best=np.full(len(x),1e9); c=np.zeros_like(x); r=np.zeros(len(x))
    for i in range(len(P)-1):
        a,ab=P[i],P[i+1]-P[i]; t=np.clip((x-a)@ab/(ab@ab),0,1); q=a+t[:,None]*ab; d=np.linalg.norm(x-q,axis=1); rr=R[i]+(R[i+1]-R[i])*t; k=d-rr<best; best[k]=(d-rr)[k]; c[k]=q[k]; r[k]=rr[k]
    return best,c,r
def pusher(P,R,soft=.05):
    lo,hi=P.min(0)-.5,P.max(0)+.5
    def f(x,m=0.):
        k=((x>lo)&(x<hi)).all(1)
        if not k.any(): return x
        y=x.copy(); q=x[k]; d,c,r=near(P,R,q); e=soft+m; w=np.where(d<e,(e-d)**2/(4*e)*(d>-e)+np.where(d<=-e,-d,0),0); v=q-c; v/=np.linalg.norm(v,axis=1)[:,None]+1e-6; y[k]=q+v*w[:,None]; return y
    return f
class Show:
    def __init__(s,fd=1.,env=True):
        if env: shop.build()
        else: light.studio()
        s.b=BR.Bear(fd); s.n=NN.Nana(fd); s.s=Sarge(); s.nby=BR.browtab(s.n.headf,.52,3.70,4.15); O='/home/user/out/'; BR.tag_img(O+'tag_back.png',[],None); BR.tag_img(O+'tag_front.png',['NOT','FOR','SALE'],None); BR.tag_img(O+'tag_nana.png',['SHE','GREW','UP'],'$4'); BR.tag_img(O+'tag_sarge.png',['TOO','LOUD'],'$6')
        s.tb=BR.Tag('tb',O+'tag_back.png',O+'tag_front.png',.62,.92); s.tn=BR.Tag('tn',O+'tag_nana.png',O+'tag_back.png',.96,1.30); s.ts=BR.Tag('ts',O+'tag_sarge.png',O+'tag_back.png',.80,1.12)
        s.cam=light.cam((0,-10,3),(0,0,2),50); s.cam.data.dof.use_dof=True
    def frame(s,f):
        t=(f-1)/FPS; A=act.at(t,s); b,n,g=s.b,s.n,s.s; P=dict(A['bear'])
        # Nana first: her trunk is what touches Barley
        N=dict(A['nana']); n.solve(N); 
        for k,q in(('L',1),('R',-1)):
            tg=A['nhand'][k]; inv=np.linalg.inv(n.M["chest"]); lt=(inv@np.append(tg,1))[:3]; a,e,_=ik(NN.SH(q),NN.EL(q),NN.WR(q),lt,(q*2.4,-.1,.8)); N['arm'+k]=a; N['fore'+k]=e
        n.solve(N); tl=A['trunk'](n); n.trunkpose(tl); hug=pusher(n.tline,n.trunkrad()*.97); n.update(A['nprm']); 
        b.solve(P)
        BH=A['bhand'](b,n)
        for k,q in(('L',1),('R',-1)):
            tg=BH[k]; inv=np.linalg.inv(b.M['chest']); lt=(inv@np.append(tg,1))[:3]; a,e,_=ik(BR.SH(q),BR.EL(q),BR.WR(q),lt,(q*1.7,-.15,.35)); P['arm'+k]=a; P['fore'+k]=e
        b.solve(P); A['bprm']['gaze']=[act.look(e,A['blook'],b,P,A['bjit']) for e in b.E]; b.pose(P,A['bprm'],hug)
        op=A['nprm'].get('open',0); n.tongue.matrix_world=Matrix((n.M['head']@T4(rot('x',-6-8*op),(0,-.76,2.70-.20*op))).tolist()); n.tongue.hide_render=op<.12
        for i,e in enumerate(n.E): e.update(*act.look(e,A['nlook'],None,None,A['njit']),*A['nprm']['lids'][i])
        for (o_,q),(up,ang) in zip(n.brows,A['nprm']['brows']): o_.matrix_world=Matrix((n.M['head']@T4(rot('z',q*24)@rot('x',-np.interp(3.86+up,s.nby[0],s.nby[2]))@rot('y',q*ang),(q*.52,np.interp(3.86+up,*s.nby[:2])-.028,3.86+up))).tolist())
        g.solve(A['sarge']); A['sprm']['gaze']=[act.look(e,A['slook'],None,None,(0,0)) for e in g.E]; g.pose(A['sarge'],A['sprm'])
        s.tb.pose(A['tagb'](b),[b.world('chest',(.21,-.36,1.34)),b.world('chest',(-.21,-.36,1.34))],A.get('bend',.05)); s.tn.pose(A['tagn'](n),[n.world('chest',(.34,-.80,2.42)),n.world('chest',(-.34,-.80,2.42))],.05); s.ts.pose(A['tags'](g),[g.world('body',(.26,-.30,2.10)),g.world('body',(-.26,-.30,2.10))],.03)
        c=A['cam']; s.cam.location=c['loc']; s.cam.rotation_euler=((Vector(c['to'])-Vector(c['loc'])).to_track_quat('-Z','Y').to_matrix()@__import__('mathutils').Matrix.Rotation(math.radians(c.get('roll',0)),3,'Z')).to_euler(); s.cam.data.lens=c['lens']; s.cam.data.dof.focus_distance=float(np.linalg.norm(np.array(c['foc'])-np.array(c['loc']))); s.cam.data.dof.aperture_fstop=c.get('fs',.25); C.view_layer.update()
if __name__=='__main__':
    W,spp,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; t0=time.time(); S=Show(float(os.environ.get('FD','1')),os.environ.get('ENV','1')=='1'); light.setup(W,W*16//9,spp); print('built',round(time.time()-t0,1),flush=True); os.makedirs(out,exist_ok=True)
    fr=[int(x) for x in sys.argv[4:]] or list(range(1,act.NF+1))
    for f in fr:
        p=f'{out}/{f:04d}.png'
        if os.path.exists(p) and not os.environ.get('FORCE'): continue
        t0=time.time(); S.frame(f); a=time.time()-t0; C.scene.render.filepath=p; bpy.ops.render.render(write_still=True); print('done',f,round(a,1),round(time.time()-t0,1),flush=True)
