"""The second-hand toy shop at night: counter, crowded shelves, window on the street, lamp, string lights, the FRIDAY box."""
from toy import *; from sarge import rbox; import light
from PIL import Image,ImageDraw,ImageFont
def wood(name,a,b,ax=0,rough=.45,sc=1.,coat=.2):
    x=NT(name); mp=x.n('ShaderNodeMapping'); x.l(x.co(),mp.inputs[0]); s=[5.5*sc]*3; s[ax]=.55*sc; mp.inputs['Scale'].default_value=s; n=x.noise(mp.outputs[0],1.6,8,.62,1.2); g=x.math('MULTIPLY_ADD',x.math('SINE',x.math('MULTIPLY',n,34.)),.5,.5); f=x.noise(mp.outputs[0],14,4); x.set(Base_Color=x.mix(x.math('MULTIPLY_ADD',f,.4,x.math('MULTIPLY',g,.45)),a,b),Roughness=x.math('ADD',rough,x.math('MULTIPLY',f,.18)),Coat_Weight=coat,Coat_Roughness=.2,Normal=x.bump(x.math('ADD',f,g),.18,.012)); return x.m
def text_img(p,W,H,bg,items):
    I=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(I)
    for t,f,s,x,y,c in items: F=ImageFont.truetype(f'/home/user/font/{f}.ttf',s); b=d.textbbox((0,0),t,font=F); d.text((x-(b[2]-b[0])/2-b[0],y-(b[3]-b[1])/2-b[1]),t,font=F,fill=c)
    I.save(p); return p
def pic(name,p,V,rough=.8,emit=0,flip=False):
    x=NT(name); t=x.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); x.set(Base_Color=t.outputs[0],Roughness=rough); 
    if emit: x.set(Emission_Color=t.outputs[0],Emission_Strength=emit)
    o=mesh(name,V,[(0,1,2,3)],[x.m],False); uv=o.data.uv_layers.new(); q=[(0,0),(1,0),(1,1),(0,1)]; q=[(1-a,b) for a,b in q] if flip else q; uv.data.foreach_set('uv',np.array(q,np.float32).ravel()); return o
BX={}
def box(c,h,m,r=.03,rz=0):
    x,y,z=h; k=(round(x,2),round(y,2),round(z,2),r)
    bpy.ops.mesh.primitive_cube_add(size=2); o=C.object; o.scale=h; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=min(r,min(h)*.45); b.segments=2; o.location=c; o.rotation_euler=(0,0,rz); o.data.materials.append(m); return o
