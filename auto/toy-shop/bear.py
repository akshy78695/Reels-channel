"""Barley: a small wheat-coloured bear, one ear re-made in red gingham."""
from toy import *
WHEAT=np.array([.93,.475,.195]); CREAM=np.array([.93,.80,.60]); COCOA=np.array([.17,.075,.035])
EC=lambda s:np.array([s*.300,-.530,2.035]); ER=.245; MZ=1.615; MW=.20
SH=lambda s:np.array([s*.46,-.06,1.17]); EL=lambda s:np.array([s*.80,-.20,.86]); WR=lambda s:np.array([s*.95,-.50,.66])
def mz(x): return MZ+1.35*x*x
def head_sdf():
    skull=ell((0,-.04,1.97),(.80,.69,.67)); ch=[ell((s*.40,-.34,1.72),(.36,.33,.31)) for s in(1,-1)]; muz=ell((0,-.66,1.715),(.325,.29,.235)); chin=ell((0,-.60,1.545),(.23,.24,.12)); brow=[ell((s*.29,-.46,2.27),(.24,.20,.13)) for s in(1,-1)]
    earL=ell((.60,.02,2.50),(.29,.14,.29),rot('y',18)); dish=ell((.62,-.16,2.52),(.175,.10,.175),rot('y',18))
    def f(p):
        d=skull(p)
        for q in ch+brow: d=smin(d,q(p),.16)
        d=smin(d,muz(p),.07); d=smin(d,chin(p),.07); d=smin(d,smax(earL(p),-dish(p),.06),.05)
        for s in(1,-1): d=smax(d,-(np.linalg.norm(p-EC(s),axis=-1)-ER*1.10),.03)
        x,y,z=p[...,0],p[...,1],p[...,2]; sh=np.maximum(np.maximum(np.abs(z-mz(x))-.013,np.abs(x)-MW),y+.60); return smax(d,-sh,.012)
    return f,earL
def mouth_disp(v,prm):
    x,y,z=v.T; o=prm.get('open',0); w=prm.get('wide',0); sml=prm.get('smile',0); q=mz(x); fr=sm(-.40,-.62,y); below=(z<q)&(z>1.30); tap=np.sqrt(np.clip(1-(x/(MW*1.02))**2,0,1)); dist=np.clip((q-z)/.10,0,1); g=np.exp(-(x/.30)**4)*sm(1.30,1.46,z)*fr
    k=np.where(below,g*(tap*(1-dist)+dist*.92*np.exp(-(x/.27)**4)),0.); top=np.where(~below,np.exp(-((z-q)/.09)**2)*tap*np.exp(-(x/.25)**4)*fr,0.)
    d=np.zeros_like(v); d[:,2]-=k*o*.235; d[:,1]+=k*o*.05; d[:,2]+=top*o*.030
    c=np.exp(-((np.abs(x)-.20)/.12)**2-((z-1.67)/.14)**2)*fr; d[:,2]+=c*(sml*.075); d[:,0]+=np.sign(x)*c*(sml*.035+w*.035); d[:,1]+=c*sml*.02
    ck=np.exp(-((np.abs(x)-.40)/.20)**2-((z-1.80)/.17)**2)*sm(-.2,-.5,y); d[:,2]+=ck*sml*.045; d[:,1]-=ck*sml*.03
    pu=prm.get('puff',0); d+=nrm(v-np.array([0,-.3,1.72]))*(np.exp(-((np.abs(x)-.30)/.2)**2-((z-1.68)/.18)**2)*fr*pu*.05)[:,None]; return d
