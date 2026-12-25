"""Have the free Gemini key listen to the finished mix: are the words clear over the storm, is anything harsh?"""
import base64, json, sys
sys.argv = [sys.argv[0], sys.argv[1]]
from voice import post, API, err, CHECK
d = sys.argv[1]; q = ('This is the sound of an 18 second Hindi horror short: voices, rain, thunder, a scare. 1) Write every spoken word you hear in Devanagari with start and end seconds and who seems to speak (man, woman, young man, whisper). '
     '2) Which words are hard to hear because of rain, thunder or music? 3) Anything harsh, clipped, clicking or abruptly cut, with the second it happens? 4) Do the voices sound natural or robotic? Be strict and brief.')
body = {'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/mp3', 'data': base64.b64encode(open(d + '/mix.mp3', 'rb').read()).decode()}}, {'text': q}]}]}
try: t = post(f'{API}/models/{CHECK[0]}:generateContent', body)['candidates'][0]['content']['parts'][0]['text']
except Exception as e: t = 'ERROR ' + err(e)[:500]
print(t); import os; os.makedirs(d + '/out', exist_ok=True); open(d + '/out/listen.txt', 'w').write(t)
