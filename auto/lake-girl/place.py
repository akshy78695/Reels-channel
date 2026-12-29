"""The lake at diya time: a stone walk beside still water, steps with rows of diyas, domed chhatris, a lit palace and hills across the water. All modelled here."""
from girl import *
import random
def inst(src,loc,rot=(0,0,0),s=1.,name='i'): o=bpy.data.objects.new(name,src.data); o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3 if not isinstance(s,tuple) else s; link(o,COL['env']); return o
COL={}
def lathe(name,prof,mats,n=24,mi=None,ribs=0,rib=0.):
    vs,fs,m=[],[],[]
    for j,(r,z) in enumerate(prof):
        for i in range(n): a=2*math.pi*i/n; q=r*(1+rib*abs(math.cos(ribs*a/2)) if ribs else 1); vs.append((q*math.cos(a),q*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); m.append(mi[j] if mi else 0)
    return mesh(name,vs,fs,mats,True,m)
def bevelbox(name,c,s,mat,b=.012):
    x,y,z=np.array(s)/2; v=[(i*x,j*y,k*z) for k in(-1,1) for j in(-1,1) for i in(-1,1)]; o=mesh(name,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],[mat],False); o.location=c
    if b: m=o.modifiers.new('b','BEVEL'); m.width=b; m.segments=2
    return o
def stone(name,rgb,scale=1.,slab=None,wet=0.,var=.35):
    x=NT(name); tc=x.n('ShaderNodeNewGeometry').outputs['Position']; n1=x.noise(tc,1.7*scale,5,.6); n2=x.noise(tc,14*scale,4,.6); n3=x.noise(tc,70*scale,2,.5)
    dk=tuple(v*(1-var) for v in rgb); lt=tuple(min(1,v*(1+var)) for v in rgb); c=x.mix(x.ramp(n1,[(.30,(0,)*3),(.70,(1,)*3)]),dk,lt); c=x.mix(x.math('MULTIPLY',n2,.45),c,tuple(v*.45 for v in rgb)); h=x.math('ADD',x.math('MULTIPLY',n2,.6),x.math('MULTIPLY',n3,.25))
    if slab:
        b=x.n('ShaderNodeTexBrick'); mp=x.n('ShaderNodeMapping'); x.l(tc,mp.inputs[0]); mp.inputs['Rotation'].default_value=(0,0,0); x.l(mp.outputs[0],b.inputs['Vector']); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=slab[0]; b.inputs['Row Height'].default_value=slab[1]; b.inputs['Mortar Size'].default_value=.007; b.inputs['Mortar Smooth'].default_value=.4; b.inputs['Color1'].default_value=(.80,.80,.80,1); b.inputs['Color2'].default_value=(1.12,1.05,1.0,1); b.inputs['Mortar'].default_value=(.18,.15,.14,1); b.offset=.5
        c=x.mix(1.,c,b.outputs['Color'],'MULTIPLY'); h=x.math('SUBTRACT',h,x.math('MULTIPLY',b.outputs['Fac'],1.6))
    ro=x.math('ADD',.62-wet,x.math('MULTIPLY',n2,.25)); x.set(Base_Color=c,Roughness=ro,Normal=x.bump(h,.55,.006),Specular_IOR_Level=.4); return x.m
def flame_mat():
    x=NT('flame'); g=x.attr('h'); c=x.ramp(g,[(0,(1.,.20,.03)),(.25,(1.,.42,.07)),(.6,(1.,.62,.20)),(1,(1.,.40,.08))]); x.set(Base_Color=(0,0,0),Emission_Color=c,Emission_Strength=x.math('MULTIPLY',x.ramp(g,[(0,(.25,)*3),(.35,(1,)*3),(1,(.55,)*3)]),11.)); x.m.cycles.emission_sampling='NONE'; return x.m
