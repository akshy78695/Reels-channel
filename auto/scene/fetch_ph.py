"""Download a curated set of free CC0 assets from Poly Haven (models, textures, HDRI skies) for detailed sets.

Run on GitHub (see .github/workflows/fetch-scene-assets.yml); the result is stored on the "scene-assets" branch so
builds don't download it every time. Poly Haven assets are CC0 (public domain): free for any use, no credit needed.
Usage: python fetch_ph.py OUTDIR
"""
import json, os, sys, time, urllib.request

API = 'https://api.polyhaven.com'
UA = {'User-Agent': 'reels-channel-asset-fetch/1.0'}
OUT = sys.argv[1]

MODEL_CATS = {'furniture', 'seating', 'table', 'storage', 'appliances', 'electronics', 'lighting', 'decorative',
              'plants', 'kitchen', 'containers', 'props', 'tools', 'food', 'industrial', 'outdoor', 'vehicle',
              'household', 'bathroom', 'shelves', 'misc', 'nature', 'rocks', 'street', 'office', 'clothing'}
TEX_CATS = {'brick', 'plaster', 'concrete', 'wall', 'floor', 'tiles', 'wood', 'road', 'asphalt', 'fabric', 'roofing',
            'metal', 'terrain', 'ground', 'stone', 'cobblestone', 'paving', 'man made'}
HDRI_CATS = {'urban', 'outdoor', 'indoor', 'night', 'sunrise-sunset', 'skies', 'clear', 'partly cloudy', 'overcast'}
MAX_MODEL = 25e6          # skip one model bigger than this (1k textures)
BUDGET = {'models': 650e6, 'textures': 200e6, 'hdris': 160e6}


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            print('retry', url, e); time.sleep(2 + i * 3)
    raise RuntimeError(url)


def jget(url):
    return json.loads(get(url))


def save(url, path):
    if os.path.exists(path):
        return os.path.getsize(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    b = get(url); open(path, 'wb').write(b)
    return len(b)


def main():
    index = {'models': {}, 'textures': {}, 'hdris': {}}
    # ---- models (1k glTF with its textures)
    used = 0
    allm = jget(f'{API}/assets?t=models')
    print(len(allm), 'models on Poly Haven')
    for aid, a in sorted(allm.items(), key=lambda kv: -kv[1].get('download_count', 0)):
        cats = set(c.lower() for c in a.get('categories', []))
        if not cats & MODEL_CATS:
            continue
        f = jget(f'{API}/files/{aid}')
        g = f.get('gltf', {}).get('1k', {}).get('gltf')
        if not g:
            continue
        size = g.get('size', 0) + sum(v.get('size', 0) for v in g.get('include', {}).values())
        if size > MAX_MODEL or used + size > BUDGET['models']:
            continue
        d = os.path.join(OUT, 'models', aid)
        save(g['url'], os.path.join(d, os.path.basename(g['url'].split('?')[0])))
        for rel, v in g.get('include', {}).items():
            save(v['url'], os.path.join(d, rel))
        used += size
        index['models'][aid] = {'name': a.get('name'), 'categories': a.get('categories'), 'tags': a.get('tags'),
                                'file': f"models/{aid}/{os.path.basename(g['url'].split('?')[0])}",
                                'dimensions_mm': a.get('dimensions'), 'polycount': a.get('polycount')}
    print('models', len(index['models']), f'{used / 1e6:.0f} MB')
    # ---- textures (1k colour, normal, roughness)
    used = 0
    for aid, a in sorted(jget(f'{API}/assets?t=textures').items(), key=lambda kv: -kv[1].get('download_count', 0)):
        cats = set(c.lower() for c in a.get('categories', []))
        if not cats & TEX_CATS:
            continue
        f = jget(f'{API}/files/{aid}')
        maps = {}
        for key, want in (('Diffuse', 'color'), ('nor_gl', 'normal'), ('Rough', 'rough')):
            j = f.get(key, {}).get('1k', {}).get('jpg') or f.get(key, {}).get('1k', {}).get('png')
            if j:
                maps[want] = j
        if 'color' not in maps:
            continue
        size = sum(m.get('size', 0) for m in maps.values())
        if used + size > BUDGET['textures']:
            break
        rec = {'name': a.get('name'), 'categories': a.get('categories'), 'tags': a.get('tags'),
               'dimensions_mm': a.get('dimensions')}
        for want, m in maps.items():
            ext = os.path.splitext(m['url'].split('?')[0])[1]
            p = f'textures/{aid}/{want}{ext}'
            save(m['url'], os.path.join(OUT, p)); rec[want] = p
        used += size
        index['textures'][aid] = rec
    print('textures', len(index['textures']), f'{used / 1e6:.0f} MB')
    # ---- HDRI skies (2k .hdr)
    used = 0
    for aid, a in sorted(jget(f'{API}/assets?t=hdris').items(), key=lambda kv: -kv[1].get('download_count', 0)):
        cats = set(c.lower() for c in a.get('categories', []))
        if not cats & HDRI_CATS:
            continue
        f = jget(f'{API}/files/{aid}')
        h = f.get('hdri', {}).get('2k', {}).get('hdr')
        if not h or used + h.get('size', 0) > BUDGET['hdris']:
            continue
        p = f'hdris/{aid}.hdr'
        save(h['url'], os.path.join(OUT, p)); used += h.get('size', 0)
        index['hdris'][aid] = {'name': a.get('name'), 'categories': a.get('categories'), 'tags': a.get('tags'),
                               'file': p}
    print('hdris', len(index['hdris']), f'{used / 1e6:.0f} MB')
    json.dump(index, open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
    open(os.path.join(OUT, 'LICENSE.txt'), 'w').write(
        'All assets in this branch come from Poly Haven (polyhaven.com) and are CC0 1.0 (public domain).\n')


if __name__ == '__main__':
    main()
