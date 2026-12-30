"""Turns a rough 3D shot into a finished moving shot, on an ordinary computer without a graphics card.
Models: Wan 2.1 VACE 14B or 1.3B (Apache 2.0). Inputs in JOB_DIR: job.json, control.mp4 (depth or rough 3D), optional first.png, last.png, ref*.png
usage: vace.py encode JOB_DIR | vace.py render JOB_DIR
job.json: model, frames, width, height, steps, shift, cfg, seed, prompt, negative, scale, refs[], control(true/false), stop
"""
import json, os, sys, time, gc, glob
import numpy as np, torch
from PIL import Image
D = sys.argv[2]; J = json.load(open(D + '/job.json')); O = D + '/out'; os.makedirs(O, exist_ok=True)
F = open('/proc/cpuinfo').read(); FAST = 'avx512_bf16' in F or 'amx_bf16' in F
def log(*a): s = ' '.join(str(x) for x in a); print(s, flush=True); open(O + '/log.txt', 'a').write(s + '\n')
torch.set_num_threads(os.cpu_count() or 4); T0 = time.time(); el = lambda: round(time.time() - T0)
NEG = J.get('negative') or 'static, still picture, blurry, distorted face, extra fingers, extra limbs, two tails, morphing, flicker, text, subtitles, watermark, low quality, deformed, plastic, game render, untextured grey model'

def encode():
    from transformers import AutoTokenizer, UMT5EncoderModel
    src = 'Wan-AI/Wan2.1-VACE-1.3B-diffusers'; tok = AutoTokenizer.from_pretrained(src, subfolder='tokenizer'); te = UMT5EncoderModel.from_pretrained(src, subfolder='text_encoder', torch_dtype=torch.bfloat16)
    out = []
    with torch.inference_mode():
        for p in (J['prompt'], NEG):
            t = tok([p], padding='max_length', max_length=512, truncation=True, return_tensors='pt'); n = int(t.attention_mask.sum()); e = te(t.input_ids, t.attention_mask).last_hidden_state[0, :n]; e = torch.cat([e, e.new_zeros(512 - n, e.shape[1])])[None]; out.append(e.to(torch.bfloat16))
    torch.save(out, D + '/emb.pt'); log('words read', el(), 's')

def video(path, n, w, h):
    import imageio.v3 as iio
    fr = [Image.fromarray(x).convert('RGB').resize((w, h), Image.LANCZOS) for x in iio.imiter(path)]; idx = np.linspace(0, len(fr) - 1, n).round().astype(int); return [fr[i] for i in idx]

