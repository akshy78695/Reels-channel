"""Sound of the "Saans" reel: the recorded Hindi lines placed on the clock, plus room, fan, breath, heart, cracks and the scare, all made in code."""
import os, wave, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; END = 67.6; DUR = END + .4; N = int(SR * DUR); rng = np.random.default_rng(7); T = np.arange(N) / SR
def rd(n):
    w = wave.open(os.path.join(HERE, 'voice', 'out', n + '.wav')); x = np.frombuffer(w.readframes(-1), np.int16) / 32768.; sr = w.getframerate(); return np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
V = {k: rd(k) for k in ('rohan', 'maa')}
# (voice, from, to in the recording, place on the reel's clock)
CUTS = [('rohan', .06, 1.72, .30), ('rohan', 2.06, 2.70, 2.10), ('rohan', 3.20, 4.98, 2.82),
        ('rohan', 5.32, 7.50, 4.80), ('rohan', 7.94, 8.96, 7.12), ('rohan', 9.36, 10.36, 8.36),
        ('rohan', 10.80, 11.70, 9.62), ('rohan', 12.16, 13.44, 10.74),
        ('rohan', 14.00, 15.46, 12.36), ('rohan', 16.04, 16.86, 14.02), ('rohan', 17.36, 18.08, 15.05), ('rohan', 18.24, 19.26, 15.80),
        ('rohan', 19.86, 20.76, 17.02), ('rohan', 21.08, 21.62, 17.92), ('rohan', 22.24, 23.28, 19.22),
        ('rohan', 23.82, 25.06, 20.58), ('rohan', 25.64, 26.62, 22.05), ('rohan', 27.06, 27.88, 23.32),
        ('rohan', 28.30, 30.10, 24.50), ('rohan', 30.52, 31.22, 26.70), ('rohan', 31.70, 32.48, 27.50),
        ('rohan', 33.16, 34.86, 28.75), ('rohan', 35.32, 37.04, 30.60),
        ('maa', 0.0, .50, 33.15), ('maa', .84, 2.18, 33.85), ('maa', 2.80, 4.28, 35.45), ('maa', 4.94, 6.10, 37.15),
        ('rohan', 37.48, 38.62, 42.60), ('rohan', 39.02, 40.34, 44.00), ('rohan', 41.04, 41.54, 45.72),
        ('rohan', 42.00, 43.94, 47.02), ('rohan', 44.54, 45.36, 50.24),
        ('phone', 6.90, 7.82, 55.50), ('phone', 8.08, 9.54, 56.50), ('phone', 9.62, 10.60, 58.02),
        ('rohan', 45.96, 46.52, 59.35), ('rohan', 47.22, 48.44, 60.20),
        ('ear', 11.28, 11.80, 62.45), ('ear', 12.06, 13.15, 63.05)]
bp = lambda a, b, o=2: butter(o, [a, b], 'band', fs=SR, output='sos'); lp = lambda a, o=2: butter(o, a, 'low', fs=SR, output='sos'); hp = lambda a, o=2: butter(o, a, 'high', fs=SR, output='sos')
noise = lambda n: rng.normal(size=n)
def env(n, a, r): e = np.ones(n); a, r = int(a * SR), int(r * SR); e[:a] = np.linspace(0, 1, a) ** 1.5; e[-r:] *= np.linspace(1, 0, r) ** 1.5; return e
def put(b, x, t, g=1.0): i = int(t * SR); j = min(len(b), i + len(x)); b[i:j] += x[:j - i] * g
def room(x, secs=.9, wet=.16, dark=2600, seed=1):
    r = np.random.default_rng(seed); n = int(secs * SR); ir = r.normal(size=n) * np.exp(-np.arange(n) / SR * 6.5 / secs); ir = sosfilt(lp(dark), ir); ir /= np.sqrt((ir ** 2).sum()); return np.concatenate([x, np.zeros(n)]) + wet * np.concatenate([fftconvolve(x, ir), np.zeros(1)])
