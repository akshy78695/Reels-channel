"""Make the narration for one reel with Gemini TTS (free tier key from the GEMINI_API_KEY secret).

usage: python tts.py <reel_dir> [--fake]

Reads reel.json (phrases[].hi), writes <reel_dir>/build/vo_raw.wav (24 kHz mono).
One API call per reel, because the free tier allows only a few TTS requests a day.
If the reel folder holds voice.wav / voice.mp3 / voice.m4a (made by hand in AI Studio), plan.py uses that
instead and this script is not called.
--fake writes a stand-in track (tones per phrase) so the pipeline can be tested without a key.
"""
import base64, json, os, sys, time, urllib.request, urllib.error, wave
import numpy as np

# The free tier gives each model its own small daily allowance, so if the first model's
# allowance is used up the next one is tried. Both are free; neither needs billing.
MODELS = [m.strip() for m in os.environ.get(
    'TTS_MODELS', 'gemini-3.8-flash-tts,gemini-3.8-flash-lite-tts').split(',') if m.strip()]
API = 'https://generativelanguage.googleapis.com/v1beta'


def script_text(spec):
    # a short pause tag between phrases helps the timing step find phrase edges
    parts = []
    for p in spec['phrases']:
        parts.append(p['hi'].strip())
    return ' <short pause> '.join(parts)


def post(url, body, key):
    req = urllib.request.Request(url, json.dumps(body).encode(), headers={
        'Content-Type': 'application/json', 'x-goog-api-key': key})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def find_audio(obj):
    """Return the first base64 audio blob in a response, whichever API shape it came in."""
    if isinstance(obj, dict):
        for k in ('data',):
            v = obj.get(k)
            if isinstance(v, str) and len(v) > 1000:
                return v, obj.get('mime_type') or obj.get('mimeType') or ''
        inl = obj.get('inlineData') or obj.get('inline_data')
        if isinstance(inl, dict) and inl.get('data'):
            return inl['data'], inl.get('mimeType') or inl.get('mime_type') or ''
        for v in obj.values():
            r = find_audio(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_audio(v)
            if r:
                return r
    return None


def call_model(model, text, voice, style, key):
    tries = [
        ('interactions', f'{API}/interactions', {
            'model': model,
            'input': [{'type': 'user_input', 'content': [{
                'type': 'text', 'text': text,
                'annotations': [{'type': 'speech_metadata', 'style': style}]}]}],
            'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': voice}]}}),
        ('generateContent', f'{API}/models/{model}:generateContent', {
            'contents': [{'parts': [{'text': f'Say in a {style} voice: {text}'}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {
                'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}),
    ]
    last = None
    for name, url, body in tries:
        for attempt in range(3):
            try:
                res = post(url, body, key)
                a = find_audio(res)
                if a:
                    print('tts via', model, name, flush=True)
                    return base64.b64decode(a[0]), a[1]
                last = f'{name}: no audio in response'
                break
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf8', 'replace')[:400]
                last = f'{name}: HTTP {e.code} {msg}'
                if e.code == 429:
                    if 'per day' in msg.lower() or 'perday' in msg.lower().replace('_', ''):
                        return None, last             # today's allowance for this model is used up
                    time.sleep(30 * (attempt + 1)); continue   # per-minute limit: wait and retry
                if e.code in (500, 503):
                    time.sleep(10); continue
                break
    return None, last


def call_gemini(text, voice, style, key):
    notes = []
    for model in MODELS:
        audio, info = call_model(model, text, voice, style, key)
        if audio is not None:
            return audio, info
        notes.append(f'{model}: {info}')
        print('::warning::TTS', model, 'gave no audio:', info, flush=True)
    raise SystemExit('TTS failed on every model. ' + ' | '.join(notes))


def write_wav(path, pcm, sr=24000):
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm); w.close()


def fake(spec, path):
    sr = 24000; out = [np.zeros(int(0.2 * sr))]
    for i, p in enumerate(spec['phrases']):
        d = max(0.5, 0.075 * len(p['hi'].replace(' ', '')))
        t = np.arange(int(d * sr)) / sr
        out.append(0.25 * np.sin(2 * np.pi * (180 + 20 * (i % 5)) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t)))
        out.append(np.zeros(int(0.45 * sr)))
    y = np.concatenate(out)
    write_wav(path, (y * 32767).astype('<i2').tobytes(), sr)


def main():
    d = sys.argv[1]
    spec = json.load(open(os.path.join(d, 'reel.json'), encoding='utf8'))
    os.makedirs(os.path.join(d, 'build'), exist_ok=True)
    out = os.path.join(d, 'build', 'vo_raw.wav')
    if '--fake' in sys.argv:
        fake(spec, out); print('fake vo', out); return
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        raise SystemExit('GEMINI_API_KEY is not set (add it as a repository secret)')
    v = spec.get('voice', {})
    audio, mime = call_gemini(script_text(spec), v.get('name', 'Kore'),
                              v.get('style', 'warm, natural Hindi storyteller, clear pronunciation, medium pace'), key)
    if audio[:4] == b'RIFF':
        open(out, 'wb').write(audio)
    else:                                   # raw 16-bit PCM
        sr = 24000
        if 'rate=' in mime:
            sr = int(mime.split('rate=')[1].split(';')[0])
        write_wav(out, audio, sr)
    print('vo', out)


if __name__ == '__main__':
    main()
