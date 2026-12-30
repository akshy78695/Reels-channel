"""Overview of the shot from outside: camera path (orange), five camera positions. usage: over.py OUT.png"""
import sys,os; OUT=sys.argv[1]; os.environ['CAMX']='((3.9,-10.6,3.2),(.55,-1.6,2.95),37,(0,-1.,2.),30.)'
src=open('/home/user/hs/shot.py').read().split("if __name__=='__main__':")[0]; exec(compile(src,'shot','exec'))
S_=Show(1600,24,.12,True); sc=S_.sc; sc.render.resolution_y=1000; f=45; S_.frame(f); sc.view_settings.exposure=1.35
def glow(n,c,e): x=NT(n); x.set(Base_Color=(0,0,0),Emission_Color=c,Emission_Strength=e); return x.m
org,wh,gr=glow('po',(1.,.35,.05),2.2),glow('pw',(.9,.92,1.),1.2),glow('pg',(.2,1.,.4),2.)
P_=[np.array(camera(k)[0]) for k in range(1,82,2)]; V,F=tube(P_,lambda t:.018,'',None,8); mesh('path',V,F,[org])
Q=[np.array(leafpos(k)[0]) for k in range(1,48,2)]
for q in Q[::2]: mesh('dot',*DR.ballv(tuple(q),.016,(1,1,1),8,6),[gr])
for k in (1,16,28,40,81):
    c=camera(k); o=np.array(c[0]); d=nrm_(np.array(c[1])-o); r=nrm_(np.cross(d,[0,0,1])); u=np.cross(r,d); L=.55; hw=L*18/c[2]*1.0; hh=hw*832/480; p=[o+d*L+r*a*hw+u*b*hh for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b in [(o,q) for q in p]+[(p[i],p[(i+1)%4]) for i in range(4)]: V,F=tube([a,(a+b)/2,b],lambda t:.008,'',None,6); mesh('cam_',V,F,[wh])
    mesh('cb',*DR.ballv(tuple(o),.05,(1,1,1),12,8),[org])
sc.cycles.max_bounces=3; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
