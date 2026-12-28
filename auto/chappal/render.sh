#!/bin/bash
# Renders every shot on this machine, one after another: ./render.sh OUTDIR ; safe to start again, finished frames are skipped
cd "$(dirname "$0")"; O=${1:-/home/user/fr}; PY=${PY:-/home/user/v/bin/python}; mkdir -p $O/plate
for s in ${SHOTS:-a1 a3 a4 a5 a7 a9 a11 a13 a19}; do f=$($PY -c "import shots;d=sorted(set(shots.drawn('$s')));print(d[0] if '$s'!='a4' else ','.join(map(str,[d[0],d[-2],d[-1]])))"); PLATE=1 FR=$f W=720 SAMPLES=40 $PY shots.py $s 0 0 1 $O/plate 2>&1 | grep ^FRAME; done
for s in ${SHOTS:-a18 a16 a17 a14 a8 a2 a20 a1 a3 a4 a5 a6 a7 a9 a10 a11 a12 a13 a15 a19}; do W=720 SAMPLES=${SAMPLES:-16} $PY shots.py $s 0 0 1 $O 2>&1 | grep -E "^FRAME|Error"; done
echo ALLDONE
