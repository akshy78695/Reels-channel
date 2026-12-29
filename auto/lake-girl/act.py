"""What she does: the walk (5.7 s, running through shots A and B) and the stand (shot C). Gives the body pose for any frame, plus head, eyes and face."""
import numpy as np, math
import walk as K
from walk import rot,nrm,X,Y,Z,H,TL,RM,P,sm
FPS=24; NW=137; NS=103; PRE=44
G=K.Gait(step=.46,T=1.10); PH0=.34          # phase the walk starts on
ST_Y=-(2*G.step)*(NW/FPS+PH0)/G.T           # where she stands in shot C
def wave(t,*ks): return sum(a*math.sin(2*math.pi*t/T+p) for a,T,p in ks)
def carry(lift=0.,fwd=0.,steady=1.):
    """left hand holds a diya on its open palm in front of her"""
    def f(s,t,q):
        if s!='L': return None
        Rt,sh,sg,off,n=q['Rt'],q['sh'],q['sg'],q['off'],q['n']; l1=np.linalg.norm(H[n+'ForeArm']-H[n+'Arm']); l2=np.linalg.norm(H[n+'Hand']-H[n+'ForeArm']); L=lift(t) if callable(lift) else lift
        Ry=rot(Z,.4*math.degrees(math.atan2(Rt[1,0],Rt[0,0])))
        tg=sh+Ry@np.array([-.060,-.235-fwd-.02*L/.1*0,-.165+L]); bob=off[2]+.030; tg[2]-=.55*bob*steady; el,h2,_=K.two_bone(sh,tg,l1,l2,nrm(Ry@np.array([.42,.55,-.75]))); up=nrm(el-sh); fo=nrm(h2-el); hg=-nrm(np.cross(up,fo)); fing=nrm(Ry@np.array([-.42,-.90,.05])); palm=np.array([-.10,.05,1.]); return up,fo,hg,palm,fing
    return f
def both(lift):
    """shot C: left hand holds the diya, right hand shelters the flame"""
    c=carry(lift,0,0)
    def f(s,t,q):
        if s=='L': return c(s,t,q)
        Rt,sh,n=q['Rt'],q['sh'],q['n']; l1=np.linalg.norm(H[n+'ForeArm']-H[n+'Arm']); l2=np.linalg.norm(H[n+'Hand']-H[n+'ForeArm']); L=lift(t) if callable(lift) else lift; u=RH(t)
        a=sh+Rt@np.array([-.055,-.045,-.415]); b=sh+Rt@np.array([.120,-.250,-.150+L]); tg=a*(1-u)+b*u+np.array([0,-.05,0])*math.sin(math.pi*u); el,h2,_=K.two_bone(sh,tg,l1,l2,nrm(Rt@np.array([-.55,.45,-.8]))); up=nrm(el-sh); fo=nrm(h2-el); hg=-nrm(np.cross(up,fo))
        fing=nrm(np.array([.10,-.12,-1.])*(1-u)+np.array([.50,-.55,.62])*u); palm=nrm(np.array([1.,.2,0])*(1-u)+np.array([.86,.10,-.45])*u); return up,fo,hg,palm,fing
    return f
RH=lambda t:0.
def walk_pose(f):
    """f: frame number, 1..NW; before 1 she is already walking"""
    t=(f-1)/FPS+PH0; g=G; K.CURL2.update(Left={'Thumb':(2,4,4),'Index':(-3,3,4),'Middle':(-3,3,4),'Ring':(-1,4,5),'Pinky':(1,7,6)})
    return K.pose(g,t,arms=carry(),head=lambda _:head_walk(f))
def kv(f,ks):
    from scipy.interpolate import PchipInterpolator
    a=np.array(ks,float); return float(PchipInterpolator(a[:,0],a[:,1])(np.clip(f,a[0,0],a[-1,0])))
# head: (yaw to her left +, nod down +, tilt)
HY=[(1,16),(20,20),(38,14),(52,-2),(70,-6),(96,-7),(112,-4),(137,-8)]; HP=[(1,5),(24,6),(48,1),(70,0),(84,3),(100,-1),(120,2),(137,0)]; HR_=[(1,1),(40,-1),(64,3),(90,5),(118,1),(137,3)]
def head_walk(f): return kv(f,HY),kv(f,HP),kv(f,HR_)
class Stand:
    """standing easy: weight on her right leg, breathing, a small shift as she speaks"""
    def foot(s,side,t):
        sg=1 if side=='L' else -1; F=K.FT[side]; pl=np.array([sg*.062+(.012 if side=='L' else 0),-.055 if side=='L' else .025,0]); Rz=rot(Z,sg*(15 if side=='L' else 8)); return np.array([0,ST_Y,0])+pl+np.array([0,0,F['ank'][2]]),Rz,0,0
    def pelvis(s,t):
        u=sm(.2,1.5,t)*(1-.55*sm(2.4,3.6,t)); return np.array([-.016-.006*u,ST_Y-.012+.004*u,-.020-.0015*math.sin(2*math.pi*t/3.4)]),2-3*u,-2.6-1.2*u,3
    step=.4; T=1e9
def stand_pose(f):
    """f: 1..NS"""
    t=(f-1)/FPS; global RH
    RH=lambda _:sm(.15,1.25,t)
    K.CURL2.update(Left={'Thumb':(2,4,4),'Index':(-3,3,4),'Middle':(-3,3,4),'Ring':(-1,4,5),'Pinky':(1,7,6)}); g=Stand(); g.T=1e9
    lift=lambda _:.012+.060*sm(.2,1.4,t)+.004*math.sin(2*math.pi*t/3.4)
    K.LIVE=t; return K.pose(g,t,arms=both(lift),head=lambda _:head_stand(f),still=t)
SY=[(1,-6),(14,3),(26,6),(40,0),(54,-3),(80,-2),(103,-3)]; SP=[(1,3),(14,10),(28,9),(40,2),(50,-1),(60,1),(74,4),(103,3)]; SR=[(1,2),(26,4),(44,-2),(62,-6),(103,-7)]
def head_stand(f): return kv(f,SY),kv(f,SP),kv(f,SR)
