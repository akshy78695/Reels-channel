"""Her walk, worked out from how people really walk: planted feet (heel, flat, ball, toe-off), legs solved from the feet,
weight over the standing leg, hips leading, chest and arms answering the other way, a steady head. Numpy only."""
import numpy as np, math, pickle
import han, stylise as S
from stylise import sm, P
BN=S.D['bones']; H={k[len(P):]:v['h'].astype(float) for k,v in BN.items()}; TL={k[len(P):]:v['t'].astype(float) for k,v in BN.items()}; RM={k[len(P):]:v['m'].astype(float) for k,v in BN.items()}; PAR={k[len(P):]:(v['p'][len(P):] if v['p'] else None) for k,v in BN.items()}
ORDER=list(H)
def nrm(v): return v/(np.linalg.norm(v)+1e-12)
def rot(ax,deg):
    a=math.radians(deg); x,y,z=nrm(np.asarray(ax,float)); c,s=math.cos(a),math.sin(a); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
X,Y,Z=np.eye(3)
def basis(d,h): d=nrm(d); h=nrm(h-d*h.dot(d)); return np.stack([d,h,np.cross(d,h)],1)
def turn(d0,h0,d1,h1): return basis(d1,h1)@basis(d0,h0).T
def two_bone(a,c,l1,l2,pole):
    """joint between a and c, bending toward pole direction"""
    v=c-a; L=np.linalg.norm(v); mx=(l1+l2)*.9985; over=L>mx; L_=min(L,mx); d=v/L; x=(l1*l1-l2*l2+L_*L_)/(2*L_); h=math.sqrt(max(0,l1*l1-x*x)); p=nrm(pole-d*pole.dot(d)); return a+d*x+p*h,a+d*L_,over
# foot numbers from the mesh
_c=S.BODY; FT={}
for s,n in (('L','Left'),('R','Right')):
    w=S.W(P+n+'Foot')+S.W(P+n+'ToeBase'); k=(w>.6)&(S.W('body')>0); q=_c[k]; hl=q[q[:,2]<.02]; FT[s]=dict(ank=H[n+'Foot'],heel=np.array([H[n+'Foot'][0],hl[:,1].max()-.010,0]),ball=np.array([H[n+'ToeBase'][0],H[n+'ToeBase'][1],0]),toe=np.array([H[n+'ToeBase'][0],q[:,1].min(),0]),joint=H[n+'ToeBase'])
def smooth5(t): t=np.clip(t,0,1); return t*t*t*(t*(6*t-15)+10)
def lerp_keys(t,ks):
    """smooth (monotone cubic) curve through (time,value) keys"""
    from scipy.interpolate import PchipInterpolator
    a=np.array(ks,float); return float(PchipInterpolator(a[:,0],a[:,1])(np.clip(t,a[0,0],a[-1,0])))
