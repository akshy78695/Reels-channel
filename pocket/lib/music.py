"""A light comedy bed and small sounds, made from scratch (no samples, nothing to license).
usage: python music.py TIMING_JSON CUTS_JSON OUT_WAV DUR [comedy|soft]"""
import json, sys, wave
import numpy as np
SR = 48000
tim, cuts, out, DUR = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3], float(sys.argv[4])
MODE = sys.argv[5] if len(sys.argv) > 5 else 'comedy'
n = int(SR * DUR); t = np.arange(n) / SR
mix, sfx = np.zeros(n), np.zeros(n)
note = lambda m: 440 * 2 ** ((m - 69) / 12)
bpm = 112; beat = 60 / bpm
prog = [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]]       # C Am F G
rng = np.random.default_rng(3)


def tone(t0, f, d, amp, dec, kind='pluck'):
    i0 = int(t0 * SR); m = int(d * SR)
    if i0 >= n: return
    m = min(m, n - i0); tt = np.arange(m) / SR
    if kind == 'pluck':
        y = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 18)
    else:   # marimba-ish
        y = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 3.9 * f * tt) * np.exp(-tt * 30)
    mix[i0:i0 + m] += amp * y * np.exp(-tt * dec) * np.minimum(1, tt / 0.004)


if MODE == 'soft':    # slow warm piano-like chords for kind or emotional stories
    beat = 60 / 72; nb = int(DUR / beat) + 1
    soft = [[48, 55, 64, 67], [45, 52, 60, 64], [41, 48, 57, 60], [43, 50, 59, 62]]
    for b in range(nb):
        c = soft[(b // 4) % 4]; t0 = b * beat
        if b % 4 == 0: tone(t0, note(c[0] - 12), beat * 4, 0.10, 0.8)
        tone(t0, note(c[1 + b % 3] + 12), beat * 2, 0.06, 1.6, 'mar')
else:
    nb = int(DUR / beat) + 1
    for b in range(nb):
        c = prog[(b // 4) % 4]; t0 = b * beat
        tone(t0, note(c[0] - 12 + (7 if b % 2 else 0)), beat * 0.9, 0.16, 7)          # walking bass, root-fifth
        if b % 2 == 0:
            for k, m in enumerate(c): tone(t0 + 0.012 * k, note(m + 12), beat * 1.8, 0.035, 5, 'mar')
        if b % 4 == 3: tone(t0 + beat / 2, note(c[2] + 24), beat, 0.05, 9, 'mar')
    for b in range(nb * 2):   # light shaker on off-beats
        if b % 2:
            i0 = int(b * beat / 2 * SR); m = int(0.05 * SR)
            if i0 + m < n: sfx[i0:i0 + m] += 0.02 * rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 60)


def whoosh(t0, amp=0.05, d=0.28):
    i0 = int(max(0, t0) * SR); m = min(int(d * SR), n - i0)
    if m <= 0: return
    x = np.convolve(rng.standard_normal(m), np.ones(24) / 24, 'same')
    sfx[i0:i0 + m] += amp * 4 * x * np.sin(np.linspace(0, np.pi, m))


def ding(t0, f=1760, amp=0.10):
    i0 = int(t0 * SR); m = min(int(0.9 * SR), n - i0)
    if m <= 0: return
    tt = np.arange(m) / SR
    sfx[i0:i0 + m] += amp * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 6)) * np.exp(-tt * 4)


duck = np.ones(n)
for c in cuts.get('cuts', []): whoosh(c - 0.1)
for s in cuts.get('stops', []):       # music stops for a beat before a twist ("WAIT...")
    a, b = int(s * SR), int((s + 0.7) * SR); duck[a:b] = 0.0
    duck[b:b + int(.25 * SR)] = np.linspace(0, 1, len(duck[b:b + int(.25 * SR)]))
    ding(s + 0.02, 1320, 0.07)
if cuts.get('end'): ding(cuts['end'], 1760, 0.09)
duck = np.convolve(duck, np.ones(480) / 480, 'same')
y = mix * duck + sfx
y = y / max(1e-6, np.abs(y).max()) * 0.6
fade = int(1.0 * SR); y[-fade:] *= np.linspace(1, 0, fade)
w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
print('music', DUR)
