#!/bin/bash
# draws every frame; safe to start again, it skips finished ones
cd /home/user/lk; for s in ${1:-A B C}; do ../v/bin/python scene.py $s 720 24 /home/user/final >> ../out/final.log 2>&1; done
