"""Puts the frames, film look, captions and sound together: python compose.py FRAMES_DIR MIX.wav OUT.mp4"""
import os, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 24; F = lambda n, s: ImageFont.truetype(os.path.join(HERE, '..', 'assets', 'fonts', n + '.ttf'), s)
from shots import TL
END = 67.6; Y = (255, 206, 64); WH = (245, 245, 245); G = (150, 215, 225)
# (from, to, [(words, colour)...], voice)
CAP = [(.30, 2.05, [('Maine ', WH), ('SAANS', Y), (' rok rakhi thi', WH)]), (2.10, 2.78, [('phir bhi...', WH)]), (2.82, 4.55, [('kamre mein koi ', WH), ('saans le raha tha', Y)]),
       (4.80, 7.05, [('Malik ne ek hi baat kahi thi', WH)]), (7.12, 8.02, [('Raat ko ', WH), ('LIGHT', Y), (' jaaye...', WH)]), (8.36, 9.45, [('toh ', WH), ('SAANS ROK LENA', Y)]),
       (9.62, 10.55, [('Wo ', WH), ('ANDHI', Y), (' hai', WH)]), (10.74, 12.05, [('Saans se ', WH), ('DHOONDHTI', Y), (' hai', WH)]),
       (12.36, 13.95, [('Us shaam ', WH), ('MAA', Y), (' gaon se aayi thi', WH)]), (14.02, 14.98, [('Kuch ', WH), ('boli nahi', Y)]), (15.05, 16.75, [('Bas... mere paas let gayi', WH)]),
       (17.00, 17.86, [('Theek ', WH), ('TEEN BAJE', Y)]), (17.92, 18.75, [('LIGHT GAYI', Y)]), (19.22, 20.35, [('Maine ', WH), ('saans rok li', Y)]),
       (20.58, 21.85, [('Par Maa toh so rahi thi', WH)]), (22.05, 23.15, [('Wo ', WH), ('SAANS LEGI', Y), ('...', WH)]), (23.32, 24.25, [('toh wo ', WH), ('SUN LEGI', Y)]),
       (24.50, 26.55, [('Maine Maa ki naak ke neeche ungli rakhi', WH)]), (26.70, 28.45, [('Saans... ', WH), ('THI HI NAHI', Y)]),
       (28.75, 30.52, [('Aur jo saans main sun raha tha...', WH)]), (30.60, 32.5, [('wo ', WH), ('PALANG KE NEECHE', Y), (' se aa rahi thi', WH)]),
       (33.15, 33.78, [('Beta...', G)]), (33.85, 35.35, [('saans mat lena', G)]), (35.45, 37.05, [('Jo tere paas leti hai...', G)]), (37.15, 38.5, [('wo ', G), ('MAIN NAHI HOON', Y)]),
       (42.60, 43.85, [('Mera ', WH), ('DUM', Y), (' ghut raha tha', WH)]), (44.00, 45.60, [('Wo mere munh ke paas aakar...', WH)]), (45.72, 46.7, [('RUK GAYI', Y)]),
       (47.02, 49.55, [('Tabhi neeche, Maa ne zor se ', WH), ('SAANS LI', Y)]), (50.24, 51.15, [('JAAN-BOOJHKAR', Y)]),
       (55.50, 56.45, [('Hello, beta?', G)]), (56.50, 57.95, [('Meri ', G), ('TRAIN CHHOOT', Y), (' gayi thi', G)]), (58.02, 58.95, [('Main ', G), ('KAL', Y), (' aaungi', G)]),
       (59.35, 60.10, [('Toh phir...', WH)]), (60.20, 61.75, [('palang ke neeche ', WH), ('KAUN THI?', Y)]),
       (62.45, 63.00, [('Beta...', G)]), (63.05, 64.30, [('ab ', G), ('SAANS LE LE', Y)])]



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


yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .42 * np.clip((((xx - W / 2) / (W * .72)) ** 2 + ((yy - H * .48) / (H * .66)) ** 2) - .28, 0, 1))[..., None].astype(np.float32)
SHARE = [('Ye reel usko bhejo', WH)], [('jo ', WH), ('raat ko akela', Y), (' sota hai', WH)]


def frame(i):
    src, tmp = os.environ['FRAMES'], os.environ['TMPF']; t = i / FPS; s = next(((n, a) for n, a, b in TL if round(a * FPS) <= i < round(b * FPS)), None); rng = np.random.default_rng(i)
    if s:
        im = Image.open(os.path.join(src, f'{s[0]}_{i - round(s[1] * FPS):04d}.png')).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 45, 2)); x = np.asarray(im).astype(np.float32)
        small = im.resize((W // 8, H // 8), Image.BILINEAR); b = np.clip(np.asarray(small).astype(np.float32) - 120, 0, 255); bl = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BICUBIC); x = x + np.asarray(bl).astype(np.float32) * .45
        x = x * {'s8': 1.35, 's11': 1.35, 's4': 1.3, 's2': 1.1, 's6': 1.12, 's13': 1.12}.get(s[0], 1)      # the darkest shots, lifted for a phone screen
        x = x * VIG
        if s[0] == 's17' or s[0] == 's13' and 51.30 < t < 51.55:              # the picture shakes in the scream
            k = 1 if s[0] == 's17' else .7 * (1 - (t - 51.30) / .25); dx, dy = (rng.integers(-16, 17, 2) * k).astype(int); z = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).resize((W + 56, H + 100), Image.LANCZOS).crop((28 - dx, 50 - dy, 28 - dx + W, 50 - dy + H)); x = np.asarray(z).astype(np.float32).copy(); c_ = int(7 * k) + 1; x[:, c_:, 0] = x[:, :-c_, 0].copy(); x[:, :-c_, 2] = x[:, c_:, 2].copy()
        f = min(1, i / 5) if i < 5 else 1; x = x * f
    else: x = np.zeros((H, W, 3), np.float32)
    g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); g = np.asarray(Image.fromarray(g).resize((W, H), Image.BILINEAR)); lum = x.mean(2) / 255; x = x + (g * (3.2 + 4 * np.sqrt(np.clip(lum, 0, 1))) * (1 if s else .35))[..., None]
    im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).convert('RGBA')
    if s and (t < 38.6 or 53.3 < t < 61.8): text(im, [('LIGHT JAAYE? ', WH), ('SAANS ROK LO.', Y)], 212, 50, maxw=1000, a=.92)
    for a, b, p in CAP:
        if a - .02 <= t < b: text(im, p, 1545 if s and s[0] == 's15' else 1395, 70, a=min(1, (t - a + .06) / .1))
    if t > TL[-1][2]:
        q = t - TL[-1][2] + .2
        if q > .55: text(im, [('Aaj raat tumhare paas', WH)], 850, 66, a=min(1, (q - .55) / .25)); text(im, [('KAUN SO RAHA HAI?', Y)], 950, 84, a=min(1, (q - .55) / .25))
    im.convert('RGB').save(os.path.join(tmp, f'{i:05d}.jpg'), quality=96, subsampling=0); return i


if __name__ == '__main__':
    fr, mix, out = sys.argv[1:4]; tmp = '/tmp/saans_c'; os.makedirs(tmp, exist_ok=True); os.environ['FRAMES'], os.environ['TMPF'] = fr, tmp; n = round(END * FPS)
    for f in os.listdir(tmp): os.unlink(os.path.join(tmp, f))
    with ProcessPoolExecutor(4) as ex: list(ex.map(frame, range(n), chunksize=8))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', tmp + '/%05d.jpg', '-i', mix, '-t', str(END), '-af', 'volume=1.7dB,aresample=192000,alimiter=limit=0.70:level=false,aresample=48000', '-c:v', 'libx264', '-crf', '21', '-preset', 'slow', '-maxrate', '4200k', '-bufsize', '9M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
