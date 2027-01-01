# a clearer hand-drawn N on the hidden side of the tag (the font's N looks like a U in the mirror)
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
def front(path):
    I=Image.open(path).convert('RGB'); W,H=I.size; a=np.asarray(I).copy(); src=a[330:530,0:187][::-1]; a[140:340,0:187]=src[:200]; a[140:232,180:204]=a[40:132,180:204]; I=Image.fromarray(a); K=4; m=Image.new('L',(W*K,H*K),0); d=ImageDraw.Draw(m); rng=np.random.default_rng(4)
    def st(p,q,w0,w1):
        for u in np.linspace(0,1,160): w=(w0+(w1-w0)*u)*(1+.05*np.sin(u*23)+.03*rng.normal())/2; x=p[0]+(q[0]-p[0])*u; y=p[1]+(q[1]-p[1])*u; d.ellipse([(x-w)*K,(y-w*1.05)*K,(x+w)*K,(y+w*1.05)*K],fill=255)
    st((66,166),(42,312),31,33); st((64,166),(146,312),33,30); st((165,162),(146,313),30,32)
    m=m.resize((W,H),Image.LANCZOS); I.paste((28,22,24),(0,0),m); I.save(path)
