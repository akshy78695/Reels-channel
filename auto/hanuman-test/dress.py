"""Dhoti, sash, gold: crown, ear rings, armlets, bracelets, anklets, beads, sacred thread, gada. All ride on the same bones."""
from han import *
BO=S.BONES; WZ=.745      # waist height
def gold(): 
    m=bpy.data.materials.get('gold')
    if m: return m
    x=NT('gold'); tc=x.n('ShaderNodeTexCoord').outputs['Object']; n=x.noise(tc,140,3); x.set(Base_Color=(1.0,.60,.18),Metallic=1.,Emission_Color=(1.,.50,.12),Emission_Strength=.035,Roughness=x.math('ADD',.16,x.math('MULTIPLY',n,.16)),Normal=x.bump(x.noise(tc,60,3),.10,.002)); return x.m
def ring(name,c,ax,R_,r_,mat,n=48,k=10,flat=1.,ell=None):
    ax=np.asarray(ax,float); ax/=np.linalg.norm(ax); u=np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [0,1.,0]); u/=np.linalg.norm(u); v=np.cross(ax,u); vs,fs=[],[]
    for i in range(n):
        t=2*math.pi*i/n; o=u*math.cos(t)+v*math.sin(t); rr=R_ if ell is None else ell(o)
        for j in range(k): a=2*math.pi*j/k; vs.append(c+o*(rr+math.cos(a)*r_)+ax*math.sin(a)*r_*flat)
    for i in range(n):
        for j in range(k): a=i*k+j; b=i*k+(j+1)%k; q=((i+1)%n)*k; fs.append((a,q+j,q+(j+1)%k,b))
    return vs,fs
def ballv(c,r_,sc=(1,1,1),n=12,m=9):
    vs,fs=[],[]
    for i in range(m+1):
        for j in range(n): t=math.pi*i/m; p=2*math.pi*j/n; vs.append(np.array(c)+r_*np.array([math.sin(t)*math.cos(p)*sc[0],math.sin(t)*math.sin(p)*sc[1],math.cos(t)*sc[2]]))
    for i in range(m):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; fs.append((a,b,b+n,a+n))
    return vs,fs
def lathe(pr,n=48,c=(0,0,0),lobes=0,amp=0,lz=None):
    vs,fs=[],[]
    for r_,z in pr:
        for j in range(n): p=2*math.pi*j/n; k=1+amp*abs(math.cos(lobes*p/2)) if lobes and (lz is None or lz[0]<z<lz[1]) else 1; vs.append((c[0]+r_*k*math.cos(p),c[1]+r_*k*math.sin(p),c[2]+z))
    for i in range(len(pr)-1):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; fs.append((a,b,b+n,a+n))
    return vs,fs
def radial(pts):
    """outline of a slice: how far it reaches in a direction"""
    a=np.arctan2(pts[:,1],pts[:,0]); d=np.linalg.norm(pts[:,:2],axis=1); th=np.linspace(-math.pi,math.pi,72,endpoint=False); q=[]
    for t in th: k=np.abs((a-t+math.pi)%(2*math.pi)-math.pi)<.14; q.append(d[k].max() if k.any() else np.nan)
    q=np.array(q); ok=~np.isnan(q); q=np.interp(np.arange(72),np.nonzero(ok)[0],q[ok],period=72); from scipy.ndimage import gaussian_filter1d; q=gaussian_filter1d(q,1.6,mode='wrap'); return lambda o:float(np.interp((math.atan2(o[1],o[0])+math.pi)/(2*math.pi)*72,np.arange(72),q,period=72))
class Pile:
    def __init__(s): s.v,s.f,s.m,s.mats=[],[],[],[]
    def add(s,vf,mat):
        k=len(s.v); vs,fs=vf; s.v+=list(vs); s.f+=[tuple(i+k for i in f) for f in fs]
        if mat not in s.mats: s.mats.append(mat)
        s.m+=[s.mats.index(mat)]*len(fs)
    def make(s,name): return mesh(name,s.v,s.f,s.mats,True,s.m)
