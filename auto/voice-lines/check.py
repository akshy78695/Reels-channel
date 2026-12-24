import base64, json, os, sys, time
sys.path.insert(0, 'auto/lib'); import tts
key = os.environ['GEMINI_API_KEY']; S = json.load(open('auto/voice-lines/spans.json')); rep = {}
for n in ('octopus-hi', 'padlock-hi', 'octopus-en'):
    spans = '\n'.join(f'{i}: {a}-{b} s' for i, (a, b) in enumerate(S[n]))
    q = ('Listen to this audio. For each numbered time span, write exactly the words spoken in it, one line per span as "number: words". Hindi in Devanagari. '
         'After the last span add one line starting NOTE that names any word that is wrong, cut off, badly pronounced or robotic, or says none.\n' + spans)
    body = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(f'auto/voice-lines/out/{n}.wav', 'rb').read()).decode()}}, {'text': q}]}],
            'generationConfig': {'maxOutputTokens': 8000, 'temperature': 0}}
    for t in range(4):
        try:
            c = tts.post(f'{tts.API}/models/gemini-flash-lite-latest:generateContent', body, key)['candidates'][0]; rep[n] = ''.join(p.get('text', '') for p in c['content']['parts']); break
        except Exception as e: rep[n] = 'ERR ' + str(e)[:200]; time.sleep(30)
    print(n, rep[n], flush=True)
json.dump(rep, open('auto/voice-lines/out/check.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
