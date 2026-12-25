"""Music and effects for makeover reel 1, all synthesized here (numpy only). Writes mix.wav = voice + effects + music (ducked)."""
import json, os, sys, wave, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 44100; T = json.load(open(H + '/timing.json')); C = json.load(open(H + '/captions.json'))
S0 = {}; t = 0.0
for k, n in T.items(): S0[k] = t; t += n / 30
D = t; N = int(D * SR) + SR // 2; rng = np.random.default_rng(5)
def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.; r = w.getframerate()
    return np.interp(np.arange(int(len(a) * SR / r)) * r / SR, np.arange(len(a)), a)
fx = np.zeros((N, 2)); mu = np.zeros((N, 2))
def put(b, t0, s, g=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i + len(s) <= 0: return
    if i < 0: s = s[-i:]; i = 0
    s = s[:N - i]; b[i:i + len(s), 0] += s * g * min(1, 1 - pan); b[i:i + len(s), 1] += s * g * min(1, 1 + pan)
tt = lambda d: np.arange(int(round(d * SR))) / SR
def filt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); return np.fft.irfft(X, len(x))
def noise(d, lo, hi): x = filt(rng.standard_normal(int(round(d * SR))), lo, hi); return x / np.abs(x).max()
def wood(v=0):
    """A wooden piece landing: a knock with body plus a short click."""
    d = tt(.22); f = 170 * 2 ** (((v * 5) % 7) / 12); b = np.sin(2 * np.pi * f * d * (1 + .25 * np.exp(-d * 60))) * np.exp(-d * 30) + .55 * np.sin(2 * np.pi * f * 2.42 * d) * np.exp(-d * 46) + .3 * np.sin(2 * np.pi * f * 4.1 * d) * np.exp(-d * 80)
    b[:900] += .45 * noise(900 / SR, 900, 7000) * np.exp(-np.arange(900) / 180); return b * .55
def softy():
    d = tt(.28); return (noise(.28, 60, 900) * np.exp(-d * 16) * .8 + np.sin(2 * np.pi * 74 * d) * np.exp(-d * 18)) * .5
def pop():
    d = tt(.12); return np.sin(2 * np.pi * np.cumsum(420 + 900 * np.clip(d / .05, 0, 1)) / SR) * np.exp(-d * 34) * .5
def whoosh(d=.4, lo=300, hi=3200):
    x = noise(d, lo, hi); e = np.sin(np.pi * np.linspace(0, 1, len(x)) ** 1.6) ** 2; return x * e * .5
def bellhit(f=2100, dec=3.2):
    d = tt(1.2); return sum(a * np.sin(2 * np.pi * f * r * d) * np.exp(-d * dec * (1 + .5 * i)) for i, (r, a) in enumerate(((1, 1), (1.51, .5), (2.03, .45), (2.74, .3), (3.76, .18)))) * .28
def thud():
    d = tt(.6); return (np.sin(2 * np.pi * np.cumsum(95 * np.exp(-d * 5) + 38) / SR) * np.exp(-d * 8) + .5 * noise(.6, 80, 2500) * np.exp(-d * 24)) * .95
def steel():
    d = tt(.5); return sum(a * np.sin(2 * np.pi * f * d) * np.exp(-d * k) for f, a, k in ((1830, 1, 14), (3270, .8, 18), (4710, .6, 22), (6420, .4, 30))) * .25
def pluck(f, a=1.0, dec=4.5):
    d = tt(1.0); return a * sum(np.sin(2 * np.pi * f * k * d + .1 * k) / k ** 1.5 * np.exp(-d * dec * (1 + .35 * k)) for k in range(1, 7)) * .30
def piano(f, a=1.0, L=2.4):
    d = tt(L); return a * sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * d) / k ** 1.7 * np.exp(-d * (1.3 + .55 * k)) for k in range(1, 8)) * np.clip(d / .004, 0, 1) * .34
def padn(fs, L, a=.05):
    d = tt(L); e = np.clip(d / .7, 0, 1) * np.clip((L - d) / .7, 0, 1); return a * e * sum(np.sin(2 * np.pi * f * d) + .6 * np.sin(2 * np.pi * f * 1.004 * d + 1) + .25 * np.sin(4 * np.pi * f * d) for f in fs)
