"""Draws one short piece of film from a rough 3D shot on an ordinary PC without a graphics card.
usage:  python draw.py check                 (looks only: files, memory, processor)
        python draw.py words  JOB [JOB ...]  (reads the text of each job, needs about 3 GB of free memory)
        python draw.py film   JOB [JOB ...]  (draws each job, skips finished ones, carries pictures over to the next)
Models stay on the disk and are read piece by piece, so 16 GB of memory is enough. Nothing is uploaded.
"""
import ctypes, gc, glob, json, os, sys, threading, time, traceback
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1', PYTHONUTF8='1')
import numpy as np, torch
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.environ.get('MODELS') or os.path.join(HERE, 'models')
P = lambda *a: os.path.join(M, *a)
GGUF, LORA = P('film', 'Wan2.1_14B_VACE-Q4_K_S.gguf'), P('fast', 'lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors')
CORES = int(os.environ.get('CORES') or max(1, (os.cpu_count() or 4) // (2 if os.name == 'nt' else 1))); torch.set_num_threads(CORES)
bf16 = getattr(torch.cpu, '_is_avx512_bf16_supported', lambda: False)(); T0 = time.time(); LOG = None
NEG = 'static, still picture, blurry, distorted face, extra fingers, extra limbs, two tails, morphing, flicker, text, subtitles, watermark, low quality, deformed, plastic, game render, untextured grey model'

def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); print(s, flush=True)
    if LOG: open(LOG, 'a', encoding='utf-8').write(s + '\n')

def free_gb():
    if os.name == 'nt':
        class S(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('p', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('tp', 'ap', 'tf', 'af', 'tv', 'av', 'ae')]
        s = S(); s.l = ctypes.sizeof(S); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)); return s.ap / 2**30
    return [int(l.split()[1]) for l in open('/proc/meminfo') if l.startswith('MemAvailable')][0] / 2**20

def own_gb():
    if os.name == 'nt': return -1
    return [int(l.split()[1]) for l in open('/proc/self/status') if l.startswith('RssAnon')][0] / 2**20

def stay_awake():   # only while this program runs; no Windows setting is changed
    if os.name == 'nt': ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)

def watch():
    top = [0.0]
    def go():
        while True: top[0] = max(top[0], own_gb()); time.sleep(.5)
    threading.Thread(target=go, daemon=True).start(); return top

def check():
    ok = True
    for f in (GGUF, LORA, P('decoder', 'diffusion_pytorch_model.safetensors'), P('decoder', 'config.json'), P('words', 'config.json'), P('tokens', 'tokenizer.json'), P('film', 'config.json')):
        e = os.path.exists(f); ok &= e; log('found' if e else 'MISSING', os.path.relpath(f, M), f'{os.path.getsize(f) / 1e9:.2f} GB' if e else '')
    w = glob.glob(P('words', '*.safetensors')); ok &= bool(w); log('word reader parts', len(w), f'{sum(map(os.path.getsize, w)) / 1e9:.2f} GB')
    log('torch', torch.__version__, '| fast half precision:', bf16, '| cores used:', CORES, '| free memory now: %.1f GB' % free_gb()); log('ALL GOOD' if ok and bf16 else 'NOT READY'); return 0 if ok and bf16 else 1

