import cairocffi as cairo, math, subprocess, sys, os, random

W, H, FPS = 1080, 1920, 30
OUT = os.path.dirname(os.path.abspath(__file__))
INK = (0.05, 0.05, 0.07)
SKIN = (0.86, 0.76, 0.63)
YEL = (1.0, 0.86, 0.2)
WORD_DT = 0.36


def rr(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def fill_stroke(c, col, lw=7, a=1):
    c.set_source_rgba(*col, a); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()


def vgrad(c, top, bot):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.paint()


def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()


def char(c, cx, cy, s=1, look=(0, 0), opn=1.0, mouth='flat', shirt=(0.25, 0.33, 0.38), body=True, pupil=9):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if body:
        rr(c, -85, 60, 170, 260, 60); fill_stroke(c, shirt)
    c.arc(0, 0, 92, 0, 7); fill_stroke(c, SKIN)
    c.save(); c.arc(0, 0, 89, 0, 7); c.clip()
    c.save(); c.translate(0, -62); c.scale(1, 0.55); c.arc(0, 0, 112, 0, 7); c.restore()
    c.set_source_rgb(0.08, 0.08, 0.1); c.fill(); c.restore()
    for sx in (-34, 34):
        if opn < 0.15:
            c.move_to(sx - 18, 12); c.curve_to(sx - 8, 20, sx + 8, 20, sx + 18, 12)
            c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        else:
            c.save(); c.translate(sx, 8); c.scale(1, 1.2 * opn); c.arc(0, 0, 21, 0, 7); c.restore()
            fill_stroke(c, (0.97, 0.96, 0.92), 5)
            c.arc(sx + look[0] * 9, 8 + look[1] * 9, pupil, 0, 7); c.set_source_rgb(*INK); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6)
    if mouth == 'o':
        c.save(); c.translate(0, 55); c.scale(1, 1.3); c.arc(0, 0, 9, 0, 7); c.restore(); c.fill()
    elif mouth == 'smile':
        c.arc(0, 38, 24, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    else:
        c.move_to(-14, 54); c.line_to(14, 54); c.stroke()
    c.restore()


def text(c, s, x, y, size, col=(1, 1, 1), bold=True, a=1, center=True, stroke=0):
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    w = c.text_extents(s)[4]
    c.move_to(x - w / 2 if center else x, y); c.text_path(s)
    if stroke:
        c.set_source_rgba(0, 0, 0, a); c.set_line_width(stroke); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.fill()


def captions(c, t, lines, y=1420):
    """lines: (start, text, is_speech). Shows 3-word chunks, current word highlighted."""
    for i, (t0, s, speech, ldur) in enumerate(lines):
        words = s.split(); WORD_DT = ldur / len(words)
        end = lines[i + 1][0] if i + 1 < len(lines) else t0 + ldur + 0.9
        if not (t0 <= t < end):
            continue
        wi = min(int((t - t0) / WORD_DT), len(words) - 1)
        ch = wi // 3
        chunk = words[ch * 3: ch * 3 + 3]
        size = 86
        c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        sp = c.text_extents('n')[4] * 0.55
        ws = [c.text_extents(w.upper())[4] for w in chunk]
        tot = sum(ws) + sp * (len(chunk) - 1)
        if tot > W - 120:
            size *= (W - 120) / tot; c.set_font_size(size)
            sp = c.text_extents('n')[4] * 0.55
            ws = [c.text_extents(w.upper())[4] for w in chunk]; tot = sum(ws) + sp * (len(chunk) - 1)
        x = (W - tot) / 2
        pop = min(1, (t - t0 - wi * WORD_DT) / 0.1)
        for k, w in enumerate(chunk):
            cur = (ch * 3 + k == wi)
            col = YEL if (cur or speech) else (1, 1, 1)
            if speech and not cur:
                col = (1.0, 0.93, 0.6)
            yy = y - (8 * (1 - pop) if cur else 0)
            text(c, w.upper(), x, yy, size, col, center=False, stroke=16)
            x += ws[k] + sp



BG1, BG2 = (0.08, 0.06, 0.13), (0.03, 0.02, 0.06)
WARM = (1.0, 0.88, 0.55)
HERO = (0.93, 0.74, 0.2)
random.seed(4)
EYES = [(random.uniform(60, 1020), random.uniform(260, 1750), random.uniform(0.5, 1.0), random.uniform(0, 3)) for _ in range(40)]
EYES = [e for e in EYES if abs(e[0] - 540) > 250 or e[1] < 560]


def spot(c, x, top, floor, w, a=0.3, rx=None):
    g = cairo.LinearGradient(0, top, 0, floor)
    g.add_color_stop_rgba(0, *WARM, a * 0.9); g.add_color_stop_rgba(1, *WARM, a * 0.35)
    c.move_to(x - 40, top); c.line_to(x + 40, top); c.line_to(x + w, floor); c.line_to(x - w, floor); c.close_path()
    c.set_source(g); c.fill()
    c.save(); c.translate(x, floor); c.scale(1, 0.22); c.arc(0, 0, w, 0, 7); c.restore()
    c.set_source_rgba(*WARM, a * 1.1); c.fill()


def eyes(c, x, y, s, a, tx=540, ty=1000, blink=False):
    d = math.hypot(tx - x, ty - y) or 1
    lx, ly = (tx - x) / d, (ty - y) / d
    for sx in (-26, 26):
        c.save(); c.translate(x + sx * s, y); c.scale(1, 0.12 if blink else 0.8); c.arc(0, 0, 20 * s, 0, 7); c.restore()
        c.set_source_rgba(0.95, 0.95, 0.9, a); c.fill()
        if not blink:
            c.arc(x + sx * s + lx * 8 * s, y + ly * 6 * s, 8 * s, 0, 7); c.set_source_rgba(0, 0, 0, a); c.fill()


def eye_crowd(c, t, t0, rate, tx=540, ty=1000):
    for i, (x, y, s, ph) in enumerate(EYES):
        a = min(1, max(0, (t - t0 - i / rate) / 0.25))
        if a > 0:
            eyes(c, x, y, s, a * 0.9, tx, ty, blink=((t + ph) % 3.1) > 2.95)


def zoom(c, z, cy=960):
    c.translate(W / 2, cy); c.scale(z, z); c.translate(-W / 2, -cy)


def p1(c, t):
    vgrad(c, BG1, BG2); zoom(c, 1 + 0.06 * t / 4)
    spot(c, 540, -50, 1340, 330, 0.3)
    lx = max(-1, min(1, 2.5 * math.sin(t * 3)))
    char(c, 540, 900, 1.55, look=(lx, 0), opn=1.15, mouth='flat', shirt=HERO, pupil=6)
    yy = 770 + ((t * 110) % 200)
    c.arc(700, yy, 10, 0, 7); c.set_source_rgba(0.7, 0.85, 1, 0.8); c.fill()
    eye_crowd(c, t, 0.4, 14, 540, 900)


def p2(c, t):
    vgrad(c, BG1, BG2); zoom(c, 1 + 0.05 * t / 6, 900)
    spot(c, 540, -50, 1900, 520, 0.22)
    char(c, 540, 760, 2.5, look=(0.3, 0.9), opn=1.2, mouth='o', shirt=(0.85, 0.84, 0.8), pupil=6)
    # stain
    pul = 1 + 0.08 * math.sin(t * 9)
    c.save(); c.translate(610, 1150); c.scale(pul, pul)
    for dx, dy, r in ((0, 0, 40), (45, 8, 28), (-42, 6, 26), (15, -22, 22), (-12, 26, 20)):
        c.arc(dx, dy, r, 0, 7)
    c.set_source_rgb(0.42, 0.24, 0.12); c.fill(); c.restore()
    c.arc(610, 1150, 95 + 8 * math.sin(t * 9), 0, 7); c.set_source_rgba(0.95, 0.2, 0.15, 0.9); c.set_line_width(9); c.stroke()
    if t > 1.5:                                   # the "wrong word" bubble
        a = min(1, (t - 1.5) / 0.2)
        rr(c, 640, 300, 380, 190, 50); c.set_source_rgba(0.96, 0.95, 0.9, a); c.fill()
        c.move_to(720, 480); c.line_to(690, 560); c.line_to(790, 485); c.close_path(); c.fill()
        text(c, '#@!?', 830, 430, 96, (0.85, 0.2, 0.15), a=a)
    eye_crowd(c, t, 3.2, 22, 540, 800)


def p3(c, t):
    vgrad(c, (0.13, 0.12, 0.16), (0.06, 0.05, 0.09)); zoom(c, 1 + 0.04 * t / 7.3)
    c.rectangle(0, 1330, W, 600); c.set_source_rgb(0.07, 0.06, 0.09); c.fill()
    rr(c, 70, 420, 560, 360, 10); fill_stroke(c, (0.1, 0.2, 0.17), 12)                 # board
    text(c, 'EXPERIMENT', 350, 590, 64, (0.85, 0.9, 0.85), a=0.9)
    text(c, 'Cornell, 2000', 350, 680, 44, (0.85, 0.9, 0.85), bold=False, a=0.7)
    rr(c, 760, 380, 300, 960, 6); fill_stroke(c, (0.03, 0.03, 0.05), 12)                # doorway
    p = min(1, max(0, (t - 3.1) / 2.2)); p = p * p * (3 - 2 * p)
    x = 1250 - 640 * p
    bob = 10 * abs(math.sin(t * 9)) if 0 < p < 1 else 0
    if p > 0:
        spot(c, x, 300, 1350, 200, 0.22 * p)
        char(c, x, 990 - bob, 1.25, look=(-0.6, 0.3), opn=1.15, mouth='flat', shirt=HERO, pupil=6)
        # embarrassing print on the T-shirt: big goofy heart
        c.save(); c.translate(x, 1215 - bob); c.scale(1.5, 1.5)
        c.move_to(0, 30); c.curve_to(-60, -10, -30, -50, 0, -20); c.curve_to(30, -50, 60, -10, 0, 30)
        c.set_source_rgb(0.92, 0.3, 0.5); c.fill(); c.restore()
    for row, (y, s) in enumerate(((1500, 1.25), (1720, 1.6))):                         # students from behind
        for k in range(4):
            xx = 150 + k * 260 + (60 if row else 0)
            rr(c, xx - 95 * s, y + 40 * s, 190 * s, 400, 60 * s); fill_stroke(c, (0.14 + 0.03 * ((k + row) % 3), 0.16, 0.22), 8)
            c.arc(xx, y, 80 * s, 0, 7); fill_stroke(c, (0.2, 0.19, 0.25), 8)


GRID = [(190 + (i % 4) * 233, 840 + (i // 4) * 200) for i in range(12)]
ON50 = (0, 2, 5, 7, 8, 11)
ON25 = (2, 7, 8)


def grid(c, t, on, title, num, col, land):
    vgrad(c, BG1, BG2)
    text(c, title, 540, 300, 70, (0.8, 0.8, 0.85), bold=False)
    k = min(1, max(0, (t - land + 0.5) / 0.5))
    sc = 1 + 0.25 * max(0, 1 - abs(t - land) / 0.15)
    c.save(); c.translate(540, 580); c.scale(sc, sc)
    text(c, f'{int(round(num * k))}%', 0, 0, 250, col, stroke=14); c.restore()
    for i, (x, y) in enumerate(GRID):
        lit = i in on
        if lit:
            glow(c, x, y, 150, WARM, 0.35)
        char(c, x, y, 0.9, body=False, look=(0, -1) if lit else (0, 1), opn=1.1 if lit else 0.6, mouth='o' if lit else 'flat')
        if not lit:
            c.arc(x, y, 90, 0, 7); c.set_source_rgba(*BG2, 0.72); c.fill()


def p4(c, t):
    grid(c, t, ON50, 'Unhe laga...', 50, YEL, 1.3)


def p5(c, t):
    if t < 1.5:
        grid(c, t, ON50, 'Asal mein?', 50, (0.6, 0.6, 0.65), -5)
    else:
        grid(c, t + 5, ON25, 'Asal mein?', 25, (0.45, 0.9, 0.6), 6.5)


def p6(c, t):
    c.set_source_rgb(*BG2); c.paint()
    sw = 540 + 420 * math.cos(min(t, 1.9) / 1.9 * math.pi / 2) * math.sin(t * 3 + 1)
    spot(c, sw, -50, 1250, 430, 0.34)
    a = min(1, max(0, (t - 1.85) / 0.25))
    sc = 1 + 0.15 * max(0, 1 - abs(t - 1.95) / 0.2)
    c.save(); c.translate(540, 900); c.scale(sc, sc)
    text(c, 'SPOTLIGHT', 0, 0, 150, YEL, a=a, stroke=16)
    text(c, 'EFFECT', 0, 160, 150, (1, 1, 1), a=a, stroke=16); c.restore()
    text(c, 'Gilovich, Medvec & Savitsky, 2000', 540, 1560, 38, (0.6, 0.6, 0.65), bold=False, a=a)


def p7(c, t):
    vgrad(c, BG1, BG2); zoom(c, 1.25 - 0.22 * t / 4.4, 780)
    k = 0
    for row in range(3):
        for col in range(3):
            x, y = 200 + col * 340, 430 + row * 350
            hero = (row == 1 and col == 1)
            a = 1 if hero else min(1, max(0, (t - 0.3 - 0.18 * k) / 0.3)); k += 1
            if a <= 0:
                continue
            spot(c, x, y - 300, y + 215, 135, 0.3 * a)
            shirt = HERO if hero else (0.25 + 0.08 * ((row + col) % 3), 0.3, 0.4)
            c.push_group()
            char(c, x, y, 0.72, look=(0, 0) if hero else (0, 1), opn=1.0 if hero else 0.8,
                 mouth='smile' if (hero and t > 1.8) else 'flat', shirt=shirt)
            if not hero:                                    # everyone else stares at a phone
                rr(c, x - 22, y + 95, 44, 70, 8); fill_stroke(c, (0.6, 0.85, 1.0), 4)
            c.pop_group_to_source(); c.paint_with_alpha(a)


def p8(c, t):
    vgrad(c, (0.12, 0.09, 0.14), BG2)
    spot(c, 540, -50, 1250, 380, 0.3)
    char(c, 540, 820, 1.5, look=(0, -0.2), opn=1.0, mouth='smile', shirt=HERO)
    a = lambda t0: min(1, max(0, (t - t0) / 0.35))
    text(c, 'TOH KHUL KE', 540, 1480, 104, a=a(0.5), stroke=14)
    text(c, 'JIYO.', 540, 1610, 124, YEL, a=a(0.9), stroke=14)
    text(c, 'Aise aur facts ke liye follow karo', 540, 1740, 46, (0.7, 0.7, 0.75), bold=False, a=a(1.8))


SCENES = [
    (4.0, p1, [(0.5, 'Tumhe lagta hai...', False, 0.9), (1.86, 'sab tumhe hi dekh rahe hain?', False, 1.36)]),
    (6.0, p2, [(0.4, 'Shirt par ek daag, ya ek galat shabd...', False, 2.4),
               (3.25, 'aur lagta hai, poori duniya ne note kar liya.', False, 1.95)]),
    (7.3, p3, [(0.4, 'Saal 2000 mein ek experiment hua.', False, 2.09),
               (3.13, 'Students ko ek sharmnaak T-shirt pehnakar class mein bheja gaya.', False, 3.33)]),
    (3.4, p4, [(1.31, 'aadhi class ne notice kiya.', False, 1.2)]),
    (3.6, p5, [(1.5, 'Sirf ek chauthai ne.', False, 1.16)]),
    (3.8, p6, [(0.4, 'Ise kehte hain...', False, 0.91)]),
    (4.4, p7, [(0.4, 'Sach ye hai...', False, 0.84), (1.64, 'har koi apni hi spotlight mein uljha hai.', False, 1.97)]),
    (3.5, p8, []),
]

_vig = None


def vignette(c):
    global _vig
    if _vig is None:
        _vig = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        v = cairo.Context(_vig)
        g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.8)
        v.set_source(g); v.paint()
    c.set_source_surface(_vig, 0, 0); c.paint()


def frame(i, t):
    dur, fn, caps = SCENES[i]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.save(); fn(c, t); c.restore()
    vignette(c)
    captions(c, t, caps)
    f = min(1, t / 0.25, (dur - t) / 0.25)          # fade in/out inside each scene file
    if f < 1:
        c.set_source_rgba(0, 0, 0, 1 - max(0, f)); c.paint()
    return surf


if sys.argv[1] == 'still':
    i, t = int(sys.argv[2]), float(sys.argv[3])
    frame(i, t).write_to_png(f'{OUT}/still_{i}_{t}.png')
else:
    files = []
    for i, (dur, _, _) in enumerate(SCENES):
        tmp, fin = f'{OUT}/tmp_s{i}.mp4', f'{OUT}/s{i}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                              '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for n in range(int(dur * FPS)):
            p.stdin.write(bytes(frame(i, n / FPS).get_data()))
        p.stdin.close()
        assert p.wait() == 0
        os.rename(tmp, fin); files.append(fin)
    with open(f'{OUT}/list.txt', 'w') as f:
        f.writelines(f"file '{x}'\n" for x in files)
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt',
                           '-c', 'copy', f'{OUT}/video_only2.mp4'])
