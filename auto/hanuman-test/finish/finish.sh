#!/bin/bash
# finish.sh PNG_DIR START OUT.mp4 : enlarge, smooth to 32 a second, add a short hold
set -e; D=$1; O=$3; T=${4:-$(mktemp -d)}; if [ ! -d $T/up ]; then mkdir -p $T/in; n=1; for f in $(ls $D/*.png); do ln -s $f $T/in/$(printf %04d $n).png; n=$((n+1)); done
export MIX=.6; for k in 0 1; do /home/user/t/bin/python -I /home/user/sr/sr.py $T/in $T/up $k/2 & done; wait; fi
ffmpeg -v error -y -framerate 16 -i $T/up/%04d.png -vf "minterpolate=fps=32:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop_duration=0.7,scale=1098:1920:flags=lanczos,crop=1080:1920,format=yuv420p" -c:v libx264 -crf 15 -preset slow -movflags +faststart "$O"
