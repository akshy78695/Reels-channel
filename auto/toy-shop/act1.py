"""Part 1, all the acting. A list of shots; inside a shot every time is counted from its cut."""
import os
from toy import *
import bear as BR,nana as NN,act as OLD
from act import kv,bump,blink,R,E,T4,look
from scipy.interpolate import PchipInterpolator
FPS=24
# ---------------------------------------------------------------- shots and lines (seconds inside the shot)
SHOTS=[('hook',2.85),('grew',2.15),('loud',2.10),('hug',5.10),('tell',1.75),('shh',1.70),('lean',4.75),('friday',1.95),('bed',3.10),('sneak',3.00),('look',3.30),('ton1',3.10),('ton2',2.10),('other',2.75),('not1',1.60),('not2',2.10),('what',2.10),('who',3.10),('idid',3.10),('door',2.70),('box',2.70),('tmrw',2.10),('fri',2.10)]
LINES=[]                                           # (who, wav, start in the film, shot); filled by timing.py
TM='/home/user/out/timing.npy'
if os.path.exists(TM):
    q=np.load(TM,allow_pickle=True).item(); SHOTS=q['shots']; LINES=q['lines']
ST={}; _t=0
for n_,d_ in SHOTS: ST[n_]=(_t,d_); _t+=d_
DUR=_t; NF=int(round(DUR*FPS))
def where(t):
    for n,(a,d) in ST.items():
        if t<a+d-1e-6: return n,t-a,d
    n=SHOTS[-1][0]; return n,t-ST[n][0],ST[n][1]
def ln(shot,k=0,end=False):
    """when the k-th line of a shot starts (or ends), in shot time"""
    q=[l for l in LINES if l[3]==shot]
    if k>=len(q): return .2+1.2*k+(1. if end else 0)
    return q[k][2]-ST[shot][0]+(q[k][4] if end else 0)
LP=dict(np.load('/home/user/out/lips1.npz')) if os.path.exists('/home/user/out/lips1.npz') else {}
NOW=[0.]
def lip(w,t=None):
    a=LP.get(w); 
    if a is None: return np.zeros(2)
    return a[int(np.clip(round(NOW[0]*FPS),0,len(a)-1))]
OLD.lip=lip
def pick(t,Kk,cut=0):
    i=max([k for k in range(len(Kk)) if Kk[k][0]<=t+1e-6] or [0]); p=np.asarray(Kk[i][1],float)
    if i and t-Kk[i][0]<.085: u=(t-Kk[i][0]+.04)/.125; p=np.asarray(Kk[i-1][1],float)*(1-u)+p*u
    return p
def sac(t,seed,k=1.): r=np.random.default_rng(int(t*1.7)*31+seed).normal(size=2); return r*np.array([1.2,.7])*k
def K(*a):
    """K(v) constant, or K((t,v),(t,v)...)"""
    return a[0] if len(a)==1 and not isinstance(a[0],tuple) else list(a)
def V(k,t):
    if not isinstance(k,list): return k
    x=np.array([q[0] for q in k],float); y=np.array([q[1] for q in k],float)
    for i in range(1,len(x)): x[i]=max(x[i],x[i-1]+.03)
    return PchipInterpolator(x,y,axis=0)(np.clip(t,x[0],x[-1]))
hs=np.array
# ---------------------------------------------------------------- Barley
def bear(A,t,root=((-1.,-.10,0.),10),head=hs((0,0,0)),lean=hs((2,0,0)),up=0.,hl=None,hr=None,bl=(),wide=54.,lo=-41.,sad=4.,brow=.04,smile=.1,lk=((0,(0,-10,2.6)),),kick=0.,legs=None,splay=3.,sc=1.,talk=1.,jit=1.,earsq=0.,bend=.05,puff=0.,still=False,pole=1.7,tagsw=1.,tagrx=0.):
    g=NOW[0]; br=0 if still else math.sin(g*2*math.pi/2.9); lb=lip('b')*talk; ob=float(lb[0])**.8*.88; H=V(head,t); Hl=V(head,max(0,t-.10)); lag=(hs(H)-hs(Hl))*.55; lx,ly,lz=V(lean,t); rp,rz=root(t) if callable(root) else root; Rt=T4(rot('z',rz) if np.ndim(rz)==0 else rz,rp)
    kk=lambda k:kick*5*math.sin(g*2*math.pi/1.25+k)
    P={'root':Rt,'hips':(E(0,ly*.35,0),None),'chest':(E(lx,ly*.65,lz)@np.diag([1+.012*br,1+.018*br,1+.006*br]),hs([0,0,.010*br])),'head':(E(H[0]+ob*2.2,H[2],H[1]-lz*.4)@(np.eye(3)*1.10),None),'earL':(E(-lag[0]*.9,-lag[2]*1.1+earsq*4,-lag[1]*.7),None),'earR':(E(-lag[0]*1.2,-lag[2]*1.5-4*earsq,-lag[1]*.9),None),'legL':(E(kk(0),0,splay),None),'legR':(E(kk(2.4),0,-splay),None),'footL':(E(kk(-.9)*1.3,0,0),None),'footR':(E(kk(1.5)*1.3,0,0),None)}
    if legs is not None:
        (al,sl),(ar,sr),fl,fr=legs(t); P['legL']=(E(al,0,sl),None); P['legR']=(E(ar,0,-sr),None); P['footL']=(E(fl,0,0),None); P['footR']=(E(fr,0,0),None)
    A['bear']=P; u_=V(up,t); wob=(0 if still else 2.0*math.sin(g*3.1)+lag[1]*.4)*tagsw; ch=lambda b:b.M['chest']; tb=lambda b:ch(b)@T4(E(-14-70*u_+tagrx,wob*.6,wob),(0,-.93-.16*u_,1.25+u_*.16)); A['tagb']=tb; A['bend']=bend; A['tagsw']=tagsw
    def bhand(b,n):
        q=lambda s:(tb(b)@hs([s*.36,.02,-.46,1]))[:3]; w=lambda p:(ch(b)@np.append(p,1))[:3]; return {'L':q(1) if hl is None else hl(t,b,q(1),w),'R':q(-1) if hr is None else hr(t,b,q(-1),w)}
    A['bhand']=bhand; A['pole']=pole; bb=blink(t,bl); wl=V(wide,t); sd=V(sad,t); A['bprm']=dict(open=ob,wide=float(lb[1]),smile=V(smile,t)*(1-.4*ob),puff=V(puff,t),lids=[(wl*(1-bb)-13.5*bb,V(lo,t)*(1-bb)-12*bb,sd),(wl*(1-bb)-13.5*bb,V(lo,t)*(1-bb)-12*bb,-sd)],brows=[(V(brow,t),sd*1.3)]*2); A['blook']=pick(t,lk); A['bjit']=sac(g,3,jit); return Rt