def whisper(x, breath=.8):
    """Turn a spoken line into a whisper: keep the mouth's shape, replace the voice's buzz with air."""
    n = 1200; h = n // 2; w = np.hanning(n); y = np.zeros(len(x) + n); o = 44; pre = lfilter([1, -.95], 1, x)
    for i in range(0, len(x) - n, h):
        f = pre[i:i + n] * w; e = np.sqrt((f ** 2).mean())
        if e < 2e-4: continue
        r = np.correlate(f, f, 'full')[n - 1:n + o]; r[0] *= 1.0008; a = np.zeros(o + 1); a[0] = 1; er = r[0]
        for k in range(1, o + 1): g = -(a[:k] @ r[k:0:-1]) / er; a[1:k + 1] += g * a[:k][::-1]; er *= 1 - g * g
        ex = rng.normal(size=n); z = lfilter([1], a, ex) * w; z *= e / (np.sqrt((z ** 2).mean()) + 1e-9); y[i:i + n] += z
    y = y[:len(x)]; y = sosfilt(hp(350), y); return y * np.sqrt((x ** 2).mean()) / (np.sqrt((y ** 2).mean()) + 1e-9) * breath + sosfilt(lp(3000), x) * .34
vo = np.zeros(N); vm = np.zeros(N); ve = np.zeros(N)
for k, a, b, t in CUTS:
    x = V['rohan' if k == 'rohan' else 'maa'][int(a * SR):int(b * SR)].copy(); x *= env(len(x), .012, .05)
    if k == 'maa': put(vm, room(whisper(x), .5, .12, 1800, 2), t, 1.5)
    elif k == 'ear': put(ve, whisper(x), t, 1.7)                                    # no room at all: right at the ear
    elif k == 'phone': y = sosfilt(bp(420, 3100, 3), x); y = np.tanh(y * 5) / 5; put(vm, room(y, .35, .10, 3000, 6), t, 1.7)
    else: put(vo, room(sosfilt(hp(75), x), .7, .09), t, 1.0)
fx = np.zeros(N); amb = np.zeros(N); tri = lambda *p: np.interp(T, p[0::2], p[1::2])
# room tone, crickets, and a low dread that grows
amb += sosfilt(bp(60, 420), noise(N)) * .012; crick = np.zeros(N)
for t in np.arange(.2, 60, .62):
    if 32.6 < t < 53.3: continue
    n = int(.18 * SR); q = np.arange(n) / SR; put(crick, np.sin(2 * np.pi * 4300 * q) * (np.sin(2 * np.pi * 34 * q) > 0) * env(n, .02, .06), t + rng.random() * .05, .006)
amb += sosfilt(lp(5000), crick)
dr = tri(0, .05, 4.5, .02, 8, .05, 12, .06, 18, .03, 20, .08, 28, .11, 32.4, .15, 38.4, .15, 38.7, .05, 40.5, .10, 42.5, .08, 46.5, .17, 49.6, .12, 51, .16, 52.85, .22, 52.95, 0, 58.5, .01, 61.6, .14, 61.9, .02, 64.7, .03, 65.4, 0, 68, 0); amb += dr * (np.sin(2 * np.pi * 43 * T + 2 * np.sin(2 * np.pi * .13 * T)) * .6 + np.sin(2 * np.pi * 45.7 * T) * .5 + sosfilt(lp(90), noise(N)) * 2.2)
# power: fan and bulb. on 4.6-8.0 (the rule), 12.1-18.3 (that night), 53.0-61.78 (after)
OFFS = (8.0, 18.3, 61.78); w = np.zeros(N)
for a, b, up, k in ((4.6, 8.0, 0, 1), (12.1, 18.3, 0, .75), (53.0, 61.78, 2.5, .7)): on = (T >= a) & (T < b); w += on * (np.clip((T - a) / up, 0, 1) if up else 1) * k + (T >= b) * np.clip(1 - (T - b) / (4.0 if b < 60 else 1.2), 0, 1) * k
ph = np.cumsum(2 * np.pi * 420 / 360 * 4 * w) / SR; air = sosfilt(bp(90, 900), noise(N)); fx += air * (.45 + .55 * np.sin(ph) ** 2) * w ** 1.6 * .085 + np.sin(ph * 6) * w ** 2 * .006 + sosfilt(bp(1500, 2600), noise(N)) * (np.sin(ph / 4) > .97) * w * .02
hum = (np.sign(np.sin(2 * np.pi * 100 * T)) * .4 + np.sin(2 * np.pi * 200 * T)) * (((T > 4.6) & (T < 8)) | ((T > 12.1) & (T < 18.3)) | ((T > 53.3) & (T < 61.78))); fx += sosfilt(bp(90, 1500), hum) * .010
for t in (7.46, 7.55, 7.68, 7.80, 7.93, 17.93, 18.04, 18.16, 18.25, 53.02, 53.10, 53.21, 53.30, 61.42, 61.52, 61.60, 61.71): n = int(.03 * SR); put(fx, sosfilt(hp(1500), noise(n)) * env(n, .001, .025), t, .10)
for t in OFFS + (53.0,): n = int(.6 * SR); q = np.arange(n) / SR; put(fx, np.sin(2 * np.pi * (70 - 40 * q) * q) * np.exp(-q * 7), t, .55); n = int(.02 * SR); put(fx, noise(n) * env(n, .0005, .015), t, .25)
# the clock, very close, stopping with the light
for i, t in enumerate((16.80, 17.30, 17.80)): n = int(.05 * SR); q = np.arange(n) / SR; put(fx, room(sosfilt(bp(1800, 6000), noise(n)) * np.exp(-q * 160) + np.sin(2 * np.pi * (2300 if i % 2 else 1900) * q) * np.exp(-q * 120) * .5, .3, .2, 4000, 3), t, .34)
def breath(d, inn=True, seed=0):
    n = int(d * SR); r = np.random.default_rng(seed); x = r.normal(size=n); u = np.linspace(0, 1, n); e = np.sin(np.pi * u ** (.7 if inn else .5)) ** 1.4; a = sosfilt(bp(380, 1100), x) * 1.0 + sosfilt(bp(1700, 2900), x) * (.55 if inn else .25); rat = 1 + .5 * np.sign(np.sin(2 * np.pi * (23 + 6 * u) * u * d)) * (r.random(n) < .9); return a * e * (.75 + .25 * rat)
