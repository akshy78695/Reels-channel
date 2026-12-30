"""Pictures from a rough 3D frame plus our character picture, with FLUX.2 [klein] 4B (Apache 2.0). usage: gen2.py encode ID | gen2.py render ID SEEDS"""
import json, os, sys, time, gc, torch
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); M = 'black-forest-labs/FLUX.2-klein-4B'; J = json.load(open(H + '/jobs.json')); I = sys.argv[2]; it = J[I]; torch.set_num_threads(os.cpu_count() or 4)
from diffusers import Flux2KleinPipeline
F = open('/proc/cpuinfo').read(); fast = 'avx512_bf16' in F or 'amx_bf16' in F; dt = torch.bfloat16 if fast else torch.float32
if sys.argv[1] == 'encode':
    p = Flux2KleinPipeline.from_pretrained(M, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.inference_mode(): torch.save(p.encode_prompt(prompt=it['prompt'], device='cpu')[0], '/tmp/e.pt')
else:
    print('fast', fast, flush=True)
    if not fast and it.get('fast_only'): sys.exit(0)
    p = Flux2KleinPipeline.from_pretrained(M, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); e = torch.load('/tmp/e.pt').to(torch.bfloat16); os.makedirs(H + '/out', exist_ok=True); w, h = it['size']
    R = []
    for r in it['refs']: im = Image.open(f'{H}/in/{r}').convert('RGB'); im.thumbnail((it.get('rs', 832),) * 2, Image.LANCZOS); R.append(im)
    for s in sys.argv[3].split(','):
        t = time.time()
        with torch.inference_mode(): im = p(image=R or None, prompt_embeds=e, height=h, width=w, num_inference_steps=it.get('steps', 4), guidance_scale=1.0, generator=torch.Generator().manual_seed(int(s))).images[0]
        im.save(f'{H}/out/{I}-{s}.png'); print(I, s, round(time.time() - t), 's', flush=True); gc.collect()
