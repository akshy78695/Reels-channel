"""Nana: a big old lavender elephant with flowered ears, a crocheted shawl and a tag that says SHE GREW UP."""
from toy import *
from functools import reduce
LAV=np.array([.47,.385,.60]); PINK=np.array([.80,.42,.42])
EC=lambda s:np.array([s*.52,-.665,3.47]); ER=.290; MZ=2.800; MW=.40
def mz(x): return MZ+.62*x*x
TR=np.array([(0,-.62,3.30),(0,-1.02,3.25),(0,-1.32,3.06),(0,-1.47,2.76),(0,-1.53,2.42),(0,-1.55,2.07),(0,-1.56,1.72),(0,-1.57,1.37),(0,-1.58,1.02),(0,-1.59,.67),(0,-1.60,.32),(0,-1.61,.0)]); TRR=np.linspace(.385,.180,12)**1.0
def spline(P,n):
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; c=CubicSpline(s,P); f=c(np.linspace(0,s[-1],400)); q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]; t=np.linspace(0,q[-1],n); return np.stack([np.interp(t,q,f[:,i]) for i in range(3)],1),q[-1]
def frames(P,side):
    T=nrm(np.gradient(P,axis=0)); u=np.asarray(side,float); R=[]
    for t in T: u=u-t*(u@t); u=u/np.linalg.norm(u); R.append(np.stack([u,np.cross(t,u),t],1))
    return np.array(R)