PITCH=[(0,17),(.035,12),(.085,0),(.36,0),(.45,-4),(.54,-13),(.62,-41),(.68,-60),(.76,-43),(.85,-6),(.93,10),(1,17)]     # + toes up
Q=[.5358,-.0326,.0115,.389,-.0135,.61]      # fitted to recorded walks, see gaitcmp.py
class Gait:
    def __init__(s,step=.47,T=1.10,width=.048,toeout=6,sway=1.0,start=(0,0),stops=None,fps=24,seed=3):
        s.step,s.T,s.w,s.to,s.sway,s.fps=step,T,width,toeout,sway,fps; s.start=np.array([*start,0.]); rng=np.random.default_rng(seed); s.jit=rng.normal(size=(400,4)); s.DS=.62
    def foot(s,side,t):
        """world position of the ankle, pitch (deg), toe bend, for a foot at time t (seconds). left foot strikes at phase 0."""
        off=0 if side=='L' else .5; ph=t/s.T-off; n=math.floor(ph); f=ph-n; sg=1 if side=='L' else -1
        def plant(k):
            j=s.jit[(2*k+(0 if side=='L' else 1))%400]; return np.array([sg*(s.w+.004*j[0]),-(2*s.step)*(k+off)+.010*j[1],0]),sg*(s.to+1.2*j[2])
        def pose(pl,yaw,pitch):
            """ankle for a foot on its print with this pitch: heel pivot for toes up, ball pivot for heel up"""
            F=FT[side]; Rz=rot(Z,yaw); piv=F['heel'] if pitch>=0 else F['joint']; Rx=rot(X,-pitch)       # -Y is forward: +pitch lifts toes
            org=F['ank']*np.array([1,1,0]); q=Rx@(F['ank']-piv)+piv-org; return pl+Rz@q,Rz@Rx
        p0,y0=plant(n); p1,y1=plant(n+1); pit=lerp_keys(f,PITCH)
        TO=s.DS
        if f<=TO: a,R=pose(p0,y0,pit); toe=max(0,-pit) if pit<0 else 0
        else:
            u=(f-TO)/(1-TO); a0,_=pose(p0,y0,lerp_keys(TO,PITCH)); a1,_=pose(p1,y1,lerp_keys(1,PITCH)); e=1e-3; v0=(a0-pose(p0,y0,lerp_keys(TO-e,PITCH))[0])/e; v1=(pose(p1,y1,lerp_keys(e,PITCH))[0]-a1)/e
            v0,v1=v0*(1-TO),v1*(1-TO); h=lambda u,p,q,a,b:(2*u**3-3*u**2+1)*p+(u**3-2*u**2+u)*a+(-2*u**3+3*u**2)*q+(u**3-u**2)*b
            a=h(u,a0,a1,v0,v1*1.0); a[2]+=.012*math.sin(math.pi*u)**2; a[0]+=sg*.010*math.sin(math.pi*u); R=rot(Z,y0+(y1-y0)*smooth5(u))@rot(X,-pit); toe=58*(1-smooth5(u*2.4)) if u<.42 else 0
            F=FT[side]; tr=R@rot(X,-toe); lowp=lambda:min((a+R@(F['heel']+[0,.012,0]-F['ank']))[2],(a+R@(F['ball']-F['ank']))[2],(a+R@(F['ball']-F['ank'])+tr@(F['toe']-F['ball']))[2])
            e=.014*math.sin(math.pi*u)**.8-lowp(); k_=.006; a[2]+=k_*math.log1p(math.exp(np.clip(e/k_,-40,40)))*min(1,min(u,1-u)*14)
        return a+s.start,R,toe,f
    def pelvis(s,t):
        c=2*math.pi*t/s.T; w=s.sway; j=s.jit[int(t/s.T*2)%400]
        # left foot strikes at 0: standing on the left from .12 to .5
        x=.021*w*math.sin(c-.42); y=-(2*s.step)*(t/s.T)+Q[0]*s.step+Q[4]*math.sin(2*c+Q[5]); z=Q[1]+Q[2]*math.cos(2*(c-2*math.pi*Q[3]))
        yaw=-6.5*w*math.cos(c-.10)*1.0; roll=5.2*w*math.sin(c-.15)+1.0*w*math.sin(2*c); tilt=5+1.2*math.sin(2*c+.5)
        return s.start+np.array([x,y,z]),yaw,roll,tilt
def fk(M,names,R,par=None):
    pass
