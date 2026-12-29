"""Step 0: MakeHuman base body (CC0) with the mixamo rig, saved as plain numbers for girl.py."""
import bpy, importlib, numpy as np, os, gzip, pickle
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
S=lambda n: getattr(importlib.import_module('bl_ext.user_default.mpfb.services.'+n.lower()),n)
HS,AS,LS=S('HumanService'),S('AssetService'),S('LocationService')
macro={'gender':0.0,'age':.44,'muscle':.42,'weight':.38,'proportions':.8,'height':.5,'cupsize':.42,'firmness':.6,'race':{'asian':.25,'caucasian':.6,'african':.15}}
bm=HS.create_human(macro_detail_dict=macro); rig=HS.add_builtin_rig(bm,'mixamo')
def asset(n,sub,ext): return AS.find_asset_absolute_path(f'{n}.{ext}',asset_subdir=sub)
for sub,nm,k in (('teeth','teeth_base','Teeth'),('tongue','tongue01','Tongue')):
    try: HS.add_mhclo_asset(asset(nm,sub,'mhclo'),bm,asset_type=k,subdiv_levels=0)
    except Exception as e: print('skip',nm,e)
def mix(o):
    me=o.data
    if me.shape_keys:
        ks=me.shape_keys.key_blocks; b=np.array([v.co[:] for v in ks[0].data]); out=b.copy()
        for k in ks[1:]: out+=(np.array([v.co[:] for v in k.data])-b)*k.value
        return out
    return np.array([v.co[:] for v in me.vertices])
D={}
def grab(o):
    g={v.index:v.name for v in o.vertex_groups}
    return dict(co=mix(o),faces=[tuple(p.vertices) for p in o.data.polygons],mat=[p.material_index for p in o.data.polygons],uv=np.array([l.uv[:] for l in o.data.uv_layers[0].data]) if o.data.uv_layers else None,
        w=[{g[x.group]:x.weight for x in v.groups} for v in o.data.vertices])
D['body']=grab(bm)
for o in bpy.data.objects:
    if o.type=='MESH' and o is not bm: D[o.name.split('.')[-1] if '.' in o.name else o.name]=grab(o); print(o.name,len(o.data.vertices),o.matrix_world.translation)
print('scale',bm.scale,rig.scale,len(bm.data.vertices), bm.modifiers[:])
D['bones']={b.name:dict(h=np.array(b.head_local),t=np.array(b.tail_local),m=np.array(b.matrix_local),p=b.parent.name if b.parent else None,c=b.use_connect) for b in rig.data.bones}
T={}
base=LS.get_mpfb_data('targets')
for d in ('head','chin','cheek','eyes','mouth','nose','neck','forehead','eyebrows','expression/units/caucasian','hands'):
    for f in os.listdir(os.path.join(base,d)):
        if f.endswith('.gz'):
            i,v=[],[]
            for l in gzip.open(os.path.join(base,d,f),'rt'):
                q=l.split()
                if len(q)==4 and q[0].isdigit(): i.append(int(q[0])); x,y,z=map(float,q[1:]); v.append((x*.1,-z*.1,y*.1))
            T[('ex:' if 'expr' in d else '')+f.split('.')[0]]=(np.array(i),np.array(v))
D['targets']=T
pickle.dump(D,open('/home/user/lk/base.pkl','wb')); print(len(T),[ (n,v['h'].round(3)) for n,v in list(D['bones'].items())[:8]]); c=D['body']['co']; print(c.min(0),c.max(0))
gs=set(k for w in D['body']['w'] for k in w); print(sorted(g for g in gs if not g.startswith('mixamo'))[:80])