def diya_parts():
    clay=NT('clay'); tc=clay.n('ShaderNodeTexCoord').outputs['Object']; n=clay.noise(tc,60,3); ao=clay.attr('glow'); base=clay.mix(clay.math('MULTIPLY',n,.5),(.36,.115,.045),(.24,.07,.03)); clay.set(Base_Color=base,Roughness=.75,Emission_Color=(1.,.33,.07),Emission_Strength=clay.math('MULTIPLY',ao,.75),Normal=clay.bump(n,.3,.002)); clay.m.cycles.emission_sampling='NONE'
    oil=plain('oil',(.45,.20,.03),.08,0,Emission_Color=(1.,.45,.10),Emission_Strength=.55); oil.cycles.emission_sampling='NONE'
    pr=[(.0,0),(.020,0),(.034,.009),(.046,.022),(.050,.027),(.0465,.027),(.036,.017),(.034,.0165),(.0,.0165)]; o=lathe('diya',pr,[clay.m,oil],20,mi=[0]*6+[1,1]); 
    for v in o.data.vertices:       # pinched lip toward -Y
        a=math.atan2(v.co.x,-v.co.y); k=max(0,1-(a/.62)**2)*sm(.03,.05,math.hypot(v.co.x,v.co.y)); v.co.y-=.020*k; v.co.z+=.003*k
    fattr(o,'glow',[float(sm(.012,.027,v.co.z))*(1. if math.hypot(v.co.x,v.co.y)<.0478 else .15) for v in o.data.vertices])
    f=lathe('flame',[(.0006,0),(.0050,.004),(.0082,.012),(.0086,.019),(.0066,.028),(.0036,.038),(.0014,.046),(.0002,.052)],[flame_mat()],10); fattr(f,'h',[v.co.z/.052 for v in f.data.vertices]); 
    for v in f.data.vertices: v.co.y-=.050; v.co.z+=.026
    wk=tube([(0,-.020,.018),(0,-.040,.0235),(0,-.052,.030)],lambda t:.0016,'',None,6); w=mesh('wick',wk[0],wk[1],[plain('wick',(.05,.03,.02),.9)])
    for q in(o,f,w): q.hide_render=True; q.location=(0,0,-50)
    return o,f,w
PARTS=None; FL=[]
def diya(loc,yaw=0.,s=1.,flick=True):
    global PARTS
    if PARTS is None: PARTS=diya_parts()
    b,f,w=PARTS; o=inst(b,loc,(0,0,yaw),s,'dy'); fl=inst(f,loc,(0,0,yaw),(s,s,s*random.uniform(.85,1.2)),'fl'); fl.visible_shadow=False
    if flick: FL.append((fl,s,random.random()*50))
    return o,fl
def flicker(f0,f1,every=2):
    for o,s,p in FL:
        for f in range(f0,f1+1,every): t=f/24+p; k=1+.10*math.sin(t*9.1)+.07*math.sin(t*17.3+1)+.05*math.sin(t*5.2); o.scale=(s*(1.04-.10*(k-1)),s,s*k); o.keyframe_insert('scale',frame=f)
def marigold():
    m=NT('mari'); tc=m.n('ShaderNodeTexCoord').outputs['Object']; v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=95; m.l(tc,v.inputs['Vector']); oi=m.n('ShaderNodeObjectInfo'); c=m.mix(oi.outputs['Random'],(.86,.30,.010),(.92,.50,.02)); c=m.mix(m.math('MULTIPLY',v.outputs['Distance'],.9),c,(.40,.07,.004)); m.set(Base_Color=c,Roughness=.7,Subsurface_Weight=.2,Subsurface_Scale=.01,Normal=m.bump(v.outputs['Distance'],1.,.006))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.024,location=(0,0,-50)); o=bpy.context.object; o.data.materials.append(m.m); 
    for q in o.data.vertices: d=q.co.normalized(); q.co=d*.024*(1+.09*math.sin(d.x*23+d.z*9)*math.sin(d.y*21)); q.co.z*=.78
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.hide_render=True; return o
def garland(src,a,b,sag,step=.040,s=1.):
    a,b=np.array(a,float),np.array(b,float); n=int(np.linalg.norm(b-a)*1.12/step)+1
    for i in range(n+1): u=i/n; p=a+(b-a)*u-np.array([0,0,sag*4*u*(1-u)]); inst(src,p,(random.random()*6,random.random()*6,0),s*random.uniform(.85,1.12),'mg')
