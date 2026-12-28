"""Sound of the "Chappal" reel: the recorded Hindi lines placed on the clock, plus room, fan, breath, heart, cracks and the scare, all made in code."""
import os, wave, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; END = 65.8; DUR = END + .4; N = int(SR * DUR); rng = np.random.default_rng(7); T = np.arange(N) / SR
def rd(n):
    w = wave.open(os.path.join(HERE, 'voice', 'out', n + '.wav')); x = np.frombuffer(w.readframes(-1), np.int16) / 32768.; sr = w.getframerate(); return np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
from cuts import CUTS
V = {k: rd(k) for k in ('tara', 'tara2', 'golu2')}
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
def rate(x, r): n = int(len(x) / r); return np.interp(np.arange(n) * r, np.arange(len(x)), x)
def deeper(x, semi):
    """Lower the voice without slowing it: overlap-add at a new pitch."""
    r = 2 ** (semi / 12); y = rate(x, r); n = 2400; h = n // 4; w = np.hanning(n); L_ = len(x); out = np.zeros(L_ + n); k = 0
    while k * h < L_: i = int(k * h * (len(y) - n) / max(1, L_)); i = max(0, min(len(y) - n, i)); out[k * h:k * h + n] += y[i:i + n] * w * .5; k += 1
    return out[:L_]
