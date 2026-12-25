"""Splits the frames into jobs. usage: plan.py <target frames per job> [shots,comma] -> JSON matrix for the workflow."""
import json, os, sys
T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timing.json'))); k = int(sys.argv[1]); only = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else list(T)
J = []
for s in only:
    n = T[s]; c = max(1, round(n / k))
    for i in range(c): J.append({'shot': s, 'frames': f'{i + 1}-{n}/{c}', 'part': i})
print(json.dumps(J))
