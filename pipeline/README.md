# Reel pipeline

Each reel is drawn frame by frame with cairo (`*_make.py`), its music and effects are synthesized with numpy (`*_sfx.py`), and the Hindi narration comes from ElevenLabs. ffmpeg mixes them.

- `python3 reelN_make.py still <scene> <seconds>` draws one test frame
- `python3 reelN_make.py render` renders the silent video
- `python3 reelN_sfx.py` writes the sound track

Finished videos live in `videos/`, covers in `covers/`.
