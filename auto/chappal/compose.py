"""Joins frames, camera moves, film look, floating dust, captions and sound: python compose.py FRAMES_DIR MIX.wav OUT.mp4   (ONLY=12,300 writes single stills)"""
import os, sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 24; F = lambda n, s: ImageFont.truetype(os.path.join(HERE, '..', 'assets', 'fonts', n + '.ttf'), s)
from shots import TL, LEN, BOX, PATCH, drawn, sm
END = 65.8; Y = (255, 206, 64); WH = (245, 245, 245); G = (150, 215, 225); RD = (255, 92, 78)
CAP = [(.15, .88, [('Roz raat...', WH)]), (.92, 3.40, [('meri chappal ', WH), ('KHUD MUD', Y), (' jaati hai', WH)]),
       (3.60, 6.30, [('Nani: chappal ka munh ', WH), ('PALANG', Y), (' ki taraf ho', WH)]), (6.62, 8.30, [('toh raat ko koi use ', WH), ('PEHANKAR', Y), ('...', WH)]), (8.40, 9.80, [('tumhare ', WH), ('PAAS AATA HAI', Y)]),
       (10.05, 10.74, [('Pehli raat', WH)]), (10.80, 12.05, [('chappal sirf ', WH), ('mudi thi', Y)]), (12.35, 13.10, [('Doosri raat...', WH)]), (13.15, 15.1, [('wo ', WH), ('DO KADAM', Y), (' aage thi', WH)]),
       (15.40, 16.05, [('Aaj...', WH)]), (16.20, 18.85, [('wo palang se bas ', WH), ('EK KADAM', Y), (' door thi', WH)]),
       (19.05, 20.75, [('Maine chappal ', WH), ('BAAHAR', Y), (' phenki', WH)]), (20.95, 22.2, [('aur ', WH), ('KUNDI', Y), (' laga di', WH)]),
       (22.70, 24.2, [('Raat ke ', WH), ('TEEN BAJE', Y)]), (25.10, 26.3, [('Aawaz... ', WH), ('PHIR AAYI', Y)]), (26.70, 28.75, [('Par meri chappal toh ', WH), ('BAAHAR THI!', Y)]),
       (29.05, 30.35, [('Phir maine neeche dekha', WH)]), (30.60, 31.9, [('GOLU', Y), (' ki chappal', WH)]), (32.20, 33.55, [('Mera ', WH), ('chhota bhai', Y), (' so raha tha', WH)]), (33.95, 34.62, [('aur wo...', WH)]), (34.75, 36.3, [('USI KI TARAF', Y), (' aa rahi thi', WH)]),
       (36.70, 38.15, [('Maine Golu ki chappal uthai', WH)]), (38.30, 39.8, [('aur ', WH), ('APNI TARAF', Y), (' rakh li', WH)]),
       (40.00, 41.75, [('Wo ghoomkar ', WH), ('MERE PAAS', Y), (' aayi', WH)]), (42.75, 43.6, [('aur ', WH), ('RUK GAYI', Y)]),
       (46.75, 47.35, [('Subah', WH)]), (47.45, 48.95, [('chappal ', WH), ('DARWAZE', Y), (' ki taraf thi', WH)]), (49.15, 49.85, [('Mujhe laga...', WH)]), (50.00, 50.85, [('wo ', WH), ('CHALI GAYI', Y)]),
       (51.15, 51.75, [('Didi...', G)]), (51.85, 52.74, [('tumhare pair', G)]), (52.80, 54.05, [('ULTE', Y), (' kyon hain?', G)]),
       (54.75, 56.6, [('Wo chappal pehanne ', WH), ('nahi aayi thi', Y)]), (57.85, 58.4, [('Wo...', RD)]), (58.55, 60.1, [('MUJHE', Y), (' pehanne aayi thi', RD)]),
       (60.55, 61.5, [('Tumhari chappal...', RD)]), (61.65, 62.95, [('KIS TARAF', Y), (' hai?', RD)])]
