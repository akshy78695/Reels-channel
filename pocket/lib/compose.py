"""Put a Pocket Tales reel together: pictures + voice -> 1080x1920 mp4 at 24 fps.

usage: python compose.py REEL_DIR IMG_DIR VOICE_DIR MODELS_DIR OUT_DIR
Every shot is a clean picture that moves without an AI video model, so faces can't change shape:
  - faces are found automatically (YuNet), then blink, the speaker's mouth opens with the voice's loudness and
    heads turn a little (illustrated/puppet.py),
  - the camera pushes in or drifts with depth (MiDaS small), so near things move more than far things.
Captions are 2 to 4 words at a time, low on the screen; the hook is on screen and spoken from frame 1.
"""
import json, math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'illustrated'))
import puppet

REEL, IMG, VOICE, MODELS, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True); FR = os.path.join(OUT, 'frames'); os.makedirs(FR, exist_ok=True)
W, H, FPS = 1080, 1920, 24
spec = json.load(open(os.path.join(REEL, 'reel.json')))
tim = json.load(open(os.path.join(VOICE, 'timing.json')))
SHOT = {s['id']: s for s in spec['shots']}
FONT = os.path.join(ROOT, 'auto', 'assets', 'fonts', 'Poppins-Bold.ttf')
F = lambda s: ImageFont.truetype(FONT, s)
COL = {'pink': (255, 150, 200), 'cyan': (120, 220, 255), 'yellow': (255, 222, 70), 'green': (140, 235, 140),
       'orange': (255, 170, 80), 'white': (255, 255, 255), 'red': (255, 110, 100)}
report = {'warnings': [], 'shots': {}}

# ---------- timeline ----------
lines = tim['lines']
last_end = lines[-1]['end']
END_AT = last_end + 0.30
DUR = round(END_AT + spec.get('end_secs', 3.4), 3)
segs = []                                     # [shot, t0, t1]
for L in lines:
    if segs and segs[-1][0] == L['shot']: continue
    t0 = 0.0 if not segs else max(segs[-1][1] + 0.4, L['start'] - 0.10)
    if segs: segs[-1][2] = t0
    segs.append([L['shot'], t0, None])
segs[-1][2] = DUR

# ---------- voice loudness (for mouths) ----------
w = wave.open(os.path.join(VOICE, 'voice.wav')); sr = w.getframerate()
v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.; w.close()
hop = sr // 100
env = np.sqrt(np.convolve(v ** 2, np.ones(hop * 3) / (hop * 3), 'same'))[::hop]
env = env / (np.percentile(env[env > 0.01], 90) if (env > 0.01).any() else 1)
def loud_abs(t):
    i = int(t * 100)
    return float(np.clip(env[i] * 1.05, 0, 1)) if 0 <= i < len(env) else 0.0

# ---------- per-shot prep: picture, depth, faces, puppet actions ----------
det = cv2.FaceDetectorYN.create(os.path.join(MODELS, 'yunet.onnx'), '', (320, 320), 0.6, 0.3, 50)
mid = cv2.dnn.readNet(os.path.join(MODELS, 'midas_small.onnx'))
BW = int(round(768 * H / 1344))               # 1097: picture enlarged to the frame's height
rng = np.random.default_rng(11)
PREP = {}

def depth_of(rgb):
    x = cv2.resize(rgb.astype(np.float32) / 255, (256, 256), interpolation=cv2.INTER_CUBIC)
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    mid.setInput(x); d = mid.forward()[0]
    d = cv2.resize(d.squeeze(), (BW, H), interpolation=cv2.INTER_CUBIC); d = (d - d.min()) / (np.ptp(d) + 1e-6)
    return cv2.GaussianBlur(d, (0, 0), 6).astype(np.float32)

