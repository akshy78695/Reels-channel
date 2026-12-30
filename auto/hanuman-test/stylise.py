"""Our Hanuman's rest shape: a strong body warped into a stylised vanar with a big warm face. Pure numpy; every face slider goes through the same warp."""
import pickle, numpy as np, scipy.sparse as sp
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
D=pickle.load(open('/home/user/hn/base.pkl','rb')); T=D['targets']; W0=D['w']; N=len(D['co']); FALL=D['faces']; P='mixamorig:'
for q in W0:
    t=sum(v for k,v in q.items() if k.startswith(P))
    if t:
        for k in q:
            if k.startswith(P): q[k]/=t
body=dict(faces=FALL,w=W0)
def W(n): return np.array([x.get(n,0.) for x in W0])
G={g:np.nonzero(W(g))[0] for g in ('body','helper-l-eye','helper-r-eye','helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2')}
LR=lambda d:{**{f'l-{k}':v for k,v in d.items()},**{f'r-{k}':v for k,v in d.items()}}
STATIC={'nose-scale-horiz-incr':.8,'nose-scale-vert-decr':.9,'nose-scale-depth-decr':.9,'nose-hump-decr':.8,'nose-curve-concave':.6,'nose-point-up':.6,'nose-base-up':.6,'nose-width1-incr':.5,'nose-width2-incr':.5,'nose-point-width-incr':.6,'nose-nostrils-width-incr':.4,
 'head-round':.8,'head-fat-incr':.25,'chin-width-incr':.25,'chin-height-decr':.55,'chin-prominent-decr':.3,'chin-cleft-decr':.5,'mouth-scale-horiz-incr':.8,'mouth-upperlip-volume-decr':.6,'mouth-lowerlip-volume-decr':.45,'mouth-trans-down':.25,'mouth-philtrum-volume-incr':.3,'mouth-cupidsbow-decr':.4,'ex:mouth-corner-puller':.45,
 'ex:eye-left-opened-up':.75,'ex:eye-right-opened-up':.75,'neck-scale-horiz-incr':.5,'neck-scale-depth-incr':.4,'neck-scale-vert-decr':.5,'torso-vshape-incr':.55,'torso-muscle-pectoral-incr':.55,'torso-muscle-dorsi-incr':.5,'torso-scale-horiz-incr':.55,'torso-scale-depth-incr':.35,'torso-scale-vert-decr':.55,'measure-shoulder-dist-incr':.6,'stomach-tone-incr':.35,
 **LR({'eye-height2-incr':.7,'eye-height1-incr':.6,'eye-height3-incr':.6,'eye-bag-decr':.8,'eye-trans-in':.15,'cheek-volume-incr':.8,'cheek-bones-decr':.5,'ear-shape-round':.8,'ear-trans-up':.5,'ear-wing-incr':.9,'ear-lobe-decr':1.,
  'hand-scale-incr':.8,'hand-fingers-diameter-incr':.7,'hand-fingers-length-decr':.35,'lowerarm-muscle-incr':.6,'upperarm-muscle-incr':.5,'upperarm-shoulder-muscle-incr':.6,'upperarm-scale-horiz-incr':.35,'upperarm-scale-depth-incr':.35,'lowerarm-scale-horiz-incr':.35,'lowerarm-scale-depth-incr':.35,'upperleg-scale-horiz-incr':.25,'lowerleg-muscle-incr':.4,'foot-scale-incr':.6})}
miss=[k for k in STATIC if k not in T]
if miss: print('no target',miss)
def add(co,k,w=1.):
    i,v=T[k]; co=co.copy(); co[i]+=v*w; return co
base=D['co'].copy(); base[:,2]-=base[G['body']][:,2].min()
for k,v in STATIC.items():
    if k in T: base=add(base,k,v)
