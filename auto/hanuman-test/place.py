"""The mountain he carries, and the night camp by the forest."""
from han import *
import dress as DR
from mathutils import noise as NZ
def vn(p,o=5,s=1.): return NZ.fractal(Vector(p)*s,1.,2.,o)
def grid_noise(P_,s,o=5,seed=0): return np.array([NZ.fractal(Vector((x*s+seed,y*s+3.1*seed,z*s)),1.,2.,o) for x,y,z in P_])
def rock_mat():
    x=NT('rockm'); tc=x.n('ShaderNodeTexCoord').outputs['Object']; n=x.noise(tc,2.2,8,.62); n2=x.noise(tc,11,6,.6); c=x.ramp(n,[(.30,(.050,.040,.040)),(.52,(.135,.105,.090)),(.72,(.27,.215,.175))]); c=x.mix(x.math('MULTIPLY',n2,.5),c,(.035,.030,.034)); 
    e=x.attr('earth'); c=x.mix(e,c,x.ramp(n2,[(.3,(.050,.022,.010)),(.7,(.150,.070,.032))])); g=x.attr('grass'); gc=x.ramp(n2,[(.3,(.016,.050,.010)),(.7,(.060,.130,.022))]); c=x.mix(g,c,gc); c=x.mix(x.attr('snow'),c,(.62,.68,.80)); h=x.math('ADD',x.math('MULTIPLY',n,1.),x.math('MULTIPLY',n2,.45)); x.set(Base_Color=c,Roughness=.88,Specular_IOR_Level=.25,Normal=x.bump(h,.9,.06)); return x.m
