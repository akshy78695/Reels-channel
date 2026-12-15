"""Mark a built reel as approved and pick its posting time. Run by Claude only after the user says yes.

usage:
  python approve.py <id>                      approve; Instagram + YouTube at the reel's slot
  python approve.py <id> --at "2026-12-16 16:00"   approve for that time (India time)
  python approve.py <id> --no-instagram       approve for YouTube only
  python approve.py <id> --youtube-by-hand    the user uploads this one to YouTube themselves
  python approve.py <id> --youtube-id VIDEO   record the YouTube video id once it is up
  python approve.py <id> --cancel             take the approval back (before it posts)

Prints the chosen time in India time and in UTC. At that time the posting workflow (every 20 minutes)
posts to Instagram with the official API and adds the reel to auto/youtube-feed.xml, which the user's
own Zapier Zap uploads to YouTube as public within about 15 minutes.
"""
import datetime as dt, json, os, sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'config.json')))
TZ = ZoneInfo(CFG['timezone'])


def load(rid):
    p = os.path.join(ROOT, 'reels', rid, 'status.json')
    if not os.path.exists(p):
        raise SystemExit(f'{rid} has no status.json yet (not built)')
    return p, json.load(open(p))


def taken_times():
    out = set()
    for rid in os.listdir(os.path.join(ROOT, 'reels')):
        p = os.path.join(ROOT, 'reels', rid, 'status.json')
        if os.path.exists(p):
            st = json.load(open(p))
            if st.get('approved') and st.get('post_at'):
                out.add(st['post_at'])
    return out


def pick_slot(rid):
    now = dt.datetime.now(TZ) + dt.timedelta(minutes=20)
    try:
        day = dt.date.fromisoformat(rid[:10])
    except ValueError:
        day = now.date()
    want = 'abcdefgh'.index(rid[-1]) if rid[-1] in 'abcdefgh' else 0
    taken = taken_times()
    cands = []
    for dd in range(0, 4):
        d = max(day, now.date()) + dt.timedelta(days=dd)
        for i, s in enumerate(CFG['slots']):
            h, m = map(int, s.split(':'))
            t = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=TZ)
            cands.append((dd, 0 if i == want else 1, i, t))
    for _, _, _, t in sorted(cands):
        iso = t.astimezone(dt.timezone.utc).isoformat(timespec='seconds')
        if t > now and iso not in taken:
            return t
    raise SystemExit('no free slot found')


def main():
    rid = sys.argv[1]; args = sys.argv[2:]
    p, st = load(rid)
    if '--cancel' in args:
        if st.get('instagram', {}).get('media_id'):
            raise SystemExit('already on Instagram; delete it there instead')
        if st.get('youtube', {}).get('fed_at'):
            print('note: already handed to YouTube; delete the video in YouTube Studio if it went up')
        st['approved'] = False; st.pop('post_at', None); st.setdefault('instagram', {}).pop('post_at', None)
        st.setdefault('youtube', {}).pop('publish_at', None)
        json.dump(st, open(p, 'w'), indent=1); print('approval cancelled for', rid); return
    if '--youtube-id' in args:
        st.setdefault('youtube', {})['video_id'] = args[args.index('--youtube-id') + 1]
        json.dump(st, open(p, 'w'), indent=1); print('recorded YouTube id for', rid); return
    if st.get('fake_voice'):
        raise SystemExit(f'{rid} was built with a stand-in voice; rebuild it with the real voice first')
    if '--at' in args:
        t = dt.datetime.fromisoformat(args[args.index('--at') + 1]).replace(tzinfo=TZ)
    else:
        t = pick_slot(rid)
    utc = t.astimezone(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
    st['approved'] = True
    st['approved_at'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    st['post_at'] = t.astimezone(dt.timezone.utc).isoformat(timespec='seconds')
    ig = st.setdefault('instagram', {})
    if '--no-instagram' in args:
        ig['skip'] = True; ig.pop('post_at', None)
    else:
        ig.pop('skip', None); ig['post_at'] = utc
    yt = st.setdefault('youtube', {})
    yt['publish_at'] = utc; yt.pop('fed_at', None)
    if '--youtube-by-hand' in args:          # the user uploads this one in the YouTube app
        yt['skip'] = True
    else:
        yt.pop('skip', None)
    json.dump(st, open(p, 'w'), indent=1)
    print(f'{rid} approved for {t:%a %d %b %H:%M} India time ({utc})')


if __name__ == '__main__':
    main()
