"""Our own saree prints: marigold silk with small gold lotus buds, a maroon and gold woven border, a rich pallu end; teal blouse print. (colour + zari mask)"""
from PIL import Image, ImageDraw, ImageFilter; import numpy as np, math
SS=2
def canvas(w,h,c): return Image.new('RGB',(w*SS,h*SS),c),Image.new('L',(w*SS,h*SS),0)
def petal(d,m,x,y,a,l,w,c,z):
    pts=[]; 
    for t in np.linspace(0,1,14): pts.append((l*t,w*math.sin(math.pi*t**.8)))
    for t in np.linspace(1,0,14): pts.append((l*t,-w*math.sin(math.pi*t**.8)))
    ca,sa=math.cos(a),math.sin(a); q=[((x+px*ca-py*sa)*SS,(y+px*sa+py*ca)*SS) for px,py in pts]; d.polygon(q,fill=c); m.polygon(q,fill=z)
def dot(d,m,x,y,r,c,z): b=[(x-r)*SS,(y-r)*SS,(x+r)*SS,(y+r)*SS]; d.ellipse(b,fill=c); m.ellipse(b,fill=z)
def save(n,I,M,w,h):
    I=I.resize((w,h),Image.LANCZOS); M=M.resize((w,h),Image.LANCZOS); a=np.asarray(I).astype(float); rng=np.random.default_rng(1); y,x=np.mgrid[:h,:w]; a*=(1+.035*np.sin(x*math.pi)*np.sin(y*math.pi))[...,None]; a*=(1+.03*rng.normal(size=(h,1,1))+.02*rng.normal(size=(1,w,1))); Image.fromarray(np.clip(a,0,255).astype('uint8')).save(f'tex/{n}.png'); M.save(f'tex/{n}_m.png')
G=(214,160,62); MAR=(108,10,30); YEL=(233,142,16); TEAL=(6,72,82)
def wrap(f,w,h):
    for dx in(-w,0,w):
        for dy in(-h,0,h): f(dx,dy)
# body: half-drop lotus buds
w=h=512; I,M=canvas(w,h,YEL); d,m=ImageDraw.Draw(I),ImageDraw.Draw(M)
def bud(x,y,s=1.):
    for a,l,ww in((-90,46,9),(-122,38,8),(-58,38,8),(-150,28,6),(-30,28,6)): petal(d,m,x,y,math.radians(a),l*s,ww*s,G,235)
    petal(d,m,x,y+3*s,math.radians(90),26*s,3*s,G,200); petal(d,m,x,y+14*s,math.radians(35),20*s,4*s,(150,40,30),0); petal(d,m,x,y+14*s,math.radians(145),20*s,4*s,(150,40,30),0); dot(d,m,x,y-54*s,3.2*s,(150,20,34),0)
wrap(lambda a,b:(bud(128+a,150+b),bud(384+a,406+b)),w,h)
for i in range(4):
    for j in range(4):
        if (i+j)%2==0: continue
        x,y=i*128+0,j*128+22; wrap(lambda a,b:dot(d,m,x+a,y+b,3,G,200),w,h)
save('body',I,M,w,h)
# border: x across (edge at 0), y along; repeat 512
w,h=256,512; I,M=canvas(w,h,MAR); d,m=ImageDraw.Draw(I),ImageDraw.Draw(M)
def bar(x0,x1,c,z): d.rectangle([x0*SS,0,x1*SS,h*SS],fill=c); m.rectangle([x0*SS,0,x1*SS,h*SS],fill=z)
bar(0,20,G,240); bar(26,31,G,220); bar(120,125,G,220); bar(131,150,(7,70,78),0); bar(155,161,G,230)
for k in range(8):
    y=k*64+32; dot(d,m,140,y,5.5,G,240)
    q=[(162*SS,(y-32)*SS),(162*SS,(y+32)*SS),(238*SS,y*SS)]; d.polygon(q,fill=MAR); m.polygon(q,fill=0); q=[(162*SS,(y-20)*SS),(162*SS,(y+20)*SS),(212*SS,y*SS)]; d.polygon(q,fill=G); m.polygon(q,fill=235); dot(d,m,246,y,4,G,220)
for k in range(4):
    y=k*128+64
    for a in range(0,360,45): petal(d,m,75,y,math.radians(a),34,7,G,235)
    dot(d,m,75,y,7,(160,26,44),0); dot(d,m,75,y,3,G,240)
    for s in(-1,1): petal(d,m,75+s*4,y+64,math.radians(90-90*s),26,5,G,220); 
    dot(d,m,75,y+64 if y+64<h else y+64-h,5,G,230)
# outside the temple points the border is the body yellow
a=np.asarray(I).copy(); mm=np.asarray(M).copy(); yy,xx=np.mgrid[:h*SS,:w*SS]/SS; t=np.abs(((yy)%64)-32); out=(xx>162)&((xx-162)/76>1-t/32); a=a; 
bud_=out&(mm<10); a[bud_]=YEL; I=Image.fromarray(a); save('border',I,Image.fromarray(mm),w,h)
# pallu end: bands of lotus and lines
w,h=512,512; I,M=canvas(w,h,MAR); d,m=ImageDraw.Draw(I),ImageDraw.Draw(M)
for y0,y1,c,z in((0,14,G,240),(20,26,G,220),(150,156,G,230),(160,196,(7,70,78),0),(200,206,G,230),(330,336,G,230),(340,350,G,235),(470,476,G,230),(486,512,G,240)): d.rectangle([0,y0*SS,w*SS,y1*SS],fill=c); m.rectangle([0,y0*SS,w*SS,y1*SS],fill=z)
for k in range(4):
    x=k*128+64
    for a in range(0,360,30): petal(d,m,x,88,math.radians(a),48,8,G,235)
    dot(d,m,x,88,9,(170,30,46),0)
    for a in(-90,-120,-60,-150,-30): petal(d,m,x,310,math.radians(a),84 if a==-90 else 66,12,G,235)
    dot(d,m,x-64,270,7,G,230)
    for a in range(0,360,60): petal(d,m,x-64,410,math.radians(a+30),42,9,G,235)
    dot(d,m,x,410,10,G,235)
for k in range(16): dot(d,m,k*32+16,178,6,G,240)
save('pallu',I,M,w,h)
# blouse: teal with tiny gold dots
w=h=256; I,M=canvas(w,h,TEAL); d,m=ImageDraw.Draw(I),ImageDraw.Draw(M)
def fl(x,y):
    for a in range(0,360,72): petal(d,m,x,y,math.radians(a),15,4,G,235)
wrap(lambda a,b:(fl(64+a,64+b),fl(192+a,192+b),dot(d,m,192+a,64+b,4,G,230),dot(d,m,64+a,192+b,4,G,230)),w,h)
save('blouse',I,M,w,h)