def joint(ix,c): return c[ix].mean(0)
# ---- how much each point belongs to the head
hd=W(P+'Head').copy()
for g in set(k for w in W0 for k in w):
    if g.startswith(('helper-l-eye','helper-r-eye','helper-upper-t','helper-lower-t','helper-tongue','joint-head','joint-jaw','joint-mouth','joint-l-eye','joint-r-eye','joint-l-upperlid','joint-l-lowerlid','joint-r-upperlid','joint-r-lowerlid','joint-tongue')): hd[W(g)>0]=1
HJ0=joint(D['bones'][P+'Head']['h'],base)
EYE={}
for s in 'lr':
    c=base[G[f'helper-{s}-eye']]; ctr=(c.max(0)+c.min(0))/2; EYE[s]=(ctr,np.linalg.norm(c-ctr,axis=1).max())
Re=EYE['l'][1]; ez=EYE['l'][0][2]; ex=EYE['l'][0][0]; EYS=1.62; HS=1.62
def _lap(n,faces):
    i,j=[],[]
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]): i+=[a,b]; j+=[b,a]
    A=sp.csr_matrix((np.ones(len(i)),(i,j)),(n,n)); A.data[:]=1; d=np.asarray(A.sum(1)).ravel(); d[d==0]=1; return sp.diags(1/d)@A
LAP=_lap(N,FALL); LONE=np.asarray(np.abs(LAP).sum(1)).ravel()==0
def smooth_field(d,it,w=None):
    w=np.ones(N) if w is None else w
    for _ in range(it): q=LAP@d; q[LONE]=d[LONE]; d=d+(q-d)*(w[:,None] if d.ndim>1 else w)*.7
    return d
def _disp(o,h):
    """eye magnifier"""
    co=np.zeros_like(o)
    for s,sg in (('l',1),('r',-1)):
        c,r=EYE[s]; v=o-c; d=np.linalg.norm(v,axis=1); u=np.clip((d-r*1.12)/(r*2.2),0,1); f=1-u*u*(3-2*u); side=sm(-.004,.010,o[:,0]*sg); f=f*side
        g=v*(EYS-1); out=v[:,0]*sg>0; g[:,0]*=np.where(out,1-.5*sm(r*1.15,r*2.2,d),1-.35*sm(r*1.1,r*2,d)); co+=(g+np.array([sg*.0040,.0050,.0015]))*f[:,None]
    return co*(h>0)[:,None]
B_=(W('body')>0)
_f=np.nonzero(B_&(hd>.9)&(np.abs(base[:,0])<.012)&(base[:,2]<ez-.010)&(base[:,2]>ez-.055))[0]; NTIP=base[_f[np.argmin(base[_f,1])]].copy(); NTIP[0]=0
def _lipmask():
    m=np.zeros(N)
    for k in ('mouth-upperlip-volume-incr','mouth-lowerlip-volume-incr'): i,v=T[k]; q=np.zeros(N); q[i]=np.linalg.norm(v,axis=1); m=np.maximum(m,q/q.max())
    return m
LIPM=_lipmask(); MC=base[LIPM>.35].mean(0); MC[0]=0
NT=None
BZ=[]       # piecewise height map for the body (below the neck)
def bodywarp(co,h):
    """shorter legs, deeper chest, stronger forearms stay; head is carried down with the neck"""
    z=co[:,2].copy(); hip=.93; k=.80; q=np.where(z<hip,z*k,z-hip*(1-k)); co=co.copy(); co[:,2]=q; return co