def mountain(root):
    """peak above, torn earth below; the flat of his palm meets the lowest boulder at the origin"""
    rng=np.random.default_rng(5); nu,nv=220,150; V=[]; 
    for j in range(nv):
        v=j/(nv-1)
        for i in range(nu): a=2*math.pi*i/nu; V.append((a,v))
    V=np.array(V); a,v=V.T; ca,sa=np.cos(a),np.sin(a)
    # profile: 0..0.42 the torn underside, then the slopes to the peaks
    lo=v<.42; u=np.where(lo,v/.42,(v-.42)/.58); R=np.where(lo,.105+1.115*u**1.7,1.20*np.clip(1-u,0,1)**1.02*(1+.12*np.sin(u*8))); Z_=np.where(lo,.012+.92*u**.80,.932+2.35*u**1.05)
    P0=np.stack([ca*R,sa*R*.82,Z_],1); n1=grid_noise(P0,1.15,5,1.); n2=grid_noise(P0,3.6,5,2.); rid=1-np.abs(grid_noise(P0,1.7,4,4.))*1.9
    R2=R*(1+.26*n1+.10*n2)+.10*rid*np.where(lo,.8*u,np.sqrt(np.clip(u*(1-u),0,1))*2.2)*1.0; k=np.where(lo,sm(.015,.10,u),1); R2=R*(1-k)+(R2+np.where(lo,.10*grid_noise(P0,6.5,3,9.)*sm(.0,.12,u)*sm(.8,.4,u)+.09*np.maximum(0,grid_noise(P0,2.6,2,12.))*sm(.03,.16,u)*sm(.7,.3,u),0))*k; spikes=np.where(lo,-.22*np.clip(grid_noise(P0,4.2,3,7.)+.05,0,1)*sm(.15,.4,u)*sm(1.02,.75,u),0); Z2=Z_+.12*n2*np.where(lo,k,1)*np.where(lo,1,sm(1,.8,u)+.3)+spikes
    # two lower shoulders beside the main peak
    P1=np.stack([ca*R2,sa*R2*.82,Z2],1); 
    for cx,cy,h,w in((.52,-.20,.95,.26),(-.60,-.05,1.15,.28),(.12,-.58,.45,.26),(-.25,-.50,.30,.2)): P1[:,2]+=np.where(lo,0,1)*h*np.exp(-(((P1[:,0]-cx)/w)**2+((P1[:,1]-cy)/w)**2))*sm(0,.12,u)*.75
    F=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)]; F.append(tuple(range(nu))[::-1])
    o=mesh('mount',P1,F,[rock_mat()]); nr=np.zeros((len(P1),3)); 
    for f in F[:-1]: n=np.cross(P1[f[1]]-P1[f[0]],P1[f[2]]-P1[f[0]]); nr[list(f)]+=n
    nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9; g=np.where(lo,sm(.93,1.,u),1.)*sm(.18,.50,nr[:,2]+.25*n2)*sm(.95,.62,u+.2*n1); fattr(o,'grass',np.clip(g,0,1)); fattr(o,'earth',np.where(lo,sm(1.0,.80,u+.12*n2),0.)); fattr(o,'snow',np.where(lo,0,sm(2.25,2.75,P1[:,2]+.35*n2)*sm(.05,.35,nr[:,2]+.3*n2))); o.parent=root; x=o.modifiers.new('s','SUBSURF'); x.levels=0; x.render_levels=1
    cand=np.nonzero((~lo)&(g>.45)&(nr[:,2]>.2))[0]; edge=np.nonzero(lo&(u>.25)&(u<.96))[0]
    # pines and round trees, small enough to say how big this mountain is
    def tree(kind):
        p=DR.Pile(); tk=bpy.data.materials.get('trunk') or plain('trunk',(.09,.045,.022),.9); lf=bpy.data.materials.get('leafA')
        if not lf: y=NT('leafA'); oi=y.n('ShaderNodeObjectInfo').outputs['Random']; tc=y.n('ShaderNodeTexCoord').outputs['Object']; y.set(Base_Color=y.mix(oi,(.018,.075,.022),(.075,.150,.028)),Roughness=.75,Normal=y.bump(y.noise(tc,14,4),.9,.03)); lf=y.m
        p.add(DR.lathe([(.05,-.12),(.04,.35),(.0,.36)],8),tk); r_=np.random.default_rng(kind)
        if kind<3:
            for k in range(5): z=.22+.24*k; R_=.36*(1-k*.17); pr=[(R_,z),(R_*.55,z+.16),(.02,z+.42)]; vs,fs=DR.lathe(pr,13); vs=[(q[0]*(1+.16*r_.normal()),q[1]*(1+.16*r_.normal()),q[2]-.05*r_.random()) for q in vs]; p.add((vs,fs),lf)
        else:
            for k in range(6): c=r_.normal(size=3)*np.array([.20,.20,.13])+[0,0,.62]; vs,fs=DR.ballv(c,.27*(.8+.4*r_.random()),(1,1,.85),11,8); vs=[np.array(q)*(1+.05*r_.normal()) for q in vs]; p.add((vs,fs),lf)
        q=p.make('tree%d'%kind); q.hide_render=True; q.hide_viewport=True; return q
    T=[tree(k) for k in range(5)]; used=[]
    for i in rng.permutation(cand)[:900]:
        q=P1[i]; 
        if any(np.linalg.norm(q-w)<.062 for w in used): continue
        used.append(q); s=rng.uniform(.10,.19)*(1-.35*sm(1.2,2.3,q[2])); o=bpy.data.objects.new('t',T[rng.integers(0,5)].data); link(o); o.location=q-np.array([0,0,.01]); o.scale=(s,s,s*rng.uniform(.9,1.3)); o.rotation_euler=(rng.normal()*.06,rng.normal()*.06,rng.random()*6.3); o.parent=root
        if len(used)>330: break
    # hanging roots
    rm=plain('rootm',(.11,.055,.028),.9)
    for i in rng.permutation(edge)[:75]:
        q=P1[i].copy(); L=rng.uniform(.10,.34); d=np.array([nr[i][0]*.4,nr[i][1]*.4,-1.]); pts=[q-nr[i]*.03]; 
        for j in range(7): d=d+rng.normal(size=3)*np.array([.35,.35,.12]); d/=np.linalg.norm(d); d[2]=min(d[2],-.35); pts.append(pts[-1]+d*L/7)
        vs,fs=tube(pts,lambda t:.0085*(1-t)**.7+.0012,'',None,6); o=mesh('root',vs,fs,[rm]); o.parent=root
    # every herb on it glows
    gm=NT('herb'); oi=gm.n('ShaderNodeObjectInfo').outputs['Random']; col=gm.mix(oi,(.10,1.,.45),(.35,.85,1.)); gm.set(Base_Color=(.05,.4,.2),Emission_Color=col,Emission_Strength=5.5); H_=[]
    vs,fs=[],[]
    for k in range(6):
        a=k*1.047; up=.6+.25*(k%2); b=len(vs); pts=[(0,0,0),(.35,.16,.45*up),(.75,.10,.95*up),(1.,0,1.0*up),(.75,-.10,.95*up),(.35,-.16,.45*up)]; vs+=[(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z) for x,y,z in pts]; fs+=[(b,b+1,b+5),(b+1,b+2,b+4,b+5),(b+2,b+3,b+4)]
    hb=mesh('herb0',vs,fs,[gm.m]); hb.hide_render=True
    for i in rng.permutation(np.nonzero((~lo)&(g>.25))[0])[:260]:
        o=bpy.data.objects.new('hb',hb.data); link(o); s=rng.uniform(.014,.034); o.scale=(s,)*3; o.location=P1[i]+nr[i]*.012; o.rotation_euler=(0,0,rng.random()*6.3); o.parent=root; H_.append(o)
    for c,e in(((.45,-.85,1.45),2.6),((-.45,-.85,1.5),2.6),((.0,-.65,2.3),1.9)): l=bpy.data.lights.new('hl','POINT'); l.color=(.30,1.,.62); l.energy=e; l.shadow_soft_size=.12; o=link(bpy.data.objects.new('hl',l)); o.location=c; o.parent=root
    return o