for k, a, b, t in CUTS:
    x = V[{'golu': 'golu2', 'ear': 'tara'}.get(k, k)][int(a * SR):int(b * SR)].copy(); x *= env(len(x), .012, .05); x *= .11 / (np.sqrt((x ** 2).mean()) + 1e-9) * min(1.6, max(.7, .11 / .11))
    if k == 'golu': put(vm, room(rate(x, 1.09), .5, .12, 3600, 2), t, 1.05)
    elif k == 'ear':
        d = deeper(x, -5); d = d * .11 / (np.sqrt((d ** 2).mean()) + 1e-9); put(ve, whisper(x), t, .80); put(ve, room(d, .5, .14, 1800, 3)[:len(d) + SR // 3], t + .012, .62 if t < 60 else .34); put(ve, x * .55 if t < 60 else x * .25, t, 1)
    else: put(vo, room(sosfilt(hp(75), x), .6, .07), t, 1.0)
fx = np.zeros(N); amb = np.zeros(N); tri = lambda *p: np.interp(T, p[0::2], p[1::2])
night = tri(0, 1, 45.95, 1, 46.0, 0, 60.15, 0, 60.25, 1, 62.95, 1, 63.0, 0, 66, 0); day = tri(0, 0, 46.38, 0, 46.5, 1, 54.0, 1, 54.15, .25, 58.0, .25, 58.15, 0, 66, 0)
amb += sosfilt(bp(60, 420), noise(N)) * .012 * (night + .8 * day); crick = np.zeros(N)
for t in np.arange(.2, 62.6, .62):
    if 42 < t < 60.4 or 8.9 < t < 10 or 24.2 < t < 26.4: continue
    n = int(.18 * SR); q = np.arange(n) / SR; put(crick, np.sin(2 * np.pi * 4300 * q) * (np.sin(2 * np.pi * 34 * q) > 0) * env(n, .02, .06), t + rng.random() * .05, .006)
amb += sosfilt(lp(5000), crick)
r3 = np.random.default_rng(12)                                                           # morning: sparrows outside the window, a far crow
for t in np.sort(r3.uniform(46.5, 53.8, 26)):
    f0 = r3.uniform(3300, 4800); n = int(r3.uniform(.05, .11) * SR); q = np.arange(n) / SR; put(amb, room(np.sin(2 * np.pi * (f0 * q + r3.uniform(-9000, 9000) * q * q)) * env(n, .008, .03), .4, .25, 6000, 5), t, r3.uniform(.010, .026))
dr = tri(0, .10, 3.3, .05, 6.4, .07, 9.3, .13, 9.45, .05, 15, .10, 18.6, .16, 19, .05, 22, .06, 24.5, .10, 27, .12, 28.8, .10, 30.5, .15, 36.2, .17, 38, .10, 41.4, .16, 43.4, .10, 45.9, .20, 46, 0, 50.9, .01, 53.9, .10, 54.1, .14, 57.8, .20, 60.1, .24, 60.2, .06, 62.9, .13, 63, .02, 63.6, 0, 66, 0)
amb += dr * (np.sin(2 * np.pi * 43 * T + 2 * np.sin(2 * np.pi * .13 * T)) * .6 + np.sin(2 * np.pi * 45.7 * T) * .5 + sosfilt(lp(90), noise(N)) * 2.2)
def breath(d, inn=True, seed=0):
    n = int(d * SR); r = np.random.default_rng(seed); x = r.normal(size=n); u = np.linspace(0, 1, n); e = np.sin(np.pi * u ** (.7 if inn else .5)) ** 1.4; a = sosfilt(bp(380, 1100), x) * 1.0 + sosfilt(bp(1700, 2900), x) * (.55 if inn else .25); rat = 1 + .5 * np.sign(np.sin(2 * np.pi * (23 + 6 * u) * u * d)) * (r.random(n) < .9); return a * e * (.75 + .25 * rat)
def gasp(d, seed, bright=1.0):
    """A clean human breath in through the mouth."""
    n = int(d * SR); r = np.random.default_rng(seed); x = r.normal(size=n); u = np.linspace(0, 1, n); e = np.minimum(1, u / .22) ** 1.6 * np.clip((1 - u) / .16, 0, 1) ** .8 * (.55 + .45 * u); return (sosfilt(bp(500, 1300), x) + sosfilt(bp(1400, 2400), x) * .9 * bright + sosfilt(bp(3200, 6500), x) * .35 * bright) * e
def heart(a, b, p0, p1, g0, g1):
    t = a
    while t < b: u = (t - a) / (b - a); n = int(.22 * SR); q = np.arange(n) / SR; x = np.sin(2 * np.pi * (58 - 60 * q) * q) * np.exp(-q * 20); g = g0 + (g1 - g0) * u; put(fx, x, t, g); put(fx, x, t + .17, g * .6); t += p0 + (p1 - p0) * u
def rustle(t, d, g, s=40): n = int(d * SR); put(fx, sosfilt(bp(900, 5200), noise(n)) * env(n, d * .25, d * .5) * (.6 + .4 * np.sin(np.arange(n) / SR * s)), t, g)
def creak(t, d, f0, g): n = int(d * SR); q = np.arange(n) / SR; f = f0 + 90 * np.sin(q * 5) + 40 * np.sin(q * 23); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * np.cumsum(f / 9) / SR) > .3); put(fx, sosfilt(bp(250, 1800), x) * env(n, d * .25, d * .45), t, g)
def hit(t, g, f=36, d=1.6): n = int(d * SR); q = np.arange(n) / SR; put(fx, np.sin(2 * np.pi * f * q) * np.exp(-q * 2.4) + sosfilt(lp(120), noise(n)) * np.exp(-q * 5) * 1.5, t, g)
def high(t, d, g, fs=(1244, 1318, 1397, 1865, 1976), sw=1.5): n = int(d * SR); q = np.arange(n) / SR; u = q / q[-1]; put(fx, sum(np.sin(2 * np.pi * f * (1 + .012 * np.sin(2 * np.pi * 5.5 * q + k)) * q) for k, f in enumerate(fs)) * env(n, min(.5, d * .4), .03) * u ** sw, t, g)
def rush(t, d, g): n = int(d * SR); u = np.linspace(0, 1, n); put(fx, sosfilt(bp(500, 3800), noise(n)) * u ** 2.6, t, g)
def scream(t, d, g, base=1.0): n = int(d * SR); q = np.arange(n) / SR; sc = sum(np.sign(np.sin(2 * np.pi * np.cumsum(f * base * (1 + .5 * q + .03 * np.sin(2 * np.pi * 31 * q + k))) / SR)) for k, f in enumerate((311, 466, 659, 987, 1480, 2217))) / 6; put(fx, sosfilt(bp(350, 6500), sc + .9 * noise(n)) * env(n, .008, .012), t, g); put(fx, np.sin(2 * np.pi * 48 * q) * env(n, .003, .05), t, g * 1.1)
def thap(t, g=1.0, s=0, small=False):
    """A rubber slipper coming down on a stone floor: heel, then the flat slap of the sole, then the strap."""
    r = np.random.default_rng(100 + s); k = 1.35 if small else 1; out = np.zeros(int(.30 * SR)); n = int(.09 * SR); q = np.arange(n) / SR; put(out, np.sin(2 * np.pi * (150 * k - 500 * q) * q) * np.exp(-q * 48), 0, .55); m = int(.030 * SR); put(out, sosfilt(bp(420 * k, 2600 * k), r.normal(size=m)) * np.exp(-np.arange(m) / SR * 170), .045, 1.15); m = int(.05 * SR); put(out, sosfilt(bp(180, 900), r.normal(size=m)) * np.exp(-np.arange(m) / SR * 90), .046, .9); put(fx, room(out, .55, .24, 3200, 20 + s), t, g * .62)
