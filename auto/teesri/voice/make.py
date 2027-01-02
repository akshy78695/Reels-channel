"""Voices for Teesri awaaz (free key): one request per voice with an acting note, then a word and naturalness check."""
import base64, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'lib'))
import tts
O = os.path.join(H, 'out'); os.makedirs(O, exist_ok=True); key = os.environ['GEMINI_API_KEY']; spec = json.load(open(os.path.join(H, 'lines.json'), encoding='utf8')); rep = {}
def save(p, a, mime):
    if a[:4] == b'RIFF': open(p, 'wb').write(a); return
    tts.write_wav(p, a, int(mime.split('rate=')[1].split(';')[0]) if 'rate=' in mime else 24000)
CHECK = [('first_' + n, f'{H}/out1/{n}.wav') for n in ('naina', 'maa_in')]
for n, c in spec.items():
    r = rep[n] = {'voice': c['voice']}; body = lambda m: {'model': m, 'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': ' <long pause> '.join(c['lines']), 'annotations': [{'type': 'speech_metadata', 'style': c['style']}]}]}], 'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': [{'voice': c['voice']}]}}
    for m in tts.MODELS:
        try:
            a = tts.find_audio(tts.post(f'{tts.API}/interactions', body(m), key))
            if a: save(f'{O}/{n}.wav', base64.b64decode(a[0]), a[1]); r['model'] = m; break
            r[m] = 'no audio'
        except Exception as e: r[m] = str(e)[:80] + ' ' + (e.read().decode('utf8', 'replace')[:300] if hasattr(e, 'read') else '')
    if 'model' not in r: print(n, r, flush=True); continue
    time.sleep(15); b = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(f'{O}/{n}.wav', 'rb').read()).decode()}}, {'text': 'Transcribe every word you hear in Devanagari with start and end seconds for each sentence. Then, on new lines: PRONUNCIATION: any Hindi word said wrongly. NATURAL: 1 to 10, does it sound like a real person acting this scene, and what gives it away if not. EXTRA: anything said that is not Hindi.'}]}]}
    for m in ('gemini-flash-latest', 'gemini-flash-latest', 'gemini-pro-latest', 'gemini-flash-lite-latest'):
        try: r['check'] = tts.post(f'{tts.API}/models/{m}:generateContent', b, key)['candidates'][0]['content']['parts'][0]['text']; r['check_model'] = m; break
        except Exception as e: r['check_' + m] = str(e)[:150]; time.sleep(25)
    print(n, json.dumps(r, ensure_ascii=False), flush=True); time.sleep(20)
json.dump(rep, open(f'{O}/report.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
