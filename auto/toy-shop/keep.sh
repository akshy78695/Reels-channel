#!/bin/bash
# keep.sh K : draws half of the frames, starts again by itself if it stops early
for i in $(seq 1 12); do bash /home/user/run1/final1.sh $1 2; m=0; for f in $(seq $((1+$1)) 2 1563); do [ -f /home/user/film/$(printf %04d $f).png ] || m=1; done; [ $m = 0 ] && break; sleep 3; done