def scrape(t, d, g): n = int(d * SR); u = np.linspace(0, 1, n); x = noise(n); put(fx, room((sosfilt(bp(500, 2400), x) + sosfilt(bp(120, 420), x) * 1.2) * np.sin(np.pi * u) ** .7 * (.65 + .35 * np.sin(np.arange(n) / SR * 2 * np.pi * (26 + 14 * u))), .4, .16, 2600, 9), t, g)
def rubber(t, d, g): n = int(d * SR); q = np.arange(n) / SR; f = 190 + 160 * q / d + 18 * np.sin(q * 60); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); put(fx, room(sosfilt(bp(260, 1500), x) * env(n, d * .4, d * .3), .3, .14, 2600, 11), t, g)
# 1: they turn by themselves; 3: a foot goes in, then a step
for a, b in ((.45, .72), (.95, 1.35), (1.65, 2.38)): scrape(a, b - a, .050)
for a, b in ((60.70, 60.95), (61.2, 61.6), (61.85, 62.5)): scrape(a, b - a, .055)
hit(.0, .55, 40, 1.0); high(1.6, 1.7, .012, (988, 1047, 1976), 1.6)
rubber(7.15, .32, .030); rubber(7.95, .32, .030); put(fx, sosfilt(lp(300), noise(int(.2 * SR))) * env(int(.2 * SR), .01, .15), 7.52, .5); put(fx, sosfilt(lp(300), noise(int(.2 * SR))) * env(int(.2 * SR), .01, .15), 8.32, .5)
thap(9.40, 1.0, 1); thap(12.12, .9, 2); thap(14.48, 1.1, 3); hit(14.48, .45, 42, .9); thap(17.88, .9, 4); thap(18.66, 1.15, 5); hit(18.68, .6, 38, 1.0)
# the kundi, then something tries the door once
n = int(.19 * SR); q = np.arange(n) / SR; put(fx, room(sosfilt(bp(1400, 6500), noise(n)) * (.6 + .4 * np.sin(2 * np.pi * 70 * q)) * env(n, .03, .02), .4, .2, 5000, 12), 20.71, .10)
for dt, g in ((0, 1), (.035, .5)):
    n = int(.35 * SR); q = np.arange(n) / SR; put(fx, room(sum(np.sin(2 * np.pi * f * q) * np.exp(-q * d_) for f, d_ in ((1870, 26), (2930, 34), (4210, 40), (760, 30))) * .3 + sosfilt(bp(200, 1200), noise(n)) * np.exp(-q * 60), .5, .2, 4500, 13), 20.905 + dt, .32 * g)