CAMS = [(1.04, 1.12, 0, -18), (1.13, 1.05, 14, 10), (1.05, 1.11, -16, 0), (1.06, 1.10, 18, -12)]
for k, (sid, t0, t1) in enumerate(segs):
    if sid in PREP: 
        continue
    p = os.path.join(IMG, sid + '.png')
    if not os.path.exists(p):                 # a missing picture: borrow the nearest one that exists
        alt = [s for s in SHOT if os.path.exists(os.path.join(IMG, s + '.png'))]
        report['warnings'].append(f'{sid}: picture missing, used {alt[0] if alt else "none"}'); p = os.path.join(IMG, alt[0] + '.png')
    src = cv2.imread(p)[:, :, ::-1]
    sh, sw = src.shape[:2]
    if (sw, sh) != (768, 1344): src = cv2.resize(src, (768, 1344), interpolation=cv2.INTER_AREA)
    det.setInputSize((768, 1344)); _, faces = det.detect(np.ascontiguousarray(src[:, :, ::-1]))
    faces = [] if faces is None else [[float(x) for x in f] for f in faces if f[2] >= 45]
    faces.sort(key=lambda f: f[0] + f[2] / 2)
    who = SHOT[sid].get('who', [])
    if len(faces) == len(who): fmap = list(zip(who, faces))
    elif len(who) == 1 and faces: fmap = [(who[0], max(faces, key=lambda f: f[2] * f[3]))]
    elif faces: fmap = [((who[0] if (f[0] + f[2] / 2) < 384 else who[-1]) if who else None, f) for f in faces]
    else: fmap = []
    PREP[sid] = {'big': Image.fromarray(src).resize((BW, H), Image.LANCZOS), 'depth': depth_of(src), 'fmap': fmap}
    report['shots'][sid] = {'faces': len(faces), 'mapped': [c for c, _ in fmap], 'who': who}
    if who and not faces: report['warnings'].append(f'{sid}: no face found, no blinks or mouth')

def acts_for(sid, t0, t1):
    out = []
    my_lines = [L for L in lines if L['shot'] == sid and t0 - 0.2 <= L['start'] < t1]
    for j, (char, f) in enumerate(PREP[sid]['fmap']):
        x, y, fw, fh = f[:4]; rex, rey, lex, ley, nx, ny, mrx, mry, mlx, mly = f[4:14]
        ed = max(8.0, abs(lex - rex))
        n_bl = max(1, int((t1 - t0) / 2.6)); times = sorted(float(v) for v in rng.uniform(0.3, max(0.6, t1 - t0 - 0.3), n_bl))
        for ex, ey in ((rex, rey), (lex, ley)):
            out.append({'blink': [ex, ey, ed * 0.26, ed * 0.17], 'at': times})
        talk = [[L['start'] - t0, L['end'] - t0 + 0.05] for L in my_lines if L['who'] == char]
        if talk:
            mx, my = (mrx + mlx) / 2, (mry + mly) / 2
            out.append({'mouth': [mx, my + fh * 0.015, max(6.0, abs(mlx - mrx) * 0.40), fh * 0.085], 'talk': talk})
        amp = 1.6 if talk else 0.9; per = 3.2 + 0.7 * j
        out.append({'warp': {'cx': x + fw / 2, 'cy': y + fh * 0.42, 'rx': fw * 0.95, 'ry': fh * 0.98},
                    'pivot': [x + fw / 2, y + fh * 1.15], 'rot': [['sin', amp, per, j * 1.3]], 'dy': [['sin', 1.2, 2.6, j]]})
    return out

