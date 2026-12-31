import re,cv2,numpy as np
src=open('plate.py').read(); a=src.index('def strands'); b=src.index('face=poly'); im=cv2.imread('/home/claude/reels-channel/auto/hanuman-test/move/shot14b/face.png').astype(np.float32); H,W=im.shape[:2]; exec(src[a:b])
g=lambda p: np.array([(x/.67,y/.67) for x,y in p],np.float32)
def poly(p,blur=0,grow=0):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(p).astype(np.int32)],255)
    if grow: m=cv2.dilate(m,np.ones((grow,grow),np.uint8))
    m=m.astype(np.float32)/255; return cv2.GaussianBlur(m,(0,0),blur) if blur else m
face=poly(g([(180,300),(195,275),(240,262),(300,262),(345,280),(365,310),(368,360),(358,410),(320,452),(268,464),(222,448),(190,410),(180,360)]),blur=4)
ex=np.zeros((H,W),np.float32)
for p,gw,bl in(([(205,328),(222,312),(243,330),(222,342)],15,5),([(284,325),(305,310),(326,325),(305,340)],15,5),([(188,312),(215,290),(250,305),(215,302)],9,3),([(276,305),(320,280),(345,305),(318,295)],9,3),([(252,262),(268,262),(268,312),(252,312)],5,2),([(248,345),(290,345),(325,385),(300,412),(262,416),(212,395)],13,8)): ex=np.maximum(ex,poly(g(p),blur=bl,grow=gw))
fm=np.clip(face*(1-ex),0,1); cx,cy=g([(268,370)])[0]
def flow(x,y):
    u,v=x-cx,y-cy
    return np.arctan2(-abs(u)*.15-70,u) if v<-40 else np.arctan2(v*.8+75,u*.9)
f=strands(im,fm,flow,13,1.,.10,.09,1,.10); f=strands(f,fm,flow,18,1.,.05,.11,2,.16); f=f*.5+cv2.GaussianBlur(f,(0,0),.7)*.5
q=g([(438,462),(405,520),(350,600),(290,670),(215,730),(150,765)]); import scipy.interpolate as si; t=np.linspace(0,1,300); s=np.linspace(0,1,len(q)); c=np.stack([si.PchipInterpolator(s,q[:,i])(t) for i in(0,1)],1); tn=np.gradient(c,axis=0); tn/=np.linalg.norm(tn,axis=1,keepdims=True); n=np.stack([-tn[:,1],tn[:,0]],1); o=np.clip(f,0,255).astype(np.uint8); lt=cv2.GaussianBlur(f,(0,0),12)
sh=np.zeros((H,W),np.float32); cv2.polylines(sh,[np.round(c+[3,5]).astype(np.int32)],False,1.,8); o=(o*(1-.45*cv2.GaussianBlur(sh,(0,0),3))[...,None]).astype(np.uint8)
for j in range(3):
    p=c+n*((j-1)*4+1.2*np.sin(t*9+j*2))[:,None]
    for i in range(299): L=lt[int(np.clip(p[i,1],0,H-1)),int(np.clip(p[i,0],0,W-1))].mean(); cv2.line(o,tuple(np.round(p[i]*8).astype(int).tolist()),tuple(np.round(p[i+1]*8).astype(int).tolist()),(np.array([205,222,236])*(.6+.4*min(1,L/140))).tolist(),2,cv2.LINE_AA,3)
cv2.imwrite('face_new.png',o)
