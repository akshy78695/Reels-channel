"""How he stands: weight on one leg, the mountain on his raised right palm, gada on the left shoulder; breathing, small shifts, a living head."""
import numpy as np, math
import walk as K
from walk import rot,nrm,X,Y,Z,H,TL,RM,P,sm
FPS=24
def kv(f,ks):
    from scipy.interpolate import PchipInterpolator
    a=np.array(ks,float); return float(PchipInterpolator(a[:,0],a[:,1])(np.clip(f,a[0,0],a[-1,0])))
HIP=lambda t:(0,0,0,0,0,0)
LEFT=lambda t:np.zeros(3)
SHO=lambda t:(0,0)
CHE=lambda t:(0,0,0)
class Stand:
    step=.4; T=1e9
    def foot(s,side,t):
        sg=1 if side=='L' else -1; F=K.FT[side]; pl=np.array([sg*.185,-.085 if side=='L' else .045,0]); Rz=rot(Z,sg*(26 if side=='L' else 20)); return pl+np.array([0,0,F['ank'][2]]),Rz,0,0
    def pelvis(s,t):
        b=math.sin(2*math.pi*t/3.2); h=HIP(t); return np.array([-.040+.006*math.sin(2*math.pi*t/5.1)+h[0],h[1],-.036-.003*b+h[2]]),3+h[3],-2.5+h[4],2+h[5]
l1=lambda n:np.linalg.norm(H[n+'ForeArm']-H[n+'Arm']); l2=lambda n:np.linalg.norm(H[n+'Hand']-H[n+'ForeArm'])
HOLD=lambda t:np.array([.004*math.sin(2*math.pi*t/2.7+.6),.003*math.sin(2*math.pi*t/3.9),.006*math.sin(2*math.pi*t/3.2+.4)])
def arms(s,t,q):
    Rt,sh,n=q['Rt'],q['sh'],q['n']
    if s=='R':
        tg=HAND+HOLD(t); el,h2,_=K.two_bone(sh,tg,l1(n),l2(n),nrm(np.array([-.75,-.35,-.55]))); up=nrm(el-sh); fo=nrm(h2-el); hg=-nrm(np.cross(up,fo)); return up,fo,hg,np.array([.04,.0,1.]),nrm(np.array([-.62,-.62,-.05]))
    tg=sh+Rt@(np.array([.115,-.215,-.165])+LEFT(t)); el,h2,_=K.two_bone(sh,tg,l1(n),l2(n),nrm(np.array([.55,.5,-.8]))); up=nrm(el-sh); fo=nrm(h2-el); hg=-nrm(np.cross(up,fo)); return up,fo,hg,nrm(np.array([-1.,.25,.15])),nrm(np.array([-.05,-.85,.45]))
_s=H['RightArm']; HAND=np.array([_s[0]-.105,-.15,_s[2]+.050+.845*(l1('Right')+l2('Right'))])
def body(f,head):
    t=(f-1)/FPS; g=Stand(); a_,b_=SHO(t); K.CLAV.update(R=13+a_,L=b_); K.CHEST[:]=CHE(t)
    K.CURL2.update(Right={'Thumb':(-6,2,4),'Index':(-6,8,10),'Middle':(-4,9,11),'Ring':(-4,10,12),'Pinky':(-6,12,12)},Left={'Thumb':(18,26,22),'Index':(58,72,42),'Middle':(62,76,46),'Ring':(64,78,48),'Pinky':(64,80,50)})
    K.LIVE=t; return K.pose(g,t,arms=arms,head=lambda _:head,still=t)
def palm(M,side='Right'):
    """middle of the palm and its up direction"""
    n=side; p=lambda q:M[q][:3,3]; c=p(n+'HandMiddle1')*.50+p(n+'Hand')*.35+p(n+'HandIndex1')*.15; R=M[n+'Hand'][:3,:3]@K.RM[n+'Hand'][:3,:3].T; return c,nrm(R@K.palm0(n)),R
