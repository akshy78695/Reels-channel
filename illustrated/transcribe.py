"""Write what the narration actually says (one free Gemini text request), to check it against the script.
usage: python -I transcribe.py WAV OUT_TXT"""
import base64, json, os, sys, urllib.request
API = 'https://generativelanguage.googleapis.com/v1beta'
b64 = base64.b64encode(open(sys.argv[1], 'rb').read()).decode()
body = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/wav', 'data': b64}}, {'text':
        'Transcribe this audio word for word in Devanagari, one sentence per line. Do not correct mistakes: '
        'write exactly what is said, including any English words. After the transcript, write a line "NOTES:" '
        'and list any Hindi words that sound mispronounced, robotic or unclear, with how they sounded.'}]}]}
for m in ('gemini-flash-latest', 'gemini-flash-lite-latest'):
    try:
        req = urllib.request.Request(f'{API}/models/{m}:generateContent', json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json', 'x-goog-api-key': os.environ['GEMINI_API_KEY']})
        res = json.loads(urllib.request.urlopen(req, timeout=300).read())
        txt = ''.join(p.get('text', '') for p in res['candidates'][0]['content']['parts'])
        open(sys.argv[2], 'w').write(txt); print('transcribed with', m); break
    except Exception as e:
        print('::warning::', m, str(e)[:200])
