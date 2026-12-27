"""Sound of the "Saans" test: the recorded Hindi lines placed on the clock, plus room, fan, breath, heart, cracks and the scare, all made in code."""
import os, wave, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 38.4; N = int(SR * DUR); rng = np.random.default_rng(7); T = np.arange(N) / SR
def rd(n):
    w = wave.open(os.path.join(HERE, 'voice', 'out', n + '.wav')); x = np.frombuffer(w.readframes(-1), np.int16) / 32768.; sr = w.getframerate(); return np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
V = {k: rd(k) for k in ('rohan', 'maa')}
# (voice, from, to in the recording, place on the reel's clock)
CUTS = [('rohan', .06, 1.72, .30), ('rohan', 2.06, 2.70, 2.10), ('rohan', 3.20, 4.98, 2.82),
        ('rohan', 5.32, 7.50, 4.80), ('rohan', 7.94, 8.96, 7.12), ('rohan', 9.36, 10.36, 8.36),
        ('rohan', 10.80, 11.70, 9.62), ('rohan', 12.16, 13.44, 10.74),
        ('rohan', 14.00, 15.46, 12.36), ('rohan', 16.04, 16.86, 14.02), ('rohan', 17.36, 18.08, 15.05), ('rohan', 18.24, 19.26, 15.80),
        ('rohan', 28.30, 30.10, 17.05), ('rohan', 30.52, 31.22, 19.25), ('rohan', 31.70, 32.48, 20.10),
        ('rohan', 33.16, 34.86, 21.35), ('rohan', 35.32, 37.04, 23.20),
        ('maa', 0.0, .50, 25.75), ('maa', .84, 2.18, 26.45), ('maa', 2.80, 4.28, 28.05), ('maa', 4.94, 6.10, 29.75)]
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
    y = y[:len(x)]; y = sosfilt(hp(350), y); return y * np.sqrt((x ** 2).mean()) / (np.sqrt((y ** 2).mean()) + 1e-9) * breath + sosfilt(lp(3000), x) * .22
vo = np.zeros(N); vm = np.zeros(N)
for k, a, b, t in CUTS:
    x = V[k][int(a * SR):int(b * SR)].copy(); x *= env(len(x), .012, .05)
    if k == 'maa': put(vm, room(whisper(x), .5, .12, 1800, 2), t, 1.5)
    else: put(vo, room(sosfilt(hp(75), x), .7, .09), t, 1.0)
fx = np.zeros(N); amb = np.zeros(N)
# room tone and a low dread that grows
amb += sosfilt(bp(60, 420), noise(N)) * .012; crick = np.zeros(N)
for t in np.arange(.2, 25, .62): n = int(.18 * SR); q = np.arange(n) / SR; put(crick, np.sin(2 * np.pi * 4300 * q) * (np.sin(2 * np.pi * 34 * q) > 0) * env(n, .02, .06), t + rng.random() * .05, .006)
amb += sosfilt(lp(5000), crick)
dr = np.interp(T, [0, 4.5, 8, 12, 21, 25, 31, 31.3, 33, 38], [.05, .02, .05, .07, .10, .15, .15, .06, .10, 0]); amb += dr * (np.sin(2 * np.pi * 43 * T + 2 * np.sin(2 * np.pi * .13 * T)) * .6 + np.sin(2 * np.pi * 45.7 * T) * .5 + sosfilt(lp(90), noise(N)) * 2.2)
# fan: blades chopping air, slowing after the light goes at 8.0 s; also heard faintly before the first cut
OFF = 8.0; w = np.where(T < OFF, 1.0, np.clip(1 - (T - OFF) / 4.0, 0, 1)); w[T < 4.6] = 0; ph = np.cumsum(2 * np.pi * 420 / 360 * 4 * w) / SR; air = sosfilt(bp(90, 900), noise(N)); fx += air * (.45 + .55 * np.sin(ph) ** 2) * w ** 1.6 * .085 + np.sin(ph * 6) * w ** 2 * .006 + sosfilt(bp(1500, 2600), noise(N)) * (np.sin(ph / 4) > .97) * w * .02
# bulb hum, flicker crackle, switch-off clunk
hum = (np.sign(np.sin(2 * np.pi * 100 * T)) * .4 + np.sin(2 * np.pi * 200 * T)) * ((T > 4.6) & (T < OFF)); fx += sosfilt(bp(90, 1500), hum) * .010
for t in (7.46, 7.55, 7.68, 7.80, 7.93): n = int(.03 * SR); put(fx, sosfilt(hp(1500), noise(n)) * env(n, .001, .025), t, .10)
n = int(.6 * SR); q = np.arange(n) / SR; put(fx, np.sin(2 * np.pi * (70 - 40 * q) * q) * np.exp(-q * 7), OFF, .55); n = int(.02 * SR); put(fx, noise(n) * env(n, .0005, .015), OFF, .25)
# breath of the one under the bed: slow, wet, close to the floor
def breath(d, inn=True, seed=0):
    n = int(d * SR); r = np.random.default_rng(seed); x = r.normal(size=n); u = np.linspace(0, 1, n); e = np.sin(np.pi * u ** (.7 if inn else .5)) ** 1.4; a = sosfilt(bp(380, 1100), x) * 1.0 + sosfilt(bp(1700, 2900), x) * (.55 if inn else .25); rat = 1 + .5 * np.sign(np.sin(2 * np.pi * (23 + 6 * u) * u * d)) * (r.random(n) < .9); return a * e * (.75 + .25 * rat)