ACTS = {}
for k, (sid, t0, t1) in enumerate(segs): ACTS[k] = acts_for(sid, t0, t1)

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def shot_frame(k, t):
    sid, t0, t1 = segs[k]; P = PREP[sid]; tl = t - t0
    img = puppet.render(P['big'], ACTS[k], tl, lambda tt: loud_abs(tt + t0)) if ACTS[k] else P['big']
    arr = np.asarray(img).astype(np.float32)
    z0, z1, px, py = CAMS[k % len(CAMS)]; u = ease(tl / max(0.5, t1 - t0)); z = z0 + (z1 - z0) * u
    if k == 0 and tl < 1.2: z = z0 + 0.05 * ease(tl / 1.2) + (z1 - z0 - 0.05) * u   # the first second always moves
    ox, oy = px * (2 * u - 1), py * (2 * u - 1)
    bx = BW / 2 + (XX - W / 2) / z; by = H / 2 + (YY - H / 2) / z
    d = cv2.remap(P['depth'], bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    mx = bx - ox * (d - 0.4); my = by - oy * (d - 0.4)
    return cv2.remap(arr, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- text ----------
def fit(text, size, maxw):
    f = F(size)
    while f.getlength(text) > maxw and size > 30: size -= 4; f = F(size)
    return f

def wrap(text, font, maxw):
    out, cur = [], ''
    for wd in text.split():
        tr = (cur + ' ' + wd).strip()
        if font.getlength(tr) <= maxw: cur = tr
        else: out.append(cur); cur = wd
    out.append(cur); return [o for o in out if o]

def norm(x): return ''.join(ch for ch in x.lower() if ch.isalnum())

def chunks_of(L):
    orig = L['text'].split()
    ws = L['words'] or []
    timed = []
    if ws:   # give each word of the script its spoken time (Kokoro splits and drops punctuation its own way)
        j = 0
        for o in orig:
            want, got, a, b = norm(o), '', None, None
            while j < len(ws) and len(got) < len(want):
                got += norm(ws[j][0]); a = ws[j][1] if a is None else a; b = ws[j][2]; j += 1
            if a is None: a = b = timed[-1][2] if timed else L['start']
            timed.append([o, a, b])
    else:    # no word times: spread the words over the line by length
        tot = sum(len(x) for x in orig); t = L['start']
        for x in orig:
            d = (L['end'] - L['start']) * len(x) / tot; timed.append([x, t, t + d]); t += d
    out, cur = [], []
    for k, wd in enumerate(timed):
        cur.append(wd)
        txt = ' '.join(c[0] for c in cur); left = len(timed) - k - 1
        if (wd[0][-1:] in '.?!,' or len(cur) >= 4 or len(txt) >= 17) and left != 1:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return [[' '.join(x[0] for x in c), c[0][1], c[-1][2]] for c in out]

CAPS = []
for L in lines:
    cs = chunks_of(L)
    for j, (txt, a, b) in enumerate(cs):
        nxt = cs[j + 1][1] if j + 1 < len(cs) else L['end'] + 0.25
        CAPS.append((a - 0.05, nxt - 0.02, txt.upper(), L['who']))

def stroke(d, xy, text, font, fill, sw=7, anchor='mm', alpha=255):
    d.text(xy, text, font=font, fill=fill + (alpha,), stroke_width=sw, stroke_fill=(0, 0, 0, alpha), anchor=anchor)

OVER = [(lines[o['line']]['start'] - 0.05, lines[o['line']]['start'] + 1.6, o['text']) for o in spec.get('overlays', [])]
HOOK_END = min(3.2, lines[1]['end'] if len(lines) > 1 else 3.2)

def draw_text(fr, t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    stroke(d, (W / 2, 120), 'POCKET TALES', F(34), (235, 235, 245), 4, alpha=200)
    if t < HOOK_END and spec.get('hook'):
        pop = 0.85 + 0.15 * ease(t / 0.18)
        for i, s in enumerate(spec['hook']):
            f = fit(s, int(96 * pop), 960)
            stroke(d, (W / 2, 290 + i * 112), s, f, COL['white'] if i == 0 else COL['yellow'], 9)
    for a, b, s in OVER:
        if a <= t < b:
            pop = 0.8 + 0.2 * ease((t - a) / 0.15); stroke(d, (W / 2, 330), s, fit(s, int(110 * pop), 960), COL['yellow'], 10)
    if t < END_AT:
        for a, b, s, who in CAPS:
            if a <= t < b:
                c = spec['cast'].get(who, {})
                stroke(d, (W / 2, 1392), c.get('name', who.upper()), F(42), COL.get(c.get('color', 'yellow')), 5)
                stroke(d, (W / 2, 1478), s, fit(s, 76, 900), COL['white'], 8)
                break
    else:
        u = ease((t - END_AT) / 0.35)
        dim = Image.new('RGBA', (W, H), (0, 0, 0, int(150 * u))); fr.alpha_composite(dim)
        e = spec['end']; f = F(80); ls = wrap(e['share'], f, 900); y0 = 760 - (len(ls) - 1) * 50
        for i, s in enumerate(ls): stroke(d, (W / 2, y0 + i * 100), s, f, COL['yellow'], 9, alpha=int(255 * u))
        q = wrap(e['question'], F(58), 900)
        for i, s in enumerate(q): stroke(d, (W / 2, y0 + len(ls) * 100 + 60 + i * 72), s, F(58), COL['white'], 7, alpha=int(255 * u))
        stroke(d, (W / 2, 1330), 'FOLLOW @POCKET.TALES.SHORTS', F(44), (235, 235, 245), 5, alpha=int(255 * u))
    fr.alpha_composite(lay); return fr

def seg_at(t):
    for k, (_, a, b) in enumerate(segs):
        if a <= t < b: return k
    return len(segs) - 1

def frame(i):
    t = i / FPS; k = seg_at(t)
    a = shot_frame(k, t)
    if k > 0 and t - segs[k][1] < 0.125:        # 3-frame mix from the last shot
        u = (t - segs[k][1]) / 0.125; a = shot_frame(k - 1, t) * (1 - u) + a * u
    fr = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    fr = draw_text(fr, t).convert('RGB')
    fr.save(os.path.join(FR, f'{i:05d}.jpg'), quality=93)
    return i

if __name__ == '__main__':
    N = int(DUR * FPS)
    with Pool(os.cpu_count()) as p:
        for j, _ in enumerate(p.imap_unordered(frame, range(N), chunksize=6)):
            if j % 120 == 0: print('frames', j, '/', N, flush=True)
    cuts = {'cuts': [a for _, a, _ in segs[1:]], 'stops': [o[0] for o in OVER if o[2].startswith('WAIT')], 'end': END_AT}
    json.dump(cuts, open(os.path.join(OUT, 'cuts.json'), 'w'))
    subprocess.run([sys.executable, os.path.join(HERE, 'music.py'), os.path.join(VOICE, 'timing.json'),
                    os.path.join(OUT, 'cuts.json'), os.path.join(OUT, 'music.wav'), str(DUR), spec.get('music', 'comedy')], check=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(FR, '%05d.jpg'),
                    '-i', os.path.join(VOICE, 'voice.wav'), '-i', os.path.join(OUT, 'music.wav'), '-filter_complex',
                    '[1:a]aresample=48000,adelay=0|0,apad[v];[2:a]volume=0.20[m];[v][m]amix=inputs=2:duration=shortest:normalize=0,'
                    'loudnorm=I=-14:TP=-1.5:LRA=11[a]', '-map', '0:v', '-map', '[a]', '-t', str(DUR),
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', os.path.join(OUT, 'reel.mp4')], check=True)
    # cover and contact sheet (one frame from the middle of each shot, plus the end card)
    ts = [(a + b) / 2 for _, a, b in segs[:-1]] + [segs[-1][1] + 0.6, DUR - 0.5]
    ims = [Image.open(os.path.join(FR, f'{min(N - 1, int(x * FPS)):05d}.jpg')).resize((270, 480)) for x in ts]
    cols = 6; rows = (len(ims) + cols - 1) // cols; sh = Image.new('RGB', (270 * cols, 480 * rows))
    for j, im in enumerate(ims): sh.paste(im, ((j % cols) * 270, (j // cols) * 480))
    sh.save(os.path.join(OUT, 'sheet.jpg'), quality=88)
    Image.open(os.path.join(FR, f'{int(0.9 * FPS):05d}.jpg')).save(os.path.join(OUT, 'cover.jpg'), quality=92)
    report.update({'dur': DUR, 'segments': [[s, round(a, 2), round(b, 2)] for s, a, b in segs]})
    json.dump(report, open(os.path.join(OUT, 'report.json'), 'w'), indent=1)
    print('reel', DUR, 's', report['warnings'])
