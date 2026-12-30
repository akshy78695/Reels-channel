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
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(AUTO, 'lib')
NIGHTLY = os.path.join(AUTO, 'nightly')
API = 'https://generativelanguage.googleapis.com/v1beta'
SLOTS = {'a': '2:00 PM', 'b': '4:00 PM', 'c': '6:00 PM'}
# the kinds they picked on Dec 22, 2026; 3 a night in rotation. voice: their pick is Kore, with a different
# voice by kind (Charon, a calm male narrator, for true stories and horror)
KINDS = [
    ('whatif', 'a "Kya hoga agar..." idea, ideally about a place in India people know (for example "Agar poora Mumbai '
               'ek building mein rehta?"), explained simply with correct science or numbers', 'Kore'),
    ('makeover', 'a room makeover story: a small Indian room (1RK, chawl, hostel, PG) turned into a better home with '
                 'cheap, practical ideas a viewer can copy', 'Kore'),
    ('drama', 'a roommates or family mini-drama with a funny twist that viewers recognise from their own life', 'Kore'),
    ('horror', 'a horror kissa: original fiction with a folk feel, a slow build and a cliffhanger for Part 2, no gore', 'Charon'),
    ('underdog', 'an underdog or prodigy story: someone everyone ignored turns out brilliant (fiction, or true and '
                 'checked on 2 good sources)', 'Kore'),
    ('true', 'a true story from India or the world, widely reported, every fact checked on 2 good sources', 'Charon'),
]


def night_plan(date):
    """An optional plan for one night, auto/nightly/plan-<date>.json: {"a": {"kind": "makeover", "brief": "..."}}.
    It picks the slot's kind (one of KINDS) and gives the writer a brief drawn from the latest viral study."""
    p = os.path.join(NIGHTLY, f'plan-{date}.json')
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}


def kinds_for(date):
    """Three different kinds for the night, rotating day by day, unless that night's plan names them."""
    doy = datetime.date.fromisoformat(date).timetuple().tm_yday
    out = {slot: KINDS[(doy * 3 + i) % len(KINDS)] for i, slot in enumerate('abc')}
    by = {k[0]: k for k in KINDS}
    for slot, p in night_plan(date).items():
        if p.get('kind') in by:
            out[slot] = by[p['kind']]
    return out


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
    lite = []
    if os.environ.get('GEMINI_KEY_USED') == 'free':
        pro = []                          # the free tier allows 0 pro requests (Dec 27: gemini-3.1-pro limit 0)
        lite = ['gemini-flash-lite-latest']   # last resort when every flash model is busy or refusing (Dec 27)
    out = pro[:2] + flash[:3] + lite
    return out or names[:3]


class DayLimit(Exception):
    pass


def quota_info(raw):
    """From a 429 body: the limits it names (e.g. GenerateRequestsPerMinutePerProjectPerModel-FreeTier) and the wait
    Google asks for, in seconds. Logged in full so the next failure says exactly which limit was hit."""
    ids, wait = [], None
    try:
        for d in json.loads(raw).get('error', {}).get('details', []):
            t = d.get('@type', '')
            if t.endswith('QuotaFailure'):
                ids += [v.get('quotaId', '') for v in d.get('violations', [])]
            elif t.endswith('RetryInfo'):
                m = re.match(r'([\d.]+)s', d.get('retryDelay', ''))
                wait = float(m.group(1)) if m else None
    except Exception:
        pass
    return ids, wait


