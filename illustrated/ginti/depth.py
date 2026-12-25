"""Depth maps (Depth Anything V2 Small, Apache 2.0). depth.py REEL_DIR ID,ID -> build/depth/ID.png (16 bit, white = near)"""
import sys, os, numpy as np, torch
from PIL import Image
from transformers import pipeline
d, ids = sys.argv[1], sys.argv[2].split(',')
os.makedirs(d + '/build/depth', exist_ok=True)
p = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf')
for k in ids:
    im = Image.open(f'{d}/build/img/{k}.png').convert('RGB')
    t = p(im)['predicted_depth'].squeeze().float()[None, None]
    t = torch.nn.functional.interpolate(t, size=(im.height, im.width), mode='bicubic')[0, 0].numpy()
    t = (t - t.min()) / (t.max() - t.min())
    Image.fromarray((t * 65535).astype(np.uint16)).save(f'{d}/build/depth/{k}.png'); print(k, flush=True)