def pose(g,t,arms=None,head=None,still=None):
    """dict bone -> 4x4 armature-space matrix at time t"""
    c=2*math.pi*t/g.T; A=1. if still is None else 0.; br=0. if still is None else math.sin(2*math.pi*still/3.4); off,yaw,roll,tilt=g.pelvis(t); M={}
    def put(b,R,h): m=np.eye(4); m[:3,:3]=R@RM[b][:3,:3]; m[:3,3]=h; M[b]=m; return R
    def child_head(b): p=PAR[b]; return (M[p]@np.linalg.inv(RM[p])@np.append(H[b],1))[:3]
    # roll>0: left hip up (weight on the left leg)
    Rp=rot(Z,yaw)@rot(Y,-roll)@rot(X,tilt); hip=H['Hips']+off; WR={'Hips':put('Hips',Rp,hip)}
    # chest: answers the hips, stays upright
    ty=6.0*A*math.cos(c-.28); tr=-2.6*A*math.sin(c-.05)+(1-A)*1.6; tl=1.5+.8*A*math.sin(2*c+1.2)-br*.7
    ch=CHEST; Rt=rot(Z,ty+ch[0])@rot(Y,-tr-ch[1])@rot(X,tl+ch[2])
    from scipy.spatial.transform import Rotation as Ro, Slerp
    sl=Slerp([0,1],Ro.from_matrix([Rp,Rt])); 
    for b,u in (('Spine',.33),('Spine1',.68),('Spine2',1.0)): WR[b]=put(b,sl(u).as_matrix(),child_head(b))
    hd=head(t) if head else (0,0,0)      # yaw, pitch, roll asked for
    Rh=rot(Z,hd[0]+.9*A*math.cos(c-.6))@rot(Y,-hd[2]-.8*A*math.sin(c-.5))@rot(X,hd[1]+.7*A*math.sin(2*c+2.0))
    sl2=Slerp([0,1],Ro.from_matrix([Rt,Rh])); WR['Neck']=put('Neck',sl2(.45).as_matrix(),child_head('Neck')); WR['Head']=put('Head',Rh,child_head('Head'))
    over=False
    for s,n in (('L','Left'),('R','Right')):
        a,Rf,toe,f=g.foot(s,t); sg=1 if s=='L' else -1
        h=child_head(n+'UpLeg'); l1=np.linalg.norm(H[n+'Leg']-H[n+'UpLeg']); l2=np.linalg.norm(H[n+'Foot']-H[n+'Leg'])
        fw=Rf@np.array([0,-1,0]); fw[2]=0; pole=nrm(nrm(fw)*.7+Rp@np.array([0,-1,0])*.6+np.array([-sg*.10,0,0])); k,a2,ov=two_bone(h,a,l1,l2,pole); over|=ov
        hinge=np.cross(k-h,pole); r0=np.cross(H[n+'Leg']-H[n+'UpLeg'],np.array([0,-1.,0])); put(n+'UpLeg',turn(H[n+'Leg']-H[n+'UpLeg'],r0,k-h,hinge),h)
        hg2=np.cross(a2-k,pole); r1=np.cross(H[n+'Foot']-H[n+'Leg'],np.array([0,-1.,0])); put(n+'Leg',turn(H[n+'Foot']-H[n+'Leg'],r1,a2-k,hg2),k); put(n+'Foot',Rf,a2)
        put(n+'ToeBase',Rf@rot(X,-toe) if toe else Rf,child_head(n+'ToeBase')); tb=[b for b in ORDER if PAR[b]==n+'ToeBase']
        # arm: swings with the opposite leg, a little late, elbow and wrist trailing
        ph=c+(math.pi if s=='R' else 0)      # left arm is back when the left foot strikes
        cl=n+'Shoulder'; Rc=Rt@rot(Z,sg*1.5*A*math.cos(ph))@rot(Y,sg*(4-br*.8)+CLAV.get(s,0)); put(cl,Rc,child_head(cl)); sh=child_head(n+'Arm')
        sw=-math.cos(ph-.22); sw2=-math.cos(ph-.62)       # +1 forward
        fl=1+19*sw; el=13+10*(sw2+1); ab=7.5+1.2*math.cos(ph*2)
        Ru=Rt@rot(Z,-sg*6)
        up=Ru@rot(X,-fl)@rot(Y,-sg*ab)@np.array([0,0,-1.]); hg=Ru@rot(Z,-sg*22)@np.array([1.,0,0]); hg=nrm(hg-up*hg.dot(up)); fo=rot(hg,-el)@up
        u0=H[n+'ForeArm']-H[n+'Arm']; f0=H[n+'Hand']-H[n+'ForeArm']; h0=nrm(np.cross(np.array([0,-1.,0]),u0))*(1) ; h0=nrm(np.cross(u0,np.array([0,-1.,0])))
        palm=Ru@np.array([-sg*1.,.25,0]); wr=6*(-math.sin(ph-.9))
        if arms: q=arms(s,t,dict(Rt=Rt,sh=sh,up=up,fo=fo,hg=hg,palm=palm,off=off,M=M,n=n,sg=sg)); 
        else: q=None
        hand=None
        if q: up,fo,hg,palm,hand=q
        put(n+'Arm',turn(u0,h0,up,-hg),sh); e=child_head(n+'ForeArm')
        # forearm: half the wrist's turn
        f_h0=nrm(np.cross(f0,np.array([0,-1.,0]))); R_fa=turn(f0,f_h0,fo,-hg); hd0=TL[n+'Hand']-H[n+'Hand']; p0=palm0(n); hdir=hand if hand is not None else rot(hg,-wr-6)@fo; Rhand=turn(hd0,p0,hdir,palm)
        tw=twist(R_fa,Rhand,fo); R_fa=rot(fo,tw*.62)@R_fa; put(n+'ForeArm',R_fa,e); put(n+'Hand',Rhand,child_head(n+'Hand'))
    # fingers and anything left: follow the parent, with a soft curl
    for b in ORDER:
        if b in M: continue
        p=PAR[b]; m=M[p]@np.linalg.inv(RM[p])@RM[b]
        if 'Hand' in b and b[-1] in '123' : m=m@finger(b)
        M[b]=m
    M['_over']=over; return M
