#!/bin/bash
# final1.sh K N : draws every frame f with f%N==K, skipping finished ones; safe to start again
cd /home/user/run1; MB=4 DB=2 nice -n 5 python3 scene1.py 720 8 /home/user/film $(seq $((1+$1)) $2 1563) >> /home/user/out/film$1.log 2>&1
