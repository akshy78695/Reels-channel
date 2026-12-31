"""Check the voice says the script (free, on the CPU, with faster-whisper). Writes OUT/voice_check.json.
usage: python check_voice.py REEL_DIR OUT_DIR"""
import json, os, re, sys, difflib
from faster_whisper import WhisperModel
REEL, OUT = sys.argv[1], sys.argv[2]
spec = json.load(open(os.path.join(REEL, 'reel.json')))
m = WhisperModel('base.en', device='cpu', compute_type='int8')
segs, _ = m.transcribe(os.path.join(OUT, 'voice.wav'), beam_size=5)
heard = ' '.join(s.text for s in segs)
norm = lambda s: re.sub(r"[^a-z0-9' ]", ' ', s.lower()).split()
said, want = norm(heard), norm(' '.join(L['text'] for L in spec['lines']))
ratio = difflib.SequenceMatcher(None, said, want).ratio()
json.dump({'heard': heard, 'match': round(ratio, 3), 'ok': ratio >= 0.85}, open(os.path.join(OUT, 'voice_check.json'), 'w'), indent=1)
print('match', round(ratio, 3)); print(heard)
