"""Soft shapes -> meshes. Units: 1 = 10 cm. Characters face -Y."""
import numpy as np
from skimage.measure import marching_cubes
def ell(c,r,R=None):
    c=np.array(c,float); r=np.array(r,float)
    def f(p):
        q=p-c
        if R is not None: q=q@R
        k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1)+1e-9; return k0*(k0-1)/k1
    return f
def cone(a,b,r1,r2):
    a=np.array(a,float); b=np.array(b,float); ab=b-a; L=ab@ab
    def f(p):
        t=np.clip((p-a)@ab/L,0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(r1+(r2-r1)*t)
    return f
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def rot(ax,deg):
    a=np.radians(deg); c,s=np.cos(a),np.sin(a); return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
def polymesh(f,lo,hi,h,quad=True):
    """march the field f inside a box; returns verts, faces, normals"""
    lo=np.array(lo,float); hi=np.array(hi,float); n=np.ceil((hi-lo)/h).astype(int)+1; ax=[lo[i]+np.arange(n[i])*h for i in range(3)]
    V=np.empty(n,np.float32)
    for i,x in enumerate(ax[0]):
        Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij'); V[i]=f(np.stack([np.full_like(Y,x),Y,Z],-1))
    v,fc,_,_=marching_cubes(V,0.,spacing=(h,)*3); v=v+lo
    e=h*.6; g=np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],1); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9
    # settle the verts on the true surface, so nothing looks stepped
    for _ in range(2): v=v-g*np.clip(f(v),-h,h)[:,None]*.8
    a,b,c=v[fc[:,0]],v[fc[:,1]],v[fc[:,2]]; nn=np.cross(b-a,c-a)
    if (nn*g[fc[:,0]]).sum()<0: fc=fc[:,::-1]
    return v,fc,g
