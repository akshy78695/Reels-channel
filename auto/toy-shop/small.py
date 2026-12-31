"""Four soft toys from the shelves: rabbit, cat, pig, fox. Same sewn body, own ears and snouts. They mostly say 'shhh'."""
from toy import *
from functools import reduce
KIND=dict(rabbit=dict(c=(.86,.78,.66),c2=(.92,.60,.58),iris=((.10,.05,.03),(.35,.17,.08))),cat=dict(c=(.30,.33,.40),c2=(.80,.78,.76),iris=((.10,.16,.03),(.45,.60,.12))),pig=dict(c=(.90,.50,.50),c2=(.95,.66,.62),iris=((.05,.08,.14),(.18,.30,.46))),fox=dict(c=(.80,.27,.07),c2=(.93,.86,.74),iris=((.12,.06,.02),(.50,.28,.05))))
class Small(Char):
    def __init__(s,kind,fd=1.):
        super().__init__(kind); K=KIND[kind]; col=np.array(K['c']); c2=np.array(K['c2']); B=s.bone; B('root',None,(0,0,0)); B('body','root',(0,0,.3)); B('head','body',(0,.0,1.05))
        ex,ez,er=(.225,1.64,.158); EC=lambda q:np.array([q*ex,-.40,ez]); s.kind=kind
        ears={'rabbit':[cone((q*.19,.05,2.0),(q*.30,.10,2.75),.12,.10) for q in(1,-1)],'cat':[cone((q*.33,.02,1.92),(q*.42,.04,2.28),.19,.03) for q in(1,-1)],'pig':[cone((q*.36,-.10,1.96),(q*.52,-.30,2.10),.17,.07) for q in(1,-1)],'fox':[cone((q*.34,.02,1.95),(q*.46,.04,2.44),.20,.03) for q in(1,-1)]}[kind]
        sn={'rabbit':ell((0,-.50,1.42),(.17,.14,.13)),'cat':ell((0,-.50,1.43),(.19,.13,.13)),'pig':ell((0,-.56,1.47),(.17,.17,.14)),'fox':cone((0,-.42,1.46),(0,-.78,1.40),.20,.09)}[kind]
        pr=[('body',ell((0,0,.55),(.47,.40,.52))),('body',ell((0,-.02,.92),(.33,.29,.30)))]
        for q in(1,-1): pr.append(('body',cone((q*.24,-.20,.20),(q*.32,-.72,.18),.19,.18)))
        pr+=[('body',cone((.34,-.05,.93),(.50,-.30,.62),.145,.14)),('body',cone((.50,-.30,.62),(.34,-.46,.42),.14,.15)),('body',cone((-.34,-.05,.93),(-.58,-.40,.92),.145,.14)),('body',cone((-.58,-.40,.92),(-.16,-.66,1.18),.14,.135))]
        def f(p): return reduce(lambda a,b:smin(a,b,.07),[g(p) for _,g in pr])
        def h(p):
            d=reduce(lambda a,b:smin(a,b,.08),[ell((0,-.02,1.62),(.50,.44,.44))(p),sn(p)]+[g(p) for g in ears]+[ell((q*.24,-.22,1.46),(.22,.22,.18))(p) for q in(1,-1)])
            for q in(1,-1): d=smax(d,-(np.linalg.norm(p-EC(q),axis=-1)-er*1.10),.025)
            return d
        sk=NT(kind+'sk'); sk.set(Base_Color=tuple(col*.6),Roughness=.95); fm=hair_mat(kind+'f',.55,.6,1.2); pale=lambda p:np.clip(np.exp(-((p[:,0]/.24)**2+((p[:,2]-1.42)/.15)**2)**2)*(p[:,1]<-.4)*(kind!='pig')+np.exp(-((p[:,0]/.26)**2+((p[:,2]-.60)/.34)**2)**2)*(p[:,1]<-.2)*(p[:,2]<1.05),0,1)
        cl=lambda p,n:col*(1-pale(p)[:,None])+c2*pale(p)[:,None]
        v,fc,n=polymesh(f,(-.95,-1.05,-.1),(.95,.6,1.45),.04); s.body=s.part('b',v,fc,n,{'body':np.ones(len(v))},[sk.m]); fur(s,s.body,int(26000*fd),2,fm,lambda p:np.full(len(p),.065),cl,lambda p,n:np.array([0,-.1,-1.]),messy=.3,clump=.24,lift=1.)
        v,fc,n=polymesh(h,(-.85,-1.0,1.0),(.85,.6,2.95),.032); s.hd=s.part('h',v,fc,n,{'head':np.ones(len(v))},[sk.m]); ey=lambda p:np.minimum(*[np.linalg.norm(p-EC(q),axis=1) for q in(1,-1)]); fur(s,s.hd,int(34000*fd),3,fm,lambda p:.07*(.4+.6*sm(er*1.1,er*1.8,ey(p)))*(1-.5*pale(p)),cl,lambda p,n:nrm(p-np.array([0,-.6,1.5]))+np.array([0,.3,-.1]),keep=lambda p,n:sm(er*1.08,er*1.2,ey(p)),messy=.25,clump=.26)
        dk=plain(kind+'nz',(.05,.02,.02) if kind!='pig' else (.45,.12,.13),.35); ny,nz_={'rabbit':(-.64,1.47),'cat':(-.635,1.48),'pig':(-.735,1.47),'fox':(-.88,1.41)}[kind]
        if kind=='pig': [s.ride(mesh('n',*ballv((q*.055,ny+.005,nz_),(.022,.02,.035),10,8),[dk]),'head') for q in(1,-1)]
        else: s.ride(mesh('n',*ballv((0,ny,nz_),(.05,.035,.034),14,10),[dk]),'head')
        o=ballv((0,{'rabbit':-.625,'cat':-.62,'pig':-.69,'fox':-.70}[kind],1.345 if kind!='fox' else 1.325),(.045,.03,.045),14,10); s.ride(mesh('mo',*o,[plain(kind+'mo',(.12,.015,.015),.5)]),'head')
        em=eye_mat(kind+'e',*K['iris'],.46,.86); lm=plain(kind+'l',tuple(col*.55),.95); s.E=[Eye(s,'head',EC(q),er,em,lm,fm,col*.95,q,n=600,seed=80+q,yaw=q*9,flen=.035) for q in(1,-1)]
    def pose(s,pose,prm): s.solve(pose); s.update({}); [e.update(*prm['gaze'][i],*prm['lids'][i]) for i,e in enumerate(s.E)]
