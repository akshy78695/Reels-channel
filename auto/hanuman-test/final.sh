#!/bin/bash
# draws every frame; safe to start again, it skips finished ones
cd /home/user/hn; for s in ${1:-A B}; do /home/user/v/bin/python scene.py $s 720 18 /home/user/final2 >> /home/user/out/final2.log 2>&1; done
