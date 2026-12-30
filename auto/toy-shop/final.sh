#!/bin/bash
# draws every frame; safe to start again, it skips finished ones. usage: final.sh FIRST LAST
cd /home/user/ts; MB=4 DB=2 python3 scene.py 720 12 /home/user/final $(seq $1 $2) >> /home/user/out/final.log 2>&1