def nana(A,t,root=((1.40,.66,0.),-24),head=hs((10,-6,-6)),lean=hs((3,0,0)),trunk=None,bl=(),wide=38.,lo=-32.,sad=14.,brow=.06,smile=.2,lk=((0,(-1.,-.8,2.2)),),ears=0.,talk=1.,lift=0.,flap=1.,still=False,hands=None,jit=.7,lv=((.06,.03,.10),(.42,.10,.30))):
    g=NOW[0]; br=0 if still else math.sin(g*2*math.pi/3.7+1); l_=lip('n')*talk; on=float(l_[0])**.8*.95; H=V(head,t); lag=hs(H)-hs(V(head,max(0,t-.14))); lx,ly,lz=V(lean,t); rp,rz=root; Rt=T4(rot('z',rz),rp); fl=(0 if still else 4*math.sin(g*1.7))*flap+V(ears,t); dr=8.
    A['nana']={'root':Rt,'hips':(E(0,ly*.3,0),None),'chest':(E(lx,ly,lz)@np.diag([1+.010*br,1+.014*br,1.]),hs([0,0,.012*br])),'head':(E(H[0]+on*2,H[2],H[1]),None),'earL':(E(0,dr-lag[2]*.8,-14-fl-lag[1]*1.3),None),'earR':(E(0,-dr-lag[2]*.8,14+fl-lag[1]*1.3),None),'eartipL':(E(0,dr*.6-lag[2]*.6,-6-fl*1.2-lag[1]*1.2),None),'eartipR':(E(0,-dr*.6-lag[2]*.6,6+fl*1.2-lag[1]*1.2),None)}
    hd=hands or ((1.16,-1.12,1.0),(-1.02,-1.02,.98)); A['nhand']={'L':R(Rt,hd[0]),'R':R(Rt,hd[1])}
    def tr(n):
        Hm=n.M['head']; a=[R(Hm,p) for p in NN.TR[:3]]; Rz=Rt[:3,:3]
        if trunk is None: c=[a[2]+Rz@(OLD.CURL[i]+hs([.012*math.sin(g*1.9+i*.6)*i,0,.03*math.sin(g*1.9+i*.6)*i])) for i in range(6)]
        else: c=trunk(t,a,Rz,n)
        k=V(lift,t); a[1]=a[1]+Rz@hs(lv[0])*k; a[2]=a[2]+Rz@hs(lv[1])*k
        return np.array(a+c)
    A['trunk']=tr; nb=blink(t,bl); w=V(wide,t); sd=V(sad,t); A['nprm']=dict(open=on,smile=V(smile,t)*(1-.3*on),lids=[(w*(1-nb)-12.5*nb,V(lo,t)*(1-nb)-11.5*nb,sd),(w*(1-nb)-12.5*nb,V(lo,t)*(1-nb)-11.5*nb,-sd)],brows=[(V(brow,t),sd*1.2)]*2); A['nlook']=pick(t,lk); A['njit']=sac(g,9,jit); A['tagn']=lambda n:n.M['chest']@T4(E(-9+(0 if still else 1.5*math.sin(g*2.1)),0,0),(0,-1.10,2.10)); return Rt
def sarge(A,t,root=((-2.95,1.35,0.),26),head=hs((6,0,18)),wide=34.,lo=-34.,bl=(),lk=((0,(-1.,-.8,2.2)),),arms=0.,hop=0.,shake=0.,key=1.,bulb=1.,jit=0.):
    g=NOW[0]; ls=lip('s'); o=float(ls[0]); H=V(head,t); sh=V(shake,t); jj=sh*math.sin(t*40); rp,rz=root; ar=V(arms,t); A['sarge']={'root':T4(rot('z',rz),hs(rp)+hs([0,0,V(hop,t)])),'body':(E(-2*o,1.5*jj,0),None),'head':(E(H[0]-7*o,H[1]+2.2*jj,H[2]),hs([0,0,.05*o])),'key':(E(0,g*70*key,0),None),'armL':(E(-6-ar,0,0),None),'armR':(E(-6-ar,0,0),None)}
    sb=blink(t,bl); w=V(wide,t); A['sprm']=dict(lids=[(w*(1-sb)-6*sb,V(lo,t)*(1-sb)-6*sb,0)]*2); A['slook']=pick(t,lk); A['bulb']=V(bulb,t)*(1+2.6*o); A['tags']=lambda q:q.M['body']@T4(E(-3-10*o*abs(jj),6*jj,0),(0,-.62,1.88)); A['sjit']=sac(g,17,jit)
def chomp(A,t,root,neck,headR,open_=1.,wide=14.,lo=-34.,roll=4.,bl=(),brow=0.,bang=4.,lk=((0,(-1.,-.8,2.2)),),jit=.7):
    g=NOW[0]; o=float(lip('c')[0])**.8*.95*open_; bb=blink(t,bl); w=V(wide,t); rl=V(roll,t); Rt=T4(rot('z',root[1]),root[0]); A['chomp']={'root':Rt,'body':(np.diag([1+.01*math.sin(g*1.8)]*3),None),'tail':(E(0,0,6*math.sin(g*1.3)),None),'neck':neck(t),'headR':headR(t)@rot('x',-3*o),'open':o}
    A['cprm']=dict(lids=[(w*(1-bb)-10*bb,V(lo,t)*(1-bb)-12*bb,rl),(w*(1-bb)-10*bb,V(lo,t)*(1-bb)-12*bb,-rl)],brows=[(V(brow,t),V(bang,t))]*2); A['clook']=pick(t,lk); A['cjit']=sac(g,23,jit)
def cam(A,t,d,a,b,to_a,to_b,lens,foc,fs=.25,ease=True,shake=0.,roll=0.):
    u=np.clip(t/d,0,1); u=u*u*(3-2*u) if ease else u; g=NOW[0]; hh=hs([.012*math.sin(g*1.3)+.006*math.sin(g*3.1),0,.010*math.sin(g*1.7+1)]); s=shake*hs([math.sin(t*57),0,math.sin(t*49+1)]); ln_=lens if np.ndim(lens)==0 else lens[0]+(lens[1]-lens[0])*u; A['cam']=dict(loc=hs(a)*(1-u)+hs(b)*u+hh+s,to=hs(to_a)*(1-u)+hs(to_b)*u+s*.6,lens=ln_,foc=foc if not isinstance(foc,list) else V(foc,t),fs=fs,roll=roll)
