#!/bin/bash
# hd.sh K : full HD drawing of every second frame; skips finished ones, starts again by itself
cd /home/user/run1
for i in $(seq 1 30); do MB=4 DB=2 nice -n 5 python3 scene1.py 1080 8 /home/user/filmhd $(seq $((1+$1)) 2 1563) >> /home/user/out/hd$1.log 2>&1; m=0; for f in $(seq $((1+$1)) 2 1563); do [ -f /home/user/filmhd/$(printf %04d $f).png ] || m=1; done; [ $m = 0 ] && break; sleep 3; done