def ask(model, contents, key, search=False):
    """One answer from a model. Google's free tier often answers 503 (too busy) at US busy hours and 429 for a
    per-minute limit: both are waited out with growing pauses, up to about 15 minutes per model (3 tries for a 429
    that names no limit). A per-day limit, or a model this key can't use, raises DayLimit so the next model is tried."""
    body = {'contents': contents,
            'generationConfig': {'temperature': 0.9, 'maxOutputTokens': 65536}}
    if search:
        body['tools'] = [{'google_search': {}}]
    url = f'{API}/models/{model}:generateContent'
    last = ''
    waits = [60, 180, 420, 600, 600]
    unnamed = 0
    for attempt in range(len(waits) + 1):
        try:
            res = http('POST', url, key, body)
            parts = res['candidates'][0]['content']['parts']
            return ''.join(p.get('text', '') for p in parts if not p.get('thought'))
        except urllib.error.HTTPError as e:
            raw = e.read().decode('utf8', 'replace')
            last = f'HTTP {e.code} {raw[:300]}'
            if e.code == 400 and search:
                log('search tool refused, trying without it'); body.pop('tools', None); search = False; continue
            if e.code == 429:
                ids, wait = quota_info(raw)
                log(f'{model}: limit hit: {", ".join(ids) or "not named"}; Google asks to wait {wait} s')
                if any('PerDay' in i for i in ids) and not any('PerMinute' in i for i in ids) or 'limit: 0' in raw:
                    raise DayLimit(last)
                if wait and wait > 900:                    # a long wait means a day limit even if not named
                    raise DayLimit(last)
                if not ids:
                    # Dec 27: with no limit named, the free flash models refused every writer-sized request for
                    # hours while tiny ones passed (Google throttling the free tier). Don't spend the night on it:
                    # after 3 tries, drop this model for the rest of the run so the next one (flash-lite last) is used.
                    unnamed += 1
                    if unnamed >= 3:
                        raise DayLimit(last)
            elif e.code in (404, 403):
                raise DayLimit(last)            # model not open to this key: try the next model
            elif e.code not in (500, 502, 503, 504):
                raise RuntimeError(last)
            elif attempt >= 3:
                raise RuntimeError(last)        # busy through 4 tries: each try may count against the small daily limit
            if attempt < len(waits):
                w = max(waits[attempt], (quota_info(raw)[1] or 0) + 5 if e.code == 429 else 0)
                log(f'{model}: HTTP {e.code}, waiting {w:.0f} s and trying again')
                time.sleep(w)
        except (KeyError, IndexError):
            last = 'empty answer'; time.sleep(5)
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e); time.sleep(30)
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
    for f in sorted(glob.glob(os.path.join(REELS, '*', 'reel.json')) + glob.glob(os.path.join(AUTO, 'rejected', '*', 'reel.json'))):
        if os.path.basename(os.path.dirname(f)).startswith('_'):
            continue
        try:
            j = json.load(open(f, encoding='utf8'))
            out.append(f"- {j.get('title', '')} | {j.get('post', {}).get('youtube', {}).get('title', '')}")
        except Exception:
            pass
    return '\n'.join(out[-60:])


def people_clips():
    import ast
    src = read(os.path.join(LIB, 'mocap.py'))
    m = re.search(r'CLIPS = \{(.*?)\n\}', src, re.S)
    return re.findall(r"'(\w+)':\s*\(", m.group(1)) if m else []


def people_api():
    """people.py's public parts: module notes, LOOKS / OUTFITS / lists, and every function's signature and
    docstring (bodies left out, so the prompt stays short)."""
    import ast
    src = read(os.path.join(LIB, 'people.py'))
    tree = ast.parse(src)
    lines = src.splitlines()
    out = [ast.get_docstring(tree) or '']

    def sig(node, ind=''):
        a = ast.unparse(node.args)
        doc = ast.get_docstring(node)
        return f"{ind}def {node.name}({a}):" + (f'\n{ind}    """{doc}"""' if doc else '')

    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') in ('LOOKS', 'OUTFITS', 'HAIR', 'CLOTHES', 'FACIAL', 'SKIN_TONES')
                                               for t in node.targets):
            out.append(ast.get_source_segment(src, node))
        elif isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
            out.append(sig(node))
        elif isinstance(node, ast.ClassDef):
            out.append(f'class {node.name}:   # what person() returns')
            for f in node.body:
                if isinstance(f, ast.FunctionDef) and not f.name.startswith('_'):
                    out.append(sig(f, '    '))
    return '\n\n'.join(out)


