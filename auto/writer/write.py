"""Nightly writer: writes the day's 3 Ek Tha Kissa reels with Gemini (free tier), inside GitHub Actions.

usage: python write.py [--date YYYY-MM-DD] [--only a,b,c] [--no-stills]

For each slot (a = 2 PM, b = 4 PM, c = 6 PM India time) it asks Gemini for reel.json, shots.py, hooks.md
and sources.md following auto/NIGHTLY.md, then checks the reel before keeping it:
  - reel.json shape and the hook / follow ask / share line / comment question rules,
  - every Hindi line in Devanagari,
  - shots.py compiles, and every shot renders a small test still with a stand-in voice (no Gemini voice
    request is spent here; the real Kore voice is made later by the Build reels workflow).
If a check fails, the errors go back to Gemini to fix (twice at most); a reel that still fails is dropped
and named in auto/nightly/<date>.json, which the 8:15 AM preview reads.
Nothing is posted from here. Needs GEMINI_API_KEY (repository secret), never prints it.
"""
import datetime, glob, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request

AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(AUTO)
REELS = os.path.join(AUTO, 'reels')
LIB = os.path.join(AUTO, 'lib')
NIGHTLY = os.path.join(AUTO, 'nightly')
API = 'https://generativelanguage.googleapis.com/v1beta'
SLOTS = {'a': '2:00 PM', 'b': '4:00 PM', 'c': '6:00 PM'}
# one of each kind a night; what has done best: riddles and true mysteries
KINDS = {
    'a': 'a riddle or mind trick (a "Daadi ki Paheli" style paheli or a brain-teaser with a clear answer at the end)',
    'b': 'a "what if" science idea (Agar ... ho jaye to?), explained simply and correctly',
    'c': 'a true mystery or strange true story from India or the world, widely reported, checked on 2 good sources',
}
FILES = ('reel.json', 'shots.py', 'hooks.md', 'sources.md')


def log(*a):
    print(*a, flush=True)


def arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else default
    return default


# ---------------------------------------------------------------- Gemini

def http(method, url, key, body=None, timeout=600):
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': key})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def ver(name):
    m = re.search(r'gemini-(\d+(?:\.\d+)?)', name)
    return float(m.group(1)) if m else 0.0


def pick_models(key):
    """Text models to try, best first: newest pro, then newest flash. WRITER_MODELS overrides."""
    if os.environ.get('WRITER_MODELS'):
        return [m.strip() for m in os.environ['WRITER_MODELS'].split(',') if m.strip()]
    names = []
    try:
        url = f'{API}/models?pageSize=200'
        res = http('GET', url, key, timeout=60)
        for m in res.get('models', []):
            n = m['name'].split('/')[-1]
            if 'generateContent' not in m.get('supportedGenerationMethods', []):
                continue
            if not n.startswith('gemini-') or re.search(r'tts|image|audio|live|embed|lite|robot|computer|nano|vision|learnlm|exp-|customtools', n):
                continue
            names.append(n)
    except Exception as e:
        log('::warning::could not list Gemini models:', str(e)[:200])
    if not names:
        return ['gemini-pro-latest', 'gemini-flash-latest']
    pro = sorted([n for n in names if 'pro' in n], key=lambda n: (ver(n), 'preview' not in n), reverse=True)
    flash = sorted([n for n in names if 'flash' in n], key=lambda n: (ver(n), 'preview' not in n), reverse=True)
    out = pro[:2] + flash[:2]
    return out or names[:3]


class DayLimit(Exception):
    pass


def ask(model, contents, key, search=False):
    body = {'contents': contents,
            'generationConfig': {'temperature': 0.9, 'maxOutputTokens': 32768}}
    if search:
        body['tools'] = [{'google_search': {}}]
    url = f'{API}/models/{model}:generateContent'
    last = ''
    for attempt in range(4):
        try:
            res = http('POST', url, key, body)
            parts = res['candidates'][0]['content']['parts']
            return ''.join(p.get('text', '') for p in parts if not p.get('thought'))
        except urllib.error.HTTPError as e:
            msg = e.read().decode('utf8', 'replace')[:500]
            last = f'HTTP {e.code} {msg}'
            if e.code == 400 and search:
                log('search tool refused, trying without it'); body.pop('tools', None); search = False; continue
            if e.code == 429:
                if 'per day' in msg.lower() or 'perday' in msg.lower().replace('_', '') or 'limit: 0' in msg:
                    raise DayLimit(last)
                time.sleep(40 * (attempt + 1)); continue
            if e.code in (404, 403):
                raise DayLimit(last)            # model not open to this key: try the next model
            if e.code in (500, 502, 503, 504):
                time.sleep(20); continue
            raise RuntimeError(last)
        except (KeyError, IndexError):
            last = 'empty answer'; time.sleep(5)
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e); time.sleep(15)
    raise RuntimeError(last)


