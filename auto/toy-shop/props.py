"""Doll's hand mirror, the FRIDAY box, a shopkeeper's hand with a gingham cuff, and the back door."""
from toy import *
from functools import reduce
from sarge import rbox
import shop
from PIL import Image,ImageDraw,ImageFont,ImageFilter
class Rig:
    """a few objects moved together"""
    def __init__(s): s.o=[]
    def add(s,o,M=None): s.o.append((o,np.eye(4) if M is None else M)); return o
    def pose(s,M): 
        for o,q in s.o: o.matrix_world=Matrix((M@q).tolist())
    def hide(s,h):
        for o,_ in s.o: o.hide_render=h
class Mirror(Rig):
    """glass faces -Y, handle down; origin at the glass centre. word: picture seen in the glass (None = a real mirror)"""
    def __init__(s,word=None):
        super().__init__(); gd=NT('mgold'); gd.set(Base_Color=(.80,.42,.30),Roughness=.28,Metallic=.85,Coat_Weight=.3,Normal=gd.bump(gd.noise(gd.co(),30,3),.12,.01)); pk=plain('mpink',(.78,.30,.36),.35,0,Coat_Weight=.4); a=np.linspace(0,2*np.pi,49); rx,rz=.40,.50; s.rx,s.rz=rx,rz
        s.add(mesh('mr',*tube([(rx*math.cos(t),0,rz*math.sin(t)) for t in a],.052,12),[gd.m])); s.add(mesh('mr2',*tube([(rx*.90*math.cos(t),-.02,rz*.90*math.sin(t)) for t in a],.016,8),[gd.m]))
        for k in range(16): t=k*2*math.pi/16; s.add(mesh('mb',*ballv(((rx+.055)*math.cos(t),0,(rz+.055)*math.sin(t)),(.042,)*3,12,8),[gd.m]))
        P=[(0,0,-.52-.70*t) for t in np.linspace(0,1,15)]; R=[.050+.030*math.sin(t*9)*(1-t*.4)+.025*(t>.9) for t in np.linspace(0,1,15)]; s.add(mesh('mh',*tube(P,R,14),[pk])); s.add(mesh('mhe',*ballv((0,0,-1.25),(.075,)*3,14,10),[gd.m]))
        # back plate
        v,f=ballv((0,.03,0),(rx,.05,rz),36,14); s.add(mesh('mbk',v,f,[pk])); nn=48; V=[(0,-.028,0)]+[(rx*.92*math.cos(t),-.028,rz*.92*math.sin(t)) for t in np.arange(nn)*2*math.pi/nn]; F=[(0,1+(i+1)%nn,1+i) for i in range(nn)]; F=[q[::-1] for q in F]
        gm=NT('mglass')
        if word is None: gm.set(Base_Color=(.93,.94,.95),Metallic=1.,Roughness=.03); s.map=None
        else:
            uv=gm.co('UV'); mp=gm.n('ShaderNodeMapping'); gm.l(uv,mp.inputs[0]); t=gm.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(word); t.extension='EXTEND'; gm.l(mp.outputs[0],t.inputs[0]); sm_=gm.noise(gm.co(),5,4,.6); gm.set(Base_Color=t.outputs[0],Emission_Color=t.outputs[0],Emission_Strength=.55,Roughness=gm.math('MULTIPLY_ADD',sm_,.12,.02),Coat_Weight=1.,Coat_Roughness=.02,Specular_IOR_Level=.3); s.map=mp
        o=mesh('mg',V,F,[gm.m],False); u=o.data.uv_layers.new(name='UVMap'); idx=np.zeros(len(o.data.loops),np.int32); o.data.loops.foreach_get('vertex_index',idx); U=np.array([(x/(2*rx)+.5,z/(2*rx)+.5) for x,_,z in V],np.float32); u.data.foreach_set('uv',U[idx].ravel()); s.glass=s.add(o)
    def slide(s,x,y,rz=0): s.map.inputs['Location'].default_value=(x,y,0); s.map.inputs['Rotation'].default_value=(0,0,math.radians(rz))