def words(jobs):
    from accelerate import init_empty_weights
    from safetensors import safe_open
    from transformers import AutoConfig, AutoTokenizer, UMT5EncoderModel
    tok = AutoTokenizer.from_pretrained(P('tokens')); cfg = AutoConfig.from_pretrained(P('words'))
    with init_empty_weights(): te = UMT5EncoderModel._from_config(cfg, dtype=torch.bfloat16)
    where = {}
    for f in glob.glob(P('words', '*.safetensors')):
        h = safe_open(f, 'pt')
        for k in h.keys(): where[k] = h
    sd = lambda pre: {k[len(pre):]: where[k].get_tensor(k).to(torch.bfloat16) for k in where if k.startswith(pre)}
    emb = where.get('shared.weight') or where['encoder.embed_tokens.weight']; emb = emb.get_tensor('shared.weight' if 'shared.weight' in where else 'encoder.embed_tokens.weight')
    enc = te.encoder; enc.embed_tokens = torch.nn.Embedding.from_pretrained(emb.to(torch.bfloat16)); enc.final_layer_norm.load_state_dict(sd('encoder.final_layer_norm.'), assign=True)
    for i, b in enumerate(enc.block):     # one layer in memory at a time
        def pre(m, a, k, i=i): m.load_state_dict(sd(f'encoder.block.{i}.'), assign=True)
        def post(m, a, o): m.to('meta')
        b.register_forward_pre_hook(pre, with_kwargs=True); b.register_forward_hook(post)
    seen = {}
    def read(p):
        if p not in seen:
            t = tok([p], padding='max_length', max_length=512, truncation=True, return_tensors='pt'); n = int(t.attention_mask.sum())
            with torch.inference_mode(): e = te(t.input_ids, attention_mask=t.attention_mask).last_hidden_state[0, :n]
            seen[p] = torch.cat([e, e.new_zeros(512 - n, e.shape[1])])[None].to(torch.bfloat16)
        return seen[p]
    for D in jobs:
        if os.path.exists(D + '/emb.pt'): log(D, 'already read'); continue
        J = json.load(open(D + '/job.json', encoding='utf-8')); torch.save([read(J['prompt'])], D + '/emb.pt'); log(D, 'read', round(time.time() - T0), 's, own memory %.1f GB' % own_gb())

def pictures(path, n, w, h):
    import imageio.v3 as iio
    fr = [Image.fromarray(x).convert('RGB').resize((w, h), Image.LANCZOS) for x in iio.imiter(path)]; idx = np.linspace(0, len(fr) - 1, n).round().astype(int); return [fr[i] for i in idx]

def open_model():
    import gguf, diffusers.loaders.single_file_utils as sf, diffusers.models.model_loading_utils as ml
    from diffusers import GGUFQuantizationConfig, WanVACETransformer3DModel
    from diffusers.quantizers.gguf.utils import GGUFParameter
    def lazy(path, return_tensors=False):     # leave the weights on the disk
        import warnings; warnings.filterwarnings('ignore', message='The given NumPy array is not writable'); out = {}
        for t in gguf.GGUFReader(path).tensors:
            q = t.tensor_type not in (gguf.GGMLQuantizationType.F32, gguf.GGMLQuantizationType.F16); x = torch.from_numpy(t.data if q else t.data.copy()); out[t.name] = GGUFParameter(x, quant_type=t.tensor_type) if q else x
        return out
    ml.load_gguf_checkpoint = lazy
    for m in list(sys.modules.values()):
        if getattr(m, '__name__', '').startswith('diffusers') and hasattr(m, 'load_gguf_checkpoint'): m.load_gguf_checkpoint = lazy
    tr = WanVACETransformer3DModel.from_single_file(GGUF, quantization_config=GGUFQuantizationConfig(compute_dtype=torch.bfloat16), config=P('film'), torch_dtype=torch.bfloat16, local_files_only=True)
    return tr

