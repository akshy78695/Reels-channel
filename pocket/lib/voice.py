"""Voice a Pocket Tales reel with Kokoro-82M (Apache 2.0, runs free on the CPU; no Gemini request).

usage: python voice.py REEL_DIR OUT_DIR  ->  OUT_DIR/voice.wav (24 kHz mono) and OUT_DIR/timing.json
Each line is spoken by its character's voice; word times come from Kokoro so captions follow the speech.
"""
import json, os, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

REEL, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
spec = json.load(open(os.path.join(REEL, 'reel.json')))
SR = 24000
pipes = {}


def speak(text, voice, speed, lang):
    p = pipes.get(lang) or pipes.setdefault(lang, KPipeline(lang_code=lang, repo_id='hexgrad/Kokoro-82M'))
    audio, words, off = [], [], 0.0
    for r in p(text, voice=voice, speed=speed):
        a = r.audio if hasattr(r, 'audio') else r[2]
        a = a.numpy() if hasattr(a, 'numpy') else np.asarray(a)
        for tk in (getattr(r, 'tokens', None) or []):
            if tk.start_ts is not None and tk.end_ts is not None and tk.text.strip() and any(ch.isalnum() for ch in tk.text):
                words.append([tk.text, off + tk.start_ts, off + tk.end_ts])
        audio.append(a.astype(np.float32)); off += len(a) / SR
    a = np.concatenate(audio)
    # trim leading/trailing silence, keep 40 ms
    env = np.abs(a) > 0.01
    if env.any():
        i0, i1 = max(0, np.argmax(env) - int(.04 * SR)), min(len(a), len(a) - np.argmax(env[::-1]) + int(.04 * SR))
        words = [[w, s - i0 / SR, e - i0 / SR] for w, s, e in words]
        a = a[i0:i1]
    return a, words


lead = 0.20
chunks, t, lines = [np.zeros(int(lead * SR), np.float32)], lead, []
for i, L in enumerate(spec['lines']):
    c = spec['cast'][L['who']]
    a, words = speak(L['text'], c['voice'], L.get('speed', c.get('speed', 1.0)), c.get('lang', 'a'))
    lines.append({'i': i, 'who': L['who'], 'shot': L['shot'], 'text': L['text'], 'start': round(t, 3),
                  'end': round(t + len(a) / SR, 3), 'words': [[w, round(t + s, 3), round(t + e, 3)] for w, s, e in words]})
    chunks.append(a); t += len(a) / SR
    gap = L.get('pause', spec.get('gap', 0.22))
    chunks.append(np.zeros(int(gap * SR), np.float32)); t += gap
    print(f"{i:2d} {L['who']:5s} {len(a) / SR:4.1f}s {L['text']}", flush=True)
v = np.concatenate(chunks)
peak = np.abs(v).max() or 1
sf.write(os.path.join(OUT, 'voice.wav'), (v / peak * 0.89).astype(np.float32), SR, subtype='PCM_16')
json.dump({'sr': SR, 'dur': round(len(v) / SR, 3), 'lines': lines}, open(os.path.join(OUT, 'timing.json'), 'w'), indent=1)
print('voice', round(len(v) / SR, 2), 's')
