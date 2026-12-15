"""Tighten the narration and work out when each phrase and shot starts.

usage: python vo.py <reel_dir>

Reads build/vo_raw.wav and reel.json. Writes build/vo.wav and build/timing.json:
  phrases: [[start, end], ...] in reel seconds
  shots:   {"1": [start, end], ...}   (shot k runs from its first phrase to the next shot)
  end:     when the story ends and the end card starts
  total:   reel length
"""
import json, os, re, subprocess, sys
import numpy as np


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def speech_segments(path, noise=-38, mind=0.16):
    log = run(['ffmpeg', '-hide_banner', '-i', path, '-af', f'silencedetect=noise={noise}dB:d={mind}', '-f', 'null', '-']).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    dur = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).stdout)
    segs, cur = [], 0.0
    for s, e in zip(st, en + [dur] * (len(st) - len(en))):
        if s - cur > 0.05:
            segs.append((cur, s))
        cur = e
    if dur - cur > 0.05:
        segs.append((cur, dur))
    return [(a, b) for a, b in segs if b - a > 0.1], dur


def align(chars, segs):
    """Group phrases and speech segments so each group's speech time fits its letters.
    Returns, for each phrase, (seg_from, seg_to, share_from, share_to)."""
    n, m = len(chars), len(segs)
    ch = np.array(chars, float); sd = np.array([b - a for a, b in segs])
    rate = sd.sum() / ch.sum()
    INF = 1e18
    D = np.full((n + 1, m + 1), INF); B = {}
    D[0, 0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i, j] >= INF:
                continue
            for k in range(1, 5):              # k phrases
                if i + k > n:
                    break
                for l in range(1, 5):          # l segments
                    if j + l > m:
                        break
                    if k > 1 and l > 1:
                        continue
                    c = D[i, j] + (sd[j:j + l].sum() - rate * ch[i:i + k].sum()) ** 2 + 0.05 * (k + l - 2)
                    if c < D[i + k, j + l]:
                        D[i + k, j + l] = c; B[(i + k, j + l)] = (k, l)
    if D[n, m] >= INF:
        raise SystemExit(f'could not align {n} phrases to {m} speech parts')
    groups = []
    i, j = n, m
    while i > 0:
        k, l = B[(i, j)]; groups.append((i - k, i, j - l, j)); i, j = i - k, j - l
    return groups[::-1]


def main():
    d = sys.argv[1]
    spec = json.load(open(os.path.join(d, 'reel.json'), encoding='utf8'))
    b = os.path.join(d, 'build')
    raw = os.path.join(b, 'vo_raw.wav')
    tempo = float(spec.get('voice', {}).get('tempo', 1.0))
    gap = float(spec.get('voice', {}).get('gap', 0.22))
    gap_end = float(spec.get('voice', {}).get('sentence_gap', 0.34))
    ph = spec['phrases']
    segs, _ = speech_segments(raw)
    chars = [max(1, len(re.sub(r'\s', '', p['hi']))) for p in ph]
    groups = align(chars, segs)

    # rebuild the track: each group's speech, then a capped pause
    pieces, t, times = [], 0.0, [None] * len(ph)
    for gi, (p0, p1, s0, s1) in enumerate(groups):
        a = max(0, segs[s0][0] - 0.04); e = segs[s1 - 1][1] + 0.06
        # keep inner pauses of a split phrase short too
        inner = []
        for s in range(s0, s1):
            inner.append((max(0, segs[s][0] - 0.03), segs[s][1] + 0.05))
        g0 = t
        for k, (x, y) in enumerate(inner):
            pieces.append((x, y)); t += y - x
            if k < len(inner) - 1:
                pieces.append(('gap', 0.12)); t += 0.12
        g1 = t
        tot = sum(chars[p0:p1]); acc = 0
        for p in range(p0, p1):                  # split the group's time by letters
            times[p] = [g0 + (g1 - g0) * acc / tot, g0 + (g1 - g0) * (acc + chars[p]) / tot]
            acc += chars[p]
        last = ph[p1 - 1]['hi'].strip()
        if gi < len(groups) - 1:
            gg = gap_end if last[-1:] in '.?!।' else gap
            pieces.append(('gap', gg)); t += gg
    lead = float(spec.get('voice', {}).get('lead_in', 0.25))
    filt, lab = [f'anullsrc=r=48000:cl=mono,atrim=0:{lead}[lead]'], ['[lead]']
    for k, p in enumerate(pieces):
        if p[0] == 'gap':
            filt.append(f'anullsrc=r=48000:cl=mono,atrim=0:{p[1]}[g{k}]'); lab.append(f'[g{k}]')
        else:
            filt.append(f'[0:a]aresample=48000,atrim={p[0]}:{p[1]},asetpts=PTS-STARTPTS[s{k}]'); lab.append(f'[s{k}]')
    filt.append(''.join(lab) + f'concat=n={len(lab)}:v=0:a=1,atempo={tempo},highpass=f=70,'
                'acompressor=threshold=-20dB:ratio=3:attack=5:release=80[out]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-filter_complex', ';'.join(filt), '-map', '[out]',
                    '-ac', '1', '-ar', '48000', os.path.join(b, 'vo.wav')], check=True)

    times = [[round(lead + a / tempo, 3), round(lead + e / tempo, 3)] for a, e in times]
    vo_end = times[-1][1]
    # the story ends before the spoken call to action, if the last phrase is marked "cta"
    cta = [i for i, p in enumerate(ph) if p.get('cta')]
    end = times[cta[0]][0] - 0.05 if cta else vo_end + 0.3
    total = round(max(vo_end + 0.6, end + float(spec.get('end_seconds', 2.6))), 3)
    shots = {}
    order = []
    for i, p in enumerate(ph):
        if p.get('cta'):
            continue
        s = str(p.get('shot', 1))
        if s not in shots:
            shots[s] = [times[i][0] if order else 0.0, None]; order.append(s)
    for a, bnext in zip(order, order[1:] + [None]):
        shots[a][1] = shots[bnext][0] if bnext else round(end, 3)
    for s in order:                                   # shots start on the phrase, rounded to a frame
        shots[s] = [round(round(shots[s][0] * 30) / 30, 4), round(round(shots[s][1] * 30) / 30, 4)]
    json.dump({'phrases': times, 'shots': shots, 'end': round(round(end * 30) / 30, 4), 'total': total, 'fps': 30},
              open(os.path.join(b, 'timing.json'), 'w'), indent=1)
    for p, tt in zip(ph, times):
        print(f"{tt[0]:6.2f}-{tt[1]:6.2f} [{p.get('shot', '')}] {p.get('cap', '')}")
    print('shots', shots, 'end', end, 'total', total)


if __name__ == '__main__':
    main()
