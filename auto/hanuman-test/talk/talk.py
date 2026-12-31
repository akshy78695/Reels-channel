"""Hanuman talks: one film-look picture, moved by code. usage: talk.py OUTDIR first last [step]   (frames at 24 a second, 81..240)"""
import sys, os, math, cv2, numpy as np
from scipy.interpolate import PchipInterpolator as PI
from lm import *
out=sys.argv[1]; os.makedirs(out,exist_ok=True); F0,F1=int(sys.argv[2]),int(sys.argv[3]); ST=int(sys.argv[4]) if len(sys.argv)>4 else 1
cv2.setNumThreads(1); P=np.load('plate.npy'); H,W=P.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
sst=lambda a,b,x: (lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def kv(t,ks): a=np.array(ks,float); return float(PI(a[:,0],a[:,1])(np.clip(t,a[0,0],a[-1,0])))
bump=lambda t,c,a,b: math.exp(-((t-c)/(a if t<c else b))**2)
V1,V2,V3=4.00,5.25,8.02; SLIP=5.95; LAND=7.17; FALL=6.02
# time, open, wide, press before
SYL=[(V1+.25,.30,.75,0),(V1+.62,.55,.45,0),(V1+.79,.38,.5,0),(V1+.95,.26,.8,0),(V2+.13,.42,.55,0),(V2+.27,.95,.35,0),(V2+.43,.75,.40,0),(6.24,.42,.15,0),(6.55,.22,.2,0),(V3+.09,.24,.75,0),(V3+.29,.24,.85,0),(V3+.42,.42,.45,1),(V3+.58,.62,.25,0),(V3+.73,.30,.8,0),(V3+.92,.55,.45,0)]
def mouth(t):
    op=0; wi=0; pr=0; 
    for i,(c,o,w,cl) in enumerate(SYL):
        nx=SYL[i+1][0]-c if i+1<len(SYL) else .3; pv=c-SYL[i-1][0] if i else .3; g=bump(t,c,min(.12,pv*.5),min(.15,nx*.5))
        op=max(op,g*o); wi+=g*(w-.5)
        if cl: q=math.exp(-((t-(c-.09))/.045)**2); op*=1-.95*q; pr=max(pr,q)
    return op,np.clip(wi,-.4,.4),pr
BLK=[3.60,4.98,6.02,7.86,9.38]
def lid(t):
    v=0
    for c in BLK: d=t-c; v=max(v,min(1,max(0,1+d/.085)) if d<0 else min(1,max(0,1-(d-.04)/.15)))
    return v*v*(3-2*v)
# --- the leaf: falls from the top of the picture, swings, never leaves the picture, lands on his nose
LF=cv2.imread('leaf.png',-1).astype(np.float32); LF[...,3]=np.clip((cv2.GaussianBlur(LF[...,3],(0,0),2.2)/255-.5)*3.2+.35,0,1)*255; lh,lw=LF.shape[:2]; LX,LY=np.load('leafpos.npy'); LC=(LX+lw/2,LY+lh/2)
def leaf(t):
    if t<FALL: return None
    u=min(1,(t-FALL)/(LAND-FALL)); e=u**1.12; k=(1-u)**.7
    x=LC[0]+130*k*math.sin(u*9.2+.5)+60*(1-u); y=-60+(LC[1]+60)*e-18*math.sin(u*18.4)*k; rot=(38*math.sin(u*9.2+1.6)+20)*k; fl=1-.62*k*abs(math.sin(u*10.5+.4)); sc=1+.75*k
    if t>LAND: q=t-LAND; rot=7*math.exp(-q*7)*math.sin(q*26); 
    return x,y,rot,fl,sc,k
# --- eyes
def prof(a): return lambda x: np.interp(x,a[:,0],a[:,1])
EYE=[]
for T,B,(ix,iy,ir) in zip(ET,EB,IR):
    x0,x1,y0,y1=int(T[0,0])-6,int(T[-1,0])+8,int(T[:,1].min())-42,int(B[:,1].max())+10; X,Y=xx[y0:y1,x0:x1],yy[y0:y1,x0:x1]; t_=PI(T[:,0],T[:,1])(np.clip(X,T[0,0],T[-1,0])); b_=PI(B[:,0],B[:,1])(np.clip(X,B[0,0],B[-1,0])); ins=(X>T[0,0])&(X<T[-1,0])
    mask=np.clip(Y-t_+.5,0,1)*np.clip(b_-Y+.5,0,1)*ins; pic=P[y0:y1,x0:x1]
    r=np.hypot(X-ix,Y-iy); wh=(mask>.99)&(r>ir+5)&(Y-t_>5)&(b_-Y>4); lf=pic[wh&(X<ix)]; rt=pic[wh&(X>ix)]; cl,cr=np.median(lf,0),np.median(rt,0); u=np.clip((X-T[0,0])/(T[-1,0]-T[0,0]),0,1)[...,None]
    if ix<450: cr=cl*.80                                          # the far corner of this eye is in shade
    ball=(cl*(1-u)+cr*u)*(1-.42*np.exp(-np.maximum(Y-t_,0)/5.5))[...,None]*(1-.20*np.exp(-np.maximum(b_-Y,0)/4))[...,None]
    n=int(ir+5); G=np.arange(-n,n+1,dtype=np.float32); gx,gy=np.meshgrid(G,G); mx,my=ix+gx,iy+gy
    top=PI(T[:,0],T[:,1])(np.clip(mx,T[0,0],T[-1,0]))+4; cov=my<top; sy=np.where(cov,2*iy-my,my); sy=np.minimum(sy,PI(B[:,0],B[:,1])(np.clip(mx,B[0,0],B[-1,0]))-1.5)
    irp=cv2.remap(P,mx.astype(np.float32),sy.astype(np.float32),cv2.INTER_CUBIC); rr=np.hypot(gx,gy); q=(rr>ir*.60)[...,None]; irp=np.where(cov[...,None]&q,irp*.62,irp)
    for k in range(3): irp[...,k][rr>ir-1.5]=np.array([14,16,34])[k]
    sk=cv2.remap(cv2.GaussianBlur(P,(0,0),1.6),X.astype(np.float32),(t_-9.5).astype(np.float32),cv2.INTER_LINEAR); sk=np.repeat(cv2.GaussianBlur(np.repeat(sk[:1],9,0),(0,0),5)[4:5],X.shape[0],0)
    tex=cv2.GaussianBlur(np.random.default_rng(2).normal(size=X.shape).astype(np.float32),(0,0),1.2)[...,None]*.05
    EYE.append(dict(skin=sk,tex=tex,box=(x0,x1,y0,y1),t=t_,b=b_,mask=mask,ball=ball,ir=irp,ia=np.clip(ir-rr+.6,0,1),n=n,c=(ix,iy),ins=ins))
def draw_eye(I,E,dx,dy,bl,wd):
    x0,x1,y0,y1=E['box']; X,Y=xx[y0:y1,x0:x1],yy[y0:y1,x0:x1]; pic=I[y0:y1,x0:x1].copy(); n=E['n']; ix,iy=E['c'][0]+dx,E['c'][1]+dy
    mx=(X-ix+n).astype(np.float32); my=(Y-iy+n).astype(np.float32); ia=cv2.remap(E['ia'].astype(np.float32),mx,my,cv2.INTER_LINEAR,borderValue=0); ir=cv2.remap(E['ir'],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    t_,b_=E['t'],E['b']; sh=(1-.40*np.exp(-np.maximum(Y-t_,0)/5.))[...,None]; e=E['ball']*(1-ia[...,None])+ir*ia[...,None]*(.55+.45*sh); m=E['mask'][...,None]; r=pic*(1-m)+e*m
    if bl>.02:                                                    # the upper lid slides down with its own skin and lashes
        c=t_+(b_-t_+1)*bl; h=c-t_; LB=5.; sk=np.maximum(h+0.001,.001)
        v=np.clip((Y-(t_-7))/(h+7),0,1); L=E['skin']*(.84+.24*np.exp(-((v-.50)/.33)**2)-.16*sst(.72,1.,v)-.10*(1-sst(0,.22,v)))[...,None]*(1+E['tex'])
        la=np.exp(-((Y-c)/(2.6))**2)[...,None]*.93; L=L*(1-la)+np.array([12,14,30],np.float32)*la
        a=np.clip(c+2.6-Y+.5,0,1)*np.clip((Y-(t_-7.5))/3,0,1)*sst(0,4,X-ETX[id(E)][0])*sst(0,4,ETX[id(E)][1]-X)*min(1,h.max()/4); r=r*(1-a[...,None])+L*a[...,None]
    I[y0:y1,x0:x1]=r
ETX={id(E):(T[0,0],T[-1,0]) for E,T in zip(EYE,ET)}
# --- mouth
xl,xr=U[0,0],U[-1,0]; Uf=PI(U[:,0],U[:,1]); Lf=PI(L[:,0],L[:,1])
MX0,MX1,MY0,MY1=250,680,1200,1640; Xm,Ym=xx[MY0:MY1,MX0:MX1],yy[MY0:MY1,MX0:MX1]
def lips(X):
    q=np.clip(X,xl,xr); u=Uf(q); l=Lf(q); sl0=(U[1,1]-U[0,1])/(U[1,0]-U[0,0])*.4; sr0=(U[-1,1]-U[-2,1])/(U[-1,0]-U[-2,0])*.4; ex=np.minimum(X-xl,0)*sl0+np.maximum(X-xr,0)*sr0; return u+ex,l+ex
Um,Lm=lips(Xm); un=np.clip((Xm-(xl+xr)/2)/((xr-xl)/2),-1,1); w1=np.clip(1-np.abs(un)**2.1,0,1)**1.15; wb=np.exp(-((Xm-445)/165)**2)*sst(MX0+4,MX0+75,Xm)*(1-sst(MX1-75,MX1-4,Xm))
def jaw(op,s,Y): B=w1+(np.maximum(wb,w1)-w1)*sst(0,95,s); return op*B*(1-sst(1452,1600,Y))
def talk(I,op,pr):
    J0=70*op; R=6*op*w1; s=np.maximum(Ym-Lm,0); Ys=Ym.copy()
    for _ in range(12): Ys=Ym-(jaw(J0,np.maximum(Ys-Lm,0),Ys)-(Lm-Um)*pr*w1)
    low=cv2.remap(I,Xm.astype(np.float32),Ys.astype(np.float32),cv2.INTER_CUBIC); al=np.clip(Ys-Lm+.5,0,1); al=np.where((Xm<xl)|(Xm>xr),1,al)
    up=cv2.remap(I,Xm.astype(np.float32),(Ym+R*np.exp(-np.maximum(Um-R-Ym,0)/45)).astype(np.float32),cv2.INTER_CUBIC); au=np.clip(Um-R-Ym+.5,0,1); au=np.where((Xm<xl)|(Xm>xr),0,au)
    top=Um-R; bot=Lm+jaw(J0,np.zeros_like(Ym),Lm)-(Lm-Um)*pr*w1; gap=np.maximum(bot-top,.01); d=Ym-top; lx=np.clip((Xm-xl)/(xr-xl),0,1); warm=(1-sst(.45,1.0,lx)*.45)[...,None]
    v=np.clip(d/gap,0,1); base=(np.array([16,13,46],np.float32)*(1-v[...,None]*.2)+np.array([14,14,40],np.float32)*v[...,None])*warm
    tg=gap*.40*np.clip(1-(un/.62)**2,0,1)**.5; ty=bot-Ym; ta=sst(0,5,tg-ty)*sst(14,30,gap); hl=np.exp(-((ty-tg*.62)/(tg*.28+1))**2)*.35*np.exp(-(un/.35)**2)+.62*(1-.35*np.exp(-(un/.05)**2)); base=base*(1-ta[...,None])+np.array([92,84,196],np.float32)*hl[...,None]*warm*ta[...,None]
    th=np.minimum(15.5*np.clip(1-np.abs(un/.86)**3,0,1),gap*.80+1.5); pw=17.; ph=((Xm-436)/pw)%1; ed=np.minimum(ph,1-ph)*pw; th=th-1.6*np.exp(-(ed/2.2)**2); tt=sst(-.6,1.6,th-d); lit=(.60+.40*sst(0,9,d))*(1-.10*np.exp(-(ed/1.1)**2))*(1-.10*sst(8,16,d)); 
    base=base*(1-tt[...,None])+np.array([196,218,232],np.float32)*(lit*.92)[...,None]*warm*tt[...,None]
    base*= (.50+.50*sst(0,6,d))[...,None]*(1-.5*sst(.72,1.0,np.abs(un)))[...,None]
    r=base*(1-al[...,None])+low*al[...,None]; r=r*(1-au[...,None])+up*au[...,None]; I[MY0:MY1,MX0:MX1]=r
# --- smooth pushes on the still picture: (centre, size, move)
def push(DX,DY,cx,cy,sx,sy,mx,my,rot=0):
    x0,x1,y0,y1=[int(v) for v in(max(0,cx-3*sx),min(W,cx+3*sx),max(0,cy-3*sy),min(H,cy+3*sy))]; X,Y=xx[y0:y1,x0:x1]-cx,yy[y0:y1,x0:x1]-cy; g=np.exp(-(X/sx)**2-(Y/sy)**2); DX[y0:y1,x0:x1]+=g*(mx-Y*rot); DY[y0:y1,x0:x1]+=g*(my+X*rot)
PV=(462,1455); hd=np.hypot((xx-420)/1.0,(yy-1130)/1.18); HW=1-sst(285,470,hd); HW*=1-sst(1405,1530,yy+.0*xx); NOSE=np.exp(-((xx-455)/150)**2-((yy-1215)/190)**2)
rockm=(1-sst(150,330,xx))*(1-sst(270,430,yy)); CH=np.exp(-((xx-470)/420)**2-((yy-1790)/260)**2)
warmm=sst(0,1,np.clip((P[...,2]-P[...,0])/120,0,1)); warmm=cv2.GaussianBlur(warmm,(0,0),6)[...,None]
rg=np.random.default_rng(5); EMB=[((lambda v:v*230 if v<1 else 760+(v-1)*320)(rg.uniform(0,2)),rg.uniform(0,1),rg.uniform(60,150),rg.uniform(1.2,2.8),rg.uniform(0,9),rg.uniform(8,30)) for _ in range(14)]; DUST=[(rg.uniform(0,150),rg.uniform(0,.9),rg.uniform(1.0,3.0),rg.uniform(-14,40)) for _ in range(46)]
def add_dot(I,x,y,r,col,a):
    x0,x1,y0,y1=int(max(0,x-4*r)),int(min(W,x+4*r+1)),int(max(0,y-4*r)),int(min(H,y+4*r+1))
    if x1<=x0 or y1<=y0: return
    g=np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*r*r))[...,None]*a; I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-g*.0)+np.array(col,np.float32)*g
