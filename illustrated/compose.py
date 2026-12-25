"""Put an illustrated reel together: pictures + moving clips + narration + captions -> mp4 (1080x1920, 24 fps).

usage: python3 compose.py REEL_DIR OUT_DIR   (REEL_DIR holds reel.json, clips.json; OUT_DIR holds img/, clips/, voice/)
Long pauses in the narration are shortened, each phrase is timed against the pauses, and each phrase's shot is
shown while it is spoken: a moving clip where one exists, otherwise the picture with a slow camera move.
"""
import json, os, re, subprocess, sys, wave, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 24
REEL, OUT = sys.argv[1], sys.argv[2]
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'auto', 'assets', 'fonts', 'Poppins-Bold.ttf')
spec = json.load(open(os.path.join(REEL, 'reel.json')))
clips = json.load(open(os.path.join(REEL, 'clips.json')))['clips']
SHOTS = {x['id']: x for x in json.load(open(os.path.join(REEL, 'shots.json')))['shots']}
FLIP = {k for k, x in SHOTS.items() if x.get('flip')}
clip_for = {}
for c in clips:  # first clip per picture that exists and isn't rejected wins
    f = os.path.join(OUT, 'clips', c['id'] + '.mp4')
    if not c.get('reject') and os.path.exists(f):
        clip_for.setdefault(c['image'], f)