m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
def cue(shot, i, end=False): return [c for c in C if c[3] == shot][i][1 if end else 0]
f30 = 1 / 30
# ---------------- effects
for i in range(4): put(fx, .35 + i * .7, wood(3)[:3000] * np.exp(-np.arange(3000) / 500), .10)      # a clock in the dark
put(fx, S0['s02'] - .18, whoosh(.45), .30)
for k, s in enumerate(('s03a', 's03b', 's03c', 's03d')): put(fx, S0[s] - .02, pop(), .55, (-.4, -.4, .4, 0)[k])
c = cue('s04a', 1, True) - 2 * f30; put(fx, c, thud(), .95)
for i, (a, g) in enumerate(((.0, .8), (.13, .6), (.24, .45), (.33, .32), (.40, .24), (.46, .16), (.51, .11))): put(fx, c + .05 + a, steel(), g * .7, -.2 - i * .06)
b0 = cue('s04b', 1)
for i in range(16): put(fx, b0 - .1 + i * .095, whoosh(.32, 250, 2600 + 120 * (i % 5)), .24, -.4 + .8 * (i % 3) / 2)
for s in ('s05', 's06', 's07', 's08', 's11'):
    put(fx, S0[s] - .12, whoosh(.3), .16)
    last = -9
    for j, (k, f) in enumerate(json.load(open(f'{H}/cues/{s}.json'))):
        tm = S0[s] + f * f30
        if k == 'pop' and tm - last < .05: continue
        last = tm; put(fx, tm, wood(j) if k == 'wood' else softy() if k == 'soft' else pop(), .62 if k != 'pop' else .30, (-.25, 0, .25)[j % 3])
