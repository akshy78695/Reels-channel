import json; src=open('/home/user/hs/shot.py').read().split("if __name__=='__main__':")[0]; exec(compile(src,'shot','exec'))
out={}; c0=(np.array(EYES['l'][0])+np.array(EYES['r'][0]))/2
def pj(p,c):
    o=np.array(c[0]); d=np.array(c[1])-o; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,d); v=np.asarray(p)-o; z=v@d; f=c[2]/36*384; return 192+f*(v@r)/z,336-f*(v@u)/z,f/z
for f in range(1,82):
    H=headm(f); c=camera(f); q=(H@np.append(c0,1))[:3]; s=(H@np.append(c0+np.array([0,.09,0]),1))[:3]; out[f]=[*pj(q,c),*pj(s,c)]
json.dump(out,open('/home/user/st/proj.json','w'))
for f in (14,20,26,30,34,38,41,45): print(f,[round(float(v),1) for v in out[f]])