def reflection(path,W=1200,H=2000):
    """what the glass shows: the hidden side of his tag, left-right flipped, with a bit of honey fur round it"""
    rng=np.random.default_rng(3); a=np.zeros((H,W,3)); a[:]=(58,33,17); n=np.asarray(Image.fromarray((rng.random((H//10,W//10))*255).astype('uint8')).resize((W,H),Image.BICUBIC),float)/255; a*=(.55+.7*n)[...,None]; B=Image.fromarray(a.astype('uint8')).filter(ImageFilter.GaussianBlur(5))
    d0=ImageDraw.Draw(B)
    for _ in range(9000): x,y=rng.random(2)*(W,H); l=rng.uniform(18,46); g=rng.uniform(.5,1.35); d0.line([(x,y),(x+rng.normal()*9,y+l)],fill=tuple(int(min(255,c*g)) for c in(150,92,44)),width=2)
    B=B.filter(ImageFilter.GaussianBlur(2.2)); T=Image.open('/home/user/out/tag_front.png').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT).resize((1000,int(1000*860/560)),Image.LANCZOS); m=Image.new('L',T.size,0); q=ImageDraw.Draw(m); c=210; w,h=T.size; q.polygon([(c,0),(w-c,0),(w,c),(w,h),(0,h),(0,c)],fill=255); sh=Image.new('L',(W,H),0); sh.paste(m,(100,215)); B.paste((14,8,4),(0,0),sh.filter(ImageFilter.GaussianBlur(26))); B.paste(T,(100,190),m); q=ImageDraw.Draw(B); q.ellipse([W/2-34,240,W/2+34,308],fill=(40,20,10),outline=(196,150,86),width=12); B.save(path)
class FriBox(Rig):
    """open cardboard box, FRIDAY on the side facing -Y; origin under its middle"""
    def __init__(s,w=1.75,d=1.15,h=1.45,stuff=True):
        super().__init__(); s.w,s.d,s.h=w,d,h; x=NT('crd'); n=x.noise(x.co(),9,5); fl=x.math('SINE',x.math('MULTIPLY',x.n('ShaderNodeSeparateXYZ').outputs[0],1.)); x.set(Base_Color=x.mix(n,(.36,.205,.095),(.47,.285,.14)),Roughness=.9,Normal=x.bump(x.noise(x.co(),60,3),.2,.008)); m=x.m; dk=plain('crdi',(.20,.115,.055),.95)
        def bx(c,hh,mm=m,rx=0,rz=0): o=shop.box((0,0,0),hh,mm,.012); return s.add(o,T4(rot('z',rz)@rot('x',rx),c))
        for q in(-1,1): bx((0,q*d,h/2),(w,.025,h/2)); bx((q*w,0,h/2),(.025,d,h/2))
        bx((0,0,.03),(w,d,.03),dk); fr=T4(rot('x',-52),(0,-d-.30,h-.235)); s.add(shop.box((0,0,0),(w*.98,.022,.36),m,.01),T4(rot('x',-28),(0,d+.17,h+.30)))
        for q in(-1,1): s.add(shop.box((0,0,0),(.022,d*.95,.36),m,.01),T4(rot('y',-q*-34),(q*(w+.21),0,h+.27)))
        shop.text_img('/home/user/out/fri2.png',1000,560,(0,0,0),[('FRIDAY','PermanentMarker',245,500,250,(255,255,255))]); I=Image.open('/home/user/out/fri2.png').convert('RGB'); o=shop.pic('fri2','/home/user/out/fri2.png',[(-w*.93,-d-.030,h*.10),(w*.93,-d-.030,h*.10),(w*.93,-d-.030,h*.90),(-w*.93,-d-.030,h*.90)]); nt=o.active_material.node_tree; b=nt.nodes['Principled BSDF']; t=[k for k in nt.nodes if k.type=='TEX_IMAGE'][0]; bw=nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(t.outputs[0],bw.inputs[0]); nt.links.new(bw.outputs[0],b.inputs['Alpha']); nt.links.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value=(.02,.012,.012,1); s.add(o)
        # tape
        tp=plain('tape',(.55,.40,.20),.25,0,Coat_Weight=.6); bx((-w*.80,-d-.03,h*.95),(.16,.004,.07),tp)
        if stuff:
            k0=set(bpy.data.objects); T=shop.Toys(21); T.plush(-.85,.1,.25,'lil'); T.plush(.75,.2,.05,'gry'); T.bball(.05,.35,.75); new=[o for o in bpy.data.objects if o not in k0]; C.view_layer.update(); [s.add(o,np.array(o.matrix_world)) for o in new]
class Hand(Rig):
    """right hand seen from the back, fingers hooked over an edge at the origin (edge runs along X); sleeve goes up and back"""
    def __init__(s):
        super().__init__(); F=[]; L=[(-.33,.74,.098),(-.11,.83,.105),(.11,.79,.102),(.32,.62,.088)]
        for x,l,r in L: k=np.array([x*1.08,.34,.40]); a=np.array([x*1.04,-.02,.42]); b=np.array([x*1.0,-.26,.10]); c=np.array([x*.97,-.235,-.20*l/.8]); F+=[cone(k,a,r*1.12,r*1.05),cone(a,b,r*1.05,r*.96),cone(b,c,r*.96,r*.82)]
        palm=[cone((-.26,.40,.40),(-.16,1.05,.62),.17,.19),cone((.0,.42,.42),(.0,1.05,.64),.17,.19),cone((.26,.40,.38),(.16,1.05,.60),.16,.18)]; th=[cone((-.26,.86,.46),(-.50,.42,.22),.16,.125),cone((-.50,.42,.22),(-.42,.12,.02),.125,.10)]; wr=cone((0,1.0,.63),(0,1.75,1.05),.215,.235)
        def f(p):
            d=reduce(lambda a,b:smin(a,b,.12),[g(p) for g in palm]); d=smin(d,wr(p),.15); 
            for i in range(4): d=smin(d,reduce(lambda a,b:smin(a,b,.02),[g(p) for g in F[3*i:3*i+3]]),.055)
            return smin(d,smin(th[0](p),th[1](p),.03),.08)
        sk=NT('skin'); n=sk.noise(sk.co(),6,4); sk.set(Base_Color=sk.mix(n,(.58,.30,.19),(.68,.38,.26)),Roughness=.48,Subsurface_Weight=.25,Subsurface_Scale=.08,Normal=sk.bump(sk.noise(sk.co(),55,4),.18,.01)); sk.b.inputs['Subsurface Radius'].default_value=(1.,.35,.2); v,fc,n=polymesh(f,(-.85,-.5,-.45),(.65,2.0,1.4),.022); s.add(mesh('hand',v,fc,[sk.m]))
        nl=NT('nail'); nl.set(Base_Color=(.72,.40,.33),Roughness=.25,Coat_Weight=.4)
        for x,l,r in L: v,q=ballv((0,0,0),(r*.62,.022,.095),14,10); s.add(mesh('nl',v,q,[nl.m]),T4(rot('x',4),(x*.97,-.235-r*.80,-.135*l/.8)))
        # mustard knit sleeve, gingham cuff (the same cloth as somebody's ear)
        kn=NT('must'); q=kn.n('ShaderNodeSeparateXYZ'); kn.l(kn.co(),q.inputs[0]); w=kn.math('ABSOLUTE',kn.math('SINE',kn.math('MULTIPLY',q.outputs[0],34.))); z=kn.math('ABSOLUTE',kn.math('SINE',kn.math('ADD',kn.math('MULTIPLY',q.outputs[2],40.),kn.math('MULTIPLY',w,1.5)))); h=kn.math('MULTIPLY',w,z); kn.set(Base_Color=kn.mix(h,(.30,.13,.012),(.80,.42,.05)),Roughness=.95,Sheen_Weight=.5,Normal=kn.bump(h,.8,.03)); A=np.array([0,1.42,.86]); D=nrm(np.array([0,.87,.50])); P=[A+D*t for t in np.linspace(0,5,30)]; R=[.33+.02*math.sin(i*1.7)+.012*i for i in range(30)]; s.add(mesh('slv',*tube(P,R,28),[kn.m]))
        g=NT('cuffg'); r=g.n('ShaderNodeSeparateXYZ'); g.l(g.co(),r.inputs[0]); w1=lambda c,k:g.math('GREATER_THAN',g.math('FRACT',g.math('MULTIPLY',c,k)),.5); kk=g.math('MULTIPLY',g.math('ADD',w1(r.outputs[0],7.),w1(r.outputs[1],7.)),.5); g.set(Base_Color=g.ramp(kk,[(0,(.90,.84,.74)),(.5,(.72,.20,.17)),(1.,(.42,.022,.03))],'CONSTANT'),Roughness=.9,Sheen_Weight=.35); P=[A+D*t for t in np.linspace(-.12,.32,8)]; s.add(mesh('cuff',*tube(P,[.30,.355,.375,.38,.38,.378,.372,.34],28),[g.m]))
class Door:
    """the shop's back door in the right-hand wall, opens toward the shop"""
    def __init__(s,x=14.9,y0=5.5,y1=13.,z0=-9.,z1=9.5):
        wd=shop.wood('dwd',(.16,.075,.035),(.07,.03,.014),2,.5); fr=shop.wood('dfr',(.30,.15,.07),(.14,.06,.025),2,.5); ym=(y0+y1)/2; zm=(z0+z1)/2; s.y0,s.y1,s.x=y0,y1,x
        for y in(y0-.35,y1+.35): shop.box((x-.05,y,zm),(.30,.35,(z1-z0)/2+.3),fr,.05)
        shop.box((x-.05,ym,z1+.35),(.30,(y1-y0)/2+.7,.35),fr,.05); s.leaf=Rig(); W=(y1-y0)/2; H=(z1-z0)/2
        s.leaf.add(shop.box((0,0,0),(.14,W,H),wd,.03),T4(None,(0,-W,zm)))
        for a,b in((-.62,-.10),(.02,.62)):
            for q in(-1,1): s.leaf.add(shop.box((0,0,0),(.05,W*.34,H*(b-a)/2*.92),fr,.06),T4(None,(-.16,-W+q*W*.42,zm+H*(a+b)/2)))
        s.leaf.add(mesh('knb',*ballv((0,0,0),(.32,.32,.32),20,14),[plain('knbm',(.70,.45,.15),.25,1.)]),T4(None,(-.45,-2*W+.75,zm-.6)))
        gl=NT('hall'); gl.set(Base_Color=(0,0,0),Emission_Color=(1.,.66,.34),Emission_Strength=9.); s.hall=mesh('hall',[(x+.12,y0,z0),(x+.12,y1,z0),(x+.12,y1,z1),(x+.12,y0,z1)],[(0,1,2,3)],[gl.m],False); s.open(0)
    def open(s,deg): s.leaf.pose(T4(rot('z',deg),(s.x-.1,s.y1,0))); s.hall.hide_render=deg<=0
