"""Our Hanuman's rest shape: a strong body warped into a stylised vanar with a big warm face. Pure numpy; every face slider goes through the same warp."""
import pickle, numpy as np, scipy.sparse as sp
from looks import L as LK
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
D=pickle.load(open('/home/user/hl/base.pkl','rb')); T=D['targets']; W0=D['w']; N=len(D['co']); FALL=D['faces']; P='mixamorig:'
for q in W0:
    t=sum(v for k,v in q.items() if k.startswith(P))
    if t:
        for k in q:
            if k.startswith(P): q[k]/=t
body=dict(faces=FALL,w=W0)
def W(n): return np.array([x.get(n,0.) for x in W0])
G={g:np.nonzero(W(g))[0] for g in ('body','helper-l-eye','helper-r-eye','helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2')}
LR=lambda d:{**{f'l-{k}':v for k,v in d.items()},**{f'r-{k}':v for k,v in d.items()}}
STATIC={'nose-scale-horiz-decr':.12,'nose-width1-decr':.35,'nose-width2-decr':.15,'nose-scale-depth-incr':.25,'nose-greek-incr':.35,'nose-hump-decr':.35,'nose-point-width-decr':.10,'nose-base-up':.12,'nose-scale-vert-incr':.10,'nose-flaring-incr':.15,
 'head-square':.30,'head-oval':.15,'head-invertedtriangular':.25,'head-scale-vert-incr':.0,'forehead-temple-decr':.2,'forehead-nubian-decr':.2,'chin-width-incr':.35,'chin-bones-incr':.75,'chin-prominent-incr':.60,'chin-height-decr':.30,'chin-cleft-incr':.35,'chin-jaw-drop-decr':.15,
 'mouth-scale-horiz-incr':.05,'mouth-upperlip-volume-incr':.22,'mouth-upperlip-height-incr':.15,'mouth-lowerlip-volume-incr':.18,'mouth-cupidsbow-incr':.5,'mouth-philtrum-volume-incr':.35,'mouth-trans-up':.40,'mouth-dimples-in':.35,'ex:mouth-corner-puller':.28,
 'ex:eye-left-opened-up':.30,'ex:eye-right-opened-up':.30,'neck-scale-horiz-incr':.75,'neck-scale-depth-incr':.55,'neck-scale-vert-decr':.25,'torso-vshape-incr':.85,'torso-muscle-pectoral-incr':1.35,'torso-muscle-dorsi-incr':1.0,'torso-scale-horiz-incr':.75,'torso-scale-depth-incr':.55,'torso-scale-vert-decr':.30,'measure-shoulder-dist-incr':.9,'stomach-tone-incr':1.7,'measure-waist-circ-decr':.10,
 **LR({'eye-height2-incr':.45,'eye-height1-incr':.30,'eye-height3-incr':.10,'eye-corner2-up':.30,'eye-bag-decr':.7,'eye-push1-in':.10,'cheek-bones-incr':.75,'cheek-volume-decr':.30,'cheek-inner-decr':.30,'ear-shape-pointed':.35,'ear-wing-incr':.20,
  'hand-scale-incr':.45,'hand-fingers-diameter-incr':.45,'lowerarm-muscle-incr':1.15,'upperarm-muscle-incr':1.3,'upperarm-shoulder-muscle-incr':1.25,'upperarm-scale-horiz-incr':.55,'upperarm-scale-depth-incr':.55,'lowerarm-scale-horiz-incr':.45,'lowerarm-scale-depth-incr':.45,'upperleg-muscle-incr':.9,'upperleg-scale-horiz-incr':.25,'lowerleg-muscle-incr':1.1,'foot-scale-incr':.35})}