clip_max = {c['image']: c.get('max_frames') for c in clips if clip_for.get(c['image']) == os.path.join(OUT, 'clips', c['id'] + '.mp4')}
clip_pp = {c['image']: c.get('pingpong_secs') for c in clips if clip_for.get(c['image']) == os.path.join(OUT, 'clips', c['id'] + '.mp4')}
B = os.path.join(OUT, 'build'); os.makedirs(B, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import puppet
PF = os.path.join(REEL, 'puppet.json')
PUP = {k: v for k, v in (json.load(open(PF)).items() if os.path.exists(PF) else []) if not k.startswith('_')}

# ---------- voice: shorten pauses, then time the phrases ----------
w = wave.open(os.path.join(OUT, 'voice', 'vo_raw.wav')); sr = w.getframerate()
v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.; w.close()
h = sr // 100
env = np.sqrt(np.convolve(v ** 2, np.ones(h) / h, 'same'))[::h]
speech = 20 * np.log10(env + 1e-9) > -40
runs, k = [], 0
while k < len(speech):            # (start_cs, end_cs, is_speech)
    j = k
    while j < len(speech) and speech[j] == speech[k]: j += 1
    runs.append((k, j, bool(speech[k]))); k = j
KEEP = {'max': 0.30, 'phrase': 0.42}
pieces, tmap = [], []             # tmap: list of (old_start_s, new_start_s, length_s)
t_new = 0.0
first = next(r for r in runs if r[2])[0]; last = [r for r in runs if r[2]][-1][1]
for a, b, sp in runs:
    if b <= first or a >= last: continue
    a2, b2 = max(a, first), min(b, last)
    seg = v[a2 * h:b2 * h]
    if not sp and (b2 - a2) / 100 > KEEP['max']:
        n = int(KEEP['max'] * sr); f = int(0.03 * sr)
        seg = np.concatenate([seg[:n // 2], seg[-(n - n // 2):]])
        seg[n // 2 - f:n // 2] *= np.linspace(1, 0, f); seg[n // 2:n // 2 + f] *= np.linspace(0, 1, f)
    tmap.append((a2 / 100, t_new, len(seg) / sr, sp, (b2 - a2) / 100))
    pieces.append(seg); t_new += len(seg) / sr
lead = np.zeros(int(0.15 * sr), np.float32)
vo = np.concatenate([lead] + pieces); OFF = 0.15
DUR_VO = len(vo) / sr

# phrase boundaries: pick len-1 of the original pauses by a DP that fits letters per second
gaps = [(r[0] / 100, r[1] / 100) for r in runs if not r[2] and r[0] > first and r[1] < last and (r[1] - r[0]) >= 25]
def letters(s): return len(re.findall(r'[\u0900-\u097F]', s)) + 3 * s.count('।') + 2 * s.count(',') + 2 * s.count('?')
S = np.array([letters(p['hi']) for p in spec['phrases']], float); n = len(S)
ends = [g[0] for g in gaps] + [last / 100]; starts = [first / 100] + [g[1] for g in gaps]; G = len(gaps)
best = None
for rate in np.linspace(0.8, 1.25, 46):
    kk = (last - first) / 100 / S.sum() * rate
    INF = 1e18; dp = np.full((n, G + 1), INF); bk = np.zeros((n, G + 1), int)
    for j in range(G + 1):
        d = ends[j] - starts[0]; dp[0][j] = ((d - kk * S[0]) / (kk * S[0])) ** 2
    for i in range(1, n):
        for j in range(i, G + 1):
            for a in range(i - 1, j):
                if dp[i - 1][a] >= INF: continue
                d = ends[j] - starts[a + 1]; c = dp[i - 1][a] + ((d - kk * S[i]) / (kk * S[i])) ** 2
                if c < dp[i][j]: dp[i][j] = c; bk[i][j] = a
    if best is None or dp[n - 1][G] < best[0]:
        j = G; path = [j]
        for i in range(n - 1, 0, -1): j = bk[i][j]; path.append(j)
        best = (dp[n - 1][G], path[::-1])
path = best[1]
def new_time(t_old):
    for o, nw, ln, sp, oln in tmap:
        if o <= t_old <= o + oln:
            return OFF + nw + (t_old - o) * (ln / oln if oln else 0)
    return OFF + tmap[-1][1] + tmap[-1][2]
ph = []
for i in range(n):
    a = starts[0] if i == 0 else starts[path[i - 1] + 1]
    b = ends[path[i]]
    ph.append((new_time(a), new_time(b)))
END_CARD = 2.6
_e = np.sqrt(np.convolve(vo ** 2, np.ones(sr // 33) / (sr // 33), 'same'))[::sr // 100]
LOUD = np.clip(_e / (np.percentile(_e, 95) + 1e-9), 0, 1) ** 0.7
def loud_at(t_abs):
    i = int(t_abs * 100)
    return float(LOUD[i]) if 0 <= i < len(LOUD) else 0.0
TOTAL = DUR_VO + 0.5 + END_CARD
print('voice', round(len(v) / sr, 1), 's ->', round(DUR_VO, 1), 's; reel', round(TOTAL, 1), 's')
for p, (a, b) in zip(spec['phrases'], ph): print(f'  {a:5.1f}-{b:5.1f} {p["shot"]} {p["en"][:50]}')

# ---------- shots on the timeline ----------
segs = []
for i, p in enumerate(spec['phrases']):
    a = 0.0 if i == 0 else ph[i][0] - 0.12
    b = ph[i + 1][0] - 0.12 if i + 1 < n else DUR_VO + 0.5
    if segs and segs[-1]['shot'] == p['shot'] and segs[-1]['still'] == bool(p.get('still')): segs[-1]['b'] = b
    else: segs.append({'shot': p['shot'], 'a': a, 'b': b, 'still': bool(p.get('still'))})

def big(path, scale=1.12, flip=False):
    im = Image.open(path).convert('RGB')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    ct = SHOTS.get(os.path.basename(path)[:-4], {}).get('crop_top', 0)
    if ct: im = im.crop((int(im.width * ct / 2), int(im.height * ct), int(im.width * (1 - ct / 2)), im.height))
    r = max(W * scale / im.width, H * scale / im.height)
    return im.resize((int(im.width * r + .5), int(im.height * r + .5)), Image.LANCZOS)

def clip_frames(path, flip=False, ct=0):
    if not os.path.exists(path): return None
    vf = (f'crop=iw*{1 - ct:.3f}:ih*{1 - ct:.3f}:iw*{ct / 2:.3f}:ih*{ct:.3f},' if ct else '') + \
         f'scale={W}:{H}:flags=lanczos' + (',hflip' if flip else '')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return [Image.fromarray(f) for f in fr]

def card_variants(path):
    # the hospital card: our own text drawn ON the paper (tilted like the card), revealed one line at a time
    base = Image.open(path).convert('RGBA'); out = []
    lines = [('TWINS  -  2 BOYS', 32, 80), ('Name 1:  Rohan', 30, 157), ('Name 2:  ______', 30, 219)]
    for n in range(len(lines) + 1):
        layer = Image.new('RGBA', (400, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        for txt, sz, y in lines[:n]:
            d.text((70, y), txt, font=font(sz), fill=(55, 38, 28, 235))
        layer = layer.rotate(13.5, resample=Image.BICUBIC, expand=True)
        im = base.copy(); im.alpha_composite(layer, (392 - layer.width // 2, 640 - layer.height // 2))
        im = im.convert('RGB'); r = max(W * 1.12 / im.width, H * 1.12 / im.height)
        out.append(im.resize((int(im.width * r + .5), int(im.height * r + .5)), Image.LANCZOS))
    return out

cache = {}
for s in segs:
    sh = s['shot']
    if sh not in cache:
        cache[sh] = {'still': big(os.path.join(OUT, 'img', sh + '.png'), flip=sh in FLIP),
                     'clip': clip_frames(clip_for.get(sh, ''), flip=sh in FLIP, ct=SHOTS.get(sh, {}).get('crop_top', 0))}
        if cache[sh]['clip'] and clip_max.get(sh): cache[sh]['clip'] = cache[sh]['clip'][:clip_max[sh]]
        if cache[sh]['clip'] and clip_pp.get(sh):  # forward, back, forward... so a short good stretch fills the shot
            f = cache[sh]['clip']; loop = f + f[-2:0:-1]; out = []
            while len(out) < FPS * clip_pp[sh]: out += loop
            cache[sh]['clip'] = out[:FPS * clip_pp[sh]]

MOVES = ['in', 'left', 'in', 'right', 'up', 'in']
def ken(im, u, kind):
    e = u * u * (3 - 2 * u)
    z = 1.0 + 0.07 * e if kind == 'in' else 1.04
    cw, chh = W * im.width / (W * 1.12) / z, H * im.height / (H * 1.12) / z
    cx, cy = im.width / 2, im.height / 2
    dx = {'left': -1, 'right': 1}.get(kind, 0) * 0.035 * im.width * (e - .5)
    dy = (-0.03 * im.height * (e - .5)) if kind == 'up' else 0
    box = (cx + dx - cw / 2, cy + dy - chh / 2, cx + dx + cw / 2, cy + dy + chh / 2)
    return im.resize((W, H), Image.BILINEAR, box=box)

# ---------- overlays ----------
def font(sz): return ImageFont.truetype(FONT, sz)
F_CAP, F_T1, F_T2 = font(70), font(46), font(34)
RED = set(spec.get('red_words', []))
def outlined(d, xy, txt, f, fill, stroke=7):
    d.text(xy, txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 8, 12))

chunks = []                      # (a, b, text)
for (a, b), p in zip(ph, spec['phrases']):
    words = p['en'].split(); groups = []; cur = []
    for wd in words:
        cur.append(wd)
        if len(cur) == 3 or wd[-1] in ',.?': groups.append(' '.join(cur)); cur = []
    if cur: groups.append(' '.join(cur))
    L = sum(len(g) for g in groups); t = a
    for g in groups:
        d = (b - a) * len(g) / L; chunks.append((t, t + d, g)); t += d

def draw_caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, g in chunks:
        if a <= t < b + 0.05:
            ws = g.split(); widths = [d.textlength(x + ' ', font=F_CAP) for x in ws]
            x = (W - sum(widths)) / 2; y = int(H * 0.70)
            pop = min(1, (t - a) / 0.12)
            for wd, wdt in zip(ws, widths):
                key = re.sub(r'[^a-z]', '', wd.lower())
                col = (235, 52, 64) if key in RED else (255, 255, 255)
                outlined(d, (x, y - 10 * (1 - pop)), wd, F_CAP, col); x += wdt
            break

def draw_title(img):
    d = ImageDraw.Draw(img); t1 = 'Ek bhai zyada'; t2 = 'PART 1'
    x1 = (W - d.textlength(t1, font=F_T1)) / 2; outlined(d, (x1, 120), t1, F_T1, (235, 52, 64), 5)
    x2 = (W - d.textlength(t2, font=F_T2)) / 2; outlined(d, (x2, 178), t2, F_T2, (255, 206, 60), 4)

def card_text(img, u):           # the hospital card insert: our own English text, written on as the shot runs
    d = ImageDraw.Draw(img, 'RGBA'); f1, f2 = font(54), font(46)
    lines = [('TWINS  -  2 BOYS', f1), ('Name 1:  Rohan', f2), ('Name 2:  ____________', f2)]
    y = int(H * 0.40)
    for i, (s, f) in enumerate(lines):
        if u > 0.12 + 0.18 * i:
            d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=(60, 40, 30, 235))
        y += 86

def sweat(img, u, x, y):
    d = ImageDraw.Draw(img, 'RGBA'); yy = y + 160 * (u ** 1.6)
    d.ellipse((x - 14, yy - 6, x + 14, yy + 28), fill=(210, 235, 255, 190), outline=(255, 255, 255, 230), width=3)
    d.polygon([(x - 11, yy + 4), (x, yy - 26), (x + 11, yy + 4)], fill=(210, 235, 255, 190))

NIGHT = {'s07', 's07x', 's08'}
CARD = card_variants(os.path.join(OUT, 'img', 's12.png'))
def frame(t):
    if t >= DUR_VO + 0.5:                                     # end card
        u = (t - DUR_VO - 0.5) / END_CARD
        base = last_img.filter(ImageFilter.GaussianBlur(18)).point(lambda c: int(c * 0.35))
        d = ImageDraw.Draw(base); f1, f2 = font(78), font(150)
        s1, s2 = 'Comment mein likho', 'PART 2'
        sc = min(1, u * 4)
        outlined(d, ((W - d.textlength(s1, font=f1)) / 2, 760), s1, f1, (255, 255, 255), 6)
        if sc > 0.3: outlined(d, ((W - d.textlength(s2, font=f2)) / 2, 880), s2, f2, (235, 52, 64), 9)
        draw_title(base); return base
    s = next(x for x in segs if x['a'] <= t < x['b'] + 1e-6) if t < segs[-1]['b'] else segs[-1]
    u = (t - s['a']) / max(0.01, s['b'] - s['a']); c = cache[s['shot']]
    idx = segs.index(s)
    if s['shot'] in PUP and not s['still']:
        acts = []
        for act in PUP[s['shot']]:
            if 'talk_phrase' in act:
                i, f0, f1 = act['talk_phrase']; pa, pb = ph[i]
                act = dict(act, talk=[[pa + f0 * (pb - pa) - s['a'], pa + f1 * (pb - pa) - s['a']]])
            acts.append(act)
        img = puppet.render(c['still'], acts, t - s['a'], lambda tt: loud_at(tt + s['a']), flip=s['shot'] in FLIP,
                             crop_top=SHOTS.get(s['shot'], {}).get('crop_top', 0))
        cam = next((a['cam'] for a in PUP[s['shot']] if 'cam' in a), None)
        if cam:
            sc = c['still'].width / (768 * (1 - SHOTS.get(s['shot'], {}).get('crop_top', 0)))
            img = img.resize((W, H), Image.LANCZOS, box=puppet.cam_box(cam, t - s['a'], sc, SHOTS.get(s['shot'], {}).get('crop_top', 0)))
        else:
            img = ken(img, u, MOVES[idx % len(MOVES)])
    elif c['clip'] and not s['still']:
        k = int((t - s['a']) * FPS)
        if k < len(c['clip']): img = c['clip'][k].copy()
        else:                                              # hold the last clip frame with a slow push
            lastf = c['clip'][-1]; e = min(1, (k - len(c['clip'])) / (FPS * 3)); z = 1 + 0.04 * e
            img = lastf.resize((W, H), Image.BILINEAR, box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2, W - W * (1 - 1 / z) / 2, H - H * (1 - 1 / z) / 2))
    else:
        img = ken(c['still'], u, MOVES[idx % len(MOVES)])
    if s['shot'] == 's12':
        k = 0 if u < 0.12 else 1 if u < 0.30 else 2 if u < 0.48 else 3
        cimg = puppet.render(CARD[k], PUP['s12'], t - s['a'], lambda tt: 0.0) if 's12' in PUP else CARD[k]
        img = ken(cimg, u, MOVES[idx % len(MOVES)])
    if s['shot'] in ('s02', 's08'): sweat(img, (u * 1.4) % 1, int(W * 0.60), int(H * 0.30))
    if s['shot'] in NIGHT:                                 # moonlight flicker
        f = 0.92 + 0.08 * math.sin(t * 9) * math.sin(t * 2.3)
        img = img.point(lambda c: int(min(255, c * f)))
    if t - s['a'] < 0.10 and idx > 0:                       # quick cut flash
        img = Image.blend(img, Image.new('RGB', (W, H), (0, 0, 0)), 0.5 * (1 - (t - s['a']) / 0.10))
    draw_title(img); draw_caption(img, t)
    return img

# ---------- audio bed: low drone + heartbeat on the tense shots ----------
N = int(TOTAL * sr); tt = np.arange(N) / sr
drone = 0.035 * np.sin(2 * np.pi * 55 * tt) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * tt)) + 0.02 * np.sin(2 * np.pi * 82.4 * tt + 1)
beat = np.zeros(N)
for s in segs:
    if s['shot'] in ('s07', 's08', 's13', 's14', 's15'):
        for bt in np.arange(s['a'], s['b'], 0.85):
            for off, amp in ((0, 0.25), (0.22, 0.15)):
                i0 = int((bt + off) * sr); L = int(0.12 * sr)
                if i0 + L < N: beat[i0:i0 + L] += amp * np.sin(2 * np.pi * 48 * np.arange(L) / sr) * np.exp(-np.arange(L) / (0.03 * sr))
mix = drone + beat; mix[:len(vo)] += vo
mix[int((DUR_VO + 0.5) * sr):] *= 0.6
mix = np.clip(mix / max(1, np.abs(mix).max() / 0.95), -1, 1)
ww = wave.open(os.path.join(B, 'mix.wav'), 'wb'); ww.setnchannels(1); ww.setsampwidth(2); ww.setframerate(sr)
ww.writeframes((mix * 32767).astype('<i2').tobytes()); ww.close()

out = os.path.join(OUT, 'ek-bhai-zyada-part1.mp4')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                      '-i', '-', '-i', os.path.join(B, 'mix.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], stdin=subprocess.PIPE)
last_img = None
for fi in range(int(TOTAL * FPS)):
    t = fi / FPS
    if t < DUR_VO + 0.5:
        img = frame(t); last_img = img
    else:
        img = frame(t)
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
print('wrote', out)
