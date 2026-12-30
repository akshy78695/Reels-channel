#!/bin/bash
# all three faces side by side
cd /home/user/hl; for k in 1 2 3; do LOOK=$k FURN=${F:-30000} ./run.sh t_face.py f1 f2 & done; wait
../v/bin/python -c "
from PIL import Image
I=[Image.open(f'/home/user/out/face{k}.png') for k in (1,2,3)]; s=Image.new('RGB',(1040*3,600)); [s.paste(q,(1040*i,0)) for i,q in enumerate(I)]; s.resize((2080,400)).save('/home/user/out/faces.png')"
