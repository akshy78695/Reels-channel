"""One voice request for the Saans horror reel (free key), then one transcript check with a text model.
Only the lines are sent (speaker labels for the two-voice mode, no style notes). Lite TTS model first,
so the nightly batch keeps the main TTS model's free allowance."""
import base64, json, os, sys, time, urllib.request, urllib.error, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import tts
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True)
key = os.environ['GEMINI_API_KEY']; spec = json.load(open(os.path.join(here, 'lines.json'), encoding='utf8'))
MODELS = ['gemini-3.8-flash-lite-tts']
rep = {}
def save(p, audio, mime):
    if audio[:4] == b'RIFF': open(p, 'wb').write(audio); return
    rate = 24000
    if 'rate=' in mime: rate = int(mime.split('rate=')[1].split(';')[0])
    tts.write_wav(p, audio, rate)
for name, c in spec.items():
    r = rep[name] = {}
    parts = [{'text': t, 'speechMetadata': {'speaker': s}} for s, t in c['lines']]
    body = {'contents': [{'role': 'user', 'parts': parts}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {
        'multiSpeakerVoiceConfig': {'speakerVoiceConfigs': [
            {'speaker': s, 'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': v}}} for s, v in c['speakers'].items()]}}}}
    audio = None
    for m in MODELS:
        try:
            res = tts.post(f'{tts.API}/models/{m}:generateContent', body, key)
            a = tts.find_audio(res)
            if a: audio, mime = base64.b64decode(a[0]), a[1]; r['model'] = m; r['mode'] = 'two voices'; break
            r[m] = 'no audio'
        except urllib.error.HTTPError as e:
            r[m] = f'HTTP {e.code} ' + e.read().decode('utf8', 'replace')[:300]
    if audio is None: print(name, 'FAILED', r, flush=True); continue
    p = os.path.join(out, name + '.wav'); save(p, audio, mime)
    time.sleep(20)
    b = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(p, 'rb').read()).decode()}},
        {'text': 'Transcribe this audio word for word, with the start and end time in seconds of each sentence and which voice (man or woman) says it. Hindi in Devanagari. If any speaker name like Rohan or Maa is spoken aloud, or anything sounds mispronounced or robotic, add a line starting NOTE.'}]}]}
    for m in ['gemini-flash-lite-latest', 'gemini-flash-latest']:
        try: r['transcript'] = tts.post(f'{tts.API}/models/{m}:generateContent', b, key)['candidates'][0]['content']['parts'][0]['text']; r['check_model'] = m; break
        except Exception as e: r['check_' + m] = str(e)[:200]
    print(name, json.dumps(r, ensure_ascii=False), flush=True)
json.dump(rep, open(os.path.join(out, 'report.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
sys.exit(0 if any(os.path.exists(os.path.join(out, n + '.wav')) for n in spec) else 1)