def arch_plate(w,h,t,mat,name,rise=.42,cusps=5):
    """flat panel with a cusped arch opening; stands on the ground, centred, in the XZ plane"""
    ow=w/2*.86; sp=h*(1-rise)*.62; pts=[]
    N=cusps*8
    for i in range(N+1):
        a=math.pi*i/N; r=1-.11*abs(math.sin(cusps*a)); x=-ow*math.cos(a)*r; z=sp+(h-sp)*.80*math.sin(a)**.85*r*(1+.10*math.exp(-((a-math.pi/2)/.16)**2)); pts.append((x,z))
    top=[(-w/2+w*i/N,h) for i in range(N+1)]; vs=[]; fs=[]
    for y in(-t/2,t/2): vs+=[(x,y,z) for x,z in pts]+[(x,y,z) for x,z in top]
    M=N+1
    for k,o in((0,1),(2*M,-1)):
        for i in range(N): f=(k+i,k+i+1,k+M+i+1,k+M+i); fs.append(f if o>0 else f[::-1])
    for i in range(N): fs.append((i,2*M+i,2*M+i+1,i+1)); fs.append((M+i,M+i+1,3*M+i+1,3*M+i))
    fs.append((0,M,3*M,2*M)); fs.append((N,2*M+N,3*M+N,M+N)); return mesh(name,vs,fs,[mat],False)
def chhatri(loc,R_=1.15,H_=2.3,mat=None,dome=None,sides=6,mg=None,glow=20,yaw=0.):
    e=bpy.data.objects.new('chh',None); link(e); e.location=loc; e.rotation_euler=(0,0,yaw); P_=[]
    def add(o): o.parent=e; P_.append(o); return o
    add(lathe('plinth',[(0,0),(R_*1.32,0),(R_*1.32,.16),(R_*1.24,.19),(R_*1.24,.32),(0,.32)],[mat],sides)); [setattr(p,'use_smooth',False) for p in P_[-1].data.polygons]
    pil=[(.13,.32),(.13,.42),(.085,.47),(.075,.55),(.095,.62),(.070,.70),(.064,1.25),(.074,1.60),(.060,1.66),(.095,1.72),(.095,1.78),(.12,1.84),(.12,1.90)]
    side=2*R_*math.sin(math.pi/sides)
    for i in range(sides):
        a=2*math.pi*(i+.5)/sides-math.pi/2; o=add(lathe('pil',pil,[mat],12)); o.location=(R_*math.cos(a),R_*math.sin(a),0)
        a2=2*math.pi*(i+1)/sides-math.pi/2; ap=add(arch_plate(side-.10,.78,.07,mat,'arch')); ap.location=(R_*math.cos(math.pi/sides)*math.cos(a2),R_*math.cos(math.pi/sides)*math.sin(a2),1.32); ap.rotation_euler=(0,0,a2+math.pi/2)
    add(lathe('eave',[(R_*.9,2.10),(R_*1.18,2.10),(R_*1.55,1.98),(R_*1.57,2.01),(R_*1.22,2.17),(R_*1.10,2.20),(R_*1.10,2.30),(R_*1.02,2.33),(R_*1.02,2.42),(0,2.42)],[mat],sides*6))
    d=[(R_*.98,2.42),(R_*1.02,2.50),(R_*1.05,2.62),(R_*1.02,2.80),(R_*.92,3.00),(R_*.74,3.20),(R_*.50,3.36),(R_*.26,3.46),(R_*.12,3.52),(R_*.05,3.58)]; add(lathe('dome',d,[dome or mat],48,ribs=16,rib=.035))
    gold=plain('brass',(.75,.47,.14),.25,1.); add(lathe('fin',[(.10,3.50),(.13,3.55),(.05,3.60),(.09,3.68),(.10,3.73),(.04,3.80),(.055,3.86),(.02,3.93),(.0,4.12)],[bpy.data.materials['brass']],14))
    if glow: l=bpy.data.lights.new('cl','POINT'); l.energy=glow; l.color=(1,.52,.20); l.shadow_soft_size=.25; o=link(bpy.data.objects.new('cl',l)); o.parent=e; o.location=(0,0,1.25)
    if mg:
        bpy.context.view_layer.update()
        for i in range(sides):
            a,b=(2*math.pi*(i+k)/sides-math.pi/2 for k in(.5,1.5)); p,q=(e.matrix_world@Vector((R_*1.09*math.cos(x),R_*1.09*math.sin(x),1.93)) for x in(a,b)); garland(mg,p,q,.26,.043)
            for u in(0,): garland(mg,p,np.array(p)-np.array([0,0,.55]),0,.045)
    return e
