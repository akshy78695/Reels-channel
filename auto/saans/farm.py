"""Renders this machine's share: every n-th frame of each shot in render.json, one shot after another."""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); part, n = int(sys.argv[1]), int(sys.argv[2]); J = json.load(open(os.path.join(here, 'render.json'))); sys.path.insert(0, here)
import re
TL = eval(re.search(r'TL = (\[.*\])', open(os.path.join(here, 'shots.py')).read()).group(1)); LEN = {k: round(b * 24) - round(a * 24) for k, a, b in TL}
al = [(s, f) for s in J['shots'] for f in range(*J.get('frames', {}).get(s, [0, LEN[s]]))]
mine = {}
for i, (s, f) in enumerate(al):
    if i % n == part: mine.setdefault(s, []).append(f)
bad = 0
for s, fr in mine.items():
    e = dict(os.environ, FR=','.join(map(str, fr)), W=str(J['w']), SAMPLES=str(J['samples'])); bad += subprocess.run([sys.executable, os.path.join(here, 'shots.py'), s, '0', '0', '1', 'out'], env=e).returncode != 0
sys.exit(bad)