def tag_img(path,lines,price,ink=(28,22,24),W=560,H=860):
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    rng=np.random.default_rng(len(price or '')+len(lines)); a=np.full((H,W,3),(226,190,138),float); n=rng.normal(size=(H//4,W//4)); n=np.asarray(Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('uint8')).resize((W,H),Image.BICUBIC),float)/255-.5; a+=n[...,None]*20+rng.normal(size=(H,W,1))*5; I=Image.fromarray(np.clip(a,0,255).astype('uint8')); d=ImageDraw.Draw(I); F=lambda s:ImageFont.truetype('/home/user/font/PermanentMarker.ttf',s)
    if lines:
        y=205; front=lines[0]=='NOT'; y=150 if front else y
        for li,l in enumerate(lines):
            s=(255 if li==0 else 150) if front else 205 if len(lines)>2 else 250
            while d.textlength(l,font=F(s))>W*.86: s-=4
            b=d.textbbox((0,0),l,font=F(s)); d.text(((W-(b[2]-b[0]))/2-b[0],y-b[1]),l,font=F(s),fill=ink); y+=b[3]-b[1]+((190,30,0)[min(li,2)] if front else 26)
        if price: b=d.textbbox((0,0),price,font=F(120)); d.text((W-56-(b[2]-b[0]),H-b[3]-34),price,font=F(120),fill=(176,24,30))
    else:
        # the marker has soaked through a little from the hidden side, mirrored
        L=Image.new('L',(W,H),0); q=ImageDraw.Draw(L); q.text((120,215),'NOT',font=F(200),fill=26); L=L.transpose(Image.FLIP_LEFT_RIGHT).filter(ImageFilter.GaussianBlur(7)); I.paste(Image.new('RGB',(W,H),(120,84,58)),(0,0),L)
    I.save(path)
def browtab(f,x,z0,z1):
    """where the forehead is at each height: (heights, y of the surface, backward slope in degrees)"""
    Z=np.linspace(z0,z1,24); Y=[]
    for z in Z:
        y=np.linspace(-1.6,.1,700); d=f(np.stack([np.full(700,x),y,np.full(700,z)],1)); k=np.argmax(d<0); Y.append(y[k])
    Y=np.array(Y); return Z,Y,np.degrees(np.arctan(np.clip(np.gradient(Y,Z),-.2,2.)))*.8
class Tag:
    """paper tag on a string; own pose every frame"""
    def __init__(s,name,front,back,w=.62,h=.95,col=(.80,.10,.10)):
        s.w,s.h=w,h; nx,ny=13,19; V=[];U=[]; ch=.13*w/.62
        for j in range(ny):
            for i in range(nx):
                x=(i/(nx-1)-.5)*w; z=-(j/(ny-1))*h; k=max(0,ch+z)/ch if z>-ch else 0; x*=1-k*2*ch/w; V.append((x,0,z)); U.append((x/w+.5,1+z/h))
        F=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(ny-1) for i in range(nx-1)]; s.V=np.array(V); m=[]
        for k,p in enumerate((front,back)):
            x=NT(name+str(k)); t=x.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); uv=x.co('UV'); mp=x.n('ShaderNodeMapping'); x.l(uv,mp.inputs[0]); 
            if k: mp.inputs['Scale'].default_value=(-1,1,1); mp.inputs['Location'].default_value=(1,0,0)
            x.l(mp.outputs[0],t.inputs[0]); x.set(Base_Color=t.outputs[0],Roughness=.8,Normal=x.bump(x.noise(x.co(),60,4),.25,.006),Subsurface_Weight=0.); m.append(x.m)
        s.o=mesh(name,V,F,m); uv=s.o.data.uv_layers.new(name='UVMap'); idx=np.zeros(len(s.o.data.loops),np.int32); s.o.data.loops.foreach_get('vertex_index',idx); uv.data.foreach_set('uv',np.array(U,np.float32)[idx].ravel()); md=s.o.modifiers.new('s','SOLIDIFY'); md.thickness=.012; md.offset=0; md.material_offset=1
        a=np.linspace(0,2*np.pi,25); rv,rf=tube([(math.cos(t)*.045,0,math.sin(t)*.045-.085) for t in a],.016,8); s.ring=mesh(name+'r',rv,rf,[plain(name+'rm',(.75,.62,.42),.35,.9)]); x=NT(name+'st'); x.set(Base_Color=col,Roughness=.85); s.sm_=x.m; s.str=[]
        for k in range(2): tv,tf=tube([(0,0,-.1*i) for i in range(14)],.017,7); s.str.append(mesh(name+'s',tv,tf,[x.m]))
        kv,kf=ballv((0,-.02,-.085),(.035,.035,.035),10,8); s.knot=mesh(name+'k',kv,kf,[x.m])
    def pose(s,M,anchors,bend=.0,twist=.0,sag=.08):
        """M: tag frame (origin top centre, printed side toward local -Y)"""
        z=s.V[:,2]/s.h; v=s.V.copy(); v[:,1]+=bend*z*z*.5+twist*v[:,0]*z; s.o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); s.o.data.update(); m=Matrix(M.tolist()); s.o.matrix_world=m; s.ring.matrix_world=m; s.knot.matrix_world=m; h=(M@np.array([0,-.012,-.085,1]))[:3]
        for o,a in zip(s.str,anchors): t=np.linspace(0,1,14)[:,None]; a=np.asarray(a,float); P=a*(1-t)+h*t+np.array([0,-.10,-sag])*(t*(1-t)*4); tv,_=tube(P,.017,7); o.data.vertices.foreach_set('co',tv.astype(np.float32).ravel()); o.data.update()
