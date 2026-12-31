"""What everyone does, by time in seconds. One place for all the acting."""
from toy import *
import bear as BR,nana as NN
from scipy.interpolate import PchipInterpolator
FPS=24; NF=272; T1,T2,T3,TN,T4_=.12,2.60,4.46,6.45,9.80; CB,CC,CD=2.62,4.50,6.30   # line starts, cut times
L=dict(np.load('/home/user/out/lips.npz'))
_c={}
def kv(t,K):
    k=id(K) if isinstance(K,tuple) else None; x=np.array([q[0] for q in K],float); y=np.array([q[1] for q in K],float); return PchipInterpolator(x,y,axis=0)(np.clip(t,x[0],x[-1]))
def lip(w,t): i=int(np.clip(round(t*FPS),0,len(L[w])-1)); return L[w][i]
def bump(t,c,a,b): return math.exp(-((t-c)/(a if t<c else b))**2)
def blink(t,B):
    v=0
    for c in B: d=t-c; v=max(v,min(1,max(0,1+d/.08)) if d<0 else min(1,max(0,1-(d-.05)/.15)))
    return v*v*(3-2*v)
def look(e,tg,b,P,j):
    x,y=e.aim(tg); return np.clip(x+j[0],-26,26),np.clip(y+j[1],-22,22)