def limb_ring(pile,bone,frac,mat,r_,flat=1.,gap=.004,end=None):
    a,b=BO[P+bone]['h'],BO[P+(end or bone)]['h'] if end else BO[P+bone]['t']; ax=b-a; L=np.linalg.norm(ax); ax/=L; t=(CO-a)@ax; w=_w(bone)>.72; q=w&(np.abs(t-L*frac)<.012); c0=a+ax*L*frac; pts=CO[q]-c0; pts-=np.outer(pts@ax,ax); cc=(pts.max(0)+pts.min(0))/2; pts=pts-cc
    def ell(o): d=pts@o; k=(pts@o)/np.linalg.norm(pts,axis=1)>.93; return (np.linalg.norm(pts[k],axis=1).max() if k.any() else np.percentile(np.linalg.norm(pts,axis=1),90))+gap
    th=np.linspace(0,2*math.pi,48,endpoint=False); pile.add(ring('r',c0+cc,ax,0,r_,mat,48,10,flat,ell),mat); return c0+cc,ax,ell
def cloth_mat(name,c1,c2,fleck=True):
    x=NT(name); tc=x.n('ShaderNodeTexCoord').outputs['Object']; n=x.noise(tc,34,4,.6); c=x.mix(n,tuple(v*.78 for v in c1),tuple(min(1,v*1.18) for v in c1)); c=x.mix(x.attr('bord'),c,c2); w=x.noise(tc,900,2); mp=x.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(34,34,3.2); x.l(tc,mp.inputs[0]); folds=x.noise(mp.outputs[0],1.,3,.5,.6); x.set(Base_Color=c,Metallic=x.math('MULTIPLY',x.attr('bord'),.75),Roughness=x.mix(x.attr('bord'),(.68,)*3,(.34,)*3),Sheen_Weight=.35,Sheen_Roughness=.4,Normal=x.bump(folds,.75,.011,x.bump(w,.25,.0006))); return x.m
HIDE=np.zeros(len(CO),bool)
def hide(o):
    g=o.vertex_groups.new(name='under'); g.add([int(i) for i in np.nonzero(HIDE)[0]],1,'REPLACE'); m=o.modifiers.new('mask','MASK'); m.vertex_group='under'; m.invert_vertex_group=True; o.modifiers.move(len(o.modifiers)-1,0)
def dhoti(r):
    """a wrapped dhoti: the hips and thighs pushed out with folds, gathered under the knee"""
    lo=.285; sel=(_w('Hips','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','Spine')>.5)&(CO[:,2]<WZ+.012)&(CO[:,2]>lo-.03); fs=[f for f in FACES if sel[list(f)].all()]; u=sorted({i for f in fs for i in f}); m={a:b for b,a in enumerate(u)}; c=CO[u]; n=NRM[u]
    # smooth the anatomy away
    import scipy.sparse as sp; F=[tuple(m[i] for i in f) for f in fs]; i_,j_=[],[]
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): i_+=[a,b]; j_+=[b,a]
    A=sp.csr_matrix((np.ones(len(i_)),(i_,j_)),(len(u),len(u))); A.data[:]=1; d=np.asarray(A.sum(1)).ravel(); L=sp.diags(1/d)@A; cs=c.copy()
    edge=np.zeros(len(u),bool); from collections import Counter; e=Counter(tuple(sorted(q)) for f in F for q in zip(f,f[1:]+f[:1])); edge[[i for q,k in e.items() if k==1 for i in q]]=True
    for _ in range(10): q=L@cs; cs=np.where(edge[:,None],cs,q)
    z=c[:,2]; side=np.sign(c[:,0]); hx=np.abs(c[:,0]); legc=np.array([BO[P+'LeftUpLeg']['h'][0],BO[P+'LeftUpLeg']['h'][1]]); ang=np.arctan2(hx-legc[0],-(c[:,1]-legc[1]))
    low=sm(WZ-.05,lo+.06,z); out=.024+.034*low*(1-sm(lo+.05,lo-.01,z)*.65); fold=np.sin(ang*13+z*26*side+1.7*np.sin(z*17))*.5+.5*np.sin(ang*23-z*40+2*np.sin(z*11)); out=out+.0075*fold*sm(WZ,WZ-.10,z)*(1-.4*sm(lo+.05,lo,z)); inner=sm(.055,.012,hx); out=out*(1-.75*inner)
    nn=n.copy(); nn[:,2]*=.25; nn/=np.linalg.norm(nn,axis=1)[:,None]; v=cs+nn*out[:,None]; v[:,2]-=.012*low; o=mesh('dhoti',v,F,[cloth_mat('dhotim',(.62,.085,.018),(.90,.52,.12))]); fattr(o,'bord',(sm(lo+.026,lo+.020,z))); rigged(o,r,[S.W0[BI[i]] for i in u]); HIDE[:]=False; HIDE[[i for i in u if lo+.03<CO[i,2]<WZ-.012]]=True; x=o.modifiers.new('t','SOLIDIFY'); x.thickness=.004; x.offset=0; x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=1; return o