def render():
    from diffusers import AutoencoderKLWan, WanVACEPipeline, WanVACETransformer3DModel, UniPCMultistepScheduler, FlowMatchEulerDiscreteScheduler
    from diffusers.utils import export_to_video
    big = J['model'] == '14b'; dt = torch.bfloat16 if FAST else torch.float32; base = 'Wan-AI/Wan2.1-VACE-1.3B-diffusers'
    log('machine:', [l for l in F.splitlines() if 'model name' in l][0].split(':')[1].strip(), '| fast half precision:', FAST)
    if not FAST and J.get('fast_only'): log('slow machine, leaving'); return
    if big:
        from diffusers import GGUFQuantizationConfig
        from huggingface_hub import HfApi, hf_hub_download
        repo = J.get('gguf_repo', 'QuantStack/Wan2.1_14B_VACE-GGUF'); fs = [f for f in HfApi().list_repo_files(repo) if f.endswith('.gguf')]; log('files', fs); f = [x for x in fs if J.get('quant', 'Q4_K_S') in x][0]; p = hf_hub_download(repo, f); log('got', f, round(os.path.getsize(p) / 1e9, 1), 'GB', el(), 's')
        tr = WanVACETransformer3DModel.from_single_file(p, quantization_config=GGUFQuantizationConfig(compute_dtype=dt), config='Wan-AI/Wan2.1-VACE-14B-diffusers', subfolder='transformer', torch_dtype=dt)
    else: tr = WanVACETransformer3DModel.from_pretrained(base, subfolder='transformer', torch_dtype=dt)
    log('model ready', el(), 's')
    vae = AutoencoderKLWan.from_pretrained(base, subfolder='vae', torch_dtype=torch.float32); vae.enable_tiling()
    pipe = WanVACEPipeline.from_pretrained(base, transformer=tr, vae=vae, text_encoder=None, tokenizer=None, torch_dtype=dt)
    if J.get('lora'):
        r, w_ = J['lora']
        if isinstance(w_, list):
            import fnmatch; from huggingface_hub import HfApi; al = HfApi().list_repo_files(r); hit = [f for q in w_ for f in al if fnmatch.fnmatch(f, q) or fnmatch.fnmatch(f, '*' + q)]; log('fast-step files', hit[:6]); w_ = hit[0]
        pipe.load_lora_weights(r, weight_name=w_, adapter_name='fast'); pipe.set_adapters(['fast'], [J.get('lora_w', 1.0)]); log('fast steps loaded', el(), 's')
    sh = J.get('shift', 5.0); pipe.scheduler = (FlowMatchEulerDiscreteScheduler.from_config(pipe.scheduler.config, shift=sh) if J.get('euler') else UniPCMultistepScheduler.from_config(pipe.scheduler.config, flow_shift=sh))
    n, W, H = J['frames'], J['width'], J['height']; grey = Image.new('RGB', (W, H), (128, 128, 128)); black, white = Image.new('L', (W, H), 0), Image.new('L', (W, H), 255)
    v = video(D + '/control.mp4', n, W, H) if os.path.exists(D + '/control.mp4') else [grey] * n; m = [white] * n
    for name, i in (('first.png', 0), ('last.png', n - 1)):
        if os.path.exists(D + '/' + name): v[i] = Image.open(D + '/' + name).convert('RGB').resize((W, H), Image.LANCZOS); m[i] = black
    for q in sorted(glob.glob(D + '/known/*.png')): i = int(os.path.basename(q)[:-4]); v[i] = Image.open(q).convert('RGB').resize((W, H), Image.LANCZOS); m[i] = black
    refs = []
    for r in J.get('refs', []):
        im = Image.open(D + '/' + r).convert('RGB'); k = min(W / im.width, H / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); c = Image.new('RGB', (W, H), (255, 255, 255)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); refs.append(c)
    pe, ne = [x.to(dt) for x in torch.load(D + '/emb.pt')]; t = [time.time()]
    def cb(p_, i, ts, kw): log('step', i + 1, round(time.time() - t[0]), 's'); t[0] = time.time(); return kw
    cfg = J.get('cfg', 1.0); log('start', n, 'frames', W, H)
    with torch.inference_mode():
        lat = pipe(video=v, mask=m, reference_images=refs or None, conditioning_scale=J.get('scale', 1.0), prompt_embeds=pe, negative_prompt_embeds=ne if cfg > 1 else None, height=H, width=W, num_frames=n, num_inference_steps=J['steps'], guidance_scale=cfg, generator=torch.Generator().manual_seed(J.get('seed', 5)), callback_on_step_end=cb, output_type='latent').frames
        torch.save(lat, D + '/lat.pt'); log('latent', tuple(lat.shape)); pipe.transformer = None; del tr; gc.collect()
        lat = lat[:, :, len(refs):].to(torch.float32); mean = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1); std = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1)
        x = vae.decode(lat * std + mean, return_dict=False)[0]
    fr = ((x[0].permute(1, 2, 3, 0).clamp(-1, 1) + 1) * 127.5).round().to(torch.uint8).numpy()
    import imageio
    w = imageio.get_writer(O + '/clip.mp4', fps=16, codec='libx264', quality=9, macro_block_size=None); [w.append_data(f) for f in fr]; w.close(); k = np.linspace(0, len(fr) - 1, 8).round().astype(int); Image.fromarray(np.concatenate([fr[i] for i in k], 1)).save(O + '/sheet.jpg', quality=90); log('done', el(), 's')
try: {'encode': encode, 'render': render}[sys.argv[1]]()
except Exception as e:
    import traceback; log(traceback.format_exc()[-3000:]); raise