def saccade(t,seed): r=np.random.default_rng(int(t*1.9)*31+seed).normal(size=2); return r*np.array([1.3,.8])
def cut3(t,A,B,C_,D): return A if t<CB else B if t<CC else C_ if t<CD else D
BP=np.array([-1.00,-.10,0.]); NP0=np.array([1.10,.62,0.]); SP=np.array([-2.95,1.35,0.])
R=lambda M,p:(M@np.append(p,1))[:3]
def bhead(t): return kv(t,[(0,(17,4,2)),(.28,(16,6,2)),(.62,(-9,26,7)),(1.5,(-8,24,9)),(2.2,(-4,20,12)),(2.61,(-3,19,12)),(2.62,(4,20,3)),(3.2,(3,18,2)),(3.7,(6,20,5)),(4.35,(-4,16,8)),(4.49,(-3,15,7)),(4.5,(-4,-6,-2)),(4.8,(-5,-34,-6)),(5.5,(-3,-36,-8)),(6.0,(-2,-30,-4)),(6.29,(-2,-22,-2)),(6.3,(-3,4,1)),(6.9,(-4,6,2)),(7.25,(3,6,7)),(8.0,(-4,9,6)),(9.0,(2,6,7)),(9.45,(9,1,6)),(9.75,(-9,7,3)),(10.7,(-11,9,4)),(11.0,(-4,7,6)),(11.35,(13,1,7))])
def nhead(t): return kv(t,[(0,(14,-22,-8)),(.9,(17,-26,-10)),(1.6,(18,-26,-11)),(2.0,(13,-20,-5)),(2.61,(12,-20,-5)),(2.62,(16,-18,-6)),(3.6,(20,-20,-9)),(4.49,(17,-14,-5)),(6.29,(10,-6,-2)),(6.3,(8,-2,-6)),(7.0,(12,-5,-10)),(7.7,(10,-2,-9)),(8.15,(8,5,-6)),(8.55,(10,-7,-8)),(8.95,(9,4,-7)),(9.5,(8,0,-8)),(9.9,(12,-6,-9)),(10.5,(11,-5,-9)),(10.95,(6,14,-3)),(11.35,(9,17,-2))])
def lean(t): return kv(t,[(0,(3,0,0)),(.7,(0,3,0)),(2.6,(0,3,0)),(2.62,(3,3,6)),(3.1,(5,5,10)),(4.3,(4,5,9)),(4.49,(2,4,6)),(4.5,(2,0,0)),(4.9,(0,-6,-16)),(6.29,(0,-3,-8)),(6.3,(2,2,2)),(6.95,(2,3,2)),(7.3,(4,6,3)),(8.2,(2,6,4)),(9.6,(3,5,3)),(10.0,(0,8,5)),(11.0,(1,8,5)),(11.35,(5,7,3))])
OVER=np.array([(-.42,-.10,.08),(-.92,.10,.22),(-1.42,.42,.16),(-1.86,.70,-.14),(-2.16,.78,-.58),(-2.30,.62,-1.00)])
CURL=np.array([(.26,-.22,-.20),(.62,-.26,-.30),(.98,-.22,-.26),(1.28,-.14,-.06),(1.42,-.08,.24),(1.32,-.06,.52)])
HUGW=np.array([(.98,.12,2.14),(.56,.60,1.70),(-.06,.80,1.50),(-.66,.56,1.35),(-.90,-.04,1.17),(-.70,-.50,1.06)])
def at(t,s):
    NP=NP0+np.array([.30,.06,0.] if t>=CD else [.30,.04,0.] if t<CB else [.08,.0,0.]); A={}; sq=kv(t,[(0,0),(7.1,0),(7.45,1),(8.0,.75),(8.4,1.),(9.6,.8),(10.1,1.),(11.35,.9)]); br=math.sin(t*2*math.pi/2.9); brn=math.sin(t*2*math.pi/3.7+1); lb=lip('b',t); ln=lip('n',t); ob=float(lb[0])**.8*.88; on=float(ln[0])**.8*.85
    # ---------------- Barley
    sc=np.diag([1+.012*br,1+.018*br,1+.006*br]); h=bhead(t); hl=bhead(t-.10); hv=(np.array(h)-np.array(bhead(t-.05)))/.05 if abs(t-CB)>.06 and abs(t-CC)>.06 and abs(t-CD)>.06 else np.zeros(3); nod=ob*2.2; lx,ly,lz=lean(t); same=(sum(t>=c for c in(CB,CC,CD))==sum(t-.10>=c for c in(CB,CC,CD))); lag=(np.array(h)-np.array(hl))*(.55 if same else 0)
    root=T4(rot('z',10),BP); kick=lambda k:5*math.sin(t*2*math.pi/1.25+k)*(1-.7*sm(6.6,7.2,t)); tw=8*bump(t,.62,.08,.16)*math.sin(t*50)
    A['bear']={'root':root,'hips':(E(0,ly*.35,0),None),'chest':(E(lx,ly*.65,lz)@sc,np.array([0,0,.010*br])),'head':(E(h[0]+nod,h[2],h[1]-lz*.4)@(np.eye(3)*1.10),None),'earL':(E(-lag[0]*.9,-lag[2]*1.1+tw*.4,-lag[1]*.7),None),'earR':(E(-lag[0]*1.2,-lag[2]*1.5-tw*.6-4*sq,-lag[1]*.9),None),'legL':(E(kick(0),0,3+kick(0)*.4),None),'legR':(E(kick(2.4),0,-3+kick(2.4)*.4),None),'footL':(E(kick(-.9)*1.3,0,0),None),'footR':(E(kick(1.5)*1.3,0,0),None)}
    ch=lambda b:b.M['chest']
    up=kv(t,[(0,.0),(.35,.0),(.75,.16),(2.0,.18),(2.61,.12),(2.62,.0),(6.29,.0),(6.3,.05),(7.4,-.04),(9.5,-.08),(10.0,.03),(11.35,0)]); wob=2.5*math.sin(t*3.1)+lag[1]*.4
    A['tagb']=lambda b:ch(b)@T4(E(-14-70*up,wob*.6,wob),(0,-.93-.25*up,1.25+up)); A['bend']=.05+.05*sq
    reach=kv(t,[(0,0),(2.62,.35),(3.05,1),(3.7,1.0),(4.3,.8),(4.49,.7),(4.5,0),(12,0)]); pt=kv(t,[(0,0),(4.5,.2),(4.85,1),(5.9,1),(6.29,.6),(6.3,0),(12,0)])
    def bhand(b,n):
        g=lambda q:(ch(b)@T4(E(-14-70*up,wob*.6,wob),(0,-.93-.25*up,1.25+up))@np.array([q*.36,.02,-.46,1]))[:3]; hl_,hr=g(1),g(-1)
        tg=(A['tagn'](n)@np.array([-.47,-.04,-1.02,1]))[:3]; hl_=hl_*(1-reach)+tg*reach; ps=R(root,(-1.02,-.34,1.30)); hr=hr*(1-pt)+ps*pt; return {'L':hl_,'R':hr}
    A['bhand']=bhand; bb=blink(t,(.56,2.05,3.5,4.72,6.62,7.36,8.75,9.70,10.98))
    wl=kv(t,[(0,33),(.3,30),(.75,58),(2.2,54),(2.62,46),(4.4,54),(4.6,46),(5.2,54),(6.2,50),(6.3,54),(7.1,60),(7.7,56),(8.8,50),(9.3,44),(9.8,60),(10.9,60),(11.35,40)]); up_=wl*(1-bb)+(-13.5)*bb; lo=-41*(1-bb)+(-12)*bb; A['blo']=lo; sad=kv(t,[(0,6),(.7,12),(2.6,14),(2.7,2),(4.5,2),(6.3,12),(8,20),(11.35,26)]); bu=kv(t,[(0,.0),(.7,.075),(2.2,.06),(2.62,.03),(3.2,.06),(4.5,.03),(4.9,.07),(6.2,.05),(6.3,.07),(7.2,.09),(8.5,.03),(9.8,.08),(10.8,.085),(11.35,.02)])
    sm_=kv(t,[(0,.05),(.7,.12),(2.2,-.3),(2.7,.25),(4.4,.2),(4.8,.35),(6.2,.3),(6.3,.1),(7.3,.15),(8.3,-.9),(9.7,-.7),(11.35,-1.5)]); A['bprm']=dict(open=ob,wide=float(lb[1]),smile=sm_*(1-.4*ob),puff=0,lids=[(up_,lo,sad),(up_,lo,-sad)],brows=[(bu,sad*1.3)]*2)
    # ---------------- Nana
    q=nhead(t); nl=nhead(t-.14); sameN=(sum(t>=c for c in(CB,CC,CD))==sum(t-.14>=c for c in(CB,CC,CD))); nlag=(np.array(q)-np.array(nl))*(1. if sameN else 0); ex=on*2.0; sway=1.2*math.sin(t*1.1); nroot=T4(rot('z',-24),NP); ld=kv(t,[(0,0),(6.3,0),(7.3,1),(12,1)])
    fl=4*math.sin(t*1.7)+7*bump(t,1.95,.12,.35)-9*bump(t,10.9,.15,.6); droop=kv(t,[(0,0),(1.7,0),(2.3,8),(6.3,4),(8.0,8),(9.6,10),(11.35,20)])
    A['nana']={'root':nroot,'hips':(E(0,-2*ld,0),None),'chest':(E(3+2*ld,-3*ld+sway*.4,sway)@np.diag([1+.010*brn,1+.014*brn,1.]),np.array([0,0,.012*brn])),'head':(E(q[0]+ex,q[2],q[1]),None),'earL':(E(0,droop-nlag[2]*.8,-14-fl-nlag[1]*1.3),None),'earR':(E(0,-droop-nlag[2]*.8,14+fl-nlag[1]*1.3),None),'eartipL':(E(0,droop*.6-nlag[2]*.6,-6-fl*1.2-nlag[1]*1.2),None),'eartipR':(E(0,-droop*.6-nlag[2]*.6,6+fl*1.2-nlag[1]*1.2),None)}
    A['nhand']={'L':R(nroot,(1.16,-1.12,1.0)),'R':R(nroot,(-1.02,-1.02,.98))}
    def trunk(n):
        H=n.M['head']; a=[R(H,p) for p in NN.TR[:3]]; Rz=nroot[:3,:3]; w=np.array([.03*math.sin(t*1.9+i*.6)*i for i in range(6)])
        curl=[a[2]+Rz@(CURL[i]+np.array([w[i]*.4,0,w[i]])) for i in range(6)]
        if t<CD: k=sm(5.4,6.3,t); return np.array(a+curl)
        o=[a[2]+OVER[i] for i in range(6)]; W=BP+HUGW*np.array([1-.035*sq,1-.05*sq,1.])+np.array([lz*.004,0,.01*br]); out=[]
        for i in range(6): u=sm(CD-.15+.05*i,CD+.62+.09*i,t); arc=np.array([-.10,.16,.10])*math.sin(math.pi*u); out.append(o[i]*(1-u)+W[i]*u+arc)
        tip=kv(t,[(0,0),(7.6,0),(7.85,1),(8.05,0),(8.35,1),(8.6,0),(12,0)]); out[5]=out[5]+np.array([-.03,-.10,.05])*tip; out[4]=out[4]+np.array([-.03,-.02,.02])*tip
        return np.array(a+out)
    A['trunk']=trunk; nb=blink(t,(1.05,1.92,3.35,5.5,6.75,7.62,8.62,9.62,10.88)); nu=kv(t,[(0,30),(1.6,32),(2.0,46),(2.61,44),(2.62,34),(4.4,30),(6.3,34),(7.2,28),(8.0,40),(9.4,30),(10.3,38),(10.9,26),(11.35,20)]); nlid=nu*(1-nb)+(-12.5)*nb; nlo=-32*(1-nb)-11.5*nb; ns=kv(t,[(0,8),(1.7,8),(2.2,16),(4.4,10),(6.3,14),(8,20),(11.35,24)]); nbr=kv(t,[(0,.04),(1.5,.05),(2.0,.12),(2.6,.10),(3.5,.05),(6.3,.09),(7.3,.05),(8.2,.12),(9.5,.05),(10.2,.10),(11.35,.03)]); nsm=kv(t,[(0,.8),(1.5,.8),(2.1,.05),(2.61,.05),(2.62,.35),(4.4,.2),(6.3,.45),(7.3,.55),(8.1,.0),(9.6,-.1),(11.35,-.6)])
    A['nprm']=dict(open=on,smile=nsm*(1-.3*on),lids=[(nlid,nlo,ns),(nlid,nlo,-ns)],brows=[(nbr,ns*1.2)]*2)
    # ---------------- eyes: who looks where
    beye=R(root,(0,-.75,2.2)); neye=R(nroot,(-.15,-1.05,3.35)); tagN=R(nroot,(0,-1.25,1.5)); tagB=R(root,(0,-1.15,.85)); sarge=SP+np.array([.3,-.6,2.6]); lens=np.array([0,-10,2.8]); away=np.array([3.4,-5.0,.6])
    def pick(K):
        i=max(k for k in range(len(K)) if K[k][0]<=t+1e-6); p=np.asarray(K[i][1],float)
        if i and t-K[i][0]<.085 and not any(abs(K[i][0]-c)<.02 for c in(CB,CC,CD)): u=(t-K[i][0]+.04)/.125; p=np.asarray(K[i-1][1],float)*(1-u)+p*u
        return p
    A['blook']=pick([(0,tagB),(.42,neye),(1.55,tagB),(1.95,neye),(CB,tagN),(3.62,neye),(CC,neye),(4.62,sarge),(5.75,neye),(CD,neye),(7.1,tagB+np.array([-.6,.3,.4])),(7.7,neye),(9.05,tagB),(9.62,neye),(11.0,tagB)])
    A['nlook']=pick([(0,beye),(1.70,tagB),(2.05,beye),(CB,beye),(3.2,tagN),(3.8,beye),(CC,beye),(4.9,sarge),(CD,beye),(8.05,tagB),(8.5,beye),(10.86,away)])
    A['slook']=pick([(0,beye),(CC,beye),(4.95,lens*.3+beye*.7),(5.35,lens),(6.0,beye),(CD,beye),(9.7,neye)]); A['bjit']=saccade(t,3); A['njit']=saccade(t,9)*.7
    # ---------------- Sarge: proud of being loud
    j=bump(t,5.42,.06,.30); jj=math.exp(-max(0,t-5.42)*5)*math.sin(max(0,t-5.42)*38)*(t>5.42); A['sarge']={'root':T4(rot('z',26),SP+np.array([0,0,.10*j])),'body':(E(-3*j,1.5*jj,0),None),'head':(E(kv(t,[(0,6),(4.8,6),(5.1,-2),(5.42,-10),(5.9,2),(6.3,8),(12,10)]),2.5*jj+kv(t,[(0,0),(4.5,0),(5,8),(6,-4),(12,0)]),kv(t,[(0,18),(4.5,16),(4.95,2),(5.6,-6),(6.2,4),(6.3,22),(12,24)])),None),'key':(E(0,t*70,0),None),'armL':(E(-6-60*sm(5.2,5.45,t)*(1-sm(5.9,6.25,t)),0,0),None),'armR':(E(-6-60*sm(5.22,5.47,t)*(1-sm(5.9,6.25,t)),0,0),None)}
    sb=blink(t,(1.4,4.85,6.05,8.1,10.4)); su=kv(t,[(0,34),(4.7,34),(5.3,58),(5.9,52),(6.2,36),(12,30)]); A['sprm']=dict(lids=[(su*(1-sb)-6*sb,-34*(1-sb)-6*sb,0)]*2)
    lift=reach*1.; A['tagn']=lambda n:n.M['chest']@T4(E(-9-16*lift+1.5*math.sin(t*2.1),0,-10*lift),(0,-1.10,2.10)); A['tags']=lambda g:g.M['body']@T4(E(-3-14*max(0,jj),6*jj,0),(0,-.62,1.88))
    # ---------------- cameras
    u=t/CB; cA=dict(loc=(.05-.10*u,-10.6+.5*u,2.75),to=(.06,0,2.06-.02*u),lens=77,foc=(-.75,-.75,2.0),fs=.23)
    u=(t-CB)/(CC-CB); cB=dict(loc=(.95-.10*u,-9.8+.25*u,2.20),to=(.12,0,1.88),lens=82,foc=(.25,-.75,1.8),fs=.24)
    u=(t-CC)/(CD-CC); cC=dict(loc=(-1.05,-9.9+.35*u,2.45),to=(-2.02,.6,1.90+.02*u),lens=88,foc=(-2.3,.6,2.2),fs=.52)
    u=np.clip((t-CD)/(11.35-CD),0,1); e=u*u*(3-2*u); cD=dict(loc=(-.55+.15*e,-10.0+1.0*e,2.55),to=(-.02-.08*e,0,1.94-.02*e),lens=81+4*e,foc=(-.6,-.7,2.1),fs=.23)
    A['cam']=cut3(t,cA,cB,cC,cD); return A
