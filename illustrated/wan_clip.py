"""Short moving clips from our pictures with Wan 2.2 TI2V-5B (Apache 2.0: free, commercial use allowed).

usage:
  python -I wan_clip.py encode REEL_DIR             # writes REEL_DIR/build/wan_embeds.pt for every clip in clips.json
  python -I wan_clip.py render REEL_DIR IDS         # IDS = comma list of clip ids; writes build/clips/<id>.mp4
  python -I wan_clip.py speedtest IMAGE             # 3 steps on one image, prints seconds per step
Loads the text encoder and the video model at different times so it fits in 16 GB of RAM on CPU.
"""
import json, os, sys, time, gc
import torch

MODEL = os.environ.get('WAN_MODEL', 'Wan-AI/Wan2.2-TI2V-5B-Diffusers')
NEG = ('static picture, frozen, blurry, distorted face, extra fingers, deformed hands, morphing, flicker, '
       'text, subtitles, watermark, low quality, still frame, jitter')
torch.set_num_threads(os.cpu_count() or 4)


def enc(prompts):
    from diffusers import WanImageToVideoPipeline
    t = time.time()
    pipe = WanImageToVideoPipeline.from_pretrained(MODEL, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    print('text encoder loaded', round(time.time() - t), 's', flush=True)
    out = {}
    with torch.inference_mode():
        for k, p in prompts.items():
            pe, ne = pipe.encode_prompt(prompt=p, negative_prompt=NEG, do_classifier_free_guidance=True, device='cpu')
            out[k] = (pe.to(torch.bfloat16), ne.to(torch.bfloat16))
    del pipe; gc.collect()
    return out


def load_video_pipe():
    from diffusers import WanImageToVideoPipeline
    t = time.time()
    pipe = WanImageToVideoPipeline.from_pretrained(MODEL, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    print('video model loaded', round(time.time() - t), 's', flush=True)
    return pipe


def run(pipe, img, pe, ne, frames, steps, w, h, seed, guidance):
    t0 = [time.time()]
    def cb(p, i, ts, kw):
        print(f'  step {i + 1}/{steps}: {round(time.time() - t0[0])} s', flush=True); t0[0] = time.time()
        return kw
    with torch.inference_mode():
        return pipe(image=img, prompt_embeds=pe, negative_prompt_embeds=ne, height=h, width=w, num_frames=frames,
                    num_inference_steps=steps, guidance_scale=guidance,
                    generator=torch.Generator('cpu').manual_seed(seed), callback_on_step_end=cb).frames[0]


def main():
    from PIL import Image
    from diffusers.utils import export_to_video
    mode = sys.argv[1]
    if mode == 'speedtest':
        img = Image.open(sys.argv[2]).convert('RGB').resize((480, 832))
        e = enc({'t': 'a young man turns his head and smiles, small natural movement, camera still'})
        pipe = load_video_pipe()
        t = time.time()
        fr = run(pipe, img, *e['t'], frames=25, steps=3, w=480, h=832, seed=1, guidance=5.0)
        print('speedtest total', round(time.time() - t), 's for 3 steps, 25 frames, 480x832', flush=True)
        os.makedirs('build', exist_ok=True); export_to_video(fr, 'build/speedtest.mp4', fps=24)
        return
    d = sys.argv[2]
    spec = json.load(open(os.path.join(d, 'clips.json')))
    if mode == 'encode':
        out = enc({c['id']: c['prompt'] for c in spec['clips']})
        torch.save(out, os.path.join(d, 'build', 'wan_embeds.pt'))
        return
    emb = torch.load(os.path.join(d, 'build', 'wan_embeds.pt'))
    pipe = load_video_pipe()
    os.makedirs(os.path.join(d, 'build', 'clips'), exist_ok=True)
    w, h = spec.get('size', [480, 832])
    for c in spec['clips']:
        if c['id'] not in sys.argv[3].split(','):
            continue
        img = Image.open(os.path.join(d, 'build', 'img', c['image'] + '.png')).convert('RGB').resize((w, h))
        t = time.time()
        fr = run(pipe, img, *emb[c['id']], frames=c.get('frames', spec.get('frames', 49)),
                 steps=spec.get('steps', 20), w=w, h=h, seed=c.get('seed', 3), guidance=spec.get('guidance', 5.0))
        export_to_video(fr, os.path.join(d, 'build', 'clips', c['id'] + '.mp4'), fps=24)
        print(c['id'], 'done in', round(time.time() - t), 's', flush=True)
        gc.collect()


if __name__ == '__main__':
    main()
