"""Downloads exactly the files listed below into the models folder next to this program, about 23 GB, and checks each size.
Safe to run again: finished files are kept, broken-off ones carry on.   usage: python get_files.py [--list]"""
import os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.environ.get('MODELS') or os.path.join(HERE, 'models'); W = 'Wan-AI/Wan2.1-VACE-1.3B-diffusers'
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY', '1'); os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')
FILES = [   # website folder, file there, our folder, size in GB as published
    ('QuantStack/Wan2.1_14B_VACE-GGUF', 'Wan2.1_14B_VACE-Q4_K_S.gguf', 'film', 10.6),
    ('Wan-AI/Wan2.1-VACE-14B-diffusers', 'transformer/config.json', 'film', 0),
    ('Kijai/WanVideo_comfy', 'Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors', 'fast', .631),
    (W, 'vae/diffusion_pytorch_model.safetensors', 'decoder', .508), (W, 'vae/config.json', 'decoder', 0),
    (W, 'text_encoder/model-00001-of-00003.safetensors', 'words', 4.94), (W, 'text_encoder/model-00002-of-00003.safetensors', 'words', 4.98), (W, 'text_encoder/model-00003-of-00003.safetensors', 'words', 1.44), (W, 'text_encoder/config.json', 'words', 0),
    (W, 'tokenizer/tokenizer.json', 'tokens', .017), (W, 'tokenizer/tokenizer_config.json', 'tokens', 0), (W, 'tokenizer/special_tokens_map.json', 'tokens', 0), (W, 'tokenizer/spiece.model', 'tokens', .005)]
print('Total to download: %.1f GB into %s' % (sum(f[3] for f in FILES), M)); os.makedirs(M, exist_ok=True); free = shutil.disk_usage(M).free / 1e9; print('Free space here: %.0f GB' % free)
if '--list' in sys.argv: [print('%6.2f GB  %s / %s' % (g, r, f)) for r, f, d, g in FILES]; sys.exit()
if free < 40: sys.exit('Stopping: less than 40 GB free.')
from huggingface_hub import hf_hub_download
if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # keeps the PC awake only while this runs
bad = 0
for r, f, d, g in FILES:
    dst = os.path.join(M, d, os.path.basename(f)); os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        for k in range(6):
            try: p = hf_hub_download(r, f, local_dir=os.path.join(M, 'incoming', d)); os.replace(p, dst); break
            except Exception as e: print('try', k + 1, 'failed:', str(e)[:300], flush=True); time.sleep(15 * (k + 1))
    s = os.path.getsize(dst) / 1e9 if os.path.exists(dst) else -1; ok = s > 0 and (not g or abs(s - g) < max(.06, g * .01)); bad += not ok; print('ok ' if ok else 'BAD', '%.3f GB' % s, d + '/' + os.path.basename(f), flush=True)
print('ALL FILES GOOD' if not bad else f'{bad} FILES NOT RIGHT'); sys.exit(bad)