for _k,_v in LK['extra'].items():
    if _k=='cheek': STATIC.update(LR({'cheek-volume-incr':_v}))
    elif _k.startswith(('ear-','eye-','cheek-','lowerarm','upperarm','hand-','upperleg')): STATIC.update(LR({_k:_v}))
    else: STATIC[_k]=_v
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
Re=EYE['l'][1]; ez=EYE['l'][0][2]; ex=EYE['l'][0][0]; EYS=LK['EYS']; HS=LK['HS']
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
    z=co[:,2].copy(); hip=.93; k=LK['legk']; q=np.where(z<hip,z*k,z-hip*(1-k)); co=co.copy(); co[:,2]=q; return co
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
    co[:,1]-=mz*.0215*LK['mz']; co[:,0]*=1+mz*.20*LK['mz']; 
    for sg in (1,-1): d=np.sqrt(((x-sg*.0165)/.018)**2+((o[:,2]-(MC[2]+.0135))/.013)**2+((y-MC[1])/.03)**2); pf=(1-sm(.1,1.3,d))*h; co[:,1]-=pf*.0050*LK['puff']; co[:,0]+=sg*pf*.0015*LK['puff']
    # nose: small, flat, sits on top of the muzzle
    p=NTIP+np.array([0,.012,.002]); d=np.linalg.norm((o-p)*np.array([.85,.8,.95]),axis=1); f=(1-sm(.006,.032,d))*h; co[:,1]+=f*.0060*LK['nosef']-f*.0215*LK['mz']*0; co[:,0]+=x*f*.10*LK['nosef']; co[:,2]+=f*.0045*LK['nosef']
    # round, wide head, soft cheeks, brow
    fx=1+LK['fx'][0]*np.exp(-((z+.012)/.055)**2)+LK['fx'][1]*sm(.015,.085,z)+.07*LK['jaw']*np.exp(-((z+.070)/.026)**2); co[:,0]*=1+(fx-1)*h
    ck=sum(np.exp(-(((x-sg*.050)/.022)**2+((z+.038)/.024)**2+((y-HJ0[1]+.055)/.05)**2)) for sg in(1,-1))*h; co[:,1]-=ck*.007*LK['chub']; co[:,0]+=np.sign(x)*ck*.006*LK['chub']
    co[:,1]-=LK['brow']*h*front*.0065*np.exp(-((z-.021)/.010)**2)*sm(.070,.045,np.abs(x))
    co[:,2]+=h*sm(.035,.105,z)*.006*np.exp(-(x/.07)**2)
    # ears: bigger, higher, out to the side
    if isbody:
        e=EARM; 
        for sg in (1,-1):
            m=e*(x*sg>0); c0=EARC*np.array([sg,1,1]); co+=(m[:,None])*((o-c0)*np.array([1.3,1.07,1.2])*LK['earg']+np.array([sg*.006,-.004,.012]))
    co=bodywarp(co,h); hj=HJ0*np.array([0,1,1]); hj=bodywarp(hj[None],None)[0]
    q=co+(HS-1)*(co-hj)*h[:,None]; q[:,2]+=h*.0; return q
_e=np.zeros(N)
for _s in 'lr': i,v=T[f'{_s}-ear-trans-up']; _e[i]=np.linalg.norm(v,axis=1)
_r=np.abs(base[(_e>_e.max()*.5)][:,0]); _y0=base[_e>_e.max()*.5]; EARX=np.percentile(np.abs(_y0[:,0]),12)
EARM=sm(.55,.95,_e/_e.max()); EARM=smooth_field(EARM,3); EARC=base[(EARM>.6)&(base[:,0]>0)].mean(0)*np.array([1,1,1]); EARC[0]=np.percentile(base[(EARM>.4)&(base[:,0]>0)][:,0],10)
BODY=warp(base)
for _ in range(1):   # ease the muzzle and nose creases
    nw=(1-sm(.018,.05,np.linalg.norm(base-NTIP-np.array([0,.01,-.006]),axis=1)))*B_*LK['ease']*(1-np.clip(LIPM*2,0,1)); BODY=smooth_field(BODY,5,nw)
def _sculpt():
    """cut stomach, chest line and side muscles into the torso"""
    z0=.935-.93*(1-LK['legk']); x=np.abs(BODY[:,0]); y=BODY[:,1]; z=BODY[:,2]-z0; tor=B_*(1-np.clip(hd*3,0,1)); arm=sum(W(P+a+b) for a in('Left','Right') for b in('Arm','ForeArm','Hand','Shoulder')); tor=tor*(1-np.clip(arm*2.2,0,1)); fr=sm(.02,-.05,y-HJ0[1]+.01)
    k=LK.get('cut',1.); g=lambda v,c,w:np.exp(-((v-c)/w)**2); d=np.zeros(N); ab=sm(.030,.055,z)*sm(.335,.300,z)
    d-=.0075*g(x,0,.011)*ab; wd=.066+.055*np.clip(z,0,.3); d-=.0070*g(x,wd,.014)*ab
    for c in(.105,.168,.232): d-=.0062*g(z+.10*x,c,.0125)*sm(wd+.012,wd-.012,x)*sm(.030,.055,z)
    d+=.0050*sum(g(z,c,.022) for c in(.135,.200,.265))*g(x,wd*.52,.028)
    for j in range(4): d-=.0050*g(z-.75*(x-.13),.155+.040*j,.0075)*sm(.105,.125,x)*sm(.185,.165,x)
    d-=.0060*g(x-.55*(.075-z),.085,.012)*sm(.085,.05,z)
    return d*tor*fr*k*1.7
_mv=_sculpt(); _nr=np.zeros_like(BODY)
for f in FALL:
    q=np.cross(BODY[f[1]]-BODY[f[0]],BODY[f[2]]-BODY[f[0]]); _nr[list(f)]+=q
BODY=BODY+_nr/(np.linalg.norm(_nr,axis=1)[:,None]+1e-12)*_mv[:,None]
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