def ball(c,r,m,n=24): v,f=ballv((0,0,0),r if isinstance(r,(tuple,list)) else (r,)*3,n,16); o=mesh('bl',v,f,[m]); o.location=c; return o
def cyl(a,b,r,m,k=24): return mesh('cy',*tube([a,b],r,k),[m])
class Toys:
    """simple old toys for the shelves; each hangs its own little paper tag"""
    def __init__(s,seed=1):
        s.r=np.random.default_rng(seed); P=lambda n,c,r=.45,**k:plain('ty'+n,c,r,**k); s.m=dict(red=P('r',(.55,.03,.03)),blue=P('b',(.04,.14,.42)),yel=P('y',(.80,.46,.04)),grn=P('g',(.05,.30,.10)),wht=P('w',(.80,.76,.66)),pnk=P('p',(.78,.28,.34)),teal=P('t',(.04,.36,.36)),org=P('o',(.75,.22,.03)),brn=P('n',(.28,.13,.06),.9,Sheen_Weight=.6),gry=P('e',(.42,.40,.42),.9,Sheen_Weight=.6),lil=P('l',(.45,.30,.60)),tan=P('a',(.66,.44,.24),.9,Sheen_Weight=.6),dk=P('d',(.03,.025,.03),.3),stl=P('s',(.6,.58,.55),.3)); s.kraft=P('k',(.72,.50,.28),.9); s.k=[a for a in s.m if a not in('dk','stl','brn','gry','tan')]
    def c(s): return s.m[s.k[s.r.integers(len(s.k))]]
    def tag(s,x,y,z): o=box((x,y,z),(.13,.008,.20),s.kraft,.01); o.rotation_euler=(.05,s.r.uniform(-.25,.25),s.r.uniform(-.3,.3)); cyl((x,y,z+.20),(x+s.r.uniform(-.04,.04),y+.03,z+.42),.010,s.m['wht'],6)
    def blocks(s,x,y,z):
        for i,(a,b) in enumerate(((-.36,0),(.06,0),(-.12,1))): box((x+a,y,z+.20+.40*b),(.195,.195,.195),s.c(),.03,s.r.uniform(-.3,.3))
        s.tag(x-.1,y-.3,z+.3); return .85
    def bball(s,x,y,z):
        r=s.r.uniform(.42,.6); m=NT('beach'); q=m.n('ShaderNodeSeparateXYZ'); m.l(m.co(),q.inputs[0]); a=m.math('FRACT',m.math('MULTIPLY',m.math('ARCTAN2',q.outputs[0],q.outputs[1]),6/6.2832)); cs=[(.8,.76,.66),(.6,.04,.04),(.8,.5,.05),(.05,.2,.5)]; i,j=s.r.choice(4,2,False); m.set(Base_Color=m.ramp(a,[(0,cs[i]),(.5,cs[j])],'CONSTANT'),Roughness=.35); o=ball((x,y,z+r),r,m.m,32); o.rotation_euler=(.6,.4,s.r.random()*3); return r
    def rings(s,x,y,z):
        cs=['red','org','yel','grn','blue']; h=z+.05; cyl((x,y,z),(x,y,z+1.35),.05,s.m['wht'])
        for i,c in enumerate(cs): R=.46-.065*i; a=np.linspace(0,2*np.pi,26); mesh('rg',*tube([(x+R*math.cos(t)*.72,y+R*math.sin(t)*.72,h+.10+.21*i) for t in a],.115-.006*i,10),[s.m[c]])
        ball((x,y,z+1.36),.13,s.m['red']); s.tag(x+.3,y-.45,z+.35); return .5
    def plush(s,x,y,z,k=None):
        m=s.m[['brn','gry','tan','pnk','lil'][s.r.integers(5)] if k is None else k]; e=s.r.integers(3); ball((x,y,z+.45),(.40,.34,.46),m); ball((x,y-.05,z+1.12),(.36,.32,.33),m); 
        for q in(1,-1):
            ball((x+q*.34,y-.30,z+.18),(.16,.34,.16),m); ball((x+q*.42,y-.12,z+.62),(.13,.15,.30),m); (ball((x+q*.27,y,z+1.42),.13,m) if e==0 else ball((x+q*.15,y+.02,z+1.68),(.085,.06,.38),m) if e==1 else ball((x+q*.40,y+.02,z+1.05),(.10,.07,.30),m)); ball((x+q*.13,y-.345,z+1.18),.045,s.m['dk'],10)
        ball((x,y-.33,z+1.04),(.14,.09,.10),s.m['wht'],14); ball((x,y-.42,z+1.08),.04,s.m['dk'],10); s.tag(x+.05,y-.42,z+.55); return .5
    def train(s,x,y,z):
        a,b=s.c(),s.c(); box((x,y,z+.32),(.62,.22,.10),s.m['dk']); cyl((x-.55,y,z+.60),(x+.12,y,z+.60),.21,a); box((x+.36,y,z+.72),(.24,.24,.32),b); box((x+.36,y,z+1.07),(.30,.29,.04),a); cyl((x-.38,y,z+.75),(x-.38,y,z+1.08),.07,s.m['yel'])
        for q in(-.42,-.02,.40): o=cyl((x+q,y-.27,z+.19),(x+q,y-.20,z+.19),.19,s.m['red'])
        s.tag(x+.3,y-.3,z+.6); return .72
    def books(s,x,y,z):
        w=-.5
        while w<.45: t=s.r.uniform(.05,.10); h=s.r.uniform(.45,.68); box((x+w+t,y,z+h),(t*.95,.34,h),s.c(),.015); w+=2*t
        return .55
    def drum(s,x,y,z): cyl((x,y,z),(x,y,z+.62),.45,s.m['red'],32); cyl((x,y,z+.62),(x,y,z+.67),.47,s.m['wht'],32); cyl((x,y,z),(x,y,z+.06),.47,s.m['yel'],32); s.tag(x,y-.5,z+.25); return .5
    def duck(s,x,y,z): m=s.m['yel']; ball((x,y,z+.36),(.48,.36,.36),m); ball((x-.26,y,z+.90),.28,m); ball((x-.55,y-.03,z+.86),(.16,.13,.06),s.m['org']); ball((x-.36,y-.24,z+.98),.045,s.m['dk'],10); s.tag(x+.1,y-.42,z+.3); return .55
    def house(s,x,y,z):
        a,b=s.c(),s.c(); box((x,y,z+.55),(.55,.40,.55),a,.02); V=[(-.66,-.5,1.05),(.66,-.5,1.05),(.66,.5,1.05),(-.66,.5,1.05),(-.66,0,1.75),(.66,0,1.75)]; o=mesh('rf',V,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)],[b],False); o.location=(x,y,z); em=plain('wl',(1,.6,.25),.5,Emission_Color=(1,.55,.2,1),Emission_Strength=2.2)
        for q in(-.28,.28):
            for h in(.35,.82): box((x+q,y-.40,z+h),(.12,.02,.13),em,.01)
        return .7
    def jack(s,x,y,z): box((x,y,z+.36),(.36,.36,.36),s.c(),.04); a=np.linspace(0,14*np.pi/2,60); mesh('sp',*tube([(x+.13*math.cos(t),y+.13*math.sin(t),z+.72+t*.022) for t in a],.022,6),[s.m['stl']]); ball((x,y,z+1.42),.24,s.m['wht']); ball((x,y-.24,z+1.42),.06,s.m['red']); v,f=tube([(x,y,z+1.58),(x+.05,y,z+2.0)],[.22,.01],16); mesh('ht',v,f,[s.c()]); s.tag(x,y-.4,z+.35); return .45
    def fill(s,x0,x1,y,z,maxh=2.0):
        x=x0+.15; ks=[s.blocks,s.bball,s.rings,s.plush,s.plush,s.plush,s.train,s.books,s.drum,s.duck,s.house,s.jack]; last=None
        while x<x1-.5:
            k=ks[s.r.integers(len(ks))]
            if k is last and k!=s.plush: continue
            last=k; w={'blocks':.62,'bball':.6,'rings':.5,'plush':.55,'train':.75,'books':.58,'drum':.52,'duck':.6,'house':.72,'jack':.48}[k.__name__]
            if x+2*w>x1: break
            k(x+w,y+s.r.uniform(-.15,.1),z); x+=2*w+s.r.uniform(.02,.15)
