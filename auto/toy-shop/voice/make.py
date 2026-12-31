"""Voices for the toy shop test (free key, lite voice model only), then one listen-back by a text model.
Each character's lines go in one request, with a short speaking style."""
import base64, json, os, sys, time, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import tts
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True)
key = os.environ['GEMINI_API_KEY']; spec = json.load(open(os.path.join(here, 'lines.json'), encoding='utf8'))
rep = {}
FINAL = os.path.join(here, 'final')                 # finished takes: listened to only, never re-recorded
for f in (sorted(os.listdir(FINAL)) if os.path.isdir(FINAL) and os.environ.get('LISTEN') else []): spec[f[:-4]] = {'final': os.path.join(FINAL, f)}
ASK = ('Listen to this voice line for a cartoon toy. Answer in JSON with these keys: "words" (what is said, word for word), "sounds_like" '
       '(one of: little boy, little girl, child of unclear gender, young woman, old woman, man), "age_guess", "feeling", '
       '"human_1_to_10" (10 = a real person talking, 1 = a robot), "odd" (anything mispronounced, squeaky, sped up or unnatural, or "nothing").')
for name, c in spec.items():
    p = os.path.join(out, name + '.wav')
    if os.path.exists(p) and not c.get('redo'): continue
    r = rep[name] = {'voice': c.get('voice'), 'style': c.get('style')}
    if 'final' in c: p = c['final']; audio = None
    if 'final' not in c: audio, info = tts.call_model(c.get('model','gemini-3.8-flash-lite-tts'), ' <short pause> '.join(c['lines']), c['voice'], c['style'], key)
    if 'final' in c: pass
    elif audio is None: r['failed'] = info; print(name, 'FAILED', info, flush=True); continue
    elif audio[:4] == b'RIFF': open(p, 'wb').write(audio)
    else: tts.write_wav(p, audio, int(info.split('rate=')[1].split(';')[0]) if 'rate=' in info else 24000)
    if 'final' not in c: time.sleep(12)
    b = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(p, 'rb').read()).decode()}}, {'text': ASK}]}]}
    for m in ['gemini-flash-latest', 'gemini-flash-lite-latest', 'gemini-flash-latest']:
        try: r['check'] = tts.post(f'{tts.API}/models/{m}:generateContent', b, key)['candidates'][0]['content']['parts'][0]['text']; break
        except Exception as e: r['check_' + m] = str(e)[:200]
    print(name, json.dumps(r), flush=True)
rp = os.path.join(out, 'report.json'); old = json.load(open(rp)) if os.path.exists(rp) else {}
old.update(rep); json.dump(old, open(rp, 'w'), indent=1)
sys.exit(0 if any(f.endswith('.wav') for f in os.listdir(out)) else 1)