def leafmat(name,c1,c2):
    x=NT(name); oi=x.n('ShaderNodeObjectInfo'); c=x.mix(oi.outputs['Random'],c1,c2); x.set(Base_Color=c,Roughness=.45); t=x.n('ShaderNodeBsdfTranslucent'); x.put(t.inputs[0],c); m=x.n('ShaderNodeMixShader'); m.inputs[0].default_value=.35; x.l(x.b.outputs[0],m.inputs[1]); x.l(t.outputs[0],m.inputs[2]); x.l(m.outputs[0],x.out.inputs[0]); return x.m
def tree(loc,h=5.,spread=3.2,n=5200,seed=2):
    rng=np.random.default_rng(seed); bark=stone('bark',(.16,.09,.06),3.,var=.5); L=np.array(loc,float); tips=[]
    def grow(p,d,l,r,k):
        pts=[p]; q=p.copy(); 
        for i in range(6): d=nrm_(d+rng.normal(size=3)*.16+np.array([0,0,.04 if k<2 else -.05])); q=q+d*l/6; pts.append(q.copy())
        v,f=tube(pts,lambda t:r*(1-.42*t),'',None,8 if k<2 else 5); mesh('br',v,f,[bark])
        if k>=3: tips.extend(pts[2:]); return
        for i in range(4 if k else 5): a=rng.random()*6.28; dd=nrm_(d*.55+np.array([math.cos(a),math.sin(a),.25])*(.75)); grow(pts[-1-int(rng.random()*2)],dd,l*.68,r*.55,k+1)
        if k==2: tips.extend(pts[3:])
    grow(L,np.array([.05,0,1.]),h*.42,.22,0); T=np.array(tips); lm=leafmat('leaf',(.030,.085,.022),(.075,.150,.030)); 
    lf=mesh('leaf',[(0,0,0),(.030,.035,.004),(.026,.080,.0),(0,.125,-.010),(-.026,.080,0),(-.030,.035,.004)],[(0,1,5),(1,2,4,5),(2,3,4)],[lm]); lf.hide_render=True; lf.location=(0,0,-50)
    # leaves as one mesh (fast to draw)
    base=np.array([v.co[:] for v in lf.data.vertices]); V=[]; F=[]; from scipy.spatial.transform import Rotation as Ro
    c=T[rng.integers(len(T),size=n)]+rng.normal(size=(n,3))*np.array([.26,.26,.20]); R=Ro.from_euler('zyx',np.stack([rng.random(n)*6.28,rng.normal(size=n)*.7,rng.normal(size=n)*.6-.6],1)).as_matrix(); s=rng.uniform(.8,1.5,n); V=(np.einsum('nij,kj->nki',R,base)*s[:,None,None]+c[:,None]).reshape(-1,3); F=[tuple(i+6*k for i in f) for k in range(n) for f in((0,1,5),(1,2,4,5),(2,3,4))]; return mesh('leaves',V,F,[lm])
