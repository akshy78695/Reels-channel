import cv2, numpy as np
rng=np.random.default_rng(3)
im=cv2.imread('last.png').astype(np.float32); H,W=im.shape[:2]
fc=lambda pts: np.array([(x/2+60,y/2+920) for x,y in pts],np.float32)       # face.png -> picture
cc=lambda pts: np.array([(x,y+1380) for x,y in pts],np.float32)
def poly(p,blur=0,grow=0):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(p).astype(np.int32)],255)
    if grow: m=cv2.dilate(m,np.ones((grow,grow),np.uint8))
    m=m.astype(np.float32)/255; return cv2.GaussianBlur(m,(0,0),blur) if blur else m
# --- the leaf, cut out to be used again
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV)
box=np.zeros((H,W),np.uint8); box[1150:1250,400:560]=1
g=((hsv[...,0]>35)&(hsv[...,0]<85)&(hsv[...,1]>90)&(box>0)).astype(np.uint8)
g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
a=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.0); ys,xs=np.where(g>0); print('leaf',xs.min(),xs.max(),ys.min(),ys.max())
cv2.imwrite('leaf.png',np.dstack([im,np.clip(a*1.15,0,1)*255])[ys.min()-8:ys.max()+9,xs.min()-8:xs.max()+9].astype(np.uint8)); np.save('leafpos.npy',[xs.min()-8,ys.min()-8])
# --- nose without the leaf: mirror his other nostril side across the middle line of the nose, then match the light
hole=cv2.dilate(g,np.ones((13,13),np.uint8))
A=fc([(722,300)])[0]; B=fc([(797,650)])[0]; d=(B-A)/np.linalg.norm(B-A); n=np.array([-d[1],d[0]])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dist=(xx-A[0])*n[0]+(yy-A[1])*n[1]
base=cv2.inpaint(im.astype(np.uint8),hole,9,cv2.INPAINT_TELEA).astype(np.float32)
mir=cv2.remap(base,xx-2*dist*n[0],yy-2*dist*n[1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
base=cv2.inpaint(im.astype(np.uint8),hole,9,cv2.INPAINT_TELEA).astype(np.float32)
ys,xs=np.where(hole>0); c=(int((xs.min()+xs.max())//2),int((ys.min()+ys.max())//2))
pl=cv2.seamlessClone(np.clip(mir,0,255).astype(np.uint8),base.astype(np.uint8),(hole*255),c,cv2.NORMAL_CLONE).astype(np.float32)
cv2.imwrite('nose_a.png',np.hstack([z[1080:1330,330:680] for z in (im,base,mir,pl)]))
nm=poly(fc([(832,640),(845,600),(880,568),(890,578),(870,615)]),blur=2.5)[...,None]; pl=pl*(1-nm*.8)+np.array([18,16,40],np.float32)*nm*.8
np.save('p1.npy',pl); np.save('hole.npy',hole)
# --- gold cords out, white cotton thread in
def line(pts,w):
    m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.round(cc(pts)).astype(np.int32)],False,255,w); return m
cord=line([(92,300),(84,345),(95,400),(120,455),(155,495),(200,525),(240,545)],50)|line([(770,38),(735,48),(714,85),(722,120),(770,158),(815,185),(845,225),(862,275),(858,330),(846,385),(835,410)],46)|line([(752,12),(800,22),(838,40),(826,85),(790,150),(760,220),(720,300),(680,380),(630,470),(585,545)],62)|line([(745,520),(800,470),(838,400)],24)|line([(700,30),(760,40),(815,60)],50)|line([(735,215),(775,255)],40)
cl=cv2.inpaint(pl.astype(np.uint8),(cord>0).astype(np.uint8),7,cv2.INPAINT_NS).astype(np.float32)
m=cv2.GaussianBlur((cord>0).astype(np.float32),(0,0),2)[...,None]
# bring back the fine hair texture where the cord was: take it from the bare chest beside it
lo=cv2.GaussianBlur(pl,(0,0),6); hi=pl-lo; sh=np.roll(hi,(6,-70),(0,1)); sm=cv2.GaussianBlur(cl,(0,0),9); bad=np.roll((cord>0),(6,-70),(0,1)); bad|=np.abs(sh).max(2)>45
cv2.circle(q0:=bad.astype(np.uint8),(120,1380+474),46,1,-1); cv2.circle(q0,(680,1380+500),46,1,-1); bad=q0>0; sh[bad]=0; new=sm+sh*.9; pl=pl*(1-m)+new*m
# the top of his left shoulder, rebuilt: tent behind, dark skin in front, hair tips over it
org=im.copy(); tx=np.arange(690,900); col=cv2.GaussianBlur(org,(0,0),3)[:, 905:935].mean(1)
bgm=poly(cc([(764,2),(770,-40),(900,-40),(905,80),(868,72),(820,56),(790,30)]),blur=2.0)[...,None]
bgc=np.repeat(col[:,None],W,1); wx=np.clip((xx-770)/60,0,1)[...,None]; bgc=bgc*(.80+.20*wx); pl=pl*(1-bgm)+bgc*bgm
edge=[(694,0),(704,3),(748,14),(790,33),(830,52),(880,68)]
shm=poly(cc(edge+[(880,110),(820,150),(760,140),(715,110),(694,80)]),blur=2.5); dk=np.array([20,22,30],np.float32); lt=np.array([48,66,96],np.float32); u=np.clip((yy-1380-20)/150+(xx-700)/420,0,1)[...,None]; rgt=np.clip((xx-800)/80,0,1)[...,None]; shc=(dk*(1-u)+lt*u)*(1-rgt)+np.array([88,86,92],np.float32)*rgt
fall=np.clip(1-((yy-1380)-95)/50,0,1)*np.clip((895-xx)/40,0,1); shm=(shm*fall)[...,None]; pl=pl*(1-shm)+shc*shm
np.save('p2.npy',pl)
# --- fur on the face
def strands(L,mask,flow,length,width,num,var,seed,lift=0):
    r=np.random.default_rng(seed); S=2; big=cv2.resize(L,(W*S,H*S),interpolation=cv2.INTER_CUBIC); low=cv2.GaussianBlur(L,(0,0),5)
    ys,xs=np.where(r.random((H,W))<mask*num); o=r.permutation(len(xs)); o=o[np.argsort(ys[o]+r.normal(size=len(o))*14)]
    layer=big.copy()
    for i in o:
        x,y=float(xs[i]),float(ys[i]); q=mask[ys[i],xs[i]]; th=flow(x,y)+r.normal()*.22; ln=length*(.55+.6*r.random())*(.45+.55*q); cu=r.normal()*.25
        col=low[ys[i],xs[i]]*np.array([.80,.93,1.0])*(.96+var*max(r.normal(),-.9)+lift*(r.random()<.3)); p=[]
        for k in range(6): p.append((x,y)); x+=np.cos(th)*ln/5; y+=np.sin(th)*ln/5; th+=cu/5
        p=np.round(np.array(p)*S*8).astype(np.int32)
        for k in range(5): cv2.line(layer,tuple(p[k].tolist()),tuple(p[k+1].tolist()),np.clip(col,0,255).tolist(),max(1,int(round(width*S*(1-k/6)))),cv2.LINE_AA,3)
    return cv2.resize(layer,(W,H),interpolation=cv2.INTER_AREA)
face=poly(fc([(345,330),(370,250),(430,190),(560,120),(690,95),(760,80),(900,90),(1040,110),(1120,190),(1180,290),(1210,420),(1210,600),(1190,740),(1120,890),(1010,1010),(880,1080),(740,1070),(620,1000),(500,930),(410,800),(350,640),(335,480)]),blur=5)
ex=np.zeros((H,W),np.float32)
for p,gw,b in(([(430,470),(460,370),(560,330),(660,370),(690,460),(620,530),(520,540)],9,9),([(835,440),(860,330),(950,285),(1050,310),(1080,390),(1010,480),(880,490)],9,9),([(380,380),(400,280),(470,205),(620,220),(700,260),(690,310),(520,290)],3,4),([(795,240),(830,180),(930,125),(1040,140),(1100,240),(1040,215),(930,205),(820,275)],3,4),([(660,80),(760,80),(785,315),(700,315)],3,3),([(640,590),(700,520),(780,480),(870,500),(930,560),(1080,640),(1060,760),(960,860),(860,905),(720,900),(610,850),(500,770),(560,680)],5,16)): ex=np.maximum(ex,poly(fc(p),blur=b,grow=gw))
fm=np.clip(face*(1-ex),0,1)
cx,cy=fc([(790,560)])[0]
def flow(x,y):
    u,v=x-cx,y-cy; th=np.arctan2(v,u)
    if v<-40: return np.arctan2(-abs(u)*.15-70,u*1.0)                         # forehead: up and out
    return np.arctan2(v*.8+75,u*.9)                                           # cheeks: out and down
f=strands(pl,fm,flow,17,1.0,.085,.09,1,.10); f=strands(f,fm*np.clip((np.hypot((xx-cx)/1.0,(yy-cy)/1.15)-110)/90,0,1),flow,25,1.1,.05,.11,2,.16)
# short beard edge that breaks the outline of cheeks and jaw
rim=np.clip(cv2.GaussianBlur(face,(0,0),7)-poly(fc([(400,480),(420,650),(480,800),(580,900),(700,980),(860,1000),(980,930),(1080,820),(1130,650),(1130,450)]),blur=14),0,1)*(yy>fc([(0,520)])[0][1]); f=strands(f,rim,flow,34,1.15,.05,.10,3,.14)
f=f*.45+cv2.GaussianBlur(f,(0,0),.8)*.55
np.save('p3.npy',f)
sm2=poly(cc(edge+[(900,130),(820,170),(750,160),(690,130),(690,80)]),blur=6); f=strands(f,sm2,lambda x,y:np.arctan2(.45,.95) if x>720 else np.arctan2(1,.6),20,1.0,.05,.12,7,.25)
em=poly(cc([(a,b-3) for a,b in edge]+[(a,b+5) for a,b in edge[::-1]]),blur=1.5); f=strands(f,em,lambda x,y:np.arctan2(-.55,1.),13,.9,.14,.12,8,.5)
tl=np.zeros((H,W),np.uint8); cv2.rectangle(tl,(930,0),(985,48),1,-1); f=np.where(tl[...,None]>0,cv2.inpaint(np.clip(f,0,255).astype(np.uint8),tl,5,cv2.INPAINT_TELEA).astype(np.float32),f)
# --- his sacred thread: three thin cotton strands over his left shoulder, under the beads
import scipy.interpolate as si
def spline(p,k=400): p=cc(p); s=np.linspace(0,1,len(p)); return np.stack([si.PchipInterpolator(s,p[:,i])(np.linspace(0,1,k)) for i in(0,1)],1)
core=spline([(812,44),(797,58),(766,122),(700,215),(600,320),(480,420),(350,505),(250,560)],600); S=3; lay=np.zeros((H*S,W*S,4),np.float32); t=np.linspace(0,1,600); tan=np.gradient(core,axis=0); tan/=np.linalg.norm(tan,axis=1,keepdims=True); nr=np.stack([-tan[:,1],tan[:,0]],1)
light=cv2.GaussianBlur(f,(0,0),12); shadow=np.zeros((H*S,W*S),np.float32)
for j in range(3):
    off=(j-1)*4.2+1.3*np.sin(t*np.pi*2*(1.4+.35*j)+j*2.1); q=core+nr*off[:,None]
    pts=np.round((q+[2.5,5])*S).astype(np.int32); cv2.polylines(shadow,[pts],False,1.,9,cv2.LINE_AA)
    for i in range(599):
        c=light[int(np.clip(q[i,1],0,H-1)),int(np.clip(q[i,0],0,W-1))]; lum=c.mean(); tint=c/ max(c.max(),1); col=np.clip((np.array([205,222,236])*.62+np.array([205,222,236])*tint*.38)*(.52+.62*np.clip(lum/150,0,1.0)),0,250)*(1+.10*np.sin(i*1.05+j))
        cv2.line(lay,tuple(np.round(q[i]*S).astype(int).tolist()),tuple(np.round(q[i+1]*S).astype(int).tolist()),(*np.clip(col,0,255).tolist(),255),int(2.3*S),cv2.LINE_AA)
lay=cv2.resize(lay,(W,H),interpolation=cv2.INTER_AREA); shadow=cv2.GaussianBlur(cv2.resize(shadow,(W,H),interpolation=cv2.INTER_AREA),(0,0),3)
hs=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV); 
beads=np.zeros((H,W),np.uint8)
for x,y,rr in((690,18,24),(676,38,22),(673,68,22),(669,97,23),(666,128,24),(664,160,24),(661,196,25),(645,231,25),(621,256,24),(587,275,25),(550,289,24),(514,294,23),(483,298,20),(453,300,26)): cv2.circle(beads,(x,y+1380),rr-2,255,-1)
cv2.rectangle(beads,(420,1380+320),(486,1380+384),255,-1)
bb=cv2.GaussianBlur(beads.astype(np.float32)/255,(0,0),1.5)[...,None]; f=f*(1-bb)+im*bb
bm=1-cv2.GaussianBlur(beads.astype(np.float32)/255,(0,0),1.2)
al=(lay[...,3]/255*bm)[...,None]; g2=f*(1-.55*(shadow*bm)[...,None]); 
rgb=lay[...,:3]/np.maximum(lay[...,3:4]/255,1e-3); out=g2*(1-al)+rgb*al
np.save('plate.npy',np.clip(out,0,255).astype(np.float32)); cv2.imwrite('plate.png',np.clip(out,0,255).astype(np.uint8))
cv2.imwrite('pf.png',cv2.resize(np.clip(out,0,255).astype(np.uint8)[920:1500,60:780],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)); cv2.imwrite('pc.png',np.clip(out,0,255).astype(np.uint8)[1380:])