# ---------------------------------------------------------------- prompt

def read(path, limit=None):
    try:
        t = open(path, encoding='utf8').read()
    except OSError:
        return ''
    return t[:limit] if limit else t


def used_topics():
    out = []
    for f in sorted(glob.glob(os.path.join(REELS, '*', 'reel.json'))):
        if os.path.basename(os.path.dirname(f)).startswith('_'):
            continue
        try:
            j = json.load(open(f, encoding='utf8'))
            out.append(f"- {j.get('title', '')} | {j.get('post', {}).get('youtube', {}).get('title', '')}")
        except Exception:
            pass
    return '\n'.join(out[-60:])


def prompt(rid, slot, date, others):
    music = '\n'.join(l for l in read(os.path.join(LIB, 'music.py')).splitlines() if l.strip().startswith('def '))
    return f"""You write one short animated reel for "Ek Tha Kissa", a Hindi/Hinglish story Shorts channel
(YouTube Shorts + Instagram Reels @ek.tha.kissa). Adults watch it. It is built by code: you write the files,
a pipeline makes the Hindi voice (Gemini voice "Kore"), renders your Blender scenes and adds captions and sound.

This reel: folder id "{rid}", posts {date} at {SLOTS[slot]} India time.
Kind of story for this slot: {KINDS[slot]}.
Pick a fresh topic that is not in the lists below and not the same as tonight's other reels.

=== Rules for writing reels (follow all of them) ===
{read(os.path.join(AUTO, 'NIGHTLY.md'))}

=== Channel notes (what worked, what is done already) ===
{read(os.path.join(AUTO, 'writer-notes.md'))}

Reels already written in this repo (do not repeat):
{used_topics() or '(none yet)'}
Tonight's other reels: {others or '(none yet)'}

=== Example reel.json (shape only; yours is a full 35-60 s reel with 6-10 shots) ===
{read(os.path.join(REELS, '_sample', 'reel.json'))}

=== Example shots.py (shape only) ===
{read(os.path.join(REELS, '_sample', 'shots.py'))}

=== lib/toon.py: the ONLY helpers shots.py may use (plus bpy, math, random, mathutils.Vector) ===
{read(os.path.join(LIB, 'toon.py'))}

=== music: use "music": "thriller" | "warm" | "curious" | "wonder" (no sfx.py) ===
{music}

=== Hard requirements for your answer ===
- "id" in reel.json is exactly "{rid}". "style": "blender". "voice": {{"name": "Kore", "style": "<short English
  speaking style, under 12 words>", "tempo": 1.05}}.
- Every phrase "hi" is in Devanagari only (no Latin letters, no digits: write numbers as Hindi words),
  natural spoken Hindi/Hinglish that a Hindi speaker would say. "cap" is the same line in Hinglish Latin letters.
- 35 to 60 seconds of narration (about 14 to 26 phrases), 6 to 10 shots numbered 1, 2, 3 ... in order of first use.
  Each shot covers 1 to 4 phrases (about 8 seconds at most).
- Phrase 0 is the hook and plays over shot 1. Overlay {{"from": 0, "to": 0 or 1, "kind": "big"}} with the text hook.
- One follow-ask phrase at about 65-75% with a big "FOLLOW" overlay on it; the story continues after it.
- The last two phrases have "cta": true and no "shot": first the share line ("Ye reel us dost ko bhejo jo ..."),
  then a comment question with a one-word answer. end_card has "question" and "note".
- "post": {{"youtube": {{"title", "description", "tags", "made_for_kids": false}}, "instagram": {{"caption"}}}}.
- shots.py: `from toon import *` and `def build(shot, dur, fps)`; n = round(dur*fps); call reset() first in
  every shot, set world(), camera() and lights, build the set from primitives with outlines, key motion over
  frames 1..n by fractions of n. Every shot number used in reel.json must build a visible, lit scene with the
  camera aimed at the subject (keep the subject 2-8 m from the camera, use warm practical lights; a world
  strength around 0.4-0.8 so nothing is black). Only use functions that exist in toon.py, with their exact
  argument names. Make characters from spheres, cylinders and boxes. No external files, no text objects.
- hooks.md: the 3 hook options and 3 share lines, and which you picked and why.
- sources.md: for a true story, at least 2 real sources (site name and page title or URL); for riddles and
  what-if ideas, say where the science or riddle comes from in one or two lines.

Answer with the four files and nothing else, each wrapped exactly like this:
<<<FILE reel.json>>>
...file content...
<<<END>>>
<<<FILE shots.py>>>
...
<<<END>>>
<<<FILE hooks.md>>>
...
<<<END>>>
<<<FILE sources.md>>>
...
<<<END>>>
"""