bt = [(.9, 0.75, 1), (1.72, .85, 0), (3.95, .62, 1), (9.1, .55, 1), (10.05, .7, 0), (10.75, .72, 1), (11.5, .75, 0), (13.55, .75, 1), (16.75, .7, 0), (18.85, .6, 1), (20.85, .6, 0), (22.75, .55, 1), (24.55, .75, 0), (25.35, .5, 1), (27.4, .7, 0), (29.25, .5, 1), (30.75, .55, 0)]
br = np.zeros(N)
for i, (t, d, k) in enumerate(bt): put(br, breath(d, bool(k), i), t, {True: .30, False: .13}[t in (.9, 1.72, 3.95, 9.1, 10.05, 10.75, 11.5, 22.75, 24.55)])
fx += room(sosfilt(lp(3400), br), .5, .25, 1500, 4)[:N] * np.interp(T, [0, 9, 12, 21, 25, 31], [.6, .8, 1, 1, 1.1, .9])
# heart: his, faster as the air runs out; stops dead when her head starts to turn
t = .35; 
while t < 31.0:
    n = int(.22 * SR); q = np.arange(n) / SR; b = np.sin(2 * np.pi * (58 - 60 * q) * q) * np.exp(-q * 20); g = .16 + .22 * min(1, max(0, (t - 17) / 13)); put(fx, b, t, g); put(fx, b, t + .17, g * .6); t += np.interp(t, [0, 12, 17, 31], [1.05, 1.0, .85, .52])
# cloth as his arm moves; camera going down past the mattress
n = int(.9 * SR); put(fx, sosfilt(bp(900, 5200), noise(n)) * env(n, .2, .5) * (.6 + .4 * np.sin(np.arange(n) / SR * 40)), 17.1, .035); n = int(2.4 * SR); q = np.linspace(0, 1, n); put(fx, sosfilt(lp(140), noise(n)) * np.sin(np.pi * q) ** 2, 22.5, .9)
# whisper lead-in, then dead silence, neck cracks at the jerks, bed creak
def crack(s, g):
    r = np.random.default_rng(s); out = np.zeros(int(.35 * SR))
    for k in range(6): n = int((.004 + .010 * r.random()) * SR); x = r.normal(size=n) * np.exp(-np.linspace(0, 7, n)); f = 700 + 1500 * r.random(); x = sosfilt(bp(f, f * 2.4), np.concatenate([x, np.zeros(1200)])); put(out, x, .012 * k + .05 * r.random() * k, 1.6 - .15 * k)
    return room(out, .6, .22, 3000, s) * g