def build(front=-.72):
    top=wood('ctop',(.34,.145,.055),(.13,.045,.016),0,.32,1.,.45); sh=wood('shw',(.30,.14,.06),(.12,.048,.02),0,.5); up=wood('upw',(.27,.12,.05),(.11,.043,.018),2,.5)
    # counter they sit on
    box((0,3.4,-.16),(9.,3.4-front,.16),top,.07); box((0,front+.55,-3.2),(8.8,.25,2.9),up,.05)
    for i in range(-3,4): box((i*2.6,front+.27,-3.3),(1.08,.07,2.3),sh,.05)
    # floor, walls
    fl=wood('flr',(.17,.075,.035),(.075,.03,.014),1,.4,.6); mesh('floor',[(-26,-20,-9),(26,-20,-9),(26,26,-9),(-26,26,-9)],[(0,1,2,3)],[fl],False)
    wp=NT('wallp'); q=wp.n('ShaderNodeSeparateXYZ'); wp.l(wp.co(),q.inputs[0]); a=wp.math('SINE',wp.math('MULTIPLY',q.outputs[0],4.4)); b=wp.math('SINE',wp.math('ADD',wp.math('MULTIPLY',q.outputs[2],3.1),wp.math('MULTIPLY',a,1.0))); wp.set(Base_Color=wp.mix(wp.ramp(wp.math('MULTIPLY',a,b),[(.45,(0,0,0)),(.55,(1,1,1))]),(.022,.060,.085),(.035,.095,.12)),Roughness=.8); mesh('wall',[(-26,21,-9),(26,21,-9),(26,21,22),(-26,21,22)],[(0,1,2,3)],[wp.m],False); mesh('wallL',[(-15,21,-9),(-15,-20,-9),(-15,-20,22),(-15,21,22)],[(0,3,2,1)],[wp.m],False); mesh('wallR',[(15,21,-9),(15,-20,-9),(15,-20,22),(15,21,22)],[(0,1,2,3)],[wp.m],False)
    T=Toys(7)
    # tall shelf, right side of the back wall
    def shelf(x0,x1,y,zs,d=1.0):
        for x in(x0,x1): box((x,y,(zs[0]+zs[-1])/2+.6),(.13,d,(zs[-1]-zs[0])/2+1.0),up,.03)
        box(((x0+x1)/2,y+d-.05,(zs[0]+zs[-1])/2+.6),((x1-x0)/2,.06,(zs[-1]-zs[0])/2+1.0),up,.02)
        for z in zs: box(((x0+x1)/2,y,z-.09),((x1-x0)/2,d,.09),sh,.03)
        for z in zs[:-1]: T.fill(x0+.15,x1-.15,y-.15,z)
    shelf(1.6,10.5,12.5,[-3.6,-.9,1.8,4.5,7.2,9.9]); shelf(-13.5,-6.2,13.5,[-3.6,-.9,1.8,4.5,7.2,9.9])
    # window with the night street and the shop's name, seen from inside
    W,H=900,1300; I=Image.new('RGB',(W,H),(14,22,48)); d=ImageDraw.Draw(I); rng=np.random.default_rng(4)
    for i in range(H): d.line([(0,i),(W,i)],fill=(int(16+26*i/H),int(26+30*i/H),int(66+44*i/H)))
    for i in range(6): x=i*160-20; h=rng.integers(420,820); d.rectangle([x,H-250-h,x+150,H-250],fill=(18+i*3,20+i*2,38)); [d.rectangle([x+20+a*42,H-250-h+30+b*70,x+44+a*42,H-250-h+66+b*70],fill=(255,190,96) if rng.random()<.45 else (34,38,64)) for a in range(3) for b in range(int(h/70)-1)]
    d.rectangle([0,H-250,W,H],fill=(26,26,40)); [d.ellipse([x-70,430,x+70,570],fill=(255,206,130)) for x in(660,)]; d.rectangle([650,560,670,H-240],fill=(16,16,24)); I.save('/home/user/out/street.png'); pic('street','/home/user/out/street.png',[(-5.75,20.9,-1.3),(1.05,20.9,-1.3),(1.05,20.9,10.1),(-5.75,20.9,10.1)],emit=1.5)
    fr=plain('frame',(.62,.50,.34),.5)
    for x in(-5.6,-2.35,.9): box((x,20.6,4.4),(.16,.3,5.6),fr)
    for z in(-1.2,4.4,10.0): box((-2.35,20.6,z),(3.4,.3,.16),fr)
    text_img('/home/user/out/sign.png',1000,300,(0,0,0),[('OLD TOYS','PermanentMarker',210,500,150,(255,196,90))]); o=pic('sign','/home/user/out/sign.png',[(-5.3,20.2,7.6),(.6,20.2,7.6),(.6,20.2,9.4),(-5.3,20.2,9.4)],emit=2.2,flip=True); n=o.active_material.node_tree; b=n.nodes['Principled BSDF']; t=[k for k in n.nodes if k.type=='TEX_IMAGE'][0]; bw=n.nodes.new('ShaderNodeRGBToBW'); n.links.new(t.outputs[0],bw.inputs[0]); n.links.new(bw.outputs[0],b.inputs['Alpha'])
    # string lights
    bm=NT('sbulb'); bm.set(Base_Color=(1,.7,.35),Emission_Color=(1,.58,.22),Emission_Strength=26.); wm=plain('wire',(.02,.02,.02),.6)
    for (x0,z0,x1,z1,y,n_) in((-12,9.6,-1,9.2,10,12),(-1,9.2,11,9.8,10,12),(-13,7.0,12,7.4,19.5,20)):
        P=[(x0+(x1-x0)*t,y,z0+(z1-z0)*t-1.3*4*t*(1-t)) for t in np.linspace(0,1,40)]; mesh('wr',*tube(P,.03,5),[wm]); [ball((x0+(x1-x0)*t,y,z0+(z1-z0)*t-1.3*4*t*(1-t)-.18),(.12,.12,.17),bm.m,12) for t in np.linspace(.03,.97,n_)]
    # things on the counter behind them: lamp, till, jar, books, the box
    brs=plain('brass',(.72,.44,.14),.25,1.); lx,ly=4.15,3.9; cyl((lx,ly,0),(lx,ly,.14),.62,brs,40); cyl((lx,ly,.1),(lx,ly,2.7),.07,brs); sd=NT('shade'); sd.set(Base_Color=(.85,.62,.30),Roughness=.8,Emission_Color=(1,.50,.16),Emission_Strength=1.5); mesh('shade',*tube([(lx,ly,2.35),(lx,ly,3.9)],[1.15,.62],40),[sd.m]); l=bpy.data.lights.new('lamp','POINT'); l.energy=520; l.color=(1.,.60,.26); l.shadow_soft_size=.35; o=link(bpy.data.objects.new('lamp',l)); o.location=(lx-.2,ly-1.3,2.4); o.visible_camera=False
    for i,(w,h,m) in enumerate(((.95,.13,'blue'),(.85,.11,'red'),(.90,.15,'teal'))): box((-3.9+.05*i,2.7,.13+.27*i),(w,.62,h),T.m[m],.02,.1*i-.1)
    T.plush(-3.85,2.75,.78,'pnk'); T.blocks(3.0,1.7,0); T.duck(-5.1,4.5,0); T.rings(5.6,2.0,0)
    cb=plain('card',(.42,.25,.12),.9); box((1.2,16.5,-6.4),(1.9,1.4,1.5),cb,.03); text_img('/home/user/out/fri.png',600,340,(150,104,62),[('FRIDAY','PermanentMarker',150,300,170,(24,18,20))]); pic('fri','/home/user/out/fri.png',[(-.5,15.05,-7.4),(2.9,15.05,-7.4),(2.9,15.05,-5.4),(-.5,15.05,-5.4)])
    light.world((.05,.07,.14),.6)
    k=light.area('key',(-4.8,-6.5,7.2),(-.2,.2,1.8),2.2,640,(1.,.76,.50),True); light.area('fill',(5.5,-7.5,3.2),(.4,.3,1.8),4.5,150,(1.,.80,.72)); light.area('rimb',(-5.5,7.,6.5),(0,.4,2.),2.4,300,(.80,.74,.95)); light.area('rimw',(4.6,5.5,5.6),(.4,.4,2.4),1.6,330,(1.,.62,.32)); light.area('back',(0,8,9.5),(0,16,2),5,900,(1.,.66,.38)); light.area('win',(-2.4,20,5),(-2,6,1),5,420,(.45,.60,1.)); light.area('catch',(-1.6,-8.,3.6),(0,0,2.2),1.3,40,(1.,.92,.82),True)
    return T
