"""Render one part (every 16th frame) of a proof scene's shots as stills; used by render-proof.yml.
usage: python render_part.py <proof_dir> <shots e.g. 1:8,2:6,3:6> <part 0..15> <parts>"""
import json, os, subprocess, sys
d, spec, part, parts = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
shots = [(s.split(':')[0], float(s.split(':')[1])) for s in spec.split(',')]
os.makedirs(os.path.join(d, 'build'), exist_ok=True)
t = 0.0; timing = {}
for s, sec in shots:
    timing[s] = [t, t + sec]; t += sec
json.dump({'shots': timing}, open(os.path.join(d, 'build', 'timing.json'), 'w'))
lib = os.path.join(os.path.dirname(__file__), '..', 'lib', 'shotrun.py')
for s, sec in shots:
    n = round(sec * 30)
    fs = range(1 + part, n + 1, parts)
    us = [f'{(f - 1) / (n - 1):.6f}' for f in fs]
    if us:
        subprocess.run([sys.executable, lib, d, 'still', s] + us, check=True)