SH=lambda s:np.array([s*.74,-.10,2.06]); EL=lambda s:np.array([s*1.14,-.36,1.52]); WR=lambda s:np.array([s*1.16,-.78,1.06])
class Nana(Char):
    def __init__(s,fd=1.):
        super().__init__('nan'); B=s.bone; B('root',None,(0,0,0)); B('hips','root',(0,0,.6)); B('chest','hips',(0,.05,1.35)); B('head','chest',(0,.05,2.55)); 
        for n,q in(('L',1),('R',-1)): B('ear'+n,'head',(q*.86,.05,3.55)); B('eartip'+n,'ear'+n,(q*1.45,.05,3.45)); B('arm'+n,'chest',SH(q)); B('fore'+n,'chest',EL(q)); B('leg'+n,'hips',(q*.5,-.5,.45))
        pr=[('hips',ell((0,.05,1.0),(1.06,.92,1.02))),('chest',ell((0,.03,1.78),(.84,.74,.78))),('chest',ell((0,.03,2.38),(.55,.5,.4)))]
        for n,q in(('L',1),('R',-1)): pr+=[('arm'+n,cone(SH(q),EL(q),.33,.30)),('fore'+n,cone(EL(q),WR(q),.30,.315)),('leg'+n,cone((q*.52,-.5,.46),(q*.66,-1.42,.44),.46,.44))]
        def body(p):
            d=reduce(lambda a,b:smin(a,b,.14),[g(p) for _,g in pr]); 
            for q in(1,-1): d=smax(d,-(p[...,1]+1.60+.10*((p[...,0]-q*.66)**2+(p[...,2]-.44)**2)),.10)
            return d
        fm=hair_mat('nanfur',.55,.72,1.18)
        v,fc,nr=polymesh(body,(-1.7,-1.95,-.15),(1.7,1.1,2.95),.065); w=soft(pr,v,.06); sk=NT('nanskin'); sk.set(Base_Color=tuple(LAV*.7),Roughness=.95,Sheen_Weight=.4); s.body=s.part('body',v,fc,nr,w,[sk.m]); s.bodyf=body
        fl=lambda p,n:np.array([0,-.1,-1.])+np.stack([p[:,0]*.2,0*p[:,0],0*p[:,0]],1)
        shz=lambda p:1.50+.42*np.abs(p[...,0])**1.2-.10*np.cos(np.arctan2(p[...,0],-p[...,1]+.4)*9)*.25
        zone=lambda p:np.maximum(shz(p)-p[...,2],np.maximum(p[...,2]-2.62,-(p[...,2]-1.35)))
        fur(s,s.body,int(60000*fd),3,fm,lambda p:np.full(len(p),.046),lambda p,n:np.tile(LAV,(len(p),1)),fl,keep=lambda p,n:(zone(p)>-.03)*(p[:,2]<2.7)*(p[:,1]>-1.555),rad=.0046,st=3,messy=.30,clump=.12)
        # flat soles
        pm=NT('npad'); pm.set(Base_Color=pm.mix(pm.noise(None,30,4),(.50,.22,.24),(.62,.31,.32)),Roughness=.9,Sheen_Weight=.4); thr=plain('nthread',(.16,.08,.17),.8)
        for n,q in(('L',1),('R',-1)):
            V=[(q*.66,-1.612,.44)]; nn=36
            for r in(.5,.9,1.): V+=[(q*.66+math.cos(t*2*math.pi/nn)*.335*r,-1.612+(.02 if r==1 else 0),.44+math.sin(t*2*math.pi/nn)*.335*r) for t in range(nn)]
            F=[(0,1+(i+1)%nn,1+i) for i in range(nn)]+[(1+j*nn+i,1+j*nn+(i+1)%nn,1+(j+1)*nn+(i+1)%nn,1+(j+1)*nn+i) for j in range(2) for i in range(nn)]; s.ride(mesh('npad',V,F,[pm.m]),'leg'+n)
            for k in range(26): t=k*2*math.pi/26; c=np.array([math.cos(t),0,math.sin(t)]); P=[np.array([q*.66,-1.60-.03*math.sin(math.pi*u),.44])+c*(.295+.09*u) for u in np.linspace(0,1,5)]; tv,tf=tube(P,.011,5); s.ride(mesh('st',tv,tf,[thr]),'leg'+n)
        # shawl
        kn=NT('knit'); r=kn.n('ShaderNodeSeparateXYZ'); kn.l(kn.attr('rest','Color'),r.inputs[0]); an=kn.math('ARCTAN2',r.outputs[0],kn.math('SUBTRACT',.2,r.outputs[1])); u=kn.math('MULTIPLY',an,30.); z=kn.math('MULTIPLY',r.outputs[2],46.); zz=kn.math('ADD',z,kn.math('MULTIPLY',kn.math('ABSOLUTE',kn.math('SINE',u)),2.2)); h=kn.math('MULTIPLY',kn.math('ABSOLUTE',kn.math('SINE',u)),kn.math('ABSOLUTE',kn.math('SINE',zz))); row=kn.math('GREATER_THAN',kn.math('FRACT',kn.math('MULTIPLY',r.outputs[2],3.2)),.72)
        base=kn.mix(row,(.045,.30,.29),(.80,.66,.44)); kn.set(Base_Color=kn.mix(kn.math('MULTIPLY',kn.math('SUBTRACT',1.,h,clamp=True),.55),base,(.012,.06,.07)),Roughness=.9,Sheen_Weight=.6,Normal=kn.bump(h,.9,.03))
        shf=lambda p:smax(np.abs(body(p)-.075)-.045,zone(p),.03); v,fc,nr=polymesh(shf,(-1.7,-1.4,1.2),(1.7,1.2,2.75),.045); w=soft(pr,v,.06); s.shawl=s.part('shawl',v,fc,nr,w,[kn.m]); rest_attr(s.shawl['o'],v)
        k=lambda p,n:(np.abs(shz(p)-p[:,2])<.035)*(n[:,2]<-.1)*1.; P=s.shawl; fur(s,P,int(60000),9,fm,lambda p:np.full(len(p),.20),lambda p,n:np.tile([.09,.45,.43],(len(p),1)),lambda p,n:np.array([0,-.05,-1.]),keep=lambda p,n:k(p,n)*.10,rad=.012,st=4,messy=.10,clump=1.,lift=.05)
        # head with trunk and ears in one skin
        pts,L=spline(TR,26); rad=np.interp(np.linspace(0,1,26),np.linspace(0,1,12),TRR); s.tr0=pts; s.trL=L; seg=[cone(pts[i],pts[i+1],rad[i],rad[i+1]) for i in range(25)]
        trunk=lambda p:reduce(lambda a,b:np.minimum(a,b),[g(p) for g in seg]); skull=ell((0,-.06,3.42),(1.02,.88,.90)); lob=[ell((q*.34,-.14,3.92),(.52,.54,.44)) for q in(1,-1)]; chk=[ell((q*.50,-.52,3.02),(.44,.40,.36)) for q in(1,-1)]; chin=ell((0,-.70,2.64),(.40,.34,.215)); brow=[ell((q*.48,-.62,3.74),(.36,.24,.16)) for q in(1,-1)]
        ears=[ell((q*1.52,.14,3.38),(.86,.115,.98),rot('z',q*16)@rot('y',q*8)) for q in(1,-1)]
        def head(p):
            d=skull(p)
            for g in lob+chk+brow: d=smin(d,g(p),.22)
            d=smin(d,chin(p),.12); d=smin(d,trunk(p),.13)
            for g in ears: d=smin(d,g(p),.10)
            for q in(1,-1): d=smax(d,-(np.linalg.norm(p-EC(q),axis=-1)-ER*1.10),.035)
            x,y,z=p[...,0],p[...,1],p[...,2]; sh=np.maximum(np.maximum(np.maximum(np.abs(z-mz(x))-.021,np.abs(x)-MW),y+.55),-(y+1.12)); return smax(d,-sh,.015)
        s.headf=head; v,fc,nr=polymesh(head,(-2.55,-2.0,-.3),(2.55,1.05,4.55),.036); x,y,z=v.T; dt=trunk(v); ds=np.minimum(skull(v),np.minimum(chk[0](v),chk[1](v)))
        from scipy.spatial import cKDTree
        fine=np.stack([np.interp(np.linspace(0,1,400),np.linspace(0,1,26),pts[:,i]) for i in range(3)],1); u=cKDTree(fine).query(v)[1]/399.; s.NB=16; on=sm(.05,.0,np.where(y<-.75,dt,1.))*sm(.035,.17,u); 
        w={'head':1-on}
        for i in range(s.NB): w[f't{i}']=on*np.clip(1-np.abs(u*(s.NB-1)-i),0,1)
        for n,q in(('L',1),('R',-1)): e=sm(.98,1.28,x*q)*(y>-.6); tp=sm(1.35,1.95,x*q)*e; w['ear'+n]=e*(1-tp); w['eartip'+n]=tp; w['head']=w['head']*(1-e)
        lin=lambda p:np.maximum(*[(np.hypot((p[:,0]-q*1.58)/.62,(p[:,2]-3.36)/.74)<1)*(p[:,0]*q>.9)*(((p-np.array([q*1.52,.14,3.38]))@(rot('z',q*16)[:,1]))<-.02) for q in(1,-1)]).astype(float)
        inn=(np.abs(z-mz(x))<.045)&(np.abs(x)<MW+.02)&(y>-1.02+.5*x*x)&(y<-.5); hs=NT('nanhead'); vo=hs.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=7.; hs.l(hs.attr('rest','Color'),vo.inputs['Vector']); fw=hs.ramp(vo.outputs['Distance'],[(.0,(.95,.80,.35)),(.10,(.95,.80,.35)),(.13,(.92,.86,.78)),(.30,(.86,.30,.36)),(.36,(.80,.45,.46))],'CONSTANT'); wr=hs.math('MULTIPLY',hs.attr('onT'),hs.math('POWER',hs.math('ABSOLUTE',hs.math('SINE',hs.math('MULTIPLY',hs.attr('ts'),62.))),14.))
        c=hs.mix(hs.attr('lin'),tuple(LAV*.7),fw); c=hs.mix(hs.math('MULTIPLY',wr,.5),c,tuple(LAV*.25)); hs.set(Base_Color=hs.mix(hs.attr('inner'),c,(.17,.022,.022)),Roughness=.92,Sheen_Weight=.3)
        s.head=s.part('head',v,fc,nr,w,[hs.m],s.mouth); o=s.head['o']; rest_attr(o,v); attr(o,'lin',lin(v)); attr(o,'inner',inn.astype(float)); attr(o,'onT',on); attr(o,'ts',u); tree=cKDTree(fine)
        eyed=lambda p:np.minimum(*[np.linalg.norm(p-EC(q),axis=1) for q in(1,-1)]); lipd=lambda p:np.where((p[:,1]<-.55)&(p[:,1]>-1.12),np.abs(p[:,2]-mz(p[:,0]))+np.clip(np.abs(p[:,0])-MW,0,1),1.)
        def col(p,n):
            c=np.tile(LAV,(len(p),1)); b=np.exp(-((np.abs(p[:,0])-.66)/.17)**2-((p[:,2]-3.06)/.13)**2)*(p[:,1]<-.4); c=c*(1-b[:,None]*np.array([0,.35,.35]))+b[:,None]*np.array([.14,0,0]); u=tree.query(p)[1]/399.; on=(trunk(p)<.03)&(p[:,1]<-.95); k=on*np.abs(np.sin(u*62))**14*.45; return c*(1-k[:,None])
        def fl2(p,n): q=nrm(p-np.array([0,-1.2,3.35]))+np.array([0,.3,0]); on=(trunk(p)<.03)&(p[:,1]<-.95); q[on]=np.array([0,-.05,-1.]); q[:,2]-=.35; return q
        fur(s,s.head,int(150000*fd),5,fm,lambda p:.044*(.5+.5*sm(ER*1.1,ER*1.6,eyed(p)))*(.6+.4*sm(.03,.12,lipd(p))),col,fl2,keep=lambda p,n:sm(ER*1.10,ER*1.2,eyed(p))*(1-lin(p))*sm(.024,.042,lipd(p))*(1-((np.abs(p[:,2]-mz(p[:,0]))<.05)&(np.abs(p[:,0])<MW)&(p[:,1]>-1.0+.5*p[:,0]**2)&(p[:,1]<-.5))),rad=.0046,st=3,messy=.30,clump=.12)
        # a little top-knot
        P=s.head; fur(s,P,9000,8,fm,lambda p:np.full(len(p),.34),lambda p,n:np.tile([.62,.56,.68],(len(p),1)),lambda p,n:np.stack([p[:,0]*1.2,-.25+0*p[:,0],.6+0*p[:,0]],1),keep=lambda p,n:np.exp(-(np.hypot(p[:,0],p[:,1]+.15)/.17)**2)*(p[:,2]>4.0),rad=.006,st=5,messy=.35,clump=.5,lift=1.1)
        tg=NT('ntongue'); tg.set(Base_Color=(.66,.17,.18),Roughness=.4); v,f=ballv((0,0,0),(.24,.24,.07),24,14); s.tongue=mesh('ntongue',v,f,[tg.m])
        # nostrils
        em=eye_mat('naneye',(.045,.105,.13),(.22,.42,.46),.44,.88); lm=plain('nanlid',tuple(LAV*.62),.95); s.E=[Eye(s,'head',EC(q),ER,em,lm,fm,LAV*np.array([1.02,.86,.98]),q,lash=.42,seed=31+q,yaw=q*17,flen=.035,lashcol=(.05,.03,.05)) for q in(1,-1)]; s.brows=[]
        for q in(1,-1):
            rng=np.random.default_rng(40+q); n=360; t=rng.random(n)*2-1; H=[]
            for i in range(n): x=t[i]*.165; z=.045*(1-t[i]**2)+rng.normal()*.014*(1-.6*abs(t[i])); d=nrm(np.array([q*.9,-.3,.30+rng.normal()*.3])); H.append([np.array([x,.35*x*x,z])+d*.075*k+np.array([0,-.02*k,-.02*k*k]) for k in(0,.33,.66,1.)])
            s.brows.append((s.E[0].curve(np.array(H),np.tile([.36,.29,.42],(n,1))*(.7+.6*rng.random(n))[:,None],fm,.0058,None),q))
    def mouth(s,v,prm):
        x,y,z=v.T; o=prm.get('open',0); sml=prm.get('smile',0); q=mz(x); fr=sm(-.30,-.62,y)*sm(-1.22,-1.10,y); below=(z<q)&(z>2.2); tap=np.sqrt(np.clip(1-(x/(MW*1.02))**2,0,1)); dist=np.clip((q-z)/.16,0,1); g=sm(2.30,2.55,z)*fr; k=np.where(below,g*(tap*(1-dist)+dist*np.exp(-(x/.50)**4)),0.); d=np.zeros_like(v); d[:,2]-=k*o*.33; d[:,1]+=k*o*.08
        c=np.exp(-((np.abs(x)-.40)/.18)**2-((z-2.90)/.18)**2)*fr; d[:,2]+=c*sml*.09; d[:,0]+=np.sign(x)*c*sml*.05; ck=np.exp(-((np.abs(x)-.60)/.26)**2-((z-3.12)/.20)**2)*sm(-.2,-.5,y)*sm(-1.1,-.95,y); d[:,2]+=ck*sml*.06; d[:,1]-=ck*sml*.03; return d
    def trunkpose(s,P,side=(1,0,0)):
        """P: world points of the trunk line, starting where it leaves the face"""
        r,_=spline(s.tr0,s.NB); q,_=spline(P,s.NB); A=frames(r,(1,0,0)); H=s.M['head'][:3,:3]; B=frames(q,H@np.array(side,float)); s.tline=q
        for i in range(s.NB): M=np.eye(4); M[:3,:3]=B[i]@A[i].T; M[:3,3]=q[i]-M[:3,:3]@r[i]; s.M[f't{i}']=M
        s.M['t0']=s.M['head']
    def trunkrad(s): return np.interp(np.linspace(0,1,s.NB),np.linspace(0,1,12),TRR)
    def pose(s,pose,prm,trunk,push=None):
        s.solve(pose); s.trunkpose(trunk(s) if callable(trunk) else trunk); s.update(prm,push); o=prm.get('open',0); s.tongue.matrix_world=Matrix((s.M['head']@T4(rot('x',-6-8*o),(0,-.76,2.70-.20*o))).tolist()); s.tongue.hide_render=bool(o<.12)
        for i,e in enumerate(s.E): e.update(*prm['gaze'][i],*prm['lids'][i])
        for (o_,q),(up,ang) in zip(s.brows,prm['brows']): o_.matrix_world=Matrix((s.M['head']@T4(rot('z',q*24)@rot('y',q*ang),(q*.50,-.835+.2*max(0,up),3.835+up))).tolist())
def rest_attr(o,v): attr(o,'rest',v,True)
def hang(n):
    """trunk hanging in front of her, in world space"""
    H=n.M['head']; return np.array([(H@np.append(p,1))[:3] for p in TR[:4]]+[(H@np.append(p,1))[:3]+np.array([0,-.12*i,0.12*i]) for i,p in enumerate(TR[4:10])])
