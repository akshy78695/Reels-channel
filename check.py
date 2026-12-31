"""One listening request over the full takes of an earlier run. The script is not given. No retry."""
import base64, glob, json
from make import post, err, API
files = sorted(glob.glob('out/*-take*.wav')); parts = []
for i, f in enumerate(files): parts += [{'text': f'CLIP {i+1}:'}, {'inline_data': {'mime_type': 'audio/wav', 'data': base64.b64encode(open(f, 'rb').read()).decode()}}]
Q = ('For each clip, list every spoken line in order, one per line, as "CLIP n | start-end seconds | voice A, B or C (keep the same letter for the '
     'same voice) | the exact words | volume and mood". Write exactly what is spoken, including tiny words, repeats and anything that sounds like a '
     'stage direction. Do not tidy or guess: write [unclear] or [cut] where needed. Then for each clip one line "CLIP n OVERALL:" saying the accent, '
     'whether it sounds like real people or an announcer or cartoon, whether any line sounds cheerful, and which line is loudest.')
print('ORDER', files)
try: print('HEARD\n' + ''.join(p.get('text', '') for p in post(f'{API}/models/gemini-flash-lite-latest:generateContent', {'contents': [{'parts': parts + [{'text': Q}]}], 'generationConfig': {'temperature': 0, 'maxOutputTokens': 4000}})['candidates'][0]['content']['parts']), flush=True)
except Exception as e: print('CHECK FAILED', err(e)[:900], flush=True)