def gasp(d, seed, bright=1.0):
    """A clean human breath in through the mouth."""
    n = int(d * SR); r = np.random.default_rng(seed); x = r.normal(size=n); u = np.linspace(0, 1, n); e = np.minimum(1, u / .22) ** 1.6 * np.clip((1 - u) / .16, 0, 1) ** .8 * (.55 + .45 * u); return (sosfilt(bp(500, 1300), x) + sosfilt(bp(1400, 2400), x) * .9 * bright + sosfilt(bp(3200, 6500), x) * .35 * bright) * e
# the one under the bed: slow, wet, close to the floor
bt = [(.9, 0.75, 1), (1.72, .85, 0), (3.95, .62, 1), (9.1, .55, 1), (10.05, .7, 0), (10.75, .72, 1), (11.5, .75, 0), (13.55, .75, 1), (20.05, .55, 1), (21.55, .5, 0), (22.85, .5, 1), (24.15, .5, 0), (26.25, .55, 1), (28.2, .6, 0), (30.15, .5, 1), (31.95, .75, 0), (32.75, .5, 1), (34.8, .7, 0), (36.65, .5, 1), (38.15, .55, 0)]
br = np.zeros(N)
for i, (t, d, k) in enumerate(bt): put(br, breath(d, bool(k), i), t, {True: .30, False: .13}[t in (.9, 1.72, 3.95, 9.1, 10.05, 30.15, 31.95)])
sp = np.sqrt(sosfiltfilt(lp(4), vo ** 2 + vm ** 2 + ve ** 2).clip(0)); fx += (1 - .70 * np.clip(sp / .04, 0, 1)) * room(sosfilt(lp(3400), br), .5, .25, 1500, 4)[:N] * tri(0, .6, 9, .8, 12, 1, 28, 1, 32, 1.1, 38, .9)
put(fx, room(gasp(.42, 21), .4, .12, 3000, 5), 18.86, .42)                             # he fills his chest at three
put(fx, room(gasp(.82, 22, .8), .6, .28, 2400, 6), 48.92, .85); put(fx, room(breath(.5, False, 23), .5, .2, 1800, 7), 49.62, .16)      # Maa, on purpose
for t, d, g in ((53.45, .34, .26), (54.0, .34, .20), (54.75, .36, .13), (59.0, .30, .12)): put(fx, room(gasp(d, int(t * 10), .7), .4, .12, 2600, 8), t, g)     # he can breathe again
put(fx, room(breath(.5, True, 31), .5, .3, 1500, 4), 61.30, .34)                       # and from below, once more
# heart: his. faster as the air runs out; stops when her head starts to turn
def heart(a, b, p0, p1, g0, g1):
    t = a
    while t < b: u = (t - a) / (b - a); n = int(.22 * SR); q = np.arange(n) / SR; x = np.sin(2 * np.pi * (58 - 60 * q) * q) * np.exp(-q * 20); g = g0 + (g1 - g0) * u; put(fx, x, t, g); put(fx, x, t + .17, g * .6); t += p0 + (p1 - p0) * u