for t, g in ((21.97, .8),): n = int(.4 * SR); q = np.arange(n) / SR; put(fx, room(np.sin(2 * np.pi * (75 - 60 * q) * q) * np.exp(-q * 14) + sosfilt(bp(90, 700), noise(n)) * np.exp(-q * 30) * .7, .8, .3, 1500, 14), t, g)
for i, t in enumerate((22.5, 23.0, 23.5, 24.0)): n = int(.05 * SR); q = np.arange(n) / SR; put(fx, room(sosfilt(bp(1800, 6000), noise(n)) * np.exp(-q * 160) + np.sin(2 * np.pi * (2300 if i % 2 else 1900) * q) * np.exp(-q * 120) * .5, .3, .2, 4000, 3), t, .30)
thap(24.45, .75, 6); thap(24.90, .85, 7); thap(26.02, 1.0, 8); put(fx, room(gasp(.34, 21), .4, .12, 3000, 5), 24.66, .30)
for t, g in ((26.86, .5), (27.13, .5), (28.40, .45), (28.62, .4)): n = int(.12 * SR); q = np.arange(n) / SR; put(fx, room(np.sin(2 * np.pi * 88 * q) * np.exp(-q * 34) + sosfilt(lp(500), noise(n)) * np.exp(-q * 45) * .8, .6, .3, 900, 15), t, g)
hit(30.55, .55, 40, 1.2); high(30.55, 1.4, .018)
for i, t in enumerate((33.48, 34.03, 35.60, 36.13)): thap(t, (.85, .85, .95, 1.0)[i], 9 + i, True)
rustle(36.45, .8, .035); thap(37.30, .35, 14, True); thap(37.36, .30, 15, True); scrape(37.45, .9, .035); rustle(38.7, .8, .025)
thap(40.60, 1.0, 16, True); thap(41.30, 1.15, 17, True)
# it sits down on the bed
creak(43.50, .75, 170, .075); rustle(43.5, .7, .05, 13); creak(44.62, .6, 215, .065); rustle(44.6, .5, .05, 17); put(fx, room(breath(.75, True, 31), .4, .22, 1700, 4), 45.12, .62); hit(43.55, .5, 36, 1.2)
heart(3.6, 9.2, 1.05, .9, .10, .15); heart(15.4, 18.6, .9, .7, .16, .26); heart(24.7, 36.3, .8, .56, .18, .30); heart(39.9, 45.9, .56, .36, .28, .50)
# morning, then the feet
hit(54.12, .95, 34, 1.8); high(54.15, 3.6, .020, (988, 1047, 1976, 2093), 1.4); rush(53.75, .36, .16)
hit(58.12, .9, 38, 1.4); high(58.12, 2.05, .045, (1244, 1318, 1397, 1865, 1976), 1.3); rush(62.55, .45, .35)
put(fx, room(breath(.5, True, 41), .3, .1, 2200, 4), 60.28, .30)
scream(63.0, .50, .58, 1.06); hit(63.0, .95, 44, .6); n = int(1.2 * SR); q = np.arange(n) / SR; put(fx, sosfilt(lp(500), noise(n)) * np.exp(-q * 6), 63.52, .22); thap(64.55, .8, 18); thap(65.10, .95, 19)
cut = tri(45.93, 1, 45.98, 0, 46.36, 0, 46.40, 1); fx *= cut; amb *= tri(62.9, 1, 63.0, .3, 63.5, .3, 63.6, 1)
sp = np.sqrt(sosfiltfilt(lp(4), vo ** 2 + vm ** 2 + ve ** 2).clip(0)); duck = 1 - .45 * np.clip(sp / .05, 0, 1); mono = vo * 1.35 + vm * 1.35 + (fx * duck + amb * duck)
wide = sosfilt(hp(300), np.roll(fx + amb, int(.011 * SR))) * .25; L, R_ = mono + wide * duck + ve * 1.15, mono - wide * duck + ve * 1.35; x = np.stack([L, R_], 1); x = np.tanh(x * 1.1) / 1.32; x[int((END - .1) * SR):] *= np.linspace(1, 0, N - int((END - .1) * SR))[:, None]
if __name__ == '__main__':
    p = os.environ.get('OUT', '/home/user/mix.wav'); w_ = wave.open(p, 'w'); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w_.close()
    for a, b in [(k, k + 5) for k in range(0, 65, 5)] + [(63, 63.5), (45.98, 46.36)]: q = x[int(a * SR):int(b * SR)]; print(a, b, 'rms dB', round(20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9), 1), 'peak', round(np.abs(q).max(), 2))
    bnd = lambda z: sosfilt(bp(300, 4000), z); sv, so = bnd(vo + vm + ve), bnd(fx * duck + amb * duck)
    for k, a, b, t in CUTS: i, j = int(t * SR), int((t + b - a) * SR); print(k, t, round(t + b - a, 2), 'speech band, voice over background dB', round(20 * np.log10(np.sqrt((sv[i:j] ** 2).mean()) / np.sqrt((so[i:j] ** 2).mean())), 1))
