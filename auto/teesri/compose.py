"""Joins frames, camera moves, film look, floating dust, captions and sound: python compose.py FRAMES_DIR MIX.wav OUT.mp4   (ONLY=12,300 writes single stills)"""
import os, sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 24; F = lambda n, s: ImageFont.truetype(os.path.join(HERE, '..', 'assets', 'fonts', n + '.ttf'), s)
from tl import TL, END
from parts import BOX, LEN, drawn
Y = (255, 206, 64); WH = (245, 245, 245); G = (150, 215, 225); RD = (255, 92, 78)
# Naina tells it in white and yellow; the Maa beside her is red; the Maa outside the door is blue
CAP = [(.15, .88, [('Maa ne', WH)]), (.95, 2.30, [('mera ', WH), ('MUNH DABA', Y), (' rakha hai', WH)]), (2.34, 3.05, [('Naina?', G)]),
       (3.10, 4.25, [('aur ', WH), ('MAA HI', Y)]), (4.35, 5.65, [('BAAHAR', Y), (' se bula rahi hai', WH)]),
       (5.85, 7.50, [('Gaon ka ek hi ', WH), ('niyam', Y), (' hai', WH)]), (7.65, 9.20, [('raat ko koi naam le...', WH)]), (9.35, 11.85, [('toh ', WH), ('TEESRI AWAAZ', Y), (' se pehle mat bolna', WH)]), (12.0, 12.75, [('Wo sirf...', WH)]), (12.85, 14.7, [('DO BAAR', Y), (' bula sakti hai', WH)]),
       (14.95, 15.80, [('Naina...', RD)]), (16.0, 16.6, [('chup.', RD)]), (16.8, 18.0, [('Wo ', RD), ('MAIN NAHI', Y), (' hoon', RD)]),
       (18.5, 20.3, [('Naina... ', G), ('darwaza khol', Y)]),
       (21.6, 22.3, [('Dekha?', RD)]), (22.5, 23.9, [('Bas ', RD), ('DO BAAR', Y)]), (24.2, 25.75, [('Ab so ja, Naina', RD)]),
       (26.05, 27.9, [('Par Maa ka haath...', WH)]), (28.0, 29.6, [('ab bhi ', WH), ('MERE MUNH', Y), (' par hai', WH)]), (29.85, 30.95, [('Aur unki ', WH), ('choodiyan', Y)]), (31.1, 32.5, [('BAJ', Y), (' kyon nahi rahin?', WH)]),
       (33.75, 34.45, [('NAINA!', G)]), (34.55, 36.1, [('Andar ', G), ('TERE SAATH', Y), (' kaun hai?', G)]),
       (36.7, 37.4, [('Teesri...', WH)]), (37.5, 38.4, [('AWAAZ', Y)]),
       (38.8, 39.4, [('Maa...', WH)]), (39.5, 40.1, [('ek baar', WH)]), (40.2, 41.6, [('MERA NAAM', Y), (' lo na', WH)]),
       (45.75, 46.48, [('Wo ', WH), ('DO BAAR', Y)]), (46.50, 47.38, [('LE CHUKI HAI', Y)]),
       (50.5, 52.45, [('Bas... bas, ', G), ('main hoon', Y)]),
       (54.7, 55.35, [('Maa...', WH)]), (55.4, 57.2, [('wo ', WH), ('MAIN NAHI', Y), (' hoon', WH)]),
       (57.9, 58.5, [('Aaj raat', WH)]), (58.6, 60.1, [('koi ', WH), ('TUMHARA NAAM', Y), (' le...', WH)]), (60.9, 62.6, [('toh ', WH), ('GINNA', Y)])]
# camera moves added on the finished picture: (zoom from, to, look-at x, y from, x, y to), as parts of the frame
CAM = {'t1': (1.05, 1.15, .54, .52, .56, .54), 't2': (1.03, 1.12, .5, .5, .5, .62), 't3': (1.03, 1.10, .5, .5, .52, .42), 't18': (1.14, 1.04, .5, .55, .5, .52), 't19': (1.04, 1.16, .5, .5, .5, .60), 't4': (1.04, 1.13, .5, .5, .46, .52), 't5': (1.04, 1.12, .5, .5, .48, .52), 't6': (1.03, 1.17, .5, .5, .42, .50), 't7': (1.04, 1.12, .5, .5, .56, .48), 't20': (1.05, 1.15, .5, .5, .42, .58), 't8': (1.03, 1.10, .5, .5, .5, .55), 't9': (1.03, 1.14, .5, .5, .52, .50), 't10': (1.03, 1.16, .5, .5, .5, .48), 't11': (1.03, 1.16, .5, .5, .5, .55), 't12': (1.06, 1.10, .5, .5, .5, .5), 't13': (1.03, 1.14, .5, .5, .5, .47), 't14': (1.03, 1.14, .5, .5, .58, .5), 't15': (1.03, 1.22, .5, .5, .42, .50), 't16': (1.03, 1.13, .5, .5, .5, .44), 't17': (1.03, 1.18, .5, .5, .5, .48)}
GAIN = {'t8': 1.35, 't3': 1.15, 't19': 1.15, 't15': 1.15}
HITS = ((20.35, .006), (32.85, .010), (33.15, .010), (33.45, .016), (45.5, .010), (47.52, .008), (52.5, .005), (60.6, .014), (63.72, .008), (64.16, .010))
LAMP = ('t1', 't3', 't18', 't4', 't6', 't7', 't20', 't9', 't10', 't11', 't13', 't14', 't16', 't17')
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