# camera moves added on the finished picture: (zoom from, to, look-at x, y from, x, y to), as parts of the frame
CAM = {'a1': (1.02, 1.13, .55, .52, .58, .60), 'a2': (1.02, 1.09, .5, .5, .58, .52), 'a3': (1.03, 1.12, .5, .56, .5, .58), 'a4': (1.0, 1.10, .5, .5, .5, .52), 'a5': (1.04, 1.12, .5, .5, .52, .54), 'a6': (1.10, 1.04, .5, .5, .5, .47), 'a7': (1.03, 1.12, .5, .5, .47, .48), 'a8': (1.03, 1.14, .5, .5, .52, .46), 'a9': (1.03, 1.15, .5, .56, .5, .66), 'a11': (1.045, 1.10, .5, .475, .54, .55), 'a12': (1.03, 1.07, .5, .5, .5, .54), 'a13': (1.07, 1.16, .5, .54, .48, .57), 'a14': (1.02, 1.12, .5, .5, .58, .52), 'a15': (1.03, 1.12, .55, .52, .58, .60), 'a16': (1.02, 1.09, .5, .5, .5, .46), 'a19': (1.05, 1.22, .56, .56, .60, .64)}
GAIN = {'a14': 1.35, 'a2': 1.15, 'a16': 1.12, 'a17': 1.25, 'a18': 1.15}
_MAP = {}