def panel(r):
    """the pleated end that hangs in front, and two sash ends"""
    m=cloth_mat('panelm',(.66,.10,.02),(.90,.52,.12)); m2=cloth_mat('sashm',(.80,.34,.035),(.90,.52,.12))
    y0=CO[(np.abs(CO[:,0])<.05)&(np.abs(CO[:,2]-WZ+.05)<.03)][:,1].min()
    def strip(name,x0,w0,w1,z0,z1,npl,mat,yo,sk=0.):
        nu,nv=npl*8+1,26; vs,fs,bd=[],[],[]
        for j in range(nv):
            v=j/(nv-1); z=z0+(z1-z0)*v; w=w0+(w1-w0)*v**.8
            for i in range(nu): u=i/(nu-1); a=u*npl*2*math.pi; vs.append((x0+sk*v+(u-.5)*w,y0-yo-.012*math.sin(math.pi*u)-.026*v+.010*math.cos(a)*(.35+.65*v)+.006*math.sin(v*7+u*3)*v,z-.012*math.sin(math.pi*u)*v+.004*math.cos(a)*v)); bd.append(1. if v>.93 or u<.035 or u>.965 else 0.)
        for j in range(nv-1):
            for i in range(nu-1): a=j*nu+i; fs.append((a,a+1,a+nu+1,a+nu))
        o=mesh(name,vs,fs,[mat]); fattr(o,'bord',bd); x=o.modifiers.new('t','SOLIDIFY'); x.thickness=.003; rigged(o,r,P+'Hips'); o.modifiers.move(1,0); return o
    a=strip('front',0,.10,.21,WZ-.01,.30,7,m,.020); b=strip('sash1',.055,.045,.075,WZ,.43,2,m2,.040,.03); c=strip('sash2',.095,.045,.07,WZ,.50,2,m2,.034,.05); return a,b,c
def belt(r):
    g=gold(); p=Pile(); q=(np.abs(CO[:,2]-WZ)<.012)&(_w('Hips','Spine')>.4); pts=CO[q][:,:2]; cc=np.array([0,(pts[:,1].max()+pts[:,1].min())/2]); pts=pts-cc
    def ell(gap):
        f=lambda o,q=radial(pts):q(o)+gap
        return f
    red=cloth_mat('sashm2',(.80,.34,.035),(.90,.52,.12)); c=np.array([0,cc[1],WZ]); p.add(ring('b',c,(0,0,1),0,.016,red,72,12,1.7,ell(.012)),red); 
    p.add(ring('b',c+[0,0,.024],(0,0,1),0,.0055,g,72,8,1.,ell(.024)),g); p.add(ring('b',c-[0,0,.024],(0,0,1),0,.0055,g,72,8,1.,ell(.026)),g)
    y=cc[1]-ell(.030)(np.array([0,-1.,0])); p.add(ballv((0,y,WZ),.030,(1,.35,1)),g); p.add(ballv((0,y-.009,WZ),.015,(1,.5,1)),plain('ruby',(.42,.010,.018),.12,0,Coat_Weight=1.)); o=p.make('belt'); fattr(o,'bord',np.zeros(len(p.v))); rigged(o,r,P+'Hips'); return o