for t, s, g in ((31.77, 1, 1.0), (31.90, 2, .8), (32.32, 3, 1.1), (32.44, 4, .7), (32.95, 5, .6), (33.12, 6, .8), (33.30, 7, .5)): put(fx, crack(s, g), t)
n = int(1.3 * SR); q = np.arange(n) / SR; f = 210 + 90 * np.sin(q * 5) + 40 * np.sin(q * 23); cr = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * np.cumsum(f / 9) / SR) > .3); put(fx, sosfilt(bp(250, 1800), cr) * env(n, .3, .6), 31.85, .035)
# eyes open: a thin high tone and one deep hit; mouth: a rising breath into the scare; then nothing
n = int(1.6 * SR); q = np.arange(n) / SR; put(fx, np.sin(2 * np.pi * 36 * q) * np.exp(-q * 2.4) + sosfilt(lp(120), noise(n)) * np.exp(-q * 5) * 1.5, 33.94, .75); n = int(1.45 * SR); q = np.arange(n) / SR; u = q / q[-1]
hi = sum(np.sin(2 * np.pi * f * (1 + .012 * np.sin(2 * np.pi * 5.5 * q + k)) * q) for k, f in enumerate((1244, 1318, 1397, 1865, 1976))); put(fx, hi * env(n, .5, .02) * u ** 1.5, 33.94, .045)
n = int(.62 * SR); u = np.linspace(0, 1, n); put(fx, sosfilt(bp(500, 3800), noise(n)) * u ** 2.6, 34.70, .55)
n = int(.80 * SR); q = np.arange(n) / SR; sc = sum(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * q + .03 * np.sin(2 * np.pi * 31 * q + k))) / SR)) for k, f in enumerate((311, 466, 659, 987, 1480, 2217))) / 6; scr = sosfilt(bp(350, 6500), sc + .9 * noise(n)) * env(n, .008, .012); put(fx, scr, 35.02, .62); put(fx, np.sin(2 * np.pi * 48 * q) * env(n, .003, .05), 35.02, .7)
# after the cut to black: ring-out and one last small breath
n = int(1.2 * SR); q = np.arange(n) / SR; put(fx, sosfilt(lp(500), noise(n)) * np.exp(-q * 6), 35.82, .25); put(fx, room(breath(.8, True, 77), .4, .2, 1500, 9), 36.65, .20)
gate = np.interp(T, [31.05, 31.2, 31.6, 31.7], [1, .12, .12, 1]); amb *= gate
sp = np.sqrt(sosfiltfilt(lp(4), vo ** 2 + vm ** 2).clip(0)); duck = 1 - .45 * np.clip(sp / .05, 0, 1); mono = vo * 1.35 + vm * 1.35 + (fx * duck + amb * duck)
wide = sosfilt(hp(300), np.roll(fx + amb, int(.011 * SR))) * .25; L, R_ = mono + wide * duck, mono - wide * duck; x = np.stack([L, R_], 1); x = np.tanh(x * 1.15) / 1.05; x[int(37.9 * SR):] *= np.linspace(1, 0, N - int(37.9 * SR))[:, None]
if __name__ == '__main__':
    p = os.environ.get('OUT', '/home/user/mix.wav'); w_ = wave.open(p, 'w'); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w_.close()
    for a, b in ((0, 5), (5, 10), (10, 17), (17, 25), (25, 31), (31.2, 31.7), (31.7, 34), (34, 35), (35, 35.8), (36.3, 37.8)): s = x[int(a * SR):int(b * SR)]; print(a, b, 'rms dB', round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9), 1), 'peak', round(np.abs(s).max(), 2))
    for a, b, nm in ((4.8, 7, 'rohan'), (26.4, 30.8, 'maa whisper')): i, j = int(a * SR), int(b * SR); v = (vo + vm)[i:j]; o = (fx * duck + amb * duck)[i:j]; print(nm, 'voice over background dB', round(20 * np.log10(np.sqrt((v ** 2).mean()) / np.sqrt((o ** 2).mean())), 1))
