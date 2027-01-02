#!/bin/bash
# Renders on this machine: ./render.sh plates|frames OUTDIR shots...   safe to start again, finished frames are skipped
cd "$(dirname "$0")"; K=$1; O=$2; shift 2; PY=/home/user/v/bin/python; export W=1080 NOISE=.05; mkdir -p $O/plate
for s in "$@"; do if [ $K = plates ]; then PLATE=1 FR=0 SAMPLES=24 NOISE=.02 $PY shots.py $s 0 0 1 $O/plate; else SAMPLES=6 $PY shots.py $s 0 0 1 $O; fi 2>&1 | grep --line-buffered "^FRAME\|Error"; done; echo ALLDONE