# ---------------------------------------------------------------- light moods: multipliers on the named lamps
WARM={}
DUSK=dict(key=.80,fill=.8,lamp=.75,back=.8,sbulb=.8)
NIGHT=dict(key=.05,fill=.10,catch=.7,rimb=1.1,rimw=.30,back=.22,win=1.5,lamp=.10,moon=1.,sbulb=.16,shade=.12,sign=.55,world=1.5)
DOOR=dict(NIGHT,door=1.,moon=.4,doorrim=1.)
def mixl(a,b,u): ks=set(a)|set(b); d0=lambda k:0. if k in('moon','door','doorrim','mb','up','shk','fk','dk') else 1.; return {k:a.get(k,d0(k))*(1-u)+b.get(k,d0(k))*u for k in ks}
# ---------------------------------------------------------------- the first four shots reuse the test clip's acting, slowed to the new voices
def old(name,t,d,A):
    a,b={'hook':(0,2.61),'grew':(2.62,4.49),'loud':(4.50,6.29),'hug':(6.30,11.35)}[name]
    if name=='hug': X=[0,ln('hug',0),ln('hug',0,True),ln('hug',1),ln('hug',1,True),d]; Y=[a,6.45,9.55,9.80,11.02,11.35]; X=np.maximum.accumulate(np.array(X)+np.arange(6)*1e-4)
    else: X=[0,d]; Y=[a,b]
    o=float(np.interp(t,X,Y)); B=OLD.at(o,None); A.update(B); A['who']='bns'; A['mood']=WARM; A['cphase']=o
    if name=='grew':                                  # keep her trunk off his far eye
        R0=A['nana']['root']; R1=T4(rot('z',-21),OLD.NP0+hs([.44,.08,0.])); A['nana']['root']=R1; A['nhand']={'L':R(R1,(1.16,-1.12,1.0)),'R':R(R1,(-1.02,-1.02,.98))}
        A['trunk']=lambda n:(lambda a:np.array(a+[a[2]+R1[:3,:3]@(OLD.CURL[i]*np.array([.9,1,1.])+hs([.012*math.sin(NOW[0]*1.9+i*.6)*i,0,.03*math.sin(NOW[0]*1.9+i*.6)*i])) for i in range(6)]))([R(n.M['head'],p) for p in NN.TR[:3]])
        c=A['cam']; A['cam']=dict(c,loc=hs(c['loc'])+hs([.10,0,0]),to=hs(c['to'])+hs([.16,0,0]),lens=79)
    if name=='hug':
        tb=BRt=T4(rot('z',10),OLD.BP); n0=OLD.NP0
        q=OLD.nhead(o); A['nana']['head']=(E(q[0]-4,q[2]-3,q[1]+21*sm(6.7,7.4,o)),None); A['nana']['root']=T4(rot('z',-20),OLD.NP0+hs([.46,.10,0.])); NR_=A['nana']['root']; A['nhand']={'L':R(NR_,(1.16,-1.12,1.0)),'R':R(NR_,(-1.02,-1.02,.98))}
        sq=kv(o,[(6,0),(7.1,0),(7.45,1),(8.0,.75),(8.4,1.),(9.6,.8),(10.1,1.),(11.35,.9)]); g=NOW[0]
        HW=hs([(.20,.10,2.86),(-.42,.62,2.34),(-1.18,.72,1.62),(-1.72,.22,1.24),(-1.70,-.42,1.06),(-1.16,-.95,.98)])
        def trunk(n):
            H=n.M['head']; a=[R(H,p) for p in NN.TR[:3]]; k_=sm(6.3,6.9,o); a[1]=a[1]+hs((-.03,.02,.06))*k_; a[2]=a[2]+hs((-.12,.08,.12))*k_; st=[a[2]+hs(v) for v in((-.40,.02,.02),(-.82,.22,.20),(-1.26,.50,.22),(-1.66,.66,-.04),(-1.96,.62,-.44),(-2.08,.40,-.82))]; out=[]
            W=HW*np.array([1-.02*sq,1-.05*sq,1.])
            for i in range(6): u=sm(6.18+.05*i,6.95+.09*i,o); arc=hs([-.06,.10,.14])*math.sin(math.pi*u); out.append(st[i]*(1-u)+W[i]*u+arc)
            tip=kv(o,[(0,0),(7.6,0),(7.85,1),(8.05,0),(8.35,1),(8.6,0),(12,0)]); out[5]=out[5]+hs([.02,-.02,-.05])*tip; return np.array(a+out)
        A['trunk']=trunk; u=np.clip(t/d,0,1); e=u*u*(3-2*u); A['cam']=dict(loc=(-.30+.12*e,-10.2+.9*e,2.62),to=(.06-.06*e,0,1.98),lens=78+4*e,foc=(-.6,-.7,2.1),fs=.24); A['nprm']['smile']=kv(o,[(6.3,.5),(7.3,.6),(8.1,.05),(9.6,-.1),(11.35,-.5)])
        ey=R(NR_,(-.15,-1.05,3.35)); 
        if 9.62<=o<11.0 or 7.7<=o<9.05: A['blook']=ey
    return A
BZ=(-1.,-.10,0.)                                    # Barley's place
SLEEPN=dict(root=((1.40,.66,0.),-24),head=hs((24,-8,-9)),wide=-9.,lo=-13.,smile=.3,brow=-.01,sad=4.,talk=0)
EYEN=hs((1.0,-.3,3.3)); EYEB=hs((-1.05,-.85,2.25))
def asleep(A,t): nana(A,t,**SLEEPN); sarge(A,t,head=hs((16,0,14)),wide=-6.,lo=-6.,key=0,bulb=.10)
def mir(b,p,rx,rz=0,ry=0): return b.M['chest']@T4(rot('z',rz)@rot('x',rx)@rot('y',ry),p)
def s_tell(t,d,A):
    A['who']='bnsc'; w=ln('tell'); bear(A,t,head=K((0,(-3,-30,-5)),(.4,(-5,-36,-7)),(2,(-5,-36,-7))),lk=[(0,(-2.7,.6,2.8))],wide=62.); nana(A,t,head=K((0,(8,0,-5)),(.45,(6,-22,-4)),(2,(4,-24,-4))),lk=[(0,EYEB),(.3,(-2.8,.9,2.8))],wide=K((0,36.),(.4,52.),(2,54.)),brow=.10)
    sarge(A,t,root=((-2.95,1.15,0.),20),head=K((0,(4,0,14)),(w,(-8,0,6)),(w+.5,(-12,-3,2)),(d,(-6,2,6))),wide=K((0,34.),(w,60.),(d,60.)),lo=K((0,-34.),(w,-46.),(d,-46.)),lk=[(0,EYEB),(max(.02,w-.05),(1.2,-1.6,3.2))],arms=K((0,0.),(w,10.),(w+.15,78.),(d,70.)),hop=K((0,0.),(w,0.),(w+.12,.14),(w+.24,0.),(w+.62,0.),(w+.72,.10),(w+.84,0.),(d+1,0.)),shake=K((0,0.),(w,0.),(w+.08,1.),(w+.75,.35),(d,.15)),key=6.)
    A['mood']=WARM; cam(A,t,d,(-2.35,-8.2,2.55),(-2.45,-7.3,2.55),(-2.72,.6,2.10),(-2.82,.6,2.20),(88,94),(-2.9,.55,2.7),.42,shake=.016*(w<t)*math.exp(-max(0,t-w)*3.2))