def sets_api():
    """sets.py's public parts: module notes, CAST keys, every set builder and Set method (signature + docstring)."""
    import ast
    src = read(os.path.join(LIB, 'sets.py'))
    tree = ast.parse(src)
    out = [ast.get_docstring(tree) or '']
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
            doc = ast.get_docstring(node)
            out.append(f"def {node.name}({ast.unparse(node.args)}):" + (f'\n    """{doc}"""' if doc else ''))
        elif isinstance(node, ast.ClassDef) and node.name == 'Set':
            out.append('class Set:   # what every set builder returns')
            for f in node.body:
                if isinstance(f, ast.FunctionDef) and not f.name.startswith('_'):
                    doc = ast.get_docstring(f)
                    out.append(f"    def {f.name}({ast.unparse(f.args)}):" + (f'\n        """{doc}"""' if doc else ''))
        elif isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'CAST':
            out.append('CAST keys: ' + ', '.join(k.value for k in node.value.keys))
    return '\n'.join(out)


def toon_api():
    """toon.py's function signatures (bodies left out)."""
    import ast
    tree = ast.parse(read(os.path.join(LIB, 'toon.py')))
    return '\n'.join(f"def {n.name}({ast.unparse(n.args)})" for n in tree.body
                     if isinstance(n, ast.FunctionDef) and not n.name.startswith('_'))


def city_api():
    """city.py's public functions (signatures and docstrings) and the names of the free models and textures."""
    import ast
    src = read(os.path.join(LIB, 'city.py'))
    tree = ast.parse(src)
    out = [ast.get_docstring(tree) or '']
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
            doc = ast.get_docstring(node)
            out.append(f"def {node.name}({ast.unparse(node.args)}):" + (f'\n    """{doc}"""' if doc else ''))
    idx = os.path.join(AUTO, '..', 'scene-assets', 'index.json')
    if os.path.exists(idx):
        j = json.load(open(idx))
        out.append('Models for prop(): ' + ', '.join(sorted(j['models'])))
        out.append('Textures for pbr(): ' + ', '.join(sorted(j['textures'])))
    return '\n\n'.join(out)


def cast_for(date, slot):
    """Which young man and which man in his 40s lead this reel: they rotate across the night's slots and days."""
    k = (datetime.date.fromisoformat(date).toordinal() + 'abc'.index(slot)) % 3
    return ['young', 'young_b', 'young_c'][k], ['father', 'uncle', 'boss'][(k + 1) % 3]


