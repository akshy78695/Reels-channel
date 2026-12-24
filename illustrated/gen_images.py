"""Illustrated 2D pictures with FLUX.2 [klein] 4B (Apache 2.0: free, commercial use allowed).

usage:
  python -I gen_images.py encode REEL_DIR          # text encoder only: writes REEL_DIR/build/embeds.pt
  python -I gen_images.py render REEL_DIR IDS      # IDS = comma list of ref/shot ids, or 'refs'
Reads REEL_DIR/shots.json. Refs are drawn first (no reference images); shots use refs as reference images,
so faces, clothes and rooms stay the same from shot to shot.
Runs on CPU (16 GB RAM) by loading the text encoder and the image model at different times.
"""
import json, os, sys, time, gc
import torch

MODEL = os.environ.get('KLEIN_MODEL', 'black-forest-labs/FLUX.2-klein-4B')
torch.set_num_threads(os.cpu_count() or 4)


def load_spec(d):
    spec = json.load(open(os.path.join(d, 'shots.json')))
    items = {}
    for k, r in spec['refs'].items():
        items[k] = dict(r, kind='ref', prompt=r['prompt'] + ', ' + spec['ref_style'])
    for s in spec['shots']:
        items[s['id']] = dict(s, kind='shot', prompt=s['prompt'] + ', ' + spec['style'])
    return spec, items


def encode(d):
    from diffusers import Flux2KleinPipeline
    spec, items = load_spec(d)
    t = time.time()
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    print('text encoder loaded', round(time.time() - t), 's', flush=True)
    out = {}
    with torch.inference_mode():
        for k, it in items.items():
            pe, _ = pipe.encode_prompt(prompt=it['prompt'], device='cpu')
            out[k] = pe.to(torch.bfloat16)
    os.makedirs(os.path.join(d, 'build'), exist_ok=True)
    torch.save(out, os.path.join(d, 'build', 'embeds.pt'))
    print('encoded', len(out), 'prompts in', round(time.time() - t), 's', flush=True)


def render(d, ids):
    from diffusers import Flux2KleinPipeline
    from PIL import Image
    spec, items = load_spec(d)
    emb = torch.load(os.path.join(d, 'build', 'embeds.pt'))
    if ids == 'refs':
        ids = [k for k, v in items.items() if v['kind'] == 'ref']
    elif ids == 'shots':
        ids = [k for k, v in items.items() if v['kind'] == 'shot']
    else:
        ids = ids.split(',')
    t = time.time()
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    print('image model loaded', round(time.time() - t), 's', flush=True)
    out_dir = os.path.join(d, 'build', 'img'); os.makedirs(out_dir, exist_ok=True)
    W, H = spec['size']
    for k in ids:
        it = items[k]
        refs = None
        if it.get('refs'):
            refs = []
            for r in it['refs']:
                im = Image.open(os.path.join(d, 'build', 'img', r + '.png')).convert('RGB')
                im.thumbnail((512, 512))
                refs.append(im)
        w, h = (it.get('size') or ([768, 768] if it['kind'] == 'ref' else [W, H]))
        t1 = time.time()
        with torch.inference_mode():
            img = pipe(image=refs, prompt_embeds=emb[k], height=h, width=w, num_inference_steps=4,
                       guidance_scale=1.0, generator=torch.Generator('cpu').manual_seed(it.get('seed', 7))).images[0]
        img.save(os.path.join(out_dir, k + '.png'))
        print(f'{k}: {w}x{h}, {len(refs or [])} refs, {round(time.time() - t1)} s', flush=True)
        gc.collect()


if __name__ == '__main__':
    if sys.argv[1] == 'encode':
        encode(sys.argv[2])
    else:
        render(sys.argv[2], sys.argv[3])