def s_shh(t,d,A):
    A['who']='m'; A['shelf']=1; h=ln('shh'); A['small']={}
    for i,(k,p,y0,y1) in enumerate((('rabbit',(-.82,4.5,6.0),118,10),('cat',(.86,4.55,6.0),-135,-8),('pig',(-.80,4.5,9.05),-120,8),('fox',(.84,4.5,9.05),150,-14))):
        dl=.05+.055*[0,2,3,1][i]; u=t-dl; a=1-math.exp(-u*17)*math.cos(u*19) if u>0 else 0.; yaw=y0+(y1-y0)*a; hy=(y1-y0)*(sm(dl-.03,dl+.10,t)-min(1,max(0,a)))*.35; f=1.05+.12*i*.3; st=sm(f,f+.10,t); hop=.10*bump(u,.06,.05,.07)
        tg=hs((-1.,-6,2.0))*(1-st)+hs((7.,2.,13.))*st; A['small'][k]=(dict(root=T4(rot('z',yaw),hs(p)+hs((0,0,hop))),head=(E(4-10*st,[4,-5,-4,6][i]*(1-st),hy+[6,-6,8,-8][i]*st),None)),dict(lids=[(62*(1-blink(t,(.34+.07*i,)))-8*blink(t,(.34+.07*i,)),-46+30*blink(t,(.34+.07*i,)),0)]*2),tg)
    fl=sm(1.02,1.08,t); A['mood']=dict(key=.0,fill=.15,shk=2.3-1.2*fl,up=2.3*fl,sbulb=1.-.6*fl,back=.5,lamp=.5); cam(A,t,d,(.02,-5.2,8.2),(.02,-4.7,8.25),(.02,4.5,8.62),(.02,4.5,8.66),(78,82),(0,4.1,8.),.35,shake=.02*bump(t,1.05,.02,.12))
def cneck(base,P): 
    """neck points from world key points"""
    return np.array([base]+list(P))
def s_lean(t,d,A):
    A['who']='bnsc'; w,w2=ln('lean',0),ln('lean',1); e0=ln('lean',0,True)
    bear(A,t,root=((-.72,-.10,0.),0),head=K((0,(-6,24,6)),(.30,(-6,20,5)),(.62,(2,-34,-7)),(1.4,(-1,-38,-5)),(e0-.3,(3,-34,-9)),(w2,(-2,-38,-2)),(w2+.35,(-7,-36,5)),(d,(-4,-38,4))),lean=K((0,(1,5,4)),(.55,(0,2,2)),(1.2,(2,-3,-7)),(d,(3,-5,-10))),wide=K((0,64.),(.6,60.),(1.,54.),(e0,54.),(w2,60.),(d,62.)),brow=K((0,.07),(1.2,.04),(e0,.03),(w2,.09),(d,.08)),sad=K((0,10.),(1.5,2.),(d,8.)),bl=(.42,1.75,w2-.12),lk=[(0,(6,1,11)),(.36,(-2.1,-.7,2.3)),(e0-.5,(-1.0,-1.2,.9)),(e0-.05,(-2.05,-.7,2.3))],smile=K((0,-.3),(1.2,.0),(d,-.3)),kick=0.,earsq=.4)
    nana(A,t,head=K((0,(2,30,2)),(1.2,(6,34,-2)),(d,(5,30,-2))),wide=44.,lk=[(0,(6,2,11))],brow=.09,ears=-10.); sarge(A,t,head=hs((2,0,40)),wide=46.,lk=[(0,(6,2,11))],key=0.)
    s_=sm(-.05,.75,t); hx=hs((-3.75,-.62,1.55))*(1-s_)+hs((-2.62,-.38,2.22))*s_+hs((.05*math.sin(t*1.6),.0,.03*math.sin(t*2.3)))+hs((.10,-.02,-.08))*bump(t,e0-.25,.3,.5); by=hs((-3.75,.55,0.))
    def neck(t): return np.array([(-3.35,.42,1.12),(-3.18,.32,1.42),(-3.05,.20,1.72),(-2.93,.02,1.98)])*1.*s_+np.array([(-3.35,.42,1.12),(-3.32,.22,1.42),(-3.36,-.05,1.62),(-3.48,-.34,1.66)])*(1-s_)
    nk=lambda t:np.vstack([neck(t),hx-hs((.16,-.02,.10)),hx])
    hd=K((0,(4,-10,0)),(.7,(6,-4,-8)),(w+.9,(0,4,-6)),(e0-.3,(9,2,-9)),(e0+.2,(2,12,-4)),(w2+.5,(1,16,-3)),(d,(3,30,-2)))
    chomp(A,t,((by[0],by[1],0.),74),nk,lambda t:(lambda q:rot('z',56-q[1])@rot('y',q[2])@rot('x',q[0]+4))(V(hd,t)),wide=K((0,24.),(.8,12.),(e0-.6,8.),(e0-.1,20.),(d,24.)),bl=(1.05,2.55),lk=[(0,EYEB),(e0-.62,(-1.0,-1.,.95)),(e0-.1,EYEB),(d-.45,(9.,3.,.5))],brow=K((0,.01),(1.2,.0),(e0-.4,-.02),(e0,.05),(d,.05)))
    fl=1-sm(.15,.32,t); A['mood']=mixl(DUSK,dict(DUSK,up=.8),fl); cam(A,t,d,(-1.70,-9.8,2.35),(-1.75,-8.7,2.35),(-1.80,0,1.80),(-1.80,0,1.88),(84,88),(-1.6,-.75,2.2),.30)
def s_friday(t,d,A):
    A['who']='x'; A['box']=T4(rot('z',-34)@np.diag([1.55]*3),(12.1,11.3,-9.)); A['mood']=dict(DUSK,fk=1.,dk=1.,sbulb=.6); u=t/d; cam(A,t,d,(9.9,-3.0,1.2),(10.3,-.6,-1.4),(12.9,11.3,-5.4),(12.4,11.3,-7.3),(46,60),(12.0,10.0,-7.6),.35,ease=True)
_BL=__import__('os').environ.get('BL','0')=='1'
def s_bed(t,d,A):
    A['who']='bns'; w=ln('bed'); e0=ln('bed',0,True); g=NOW[0]
    bear(A,t,head=K((0,(4,14,4)),(.8,(6,22,5)),(1.7,(-6,26,7)),(d,(8,16,8))),lean=K((0,(1,3,2)),(1.,(1,6,3)),(d,(4,5,3))),up=.03,wide=K((0,56.),(1.,50.),(1.8,58.),(d,38.)),sad=K((0,14.),(d,24.)),brow=.07,smile=-.8,bl=(.7,2.3),lk=[(0,(-.9,-1.3,.9)),(.95,EYEN),(d-.75,(-1.,-1.4,.6))],earsq=.6)
    sh=.030*sm(.35,.8,t); j=lambda k:sh*hs((math.sin(t*61+k),math.sin(t*53+2*k),math.sin(t*67+k*3))); NR_=T4(rot('z',-20),OLD.NP0+hs([.46,.10,0.])); 
    P0=hs([(.92,-.42,3.00),(.74,-.70,2.52),(.56,-.98,2.04),(.28,-1.18,1.60),(-.16,-1.28,1.22),(-.70,-1.22,.98)])
    def trunk(t,a,Rz,n):
        w_=hs((.03*math.sin(t*3.2),0,.04*math.sin(t*2.6))); st=hs((-.05,-.02,-.10))*bump(t,.55,.15,.2)+hs((.04,0,-.06))*bump(t,1.1,.15,.2); L=sm(d-.75,d-.1,t)*hs((.35,-.10,.55)); return [P0[i]+j(i)*(i/5)**1.2+(w_+st+L)*(i/5) for i in range(6)]
    nana(A,t,root=((1.74,.72,0.),-18),head=K((0,(16,-14,-8)),(w+.3,(14,-10,-6)),(w+.9,(6,16,-2)),(e0,(9,22,0)),(d,(15,10,-3))),trunk=trunk,lift=1. if _BL else .08,**(dict(lv=((.0,.0,-.10),(.12,-.05,-.22))) if _BL else {}),wide=K((0,30.),(w+.4,40.),(d,24.)),sad=18.,brow=K((0,.05),(w+.5,.11),(d,.04)),smile=-.2,bl=(.5,1.9,d-.35),lk=[(0,(-1.,-1.3,.9)),(w+.55,(.5,-9,2.6)),(e0+.1,(-1.,-1.3,.9))])
    sarge(A,t,head=K((0,(4,0,20)),(1.6,(14,0,16)),(d,(16,0,14))),wide=K((0,40.),(1.7,34.),(d-.5,-6.)),lo=K((0,-34.),(1.7,-34.),(d-.5,-6.)),key=.4,bulb=K((0,1.),(d-.7,1.),(d,.1)))
    A['mood']=mixl(DUSK,NIGHT,sm(d-1.0,d-.15,t)); cam(A,t,d,(-.30,-10.0,2.45),(-.25,-9.5,2.5),(.42,0,2.02),(.46,0,2.05),(78,80),(-.6,-.9,1.9),.26)
