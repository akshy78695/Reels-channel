#!/bin/bash
# cmp.sh kind width samples : three looks side by side -> out/cmp.png and face crop z.png
cd /home/user/hl; for k in ${LOOKS:-1 2 3}; do LOOK=$k Q=${Q:-.3} ENV=${ENV:-0} ./run.sh still.py $1 $2 $3 /home/user/out/s$k.png 2>&1 | grep -iE "error|line |no target" & done; wait
../v/bin/python -c "
from PIL import Image
I=[Image.open(f'/home/user/out/s{k}.png').convert('RGB') for k in (1,2,3)]; w,h=I[0].size; s=Image.new('RGB',(w*3,h)); [s.paste(q,(w*i,0)) for i,q in enumerate(I)]; s.save('/home/user/out/cmp.png')
f=w/480; t=Image.new('RGB',(1950,650)); [t.paste(q.crop((int(140*f),int(195*f),int(360*f),int(415*f))).resize((650,650),3),(650*i,0)) for i,q in enumerate(I)]; t.save('/home/user/out/z.png')"