def film(jobs):
    global LOG
    import imageio
    from diffusers import AutoencoderKLWan, FlowMatchEulerDiscreteScheduler, WanVACEPipeline
    if not bf16: log('this processor lacks the fast half precision, stopping'); return 1
    stay_awake(); top = watch(); tr = pipe = None; vae = AutoencoderKLWan.from_pretrained(P('decoder'), torch_dtype=torch.bfloat16); prev = None; bad = 0   # quick copy, only for reading the rough film
    for D in jobs:
        O = D + '/out'; os.makedirs(O, exist_ok=True); LOG = O + '/log.txt'
        if os.path.exists(O + '/clip.mp4') and len(glob.glob(O + '/frames/*.png')) == json.load(open(D + '/job.json', encoding='utf-8'))['frames']: log(D, 'already drawn'); prev = D; continue
        J = json.load(open(D + '/job.json', encoding='utf-8')); n, W, H = J['frames'], J['width'], J['height']; t1 = time.time()
        if J.get('carry'):
            if not prev: log(D, 'needs the piece before it, stopping'); return 1
            for i in range(J['carry']): os.makedirs(D + '/known', exist_ok=True); Image.open(sorted(glob.glob(prev + '/out/frames/*.png'))[i - J['carry']]).save(D + f'/known/{i:04d}.png')
        if tr is None:
            log('opening the film model, free memory %.1f GB' % free_gb()); tr = open_model(); log('model open', round(time.time() - t1), 's, own memory %.1f GB' % own_gb())
            pipe = WanVACEPipeline(tokenizer=None, text_encoder=None, transformer=tr, vae=vae, scheduler=FlowMatchEulerDiscreteScheduler(shift=J.get('shift', 5.0)))
            pipe.load_lora_weights(os.path.dirname(LORA), weight_name=os.path.basename(LORA), adapter_name='fast', local_files_only=True); pipe.set_adapters(['fast'], [J.get('lora_w', 1.0)]); log('fast steps on, own memory %.1f GB' % own_gb())
        black, white = Image.new('L', (W, H), 0), Image.new('L', (W, H), 255); v = pictures(D + '/control.mp4', n, W, H); m = [white] * n
        for q in sorted(glob.glob(D + '/known/*.png')): i = int(os.path.basename(q)[:-4]); v[i] = Image.open(q).convert('RGB').resize((W, H), Image.LANCZOS); m[i] = black
        refs = []
        for r in J.get('refs', []):
            im = Image.open(D + '/' + r).convert('RGB'); k = min(W / im.width, H / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); c = Image.new('RGB', (W, H), (255,) * 3); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); refs.append(c)
        pe = torch.load(D + '/emb.pt')[0]; t = [time.time()]
        def cb(p_, i, ts, kw): log('step', i + 1, 'of', J['steps'], round((time.time() - t[0]) / 60, 1), 'min, free memory %.1f GB, most own memory %.1f GB' % (free_gb(), top[0])); t[0] = time.time(); return kw
        log('drawing', D, n, 'pictures', W, 'x', H)
        try:
            with torch.inference_mode():
                lat = pipe(video=v, mask=m, reference_images=refs or None, conditioning_scale=J.get('scale', 1.0), prompt_embeds=pe, height=H, width=W, num_frames=n, num_inference_steps=J['steps'], guidance_scale=1.0, generator=torch.Generator().manual_seed(J.get('seed', 5)), callback_on_step_end=cb, output_type='latent').frames
                torch.save(lat, D + '/lat.pt'); log('turning it into pictures'); dec = AutoencoderKLWan.from_pretrained(P('decoder'), torch_dtype=torch.float32); dec.enable_tiling(); lat = lat[:, :, len(refs):].float(); mean = torch.tensor(dec.config.latents_mean).view(1, -1, 1, 1, 1); std = torch.tensor(dec.config.latents_std).view(1, -1, 1, 1, 1); x = dec.decode(lat * std + mean, return_dict=False)[0]; del dec
            fr = ((x[0].permute(1, 2, 3, 0).clamp(-1, 1) + 1) * 127.5).round().to(torch.uint8).numpy(); os.makedirs(O + '/frames', exist_ok=True); [Image.fromarray(f).save(O + f'/frames/{i:04d}.png') for i, f in enumerate(fr)]
            w = imageio.get_writer(O + '/clip.mp4', fps=16, codec='libx264', quality=9, macro_block_size=None); [w.append_data(f) for f in fr]; w.close(); k = np.linspace(0, len(fr) - 1, 8).round().astype(int); Image.fromarray(np.concatenate([fr[i] for i in k], 1)).save(O + '/sheet.jpg', quality=90)
            log('DONE', D, 'in', round((time.time() - t1) / 60, 1), 'min, most own memory %.1f GB' % top[0]); prev = D
        except Exception: log(traceback.format_exc()[-3000:]); return 1
        gc.collect()
    return bad

if __name__ == '__main__':
    a = sys.argv[1:]; jobs = [os.path.abspath(x) for x in a[1:]]
    try: r = check() if a[:1] == ['check'] else words(jobs) if a[:1] == ['words'] else film(jobs) if a[:1] == ['film'] else print(__doc__)
    except Exception: log(traceback.format_exc()[-3000:]); r = 1
    sys.exit(r or 0)
