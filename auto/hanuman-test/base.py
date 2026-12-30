"""Step 0: strong male MakeHuman body (CC0 data files only, read directly) with the mixamo rig, as plain numbers."""
import json,gzip,glob,os,pickle,numpy as np
D='/home/claude/makehumancommunity/mpfb2/src/mpfb/data/'
V,F,FG,cur=[],[],[],''
UV,FT=[],[]
for l in open(D+'3dobjs/base.obj'):
    q=l.split()
    if not q: continue
    if q[0]=='v': x,y,z=map(float,q[1:4]); V.append((x*.1,-z*.1,y*.1))
    elif q[0]=='f': F.append(tuple(int(a.split('/')[0])-1 for a in q[1:]))
V=np.array(V); N=len(V)
def tgt(p):
    i,v=[],[]
    for l in gzip.open(p,'rt'):
        q=l.split()
        if len(q)==4 and q[0].isdigit(): i.append(int(q[0])); x,y,z=map(float,q[1:]); v.append((x*.1,-z*.1,y*.1))
    return np.array(i,int),np.array(v,float).reshape(-1,3)
M=D+'targets/macrodetails/'
MAC=[('asian-male-young',.35),('caucasian-male-young',.45),('african-male-young',.20),('universal-male-young-maxmuscle-averageweight',.70),('universal-male-young-maxmuscle-maxweight',.30),('proportions/male-young-maxmuscle-averageweight-idealproportions',.6)]
co=V.copy()
for n,w in MAC: i,v=tgt(M+n+'.target.gz'); co[i]+=v*w
g=json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json')); W=[{} for _ in range(N)]
for k,r in g.items():
    for a,b in r:
        for i in range(a,b+1): W[i][k]=1.
for k,r in json.load(open(D+'rigs/standard/weights.mixamo.json'))['weights'].items():
    for i,w in r: W[i][k]=w
rig=json.load(open(D+'rigs/standard/rig.mixamo.json'))['bones']
def spec(s):
    ix=s['vertex_indices'] if s['strategy']=='MEAN' else [i for a,b in g[s['cube_name']] for i in range(a,b+1)]
    return ix
bones={k:dict(h=spec(b['head']),t=spec(b['tail']),roll=b['roll'],p=b['parent'] or None) for k,b in rig.items()}
T={}
for d in ('head','chin','cheek','eyes','mouth','nose','neck','forehead','eyebrows','expression/units/caucasian','hands','ears','arms','torso','legs','stomach','feet','hip'):
    for f in glob.glob(D+f'targets/{d}/*.target.gz'): T[('ex:' if 'expr' in d else '')+os.path.basename(f).split('.')[0]]=tgt(f)
pickle.dump(dict(co=co,faces=F,w=W,bones=bones,targets=T),open('/home/user/hn/base.pkl','wb')); print(N,len(F),len(T),co.min(0),co.max(0))
