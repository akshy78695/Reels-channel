"""Enlarges pictures 4x with Real-ESRGAN general x4v3 (BSD-3), then brings them to 1080 wide. usage: sr.py IN OUT [part/of]"""
import torch,sys,os,glob,numpy as np,torch.nn as nn,torch.nn.functional as F
from PIL import Image
class N(nn.Module):
    def __init__(s,f=64,c=32):
        super().__init__(); b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(c): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        b+=[nn.Conv2d(f,48,3,1,1)]; s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(4)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+F.interpolate(x,scale_factor=4,mode='nearest')
n=N(); n.load_state_dict(torch.load('/home/user/sr/g.pth',weights_only=True,map_location='cpu')['params']); n.eval(); I,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); a,b=[int(v) for v in (sys.argv[3] if len(sys.argv)>3 else '0/1').split('/')]; torch.set_num_threads(max(1,4//b)); mix=float(os.environ.get('MIX','.75'))
for p in sorted(glob.glob(I+'/*.png'))[a::b]:
    im=Image.open(p).convert('RGB'); x=torch.from_numpy(np.array(im)).permute(2,0,1)[None].float()/255
    with torch.inference_mode(): y=n(x).clamp(0,1)
    y=Image.fromarray((y[0].permute(1,2,0).numpy()*255).round().astype('uint8')).resize((1080,1080*im.height//im.width),Image.LANCZOS); z=im.resize(y.size,Image.LANCZOS); Image.blend(z,y,mix).save(O+'/'+os.path.basename(p))
