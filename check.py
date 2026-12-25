"""Transcribe each cut line blind (the script is not given), in one free text request, run twice for a second opinion."""
import base64, glob, json, os, sys
from make import post, err, API
files = sorted(glob.glob('lines/line*.wav')); parts = []
for i, f in enumerate(files): parts += [{'text': f'CLIP {i+1}:'}, {'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(f, 'rb').read()).decode()}}]
Q = ['For each clip, write exactly the words spoken, from first sound to last, including tiny words, as "CLIP n: words". Do not tidy or guess; if a word is cut off or unclear write [cut] or [unclear].',
     'For each clip write one line: "CLIP n: every word spoken | start clean or cut | end clean or cut | anything extra or odd heard | mood and volume".']
for q in Q:
    try: print('HEARD\n' + ''.join(p.get('text', '') for p in post(f'{API}/models/gemini-flash-lite-latest:generateContent', {'contents': [{'parts': parts + [{'text': q}]}], 'generationConfig': {'temperature': 0}})['candidates'][0]['content']['parts']), flush=True)
    except Exception as e: print('CHECK FAILED', err(e)[:500], flush=True)
print('ORDER', files)