def nrm_(v): return v/np.linalg.norm(v)
WL=-.34       # water level
def water():
    x=NT('water'); g=x.n('ShaderNodeNewGeometry').outputs['Position']; mp=x.n('ShaderNodeMapping'); x.l(g,mp.inputs[0]); mp.inputs['Scale'].default_value=(1.,.62,1.)
    n=x.n('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=2.1; n.inputs['Detail'].default_value=3; n.inputs['Roughness'].default_value=.52; x.l(mp.outputs[0],n.inputs['Vector']); n2=x.n('ShaderNodeTexNoise'); n2.noise_dimensions='4D'; n2.inputs['Scale'].default_value=11; n2.inputs['Detail'].default_value=2; x.l(mp.outputs[0],n2.inputs['Vector'])
    for q,sp in((n,.35),(n2,.75)): 
        for f in(1,2): q.inputs['W'].default_value=sp*(f-1)*100/24; q.inputs['W'].keyframe_insert('default_value',frame=1+(f-1)*100)
    for fc in fcurves(x.nt.animation_data.action): fc.extrapolation='LINEAR'; [setattr(k,'interpolation','LINEAR') for k in fc.keyframe_points]
    h=x.math('ADD',n.outputs['Fac'],x.math('MULTIPLY',n2.outputs['Fac'],.16)); x.set(Base_Color=(.006,.022,.040),Roughness=.035,Specular_IOR_Level=.62,IOR=1.34,Normal=x.bump(h,.42,.055)); m=x.m
    return mesh('water',[(.9,-40,WL),(160,-40,WL),(160,160,WL),(.6,160,WL)],[(0,1,2,3)],[m])
def fcurves(a):
    try:
        if a.fcurves: return list(a.fcurves)
    except Exception: pass
    return [f for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
def far_shore():
    """hills and the palace over the water, softened by evening haze"""
    def flat(name,c,e=1.): x=NT(name); x.set(Base_Color=(0,0,0),Specular_IOR_Level=0,Emission_Color=c,Emission_Strength=e); x.m.cycles.emission_sampling='NONE'; return x.m
    rng=np.random.default_rng(5)
    for k,(y,hh,c) in enumerate(((150,17,(.30,.17,.30)),(128,10.5,(.19,.105,.22)))):
        xs=np.linspace(-120,240,160); z=hh*(.45+.35*np.sin(xs*.031+k*2)+.22*np.sin(xs*.083+k)+.07*np.sin(xs*.23+k*3)); z=np.maximum(z,1.5); v=[(x,y,WL-1) for x in xs]+[(x,y,q) for x,q in zip(xs,z)]; n=len(xs); mesh('hill',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],[flat(f'hill{k}',c,.42)])
    wall=flat('pal',(.36,.17,.17),.50); win=flat('win',(1.,.50,.14),6.); dm=flat('pald',(.30,.15,.19),.5)
    def tower(x,w,h,y=96,dome=True):
        o=bevelbox('pt',(x,y,WL+h/2),(w,4,h),wall,0)
        if dome: d=lathe('pd',[(w*.50,0),(w*.55,w*.18),(w*.46,w*.42),(w*.24,w*.62),(w*.05,w*.74),(.0,w*1.05)],[dm],16); d.location=(x,y,WL+h)
        nx=max(1,int(w/1.1)); 
        for i in range(nx):
            for j in range(int((h-1.2)/1.55)):
                if rng.random()<.82: q=bevelbox('pw',(x+(i-(nx-1)/2)*w/nx,y-2.05,WL+1.2+j*1.55),(.42,.05,.80),win,0)
    X0=26
    for x,w,h,d in((0,15,5.2,False),(-7.5,2.6,8.2,True),(7.5,2.6,8.2,True),(0,5.,8.6,True),(-13.5,9,3.8,False),(14,10,3.8,False),(-18,2.2,6.,True),(19.5,2.2,6.,True),(-3.8,1.6,7.4,True),(3.8,1.6,7.4,True)): tower(X0+x,w,h,96+rng.random(),d)
    # small lights along the far bank
    for i in range(70): q=bevelbox('fl',(-22+i*1.9+rng.random(),92+rng.random()*3,WL+.45+rng.random()*.5),(.16,.05,.20),win,0)
def sky():
    w=bpy.data.worlds.new('sky'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; bg=nt.nodes['Background']; tc=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],s.inputs[0]); r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements
    st=[(0,(.95,.36,.16)),(.045,(.98,.42,.22)),(.12,(.80,.27,.30)),(.24,(.42,.16,.38)),(.45,(.135,.080,.30)),(1,(.030,.028,.135))]
    while len(e)<len(st): e.new(.5)
    for q,(x,c) in zip(e,st): q.position=x; q.color=(*c,1)
    L(s.outputs[2],r.inputs[0])
    # clouds: long soft streaks catching the last light
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.3,1.3,9.); L(tc.outputs['Generated'],mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.0; n.inputs['Detail'].default_value=6; n.inputs['Roughness'].default_value=.56; L(mp.outputs[0],n.inputs['Vector']); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.52; cr.color_ramp.elements[1].position=.76; L(n.outputs['Fac'],cr.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.02; mr.inputs[2].default_value=.5; mr.inputs[3].default_value=.75; mr.inputs[4].default_value=.0; L(s.outputs[2],mr.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(cr.outputs[0],mu.inputs[0]); L(mr.outputs[0],mu.inputs[1]); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(mu.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1.,.50,.36,1)
    L(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.62; return w
def build(seed=7):
    random.seed(seed); c=bpy.data.collections.new('env'); bpy.context.scene.collection.children.link(c); COL['env']=c; global PARTS; PARTS=None; FL.clear()
    sky(); far_shore(); water()
    path=stone('path',(.40,.245,.185),1.,slab=(.92,.58),wet=.30); st=stone('steps',(.50,.30,.20),1.,slab=(1.3,5.),wet=.12); dom=stone('domem',(.62,.44,.34),1.2)
    mesh('path',[(-1.25,-16,0),(.82,-16,0),(.82,70,0),(-1.25,70,0)],[(0,1,2,3)],[path])
    for y in np.arange(-16,26,1.15): bevelbox('cop',(.955,y+.57,-.015),(.30,1.135,.11),st,.018)
    bevelbox('wall',(.93,5,-.55),(.26,42,1.),st,0); bevelbox('st0',(1.22,5,-.20),(.34,42,.12),st,.015)
    for k in range(6): bevelbox('step',(-1.25-.21-.40*k,5,.085+.17*k),(.46,42,.17),st,.014)
    top=1.02; bevelbox('terr',(-7.6,5,top-.09),(8.2,42,.17),path,.0)
    mg=marigold()
    chhatri((-5.2,6.4,top),1.15,mat=st,dome=dom,mg=mg,glow=34,yaw=.2); chhatri((-5.0,-3.4,top),1.15,mat=st,dome=dom,mg=mg,glow=26,yaw=.1)
    bevelbox('jet',(3.9,15.5,-.22),(6.0,2.6,.26),st,.02); chhatri((5.4,15.5,-.09),1.25,mat=st,dome=dom,mg=mg,glow=60,yaw=.35)
    tree((-7.4,11.5,top),6.4,seed=4); tree((-4.6,19,top),7.5,seed=9,n=7000); tree((-.6,34,0),8,seed=12,n=7000); tree((-9.5,2.0,top),7,seed=21,n=6000); tree((-1.5,47,0),10,seed=31,n=6000)
    bevelbox('endw',(-2.,30,.35),(4.5,.5,1.1),st,.02)
    # rows of diyas: along the lake edge, on every step
    for y in np.arange(-14,24,.52): diya((.955+random.uniform(-.02,.02),y+random.uniform(-.04,.04),.040),random.uniform(-.6,.6),1.05,flick=y<9)
    for k in range(6):
        for y in np.arange(-13+.13*k,22,.62+.02*k): diya((-1.25-.19-.40*k+random.uniform(-.03,.03),y+random.uniform(-.05,.05),.17*(k+1)),1.4+random.uniform(-.5,.5),1.0,flick=y<7 and k<4)
    # warm pools of light the rows would throw
    for y in np.arange(-13,20,2.6):
        for x,z,en in((.80,.10,3.2),(1.36,.02,2.2),(-1.55,.42,5.0),(-2.7,.95,5.0)): l=bpy.data.lights.new('rl','AREA'); l.shape='RECTANGLE'; l.size=.30; l.size_y=2.3; l.energy=en; l.color=(1,.47,.15); o=link(bpy.data.objects.new('rl',l)); o.location=(x,y,z+.02); o.location.z=z+.16; o.visible_camera=False; o.visible_glossy=False
    # fallen petals on the stone
    pm=leafmat('petal',(.80,.24,.02),(.62,.03,.06)); pt=mesh('petal',[(0,0,0),(.011,.010,.003),(.012,.024,.007),(0,.032,.010),(-.012,.024,.007),(-.011,.010,.003)],[(0,1,2,3),(0,3,4,5)],[pm]); pt.hide_render=True; pt.location=(0,0,-50)
    for i in range(420): e_=random.random()<.7; inst(pt,(random.uniform(.35,.80) if e_ and i%2 else random.uniform(-1.24,-.75) if e_ else random.uniform(-.75,.35),random.uniform(-9,9),.002),(random.uniform(-.3,.3),random.uniform(-.3,.3),random.random()*6.3),random.uniform(.7,1.3),'pt')
    # floating diyas on leaf plates ringed with marigolds
    lp=leafmat('plate',(.05,.12,.03),(.09,.16,.04)); pl=lathe('plate',[(0,.004),(.075,.004),(.105,.018),(.107,.020),(.075,.000),(0,.000)],[lp],18); pl.hide_render=True; pl.location=(0,0,-50); FLOAT.clear(); rng=np.random.default_rng(3)
    pts=[]
    while len(pts)<62:
        y=rng.uniform(-9,30); x=2.35+(rng.random()**1.6)*(3.+max(0,y+4)*.55)
        if all((x-a)**2+(y-b)**2>.30 for a,b in pts) and not(.8<x<7.2 and 13.6<y<17.2): pts.append((x,y))
    for x,y in pts: floater((x,y),pl,mg,rng)
    floater((2.05,-2.2),pl,mg,rng,hero=True)
FLOAT=[]
def floater(xy,pl,mg,rng,hero=False):
    e=link(bpy.data.objects.new('float',None)); e.location=(*xy,WL+.004); p=inst(pl,(0,0,0),(0,0,rng.random()*6),1.25); p.parent=e; o,f=diya((0,0,.008),rng.random()*6,1.25); o.parent=e; f.parent=e
    for i in range(9): a=2*math.pi*i/9; m=inst(mg,(.098*math.cos(a),.098*math.sin(a),.020),(rng.random()*6,0,0),.95,'mg'); m.parent=e
    FLOAT.append((e,np.array([*xy,WL+.004]),rng.random()*6,hero)); return e
def drift(f0,f1,every=4):
    for e,p,ph,hero in FLOAT:
        for f in range(f0,f1+1,every):
            t=(f-f0)/24; v=np.array([.012*math.sin(ph),.016*math.cos(ph),0])*t+(np.array([-.045,-.10,0])*t if hero else 0); e.location=p+v+np.array([0,0,.004*math.sin(t*1.7+ph)]); e.rotation_euler=(.03*math.sin(t*1.3+ph),.03*math.cos(t*1.1+ph),.05*t*math.sin(ph)); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
def motes(n,box,f0,f1,seed=1):
    """fireflies"""
    x=NT('fly'); x.set(Base_Color=(0,0,0),Emission_Color=(1.,.72,.25),Emission_Strength=9.); x.m.cycles.emission_sampling='NONE'; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.0045,location=(0,0,-50)); s=bpy.context.object; s.data.materials.append(x.m); s.hide_render=True; rng=np.random.default_rng(seed); lo,hi=np.array(box[0]),np.array(box[1])
    for i in range(n):
        p=lo+(hi-lo)*rng.random(3)
        while abs(p[0])<.75: p=lo+(hi-lo)*rng.random(3)
        o=inst(s,p,name='fly'); a=rng.random(6)*6.28
        for f in range(f0,f1+1,6): t=(f-f0)/24; o.location=p+np.array([.16*math.sin(.9*t+a[0])+.05*math.sin(2.3*t+a[1]),.14*math.sin(.7*t+a[2]),.12*math.sin(1.1*t+a[3])+.02*t]); o.scale=(max(.15,.7+.5*math.sin(2.1*t+a[4])),)*3; o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f)