WK=1.55                                             # steps a second
def s_sneak(t,d,A):
    A['who']='bns'; ph=t*WK*math.pi; x=-4.05+.92*t; bob=.075*abs(math.cos(ph)); sw=math.sin(ph); w=ln('sneak')
    root=lambda t:(hs((x,-.02,.80+bob-.03)),rot('z',62)@rot('y',5*sw)@rot('x',4))
    lg=lambda t:((84+27*sw,4),(84-27*sw,4),-8*max(0,sw),8*min(0,sw))
    def hr(t,b,q,W): return W((-.60,.30,.30+.03*sw))
    def hl(t,b,q,W): u=sm(-.05,.15,t)*(1-sm(w-.10,w+.15,t)); return hs(W((.16,-.98,1.44)))*u+hs(W((.66,-.60,1.05+.06*sw)))*(1-u)
    bear(A,t,root=root,head=K((0,(2,-30,3)),(.45,(0,-34,2)),(.75,(-2,20,-4)),(1.2,(-2,24,-3)),(1.45,(2,-34,4)),(d,(0,-40,5))),lean=K((0,(8,0,0)),(d,(8,0,0))),hl=hl,hr=hr,wide=60.,brow=.06,sad=2.,smile=.2,bl=(.62,1.85),lk=[(0,(x+2,-9,2.6)),(.66,(1.0,.0,3.2)),(1.36,(x+1,-9,2.4))],legs=lg,up=.0,tagsw=3.,tagrx=20.,pole=1.5,jit=1.)
    asleep(A,t); sarge(A,t,root=((-2.7,2.1,0.),20),head=hs((16,0,14)),wide=-6.,lo=-6.,key=0,bulb=.10)
    def mpose(b):
        h=(b.M['foreR']@np.append(BR.WR(-1),1))[:3]; tip=hs((h[0]-1.55,h[1]+.10,.12+.02*abs(sw))); ax=nrm(tip-h); zz=-ax*-1.; z=-ax; y=nrm(np.cross(z,hs([0.,1.,0.]))); y=y if y[2]>0 else -y; xx=np.cross(y,z); M=np.eye(4); M[:3,:3]=np.stack([xx,y,z],1)@np.diag([1,1,1]); M[:3,:3]=M[:3,:3]@rot('z',180)@rot('x',180); c=h+ax*.98; M[:3,3]=c; return M
    A['mirror']=mpose; A['mood']=NIGHT; cam(A,t,d,(-3.55,-8.6,1.75),(-1.35,-8.4,1.70),(-3.75,0,1.62),(-1.35,0,1.60),76,(x+.1,-.6,1.6),.28,ease=False)
def hold(A,t,d,glow=1.): pass
MP=(0.03,-.66,.83)                                  # where the glass sits against his chest
def bmirror(A,off=lambda t:hs((0,0,0)),rx=lambda t:-26.,rz=0.,word=False): A['mirror2' if word else 'mirror']=lambda b,t=None:mir(b,hs(MP)+off(A['_t']),rx(A['_t']),rz)
def s_look(t,d,A):
    A['who']='bns'; w,e0=ln('look'),ln('look',0,True); k=sm(e0-.55,e0+.15,t); A['_t']=t
    off=lambda t:hs((-.62,-.42,.45))*(1-k); hr=lambda t,b,q,W:W(hs((-.10,-.80,.02))*k+hs((-.60,-.96,.38))*(1-k))
    hl=lambda t,b,q,W:q*sm(.5,.9,t)+hs(W((.42,-.80,.72)))*(1-sm(.5,.9,t))
    bear(A,t,head=K((0,(4,24,2)),(.45,(2,26,2)),(.85,(6,-14,-7)),(w+.7,(4,-10,-8)),(e0-.4,(8,0,-3)),(e0+.2,(15,2,3)),(d,(17,1,4))),lean=K((0,(1,3,0)),(.9,(2,-2,-3)),(e0,(5,0,0)),(d,(7,0,1))),up=K((0,.0),(e0-.5,.05),(e0+.1,.42),(d,.48)),hl=hl,hr=hr,wide=K((0,56.),(.9,50.),(w+.6,58.),(e0+.2,56.),(d,64.)),lo=-41.,brow=K((0,.05),(w+.3,.10),(e0,.05),(d,.09)),sad=K((0,4.),(w,-6.),(e0,0.),(d,6.)),smile=K((0,0.),(.9,.2),(w+.5,.9),(e0,.6),(d,.1)),bl=(.66,w+.95,e0+.05),lk=[(0,EYEN),(.62,(-1.7,-1.6,1.3)),(w+.25,(-.9,-9,2.4)),(e0-.35,(-1.,-1.5,.9))],earsq=0.)
    A['mirror']=lambda b:mir(b,hs(MP)+off(t),-26*k-8*(1-k),14*(1-k),-20*(1-k)); asleep(A,t); A['mood']=dict(NIGHT,mb=.15+.95*k); cam(A,t,d,(-1.55,-8.4,2.05),(-1.35,-7.2,2.0),(-1.0,0,1.72),(-1.0,0,1.72),(92,98),(-1.05,-.85,2.0),.24)
