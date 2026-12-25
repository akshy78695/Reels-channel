"""Make each clip in lines.json with the free Gemini key, one voice request per clip, and transcribe it back.
Only the lines themselves are sent as text (no style notes), so nothing extra can be read aloud."""
import base64, json, os, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'lib'))
import tts
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True)
key = os.environ['GEMINI_API_KEY']; spec = json.load(open(os.path.join(here, 'lines.json'), encoding='utf8')); rep = {}
for name, c in spec.items():
    r = rep[name] = {}
    audio = None
    for model in tts.MODELS:
        audio, info = tts.call_model(model, '\n\n'.join(c['lines']), c['voice'], '', key, plain=True)
        if audio is not None: r['model'] = model; break
        r[model] = info[:300]
    if audio is None: print(name, 'FAILED', r, flush=True); continue
    p = os.path.join(out, name + '.wav')
    if audio[:4] == b'RIFF': open(p, 'wb').write(audio)
    else: tts.write_wav(p, audio, int(info.split('rate=')[1].split(';')[0]) if 'rate=' in info else 24000)
    body = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(p, 'rb').read()).decode()}},
        {'text': 'Transcribe this audio word for word, with the start and end time in seconds of each sentence. Hindi in Devanagari. If anything sounds mispronounced or robotic, add a line starting NOTE.'}]}]}
    for m in tts.CHECK_MODELS:
        try: r['transcript'] = tts.post(f'{tts.API}/models/{m}:generateContent', body, key)['candidates'][0]['content']['parts'][0]['text']; break
        except Exception as e: r['check_' + m] = str(e)[:200]
    print(name, json.dumps(r, ensure_ascii=False), flush=True); time.sleep(25)
json.dump(rep, open(os.path.join(out, 'report.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
sys.exit(0 if any(os.path.exists(os.path.join(out, n + '.wav')) for n in spec) else 1)