def text(im, parts, y, size, font='Poppins-Bold', maxw=940, a=1.0):
    d = ImageDraw.Draw(im); f = F(font, size); tw = sum(d.textlength(t, font=f) for t, _ in parts); lines = [parts]
    if tw > maxw:                                   # break into two lines at the word nearest the middle
        ws = [(w, c) for t, c in parts for w in t.split(' ') if w]; best = min(range(1, len(ws)), key=lambda k: abs(sum(d.textlength(w + ' ', font=f) for w, _ in ws[:k]) - sum(d.textlength(w + ' ', font=f) for w, _ in ws[k:]))); lines = [[(w + ' ', c) for w, c in ws[:best]], [(w + ' ', c) for w, c in ws[best:]]]; lines = [l[:-1] + [(l[-1][0].rstrip(), l[-1][1])] for l in lines]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); tx = Image.new('RGBA', im.size, (0, 0, 0, 0)); dt = ImageDraw.Draw(tx)
    for i, l in enumerate(lines):
        x = (W - sum(dt.textlength(t, font=f) for t, _ in l)) / 2; yy = y + (i - (len(lines) - 1) / 2) * size * 1.22
        for t, c in l: ds.text((x, yy), t, font=f, fill=(0, 0, 0, 235), anchor='lm', stroke_width=7, stroke_fill=(0, 0, 0, 235)); dt.text((x, yy), t, font=f, fill=(*c, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255)); x += dt.textlength(t, font=f)
    sh = sh.filter(ImageFilter.GaussianBlur(7)); sh.alpha_composite(tx)
    if a < 1: sh.putalpha(sh.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(sh)


yy_, xx_ = np.mgrid[0:H, 0:W]; VIG = (1 - .42 * np.clip((((xx_ - W / 2) / (W * .72)) ** 2 + ((yy_ - H * .48) / (H * .66)) ** 2) - .28, 0, 1))[..., None].astype(np.float32)
rg = np.random.default_rng(5); MO = [(rg.random(), rg.random(), rg.uniform(1.2, 3.4), rg.uniform(.25, 1), rg.random(3) * 6.28) for _ in range(46)]


CAPY = {'a1': 860, 'a4': 790, 'a19': 860, 'a15': 860, 'a5': 700, 'a11': 850}          # captions move up where the slippers would sit under them


def picture(src, n, f):
    """One finished 3D frame: the moving part laid over the still part."""
    d = _MAP.setdefault(n, drawn(n)); q = os.path.join(src, f'{n}_{d[f]:04d}.png'); im = Image.open(q).convert('RGB')
    if n in PATCH and os.path.exists(q := os.path.join(src, 'patch', f'{n}_{d[f]:04d}.png')): return lay_over(im, Image.open(q).convert('RGB'), PATCH[n])
    if n not in BOX: return im
    if n == 'a4': k = sorted(set(d)); pl = k[0] if d[f] < k[-2] else d[f]
    elif n == 'a11' and d[f] / FPS > 1.7: pl = max(d)          # slippers have left the bottom edge: use the emptier still
    else: pl = d[0]
    bg = Image.open(os.path.join(src, 'plate', f'{n}_{pl:04d}.png')).convert('RGB'); return lay_over(bg, im, BOX[n])


def lay_over(bg, im, box):
    x0, y0, x1, y1 = box; w, h = bg.size; ox, oy = round(x0 * w), h - round(y1 * h); a = np.ones((im.size[1], im.size[0]), np.float32); e = 14; r = np.linspace(0, 1, e)
    if ox > 0: a[:, :e] *= r
    if x1 < 1: a[:, -e:] *= r[::-1]
    if y1 < 1: a[:e] *= r[:, None]
    if y0 > 0: a[-e:] *= r[::-1][:, None]
    bg.paste(im, (ox, oy), Image.fromarray((a * 255).astype(np.uint8))); return bg


def frame(i):
    src, tmp = os.environ['FRAMES'], os.environ['TMPF']; t = i / FPS; s = next(((n, a, b) for n, a, b in TL if round(a * FPS) <= i < round(b * FPS)), None); rng = np.random.default_rng(i)
    if s:
        n, a, b = s; f = i - round(a * FPS); q = f / FPS; im = picture(src, n, f); w, h = im.size; u = q / (b - a); shx, shy = .0022 * math.sin(t * 1.7) + .0011 * math.sin(t * 4.1 + 2), .0014 * math.sin(t * 1.3 + 1) + .0008 * math.sin(t * 3.7)
        if n == 'a10': k = sm(.45, 1.35, q); z = 1.55 - .30 * k + .10 * sm(1.3, 3.1, q); cx, cy = .64 - .24 * k, .30 + .26 * k
        elif n in CAM: z0, z1, xa, ya, xb, yb = CAM[n]; z = z0 + (z1 - z0) * u; cx, cy = xa + (xb - xa) * u, ya + (yb - ya) * u
        else: z, cx, cy = 1.0, .5, .5
        if n == 'a4': z += (0, .03, .06)[0 if q < 2.25 else 1 if q < 4.62 else 2]
        if n in CAM or n == 'a10':
            for hit_, amp in ((9.42, .006), (12.12, .008), (14.48, .012), (17.9, .005), (18.68, .010), (21.98, .010), (33.5, .004), (34.05, .004), (35.62, .006), (36.15, .006), (40.62, .006), (41.32, .008)):          # each step shakes the picture a little
                if 0 <= t - hit_ < .3: shy += amp * math.exp(-(t - hit_) * 14) * math.cos((t - hit_) * 60)
            cx, cy = cx + shx, cy + shy; hw, hh = .5 / z, .5 / z; cx = min(1 - hw, max(hw, cx)); cy = min(1 - hh, max(hh, cy)); im = im.resize((W, H), Image.LANCZOS, box=((cx - hw) * w, (cy - hh) * h, (cx + hw) * w, (cy + hh) * h))
        else: im = im.resize((W, H), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2)); x = np.asarray(im).astype(np.float32)
        small = im.resize((W // 8, H // 8), Image.BILINEAR); bb = np.clip(np.asarray(small).astype(np.float32) - 120, 0, 255); bl = Image.fromarray(np.clip(bb, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BICUBIC); x = x + np.asarray(bl).astype(np.float32) * .45
        if n != 'a20':                               # dust in the light
            dm = np.zeros((H, W), np.float32); warm = n in ('a15', 'a16', 'a17', 'a18')
            for px, py, r, br, ph in MO:
                X = ((px + .03 * math.sin(t * .35 + ph[0]) + t * .004 * (br - .5)) % 1) * W; Yy = ((py + .025 * math.sin(t * .28 + ph[1]) + t * .006) % 1) * H; x0, y0 = int(X), int(Yy)
                if 8 < x0 < W - 9 and 8 < y0 < H - 9: g_ = np.exp(-((np.arange(x0 - 8, x0 + 9) - X) ** 2)[None] / (2 * r * r) - ((np.arange(y0 - 8, y0 + 9) - Yy) ** 2)[:, None] / (2 * r * r)); dm[y0 - 8:y0 + 9, x0 - 8:x0 + 9] += g_ * br * (.6 + .4 * math.sin(t * 1.1 + ph[2]))
            lm = np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)).astype(np.float32).mean(2); x = x + (dm * np.clip(8 + lm * .55, 0, 70))[..., None] * np.array((1, .9, .72) if warm else (.75, .88, 1), np.float32)
        x = x * GAIN.get(n, 1) * VIG
        if n == 'a20': dx, dy = rng.integers(-16, 17, 2); x = np.asarray(Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).resize((W + 56, H + 100), Image.LANCZOS).crop((28 - dx, 50 - dy, 28 - dx + W, 50 - dy + H))).astype(np.float32).copy(); c_ = 8; x[:, c_:, 0] = x[:, :-c_, 0].copy(); x[:, :-c_, 2] = x[:, c_:, 2].copy()
    else: x = np.zeros((H, W, 3), np.float32)
    g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); g = np.asarray(Image.fromarray(g).resize((W, H), Image.BILINEAR)); lum = x.mean(2) / 255; x = x + (g * (3.0 + 4 * np.sqrt(np.clip(lum, 0, 1))) * (1 if s else .35))[..., None]
    im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).convert('RGBA')
    if s and t < 57.6: text(im, [('CHAPPAL PALANG KI TARAF ', WH), ('MAT RAKHNA.', Y)], 212, 44, maxw=1010, a=.92)
    for a, b, p in CAP:
        if a - .02 <= t < b: text(im, p, next((CAPY[n] for n, a_, b_ in TL if a_ <= a + .05 < b_ and n in CAPY), 1395), 70, a=min(1, (t - a + .06) / .1))
    if t >= 63.5:
        q = t - 63.5
        if q > .30: text(im, [('Abhi dekho...', WH)], 850, 70, a=min(1, (q - .30) / .2)); text(im, [('TUMHARI CHAPPAL', WH)], 960, 76, a=min(1, (q - .30) / .2)); text(im, [('KIS TARAF HAI?', Y)], 1060, 88, a=min(1, (q - .30) / .2))
    im.convert('RGB').save(os.path.join(tmp, f'{i:05d}.jpg'), quality=96, subsampling=0); return i


if __name__ == '__main__':
    fr, mix, out = sys.argv[1:4]; os.environ['FRAMES'] = fr
    if os.environ.get('ONLY'): os.environ['TMPF'] = out; os.makedirs(out, exist_ok=True); [frame(int(q)) for q in os.environ['ONLY'].split(',')]; sys.exit()
    tmp = '/tmp/chappal_c'; os.makedirs(tmp, exist_ok=True); os.environ['TMPF'] = tmp; n = round(END * FPS)
    for f in os.listdir(tmp): os.unlink(os.path.join(tmp, f))
    with ProcessPoolExecutor(4) as ex: list(ex.map(frame, range(n), chunksize=8))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', tmp + '/%05d.jpg', '-i', mix, '-t', str(END), '-af', 'volume=1.7dB,aresample=192000,alimiter=limit=0.70:level=false,aresample=48000', '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-maxrate', '4200k', '-bufsize', '9M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
