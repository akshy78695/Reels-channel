"""How open the mouth is on every frame, taken from the recorded voices."""
import wave, os, numpy as np
from scipy.signal import butter, sosfilt
from cuts import CUTS
H = os.path.dirname(os.path.abspath(__file__)); FPS = 24; o = np.zeros(1700)
def rd(n): w = wave.open(f'{H}/voice/out/{n}.wav'); return np.frombuffer(w.readframes(-1), np.int16) / 32768., w.getframerate()
V = {k: rd(k) for k in ('tara', 'tara2', 'golu2')}
for k, a, b, t in CUTS:
    x, sr = V[{'golu': 'golu2', 'ear': 'tara'}.get(k, k)]; x = x[int(a * sr):int(b * sr)]; lo = sosfilt(butter(2, [250, 1100], 'band', fs=sr, output='sos'), x)
    for f in range(int(t * FPS), int((t + b - a) * FPS) + 1):
        i = int((f / FPS - t) * sr); q = lo[max(0, i - sr // 50):i + sr // 50]
        if len(q): o[f] = np.sqrt((q ** 2).mean())
    s = slice(int(t * FPS), int((t + b - a) * FPS) + 1); o[s] /= max(1e-6, np.percentile(o[s], 92))
o = np.clip(o, 0, 1) ** .8; o = np.convolve(o, [.2, .6, .2], 'same'); np.save(f'{H}/mouth.npy', o); print(o[int(51.1 * 24):int(54 * 24)].round(1)); print(o[int(57.8 * 24):int(60 * 24)].round(1))