def parse(text):
    files = {}
    for m in re.finditer(r'<<<FILE\s+([\w.]+)>>>\s*\n(.*?)\n?<<<END>>>', text, re.S):
        body = m.group(2).strip('\n')
        body = re.sub(r'^```[a-zA-Z]*\n', '', body); body = re.sub(r'\n```\s*$', '', body)
        files[m.group(1)] = body + '\n'
    return files


# ---------------------------------------------------------------- checks

DEV = re.compile(r'[\u0900-\u097F]')
LATIN = re.compile(r'[A-Za-z0-9]')


def check_json(rid, spec):
    err = []
    if spec.get('id') != rid:
        err.append(f'"id" must be "{rid}"')
    if spec.get('style', 'blender') != 'blender':
        err.append('"style" must be "blender"')
    if spec.get('voice', {}).get('name') != 'Kore':
        err.append('voice name must be "Kore"')
    if len(spec.get('voice', {}).get('style', '').split()) > 14:
        err.append('voice.style must be a short English style (under 12 words)')
    ph = spec.get('phrases') or []
    if not 10 <= len(ph) <= 32:
        err.append(f'{len(ph)} phrases: write about 14 to 26')
    for i, p in enumerate(ph):
        hi = p.get('hi', '')
        if not DEV.search(hi) or LATIN.search(hi):
            err.append(f'phrase {i} "hi" must be Devanagari only, no Latin letters or digits: {hi!r}')
        if not p.get('cap'):
            err.append(f'phrase {i} has no "cap"')
    if len(ph) >= 2:
        if not (ph[-1].get('cta') and ph[-2].get('cta')):
            err.append('the last two phrases must have "cta": true (share line, then comment question)')
        if any(p.get('cta') for p in ph[:-2]):
            err.append('only the last two phrases may be "cta"')
    shots = [p.get('shot') for p in ph if not p.get('cta')]
    if any(not isinstance(s, int) for s in shots):
        err.append('every non-cta phrase needs an integer "shot"')
    else:
        order = list(dict.fromkeys(shots))
        if order != list(range(1, len(order) + 1)):
            err.append(f'shots must be used in order 1, 2, 3 ... (got {order})')
        if sorted(order) != order or shots != sorted(shots):
            err.append('each shot must be one continuous run of phrases')
        if not 6 <= len(order) <= 10:
            err.append(f'{len(order)} shots: use 6 to 10')
        if shots and shots[0] != 1:
            err.append('phrase 0 must play over shot 1')
    ov = spec.get('overlays') or []
    if not any(o.get('from') == 0 and o.get('kind') == 'big' for o in ov):
        err.append('add a big text-hook overlay with "from": 0')
    if not any('FOLLOW' in str(o.get('text', '')).upper() for o in ov):
        err.append('add a big "FOLLOW" overlay on the follow-ask phrase')
    ec = spec.get('end_card') or {}
    if not ec.get('question') or not ec.get('note'):
        err.append('end_card needs "question" and "note"')
    yt = spec.get('post', {}).get('youtube', {})
    if yt.get('made_for_kids') is not False:
        err.append('post.youtube.made_for_kids must be false')
    for k in ('title', 'description'):
        if not yt.get(k):
            err.append(f'post.youtube.{k} is missing')
    if not spec.get('post', {}).get('instagram', {}).get('caption'):
        err.append('post.instagram.caption is missing')
    if spec.get('music') not in ('thriller', 'warm', 'curious', 'wonder'):
        err.append('"music" must be thriller, warm, curious or wonder')
    return err


def run(cmd, env=None, timeout=900):
    r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, **(env or {})}, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr)[-3000:]


def check_render(d, stills=True):
    """Stand-in voice + timing, then one small still per shot. Returns (errors, notes)."""
    err = []
    shutil.rmtree(os.path.join(d, 'build'), ignore_errors=True)
    for cmd in ([sys.executable, os.path.join(LIB, 'tts.py'), d, '--fake'], [sys.executable, os.path.join(LIB, 'vo.py'), d]):
        rc, out = run(cmd, timeout=300)
        if rc:
            return [f'{os.path.basename(cmd[1])} failed: {out[-800:]}']
    timing = json.load(open(os.path.join(d, 'build', 'timing.json')))
    for s, (a, b) in timing['shots'].items():
        if b - a > 11:
            err.append(f'shot {s} runs about {b - a:.0f} s: split it (8 s at most)')
    if not stills:
        return err
    from PIL import Image, ImageStat
    for s in timing['shots']:
        rc, out = run([sys.executable, os.path.join(LIB, 'shotrun.py'), d, 'still', s, '0.15', '0.85'],
                      env={'PCT': '20', 'SAMPLES': '2', 'NOOL': ''}, timeout=900)
        if rc:
            tail = '\n'.join(l for l in out.splitlines() if l.strip())[-1500:]
            err.append(f'shot {s}: build() raised an error:\n{tail}')
            continue
        for png in sorted(glob.glob(os.path.join(d, 'build', 'stills', f'shot{s}_f*.png'))):
            st = ImageStat.Stat(Image.open(png).convert('L'))
            if st.mean[0] < 12:
                err.append(f'shot {s}: the frame is almost black (mean {st.mean[0]:.0f}/255): add light or raise world strength')
            elif st.stddev[0] < 6:
                err.append(f'shot {s}: the frame is one flat colour: the camera sees no objects, aim it at the subject')
    return err