def ornaments(r):
    g=gold(); ruby=bpy.data.materials.get('ruby') or plain('ruby',(.42,.010,.018),.12,0,Coat_Weight=1.); bead=plain('bead',(.23,.085,.035),.42); green=plain('emer',(.012,.20,.085),.12,0,Coat_Weight=1.)
    for s in('Left','Right'):
        p=Pile(); [limb_ring(p,s+'Arm',f,g,q,1.6,.005,s+'ForeArm') for f,q in((.52,.0070),(.60,.0045),(.44,.0045))]; c,ax,ell=limb_ring(Pile(),s+'Arm',.52,g,.001,1,.012,s+'ForeArm'); d=np.array([0,-1.,0]) ; d-=ax*d.dot(ax); d/=np.linalg.norm(d); p.add(ballv(c+d*ell(d),.021,(1,.45,1.15)),g); p.add(ballv(c+d*(ell(d)+.007),.011,(1,.55,1.1)),ruby); rigged(p.make('arml'+s),r,P+s+'Arm')
        p=Pile(); [limb_ring(p,s+'ForeArm',f,g,q,1.5,.004,s+'Hand') for f,q in((.90,.0065),(.80,.0065),(.85,.0045))]; rigged(p.make('kada'+s),r,P+s+'ForeArm')
        p=Pile(); limb_ring(p,s+'Leg',.88,g,.0080,1.3,.006,s+'Foot'); rigged(p.make('ank'+s),r,P+s+'Leg')
        # ear ring: a heavy hoop with a drop
        sg=1 if s=='Left' else -1; e=CO[(EARW>.6)&(CO[:,0]*sg>0)]; lob=e[np.argmin(e[:,2])]+np.array([sg*.004,-.004,.006]); p=Pile(); p.add(ring('h',lob+np.array([0,0,-.021]),(0.35*sg,1,0),.020,.0042,g,36,8),g); p.add(ballv(lob+np.array([0,0,-.047]),.0085),g); p.add(ballv(lob+np.array([0,-.004,-.047]),.0055),ruby); rigged(p.make('kundal'+s),r,P+'Head')
    # beads on the chest: one short gold, one long brown; and the sacred thread
    def drape(path,fn):
        out=[]
        for q,dirv in path:
            h=TREE.ray_cast(Vector(q-dirv*.5),Vector(dirv)); 
            if h[0] is not None: out.append((np.array(h[0]),np.array(h[1])))
        return out
    ny=CO[HD<.5][:,2].max()
    for nm,dz,dep,mat,rr,n in(('short',-.015,.105,g,.0075,64),('long',-.02,.235,bead,.0080,92)):
        p=Pile(); path=[]
        z0=BO[P+'Neck']['h'][2]+.005
        for a in np.linspace(-1.9,1.9,n): d=np.array([math.sin(a),-math.cos(a),0]); path.append((np.array([0,BO[P+'Neck']['h'][1]+.0,z0+dz-dep*max(0,math.cos(a))**1.35]),-d))
        L=[]
        for q,dv in path:
            h=TREE.ray_cast(Vector(q-dv*.45),Vector(dv)); 
            if h[0] is not None: L.append(np.array(h[0])+np.array(h[1])*(rr*.9+.004))
        L=np.array(L); s_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); m=int(s_[-1]/(rr*1.95)); L=np.stack([np.interp(np.linspace(0,s_[-1],m),s_,L[:,i]) for i in range(3)],1); [p.add(ballv(q,rr*(1 if nm=='long' or i%4 else 1.25),(1,1,1),8,6),mat) for i,q in enumerate(L)]; c=L[len(L)//2]
        if nm=='short': p.add(ballv(c+np.array([0,-.004,-.020]),.017,(1,.45,1.2)),g); p.add(ballv(c+np.array([0,-.011,-.020]),.009,(1,.5,1.2)),green)
        else: p.add(ballv(c+np.array([0,-.004,-.014]),.0125),g)
        o=p.make('mala'+nm); rigged(o,r,near_weights(np.array(p.v),8))
    tw=_w('Hips','Spine','Spine1','Spine2','LeftShoulder','RightShoulder','Neck')>.35; T2=BVHTree.FromPolygons([tuple(c) for c in CO],[f for f in FACES if tw[list(f)].all()]); sh=BO[P+'LeftArm']['h']; top=np.array([sh[0]*.62,BO[P+'Neck']['h'][1],sh[2]+.05]); bot=np.array([-.135,BO[P+'Spine']['h'][1],WZ+.045]); c=(top+bot)/2; e1=(top-bot); e1/=np.linalg.norm(e1); L=[]
    for a in np.linspace(0,2*math.pi,120,endpoint=False):
        d_=e1*math.cos(a)*1.15+np.array([0,-1.,0])*math.sin(a)*.62; d_/=np.linalg.norm(d_); h=T2.ray_cast(Vector(c+d_*.7),Vector(-d_))
        if h[0] is not None: L.append(np.array(h[0])+np.array(h[1])*.012)
    L=np.array(L); from scipy.ndimage import gaussian_filter1d; L=gaussian_filter1d(L,1.3,axis=0,mode='wrap'); L=np.concatenate([L,L[:2]])
    for k in range(3): V,F=tube(L+np.array([.0045*(k-1),0,.0045*(k-1)]),lambda t:.0019,'',None,6); o=mesh('janeu%d'%k,V,F,[plain('thread%d'%k,(.86,.74,.52),.7)]); rigged(o,r,near_weights(V,8))
def crown(r):
    """a tall tapering gold mukut in tiers, with a leaf on the front and one over each temple"""
    g=gold(); p=Pile(); ruby=bpy.data.materials['ruby']; green=bpy.data.materials['emer']; q=CO[(HD>.9)&(EARW<.1)]; base=EZ+ER*2.14; k=np.abs(q[:,2]-base)<.012; pts=q[k][:,:2]; cc=np.array([0,(pts[:,1].max()+pts[:,1].min())/2]); pts=pts-cc; R0=radial(pts); c=np.array([0,cc[1],base]); n=128
    prof=[(0,1.,.020,0),(.005,1.,.026,0),(.012,1.,.021,0),(.030,1.,.022,0),(.036,1.,.028,0),(.043,1.,.021,0),(.060,.93,.016,1),(.082,.80,.014,1),(.100,.68,.012,1),(.103,.66,.020,0),(.110,.65,.019,0),(.113,.62,.010,0),(.130,.52,.008,1),(.146,.42,.006,1),(.149,.41,.013,0),(.155,.40,.012,0),(.158,.36,.004,0),(.172,.26,.002,0),(.182,.17,0,0),(.186,.16,.006,0),(.192,.12,.006,0),(.200,.06,0,0),(.214,.02,0,0),(.222,.0,0,0)]; vs,fs=[],[]
    for z,sc,ad,fl in prof:
        for i in range(n): t=2*math.pi*i/n; o=np.array([math.sin(t),-math.cos(t),0]); vs.append(c+o*((R0(o)*(1-.25*sm(.05,.15,z))+.25*sm(.05,.15,z)*.115)*sc+ad-.010*(1-sm(.0,.1,z))+fl*.0055*abs(math.cos(t*13)))+np.array([0,0,z]))
    for j in range(len(prof)-1):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; fs.append((a,b,b+n,a+n))
    p.add((vs,fs),g)
    for i in range(26): t=2*math.pi*(i+.5)/26; o=np.array([math.sin(t),-math.cos(t),0]); p.add(ballv(c+o*(R0(o)+.014)+np.array([0,0,.021]),.0058 if i%2 else .0045,(1,1,1),8,6),ruby if i%2 else g)
    def leaf(t,L,W_,st):
        o=np.array([math.sin(t),-math.cos(t),0]); sx=np.array([math.cos(t),math.sin(t),0]); q0=c+o*(R0(o)+.017)+np.array([0,0,.006]); nu,nv=15,24
        for sgn in(1,-1):
            vs,fs=[],[]
            for j in range(nv):
                v=j/(nv-1); w=W_*max(0,math.sin(math.pi*min(1,v*.92+.08)))**.8*(1-.30*v)+.0006
                for i in range(nu): u=i/(nu-1)*2-1; vs.append(q0+sx*u*w+o*(.006*(1-u*u)*sgn+(.0022*math.cos((v*9-abs(u)*1.3)*2*math.pi)*(1-abs(u)**3)*min(1,abs(u)*6) if sgn>0 else 0)+(.0035*math.exp(-(u*7)**2) if sgn>0 else 0)-.020*v*v)+np.array([0,0,L*v]))
            for j in range(nv-1):
                for i in range(nu-1): a=j*nu+i; fs.append((a,a+1,a+nu+1,a+nu))
            p.add((vs,fs),g)
        p.add(ballv(q0+o*.009+np.array([0,0,.018]),st,(1,.8,1.1)),ruby if abs(t)>.1 else green)
    leaf(0,.125,.034,.0105); leaf(.98,.075,.021,.0062); leaf(-.98,.075,.021,.0062)
    o=p.make('crown'); co=np.array([v.co[:] for v in o.data.vertices]); a=math.radians(9); q=co-c; q=np.stack([q[:,0],q[:,1]*math.cos(a)+q[:,2]*math.sin(a),q[:,2]*math.cos(a)-q[:,1]*math.sin(a)],1); o.data.vertices.foreach_set('co',(q+c).astype(np.float32).ravel()); rigged(o,r,P+'Head'); x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=1; return base
def tilak(r):
    """saffron-red mark on the brow, laid on the skin"""
    m=plain('tilakm',(.62,.045,.012),.6); vs,fs=[],[]; nu,nv=9,22; z0=EZ+.012; z1=EZ+ER*1.32
    for j in range(nv):
        v=j/(nv-1); w=.0062*(math.sin(math.pi*(v*.86+.10))**.6)*(1.25-.75*v)
        for i in range(nu): u=i/(nu-1)*2-1; h=TREE.ray_cast(Vector((u*w,-.8,z0+(z1-z0)*v)),Vector((0,1,0))); vs.append(np.array(h[0])+np.array(h[1])*(.0011*(1-u*u)+.0002))
    for j in range(nv-1):
        for i in range(nu-1): a=j*nu+i; fs.append((a,a+1,a+nu+1,a+nu))
    V=np.array(vs); o=mesh('tilak',V,fs,[m]); transfer(o,V); rigged(o,r,P+'Head')
def gada():
    """mace, handle along +Z, grip at the origin"""
    g=gold(); p=Pile(); dk=plain('gripm',(.36,.05,.02),.6); p.add(lathe([(0,-.17),(.016,-.165),(.021,-.15),(.016,-.135),(.012,-.13),(.012,-.06)]),g); p.add(lathe([(.0125,-.06),(.0135,-.04),(.0125,-.02),(.0135,0),(.0125,.02),(.0135,.04),(.0125,.06)]),dk); p.add(lathe([(.012,.06),(.012,.30),(.022,.31),(.026,.325),(.022,.34),(.030,.35),(.036,.36)]),g)
    pr=[(.036+.074*math.sin(math.pi*u)**.75,.36+.17*u) for u in np.linspace(0,1,22)]; p.add(lathe(pr,96,lobes=16,amp=.085,lz=(.37,.52)),g); p.add(lathe([(.036,.53),(.030,.54),(.034,.552),(.020,.565),(.012,.59),(.004,.612),(0,.615)]),g); return p.make('gada')
from han import _w
def all(r): dhoti(r); panel(r); belt(r); ornaments(r); crown(r); tilak(r)
