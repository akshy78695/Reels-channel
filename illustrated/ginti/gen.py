"""Pictures for the emoji reel (FLUX.2 klein 4B, Apache 2.0). encode|render REEL_DIR ID,ID
Like ../gen_images.py, plus: a reference may be a crop, "s03@x0,y0,x1,y1", and "ref_size" sets how large references stay."""
import json, os, sys, time, gc
import torch
from PIL import Image
from diffusers import Flux2KleinPipeline
MODEL = 'black-forest-labs/FLUX.2-klein-4B'
torch.set_num_threads(os.cpu_count() or 4)
what, d, ids = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
spec = json.load(open(d + '/shots.json')); items = spec['items']
IMG = d + '/build/img/'
if what == 'encode':
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    out = {}
    with torch.inference_mode():
        for k in ids:
            it = items[k]; p = it['prompt'] + ', ' + spec['styles'][it.get('style', 'shot')]
            out[k] = pipe.encode_prompt(prompt=p.rstrip(', '), device='cpu')[0].to(torch.bfloat16)
    torch.save(out, d + '/build/embeds.pt')
else:
    emb = torch.load(d + '/build/embeds.pt')
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    for k in ids:
        it = items[k]; refs = []
        for r in it.get('refs', []):
            n, _, box = r.partition('@'); im = Image.open(IMG + n + '.png').convert('RGB')
            if box: im = im.crop(tuple(int(v) for v in box.split(',')))
            s = it.get('ref_size', 512)
            if box or 'ref_size' in it:
                q = s / max(im.size); im = im.resize((round(im.width * q / 16) * 16, round(im.height * q / 16) * 16), Image.LANCZOS)
            else: im.thumbnail((s, s))
            refs.append(im)
        w, h = it.get('size', spec['size']); t = time.time()
        with torch.inference_mode():
            img = pipe(image=refs or None, prompt_embeds=emb[k], height=h, width=w, num_inference_steps=4, guidance_scale=1.0,
                       generator=torch.Generator('cpu').manual_seed(it.get('seed', 7))).images[0]
        img.save(IMG + k + '.png'); os.makedirs('/tmp/r_' + k, exist_ok=True); img.save(f'/tmp/r_{k}/{k}.png'); os.system(f'bash illustrated/publish_out.sh /tmp/r_{k} ginti/img'); print(k, w, h, len(refs), 'refs', round(time.time() - t), 's', flush=True); gc.collect()