CAPY = {}


def picture(src, n, f):
    """One finished 3D frame: the moving part laid over the still part."""
    d = _MAP.setdefault(n, drawn(n)); q = os.path.join(src, f'{n}_{d[f]:04d}.png'); im = Image.open(q).convert('RGB')
    if n not in BOX: return im
    pl = d[0]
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
        if n in CAM: z0, z1, xa, ya, xb, yb = CAM[n]; z = z0 + (z1 - z0) * u; cx, cy = xa + (xb - xa) * u, ya + (yb - ya) * u
        else: z, cx, cy = 1.0, .5, .5
        if n in CAM:
            for hit_, amp in HITS:          # each bang shakes the picture a little
                if 0 <= t - hit_ < .3: shy += amp * math.exp(-(t - hit_) * 14) * math.cos((t - hit_) * 60)
            cx, cy = cx + shx, cy + shy; hw, hh = .5 / z, .5 / z; cx = min(1 - hw, max(hw, cx)); cy = min(1 - hh, max(hh, cy)); im = im.resize((W, H), Image.LANCZOS, box=((cx - hw) * w, (cy - hh) * h, (cx + hw) * w, (cy + hh) * h))
        else: im = im.resize((W, H), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2)); x = np.asarray(im).astype(np.float32)
        small = im.resize((W // 8, H // 8), Image.BILINEAR); bb = np.clip(np.asarray(small).astype(np.float32) - 120, 0, 255); bl = Image.fromarray(np.clip(bb, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BICUBIC); x = x + np.asarray(bl).astype(np.float32) * .45
        if True:                               # dust in the light
            dm = np.zeros((H, W), np.float32); warm = n in LAMP
            for px, py, r, br, ph in MO:
                X = ((px + .03 * math.sin(t * .35 + ph[0]) + t * .004 * (br - .5)) % 1) * W; Yy = ((py + .025 * math.sin(t * .28 + ph[1]) + t * .006) % 1) * H; x0, y0 = int(X), int(Yy)
                if 8 < x0 < W - 9 and 8 < y0 < H - 9: g_ = np.exp(-((np.arange(x0 - 8, x0 + 9) - X) ** 2)[None] / (2 * r * r) - ((np.arange(y0 - 8, y0 + 9) - Yy) ** 2)[:, None] / (2 * r * r)); dm[y0 - 8:y0 + 9, x0 - 8:x0 + 9] += g_ * br * (.6 + .4 * math.sin(t * 1.1 + ph[2]))
            lm = np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)).astype(np.float32).mean(2); x = x + (dm * np.clip(8 + lm * .55, 0, 70))[..., None] * np.array((1, .9, .72) if warm else (.75, .88, 1), np.float32)
        fl = 1 + (.045 * math.sin(t * 11.3) * math.sin(t * 4.1 + 1) + .035 * math.sin(t * 23.1 + .7) * math.sin(t * 2.3)) * (n in LAMP); x = x * GAIN.get(n, 1) * VIG * np.array((fl, 1 + (fl - 1) * .85, 1 + (fl - 1) * .5), np.float32)          # the lantern flickers
    else: x = np.zeros((H, W, 3), np.float32)
    g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); g = np.asarray(Image.fromarray(g).resize((W, H), Image.BILINEAR)); lum = x.mean(2) / 255; x = x + (g * (3.0 + 4 * np.sqrt(np.clip(lum, 0, 1))) * (1 if s else .35))[..., None]
    im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).convert('RGBA')
    if s and t < 60.2: text(im, [('TEESRI AWAAZ SE PEHLE ', WH), ('MAT BOLNA.', Y)], 212, 46, maxw=1010, a=.92)
    for a, b, p in CAP:
        if a - .02 <= t < b: text(im, p, next((CAPY[n] for n, a_, b_ in TL if a_ <= a + .05 < b_ and n in CAPY), 1395), 70, a=min(1, (t - a + .06) / .1))
    if t >= 62.8:
        q = t - 62.8
        if q > .25: k = min(1, (q - .25) / .2); text(im, [('Aaj tumhe kisne', WH)], 850, 74, a=k); text(im, [('DO BAAR', Y)], 965, 110, a=k); text(im, [('bulaya?', WH)], 1080, 74, a=k)
    im.convert('RGB').save(os.path.join(tmp, f'{i:05d}.jpg'), quality=96, subsampling=0); return i


if __name__ == '__main__':
    fr, mix, out = sys.argv[1:4]; os.environ['FRAMES'] = fr
    if os.environ.get('ONLY'): os.environ['TMPF'] = out; os.makedirs(out, exist_ok=True); [frame(int(q)) for q in os.environ['ONLY'].split(',')]; sys.exit()
    tmp = '/home/user/cmp'; os.makedirs(tmp, exist_ok=True); os.environ['TMPF'] = tmp; n = round(END * FPS)
    for f in os.listdir(tmp): os.unlink(os.path.join(tmp, f))
    with ProcessPoolExecutor(4) as ex: list(ex.map(frame, range(n), chunksize=8))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', tmp + '/%05d.jpg', '-i', mix, '-t', str(END), '-af', 'volume=1.7dB,aresample=192000,alimiter=limit=0.70:level=false,aresample=48000', '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-maxrate', '4200k', '-bufsize', '9M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
