"""Cuts the voice clips into phrases, closes long pauses, and writes timing.json (frames per shot), captions.json and voice.wav."""
import json, os, wave, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); FPS = 30
def rd(n):
    w = wave.open(f'{H}/voice/{n}.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a[::2]
    return a, w.getframerate()
V = {n: rd(n)[0] for n in ('narrator', 'dadi', 'maa', 'narrator_end')}; SR = rd('narrator')[1]
N = 'narrator'
# shot: [lead-in seconds, [(voice, start, end, caption, gap after)], tail seconds]
P = [
 ('s01', .06, [(N, .08, 1.50, 'Meri maa 11 saal se', .16), (N, 1.92, 2.78, 'KURSI PAR so rahi hai', 0)], .42),
 ('s02', .10, [(N, 3.50, 5.10, '10 x 10 ke is kamre mein', .22), (N, 5.55, 6.20, 'hum CHHE log hain', .34), (N, 6.86, 7.40, 'aur palang?', .30), (N, 7.99, 8.48, 'sirf EK', 0)], .45),
 ('s03a', .08, [(N, 9.33, 10.54, 'Palang par Dadi aur Gudiya', 0)], .12),
 ('s03b', .08, [(N, 11.23, 11.93, 'neeche Papa', 0)], .20),
 ('s03c', .08, [(N, 12.48, 13.40, 'Chhotu table par', 0)], .14),
 ('s03d', .08, [(N, 13.91, 15.05, 'aur almaari ke upar MAIN', 0)], .50),
 ('s04a', .15, [(N, 16.01, 16.57, 'Ek raat', .25), (N, 16.94, 18.22, 'maa neend mein GIR GAYI', 0)], .75),
 ('s04b', .10, [(N, 18.74, 19.34, 'Usi din', .20), (N, 19.60, 21.00, 'maine poora kamra khaali kar diya', 0)], .55),
 ('s05', .15, [(N, 21.93, 22.35, 'Upar', .18), (N, 22.50, 24.78, 'deewar se deewar tak, main aur Chhotu', .32), (N, 25.11, 25.80, 'beech mein PARDA', .30), (N, 26.12, 26.92, 'taaki ladai na ho', 0)], .45),
 ('s06', .15, [(N, 27.76, 28.42, 'Neeche Dadi', .40), (N, 28.94, 30.15, 'ghutnon ke liye OONCHA gadda', .30), (N, 30.40, 31.46, 'haath ke paas GHANTI', 0)], .75),
 ('s07', .15, [(N, 32.37, 33.17, 'Papa ka palang', .24), (N, 33.43, 33.98, 'DEEWAR mein', .42), (N, 34.49, 35.21, 'din mein TABLE', .40), (N, 35.48, 36.15, 'raat mein BISTAR', 0)], .55),
 ('s08', .15, [(N, 37.12, 38.18, 'Gudiya ki seedhiyan', .36), (N, 38.69, 39.68, 'har seedhi ek DARAAZ', .34), (N, 40.03, 40.91, 'aur sabse neeche wali', .30), (N, 41.31, 41.92, 'uska BISTAR', 0)], .60),
 ('s09a', .15, [(N, 42.95, 44.56, 'Paanch log. PAANCH bistar', 0)], .35),
 ('s09b', .10, [(N, 45.15, 46.03, 'Tabhi Dadi ne poocha', .25), ('dadi', 0, 2.42, 'Arre, aur BAHU? Bahu kahan soyegi?', 0)], .30),
 ('s09c', .15, [('maa', 0, 2.16, 'Mera kya hai... main ADJUST kar lungi', 0)], .60),
 ('s10a', .15, [(N, 46.65, 48.67, 'Kamre mein ab jagah nahi thi', .40), (N, 49.53, 50.56, 'bas ek KHIDKI bachi thi', 0)], .35),
 ('s10b', .10, [(N, 51.27, 51.78, 'To maine', .28), (N, 52.68, 53.73, 'khidki hi BAHAR nikaal di', 0)], .90),
 ('s11', .15, [(N, 54.46, 55.32, '6 foot lambi', .32), (N, 55.61, 56.38, 'dhai foot chaudi', .50), (N, 57.01, 57.78, 'sirf MAA ki', 0)], .60),
 ('s12', .35, [(N, 58.69, 59.26, 'Us raat', .30), (N, 59.72, 60.98, '11 saal mein pehli baar', .42), (N, 61.74, 62.74, 'maa LET KAR soyi', 0)], 1.0),
 ('s13', .20, [(N, 63.80, 64.44, 'Aur subah?', .75), (N, 65.33, 66.91, 'CHHE ke chhe, maa ke bistar par', 0)], .95),
 ('s14', .10, [('narrator_end', 3.60, 4.93, 'Ye reel usko bhejo', .58), ('narrator_end', 5.31, 6.24, 'jiski MAA LADIES hai', 0)], 184 / 30 - 2.94),
]
if __name__ == '__main__':
    t = 0.0; T = {}; C = []; out = []; S = []
    for s, a, segs, z in P:
        t0 = t; t += a
        for v, x, y, cap, g in segs:
            S.append((t, v, x, y)); C.append([round(t, 3), round(t + y - x, 3), cap, s, v]); t += y - x + g
        t += z; n = round((t - t0) * FPS); t = t0 + n / FPS; T[s] = n
    out = np.zeros(int((t + .1) * SR), np.float32)
    for t0, v, x, y in S:
        c = V[v][int(x * SR):int(y * SR)].copy(); k = int(.012 * SR); c[:k] *= np.linspace(0, 1, k); c[-k:] *= np.linspace(1, 0, k)
        g = {'narrator': 1.0, 'dadi': 1.0, 'maa': 1.0, 'narrator_end': 1.0}[v] * .11 / max(1e-3, np.sqrt((c[np.abs(c) > .02] ** 2).mean())); i = int(t0 * SR); out[i:i + len(c)] += np.clip(c * g, -.98, .98)
    json.dump(T, open(f'{H}/timing.json', 'w')); json.dump(C, open(f'{H}/captions.json', 'w'), indent=0, ensure_ascii=False)
    w = wave.open(f'{H}/voice/voice.wav', 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    print(round(t, 2), 's', sum(T.values()), 'frames'); a = 0
    for k, n in T.items(): print(k, n, round(a / FPS, 1), f'{100 * a / sum(T.values()):.0f}%', end=' | '); a += n