def palm0(n):
    i,k,m=H[n+'HandIndex1'],H[n+'HandPinky1'],H[n+'Hand']; v=np.cross(i-m,k-m); v=nrm(v); return v if v[2]<0 else -v
CURL={'Thumb':(10,14,12),'Index':(20,28,18),'Middle':(27,34,22),'Ring':(32,38,24),'Pinky':(34,40,26)}; CURL2={}; CLAV={}; CHEST=[0,0,0]
def finger(b):
    side='Left' if b.startswith('Left') else 'Right'; nm=b[len(side)+4:-1]; k=int(b[-1])-1; tab=CURL2.get(side,CURL); a=tab.get(nm,(0,0,0))[k]
    d=nrm(TL[b]-H[b]); ax=np.cross(d,palm0(side)); 
    if nm=='Thumb': ax=np.cross(d,nrm(palm0(side)*.5+nrm(H[side+'HandPinky1']-H[side+'HandIndex1'])))
    R=RM[b][:3,:3].T@rot(ax,a)@RM[b][:3,:3]; m=np.eye(4); m[:3,:3]=R; return m
def twist(R0,R1,ax):
    r=np.array(R1@R0.T); a=math.degrees(math.atan2(ax.dot(np.array([r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1]])),1+np.trace(r)))*2; return (a+180)%360-180
def basis_mats(M):
    """pose_bone.matrix_basis for each bone"""
    o={}
    for b in ORDER:
        p=PAR[b]; o[b]=np.linalg.inv(RM[b])@M[b] if p is None else np.linalg.inv(np.linalg.inv(RM[p])@RM[b])@np.linalg.inv(M[p])@M[b]
    return o
def apply(rig,frames,fps=24):
    """key a list of (frame, M)"""
    from mathutils import Matrix
    last={}
    for f,M in frames:
        for b,m in basis_mats(M).items():
            pb=rig.pose.bones[P+b]; mm=Matrix(m.tolist()); q=mm.to_quaternion(); 
            if b in last and last[b].dot(q)<0: q.negate()
            last[b]=q.copy(); pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=f)
            if b=='Hips': pb.location=mm.to_translation(); pb.keyframe_insert('location',frame=f)
if __name__=='__main__':
    g=Gait(); print({k:v.round(3).tolist() if hasattr(v,'round') else v for k,v in FT['L'].items()},'leg',np.linalg.norm(H['LeftLeg']-H['LeftUpLeg']),np.linalg.norm(H['LeftFoot']-H['LeftLeg']))
    import sys
    K=[]; 
    for i in range(0,53):
        t=i/24; M=pose(g,t); a=M['LeftUpLeg'][:3,3]; k=M['LeftLeg'][:3,3]; f=M['LeftFoot'][:3,3]; kn=math.degrees(math.acos(np.clip(nrm(k-a).dot(nrm(f-k)),-1,1))); th=math.degrees(math.atan2(-(k-a)[1],-(k-a)[2])); K.append((t/g.T%1,kn,th,f[2],M['_over']))
    for r in K[:27]: print('ph %.2f knee %5.1f thigh %5.1f ankle z %.3f over %s'%r)