def frame(f):
    t=(f-1)/24; I=P.copy(); op,wi,pr=mouth(t); b=lid(t)
    sm=kv(t,[(3.3,.45),(3.9,.55),(4.9,.70),(5.8,1.08),(6.0,.55),(6.3,.25),(7.0,.30),(7.4,.20),(7.9,.55),(9.0,.70),(9.35,1.12),(10,1.15)]); up=kv(t,[(3.3,.15),(4.3,.1),(5.2,.4),(5.8,.55),(6.05,1.15),(6.7,.8),(7.15,.7),(7.4,.95),(7.9,.35),(8.6,.45),(9.3,.8),(10,.7)]); inn=kv(t,[(3.3,.8),(4.6,.6),(5.7,.2),(6.1,.6),(7.3,.3),(8.0,.8),(9.2,.8),(10,.5)])
    lf=leaf(t)
    # where the eyes point, in picture pixels, left eye then right eye of the picture
    LOOK=[(0,'cam'),(3.40,'you'),(4.92,'up'),(5.22,'you'),(6.02,'up'),(6.35,'leaf'),(7.62,'leaf'),(7.95,'you'),(8.85,'up'),(9.38,'cam')]
    def g(n,t):
        if n=='cam': return np.array([0,0,0,0.])
        if n=='you': return np.array([6,3,6,3.])
        if n=='up': return np.array([-13,-11,-14,-11.])
        l=leaf(t); lx,ly=(l[0],l[1]) if l else (LC[0],-60); r=[]
        for c in(0,1): ix,iy=EYE[c]['c']; k=np.clip((ly-300)/800,0,1); dx=np.clip((lx-ix)*(.05+.17*k),-18,18); dy=np.clip((ly-iy)*.022*(1+4.5*k*(ly>iy)),-12,11); r+=[dx,dy]
        return np.array(r)
    k=max(i for i,q in enumerate(LOOK) if q[0]<=t+1e-6); G=g(LOOK[k][1],t); d=(t-LOOK[k][0])*24
    if k and d<3: u=(d+1)/4; u=u*u*(3-2*u); G=g(LOOK[k-1][1],t)*(1-u)+G*u
    G=G+np.repeat(np.random.default_rng(int(t*2.2)+7).normal(size=(1,2))*.7,2,0).ravel()
    dn=max(0,(G[1]+G[3])/2)/11*.30; bl=max(b,dn)
    draw_eye(I,EYE[0],G[0],G[1],bl,0); draw_eye(I,EYE[1],G[2],G[3],bl,0); talk(I,op,pr)
    if lf and t>=LAND: put_leaf(I,lf)
    # face pushes
    DX=np.zeros((H,W),np.float32); DY=np.zeros((H,W),np.float32); s=1.0-sm; cw=8*max(0,op-.2)-14*wi
    push(DX,DY,xl+4,1302,52,46,13*s+cw,17*s); push(DX,DY,xr-6,1258,56,50,-15*s-cw,22*s); push(DX,DY,330,1215,60,40,0,8*s-3*b); push(DX,DY,590,1175,55,42,0,9*s-3*b)
    bu=(up-.35)*17; push(DX,DY,325,1050,66,36,0,-bu); push(DX,DY,530,1010,66,40,0,-bu*.92+5); push(DX,DY,388,1052,34,34,2,-(inn-.45)*13); push(DX,DY,470,1030,34,36,-2,-(inn-.45)*13+3)
    push(DX,DY,333,1112,58,20,0,-max(0,up-.6)*7); push(DX,DY,535,1080,56,20,0,-max(0,up-.6)*7)
    # head
    ya=kv(t,[(3.3,-7),(3.65,-4),(4.05,3),(4.9,5),(5.10,-6),(5.4,2),(5.75,3),(6.0,-9),(6.5,-5),(7.17,0),(7.9,1),(8.7,-3),(9.05,-9),(9.45,3),(10,4)]); pi=kv(t,[(3.3,-3),(3.7,-1),(4.05,4),(4.4,1),(4.8,5),(5.10,-5),(5.45,4),(5.75,1),(6.0,-10),(6.5,-6),(7.16,-2),(7.22,2.5),(7.45,2),(7.9,4),(8.5,1),(9.05,-6),(9.5,4),(10,4)]); ro=kv(t,[(3.3,0),(4.1,2.0),(5.2,3.0),(5.8,1.5),(6.1,-3),(7.0,-1.5),(7.9,1),(8.7,3.2),(9.5,4.2),(10,4.0)])
    ya+=.5*math.sin(t*2.1)+.3*math.sin(t*5.3); pi+=.4*math.sin(t*1.7+1)+op*2.0
    a=math.radians(ro); X,Y=xx-PV[0],yy-PV[1]; mx=ya*(1.5+2.3*NOSE); my=pi*(1.3+2.0*NOSE)
    HX=HW*(X*(math.cos(a)-1)-Y*math.sin(a)+mx); HY=HW*(X*math.sin(a)+Y*(math.cos(a)-1)+my)
    br=math.sin(t*1.9)*2.2+3.0*bump(t,SLIP+.12,.10,.5); HX+=CH*(xx-470)*.0025*br*.5; HY+=CH*(-br)-.35*br*HW
    sp=max(0,t-SLIP); jl=7*math.exp(-sp*4.2)*math.sin(sp*34) if t>SLIP else 0; HX+=rockm*jl; HY+=rockm*(abs(jl)*.9+10*bump(t,SLIP+.10,.06,.5))
    # undo the head first, then the face pushes
    AX,AY=xx.copy(),yy.copy()
    for _ in range(4): dx=cv2.remap(HX,AX,AY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); dy=cv2.remap(HY,AX,AY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); AX,AY=xx-dx,yy-dy
    BX,BY=AX.copy(),AY.copy()
    for _ in range(4): dx=cv2.remap(DX,BX,BY,cv2.INTER_LINEAR); dy=cv2.remap(DY,BX,BY,cv2.INTER_LINEAR); BX,BY=AX-dx,AY-dy
    I=cv2.remap(I,BX,BY,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    fk=1+.045*math.sin(t*9.1)+.035*math.sin(t*14.7+1)+.025*math.sin(t*23.3+2); I=I*(1+warmm*(fk-1))
    for x0,ph,sp_,r,q,amp in EMB: yq=1.05-((t*sp_/1500+ph)%1.1); add_dot(I,x0+amp*math.sin(t*1.3+q),yq*H,r,(40,130,255),.75*(.6+.4*math.sin(t*7+q)))
    if t>SLIP:
        for x0,dl,r,vx in DUST:
            q=t-SLIP-dl*.7
            if q>0: add_dot(I,x0+vx*q,250+x0*-.2+30*q+620*q*q*.5,r,(70,105,140),.55*math.exp(-q*.9))
    if lf and t<LAND:
        hx=0; put_leaf(I,lf)
    # camera: slow push, hand-held breath
    z=kv(t,[(3.3,1.12),(5.9,1.18),(6.6,1.14),(7.2,1.17),(8.0,1.25),(10,1.36)]); cx=430+14*math.sin(t*.7); cy=kv(t,[(3.3,1165),(5.85,1178),(6.55,1100),(7.3,1160),(8.1,1185),(10,1195)])+4*math.sin(t*1.1+1); shk=5*math.exp(-sp*5)*math.sin(sp*41) if t>SLIP else 0
    cw_,ch_=W/z,H/z; x0=np.clip(cx-cw_*.45,0,W-cw_); y0=np.clip(cy-ch_*.56+shk,0,H-ch_); M=np.array([[z,0,-x0*z],[0,z,-y0*z]],np.float32); I=cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(I,0,255)
def put_leaf(I,l):
    x,y,rot,fl,sc,k=l; a=math.radians(rot); c,s=math.cos(a),math.sin(a); h=int(90*sc); x0,x1,y0,y1=int(max(0,x-h)),int(min(W,x+h)),int(max(0,y-h)),int(min(H,y+h))
    if y1<=y0 or x1<=x0: return
    X,Y=xx[y0:y1,x0:x1]-x,yy[y0:y1,x0:x1]-y; u=(c*X+s*Y)/sc+lw/2; v=(-s*X+c*Y)/(sc*fl)+lh/2; T=cv2.remap(LF,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)); A=np.clip(T[...,3:]/255,0,1); C=T[...,:3]*(1+.35*k)+np.array([10,60,25])*k
    if k>.02: G=np.exp(-(X*X+Y*Y)/(2*(34*sc)**2))[...,None]*k; I[y0:y1,x0:x1]+=G*np.array([40,120,60],np.float32)*.55
    else: S=np.exp(-((X-2)/46)**2-((Y-14)/13)**2)[...,None]*.0; I[y0:y1,x0:x1]*=1-S
    I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-A)+C*A
if __name__=='__main__':
    for f in range(F0,F1+1,ST): cv2.imwrite(f'{out}/{f:04d}.png',frame(f).astype(np.uint8))
