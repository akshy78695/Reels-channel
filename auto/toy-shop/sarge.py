"""Sarge: a red tin wind-up robot, always too loud."""
from toy import *
def rbox(c,h,r):
    c=np.array(c,float); h=np.array(h,float)-r
    def f(p): q=np.abs(p-c)-h; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    return f
def tin(name,col,sc=1.):
    x=NT(name); n=x.noise(x.co(),7*sc,6,.65); w=x.ramp(n,[(.60,(0,0,0)),(.66,(1,1,1))]); f=x.noise(x.co(),40,3); x.set(Base_Color=x.mix(w,x.mix(x.math('MULTIPLY',f,.35),col,tuple(v*.55 for v in col)),(.30,.26,.22)),Metallic=x.math('MULTIPLY',w,.9),Roughness=x.math('ADD',.24,x.math('MULTIPLY',f,.22)),Coat_Weight=.35,Coat_Roughness=.15,Normal=x.bump(w,.25,.01)); return x.m
class Sarge(Char):
    def __init__(s):
        super().__init__('sar'); B=s.bone; B('root',None,(0,0,0)); B('body','root',(0,0,.9)); B('head','body',(0,0,2.05)); B('key','body',(0,.62,1.45)); B('armL','body',(.80,0,1.85)); B('armR','body',(-.80,0,1.85)); B('jaw','head',(0,-.3,2.35))
        red,crm,stl,dk=tin('tred',(.52,.035,.03)),tin('tcrm',(.74,.60,.38),1.3),plain('tstl',(.55,.53,.50),.28,1.),plain('tdk',(.03,.03,.035),.5); blu=tin('tblu',(.05,.20,.34))
        def put(f,lo,hi,h,m,b): v,fc,n=polymesh(f,lo,hi,h); return s.ride(mesh('sg',v,fc,[m]),b)
        put(rbox((0,0,1.40),(.74,.52,.66),.14),(-.9,-.7,.6),(.9,.7,2.2),.04,red,'body'); put(rbox((0,-.50,1.42),(.50,.06,.40),.05),(-.6,-.7,.9),(.6,-.3,1.95),.025,crm,'body')
        put(rbox((0,0,2.62),(.66,.50,.46),.17),(-.8,-.7,2.0),(.8,.7,3.2),.035,blu,'head'); put(rbox((0,-.44,2.42),(.40,.12,.15),.05),(-.5,-.65,2.2),(.5,-.25,2.65),.02,stl,'head')
        for i in range(7): v,f=tube([(-.30+.1*i,-.565,2.33),(-.30+.1*i,-.565,2.51)],.018,8); s.ride(mesh('gr',v,f,[dk]),'head')
        cyl=lambda a,b,r,m,bn,k=20:s.ride(mesh('cy',*tube([a,b],r,k),[m],smooth=False),bn)
        cyl((0,0,2.04),(0,0,2.18),.26,stl,'head'); cyl((0,0,3.05),(0,0,3.42),.028,stl,'head'); v,f=ballv((0,0,3.50),(.10,.10,.10)); g=NT('bulb'); g.set(Base_Color=(.8,.1,.05),Emission_Color=(1,.25,.1),Emission_Strength=2.5,Roughness=.2); s.ride(mesh('bl',v,f,[g.m]),'head')
        for q in(1,-1):
            cyl((q*.64,0,2.68),(q*.80,0,2.68),.17,stl,'head'); v,f=ballv((q*.80,0,1.85),(.20,.20,.20)); s.ride(mesh('sh',v,f,[stl]),'arm'+('L' if q>0 else 'R')); n='arm'+('L' if q>0 else 'R'); P=[(q*(.92+.10*math.sin(t*1.5)),-.30*t*t,1.80-.80*t) for t in np.linspace(0,1,26)]; R=[.115+.022*(i%2) for i in range(26)]; s.ride(mesh('am',*tube(P,R,16),[stl]),n)
            for a in(-1,1): P=[(q*1.02+a*.15*math.sin(t*2.6),-.32-.10*t,.98-.32*t) for t in np.linspace(0,1,8)]; s.ride(mesh('cl',*tube(P,.05,10),[red]),n)
            put(rbox((q*.36,-.05,.38),(.20,.22,.40),.08),(q*.36-.3,-.4,-.1),(q*.36+.3,.3,.85),.04,stl,'root'); put(rbox((q*.36,-.18,.10),(.28,.42,.13),.09),(q*.36-.4,-.75,-.1),(q*.36+.4,.4,.3),.035,red,'root')
            for z in(.86,1.94): v,f=ballv((q*.60,-.51,z),(.04,.02,.04),10,6); s.ride(mesh('rv',v,f,[stl]),'body')
        # gauge, buttons, key
        v,f=ballv((-.20,-.565,1.55),(.16,.03,.16)); s.ride(mesh('gg',v,f,[plain('gw',(.85,.82,.72),.25)]),'body'); s.ride(mesh('nd',*tube([(-.20,-.60,1.55),(-.11,-.60,1.65)],.012,6),[plain('ndr',(.6,.02,.02),.4)]),'body')
        for i,c in enumerate(((.75,.08,.04),(.85,.55,.05),(.10,.45,.15))): v,f=ballv((.10+.17*i,-.57,1.55),(.060,.035,.060)); s.ride(mesh('bt',v,f,[plain('bt',c,.25)]),'body')
        cyl((0,.45,1.45),(0,.95,1.45),.05,stl,'key')
        for q in(1,-1): a=np.linspace(0,2*np.pi,22); s.ride(mesh('ky',*tube([(q*.20+.17*math.cos(t),.95,1.45+.15*math.sin(t)) for t in a],.04,8),[stl]),'key')
        em=eye_mat('sareye',(.30,.13,.01),(.95,.60,.10),.40,.84); ld=tin('tlid',(.05,.17,.29)); s.E=[Eye(s,'head',(q*.29,-.40,2.80),.235,em,ld,None,(1,1,1),q,n=0,seed=5) for q in(1,-1)]
        for q in(1,-1): a=np.linspace(0,2*np.pi,30); s.ride(mesh('rim',*tube([(q*.29+.255*math.cos(t),-.50,2.80+.255*math.sin(t)) for t in a],.032,8),[stl]),'head')
    def pose(s,pose,prm):
        s.solve(pose); s.update({}); [e.update(*prm['gaze'][i],*prm['lids'][i]) for i,e in enumerate(s.E)]
