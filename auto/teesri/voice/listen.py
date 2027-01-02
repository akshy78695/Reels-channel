"""Has the finished sound heard by a listening model (free key): words with times, and anything that sounds fake, too loud or out of place."""
import base64, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'lib')); import tts
key = os.environ['GEMINI_API_KEY']; rep = {}
Q = ['Transcribe every spoken word in Devanagari with start and end seconds. Mark each line: clear, or hard to hear, and why.',
     'This is the full sound of a 65 second Hindi horror reel: a young woman tells it, a mother calls from outside a door, another mother whispers beside her. Listen as a strict film sound mixer. List by second: every sound effect you hear and whether it sounds like a real recording or artificial; every place music or effects cover a voice; every abrupt cut, click, distortion or volume jump; every dull stretch. Then say where it is most frightening, where it loses tension, and the five most useful changes.']
d = base64.b64encode(open(f'{H}/listen/mix.mp3', 'rb').read()).decode()
for i, q in enumerate(Q):
    for m in ('gemini-pro-latest', 'gemini-flash-latest', 'gemini-flash-latest', 'gemini-flash-lite-latest'):
        try: rep[str(i)] = tts.post(f'{tts.API}/models/{m}:generateContent', {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/mp3', 'data': d}}, {'text': q}]}]}, key)['candidates'][0]['content']['parts'][0]['text']; rep[f'{i}_model'] = m; break
        except Exception as e: rep[f'{i}_{m}'] = str(e)[:150]; time.sleep(20)
    time.sleep(15)
json.dump(rep, open(f'{H}/listen/report.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