def world(scene):
    w=bpy.data.worlds.new('w'); scene.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.030,.034,.085,1); e[1].position=1; e[1].color=(.004,.007,.030,1)
    for p,c in((.06,(.105,.085,.170,1)),(.20,(.040,.048,.135,1)),(.5,(.012,.018,.065,1))): q=e.new(p); q.color=c
    nt.links.new(sx.outputs[2],r.inputs[0]); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=95; nt.links.new(tc.outputs['Generated'],v.inputs['Vector']); m=nt.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value=.0; m.inputs[2].default_value=.055; m.inputs[3].default_value=1; m.inputs[4].default_value=0; nt.links.new(v.outputs['Distance'],m.inputs[0]); cr=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(v.outputs['Color'],cr.inputs[0]); p=nt.nodes.new('ShaderNodeMath'); p.operation='POWER'; nt.links.new(cr.outputs[0],p.inputs[0]); p.inputs[1].default_value=6; q=nt.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; nt.links.new(m.outputs[0],q.inputs[0]); nt.links.new(p.outputs[0],q.inputs[1]); hz=nt.nodes.new('ShaderNodeMapRange'); hz.inputs[1].default_value=.05; hz.inputs[2].default_value=.35; nt.links.new(sx.outputs[2],hz.inputs[0]); q2=nt.nodes.new('ShaderNodeMath'); q2.operation='MULTIPLY'; nt.links.new(q.outputs[0],q2.inputs[0]); nt.links.new(hz.outputs[0],q2.inputs[1])
    ad=nt.nodes.new('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs[0].default_value=1; nt.links.new(r.outputs[0],ad.inputs[6]); st=nt.nodes.new('ShaderNodeMix'); st.data_type='RGBA'; nt.links.new(q2.outputs[0],st.inputs[0]); st.inputs[6].default_value=(0,0,0,1); st.inputs[7].default_value=(3.2,3.4,4.2,1); nt.links.new(st.outputs[2],ad.inputs[7]); nt.links.new(ad.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.
def flame_mat(s=3.4):
    m=bpy.data.materials.get('flame')
    if m: return m
    x=NT('flame'); h=x.attr('ht'); c=x.ramp(h,[(0,(1.,.42,.07)),(.30,(1.,.27,.025)),(1,(.80,.055,.006))]); lw=x.n('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.45; al=x.math('MULTIPLY',x.math('POWER',x.math('SUBTRACT',1.,lw.outputs['Facing'],clamp=True),1.1),x.ramp(h,[(0,(.9,)*3),(.55,(.85,)*3),(1,(.10,)*3)])); x.set(Base_Color=(0,0,0),Specular_IOR_Level=0,Emission_Color=c,Emission_Strength=x.math('MULTIPLY',x.math('SUBTRACT',1.35,h),s),Alpha=al); return x.m
class Flame:
    """seven tongues that lick upward; reshaped every frame"""
    def __init__(s,loc,sc,mat,seed):
        rng=np.random.default_rng(seed); s.t=[]; vs,fs,ht=[],[],[]; s.n,s.m=12,18
        for k in range(8):
            big=k<2; a=k*2.4; r_=0 if big else rng.uniform(.10,.24); s.t.append((r_*math.cos(a),r_*math.sin(a),(1.25 if k==0 else 1.0 if big else rng.uniform(.45,.85)),(.20 if big else rng.uniform(.09,.14)),rng.random()*6.3,rng.uniform(.8,1.25)))
            o=len(vs); vs+=[(0,0,0)]*(s.n*s.m); ht+=[j/(s.m-1) for j in range(s.m) for i in range(s.n)]; fs+=[(o+j*s.n+i,o+j*s.n+(i+1)%s.n,o+(j+1)*s.n+(i+1)%s.n,o+(j+1)*s.n+i) for j in range(s.m-1) for i in range(s.n)]
        s.o=mesh('fire',vs,fs,[mat]); fattr(s.o,'ht',ht); s.o.location=loc; s.o.scale=(sc,sc,sc)
    def update(s,t):
        V=[]; h=np.linspace(0,1,s.m); th=np.linspace(0,2*math.pi,s.n,endpoint=False)
        for x,y,H,R,p,w in s.t:
            hh=H*(1+.20*math.sin(t*9*w+p)+.12*math.sin(t*17*w+p*2)); r_=R*(np.sin(math.pi*np.clip(h*.80+.20,0,1))**1.1)*(1-h**3*.9)+.002; sx=(.16*np.sin(h*4.2-t*11*w+p)+.05*np.sin(h*9-t*19*w+p))*h**1.2*H; sy=.10*np.sin(h*3.7-t*9*w+p*1.7)*h**1.2*H; cx=x*(1-.55*h)+sx; cy=y*(1-.55*h)+sy
            V.append(np.stack([cx[:,None]+r_[:,None]*np.cos(th),cy[:,None]+r_[:,None]*np.sin(th),np.repeat((h*hh)[:,None],s.n,1)],2).reshape(-1,3))
        s.o.data.vertices.foreach_set('co',np.concatenate(V).astype(np.float32).ravel()); s.o.data.update()
def camp():
    rng=np.random.default_rng(9)
    n=130; xs=np.linspace(-16,16,n); ys=np.concatenate([np.linspace(-9,4,90),np.linspace(4.3,40,60)]); V=np.array([(x,y,0.) for y in ys for x in xs]); d=np.hypot(V[:,0],V[:,1]); V[:,2]=(.10*grid_noise(V,.35,4,2.)+.018*grid_noise(V,2.2,3,3.))*sm(.4,2.4,d)+.35*sm(9,30,V[:,1])*(1+grid_noise(V,.1,3,5.)); V[:,2]-=.004; F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)]
    x=NT('ground'); tc=x.n('ShaderNodeTexCoord').outputs['Object']; a=x.noise(tc,1.1,6,.6); b=x.noise(tc,16,5,.6); c=x.mix(x.ramp(a,[(.42,(0,)*3),(.60,(1,)*3)]),(.075,.045,.028),(.028,.050,.018)); c=x.mix(x.math('MULTIPLY',b,.5),c,(.018,.013,.012)); x.set(Base_Color=c,Roughness=.95,Normal=x.bump(b,.7,.02)); mesh('groundo',V,F,[x.m])
    # grass tufts
    gm=NT('gblade'); oi=gm.n('ShaderNodeObjectInfo').outputs['Random']; gm.set(Base_Color=gm.mix(oi,(.030,.070,.018),(.085,.105,.030)),Roughness=.7); vs,fs=[],[]
    for k in range(16):
        a=rng.random()*6.3; r_=rng.random()*.05; L=rng.uniform(.06,.15); w=.004; b=len(vs); p=np.array([math.cos(a)*r_,math.sin(a)*r_,0]); o=np.array([math.cos(a),math.sin(a),0]); s_=np.array([-o[1],o[0],0])*w
        for t in(0,.5,.8): c=p+o*L*.45*t**2+np.array([0,0,L*t]); vs+=[c-s_*(1-t*.6),c+s_*(1-t*.6)]
        vs.append(p+o*L*.45+np.array([0,0,L*.95])); fs+=[(b,b+1,b+3,b+2),(b+2,b+3,b+5,b+4),(b+4,b+5,b+6)]
    tf=mesh('tuft0',vs,fs,[gm.m]); tf.hide_render=True
    def gz(x,y): i=np.argmin((V[:,0]-x)**2+(V[:,1]-y)**2); return V[i,2]
    for k in range(900):
        x_,y_=rng.normal()*2.4,rng.uniform(-3.2,6); 
        if math.hypot(x_,y_)<.42: continue
        o=bpy.data.objects.new('tf',tf.data); link(o); o.location=(x_,y_,gz(x_,y_)); s=rng.uniform(.6,1.5); o.scale=(s,s,s); o.rotation_euler=(0,0,rng.random()*6.3)
    rk=bpy.data.materials.get('rockm') or rock_mat()
    for k in range(34):
        x_,y_=rng.normal()*3.0,rng.uniform(-2.2,7); 
        if math.hypot(x_,y_)<.75: continue
        vs,fs=DR.ballv((0,0,0),1,(1,.8,.6),14,10); vs=np.array(vs); vs*=(1+.35*grid_noise(vs,1.3,3,k))[:,None]; o=mesh('rk',vs,fs,[rk]); s=rng.uniform(.05,.20); o.scale=(s,)*3; o.location=(x_,y_,gz(x_,y_)); o.rotation_euler=(0,0,rng.random()*6)
    # tents lit from inside, camp fires, tree line, far hills
    x=NT('tent'); tc=x.n('ShaderNodeTexCoord').outputs['Object']; x.set(Base_Color=x.mix(x.attr('stripe'),x.mix(x.noise(tc,7,4),(.22,.135,.070),(.33,.215,.115)),(.30,.075,.022)),Roughness=.9,Emission_Color=(1.,.36,.08),Emission_Strength=x.math('MULTIPLY',x.math('POWER',x.attr('lit'),1.6),.42)); fm=flame_mat(); LT=[]
    pole=plain('tpole',(.10,.05,.025),.8); fl=plain('tflag',(.75,.17,.02),.7); gd=DR.gold()
    for ti,(tx,ty,s,rot) in enumerate(((-2.7,6.6,1.05,.35),(2.9,7.6,1.15,-.45),(-5.2,10.,1.2,.5),(.9,12.,1.2,.1),(5.9,11.5,1.25,-.5),(-2.0,14.5,1.3,.1))):
        n=48; P_=[]; vs,fs,lit=[],[],[]; rows=[(1.0,0.),(.99,.25),(.985,.5),(.98,.78),(1.10,.80),(1.09,.70),(1.10,.80),(.80,1.02),(.50,1.30),(.24,1.62),(.05,1.92),(.0,1.95)]
        for j,(r_,z) in enumerate(rows):
            for i in range(n): a=2*math.pi*i/n; k=(1+.030*math.cos(12*a)) if j<4 else (1+.025*math.cos(8*a)); zz=z-(.07*abs(math.sin(8*a)) if j==5 else 0); door=max(0,1-abs(((a+math.pi/2+math.pi)%(2*math.pi))-math.pi)/.30); vs.append((r_*k*math.cos(a),r_*k*math.sin(a),zz)); lit.append((.45+.9*door)*(1-.5*z) if j<4 else .10 if j>6 else .22)
        for j in range(len(rows)-1):
            for i in range(n): fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        o=mesh('tent',vs,fs,[x.m]); fattr(o,'lit',np.clip(lit,0,1.4)); fattr(o,'stripe',[1. if i//n in(5,6,0) else 0 for i in range(len(vs))]); P_.append(o)
        P_.append(mesh('tp',*DR.lathe([(.022,1.85),(.018,2.45),(0,2.46)],8),[pole])); P_.append(mesh('tk',*DR.ballv((0,0,2.47),.045,n=10,m=8),[gd])); P_.append(mesh('tf',[(0,0,2.40),(.42,.03,2.30),(.26,.0,2.22),(.42,-.03,2.12),(0,0,2.08)],[(0,1,2),(0,2,4),(2,3,4)],[fl],False))
        for q in P_: q.location=(tx,ty,gz(tx,ty)-.05); q.scale=(s,)*3; q.rotation_euler=(0,0,rot)
    fires=[]
    for fx,fy,s in((-1.55,4.0,.30),(2.0,4.9,.28),(-3.6,8.2,.32),(4.6,8.4,.3),(.2,9.2,.3)):
        o=Flame((fx,fy,gz(fx,fy)+.05),s*1.35,fm,len(fires)+3); l=bpy.data.lights.new('fl','POINT'); l.color=(1.,.42,.13); l.energy=15 if fy<6 else 24; l.shadow_soft_size=.18; q=link(bpy.data.objects.new('fl',l)); q.location=(fx,fy-.1,gz(fx,fy)+.45); fires.append((o,l,l.energy)); 
        for k in range(5): a=k*1.25; vs,fs=tube([np.array([fx+math.cos(a)*.24,fy+math.sin(a)*.24,gz(fx,fy)+.02]),np.array([fx-math.cos(a)*.05,fy-math.sin(a)*.05,gz(fx,fy)+.16])],lambda t:.028,'',None,7); mesh('log',vs,fs,[plain('logm%d%d'%(len(fires),k),(.05,.025,.014),.9)])
    sil=plain('sil',(.012,.018,.028),1.); sil2=plain('sil2',(.028,.036,.075),1.)
    for y_,h,mt,sd,fr in((17,2.6,sil,1,.9),(25,3.6,sil,2,.7)):
        xs=np.linspace(-22,22,700); vs=[];
        q=np.array([h*(.62+.25*NZ.noise(Vector((x*fr,sd*9.,0)))+.33*abs(((x*1.7+NZ.noise(Vector((x*.6,sd,2.)))*2)%1)-.5)*2*(.6+.6*NZ.noise(Vector((x*.9,sd*3.,1.))))) for x in xs]); vs=[(x,y_,-1) for x in xs]+[(x,y_,z) for x,z in zip(xs,q)]; m=len(xs); mesh('line',vs,[(i,i+1,m+i+1,m+i) for i in range(m-1)],[mt])
    xs=np.linspace(-60,60,240); q=[7+4.5*NZ.fractal(Vector((x*.045,5.,0)),1.,2.,5) for x in xs]; m=240; mesh('hills',[(x,58,-3) for x in xs]+[(x,58,z) for x,z in zip(xs,q)],[(i,i+1,m+i+1,m+i) for i in range(m-1)],[sil2]); return fires
def moon(loc,R_):
    x=NT('moon'); tc=x.n('ShaderNodeTexCoord').outputs['Object']; n=x.noise(tc,1.9/R_,6,.62); x.set(Base_Color=(0,0,0),Emission_Color=x.ramp(n,[(.40,(.42,.46,.56)),(.58,(.98,.94,.84))]),Emission_Strength=.80); vs,fs=DR.ballv((0,0,0),R_,(1,1,1),48,30); o=mesh('moon',vs,fs,[x.m]); o.location=loc; return o