put(fx, cue('s05', 2) + .06, whoosh(.35, 900, 6000), .30)
b = cue('s06', 2)
for i in range(6): put(fx, b + .46 + .40 + i * .16, bellhit(), .34 * (1 - i * .10), -.2)
tb = cue('s07', 2); put(fx, tb + .27, wood(5), .7); bd = cue('s07', 3); put(fx, bd - .07, wood(2), .5); put(fx, bd + .02, whoosh(.36), .4); put(fx, bd + .34, thud(), .5); put(fx, bd + .34, softy(), .7)
a = cue('s08', 1)
for i in range(4): put(fx, a + i * .2, whoosh(.2, 200, 1500), .22, -.2 + i * .1); put(fx, a + .19 + i * .2, wood(6), .28)
b = cue('s08', 2); put(fx, b + .05, whoosh(.45, 150, 1300), .5); put(fx, b + .53, wood(1), .6); put(fx, cue('s08', 3) - .1, pop(), .5)
for i in range(5): put(fx, S0['s09a'] + .1 + i * .13, pop(), .22, -.5 + i * .25)
c = cue('s10b', 1, True) - 7 * f30
d = tt(.62); put(fx, c - .32, (noise(.62, 40, 420) * .8 + .3 * noise(.62, 600, 3000)) * np.sin(np.pi * np.linspace(0, 1, len(d))) ** .7, .75); put(fx, c, thud(), .9); put(fx, c + .01, wood(0), .8)
for i in range(7): put(fx, c - 34 / 30 + i * .1, wood(4), .22)
for i in range(9): put(fx, c + .15 + i * .07, wood(i)[:2500] * np.exp(-np.arange(2500) / 400), .10, .3)
put(fx, cue('s11', 2) - .02, bellhit(1400, 2.2), .22); put(fx, cue('s11', 2) + .08, bellhit(2100, 2.2), .18)
L = T['s12'] / 30; d = tt(L); cr = noise(L, 3800, 5200) * (np.sin(2 * np.pi * 17 * d) > .2) * (np.sin(2 * np.pi * 1.6 * d) > -.2); put(fx, S0['s12'], filt(cr, 2500, 7000) * np.clip(d / .5, 0, 1) * np.clip((L - d) / .5, 0, 1), .045)
k = cue('s13', 1) - 4 * f30; put(fx, k - .02, pop(), .6); put(fx, k, whoosh(.3), .25)
rg = lambda i: S0['s13'] + 9 / 30 + i * .52
for i in range(4): put(fx, S0['s13'] + .1 + i * .31, sum(np.sin(2 * np.pi * np.cumsum(np.full(3500, f) * (1 + .12 * np.sin(np.arange(3500) / 220))) / SR) for f in (3300 + 400 * (i % 2),)) * np.hanning(3500), .05, .5)   # a bird outside
# ---------------- music (one tune in D: sad and slow, then building, then tender)
CH = [(50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 55, 59), (45, 52, 57, 61)]
def quiet(t0, t1, ch, a=.8, step=.42):
    t = t0; i = 0
    while t < t1 - .1: q = ch[(i // 8) % len(ch)]; put(mu, t, pluck(m2f(q[(0, 2, 1, 3, 2, 1, 3, 2)[i % 8]] + 12), a * (.8 if i % 2 else 1), 5), .55, (-.3, .3)[i % 2]); t += step; i += 1
def groove(t0, t1, bpm=112, a=1.0):
    e = 60 / bpm / 2; i = 0; t = t0
    while t < t1 - .05:
        q = CH[(i // 8) % 4]; put(mu, t, pluck(m2f(q[(0, 2, 3, 1, 2, 3, 1, 2)[i % 8]] + 12), a * (1.15 if i % 4 == 0 else .75), 5), .60, (-.35, .35)[i % 2])
        if i % 8 in (0, 3): put(mu, t, pluck(m2f(q[0] - 12), a * 1.1, 3), .75)
        if i % 4 == 0: dd = tt(.2); put(mu, t, np.sin(2 * np.pi * np.cumsum(110 * np.exp(-dd * 30) + 46) / SR) * np.exp(-dd * 14), .42 * a)
        if i % 4 == 2: put(mu, t, noise(.12, 1500, 6000) * np.exp(-tt(.12) * 40), .15 * a)
        put(mu, t, noise(.05, 5000, 12000) * np.exp(-tt(.05) * 70), (.05 if i % 2 else .03) * a); t += e; i += 1
put(mu, 0, padn([m2f(x) for x in (47, 54, 62)], S0['s02'] + .6), .8)
for i, x in enumerate((74, 71, 69, 66)): put(mu, .12 + i * .62, piano(m2f(x), .7), .55)
quiet(S0['s02'], S0['s04a'], [CH[1], CH[2]], .9, .28)
put(mu, S0['s04a'], padn([m2f(x) for x in (47, 50, 53)], T['s04a'] / 30 + .2), .9)
put(mu, S0['s04b'], padn([m2f(x) for x in (45, 52, 57)], T['s04b'] / 30 + .3), .8)
d = tt(1.1); put(mu, S0['s05'] - 1.1, noise(1.1, 800, 6000) * np.linspace(0, 1, len(d)) ** 3, .16)
groove(S0['s05'], S0['s09a'] + T['s09a'] / 30 - .05)
put(mu, S0['s09b'], padn([m2f(x) for x in (50, 57, 61)], (T['s09b'] + T['s09c']) / 30 + .3), .75)
for i, x in enumerate((74, 73, 69)): put(mu, S0['s09c'] + .1 + i * .85, piano(m2f(x), .8), .55)
quiet(S0['s10a'], S0['s10b'], [CH[2], CH[3]], .9, .26); d = tt(1.3); put(mu, c - 1.35, noise(1.3, 600, 6000) * np.linspace(0, 1, len(d)) ** 3, .20)
groove(c + .05, S0['s12'] - .12, 112, 1.05)
put(mu, S0['s12'], padn([m2f(x) for x in (50, 57, 62, 66)], T['s12'] / 30 + .5), .9)
for i, x in enumerate((78, 74, 76, 73, 74, 69, 74)): put(mu, S0['s12'] + .15 + i * .66, piano(m2f(x), .85), .55)
for i, x in enumerate((66, 69)): put(mu, S0['s13'] + .2 + i * .5, pluck(m2f(x + 12), .8), .6)
groove(k + .02, S0['s14'] + 1.9, 104, .9); put(mu, S0['s14'] + 1.9, padn([m2f(x) for x in (50, 57, 62, 66)], D - S0['s14'] - 1.9), .9)
for i, x in enumerate((74, 78, 81, 78, 74, 86)): put(mu, S0['s14'] + 2.1 + i * .55, piano(m2f(x), .75), .5)
# ---------------- room, ducking, level
def verb(x, L=1.3, a=.16):
    ir = rng.standard_normal(int(L * SR)) * np.exp(-np.arange(int(L * SR)) / SR * 5.5); ir[:300] = 0; n = len(x) + len(ir); w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n))[:len(x)]; return x + a * w * np.abs(x).max() / (np.abs(w).max() + 1e-9)
mu = np.stack([verb(mu[:, 0], 1.8, .30), verb(mu[:, 1], 1.8, .30)], 1); fx = np.stack([verb(fx[:, 0]), verb(fx[:, 1])], 1)
vo = np.zeros(N); v = rd(H + '/voice/voice.wav'); vo[:min(N, len(v))] = v[:N]; vo = filt(vo, 70, 13000); vo = np.tanh(vo * 2.1) / 2.1 * 1.9
e = np.abs(vo); w = int(.12 * SR); e = np.convolve(e, np.ones(w) / w, 'same'); duck = 1 - .62 * np.clip(e / .05, 0, 1); w = int(.10 * SR); duck = np.convolve(duck, np.ones(w) / w, 'same')
mu *= .56 / max(1e-6, np.abs(mu).max()) * duck[:, None] * 1.0; fx *= .62 / np.abs(fx).max() * (.55 + .45 * duck)[:, None]
out = mu + fx + (vo * .80)[:, None]; end = int(D * SR); out = out[:end]; out[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; out = np.tanh(out * 1.05) * .94
w = wave.open(H + '/mix_raw.wav', 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); sp = e[:end] > .02; print('voice', round(r(vo[:end][sp] * .8), 1), 'music under voice', round(r(mu[:end][sp]), 1), 'fx under voice', round(r(fx[:end][sp]), 1), 'dB', round(D, 2), 's')
