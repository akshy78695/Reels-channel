"""Copy the parts of the MakeHuman system asset pack (CC0) that the reels use, with textures shrunk to 1024 px.

usage: python trim_assets.py <unzipped system pack dir> <out dir> [unzipped extra CC0 pack dir ...]
Extra packs (dresses, skirts, pants, beards) add their clothes/ folders to out/clothes.
"""
import os, shutil, sys
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
extras = sys.argv[3:]
# find the folder that holds skins/, hair/, clothes/ ...
root = src
for dp, dn, fn in os.walk(src):
    if 'skins' in dn and 'clothes' in dn:
        root = dp; break
print('pack root', root, sorted(os.listdir(root)))
KEEP_DIRS = ('skins', 'eyes', 'eyebrows', 'eyelashes', 'hair', 'clothes', 'teeth', 'tongue', 'proxymeshes')
n = 0
jobs = [(os.path.join(root, d), root) for d in KEEP_DIRS]
for e in extras:
    for dp, dn, fn in os.walk(e):
        if os.path.basename(dp) == 'clothes':
            jobs.append((dp, os.path.dirname(dp)))
            print('extra clothes', dp, sorted(dn))
            break
for s, base in jobs:
    if not os.path.isdir(s):
        print('missing', s); continue
    for dp, dn, fn in os.walk(s):
        rel = os.path.relpath(dp, base)
        os.makedirs(os.path.join(out, rel), exist_ok=True)
        for f in fn:
            a = os.path.join(dp, f); b = os.path.join(out, rel, f)
            low = f.lower()
            if low.endswith(('.png', '.jpg', '.jpeg', '.tga', '.tif', '.tiff')):
                try:
                    im = Image.open(a)
                    if max(im.size) > 1024:
                        im.thumbnail((1024, 1024))
                    if low.endswith(('.tga', '.tif', '.tiff')):
                        b = os.path.splitext(b)[0] + '.png'
                    im.save(b)
                except Exception as e:
                    print('copy as is', a, e); shutil.copy(a, b)
            elif low.endswith('.thumb'):
                continue
            else:
                shutil.copy(a, b)
            n += 1
open(os.path.join(out, 'LICENSE.txt'), 'w').write(
    'MakeHuman system assets, CC0 1.0 (public domain), by the MakeHuman team.\n'
    'Source: https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html\n'
    'Extra CC0 community packs (clothes folder): dress01, shirts01, skirts01, pants01, bodyparts05, by their\n'
    'authors as listed on https://static.makehumancommunity.org/assets/assetpacks.html\n'
    'Textures shrunk to at most 1024 px for these reels.\n')
print('kept', n, 'files')
