"""First build step: pick the reels that need building, make their narration and timing, list the shots.

usage: python plan.py [--reel ID] [--fake-tts] [--media DIR]

- A reel needs building when its sources changed since its last build (hash kept in status.json).
- Narration is reused from the media branch when the spoken text and voice did not change,
  so a fix to the pictures does not spend a TTS request.
Writes the shot list as JSON to $GITHUB_OUTPUT (matrix, reels, count) or prints it.
"""
import datetime, re, hashlib, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REELS = os.path.join(ROOT, 'reels')
LIB = os.path.join(ROOT, 'lib')
SOURCES = ('reel.json', 'shots.py', 'scene.py', 'sfx.py', 'voice.wav', 'voice.mp3', 'voice.m4a')
HAND_VOICE = ('voice.wav', 'voice.mp3', 'voice.m4a')   # narration made by hand in AI Studio


def src_hash(d):
    h = hashlib.sha256()
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if os.path.isfile(p) and (f in SOURCES or f.endswith('.py')):
            h.update(f.encode()); h.update(open(p, 'rb').read())
    for f in sorted(os.listdir(LIB)):                 # the shared code changes the result too
        if f.endswith('.py'):
            h.update(open(os.path.join(LIB, f), 'rb').read())
    return h.hexdigest()[:16]


def voice_hash(spec):
    v = {'p': [p['hi'] for p in spec['phrases']], 'v': spec.get('voice', {})}
    return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--') else True
    return default


OLDEST = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
          - datetime.timedelta(days=1)).strftime('%Y-%m-%d')


def main():
    only = arg('--reel'); fake = '--fake-tts' in sys.argv; media = arg('--media')
    todo = []
    for rid in sorted(os.listdir(REELS)):
        d = os.path.join(REELS, rid)
        if not os.path.isfile(os.path.join(d, 'reel.json')):
            continue
        if only and rid != only:
            continue
        if not only and rid.startswith('_'):          # samples build only when asked for by name
            continue
        if not only and re.match(r'\d{4}-\d\d-\d\d-', rid) and rid[:10] < OLDEST:
            continue                                  # older nights (posted, rejected or stale) build only by name
        st = os.path.join(d, 'status.json')
        status = json.load(open(st)) if os.path.exists(st) else {}
        if not only and status.get('source_hash') == src_hash(d):
            continue
        if not only and status.get('approved'):        # never rebuild a reel that was already approved
            continue
        todo.append(rid)
    print('to build:', todo, flush=True)

    matrix, ok = [], []
    for n, rid in enumerate(todo):
        d = os.path.join(REELS, rid)
        spec = json.load(open(os.path.join(d, 'reel.json'), encoding='utf8'))
        b = os.path.join(d, 'build'); os.makedirs(b, exist_ok=True)
        vh = voice_hash(spec)
        cached = False
        if media and not fake:
            vf = os.path.join(media, rid, 'voice_hash.txt')
            cached = (os.path.exists(vf) and os.path.exists(os.path.join(media, rid, 'vo_raw.wav'))
                      and open(vf).read().strip() == vh)
        hand = next((os.path.join(d, f) for f in HAND_VOICE if os.path.isfile(os.path.join(d, f))), None)
        if hand:
            vh = 'hand-' + hashlib.sha256(open(hand, 'rb').read()).hexdigest()[:16]
        try:
            if hand:
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', hand, '-ac', '1', '-ar', '24000',
                                os.path.join(b, 'vo_raw.wav')], check=True)
                print(rid, 'using the narration file added by hand', flush=True)
            elif cached:
                shutil.copy(os.path.join(media, rid, 'vo_raw.wav'), os.path.join(b, 'vo_raw.wav'))
                print(rid, 'reusing narration', flush=True)
            else:
                if n and not fake:
                    subprocess.run(['sleep', '25'])           # stay under the per-minute TTS limit
                subprocess.run([sys.executable, os.path.join(LIB, 'tts.py'), d] + (['--fake'] if fake else []), check=True)
            open(os.path.join(b, 'voice_hash.txt'), 'w').write(vh + ('-fake' if fake and not hand else ''))
            subprocess.run([sys.executable, os.path.join(LIB, 'vo.py'), d], check=True)
        except subprocess.CalledProcessError as e:
            print(f'::error::{rid}: narration failed ({e})', flush=True)
            continue
        timing = json.load(open(os.path.join(b, 'timing.json')))
        for s in timing['shots']:
            matrix.append({'reel': rid, 'shot': s, 'style': spec.get('style', 'blender')})
        ok.append(rid)
        open(os.path.join(b, 'source_hash.txt'), 'w').write(src_hash(d))

    out = {'matrix': json.dumps({'include': matrix}), 'reels': json.dumps(ok), 'count': str(len(matrix))}
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            for k, v in out.items():
                f.write(f'{k}={v}\n')
    print(json.dumps(out, indent=1))
    if todo and not ok:
        sys.exit(1)


if __name__ == '__main__':
    main()