def glass(t,d,A,k,la,lb,tr=None,rx=-22.):
    """close on the mirror under the lifted tag; la/lb = where the picture slides in the glass"""
    A['who']='bn' if tr else 'b'; A['_t']=t; g=NOW[0]
    bear(A,t,splay=26.,head=hs((17,1,4)),lean=hs((7,0,1)),up=1.05,hl=lambda t,b,q,W:W((.34,-1.50,1.30)),hr=lambda t,b,q,W:W((-.50,-.92,.56)),wide=60.,lk=[(0,(-1.,-1.5,.9))],jit=.5,talk=.6)
    A['mirror2']=lambda b:mir(b,hs((.03,-.80,.84))+hs((.010*math.sin(g*2.3),0,.008*math.sin(g*3.1))),rx,0,1.5*math.sin(g*1.7)); u=V([(0,0.),(d,1.)],t); A['slide']=(la(t)); A['mood']=dict(NIGHT,mb=1.2,moon=1.1,catch=.35); cam(A,t,d,(-.95,-6.4,1.40),(-.95,-6.0,1.38),(-.90,-.8,.98),(-.90,-.8,.96),(150,160),(-1.0,-.95,.85),.45)
    if tr: nana(A,t,root=((-.15,1.45,0.),-4),head=hs((20,-4,0)),trunk=tr,wide=40.,lk=[(0,(-1.,-1.,1.))])
SL0=(-.01,.458); SLN=lambda t:(SL0[0]+.010*math.sin(NOW[0]*2.1),SL0[1]+.010*math.sin(NOW[0]*2.9),1.2*math.sin(NOW[0]*1.3))
def s_ton1(t,d,A): glass(t,d,A,0,lambda t:(lambda q:(q[0],q[1]+.30*(1-sm(-.1,.55,t)),q[2]))(SLN(t)),None)
def s_ton2(t,d,A):
    A['who']='bns'; w=ln('ton2'); e0=ln('ton2',0,True); A['_t']=t
    bear(A,t,head=K((0,(16,1,4)),(.25,(14,3,8)),(w+.35,(-4,2,10)),(w+.65,(3,0,3)),(e0,(14,-3,-5)),(d,(17,-2,-7))),lean=K((0,(6,0,1)),(w+.6,(-2,0,0)),(e0,(2,0,-2)),(d,(3,0,-3))),up=K((0,.48),(w+.5,.30),(d,.34)),hr=lambda t,b,q,W:hs(W((-.10,-.80,.02)))*(1-sm(e0-.35,e0,t))+hs(W((-.50,-.72,.42)))*sm(e0-.35,e0,t),wide=K((0,58.),(w+.3,68.),(e0,60.),(d,54.)),brow=K((0,.05),(w+.3,.14),(e0,.08),(d,.05)),sad=K((0,-2.),(w+.4,8.),(d,14.)),smile=K((0,0.),(w+.5,-.2),(d,-.9)),bl=(.1,w+.72,d-.2),lk=[(0,(-1.,-1.5,.9)),(w+.12,(-.8,-9,2.7)),(e0-.25,(-1.05,-1.0,.45))],earsq=.5,puff=K((0,0.),(e0-.2,0.),(e0+.15,.8),(d,.8)))
    A['mirror']=lambda b:mir(b,hs(MP)+hs((.10,0,-.10))*sm(w,w+.4,t),-26,0,0); asleep(A,t); A['mood']=dict(NIGHT,mb=1.); cam(A,t,d,(-1.25,-7.4,2.0),(-1.2,-7.0,2.0),(-1.0,0,1.74),(-1.0,0,1.72),(98,102),(-1.05,-.85,2.0),.24)
def s_other(t,d,A):
    A['who']='bnsc'; w,e0=ln('other'),ln('other',0,True); up=sm(.05,.6,t)
    hx=hs((-3.05,-.95,.62+.16*up)); nk=lambda t:np.array([(-4.05,.55,1.05),(-3.86,.36,1.22),(-3.66,.02,1.10),(-3.46,-.32,.88),(-3.24,-.62,.66+.08*up),tuple(hx)])
    hd=K((0,(8,0,4)),(.5,(2,6,-6)),(w+.8,(-1,10,-4)),(e0-.2,(4,2,-10)),(d,(9,0,-4)))
    chomp(A,t,((-4.45,.75,0.),64),nk,lambda t:(lambda q:rot('z',26+q[1])@rot('y',q[2])@rot('x',q[0]))(V(hd,t)),wide=K((0,-12.),(.12,-12.),(.42,16.),(w+1.,12.),(e0+.1,6.),(d-.15,-10.),(d,-10.)),lo=K((0,-12.),(.12,-12.),(.42,-30.),(d-.5,-30.),(d-.15,-12.)),roll=6.,bl=(w+.62,),lk=[(0,(-1.0,-1.,2.0)),(w+1.1,(-1.6,-8.,2.0)),(e0-.3,(-1.0,-1.,2.0))],brow=K((0,-.03),(.45,.05),(e0,.0),(d,-.03)),bang=6.)
    bear(A,t,root=((-.55,-.10,0.),0),head=hs((8,-30,-5)),up=.5,wide=62.,lk=[(0,(-3.,-1.4,.9))]); asleep(A,t); A['mirror']=lambda b:mir(b,MP,-26); sarge(A,t,root=((-2.6,2.3,0.),20),head=hs((16,0,14)),wide=-6.,lo=-6.,key=0,bulb=.10); A['mood']=dict(NIGHT,mb=.6,catch=1.6,moon=1.15); cam(A,t,d,(-2.55,-8.6,1.55),(-2.60,-7.7,1.50),(-2.72,-.3,.98),(-2.80,-.3,.98),(98,102),(-2.95,-1.3,.8),.26)
def s_not1(t,d,A): glass(t,d,A,0,lambda t:SLN(t),None)
def s_not2(t,d,A):
    A['who']='bns'; w,e0=ln('not2'),ln('not2',0,True)
    bear(A,t,head=K((0,(15,2,4)),(w+.4,(16,1,5)),(e0-.35,(13,1,3)),(e0+.1,(6,0,1)),(d,(4,0,-1))),lean=K((0,(6,0,1)),(d,(3,0,0))),up=.28,hr=lambda t,b,q,W:W((-.10,-.80,.02)),wide=K((0,52.),(w,56.),(e0-.3,64.),(d,58.)),brow=K((0,.03),(w,.05),(e0-.2,.12),(d,.10)),sad=K((0,0.),(w+.4,4.),(e0,22.),(d,30.)),smile=K((0,.2),(w+.4,.1),(e0,-.8),(d,-1.6)),bl=(.35,e0-.10),lk=[(0,(-1.1,-1.5,.9)),(w+.3,(-1.0,-1.5,.9)),(e0-.2,(-1.0,-2.2,1.5)),(d-.40,(-1.,-1.5,.9))],earsq=K if 0 else .5)
    A['mirror']=lambda b:mir(b,MP,-26); asleep(A,t); A['mood']=dict(NIGHT,mb=1.); cam(A,t,d,(-1.0,-7.3,1.95),(-1.0,-6.5,1.95),(-1.0,0,1.80),(-1.0,0,1.84),(102,108),(-1.05,-.85,2.0),.24)
