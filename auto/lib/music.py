"""Free synthesized music and sound effects (numpy only, no samples, no licences).

A reel either ships its own sfx.py with
    make(timing, sfx) -> numpy array (mono or N x 2), 44.1 kHz, as long as timing['total']
where `sfx` is an instance of Kit below, or it names a mood in reel.json ("music": "thriller" | "warm" |
"curious" | "wonder") and gets a default bed with hits on every cut.
"""
import numpy as np

SR = 44100


class Kit:
    def __init__(self, total, seed=11):
        self.D = total; self.N = int(SR * total); self.t = np.arange(self.N) / SR
        self.rng = np.random.default_rng(seed)

    def zeros(self):
        return np.zeros(self.N)

    def env(self, t0, t1, fi=0.5, fo=0.5):
        t = self.t
        return np.clip((t - t0) / max(fi, 1e-4), 0, 1) * np.clip((t1 - t) / max(fo, 1e-4), 0, 1)

    def lp(self, x, k):
        c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
        return np.pad(y, (0, len(x) - len(y)))

    def bp(self, x, f, q=8.0):
        X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
        X *= np.exp(-((fr - f) / (f / q)) ** 2)
        return np.fft.irfft(X, len(x))

    def hit(self, t0, fs, dec, amp, att=0.002):
        d = self.t - t0; m = d >= 0; s = np.zeros(self.N)
        for i, f in enumerate(fs):
            s[m] += np.sin(2 * np.pi * f * d[m]) / (1 + i * 0.3)
        s[m] *= np.exp(-d[m] * dec) * np.clip(d[m] / att, 0, 1)
        return amp * s / len(fs)

    def noise_burst(self, t0, dur, amp, k=4, f=None):
        n = self.rng.standard_normal(self.N)
        n = self.bp(n, f, 3) if f else self.lp(n, k)
        e = np.exp(-((self.t - t0 - dur / 2) / (dur / 2.5)) ** 2)
        return amp * n * e / (np.abs(n).max() + 1e-9) * 3

    def whoosh(self, t0, amp=0.3, dur=0.5):
        return self.noise_burst(t0 - dur / 2, dur, amp, k=8)

    def braam(self, t0, amp, dur=2.2):
        d = self.t - t0; m = (d >= 0) & (d < dur)
        ph = 2 * np.pi * 36.7 * d
        sw = sum(((ph * k / (2 * np.pi)) % 1.0) * 2 - 1 for k in (1, 1.5, 2.0, 2.01)) / 4
        e = np.exp(-d * 1.6) * np.clip(d / 0.03, 0, 1)
        return amp * self.lp(np.tanh(3 * sw) * e * m, 12)

    def riser(self, t1, dur, amp):
        t = self.t
        k = np.clip((t - (t1 - dur)) / dur, 0, 1) * (t < t1)
        n = self.lp(self.rng.standard_normal(self.N), 3)
        tone = np.sin(2 * np.pi * np.cumsum(300 + 1500 * k ** 2) / SR)
        return amp * (0.6 * n / np.abs(n).max() * 3 + 0.4 * tone) * k ** 2.5

    def piano(self, t0, f0, amp, dec=1.2):
        return self.hit(t0, (f0, f0 * 2, f0 * 3.01, f0 * 4.02), dec, amp, att=0.004)

    def pluck(self, t0, f0, amp):
        return self.hit(t0, (f0, f0 * 2.0, f0 * 3.0, f0 * 4.0, f0 * 5.0), 3.2, amp, att=0.003)

    def pad(self, freqs, t0, t1, amp=0.04, fi=1.5, fo=1.5):
        t = self.t
        s = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t) for f in freqs)
        return amp * s * self.env(t0, t1, fi, fo)

    def drone(self, t0, t1, amp=0.1, root=36.7):
        t = self.t
        dr = (np.sin(2 * np.pi * root * t) + 0.8 * np.sin(2 * np.pi * root * 2 * t + 0.3) + 0.5 * np.sin(2 * np.pi * root * 2.014 * t)
              + 0.35 * np.sin(2 * np.pi * root * 3 * t) + 0.3 * np.sin(2 * np.pi * root * 3.17 * t))
        return amp * dr * self.env(t0, t1, 0.6, 0.3)

    def heartbeat(self, t0, t1, bpm0=62, bpm1=110, amp=0.5):
        out = self.zeros(); tt = t0
        while tt < t1 - 0.3:
            bpm = bpm0 + (bpm1 - bpm0) * (tt - t0) / max(0.1, t1 - t0)
            out += self.hit(tt, (52, 104), 18, amp) + self.hit(tt + 0.22, (48, 96), 22, amp * 0.65)
            tt += 60 / bpm
        return out

    def ticks(self, t0, t1, every=0.6, amp=0.08):
        out = self.zeros(); tt = t0
        while tt < t1:
            out += self.hit(tt, (1800, 2900), 120, amp) + self.hit(tt, (120,), 40, amp * 1.5); tt += every
        return out

    def arpeggio(self, t0, t1, chords, bpm=92, amp=0.22):
        out = self.zeros(); step = 60 / bpm / 2; tt = t0; n = 0
        pat = (0, 1, 2, 3, 2, 1, 2, 3)
        while tt < t1 - 0.05:
            ch = chords[(n // 8) % len(chords)]
            out += self.pluck(tt, ch[pat[n % 8] % len(ch)], amp * (1.4 if n % 8 == 0 else 1.0))
            if n % 8 == 0:
                out += self.pluck(tt, ch[0] / 2, amp * 1.3)
            tt += step; n += 1
        return out

    def master(self, out, reverb=0.28):
        N = self.N; L = int(SR * 2.4)
        ir = self.rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 2.2); ir[:200] = 0
        wet = np.fft.irfft(np.fft.rfft(out, N + L) * np.fft.rfft(ir, N + L))[:N]
        out = out + reverb * wet / (np.abs(wet).max() + 1e-9) * np.abs(out).max()
        out *= self.env(0, self.D, 0.03, 1.2)
        out = np.tanh(out * 1.2); out /= np.abs(out).max() * 1.12 + 1e-9
        return np.stack([out, np.roll(out, 120)], 1)


CHORDS = {
    'warm': [(146.8, 220.0, 293.7, 370.0), (123.5, 185.0, 246.9, 293.7), (98.0, 146.8, 196.0, 246.9), (110.0, 164.8, 220.0, 277.2)],
    'curious': [(130.8, 196.0, 261.6, 329.6), (110.0, 164.8, 220.0, 261.6), (87.3, 130.8, 174.6, 220.0), (98.0, 146.8, 196.0, 246.9)],
    'wonder': [(110.0, 164.8, 220.0, 329.6), (87.3, 130.8, 174.6, 261.6), (130.8, 196.0, 261.6, 392.0), (98.0, 146.8, 196.0, 293.7)],
}


def bed(mood, timing):
    """Default score: a mood bed, a hit on each cut, a sting into the end card."""
    k = Kit(timing['total'])
    end = timing['end']; out = k.zeros()
    cuts = sorted(v[0] for v in timing['shots'].values() if v[0] > 0.2)
    if mood == 'thriller':
        out += k.drone(0.0, end + 0.2, 0.10)
        out += k.heartbeat(0.6, end, 60, 105, 0.45)
        out += k.ticks(0.3, end - 0.2, 0.62, 0.06)
        for c in cuts:
            out += k.braam(c, 0.45)
    else:
        out += k.arpeggio(0.1, end, CHORDS.get(mood, CHORDS['curious']), 96 if mood == 'warm' else 104, 0.2)
        out += k.pad(CHORDS.get(mood, CHORDS['curious'])[0][:3], 0.2, end, 0.02)
        for c in cuts:
            out += k.whoosh(c, 0.18)
    out += k.riser(end, 1.2, 0.18)
    out += k.hit(end, (36.7, 73.4, 110), 1.0, 0.9) + k.piano(end + 0.05, 293.7, 0.35, 0.6)
    out += k.pad((146.8, 220.0, 293.7), end + 0.3, timing['total'], 0.03, 0.8, 1.0)
    return k.master(out)
