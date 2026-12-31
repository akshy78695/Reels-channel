"""Chomp: a long-necked corduroy dinosaur with three legs, a patch where the fourth was, and no illusions."""
from toy import *
from functools import reduce
from bear import stitches
from scipy.spatial import cKDTree
MOSS=np.array([.215,.34,.115]); CRM=np.array([.80,.66,.42]); MUST=(.80,.40,.045)
EC=lambda s:np.array([s*.215,-1.545,2.830]); ER=.205; ZM=2.475
NK=np.array([(0,-.42,1.15),(0,-.62,1.45),(0,-.78,1.75),(0,-.92,2.05),(0,-1.06,2.34),(0,-1.22,2.60)]); NR=np.array([.44,.36,.305,.275,.27,.29])
def spline(P,n):
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; f=CubicSpline(s,P)(np.linspace(0,s[-1],300)); q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,q[-1],n),q,f[:,i]) for i in range(3)],1)
def frames(P,side):
    T=nrm(np.gradient(P,axis=0)); u=np.asarray(side,float); R=[]
    for t in T: u=u-t*(u@t); u=u/np.linalg.norm(u); R.append(np.stack([u,np.cross(t,u),t],1))
    return np.array(R)
class Chomp(Char):
    NB=10
    def __init__(s,fd=1.):
        super().__init__('cho'); B=s.bone; B('root',None,(0,0,0)); B('body','root',(0,.3,.5)); B('tail','body',(0,1.2,.9))
        NC=dict(dist=1); pts=spline(NK,26); rad=np.interp(np.linspace(0,1,26),np.linspace(0,1,6),NR); s.n0=pts
        belly=ell((0,.38,.98),(.60,.98,.60)); hump=ell((0,.45,1.32),(.44,.70,.40)); legs=[cone((q*.36,y,.66),(q*.43,y-.05,.16),.265,.235) for q,y in((1,-.26),(-1,-.26),(1,1.00))]; stump=ell((-.42,1.00,.74),(.24,.28,.26)); tl=[cone((0,1.15,1.02),(0,1.75,.74),.38,.24),cone((0,1.75,.74),(.10,2.45,.40),.24,.09)]
        seg=[cone(pts[i],pts[i+1],rad[i],rad[i+1]) for i in range(25)]; neck=lambda p:reduce(np.minimum,[g(p) for g in seg])
        skull=ell((0,-1.40,2.70),(.355,.44,.31)); snout=ell((0,-1.80,2.60),(.315,.40,.235)); domes=[ell((q*.205,-1.47,2.84),(.215,.21,.215)) for q in(1,-1)]
        def body(p):
            d=smin(belly(p),hump(p),.2)
            for g in legs: d=smin(d,g(p),.12)
            d=smin(d,stump(p),.10)
            for g in tl: d=smin(d,g(p),.14)
            d=smin(d,neck(p),.14); k=smin(skull(p),snout(p),.13)
            for g in domes: k=smin(k,g(p),.06)
            d=smin(d,k,.09)
            for q in(1,-1): d=smax(d,-(np.linalg.norm(p-EC(q),axis=-1)-ER*1.09),.03)
            # flat feet, and the mouth cut
            d=smax(d,-(p[...,2]-.0),.05); x,y,z=p[...,0],p[...,1],p[...,2]; cut=np.maximum(z-(ZM+.10*x*x+.05*(y+1.6)),y+1.50); return smax(d,-cut,.025)
        s.bf=body; v,f,n=polymesh(body,(-.85,-2.35,-.1),(.85,2.7,3.15),.034); u=cKDTree(spline(NK,400)).query(v)[1]/399.; dn=neck(v); isneck=(v[:,1]<.1)&(v[:,2]>1.05); on=sm(.05,.22,u)*isneck; hd=sm(.80,.98,u)*isneck
        w={'body':1-on}
        for i in range(s.NB): w[f'n{i}']=on*(1-hd)*np.clip(1-np.abs(u*(s.NB-1)-i),0,1)
        w['head']=on*hd; tw=sm(1.25,1.9,v[:,1]); w['tail']=tw; w['body']=w['body']*(1-tw)
        x,y,z=v.T; pale=np.clip(sm(.40,.15,np.abs(x))*sm(-.15,-.55,n[:,1]+n[:,2]*.7)*isneck*(y>-1.45)+sm(-.35,-.75,n[:,2])*(z<1.0)*(z>.25),0,1); inner=((n[:,2]<-.6)&(y<-1.50)&(np.abs(z-(ZM+.10*x*x+.05*(y+1.6)))<.05))*1.
        cm=NT('cord'); r=cm.n('ShaderNodeSeparateXYZ'); cm.l(cm.attr('rest','Color'),r.inputs[0]); lat=cm.attr('lat'); wl=cm.math('ABSOLUTE',cm.math('SINE',cm.math('MULTIPLY',lat,40.))); th=cm.noise(cm.attr('rest','Color'),55,3); h=cm.math('MULTIPLY_ADD',th,.25,cm.math('POWER',wl,.6)); wear=cm.noise(cm.attr('rest','Color'),3.2,4)
        g=cm.mix(cm.math('POWER',wl,.7),tuple(MOSS*.42),tuple(MOSS*1.12)); g=cm.mix(cm.ramp(wear,[(.52,(0,0,0)),(.70,(1,1,1))]),g,tuple(MOSS*1.5+.05)); cr=cm.mix(cm.noise(cm.attr('rest','Color'),40,3),tuple(CRM*.8),tuple(CRM)); c=cm.mix(cm.attr('pale'),g,cr); c=cm.mix(cm.attr('inner'),c,(.33,.035,.035))
        cm.set(Base_Color=c,Roughness=.95,Sheen_Weight=.55,Sheen_Roughness=.4,Normal=cm.bump(h,.75,.022)); s.body=s.part('body',v,f,n,w,[cm.m]); o=s.body['o']; attr(o,'rest',v,True); attr(o,'pale',pale); attr(o,'inner',inner)
        # wales run along the body: use the angle round the spine
        cz=np.where(isneck,0,1.0); cen=spline(NK,400)[cKDTree(spline(NK,400)).query(v)[1]]; an=np.where(isneck,np.arctan2(x,(y-cen[:,1])*.85+(cen[:,2]-z)*-.5),np.arctan2(x,z-.95)); attr(o,'lat',x*1.0+.12*np.sin(an)*0+ (.55*(z-1)*(np.abs(n[:,0])>.6)))
        fm=hair_mat('chofuz',.7,.7,1.15); s.fm=fm; fur(s,s.body,int(70000*fd),4,fm,lambda p:np.full(len(p),.026),lambda p,nn:np.tile(MOSS*1.25,(len(p),1)),lambda p,nn:np.array([0,.4,-.8]),keep=lambda p,nn:(np.minimum(*[np.linalg.norm(p-EC(q),axis=1) for q in(1,-1)])>ER*1.12)*(1-((p[:,2]<ZM+.03)&(p[:,1]<-1.45)))*.8,rad=.0032,st=2,messy=.6,clump=.0,lift=1.3)
        # jaw: a felt-lined half, hinged like a puppet's
        B('head','body',(0,-1.22,2.60)); B('jaw','head',(0,-1.44,2.47))
        jf=lambda p:smax(smin(ell((0,-1.78,2.475),(.275,.385,.20))(p),ell((0,-1.42,2.48),(.22,.25,.20))(p),.08),(p[...,2]-(ZM-.012+.10*p[...,0]**2+.05*(p[...,1]+1.6))),.022); v,f,n=polymesh(jf,(-.4,-2.3,2.1),(.4,-1.0,2.6),.02); s.jaw=s.part('jaw',v,f,n,{'jaw':np.ones(len(v))},[cm.m]); o=s.jaw['o']; attr(o,'rest',v,True); attr(o,'pale',np.clip(sm(-.2,-.6,n[:,2]),0,1)); attr(o,'inner',(n[:,2]>.7)*1.); attr(o,'lat',v[:,0]); fur(s,s.jaw,int(7000*fd),6,fm,lambda p:np.full(len(p),.024),lambda p,nn:np.tile(MOSS*1.25,(len(p),1)),lambda p,nn:np.array([0,.4,-.8]),keep=lambda p,nn:(nn[:,2]<.4)*(nn[:,2]>-.45)*1.,rad=.0032,st=2,messy=.6,clump=.0,lift=1.3)
        felt=NT('chofelt'); felt.set(Base_Color=felt.mix(felt.noise(None,60,4),(.72,.33,.03),(.86,.47,.07)),Roughness=.95,Sheen_Weight=.5,Normal=felt.bump(felt.noise(None,120,3),.4,.008)); red=NT('chotong'); red.set(Base_Color=(.62,.13,.13),Roughness=.8,Sheen_Weight=.4)
        v,f=ballv((0,-1.80,2.465),(.15,.27,.035),20,12); s.ride(mesh('tg',v,f,[red.m]),'jaw')
        # felt spikes down the back
        def spike(base,up,fwd,h,wd,bone):
            up=nrm(np.array(up,float)); fwd=nrm(np.array(fwd,float)); sd=np.cross(up,fwd); b=np.array(base,float)-up*.05; prof=[(-1,0),(-.72,.42),(-.30,.80),(0,1.),(.30,.80),(.72,.42),(1,0)]; V=[b+fwd*a*wd+up*k*h+sd*q*.030*(1.1-k) for q in(1,-1) for a,k in prof]; m=len(prof); F=[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,i+m,(i+1)%m+m,(i+1)%m) for i in range(m)]; o=mesh('spk',V,F,[felt.m]); md=o.modifiers.new('b','BEVEL'); md.width=.012; md.segments=2; s.ride(o,bone)
        T=nrm(np.gradient(pts,axis=0))
        for k,i in enumerate((5,9,13,17,21)): bk=np.cross(T[i],[1,0,0]); bk=bk if bk[1]>0 else -bk; b=int(round(i/25*(s.NB-1))); spike(pts[i]+bk*rad[i],bk,T[i],.17,.125,f'n{b}')
        spike((0,-1.18,2.97),(0,.25,1),(0,1,-.25),.17,.12,'head')
        for y,h in((-.02,.17),(.32,.22),(.68,.23),(1.02,.20)): zz=np.linspace(2.2,.9,600); d=body(np.stack([0*zz,0*zz+y,zz],1)); z0=zz[np.argmax(d<0)]; spike((0,y,z0),(0,.05+.25*(y-.4),1),(0,1,0),h,.155,'body')
        for y,z0,h in((1.52,1.16,.15),(1.90,.90,.12)): spike((0,y,z0-.02),(0,.45,.9),(0,.9,-.45),h,.11,'tail')
        # the patch where a leg was, sewn by hand
        pc=np.array([-.62,1.02,.70]); pm=NT('chopatch'); q=pm.n('ShaderNodeSeparateXYZ'); pm.l(pm.attr('rest','Color'),q.inputs[0]); a=pm.math('GREATER_THAN',pm.math('FRACT',pm.math('MULTIPLY',q.outputs[1],7.)),.5); pm.set(Base_Color=pm.mix(a,(.50,.10,.05),(.78,.60,.36)),Roughness=.9,Normal=pm.bump(pm.noise(None,90,3),.4,.008)); pf=lambda p:smax(np.abs(body(p)-.022)-.018,np.hypot((p[...,1]-pc[1])/.27,(p[...,2]-pc[2])/.27)*.27-.27+np.where(p[...,0]>-.2,1.,0.),.01); v,f,n=polymesh(pf,(-.95,.55,.25),(-.2,1.5,1.2),.02); s.pt=s.part('patch',v,f,n,{'body':np.ones(len(v))},[pm.m]); attr(s.pt['o'],'rest',v,True); thr=plain('chothr',(.86,.80,.66),.8); P=[];N=[]
        for k in range(20):
            t=k*2*math.pi/20; y0,z0=pc[1]+.265*math.cos(t),pc[2]+.265*math.sin(t); xx=np.linspace(-1.1,-.1,400); d=body(np.stack([xx,0*xx+y0,0*xx+z0],1)); x0=xx[np.argmax(d<0)]
            if x0<-.86 or x0>-.30: continue
            P.append(np.array([x0-.04,y0,z0])); e=1e-3; pp=np.array([[x0,y0,z0]]); gr=np.array([(body(pp+np.eye(3)[i]*e)-body(pp-np.eye(3)[i]*e))[0] for i in range(3)]); N.append(nrm(gr))
        stitches(s,P,N,'body',thr,.10,.012)
        # a mended tear on the neck side and nostrils
        for q in(1,-1): v,f=ballv((q*.105,-2.165,2.655),(.028,.02,.022),10,8); s.ride(mesh('no',v,f,[plain('chono',(.03,.045,.02),.6)]),'head')
        em=eye_mat('choeye',(.17,.10,.02),(.62,.42,.08),.40,.80); lm=NT('cholid'); lm.set(Base_Color=tuple(MOSS*.95),Roughness=.95,Sheen_Weight=.5,Normal=lm.bump(lm.noise(lm.co(),30,3),.3,.02)); s.E=[Eye(s,'head',EC(q),ER,em,lm.m,fm,MOSS*1.2,q,n=700,seed=61+q,yaw=q*14,flen=.018) for q in(1,-1)]; s.brows=[]
        for q in(1,-1): v,f=tube([(q*(.215+t*.17),-1.53-.215*math.cos(t*.9)+.05,3.055-.05*t*t*4*.4) for t in np.linspace(-1,1,9)],[.012,.026,.034,.036,.036,.034,.030,.024,.012],8); v=v-np.array([q*.215,-1.6,3.05]); s.brows.append((mesh('chb',v,f,[felt.m]),q))
    def solve(s,pose):
        """pose: root/body/tail as usual; neck = world points of the neck line; headR = world rotation of the head"""
        NP=pose.get('neck'); save=s.order; s.order=['root','body','tail']; super().solve(pose); s.order=save; Bd=s.M['body']
        if NP is None: NP=np.array([(Bd@np.append(p,1))[:3] for p in NK])
        r=spline(NK,s.NB); q=spline(NP,s.NB); A=frames(r,(1,0,0)); F=frames(q,Bd[:3,:3]@np.array([1.,0,0])); s.nline=q
        for i in range(s.NB): M=np.eye(4); M[:3,:3]=F[i]@A[i].T; M[:3,3]=q[i]-M[:3,:3]@r[i]; s.M[f'n{i}']=M
        R=pose.get('headR'); H=np.eye(4); H[:3,:3]=s.M[f'n{s.NB-1}'][:3,:3] if R is None else R; H[:3,3]=q[-1]-H[:3,:3]@r[-1]; s.M['head']=H; s.M['jaw']=H@T4(rot('x',pose.get('open',0.)*30.),None,(0,-1.44,2.47))
    def pose(s,pose,prm):
        s.solve(pose); s.update({}); [e.update(*prm['gaze'][i],*prm['lids'][i]) for i,e in enumerate(s.E)]
        for (o,q),(up,ang) in zip(s.brows,prm['brows']): o.matrix_world=Matrix((s.M['head']@T4(rot('y',q*ang),(q*.215,-1.6,3.05+up))).tolist())