# ---------------------------------------------------------------- main

def write_one(rid, slot, date, others, models, key, stills):
    d = os.path.join(REELS, rid)
    first = prompt(rid, slot, date, others)
    contents = [{'role': 'user', 'parts': [{'text': first}]}]
    last_err = ['no answer']
    for round_ in range(3):
        text = None
        for m in list(models):
            try:
                log(f'{rid}: asking {m} (round {round_ + 1})')
                text = ask(m, contents, key, search=(slot == 'c' and round_ == 0))
                break
            except DayLimit as e:
                log(f'::warning::{m} unavailable today: {str(e)[:200]}'); models.remove(m)
            except RuntimeError as e:
                log(f'::warning::{m} failed: {str(e)[:200]}')
        if text is None:
            return None, 'Gemini gave no answer (free daily limit used up, or the key is missing or wrong)'
        files = parse(text)
        missing = [f for f in FILES if f not in files]
        err = [f'missing file {f}' for f in missing]
        spec = None
        if 'reel.json' in files:
            try:
                spec = json.loads(files['reel.json'])
            except json.JSONDecodeError as e:
                err.append(f'reel.json is not valid JSON: {e}')
        if spec is not None:
            err += check_json(rid, spec)
        if 'shots.py' in files:
            try:
                compile(files['shots.py'], 'shots.py', 'exec')
            except SyntaxError as e:
                err.append(f'shots.py syntax error: {e}')
        if not err:
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            for f, body in files.items():
                if f in FILES:
                    open(os.path.join(d, f), 'w', encoding='utf8').write(
                        json.dumps(spec, ensure_ascii=False, indent=1) + '\n' if f == 'reel.json' else body)
            err = check_render(d, stills)
        if not err:
            shutil.rmtree(os.path.join(d, 'build'), ignore_errors=True)
            log(f'{rid}: ok ({spec.get("title")})')
            return spec, None
        last_err = err
        log(f'{rid}: {len(err)} problem(s):\n  ' + '\n  '.join(e.splitlines()[0] for e in err))
        contents += [{'role': 'model', 'parts': [{'text': text}]},
                     {'role': 'user', 'parts': [{'text': 'The checks found these problems. Fix all of them and send all '
                                                 'four files again in the same format:\n- ' + '\n- '.join(err)}]}]
    shutil.rmtree(d, ignore_errors=True)
    return None, 'still failing checks after 2 fixes: ' + '; '.join(e.splitlines()[0] for e in last_err)[:400]


def main():
    key = os.environ.get('GEMINI_API_KEY')
    ist = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
    date = arg('--date') or ist.strftime('%Y-%m-%d')
    only = (arg('--only') or 'a,b,c').split(',')
    stills = '--no-stills' not in sys.argv
    os.makedirs(NIGHTLY, exist_ok=True)
    report = {'date': date, 'started_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
              'run_url': f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}",
              'written': [], 'skipped': [], 'failed': []}
    if not key:
        report['failed'] = [{'id': f'{date}-{s}', 'reason': 'GEMINI_API_KEY repository secret is not set'} for s in only]
    else:
        models = pick_models(key)
        log('writer models:', models)
        report['models'] = list(models)
        others = []
        for s in only:
            rid = f'{date}-{s}'
            if os.path.isfile(os.path.join(REELS, rid, 'reel.json')):
                report['skipped'].append(rid); log(rid, 'already written, kept as is'); continue
            spec, why = write_one(rid, s, date, '; '.join(others), models, key, stills)
            if spec:
                report['written'].append({'id': rid, 'title': spec.get('title'),
                                          'youtube_title': spec.get('post', {}).get('youtube', {}).get('title')})
                others.append(spec.get('title', ''))
            else:
                report['failed'].append({'id': rid, 'reason': why}); log(f'::error::{rid}: {why}')
    report['finished_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    for name in (f'{date}.json', 'latest.json'):
        json.dump(report, open(os.path.join(NIGHTLY, name), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    log(json.dumps(report, ensure_ascii=False, indent=1))
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
            f.write(f"written={len(report['written'])}\n")


if __name__ == '__main__':
    main()
