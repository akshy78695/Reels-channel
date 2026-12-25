"""Puts makeover reel 1 together: frames -> 1080x1920 with captions, the bed counter and the last card, plus mix.wav.
usage: python compose.py <frames dir> <out.mp4> [step]   (step 2 = quick look with every second frame)"""
import json, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, '..', '..', 'assets', 'fonts'); T = json.load(open(H + '/timing.json')); C = json.load(open(H + '/captions.json'))
W, HH = 1080, 1920; fd, out = sys.argv[1:3]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
S0 = {}; t = 0
for k, n in T.items(): S0[k] = t; t += n
total = t; YEL = (255, 214, 64); WHITE = (255, 255, 255)
font = lambda s, w='Bold': ImageFont.truetype(f'{F}/Poppins-{w}.ttf', s)
COLS = [(35, 160, 145), (245, 160, 40), (165, 140, 215), (60, 105, 200), (240, 120, 150), (205, 30, 50)]   # me, Chhotu, Dadi, Papa, Gudiya, Maa
def wrap(words, f, mw):
    L = [[]]
    for w in words:
        if L[-1] and f.getlength(' '.join(L[-1] + [w])) > mw: L.append([])
        L[-1].append(w)
    if len(L) == 2:                       # two lines: split them as evenly as possible
        k = min(range(1, len(words)), key=lambda i: max(f.getlength(' '.join(words[:i])), f.getlength(' '.join(words[i:])))); L = [words[:k], words[k:]]
    return L
def text_img(txt, size, mw=900, base=WHITE, hi=YEL, stroke=9):
    f = font(size); L = wrap(txt.split(), f, mw); lh = int(size * 1.18); im = Image.new('RGBA', (W, lh * len(L) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i, ws in enumerate(L):
        x = (W - f.getlength(' '.join(ws))) / 2; y = 24 + i * lh
        for w in ws:
            up = w.strip('.,?!"').isupper() and len(w.strip('.,?!"')) > 1
            ds.text((x, y + 6), w, font=f, fill=(0, 0, 0, 190), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 190)); d.text((x, y), w, font=f, fill=hi if up else base, stroke_width=stroke, stroke_fill=(18, 14, 12)); x += f.getlength(w + ' ')
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)), im)
def paste(fr, im, cx, cy, s=1.0, a=1.0):
    if s != 1.0: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    fr.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)
caps = [(int(c[0] * 30), int(c[1] * 30), text_img(c[2], 88 if len(c[2]) < 24 else 78)) for c in C]
def counter(n, flash=0):
    im = Image.new('RGBA', (560, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((6, 6, 554, 124), 58, fill=(20, 16, 14, 205), outline=(255, 214, 64, 255) if flash else (255, 255, 255, 60), width=5 if flash else 3)
    f = font(50); d.text((42, 28), 'BISTAR', font=f, fill=WHITE); d.text((250, 28), f'{n}/6', font=f, fill=YEL)
    for i in range(6):
        x = 366 + i * 28; d.ellipse((x, 54, x + 21, 75), fill=(*COLS[i], 255) if i < n else (90, 84, 80, 255), outline=(255, 255, 255, 255 if i < n else 90), width=2)
    return im
fr_of = lambda s, i, e=False: int([c for c in C if c[3] == s][i][1 if e else 0] * 30)
ups = [(S0['s05'], 0), (fr_of('s05', 3) - 5, 2), (fr_of('s06', 2) + 14, 3), (fr_of('s07', 3) + 18, 4), (fr_of('s08', 3) - 3, 5), (fr_of('s11', 2), 6)]
CI = {n: (counter(n), counter(n, 1)) for _, n in ups}
def count_at(f):
    if not (S0['s05'] <= f < S0['s09b'] or S0['s10a'] <= f < S0['s12']): return None
    a, n = [u for u in ups if u[0] <= f][-1]; k = f - a; return CI[n][1 if n and k < 14 else 0], 1 + (.22 * np.exp(-k / 4) if n else 0)
hook = text_img('6 LOG', 120), text_img('1 PALANG', 120)
endc = [text_img('Ye reel usko bhejo jiski MAA LADIES hai', 80), None, text_img('Follow: @ek.tha.kissa', 46, stroke=6), text_img('Tumhare ghar mein sabse kam jagah KISKI hai?', 58, stroke=7)]
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(30 / step), '-i', '-', '-i', H + '/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
NIGHT = {'s01', 's02', 's03a', 's03b', 's03c', 's03d', 's04a', 's12'}; L_ = np.arange(256) / 255.
LUT = {False: (255 * (L_ ** 1.06)).astype(np.float32), True: (255 * np.clip(1.06 * L_ ** .80, 0, 1)).astype(np.float32)}   # lift the night shots so faces read on a phone
Q14 = fr_of('s14', 1, True) + 4   # the closing question starts here, so the last caption is gone by then
miss = []; last = None; yy, xx = np.mgrid[0:HH, 0:W]; vig = (1 - .16 * np.clip((((xx / W - .5) * 1.5) ** 2 + ((yy / HH - .5) * 1.5) ** 2) - .25, 0, 1))[..., None].astype(np.float32); g = 0
for s, n in T.items():
    for i in range(1, n + 1):
        f = S0[s] + i - 1
        if f % step: continue
        q = next((x for x in (f'{fd}/{s}_{i:04d}.jpg', f'{fd}/{s}_{i:04d}.png') if os.path.exists(x)), None)
        if q: last = Image.open(q).convert('RGB').resize((W, HH), Image.LANCZOS)
        else: miss.append((s, i))
        im = Image.fromarray((LUT[s in NIGHT][np.asarray(last)] * vig).clip(0, 255).astype(np.uint8))
        for a, b, c in caps:
            if a - 1 <= f < min(b + 7, Q14) and not any(a2 - 1 <= f for a2, _, _ in caps if a2 > a): k = f - a + 1; paste(im, c, W / 2, 1400, .72 + .28 * min(1, k / 3) + (.05 * np.exp(-((k - 4) / 1.5) ** 2)))
        if s == 's02':
            a = fr_of('s02', 1); b = fr_of('s02', 2)
            if f >= a: k = f - a; paste(im, hook[0], W / 2, 250, 1 + .3 * np.exp(-k / 2.5))
            if f >= b: k = f - b; paste(im, hook[1], W / 2, 390, 1 + .3 * np.exp(-k / 2.5))
        r = count_at(f)
        if r: paste(im, r[0], W / 2, 235, r[1])
        if s == 's14':
            a = fr_of('s14', 1)   # the big line lands with the punch, not before it
            for j, (e, y) in enumerate(zip(endc[:1], (290,))):
                k = f - a - j * 14
                if k >= 0: paste(im, e, W / 2, y, 1 + .2 * np.exp(-k / 3), min(1, k / 4 + .3))
            k = f - Q14
            if k >= 0: paste(im, endc[3], W / 2, 1400, 1 + .15 * np.exp(-k / 3)); paste(im, endc[2], W / 2, 500)
        p.stdin.write(im.tobytes()); g += 1
p.stdin.close(); p.wait(); print(g, 'frames written; missing', len(miss), miss[:12])
