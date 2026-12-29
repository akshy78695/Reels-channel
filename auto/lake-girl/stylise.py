"""Our girl's rest shape: the base body warped into a stylised one. Pure numpy; every face slider goes through the same warp."""
import pickle, numpy as np
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
D=pickle.load(open('/home/user/lk/base.pkl','rb')); T=D['targets']; body=D['body']; N=len(body['co'])
P='mixamorig:'
for q in body['w']:
    t=sum(v for k,v in q.items() if k.startswith(P))
    if t:
        for k in q:
            if k.startswith(P): q[k]/=t
def W(n,w=body['w']): return np.array([x.get(n,0.) for x in w])
G={g:np.nonzero(W(g))[0] for g in ('body','helper-l-eye','helper-r-eye','helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2','helper-tights','helper-skirt','helper-hair','joint-l-eye','joint-r-eye','joint-mouth')}
STATIC={'nose-scale-horiz-decr':.45,'nose-scale-vert-decr':.45,'nose-scale-depth-decr':.55,'nose-point-up':.15,'nose-hump-decr':.6,'nose-nostrils-width-decr':.5,'nose-volume-decr':.3,'nose-width2-decr':.3,'nose-base-up':.3,
 'head-round':.65,'chin-width-decr':.30,'chin-height-decr':.45,'ex:eye-left-opened-up':.5,'ex:eye-right-opened-up':.5,'ex:mouth-corner-puller':.32,'chin-prominent-decr':.2,'l-cheek-volume-incr':.35,'r-cheek-volume-incr':.35,
 'mouth-upperlip-volume-decr':.12,'mouth-lowerlip-volume-decr':.12,'mouth-trans-up':.35,'mouth-scale-horiz-incr':.10,'l-eye-height2-incr':.45,'r-eye-height2-incr':.45,'l-eye-corner2-up':.55,'r-eye-corner2-up':.55,'neck-scale-horiz-decr':.7,'neck-scale-depth-decr':.6,'neck-scale-vert-incr':.35,'l-eye-bag-decr':.6,'r-eye-bag-decr':.6}
miss=[k for k in STATIC if k not in T]
if miss: print('no target',miss)
def add(co,k,w=1.):
    i,v=T[k]; co=co.copy(); co[i]+=v*w; return co
base=body['co'].copy()
for k,v in STATIC.items():
    if k in T: base=add(base,k,v)
# --- the stylising warp
HJ=D['bones'][P+'Head']['h'].astype(float); HS=1.56
hd=W(P+'Head').copy(); jh=[g for g in set(k for w in body['w'] for k in w) if g.startswith(('helper-l-eye','helper-r-eye','helper-upper-t','helper-lower-t','helper-tongue','helper-hair','joint-head','joint-jaw','joint-mouth','joint-l-eye','joint-r-eye','joint-l-upperlid','joint-l-lowerlid','joint-r-upperlid','joint-r-lowerlid'))]
for g in jh: hd[W(g)>0]=1
EYE={}
for s in 'lr':
    c=base[G[f'helper-{s}-eye']]; ctr=(c.max(0)+c.min(0))/2; EYE[s]=(ctr,np.linalg.norm(c-ctr,axis=1).max())
Re=EYE['l'][1]; ez=EYE['l'][0][2]; EYS=1.46
import scipy.sparse as sp
def _lap(n,faces):
    i,j=[],[]
    for f in faces:
        for a_,b_ in zip(f,f[1:]+f[:1]): i+=[a_,b_]; j+=[b_,a_]
    A=sp.csr_matrix((np.ones(len(i)),(i,j)),(n,n)); A.data[:]=1; d=np.asarray(A.sum(1)).ravel(); d[d==0]=1; return sp.diags(1/d)@A
LAP=_lap(N,body['faces']); LONE=np.asarray(np.abs(LAP).sum(1)).ravel()==0
def smooth_field(d,it,w=None):
    w=np.ones(N) if w is None else w
    for _ in range(it): q=LAP@d; q[LONE]=d[LONE]; d=d+(q-d)*w[:,None]*.7
    return d
