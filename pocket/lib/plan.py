"""Pick tonight's Pocket Tales reels from the queue and split their pictures into parallel jobs.
usage: python plan.py "REELS" COUNT >> $GITHUB_OUTPUT
REELS: comma list of queue folders, or empty for the next COUNT unmade reels, one per series in schedule order.
Writes: reels=[...]  groups=[{"reel":..,"ids":"s01,s02"},...]"""
import json, os, sys, datetime
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'queue')
want = [x.strip() for x in sys.argv[1].split(',') if x.strip()]
count = int(sys.argv[2] or 1)
made = set(os.environ.get('MADE', '').split())     # reels already on branch pocket-media
if os.path.exists(os.path.join(Q, '..', 'made.json')): made |= set(json.load(open(os.path.join(Q, '..', 'made.json'))))
if not want:
    sched = json.load(open(os.path.join(Q, '..', 'schedule.json')))
    day = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
    order = sched['days'][day.strftime('%a')]          # series for tonight, most wanted first
    todo = sorted(d for d in os.listdir(Q) if os.path.exists(os.path.join(Q, d, 'reel.json')) and d not in made)
    by = {}
    for d in todo: by.setdefault(json.load(open(os.path.join(Q, d, 'reel.json')))['series'], []).append(d)
    for s in order + [s for s in by if s not in order]:
        if len(want) < count and by.get(s): want.append(by[s].pop(0))
groups = []
for r in want:
    ids = [s['id'] for s in json.load(open(os.path.join(Q, r, 'reel.json')))['shots']]
    n = min(4, len(ids))
    groups += [{'reel': r, 'ids': ','.join(ids[i::n])} for i in range(n)]
print('reels=' + json.dumps(want)); print('groups=' + json.dumps(groups))