def stitches(ch,pts,nrmls,bone,mat,L=.075,r=.013,rows=None):
    """little hand stitches across a seam"""
    for i in range(len(pts)):
        p=pts[i]; n=nrmls[i]; a=pts[(i+1)%len(pts)]-pts[i-1]; a=nrm(a); c=nrm(np.cross(a,n)+a*.25); P=[p+c*L*t+n*(.018-.055*t*t*4*.25) for t in np.linspace(-.5,.5,5)]; v,f=tube(P,r,6); ch.ride(mesh('st',v,f,[mat]),bone)
def rest_attr(o,v): attr(o,'rest',v,True)
class Bear(Char):
    def __init__(s,fd=1.):
        super().__init__('bar'); B=s.bone; B('root',None,(0,0,0)); B('hips','root',(0,0,.35)); B('chest','hips',(0,.0,.75)); B('head','chest',(0,.02,1.42)); B('jaw','head',(0,-.35,1.7)); B('earL','head',(.52,.02,2.36)); B('earR','head',(-.52,.02,2.36))
        for n,q in(('L',1),('R',-1)): B('arm'+n,'chest',SH(q)); B('fore'+n,'chest',EL(q)); B('leg'+n,'hips',(q*.30,-.22,.25)); B('foot'+n,'leg'+n,(q*.40,-.98,.22))
        # ---- body
        pr=[('hips',ell((0,.02,.55),(.60,.52,.54))),('chest',ell((0,.0,1.02),(.47,.42,.46)))]
        for n,q in(('L',1),('R',-1)): pr+=[('arm'+n,cone(SH(q),EL(q),.205,.185)),('fore'+n,cone(EL(q),WR(q),.185,.205)),('leg'+n,cone((q*.30,-.22,.26),(q*.40,-1.00,.23),.265,.235)),('foot'+n,ell((q*.41,-1.10,.33),(.245,.17,.315)))]
        f=lambda p:__import__('functools').reduce(lambda a,b:smin(a,b,.09),[g(p) for _,g in pr]); v,fc,nr=polymesh(f,(-1.35,-1.45,-.15),(1.35,.7,1.65),.045); w=soft(pr,v,.045)
        sk=NT('barskin'); a=sk.attr('rest','Color'); sk.set(Base_Color=sk.mix(sk.attr('pale'),tuple(WHEAT*.62),tuple(CREAM*.7)),Roughness=.9); s.body=s.part('body',v,fc,nr,w,[sk.m]); attr(s.body['o'],'pale',np.zeros(len(v))); fm=hair_mat('barfur',.5,.55,1.22)
        pad=lambda p:np.maximum.reduce([1-sm(.70,.95,np.hypot((p[:,0]-q*.41)/.17,(p[:,2]-.30)/.235)+4*sm(-1.20,-1.13,p[:,1])) for q in(1,-1)])
        tum=lambda p:np.exp(-((p[:,0]/.33)**2+((p[:,2]-.70)/.36)**2)**2)*sm(-.05,-.3,p[:,1])*(np.abs(p[:,0])<.5)
        fl=lambda p,n:np.array([0,-.12,-1.])+np.stack([p[:,0]*.35,-.5*(p[:,1]<-.5),0*p[:,0]],1)
        fur(s,s.body,int(52000*fd),3,fm,lambda p:.082-.03*sm(-.95,-1.1,p[:,1]),lambda p,n:WHEAT*(1-tum(p)[:,None]*.75)+CREAM*tum(p)[:,None]*.75,fl,keep=lambda p,n:(1-pad(p))*(1-sm(1.34,1.42,p[:,2])*(np.hypot(p[:,0],p[:,1])<.33)),messy=.30,clump=.24,lift=1.15)
        pm=NT('pad'); r=pm.attr('rest','Color'); pm.set(Base_Color=pm.mix(pm.noise(None,30,4),(.42,.20,.11),(.55,.29,.17)),Roughness=.85,Sheen_Weight=.5,Normal=pm.bump(pm.noise(None,90,3),.4,.01)); thr=plain('thread',(.12,.045,.03),.8)
        for n,q in(('L',1),('R',-1)): 
            V=[];F=[]; nn=28; mm=8
            for j in range(mm+1):
                for i in range(nn): t=i/nn*2*math.pi; k=j/mm; V.append((q*.41+math.cos(t)*.165*k,-1.262-.012*(1-k*k)+.045*k*k+abs(math.sin(t))*.01*k,.315+math.sin(t)*.225*k))
            for j in range(mm): F+=[(j*nn+i,j*nn+(i+1)%nn,(j+1)*nn+(i+1)%nn,(j+1)*nn+i) for i in range(nn)]
            s.ride(mesh('pad',V,F,[pm.m]),'foot'+n); T=[t*2*math.pi/22 for t in range(22)]; stitches(s,[np.array([q*.41+math.cos(t)*.165,-1.225,.315+math.sin(t)*.225]) for t in T],[np.array([0,-1.,0])]*22,'foot'+n,thr,.055,.009)
        # ---- head
        f,earL=head_sdf(); v,fc,nr=polymesh(f,(-.95,-1.08,1.22),(1.0,.78,2.92),.0185); d=earL(v); w={'head':np.ones(len(v)),'earL':2.5*np.exp(-np.clip(d,0,None)/.03)*sm(2.30,2.45,v[:,2])*sm(.40,.5,v[:,0])}
        x,y,z=v.T; inn=(np.abs(z-mz(x))<.030)&(np.abs(x)<MW+.012)&(y>-.985)&(y<-.55)&(y>-.93+.55*x*x); hs=NT('barhead'); hs.set(Base_Color=hs.mix(hs.attr('inner'),hs.mix(hs.attr('pale'),tuple(WHEAT*.62),tuple(CREAM*.72)),(.16,.020,.018)),Roughness=hs.math('SUBTRACT',.9,hs.math('MULTIPLY',hs.attr('inner'),.5)))
        s.head=s.part('head',v,fc,nr,w,[hs.m],mouth_disp); mzl=lambda p:np.exp(-((p[:,0]/.35)**2+((p[:,2]-1.69)/.25)**2)**3)*sm(-.52,-.62,p[:,1]); pal=mzl(v); attr(s.head['o'],'pale',np.clip(pal+(np.hypot(x-.62,z-2.52)<.19)*(y<-.02),0,1)); attr(s.head['o'],'inner',inn.astype(float))
        def eyed(p): return np.minimum(*[np.linalg.norm(p-EC(q),axis=1) for q in(1,-1)])
        dish=lambda p:(np.hypot(p[:,0]-.62,p[:,2]-2.52)<.18)*(p[:,1]<-.03)*(p[:,2]>2.3)
        nose=lambda p:np.exp(-((p[:,0]/.135)**2+((p[:,2]-1.835)/.085)**2)**3)*(p[:,1]<-.8)
        lipd=lambda p:np.where(p[:,1]<-.6,np.abs(p[:,2]-mz(p[:,0]))+np.clip(np.abs(p[:,0])-MW,0,1),1.)
        keep=lambda p,n:sm(ER*1.10,ER*1.22,eyed(p))*(nose(p)<.5)*sm(.016,.034,lipd(p))*(1-((np.abs(p[:,2]-mz(p[:,0]))<.03)&(np.abs(p[:,0])<MW)&(p[:,1]>-.93)&(p[:,1]<-.55)))*(1-sm(1.45,1.36,p[:,2])*(np.hypot(p[:,0],p[:,1])<.4))
        ln=lambda p:(.088-.052*mzl(p)-.03*dish(p))*(.42+.58*sm(ER*1.15,ER*1.9,eyed(p)))*(.45+.55*sm(.02,.14,lipd(p)))
        blu=lambda p:np.exp(-((np.abs(p[:,0])-.47)/.13)**2-((p[:,2]-1.76)/.10)**2)*(p[:,1]<-.3)
        def fl(p,n): c=np.array([0,-.80,1.84]); q=nrm(p-c)+np.array([0,.35,0.]); q[:,2]-=.12; b=(p[:,2]<1.72)&(p[:,1]<-.6); q[b]+=np.array([0,.3,-.5]); return q
        fur(s,s.head,int(78000*fd),5,fm,ln,lambda p,n:(WHEAT*(1-np.clip(mzl(p)+dish(p)*.8,0,1)[:,None])+CREAM*np.clip(mzl(p)+dish(p)*.8,0,1)[:,None])*(1-blu(p)[:,None]*np.array([.0,.42,.35])),fl,keep,messy=.22,clump=.28)
        s.blu=blu
        # gingham ear, sewn on by hand
        g=NT('gingham'); r=g.n('ShaderNodeSeparateXYZ'); g.l(g.attr('rest','Color'),r.inputs[0]); w1=lambda c:g.math('GREATER_THAN',g.math('FRACT',g.math('MULTIPLY',c,9.5)),.5); a,b=w1(r.outputs[0]),w1(r.outputs[2]); k=g.math('MULTIPLY',g.math('ADD',a,b),.5); fine=g.math('MULTIPLY',g.math('SINE',g.math('MULTIPLY',r.outputs[0],420.)),g.math('SINE',g.math('MULTIPLY',r.outputs[2],420.)))
        g.set(Base_Color=g.ramp(k,[(0,(.90,.84,.74)),(.5,(.72,.20,.17)),(1.,(.42,.022,.03))],'CONSTANT'),Roughness=.9,Sheen_Weight=.35,Normal=g.bump(fine,.35,.008)); er=g.m
        ear=ell((-.60,.02,2.50),(.30,.125,.30),rot('y',-18)); dish2=ell((-.62,-.17,2.52),(.19,.10,.19),rot('y',-18)); v,fc,nr=polymesh(lambda p:smax(ear(p),-dish2(p),.07),(-1.0,-.25,2.1),(-.2,.3,2.9),.022); s.ear=s.part('earR',v,fc,nr,{'earR':np.ones(len(v))},[er]); rest_attr(s.ear['o'],v)
        red=plain('redthread',(.45,.015,.02),.7); c=np.array([-.63,0,.77])
        for t in np.linspace(.04,.96,8): m=np.array([-.80+.39*t,-.085-.055*math.sin(math.pi*t),2.315+.315*t]); P=[m+c*L_+np.array([0,-.035*math.cos(L_/.075*math.pi/2)+.02,0]) for L_ in np.linspace(-.075,.075,6)]; tv,tf=tube(P,.0125,6); s.ride(mesh('st',tv,tf,[red]),'earR')
        # nose, seam, tongue
        nz=NT('nose'); nz.set(Base_Color=(.045,.018,.012),Roughness=.32,Coat_Weight=.6,Coat_Roughness=.12,Normal=nz.bump(nz.noise(nz.co(),70,3),.25,.01)); v,f=ballv((0,0,0),1,32,22); v=v*np.array([.128,.075,.082]); v[:,0]*=1-.34*sm(.03,-.07,v[:,2]); v+=np.array([0,-.945,1.835]); s.ride(mesh('nose',v,f,[nz.m]),'head')
        P=[(0,-.965+.012*t+.02*t*t,1.765-.125*t) for t in np.linspace(0,1,8)]; v,f=tube(P,.0085,6); s.ride(mesh('phil',v,f,[plain('philm',(.07,.028,.018),.6)]),'head')
        tg=NT('tongue'); tg.set(Base_Color=(.66,.17,.16),Roughness=.38,Subsurface_Weight=.2,Subsurface_Scale=.05); v,f=ballv((0,0,0),(.115,.15,.045),24,14); s.tongue=mesh('tongue',v,f,[tg.m])
        # eyes, lids, brows
        em=eye_mat('bareye',(.11,.040,.012),(.40,.165,.045),.47,.86); lm=plain('barlid',tuple(WHEAT*.55),.9); s.E=[Eye(s,'head',EC(q),ER,em,lm,fm,WHEAT*.93,q,lash=.0,seed=11+q,yaw=q*9) for q in(1,-1)]
        s.brows=[]; s.by=browtab(ff if 'ff' in dir() else head_sdf()[0],.315,2.25,2.72)
        for q in(1,-1):
            rng=np.random.default_rng(20+q); n=300; t=rng.random(n)*2-1; H=[]
            for i in range(n): x=t[i]*.115; z=.030*(1-t[i]**2)+rng.normal()*.011*(1-.6*abs(t[i])); y=.10*x*x/.02*.12; d=nrm(np.array([q*.9 if True else 0,-.30,.38+rng.normal()*.3])); H.append([np.array([x,y,z])+d*.060*k+np.array([0,-.02*k,-.02*k*k]) for k in(0,.33,.66,1.)])
            cv=s.E[0].curve(np.array(H),np.tile(COCOA*1.7,(n,1))*(.7+.6*rng.random(n))[:,None],fm,.0052,None); s.brows.append((cv,q))

    def pose(s,pose,prm,push=None):
        s.solve(pose); s.update(prm,push); o=prm.get('open',0); s.tongue.matrix_world=Matrix((s.M['head']@T4(rot('x',-8-10*o),(0,-.735,1.535-.150*o))).tolist()); s.tongue.hide_render=bool(o<.12)
        L=prm['lids']
        for i,e in enumerate(s.E): gx,gy=prm['gaze'][i]; e.update(gx,gy,*L[i])
        for (o_,q),b in zip(s.brows,prm['brows']): up,ang=b; o_.matrix_world=Matrix((s.M['head']@T4(rot('z',q*20)@rot('x',-np.interp(2.375+up,s.by[0],s.by[2]))@rot('y',q*ang),(q*.315,np.interp(2.375+up,*s.by[:2])-.050,2.375+up))).tolist())
