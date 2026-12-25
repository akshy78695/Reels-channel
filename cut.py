"""Cut the two recordings into one file per line. usage: cut.py <in_dir> <out_dir>"""
import json, sys, wave, numpy as np
C = json.load(open('cuts.json')); src, dst = sys.argv[1:3]
for name, (f, a, b) in C.items():
    w = wave.open(f'{src}/{f}.wav'); sr = w.getframerate(); y = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float)
    a = max(0, a - .06); b = min(len(y) / sr, b + .12); s = y[int(a * sr):int(b * sr)].copy(); n = int(.01 * sr)
    s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n)
    o = wave.open(f'{dst}/{name}.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(s.astype('<i2').tobytes()); o.close()
