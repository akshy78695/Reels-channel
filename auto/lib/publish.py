"""Last build step: put finished reels on the media branch and record them in status.json.

usage: python publish.py <outs_dir> <media_dir>

outs_dir/<id>/ holds reel.mp4, cover.jpg, vo_raw.wav, voice_hash.txt, timing.json, source_hash.txt.
The media branch keeps only the last few days of reels (config keep_media_days), plus any reel that is
approved but not yet on Instagram or handed to YouTube, so the repository stays small. It is served by GitHub Pages
(real video links for previews and for Instagram) and by raw.githubusercontent.com.
"""
import datetime as dt, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, 'config.json')))


def duration(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                       capture_output=True, text=True)
    return round(float(r.stdout.strip() or 0), 2)


def status_of(rid):
    p = os.path.join(ROOT, 'reels', rid, 'status.json')
    return json.load(open(p)) if os.path.exists(p) else {}


def main():
    outs, media = sys.argv[1], sys.argv[2]
    os.makedirs(media, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc)
    built = []
    for rid in sorted(os.listdir(outs)):
        src = os.path.join(outs, rid)
        if not os.path.isfile(os.path.join(src, 'reel.mp4')):
            continue
        dst = os.path.join(media, rid)
        shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
        for f in ('reel.mp4', 'cover.jpg', 'vo_raw.wav', 'voice_hash.txt', 'timing.json'):
            if os.path.exists(os.path.join(src, f)):
                shutil.copy(os.path.join(src, f), dst)
        st = status_of(rid)
        sh = open(os.path.join(src, 'source_hash.txt')).read().strip() if os.path.exists(os.path.join(src, 'source_hash.txt')) else ''
        st.update({
            'source_hash': sh,
            'built_at': now.isoformat(timespec='seconds'),
            'video_url': f"{CFG['pages_base']}/{rid}/reel.mp4",
            'cover_url': f"{CFG['pages_base']}/{rid}/cover.jpg",
            'raw_video_url': f"{CFG['raw_base']}/{rid}/reel.mp4",
            'raw_cover_url': f"{CFG['raw_base']}/{rid}/cover.jpg",
            'seconds': duration(os.path.join(dst, 'reel.mp4')),
            'mb': round(os.path.getsize(os.path.join(dst, 'reel.mp4')) / 1e6, 1),
            'fake_voice': open(os.path.join(src, 'voice_hash.txt')).read().strip().endswith('-fake')
            if os.path.exists(os.path.join(src, 'voice_hash.txt')) else False,
        })
        st.setdefault('approved', False)
        sp = os.path.join(ROOT, 'reels', rid, 'status.json')
        if os.path.isdir(os.path.dirname(sp)):
            json.dump(st, open(sp, 'w'), indent=1)
        built.append(rid)
        print('published', rid, st['seconds'], 's', st['mb'], 'MB')

    # drop old reels from the media branch (they stay in git history only until the next force-push)
    keep = dt.date.today() - dt.timedelta(days=CFG['keep_media_days'])
    for rid in sorted(os.listdir(media)):
        p = os.path.join(media, rid)
        if not os.path.isdir(p) or rid.startswith('.'):
            continue
        try:
            day = dt.date.fromisoformat(rid[:10])
        except ValueError:
            day = None
        st = status_of(rid)
        ig, yt = st.get('instagram', {}), st.get('youtube', {})
        ig_wait = ig.get('post_at') and not ig.get('media_id') and not ig.get('skip')
        # YouTube gets the file through the feed; keep it 2 days after it was handed over
        yt_wait = (yt.get('publish_at') and not yt.get('video_id') and not yt.get('skip')
                   and (not yt.get('fed_at') or dt.datetime.fromisoformat(yt['fed_at'].replace('Z', '+00:00'))
                        > dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=2)))
        waiting = st.get('approved') and (ig_wait or yt_wait)
        if (day is None and rid.startswith('_') and rid not in built) or (day and day < keep and not waiting):
            shutil.rmtree(p); print('removed old', rid)

    index = []
    for rid in sorted(os.listdir(media)):
        if os.path.isfile(os.path.join(media, rid, 'reel.mp4')):
            st = status_of(rid)
            index.append({'id': rid, 'video_url': f"{CFG['pages_base']}/{rid}/reel.mp4",
                          'cover_url': f"{CFG['pages_base']}/{rid}/cover.jpg", 'built_at': st.get('built_at')})
    json.dump({'updated': now.isoformat(timespec='seconds'), 'reels': index}, open(os.path.join(media, 'index.json'), 'w'), indent=1)
    open(os.path.join(media, '.nojekyll'), 'w').close()
    open(os.path.join(media, 'index.html'), 'w').write(
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        '<title>Ek Tha Kissa previews</title><body style="background:#111;color:#eee;font-family:sans-serif">'
        + ''.join(f'<h3>{r["id"]}</h3><video src="{r["id"]}/reel.mp4" poster="{r["id"]}/cover.jpg" controls '
                  'playsinline style="width:100%;max-width:420px"></video>' for r in index[::-1]) + '</body>')


if __name__ == '__main__':
    main()