heart(.35, 11.9, 1.05, 1.0, .16, .16); heart(18.95, 38.3, .95, .54, .18, .38); heart(42.7, 49.9, .56, .37, .30, .50); heart(59.3, 61.7, .8, .6, .16, .3); heart(62.1, 64.6, .62, .5, .26, .34)
# cloth: he turns to her, his arm goes over, the camera goes down past the mattress
def rustle(t, d, g, s=40): n = int(d * SR); put(fx, sosfilt(bp(900, 5200), noise(n)) * env(n, d * .25, d * .5) * (.6 + .4 * np.sin(np.arange(n) / SR * s)), t, g)
rustle(13.4, 1.2, .022, 23); rustle(22.9, 1.1, .035); rustle(24.6, .9, .030); rustle(5.4, 1.0, .010, 17)
n = int(2.4 * SR); q = np.linspace(0, 1, n); put(fx, sosfilt(lp(140), noise(n)) * np.sin(np.pi * q) ** 2, 29.9, .9)
def crack(s, g):
    r = np.random.default_rng(s); out = np.zeros(int(.35 * SR))
    for k in range(6): n = int((.004 + .010 * r.random()) * SR); x = r.normal(size=n) * np.exp(-np.linspace(0, 7, n)); f = 700 + 1500 * r.random(); x = sosfilt(bp(f, f * 2.4), np.concatenate([x, np.zeros(1200)])); put(out, x, .012 * k + .05 * r.random() * k, 1.6 - .15 * k)
    return room(out, .6, .22, 3000, s) * g
for t, s, g in ((39.17, 1, 1.0), (39.30, 2, .8), (39.72, 3, 1.1), (39.84, 4, .7), (40.35, 5, .6), (40.52, 6, .8), (40.70, 7, .5), (45.75, 8, .5), (46.30, 9, .4), (49.96, 10, 1.2), (50.04, 11, .7), (51.85, 12, .7), (52.05, 13, .9)): put(fx, crack(s, g), t)
def creak(t, d, f0, g): n = int(d * SR); q = np.arange(n) / SR; f = f0 + 90 * np.sin(q * 5) + 40 * np.sin(q * 23); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * np.cumsum(f / 9) / SR) > .3); put(fx, sosfilt(bp(250, 1800), x) * env(n, d * .25, d * .45), t, g)
creak(39.25, 1.3, 210, .035); creak(42.5, 1.5, 170, .045); creak(44.6, 1.0, 230, .030); creak(50.55, .6, 260, .07); creak(12.3, .9, 190, .018)
def hit(t, g, f=36, d=1.6): n = int(d * SR); q = np.arange(n) / SR; put(fx, np.sin(2 * np.pi * f * q) * np.exp(-q * 2.4) + sosfilt(lp(120), noise(n)) * np.exp(-q * 5) * 1.5, t, g)
def high(t, d, g, fs=(1244, 1318, 1397, 1865, 1976), sw=1.5): n = int(d * SR); q = np.arange(n) / SR; u = q / q[-1]; put(fx, sum(np.sin(2 * np.pi * f * (1 + .012 * np.sin(2 * np.pi * 5.5 * q + k)) * q) for k, f in enumerate(fs)) * env(n, min(.5, d * .4), .03) * u ** sw, t, g)
def rush(t, d, g): n = int(d * SR); u = np.linspace(0, 1, n); put(fx, sosfilt(bp(500, 3800), noise(n)) * u ** 2.6, t, g)
def scream(t, d, g, base=1.0): n = int(d * SR); q = np.arange(n) / SR; sc = sum(np.sign(np.sin(2 * np.pi * np.cumsum(f * base * (1 + .5 * q + .03 * np.sin(2 * np.pi * 31 * q + k))) / SR)) for k, f in enumerate((311, 466, 659, 987, 1480, 2217))) / 6; put(fx, sosfilt(bp(350, 6500), sc + .9 * noise(n)) * env(n, .008, .012), t, g); put(fx, np.sin(2 * np.pi * 48 * q) * env(n, .003, .05), t, g * 1.1)
# her eyes open; she comes down to his mouth; she hears Maa; the drop at the edge of the bed
hit(41.33, .75); high(41.33, 1.0, .040); high(43.0, 4.0, .022, (988, 1047, 1976, 2093), 2.2); hit(49.97, .8, 40); rush(50.52, .30, .22)
hit(51.30, 1.0, 34, 1.2); scream(51.30, .30, .34, .8); rustle(51.22, .5, .10, 11); high(51.9, 1.0, .055, (1397, 1480, 1976, 2093, 2794), 1.8); rush(52.35, .55, .60)
# the phone: buzz on the wooden stool and a small tune, then the call
for t0, t1 in ((54.2, 55.15), (55.5 - .0, 55.5)):
    if t1 - t0 < .1: continue
    n = int((t1 - t0) * SR); q = np.arange(n) / SR; put(fx, sosfilt(bp(120, 1400), np.sign(np.sin(2 * np.pi * 152 * q)) * (1 + .4 * np.sin(2 * np.pi * 19 * q)) + .3 * noise(n)) * env(n, .02, .04), t0, .085)