def s_what(t,d,A):
    w=ln('what'); c=d-.95
    def tr(t,a,Rz,n):
        u=sm(c,c+.34,t); s_=hs([(.10,-.10,-.35),(.02,-.10,-.75),(-.10,-.05,-1.05),(-.05,.05,-1.25),(.20,.05,-1.30),(.45,.02,-1.15)]); st=np.array([a[2]+q for q in s_]); W=hs([(-.30,-.85,2.35),(-.55,-1.30,1.95),(-.72,-1.52,1.55),(-.86,-1.56,1.18),(-.98,-1.42,.90),(-1.18,-1.36,.70)]); off=hs((1.6,-.1,.9))*(1-u); return [W[i]+off*(i/5)**.6*1. for i in range(6)]
    glass(t,d,A,0,lambda t:(lambda q:(q[0],q[1]-.080*sm(.15,1.05,t),q[2]))(SLN(t)),None,tr=tr)
NQ=((.62,1.30,0.),-14)
def tr_over(t,a,Rz,n,k=1.):
    """trunk down over his shoulder onto the glass; k=0 -> drawn back up to her chest"""
    g=NOW[0]; W=hs([(.42,-.70,2.62),(.34,-.95,2.18),(.22,-1.12,1.74),(.02,-1.24,1.34),(-.36,-1.28,1.02),(-.82,-1.18,.86)]); B=hs([(.86,-.32,3.00),(1.22,-.42,2.74),(1.40,-.50,2.38),(1.38,-.58,2.00),(1.22,-.64,1.68),(1.00,-.70,1.46)]); return [W[i]*k+B[i]*(1-k)+hs((.012*math.sin(g*1.9+i),0,.012*math.sin(g*2.3+i)))*i*.4 for i in range(6)]
def s_who(t,d,A):
    A['who']='bns'; w,e0=ln('who'),ln('who',0,True)
    bear(A,t,root=((-1.,-.10,0.),4),head=K((0,(12,2,2)),(.30,(10,6,0)),(w+.35,(-12,24,10)),(w+.8,(-16,31,13)),(e0,(-17,33,15)),(d,(-15,35,12))),lean=K((0,(5,0,0)),(w+.5,(-2,14,4)),(d,(-4,16,5))),up=.30,hr=lambda t,b,q,W:W((-.14,-.80,.02)),wide=K((0,64.),(w,56.),(d,60.)),brow=K((0,.12),(w+.4,.06),(e0,.10),(d,.10)),sad=K((0,8.),(d,24.)),smile=K((0,-.2),(d,-.8)),bl=(.18,w+.45,e0+.2),lk=[(0,(-.8,-1.4,.9)),(.22,(-.4,-1.3,1.4)),(w+.15,(.4,.1,3.35))],earsq=.6)
    nana(A,t,root=NQ,head=K((0,(16,-6,-4)),(w,(18,-14,-6)),(e0,(20,-18,-8)),(d,(22,-14,-6))),trunk=lambda t,a,Rz,n:tr_over(t,a,Rz,n,1.-.75*sm(w+.6,e0+.3,t)),wide=K((0,40.),(e0,36.),(d,28.)),sad=22.,brow=K((0,.06),(e0,.12),(d,.08)),smile=-.4,bl=(.55,w+1.2),lk=[(0,(-1.,-1.3,.9)),(w+.1,EYEB+hs((.1,0,.1))),(d-.45,(-.6,-2.,.6))])
    sarge(A,t,head=hs((16,0,14)),wide=-6.,lo=-6.,key=0,bulb=.10); A['mirror']=lambda b:mir(b,MP,-26); A['wet']=.6; A['mood']=dict(NIGHT,mb=.7,catch=1.3,fill=.2); cam(A,t,d,(-.95,-10.2,1.75),(-.85,-9.6,1.75),(-.22,0,2.12),(-.18,0,2.15),(80,82),[(0,hs((-1.,-.9,2.0))),(w+.8,hs((-1.,-.9,2.0))),(d,hs((-.5,-.8,2.5)))],.40)
import os as _o
_v=_o.environ.get('LV','1')
LVD={'1':((.08,.0,-.02),(.50,.10,-.02)),'2':((.10,.05,-.10),(.44,.25,-.16)),'3':((.04,.0,.02),(.46,.02,.10))}[_v]
def tr_low(t,a,Rz,n):
    g=NOW[0]; B=hs([(1.02,-.40,2.66),(1.24,-.48,2.36),(1.34,-.54,2.04),(1.30,-.60,1.72),(1.14,-.66,1.44),(.92,-.72,1.26)]); return [B[i]+hs((.012*math.sin(g*1.9+i),0,.012*math.sin(g*2.3+i)))*i*.4 for i in range(6)]
def s_idid(t,d,A):
    A['who']='bn'; w,e0=ln('idid'),ln('idid',0,True)
    nana(A,t,root=NQ,head=K((0,(12,-14,-6)),(.55,(11,-8,-5)),(w-.15,(1,-12,-7)),(w+.3,(3,-14,-8)),(e0+.3,(9,-2,-3)),(d,(14,4,-2))),trunk=lambda t,a,Rz,n:tr_low(t,a,Rz,n),lv=LVD,lift=K((0,.1),(w-.55,.15),(w-.05,1.),(e0+.2,.95),(d,.45)),wide=K((0,30.),(.6,22.),(w-.1,38.),(e0,30.),(d,14.)),lo=K((0,-30.),(d,-24.)),sad=K((0,22.),(w,26.),(d,28.)),brow=K((0,.08),(w,.13),(d,.09)),smile=K((0,-.3),(.5,-.6),(w,-.2),(d,-.8)),bl=(.35,e0+.45),lk=[(0,(-.6,-2.,.6)),(w-.30,EYEB+hs((.1,0,.1))),(e0+.35,(.8,-3.,.2))],hands=None)
    bear(A,t,root=((-1.,-.10,0.),4),head=K((0,(-15,35,12)),(d,(-10,30,8))),lean=hs((-2,6,3)),up=.30,wide=60.,sad=26.,brow=.1,smile=-1.,lk=[(0,(-.2,.5,3.35))]); A['mirror']=lambda b:mir(b,MP,-26); A['wet']=1.; A['tear']=sm(e0-.05,d+.25,t); A['mood']=dict(NIGHT,mb=.6,catch=1.5,fill=.25); cam(A,t,d,(-1.1,-8.6,1.75),(-.95,-7.8,1.70),(.46,.3,2.98),(.50,.3,3.04),(96,104),(.35,-.15,3.2),.30)
