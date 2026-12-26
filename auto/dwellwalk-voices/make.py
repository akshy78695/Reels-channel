"""Two voice requests for Dwellwalk (free key), then one transcript check each. Only the words are sent, no style notes."""
import base64, json, os, sys, time, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))
import tts
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True)
key = os.environ['GEMINI_API_KEY']; spec = json.load(open(os.path.join(here, 'lines.json'), encoding='utf8')); rep = {}
for name, text in spec.items():
    r = rep[name] = {}; p = os.path.join(out, name + '.wav')
    if os.path.exists(p): continue
    body = {'contents': [{'role': 'user', 'parts': [{'text': text}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': 'Sulafat'}}}}}
    for m in ['gemini-3.8-flash-tts', 'gemini-3.8-flash-lite-tts']:
        try:
            a = tts.find_audio(tts.post(f'{tts.API}/models/{m}:generateContent', body, key))
            if a:
                audio, mime = base64.b64decode(a[0]), a[1]; r['model'] = m
                if audio[:4] == b'RIFF': open(p, 'wb').write(audio)
                else: tts.write_wav(p, audio, int(mime.split('rate=')[1].split(';')[0]) if 'rate=' in mime else 24000)
                break
            r[m] = 'no audio'
        except urllib.error.HTTPError as e: r[m] = f'HTTP {e.code} ' + e.read().decode('utf8', 'replace')[:300]
    if not os.path.exists(p): continue
    time.sleep(15)
    b = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(p, 'rb').read()).decode()}},
        {'text': 'Transcribe this audio word for word. For every single word give its start and end time in seconds as JSON list [word, start, end]. After the list, in one line starting NOTE, say honestly whether the voice sounds like a real person talking or like an AI announcer, and whether anything is mispronounced or added.'}]}]}
    for m in ['gemini-flash-lite-latest', 'gemini-flash-latest']:
        try: r['transcript'] = tts.post(f'{tts.API}/models/{m}:generateContent', b, key)['candidates'][0]['content']['parts'][0]['text']; r['check_model'] = m; break
        except Exception as e: r['check_' + m] = str(e)[:200]
json.dump(rep, open(os.path.join(out, 'report.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(rep)[:3000])