for i, (f, dt) in enumerate(((784, 0), (988, .14), (1175, .28), (988, .42), (1319, .56), (1175, .74))): n = int(.4 * SR); q = np.arange(n) / SR; put(fx, room((np.sin(2 * np.pi * f * q) + .35 * np.sin(2 * np.pi * f * 3.98 * q) * np.exp(-q * 20)) * np.exp(-q * 8), .4, .12, 4000, 5), 54.22 + dt, .13)
n = int(.012 * SR); put(fx, noise(n) * env(n, .001, .008), 55.32, .22); fx += sosfilt(bp(600, 3000), noise(N)) * ((T > 55.35) & (T < 58.95)) * .0045
for t in (58.98, ): n = int(.16 * SR); q = np.arange(n) / SR; put(fx, np.sin(2 * np.pi * 425 * q) * env(n, .01, .02), t, .05)
# dark again: nothing but his heart and the whisper; he breathes in; it was waiting
put(fx, gasp(.40, 41, 1.0), 64.28, .70); scream(64.74, .57, .80, 1.12); hit(64.74, .9, 44, .6)
n = int(1.2 * SR); q = np.arange(n) / SR; put(fx, sosfilt(lp(500), noise(n)) * np.exp(-q * 6), 65.32, .25); put(fx, room(breath(.8, True, 77), .4, .2, 1500, 9), 66.35, .20)
gate = tri(38.45, 1, 38.6, .12, 39.0, .12, 39.1, 1, 61.95, 1, 62.05, .25, 64.6, .25, 64.7, 1); amb *= gate
cut = tri(52.86, 1, 52.90, 0, 52.99, 0, 53.0, 1, 65.29, 1, 65.31, 1); fx *= cut
sp = np.sqrt(sosfiltfilt(lp(4), vo ** 2 + vm ** 2 + ve ** 2).clip(0)); duck = 1 - .45 * np.clip(sp / .05, 0, 1); mono = vo * 1.35 + vm * 1.35 + (fx * duck + amb * duck)
wide = sosfilt(hp(300), np.roll(fx + amb, int(.011 * SR))) * .25; L, R_ = mono + wide * duck + ve * .45, mono - wide * duck + ve * 1.5; x = np.stack([L, R_], 1); x = np.tanh(x * 1.1) / 1.32; x[int((END - .1) * SR):] *= np.linspace(1, 0, N - int((END - .1) * SR))[:, None]
if __name__ == '__main__':
    p = os.environ.get('OUT', '/home/user/mix.wav'); w_ = wave.open(p, 'w'); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w_.close()
    for a, b in [(k, k + 5) for k in range(0, 65, 5)] + [(51.3, 51.6), (62, 62.4), (64.75, 65.3), (65.6, 67.5)]: q = x[int(a * SR):int(b * SR)]; print(a, b, 'rms dB', round(20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9), 1), 'peak', round(np.abs(q).max(), 2))
    bnd = lambda z: sosfilt(bp(300, 4000), z); sv, so = bnd(vo + vm + ve), bnd(fx * duck + amb * duck)
    for k, a, b, t in CUTS: i, j = int(t * SR), int((t + b - a) * SR); print(k, t, round(t + b - a, 2), 'speech band, voice over background dB', round(20 * np.log10(np.sqrt((sv[i:j] ** 2).mean()) / np.sqrt((so[i:j] ** 2).mean())), 1))
