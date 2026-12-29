#!/bin/bash
# after the plait fix: redraw round the plait in A and B, draw C whole
cd /home/user/lk; export CACHE=/home/user/cache2
for s in A B; do ../v/bin/python patch.py $s >> ../out/final2.log 2>&1; done
../v/bin/python scene.py C 720 24 /home/user/final2 >> ../out/final2.log 2>&1
