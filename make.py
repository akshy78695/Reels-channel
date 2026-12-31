"""Make the clips in job.json with the free Gemini key, one voice request each, and stop. Never more than MAX requests in one run, no retries.
Listening is a separate run (check.py).
The style goes in the request's own style field, never in the text, so it can't be read aloud."""
import base64, json, os, sys, time, urllib.request, urllib.error, wave
API = 'https://generativelanguage.googleapis.com/v1beta'
KEY = os.environ['GEMINI_API_KEY']
MODELS = ['gemini-3.8-flash-tts']   # one model only, so every line matches the approved take
MAX = 2; sent = 0
os.makedirs('out', exist_ok=True)

def post(url, body):
    r = urllib.request.Request(url, json.dumps(body).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    with urllib.request.urlopen(r, timeout=180) as f:
        return json.loads(f.read())

def err(e):
    if isinstance(e, urllib.error.HTTPError):
        return f'HTTP {e.code} ' + e.read().decode('utf8', 'replace')[:3000]
    return str(e)[:300]

def find(o):
    if isinstance(o, dict):
        if isinstance(o.get('data'), str) and len(o['data']) > 1000:
            return o['data'], o.get('mime_type') or o.get('mimeType') or ''
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r

def voice(c, rep):
    global sent
    for m in MODELS:
        body = {'model': m, 'input': [{'type': 'user_input', 'content': c['content']}],
                'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': c['speech_config']}}
        for attempt in range(1):
            if sent >= MAX: rep['errors'].append('request cap reached'); return None
            sent += 1; rep['voice_requests'].append(m)
            try:
                a = find(post(f'{API}/interactions', body))
                if a: rep['model'] = m; return base64.b64decode(a[0]), a[1]
                rep['errors'].append(m + ': no audio'); break
            except Exception as e:
                msg = err(e); rep['errors'].append(f'{m}: {msg}'); print(m, msg, flush=True)
                break
    return None

def main():
    rep = {}
    for c in json.load(open('job.json', encoding='utf8')):
        r = rep[c['name']] = {'voice_requests': [], 'errors': []}
        a = voice(c, r)
        if a:
            p = f"out/{c['name']}.wav"
            if a[0][:4] == b'RIFF': open(p, 'wb').write(a[0])
            else:
                w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2)
                w.setframerate(int(a[1].split('rate=')[1].split(';')[0]) if 'rate=' in a[1] else 24000); w.writeframes(a[0]); w.close()
        print(json.dumps({c['name']: r}, ensure_ascii=False, indent=1), flush=True)
        if not a: break          # a failed request ends the run, so nothing more is spent
    print('REQUESTS SENT', sent, flush=True)
    json.dump(rep, open('out/report.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    sys.exit(0 if all('model' in r for r in rep.values()) else 1)

if __name__ == '__main__':
    main()
