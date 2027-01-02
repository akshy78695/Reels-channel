"""Has sound files heard by a listening model (free key). listen/ask.json: {name: [file, question]}"""
import base64, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'lib')); import tts
key = os.environ['GEMINI_API_KEY']; rep = {}
for n, (f, q) in json.load(open(f'{H}/listen/ask.json', encoding='utf8')).items():
    d = base64.b64encode(open(f'{H}/listen/{f}', 'rb').read()).decode()
    for m in ('gemini-flash-latest', 'gemini-flash-latest', 'gemini-pro-latest', 'gemini-flash-lite-latest'):
        try: rep[n] = tts.post(f'{tts.API}/models/{m}:generateContent', {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/mp3', 'data': d}}, {'text': q}]}]}, key)['candidates'][0]['content']['parts'][0]['text']; rep[n + '_model'] = m; break
        except Exception as e: rep[f'{n}_{m}'] = str(e)[:150]; time.sleep(20)
    time.sleep(12)
json.dump(rep, open(f'{H}/listen/report.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