NT=None
def _disp(o,h):
    """how far the eye magnifier moves each point"""
    co=np.zeros_like(o)
    for s,sg in (('l',1),('r',-1)):
        c,r=EYE[s]; v=o-c; d=np.linalg.norm(v,axis=1); u=np.clip((d-r*1.12)/(r*2.3),0,1); f=1-u*u*(3-2*u)
        side=sm(-.004,.012,o[:,0]*sg); f=f*side; g=v*(EYS-1); out=v[:,0]*sg>0; g[:,0]*=np.where(out,1-.55*sm(r*1.15,r*2.2,d),1-.35*sm(r*1.1,r*2,d)); g[:,2]*=1-.5*sm(-r*1.2,-r*2.2,v[:,2])
        co+=(g+np.array([sg*.0060,.0060,-.001]))*f[:,None]
    return co*(h>0)[:,None]
RIGID=None
def warp(co,h=None,isbody=True):
    """rest position -> stylised rest position. h: how much each point belongs to the head."""
    global NT
    h=hd if h is None else h; co=np.asarray(co,float).copy(); o=co.copy(); dd=_disp(o,h)
    if isbody:
        w=np.ones(N); 
        for s in 'lr': c,r=EYE[s]; w=np.minimum(w,sm(r*1.12,r*1.7,np.linalg.norm(base-c,axis=1)))
        dd=smooth_field(dd,14,w)
    co+=dd
    # one round, childlike head: wide at the eyes and the top, soft small chin
    z=co[:,2]-ez; fx=1+.135*np.exp(-((z-.015)/.055)**2)+.05*sm(.03,.10,z)-.02*sm(-.03,-.08,z)
    co[:,0]*=1+(fx-1)*h; up=sm(.03,.12,z); co[:,2]+=h*sm(.035,.105,z)*(.026*np.exp(-(co[:,0]/.060)**2)*np.exp(-((co[:,1]-HJ[1]-.004)/.075)**2)+.004); ybk=sm(.0,.05,co[:,1]-HJ[1]); co[:,1]+=h*ybk*sm(-.03,.05,z)*.006
    # small button nose
    if NT is None: k=np.nonzero((hd>.9)&(W('body')>0)&(np.abs(co[:,0])<.012)&(z<-.012)&(z>-.05))[0]; NT=co[k[np.argmin(co[k,1])]].copy(); NT[0]=0
    p=NT+np.array([0,.012,.004]); d=np.linalg.norm((co-p)*np.array([1.,.8,.85]),axis=1); f=1-sm(.008,.036,d); co+=(p-co)*np.array([.10,.20,.12])*(f*h)[:,None]
    if isbody:          # soft button nose: ease out the nostril creases
        nw=(1-sm(.013,.026,np.linalg.norm((co-NT-np.array([0,.010,-.003]))*np.array([1.,.8,1.05]),axis=1)))*(W('body')>0)
        co=smooth_field(co,9,nw*.95)
    q=co+(HS-1)*(co-HJ)*h[:,None]; q[:,2]+=h*.004
    return q
BODY=warp(base); 
def key(names):
    """delta of a face slider (or a list of (name,weight)) in the stylised shape."""
    c=base.copy()
    for k,w in names: c=add(c,k,w)
    d=warp(c)-BODY; w=np.ones(N)
    return smooth_field(d,3,w*.6)
EYES={}
for s in 'lr':
    c=BODY[G[f'helper-{s}-eye']]; ctr=(c.max(0)+c.min(0))/2; EYES[s]=(ctr,np.linalg.norm(c-ctr,axis=1).max())
def warp_part(name):
    from scipy.spatial import cKDTree
    d=D[name]; c=d['co']; k=[i for i in range(N) if any(g in body['w'][i] for g in ('helper-upper-teeth','helper-lower-teeth','helper-tongue'))]; k=np.array(k); q,i=cKDTree(body['co'][k]).query(c,k=8); w=1/(q+1e-3)**2; w/=w.sum(1)[:,None]
    return warp(c+((base-body['co'])[k][i]*w[:,:,None]).sum(1),np.ones(len(c)),False)
if __name__=='__main__':
    print([k for k in D if k not in('body','bones','targets')]); print('eyes',EYES,'Re',Re,'head',HJ,'H',BODY[G['body']].max(0),BODY[G['body']].min(0))
    print(sorted(k for k in T if k.startswith(('nose','neck','chin','head','cheek','l-cheek','forehead'))))