BXP=(1.42,-.02,0.); NS=((-.45,1.75,0.),0)
def stiff_b(A,t,go=True,lk=((0,(-1.,-10,2.2)),),**k): bear(A,t,root=((-1.05,-.10,0.),0),**{**dict(head=hs((-3,0,0)),lean=hs((0,0,0)),wide=60.,lo=-44.,sad=0.,brow=.03,smile=.75,lk=lk,jit=0.,still=True,talk=0.,hl=lambda t,b,q,W:W((.72,-.62,.62)),hr=lambda t,b,q,W:W((-.72,-.62,.62)),up=0.,tagsw=0.),**k})
def stiff_n(A,t,**k): nana(A,t,root=NS,**{**dict(head=hs((4,0,0)),lean=hs((0,0,0)),wide=46.,lo=-40.,sad=0.,brow=.03,smile=.8,lk=[(0,(.6,-10,3.2))],flap=0.,still=True,talk=0,jit=0.,trunk=lambda t,a,Rz,n:[a[2]+hs(q) for q in((.0,-.05,-.40),(.0,-.08,-.80),(.04,-.18,-1.16),(.14,-.36,-1.36),(.30,-.50,-1.24),(.36,-.50,-.98))]),**k})
def stiff_s(A,t,**k): sarge(A,t,**{**dict(root=((-2.95,1.35,0.),12),head=hs((0,0,0)),wide=50.,lk=[(0,(-2.9,-10,2.8))],key=0.,bulb=.12),**k})
def s_door(t,d,A):
    A['who']='bns'; f=.62; p=sm(f-.22,f,t); sn=lambda a,b:a*(1-p)+b*p
    if t<f:
        stiff_b(A,t,head=K((0,(-16,52,12)),(.14,(-6,30,4)),(.36,(2,48,-3)),(f-.04,(-5,-4,0)),(f+.3,(-3,0,0))),wide=66.,brow=.12,smile=K((0,-.6),(.35,-.6),(f,.75)),sad=K((0,20.),(f,0.)),lk=[(0,(-.3,.6,3.3)),(.12,(9,3,2.)),(f-.2,(-1.,-10,2.2))],still=False,hl=lambda t,b,q,W:sn(q,hs(W((.72,-.62,.62)))),hr=lambda t,b,q,W:sn(hs(W((-.14,-.8,.02))),hs(W((-.72,-.62,.62)))))
        stiff_n(A,t,head=K((0,(20,-6,-4)),(.16,(6,30,2)),(.38,(6,34,2)),(f-.03,(2,-3,0)),(f+.3,(4,0,0))),lk=[(0,(-.8,-.8,2.2)),(.12,(9,3,2.)),(f-.2,(.6,-10,3.2))],smile=K((0,-.5),(f,.8)),wide=56.,brow=.1)
        stiff_s(A,t,head=K((0,(14,0,14)),(.14,(0,0,34)),(f,(0,0,0))),lk=[(0,(9,3,2.)),(f-.2,(-2.9,-10,2.8))],wide=60.); A['mirror']=lambda b:mir(b,hs(MP)*(1-p)+hs((-.45,.75,.40))*p,-26*(1-p)-8*p,120*p)
        if p>.35: A.pop('mirror')
    else: stiff_b(A,t,head=K((f,(-5,-4,0)),(f+.10,(-2,1,0)),(f+.2,(-3,0,0)))); stiff_n(A,t); stiff_s(A,t); A['mirror']=lambda b:mir(b,hs((-.45,.75,.40)),-8,120)
    o=sm(.10,.55,t); A['mood']=mixl(dict(NIGHT,moon=.55,catch=.4,rimb=.6),DOOR,o); A['shadow']=(t-f)/(d-f) if t>f else None; cam(A,t,d,(-.55,-11.6,2.55),(-.35,-11.2,2.55),(-.45,0,2.15),(.0,0,2.15),(78,78),(-.8,-.6,2.1),.45)
def s_box(t,d,A):
    A['who']='bns'; k=np.clip(t/.62,0,1); k=1-(1-k)**2.2; th=.62; b=bump(t,th+.03,.02,.05); P=hs(BXP)+hs((2.7,.5,2.5))*(1-k)+hs((0,0,-.0)); jolt=.05*b; A['box']=T4(rot('z',-7-10*(1-k))@rot('y',7*(1-k)),P); g=sm(th+.55,th+1.15,t); A['hand']=(P+hs((-.10,-.90,1.17)))+hs((1.9,.6,2.9))*g*g,-10-16*g,-14*g
    stiff_b(A,t,lean=hs((0,0,-3*b)),head=hs((-3,0,-4*b)),lk=[(0,(-1.,-10,2.2)),(th+.95,(1.1,-1.4,.9)),(th+1.55,(-1.,-10,2.2))]); stiff_n(A,t,head=hs((4,0,3*b)),wide=K((0,46.),(th+.6,46.),(th+.9,38.),(d,38.))); stiff_s(A,t,head=hs((0,2*b,0))); A['mirror']=lambda b_:mir(b_,hs((-.45,.75,.40)),-8,120)
    A['mood']=DOOR; cam(A,t,d,(.45,-11.6,2.45),(.42,-10.7,2.25),(.52,0,1.88),(.50,0,1.74),(80,80),(.4,-.85,1.4),.45,shake=.03*b)
def s_tmrw(t,d,A):
    A['who']='bns'; w,e0=ln('tmrw'),ln('tmrw',0,True); A['box']=T4(rot('z',-7),BXP); lb=lip('b')
    stiff_b(A,t,lk=[(0,(-1.,-10,2.2)),(.18,(.9,-1.7,1.0)),(w-.05,(-3.6,-.9,2.9))],wide=K((0,60.),(.25,66.),(d,66.)),jit=.6); o=float(lb[0]); A['bprm']['open']=.20*o; A['bprm']['smile']=.75-.1*o; A['bprm']['brows']=[(.03+.05*sm(.2,.5,t),14*sm(.2,.6,t))]*2; stiff_n(A,t); stiff_s(A,t); A['mood']=DOOR; cam(A,t,d,(-.30,-8.8,2.0),(-.30,-8.2,2.0),(-.08,0,1.62),(-.08,0,1.68),(82,86),(-1.05,-.85,2.0),.28)
def s_fri(t,d,A):
    A['who']='bns'; w,e0=ln('fri'),ln('fri',0,True); A['box']=T4(rot('z',-7),BXP); stiff_b(A,t); stiff_n(A,t)
    stiff_s(A,t,root=((-2.95,1.15,0.),12),head=K((0,(0,0,0)),(w,(3,0,3)),(e0,(6,0,5)),(d,(7,0,5))),lk=[(0,(-2.9,-10,2.8)),(max(.1,w-.35),(-1.2,-.8,2.2)),(e0-.05,(1.2,-1.2,1.0))],wide=K((0,50.),(w-.2,58.),(e0,44.),(d,40.)),bulb=K((0,.35),(w-.1,.5),(e0,.25),(e0+.35,0.),(d,0.)),bl=(w-.38,)); A['mood']=mixl(DOOR,{k:0. for k in list(DOOR)+['lamp','key','fill','back','win']},sm(d-.42,d-.10,t)*.98); cam(A,t,d,(-2.62,-7.7,2.6),(-2.72,-6.7,2.65),(-2.85,.6,2.40),(-2.90,.6,2.52),(92,98),(-2.95,.65,2.75),.34)
FN=dict(tell=s_tell,shh=s_shh,lean=s_lean,friday=s_friday,bed=s_bed,sneak=s_sneak,look=s_look,ton1=s_ton1,ton2=s_ton2,other=s_other,not1=s_not1,not2=s_not2,what=s_what,who=s_who,idid=s_idid,door=s_door,box=s_box,tmrw=s_tmrw,fri=s_fri)
def at(T):
    NOW[0]=T; n,t,d=where(T); A={'shot':n,'t':t,'_t':t}
    if n in('hook','grew','loud','hug'): old(n,t,d,A); A['bulb']=1.+2.6*float(lip('s')[0]); return A
    FN[n](t,d,A); return A