def prompt(rid, slot, date, others):
    kind, kind_text, voice = kinds_for(date)[slot]
    lead, elder = cast_for(date, slot)
    cast_note = (f"the young man is S.cast('{lead}') and the man in his 40s is S.cast('{elder}'); other characters "
                 f"use any other CAST keys (each key once).")
    music = '\n'.join(l for l in read(os.path.join(LIB, 'music.py')).splitlines() if l.strip().startswith('def '))
    return f"""You write one short animated reel for "Ek Tha Kissa", a Hindi/Hinglish story Shorts channel
(YouTube Shorts + Instagram Reels @ek.tha.kissa). Adults watch it. It is built by code: you write the files,
a pipeline makes the Hindi voice (Gemini voice "{voice}"), renders your Blender scenes with real 3D people
(MakeHuman characters moved by real motion capture) and adds captions and sound.

This reel: folder id "{rid}", posts {date} at {SLOTS[slot]} India time.
Kind of story for this slot: {kind_text}.
Pick a fresh topic that is not in the lists below and not the same as tonight's other reels.
{('Brief for this slot (from this week\'s study of viral Hindi Shorts; follow it, write your own lines): ' + night_plan(date)[slot]['brief']) if night_plan(date).get(slot, {}).get('brief') else ''}

=== Rules for writing reels (follow all of them) ===
{read(os.path.join(AUTO, 'NIGHTLY.md'))}

=== Channel notes (what worked, what is done already) ===
{read(os.path.join(AUTO, 'writer-notes.md'))}

Reels already written in this repo (do not repeat):
{used_topics() or '(none yet)'}
Tonight's other reels: {others or '(none yet)'}

=== Example reel.json (shape only; yours is a full 60-75 s reel with 14-22 shots) ===
{read(os.path.join(REELS, '_sample', 'reel.json'))}

=== lib/sets.py: READY-MADE, CHECKED SETS, PEOPLE, POSES AND CAMERAS. Build every shot with these ===
(Last nights' reels failed the benchmark because objects floated, arms went into bodies, rooms were bare and two
people looked the same. sets.py rooms are dressed and checked, seats have real heights, poses are safe and the
camera framing is searched so faces are seen. A code check now fails any shot with floating things, a body
inside furniture or another body, look-alike people or a bare set, before the stills are even judged.)
{sets_api()}

=== Example shots.py built with sets.py (copy its approach, not its story) ===
{read(os.path.join(HERE, 'example_shots.py'))}

=== lib/people.py: real 3D people. Use person(), place(), walk(), idle(), talk(), play(), reach(), hold(),
grip(), look(), turn(), settle(), free_arm(). Motion clips for play()/idle(clip=...): {', '.join(sorted(people_clips()))} ===
{people_api()}

=== Animation benchmark: every reel must pass all of it ===
{read(os.path.join(AUTO, 'ANIMATION-BENCHMARK.md'))}

=== lib/city.py: detailed sets (Mumbai buildings, streets, shops, rickshaws, trees), real photographed
materials pbr(), real 3D models prop() and real skies sky(). Use these for every set ===
{city_api()}

=== lib/toon.py helpers (already imported by sets.py; plus bpy, math, random, mathutils.Vector) ===
{toon_api()}

=== music: use "music": "thriller" | "warm" | "curious" | "wonder" (no sfx.py) ===
{music}

=== Hard requirements for your answer ===
- "id" in reel.json is exactly "{rid}". "style": "blender". "voice": {{"name": "{voice}", "style": "<short English
  speaking style, under 12 words>", "tempo": 1.05}}.
- Every phrase "hi" is in Devanagari only (no Latin letters, no digits: write numbers as Hindi words),
  natural spoken Hindi/Hinglish that a Hindi speaker would say. "cap" is the same line in Hinglish Latin letters.
- 60 to 75 seconds of narration (about 16 to 22 phrases, short ones), 14 to 22 shots numbered 1, 2, 3 ... in order of
  first use. Each shot covers 1 or 2 phrases (about 5 seconds at most), so the picture changes every 3-5 s.
- Pacing (see "Keep them watching" in the channel notes): open on the climax image or strangest moment with a
  face in frame; something new every 6-10 s; conflict clear by 10%, first surprise by 20%, first payoff by 30%,
  a reversal near 50%, a spoken re-hook near 70%, the big payoff, then an open thread. No setup or mood lines.
- Phrase 0 is the hook, a question, spoken from the first frame and over shot 1. Overlay {{"from": 0, "to": 0 or 1,
  "kind": "big"}} with that question as the text hook.
- One re-hook phrase at about 65-75% ("asli twist abhi baaki hai" style, in Devanagari) with a big overlay on it.
  The last story phrase (before the two cta phrases) is the Part 2 follow ask ("Part 2 ke liye follow kijiye"
  in Devanagari, with a reason from the open thread), with a big "FOLLOW" overlay on it.
- The last two phrases have "cta": true and no "shot": first the share line, a sarcastic twist (send it to the
  opposite of who it is really about, like "ye reel unko bhejiye jo height mein bahut lambe hain" on a story
  about a short man) or a friend with a small harmless habit ("us dost ko bhejiye jo 3D chashma ghar le jaata
  hai"); then a pick-a-side comment question ("aap hote to kya karte, A ya B?"). end_card has "question" and "note".
- "post": {{"youtube": {{"title", "description", "tags", "made_for_kids": false}}, "instagram": {{"caption"}}}}.
- shots.py: `from sets import *` (it brings toon, city and people too) and `def build(shot, dur, fps)`;
  n = round(dur*fps). Every shot starts by calling ONE set builder from sets.py (living_room, bedroom, kitchen,
  shop, office, street, terrace; it resets the scene, builds the dressed set, lights and sky). Pick the nearest set
  for the story's place (a hostel = bedroom(hostel=True), a dhaba or chai stall = street or shop, a classroom or
  bank = office). Do NOT build walls, floors, rooms, buildings or furniture yourself and do NOT place props with
  prop()/box() at hand-picked heights: add things only with S.put(model, spot_or_xy), which rests them on the
  surface underneath. Small story objects that must be in a hand use S.phone() or p.hold() after p.hold_front().
  People only with S.cast(key) (one CAST key per character for the whole reel, keep the same key and name in
  every shot), placed with S.stand / S.sit (seat spots only) / S.walk to a spot, moved with S.talk / S.idle /
  S.look / S.turn; use the young man ('young') and the man in his 40s ('father') most. Use p.reach() only to a
  point in front of the person within arm's length. Every shot ends its setup with S.camera(n, kind, people...):
  whoever is speaking is framed 'close' (waist-up) or 'over' (over the listener's shoulder onto the speaker),
  reactions and punchlines 'face' (chest-up), 'two' only when both act together, and 'wide' only for the first
  shot in a new place. At least two thirds of the shots are 'close', 'face' or 'over'.
  Stage the story mostly with people seated or standing and talking in one room per scene: full-body walking
  looks the least real, so use S.walk at most twice in the whole reel, each for a short distance (under 3 m),
  and frame a walking person 'close' or 'face' so the legs stay out of view where you can. Wall things (an AC
  unit, clock, mirror, sign, TV) go up with S.mount(model, x, y, z), never prop() in mid-air.
  Cast for this reel (so the three nightly reels don't all star the same man): {cast_note} Key everything over frames 1..n by
  fractions of n. Only use functions that exist in sets.py, toon.py, city.py and people.py with their exact names.
- Horror: follow the horror look in the channel notes (diya amber vs moonlit blue, glowing eyes made with an
  emis() material, dust, slow push-ins, 2-3 s shots).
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
    want_voice = kinds_for(rid[:10])[rid[-1]][2] if re.match(r'\d{4}-\d\d-\d\d-[abc]$', rid) else 'Kore'
    if spec.get('voice', {}).get('name') != want_voice:
        err.append(f'voice name must be "{want_voice}"')
    if len(spec.get('voice', {}).get('style', '').split()) > 14:
        err.append('voice.style must be a short English style (under 12 words)')
    ph = spec.get('phrases') or []
    if not 14 <= len(ph) <= 26:
        err.append(f'{len(ph)} phrases: write about 16 to 22 (60 to 75 seconds)')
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
        if not 12 <= len(order) <= 24:
            err.append(f'{len(order)} shots: use 14 to 22')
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
    out = r.stdout + r.stderr
    keep = '\n'.join(l for l in out.splitlines() if l.startswith('GEOCHECK '))   # never cut off the geometry check
    return r.returncode, (keep + '\n' + out[-3000:]) if keep else out[-3000:]


def check_render(d, stills=True):
    """Stand-in voice + timing, then one small still per shot. Returns (errors, notes)."""
    err = []
    shutil.rmtree(os.path.join(d, 'build'), ignore_errors=True)
    for cmd in ([sys.executable, os.path.join(LIB, 'tts.py'), d, '--fake'], [sys.executable, os.path.join(LIB, 'vo.py'), d]):
        rc, out = run(cmd, timeout=300)
        if rc:
            return [f'{os.path.basename(cmd[1])} failed: {out[-800:]}']
    timing = json.load(open(os.path.join(d, 'build', 'timing.json')))
    total = max(b for a, b in timing['shots'].values()) if timing['shots'] else 0
    if total < 50:
        err.append(f'the story runs about {total:.0f} s with a stand-in voice: make it 60 to 75 s (more phrases)')
    if total > 85:
        err.append(f'the story runs about {total:.0f} s with a stand-in voice: cut it to 60 to 75 s')
    for s, (a, b) in timing['shots'].items():
        if b - a > 7:
            err.append(f'shot {s} runs about {b - a:.0f} s: split it (5 s at most, the picture should change every 3-5 s)')
    if not stills:
        return err
    from PIL import Image, ImageStat
    for s in timing['shots']:
        rc, out = run([sys.executable, os.path.join(LIB, 'shotrun.py'), d, 'still', s, '0.15', '0.85'],
                      env={'PCT': '20', 'SAMPLES': '2', 'NOOL': '', 'GEOCHECK': '1', 'ARMGUARD_STEP': '3'}, timeout=900)
        if rc:
            tail = '\n'.join(l for l in out.splitlines() if l.strip())[-1500:]
            err.append(f'shot {s}: build() raised an error:\n{tail}')
            continue
        geo = []
        for line in out.splitlines():           # floating things, arms in bodies, bodies in furniture, look-alikes
            m = re.match(r'GEOCHECK shot \S+ frame \d+: (.*)', line)
            if m and m.group(1) not in geo:
                geo.append(m.group(1))
        err += [f'shot {s}: {g}' for g in geo[:4]]
        for png in sorted(glob.glob(os.path.join(d, 'build', 'stills', f'shot{s}_f*.png'))):
            st = ImageStat.Stat(Image.open(png).convert('L'))
            if st.mean[0] < 12:
                err.append(f'shot {s}: the frame is almost black (mean {st.mean[0]:.0f}/255): add light or raise world strength')
            elif st.stddev[0] < 6:
                err.append(f'shot {s}: the frame is one flat colour: the camera sees no objects, aim it at the subject')
    return err


def logic_review(d, spec, models, key):
    """Show Gemini the test stills with each shot's lines and ask for real logic and look problems
    (the kind they caught by eye: an umbrella open indoors, a hand that can't reach, a stiff pose)."""
    import base64
    stills = sorted(glob.glob(os.path.join(d, 'build', 'stills', 'shot*_f*.png')),
                    key=lambda x: [int(n) for n in re.findall(r'\d+', os.path.basename(x))])
    if not stills:
        return []
    lines = {}
    for p in spec.get('phrases', []):
        if p.get('shot'):
            lines.setdefault(p['shot'], []).append(p.get('cap', ''))
    bench = read(os.path.join(AUTO, 'ANIMATION-BENCHMARK.md'))
    parts = [{'text': 'These are small test stills of an animated reel, two per shot (early and late in the shot). '
                      'Judge them strictly against this animation benchmark, as a first-time viewer would:\n' + bench +
                      '\nAlso check that what you see makes sense for each shot\'s lines: the right people and props, '
                      'actions that are physically possible (closed umbrella indoors, doors open before someone walks '
                      'through, hands reach what they touch), natural poses, the subject in frame and lit. Ignore the '
                      'low resolution and grain of the stills. '
                      'Answer only JSON: {"problems": [{"shot": N, "problem": "...", "fix": "..."}]} with an empty list '
                      'when every shot passes. Report every benchmark failure a viewer would notice.'}]
    for f in stills[:40]:
        shot = int(re.search(r'shot(\d+)_', os.path.basename(f)).group(1))
        parts.append({'text': f'Shot {shot}: ' + ' / '.join(lines.get(shot, []))})
        parts.append({'inline_data': {'mime_type': 'image/png', 'data': base64.b64encode(open(f, 'rb').read()).decode()}})
    # cheapest model first: each free model has its own small daily request count (Dec 27: the flash models hit
    # GenerateRequestsPerDayPerProjectPerModel-FreeTier), and the flash ones are needed for writing
    for m in sorted(models, key=lambda m: 'lite' not in m):
        try:
            text = ask(m, [{'role': 'user', 'parts': parts}], key)
            j = json.loads(re.search(r'\{.*\}', text, re.S).group(0))
            return [f"shot {p.get('shot')}: {p.get('problem')} (fix: {p.get('fix')})" for p in j.get('problems', [])][:8]
        except Exception as e:
            log(f'::warning::logic review with {m} failed: {str(e)[:200]}')
    return []


# ---------------------------------------------------------------- main

def _keep_draft(rid, round_, text, err):
    """Save each failed round's answer, stills and problems outside the repo (failed-drafts/, uploaded as a
    workflow artifact), so the next look at a failed night can see what went wrong."""
    try:
        out = os.path.join(AUTO, '..', 'failed-drafts', rid, f'round{round_ + 1}')
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'answer.txt'), 'w', encoding='utf8').write(text or '')
        open(os.path.join(out, 'problems.txt'), 'w', encoding='utf8').write('\n\n'.join(err))
        for f in glob.glob(os.path.join(REELS, rid, 'build', 'stills', '*.png')):
            shutil.copy(f, out)
    except Exception as e:
        log(f'::warning::could not keep the draft: {e}')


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
                text = ask(m, contents, key, search=(kinds_for(date)[slot][0] in ('true', 'underdog') and round_ == 0))
                break
            except DayLimit as e:
                log(f'::warning::{m} unavailable today: {str(e)[:200]}'); models.remove(m)
            except RuntimeError as e:
                log(f'::warning::{m} failed: {str(e)[:200]}')
                if 'HTTP 503' in str(e) or 'HTTP 429' in str(e) or 'timed out' in str(e):
                    models.remove(m)                 # busy all through its retries: don't make the next reels wait on it
        if text is None:
            shutil.rmtree(d, ignore_errors=True)     # a draft that failed its checks in an earlier round must not stay
            return None, ('Gemini gave no answer: its free models were busy or refused the request '
                          '(see the log for the limit Google named)')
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
            if not err and stills:
                err = logic_review(d, spec, models, key)
                if err:
                    log(f'{rid}: logic review found ' + '; '.join(err)[:600])
        if not err:
            shutil.rmtree(os.path.join(d, 'build'), ignore_errors=True)
            log(f'{rid}: ok ({spec.get("title")})')
            return spec, None
        last_err = err
        log(f'{rid}: {len(err)} problem(s):\n  ' + '\n  '.join(
            (e if 'raised an error' not in e else e.replace('\n', ' | ')[-700:]).splitlines()[0] for e in err))
        _keep_draft(rid, round_, text, err)
        contents += [{'role': 'model', 'parts': [{'text': text}]},
                     {'role': 'user', 'parts': [{'text': 'The checks found these problems. Fix all of them and send all '
                                                 'four files again in the same format:\n- ' + '\n- '.join(err)}]}]
    shutil.rmtree(d, ignore_errors=True)
    return None, 'failed the checks or the animation benchmark after 2 fixes: ' + '; '.join(e.splitlines()[0] for e in last_err)[:400]


def main():
    key = os.environ.get('GEMINI_API_KEY')
    ist = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)
    # an evening run (6 PM or later in India) writes for the next morning's preview; the 1:17 AM run writes for
    # today and only fills the slots the evening run couldn't (written reels are kept as they are)
    date = arg('--date') or (ist + datetime.timedelta(days=1 if ist.hour >= 18 else 0)).strftime('%Y-%m-%d')
    t0 = time.time()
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
            if time.time() - t0 > 210 * 60:              # stay inside the job's 300 minutes so this report is saved
                report['failed'].append({'id': rid, 'reason': 'out of time this run (Gemini kept us waiting); the next run tries it'})
                log(f'::error::{rid}: out of time this run'); continue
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
