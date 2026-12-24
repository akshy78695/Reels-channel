import base64, glob, json, os, sys, time
sys.path.insert(0, 'auto/lib'); import tts
key = os.environ['GEMINI_API_KEY']; fs = sorted(glob.glob('auto/voice-lines/cuts/*.wav')); parts = []
for f in fs: parts += [{'text': os.path.basename(f)}, {'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(f, 'rb').read()).decode()}}]
parts.append({'text': 'These are short separate clips cut from Hindi and English narration. For each file name, write the words you hear in that clip only, one line each, "name: words".'})
r = 'none'
for t in range(4):
    try: r = ''.join(p.get('text', '') for p in tts.post(f'{tts.API}/models/gemini-flash-lite-latest:generateContent', {'contents': [{'parts': parts}], 'generationConfig': {'temperature': 0}}, key)['candidates'][0]['content']['parts']); break
    except Exception as e: r = 'ERR ' + str(e)[:200]; time.sleep(30)
print(r); open('auto/voice-lines/out/cuts.txt', 'w', encoding='utf8').write(r)
