"""Put a reel together: shot clips + colour grade + captions + text boxes + end card + narration + music.

usage:
  python compose.py <reel_dir>              -> build/out/reel.mp4 and build/out/cover.jpg
  python compose.py <reel_dir> still <sec>  -> build/stills/comp_<sec>.png (check captions and boxes)

Everything shown on screen comes from reel.json, so a reel only writes its pictures (shots.py or scene.py)
and, if it wants, its own sound (sfx.py).
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FONTS = os.path.join(HERE, '..', 'assets', 'fonts')
W, H, FPS = 1080, 1920, 30
COL = {'yellow': (255, 214, 64), 'white': (255, 255, 255), 'red': (255, 82, 76), 'cyan': (140, 230, 255),
       'green': (120, 235, 140), 'orange': (255, 160, 60)}
_fonts = {}


def font(size, weight='Bold'):
    k = (size, weight)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(FONTS, f'Poppins-{weight}.ttf'), size)
    return _fonts[k]


def col(c):
    if isinstance(c, (list, tuple)):
        return tuple(int(x) for x in c[:3])
    return COL.get(c or 'white', COL['white'])


def pop(t, t0, d=0.25):
    k = min(1, max(0, (t - t0) / d)); return 1 - (1 - k) ** 3


def fit(text, size, maxw, weight='Bold'):
    while size > 20 and font(size, weight).getlength(text) > maxw:
        size -= 4
    return size


class Reel:
    def __init__(self, d):
        self.d = d
        self.spec = json.load(open(os.path.join(d, 'reel.json'), encoding='utf8'))
        self.tm = json.load(open(os.path.join(d, 'build', 'timing.json')))
        self.ph = self.spec['phrases']; self.times = self.tm['phrases']
        self.END = self.tm['end']; self.TOTAL = self.tm['total']
        self.NF = int(round(self.TOTAL * FPS))
        self.shots = sorted(((int(round(a * FPS)), int(round(b * FPS)), k) for k, (a, b) in self.tm['shots'].items()))
        self.cuts = [a / FPS for a, _, _ in self.shots if a > 0]
        self.keys = {w.upper().strip('.,:?!') for w in self.spec.get('keywords', [])}
        self.grade_kind = self.spec.get('grade', 'dark')
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.vig = 1 - 0.7 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1) ** 1.3
        self.rng = np.random.default_rng(5)
        self.overlays = []
        for o in self.spec.get('overlays', []):
            a = self.times[o['from']][0] if 'from' in o else o.get('at', 0)
            b = self.times[o.get('to', o.get('from', 0))][1] + 0.35 if 'from' in o or 'to' in o else o.get('until', a + 2)
            self.overlays.append(dict(o, t0=a, t1=min(b, self.END)))

    # ---------- pictures ----------
    def frames(self):
        """Yield every story frame (numpy uint8 HxWx3) in order, reading the shot clips."""
        for a, b, k in self.shots:
            path = os.path.join(self.d, 'build', 'shots', f'shot_{k}.mp4')
            n = b - a
            p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                                  '-s', f'{W}x{H}', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            last = None
            try:
                for i in range(n):
                    buf = p.stdout.read(W * H * 3)
                    if len(buf) == W * H * 3:
                        last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
                    if last is None:
                        last = np.zeros((H, W, 3), np.uint8)
                    yield a + i, last
            finally:
                p.stdout.close(); p.kill(); p.wait()

    def shot_start(self, t):
        st = 0.0
        for a, _, _ in self.shots:
            if a / FPS <= t:
                st = a / FPS
        return st

    def grade(self, img, t):
        x = img.astype(np.float32) / 255
        if self.grade_kind != 'none':
            dark = self.grade_kind == 'dark'
            crush = 0.03 if dark else 0.0; curve = 0.5 if dark else 0.25
            x = np.clip((x - crush) / (1 - 2 * crush), 0, 1)
            x = x * x * (3 - 2 * x) * curve + x * (1 - curve)
            lum = x @ np.array([0.3, 0.59, 0.11], np.float32)
            sh = (1 - lum)[..., None] ** 2; hi = lum[..., None] ** 2
            if dark:
                x = x + sh * np.array([-0.03, 0.005, 0.04], np.float32) + hi * np.array([0.04, 0.015, -0.03], np.float32)
            else:
                x = x + hi * np.array([0.05, 0.02, -0.02], np.float32) + 0.012
            lum = x @ np.array([0.3, 0.59, 0.11], np.float32)
            x = lum[..., None] + (x - lum[..., None]) * 1.12
            x = x * (self.vig if dark else 1 - (1 - self.vig) * 0.5)[..., None]
        bright = 1.0
        for c in self.cuts:
            if c - 0.07 <= t < c + 0.07:
                bright *= 0.3
        x = x * bright + self.rng.normal(0, 0.006, (H, W, 1)).astype(np.float32)
        return (np.clip(x, 0, 1) * 255).astype(np.uint8)

    def move(self, img, t):
        amp = 2.5
        dx = amp * (math.sin(t * 7.3) * 0.6 + math.sin(t * 17.1 + 1) * 0.4)
        dy = amp * (math.sin(t * 5.9 + 2) * 0.6 + math.sin(t * 13.7) * 0.4)
        st = self.shot_start(t)
        if st == 0.0 and self.cuts and t < self.cuts[0]:
            z = 1.02 + 0.075 * t        # the opening shot pushes in, so the first seconds are never a still wide shot
        else:
            z = 1.02 + 0.01 * (t - st)
        a = 1 / z
        im = Image.fromarray(img)
        return im.transform((W, H), Image.AFFINE, (a, 0, W / 2 - a * W / 2 + dx, 0, a, H / 2 - a * H / 2 + dy), Image.BICUBIC)

    # ---------- text ----------
    def text(self, dr, x, y, s, size, fill, alpha, weight='Bold', stroke=10, anchor='ms'):
        dr.text((x, y), s, font=font(size, weight), fill=fill + (int(255 * alpha),), anchor=anchor,
                stroke_width=stroke, stroke_fill=(0, 0, 0, int(255 * alpha)))

    def box(self, dr, s, y, alpha, c, size=66):
        size = fit(s, size, 900)
        f = font(size); w = f.getlength(s); bw, bh = w + 70, size * 1.55
        dr.rounded_rectangle((W / 2 - bw / 2, y - bh / 2, W / 2 + bw / 2, y + bh / 2), 26,
                             fill=(5, 5, 8, int(210 * alpha)), outline=c + (int(255 * alpha),), width=6)
        dr.text((W / 2, y), s, font=f, fill=(255, 255, 255, int(255 * alpha)), anchor='mm')

    def overlay(self, dr, t):
        for o in self.overlays:
            if not (o['t0'] <= t < o['t1']):
                continue
            a = pop(t, o['t0']) * min(1, (o['t1'] - t) / 0.2)
            kind = o.get('kind', 'box'); c = col(o.get('color', 'yellow')); y = o.get('y', 300)
            y = y + 30 * (1 - pop(t, o['t0']))
            s = o['text']
            if kind == 'box':
                self.box(dr, s.upper(), y, a, c, o.get('size', 66))
            elif kind == 'big':
                size = fit(s.upper(), o.get('size', 150), 980)
                self.text(dr, W / 2, y, s.upper(), size, c, a, stroke=16)
            else:   # small note, e.g. a source or "recreation"
                self.text(dr, W / 2, y, s, o.get('size', 32), c if o.get('color') else (235, 235, 235), 0.9 * a,
                          weight='Medium', stroke=4)

    def captions(self, dr, t, y=1590, size=74):
        """Short captions: the spoken line in chunks of 3 or 4 words, one line, low on the screen, so the picture
        (people, faces, the action) stays clear. The word being said is yellow, story keywords red."""
        if t >= self.END:
            return
        cur = None
        for i, (a, b) in enumerate(self.times):
            if self.ph[i].get('cta'):
                continue
            nxt = self.times[i + 1][0] if i + 1 < len(self.times) else b + 0.5
            if a - 0.05 <= t < min(nxt, b + 0.6):
                cur = i
        if cur is None:
            return
        a, b = self.times[cur]; s = self.ph[cur].get('cap', '')
        words = s.split()
        if not words:
            return
        lens = [len(w.strip('.,:?!')) + 1 for w in words]; tot = sum(lens)
        k = (t - a) / max(0.1, b - a); acc = 0; idx = len(words) - 1
        for j, L in enumerate(lens):
            acc += L / tot
            if k < acc:
                idx = j; break
        # chunks of up to 4 words, breaking early after punctuation
        chunks, cur_c = [], []
        for j, wd in enumerate(words):
            cur_c.append(j)
            if len(cur_c) >= 4 or (len(cur_c) >= 2 and wd[-1:] in ',.?!:') or j == len(words) - 1:
                chunks.append(cur_c); cur_c = []
        if cur_c:
            chunks.append(cur_c)
        ch = next(c for c in chunks if idx in c)
        line = [words[j] for j in ch]
        sz = size
        f = font(sz); sp = f.getlength(' ') + 4
        while sz > 44 and sum(f.getlength(w) for w in line) + sp * (len(line) - 1) > 960:
            sz -= 4; f = font(sz); sp = f.getlength(' ') + 4
        alpha = pop(t, a - 0.05, 0.12)
        ws = [f.getlength(w) for w in line]; x = (W - sum(ws) - sp * (len(line) - 1)) / 2
        for w, j in zip(ws, ch):
            wd = words[j]
            c = COL['yellow'] if j == idx else (COL['red'] if wd.upper().strip('.,:?!') in self.keys else COL['white'])
            self.text(dr, x, y, wd, sz, c, alpha, stroke=8, anchor='ls')
            x += w + sp

    def end_card(self, dr, t):
        ec = self.spec.get('end_card', {}); E = self.END
        a = pop(t, E, 0.35)
        q = ec.get('question', '').upper()
        if q:
            self.text(dr, W / 2, 700, q, fit(q, 84, 980), COL['white'], a, stroke=12)
        b = pop(t, E + 0.6, 0.25)
        self.text(dr, W / 2, 860, 'COMMENT KARO', 110, COL['yellow'], b, stroke=14)
        dr.text((W / 2, 1000), 'Follow @ek.tha.kissa', font=font(50), fill=(255, 255, 255, int(242 * b)), anchor='ms')
        dd = pop(t, E + 1.0, 0.4)
        if ec.get('note'):
            # the share line is what brings shares, so it is big and easy to read on a phone (up to 2 lines)
            words, lines, cur = ec['note'].split(), [], []
            f = font(62)
            for wd in words:
                if cur and f.getlength(' '.join(cur + [wd])) > 940:
                    lines.append(cur); cur = [wd]
                else:
                    cur.append(wd)
            lines.append(cur)
            for li, ln in enumerate(lines[:3]):
                txt = ' '.join(ln)
                self.text(dr, W / 2, 1220 + li * 82, txt, fit(txt, 62, 960), COL['white'], dd, stroke=8)
        if ec.get('helpline'):
            dr.rounded_rectangle((90, 1420, W - 90, 1590), 24, fill=(13, 20, 31, int(217 * dd)),
                                 outline=(140, 217, 255, int(255 * dd)), width=4)
            dr.text((W / 2, 1488), 'Mann bhaari lage to baat karo', font=font(40, 'SemiBold'), fill=(255, 255, 255, int(255 * dd)), anchor='ms')
            dr.text((W / 2, 1555), 'Tele-MANAS 14416 (free, 24x7)', font=font(46), fill=(153, 230, 255, int(255 * dd)), anchor='ms')

    def frame(self, g, img):
        t = g / FPS
        if t < self.END:
            im = self.move(self.grade(img, t), t)
        else:
            if not hasattr(self, 'end_bg'):
                self.end_bg = Image.fromarray(self.grade(img, self.END - 0.1)).filter(ImageFilter.GaussianBlur(10))
            k = pop(t, self.END, 0.5)
            im = Image.fromarray((np.asarray(self.end_bg).astype(np.float32) * (1 - 0.7 * k)).astype(np.uint8))
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(layer)
        if t < self.END:
            self.overlay(dr, t); self.captions(dr, t)
        else:
            self.end_card(dr, t)
        return Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB')

    # ---------- sound ----------
    def music(self, path):
        import wave, music
        sfx = os.path.join(self.d, 'sfx.py')
        if os.path.exists(sfx):
            import importlib.util
            sp = importlib.util.spec_from_file_location('reel_sfx', sfx); m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            kit = music.Kit(self.TOTAL)
            out = np.asarray(m.make(self.tm, kit), float)
            if out.ndim == 1:
                out = kit.master(out)
        else:
            out = music.bed(self.spec.get('music', 'curious'), self.tm)
        out = out[:int(music.SR * self.TOTAL)]
        w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(music.SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes()); w.close()

    def video(self):
        b = os.path.join(self.d, 'build'); os.makedirs(os.path.join(b, 'out'), exist_ok=True)
        tmp = os.path.join(b, 'video_only.mp4')
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                              '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        last = None; g = 0
        for g, img in self.frames():
            if g >= self.NF:
                break
            last = img
            p.stdin.write(self.frame(g, img).tobytes())
            if g % 150 == 0:
                print('compose', g, '/', self.NF, flush=True)
        for g2 in range(g + 1, self.NF):           # end card frames
            p.stdin.write(self.frame(g2, last).tobytes())
        p.stdin.close(); assert p.wait() == 0
        self.music(os.path.join(b, 'music.wav'))
        fc = (f'[1:a]volume={self.spec.get("music_volume", 0.6)}[m];[0:a]apad=whole_dur={self.TOTAL},asplit=2[v1][v2];'
              '[m][v1]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[md];'
              '[md][v2]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[a]')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(b, 'vo.wav'), '-i', os.path.join(b, 'music.wav'),
                        '-filter_complex', fc, '-map', '[a]', '-ar', '44100', '-t', str(self.TOTAL), os.path.join(b, 'mix.wav')], check=True)
        out = os.path.join(b, 'out', 'reel.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', os.path.join(b, 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'libx264', '-crf', '21', '-maxrate', '10M', '-bufsize', '20M', '-preset', 'medium',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
        os.remove(tmp)
        print('reel', out, os.path.getsize(out) // 1024, 'KB')

    def grab(self, t):
        want = int(round(t * FPS))
        for a, b, k in self.shots:                   # seek straight into the right clip
            if a <= want < b or (a, b, k) == self.shots[-1]:
                path = os.path.join(self.d, 'build', 'shots', f'shot_{k}.mp4')
                ts = max(0, min(want, b - 1) - a) / FPS
                raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{ts:.3f}', '-i', path, '-frames:v', '1',
                                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-'], capture_output=True).stdout
                return want, np.frombuffer(raw[:W * H * 3], np.uint8).reshape(H, W, 3)

    def cover(self):
        c = self.spec.get('cover', {})
        a, b = self.tm['shots'][str(c.get('shot', 1))]
        g, img = self.grab(a + (b - a) * c.get('u', 0.5))
        im = Image.fromarray((self.grade(img, 5.0).astype(np.float32) * c.get('dim', 0.8)).astype(np.uint8)).convert('RGBA')
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(layer)
        if c.get('top'):
            dr.text((W / 2, 230), c['top'].upper(), font=font(40), fill=(255, 255, 255, 230), anchor='ms')
        y = c.get('y', 300)
        for line in c.get('lines', []):
            s, cc, size = line[0].upper(), col(line[1] if len(line) > 1 else 'white'), line[2] if len(line) > 2 else 110
            size = fit(s, size, 980)
            y += size * 0.85
            self.text(dr, W / 2, y, s, size, cc, 1.0, stroke=18)
            y += size * 0.35
        out = os.path.join(self.d, 'build', 'out', 'cover.jpg'); os.makedirs(os.path.dirname(out), exist_ok=True)
        Image.alpha_composite(im, layer).convert('RGB').save(out, quality=90)
        print('cover', out)


if __name__ == '__main__':
    r = Reel(os.path.abspath(sys.argv[1]))
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        os.makedirs(os.path.join(r.d, 'build', 'stills'), exist_ok=True)
        for s in sys.argv[3:]:
            t = float(s); g, img = r.grab(min(t, r.END - 0.05))
            r.frame(int(round(t * FPS)), img).resize((540, 960)).save(os.path.join(r.d, 'build', 'stills', f'comp_{s}.png'))
    else:
        r.video(); r.cover()