def warp(co,h=None,isbody=True):
    h=hd if h is None else h; o=np.asarray(co,float).copy(); co=o.copy(); dd=_disp(o,h)
    if isbody:
        w=np.ones(N)
        for s in 'lr': c,r=EYE[s]; w=np.minimum(w,sm(r*1.12,r*1.7,np.linalg.norm(base-c,axis=1)))
        dd=smooth_field(dd,14,w)
    co+=dd; z=o[:,2]-ez; x=o[:,0]; y=o[:,1]
    front=sm(.0,-.05,y-HJ0[1]-.01)                           # 1 on the face side
    # vanar muzzle: the whole mouth part comes forward and swells, upper lip area puffs on both sides
    dm=np.sqrt((x/.047)**2+((o[:,2]-(MC[2]+.008))/.046)**2+((y-MC[1]-.012)/.060)**2); mz=(1-sm(.35,1.30,dm))*h
    co[:,1]-=mz*.0215; co[:,0]*=1+mz*.20; 
    for sg in (1,-1): d=np.sqrt(((x-sg*.0165)/.018)**2+((o[:,2]-(MC[2]+.0135))/.013)**2+((y-MC[1])/.03)**2); pf=(1-sm(.1,1.3,d))*h; co[:,1]-=pf*.0050; co[:,0]+=sg*pf*.0015
    # nose: small, flat, sits on top of the muzzle
    p=NTIP+np.array([0,.012,.002]); d=np.linalg.norm((o-p)*np.array([.85,.8,.95]),axis=1); f=(1-sm(.006,.032,d))*h; co[:,1]+=f*.0060; co[:,0]+=x*f*.10; co[:,2]+=f*.0045
    # round, wide head, soft cheeks, brow
    fx=1+.13*np.exp(-((z+.012)/.055)**2)+.16*sm(.015,.085,z); co[:,0]*=1+(fx-1)*h
    ck=sum(np.exp(-(((x-sg*.050)/.022)**2+((z+.038)/.024)**2+((y-HJ0[1]+.055)/.05)**2)) for sg in(1,-1))*h; co[:,1]-=ck*.007; co[:,0]+=np.sign(x)*ck*.006
    co[:,2]+=h*sm(.035,.105,z)*.010*np.exp(-(x/.07)**2)
    # ears: bigger, higher, out to the side
    if isbody:
        e=EARM; 
        for sg in (1,-1):
            m=e*(x*sg>0); c0=EARC*np.array([sg,1,1]); co+=(m[:,None])*((o-c0)*np.array([.55,.45,.50])+np.array([sg*.006,-.004,.012]))
    co=bodywarp(co,h); hj=HJ0*np.array([0,1,1]); hj=bodywarp(hj[None],None)[0]
    q=co+(HS-1)*(co-hj)*h[:,None]; q[:,2]+=h*.0; return q
_e=np.zeros(N)
for _s in 'lr': i,v=T[f'{_s}-ear-trans-up']; _e[i]=np.linalg.norm(v,axis=1)
_r=np.abs(base[(_e>_e.max()*.5)][:,0]); _y0=base[_e>_e.max()*.5]; EARX=np.percentile(np.abs(_y0[:,0]),12)
EARM=sm(.55,.95,_e/_e.max()); EARM=smooth_field(EARM,3); EARC=base[(EARM>.6)&(base[:,0]>0)].mean(0)*np.array([1,1,1]); EARC[0]=np.percentile(base[(EARM>.4)&(base[:,0]>0)][:,0],10)
BODY=warp(base)
for _ in range(1):   # ease the muzzle and nose creases
    nw=(1-sm(.018,.05,np.linalg.norm(base-NTIP-np.array([0,.01,-.006]),axis=1)))*B_*.55*(1-np.clip(LIPM*2,0,1)); BODY=smooth_field(BODY,5,nw)
_corr=BODY-warp(base)
def key(names):
    c=base.copy()
    for k,w in names: c=add(c,k,w)
    d=warp(c)+_corr-BODY; return smooth_field(d,3,np.full(N,.6))
EYES={}
for s in 'lr':
    c=BODY[G[f'helper-{s}-eye']]; ctr=(c.max(0)+c.min(0))/2; EYES[s]=(ctr,np.linalg.norm(c-ctr,axis=1).max())
BONES={k:dict(h=joint(b['h'],BODY),t=joint(b['t'],BODY),roll=b['roll'],p=b['p']) for k,b in D['bones'].items()}
HJ=BONES[P+'Head']['h']
if __name__=='__main__': print('eyes',EYES,'head joint',HJ,'top',BODY[B_].max(0),BODY[B_].min(0),'nose',NTIP,'mouth',MC,'earc',EARC)
