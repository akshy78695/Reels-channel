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



RED = (0.9, 0.12, 0.1)
OLIVE = (0.2, 0.24, 0.18)
random.seed(11)
SNOW = [(random.uniform(0, W), random.uniform(0, H), random.uniform(40, 110), random.uniform(2, 5)) for _ in range(70)]
STARS = [(random.uniform(0, W), random.uniform(0, 1200), random.uniform(1, 3.5)) for _ in range(120)]


def zoom(c, z, cy=960):
    c.translate(W / 2, cy); c.scale(z, z); c.translate(-W / 2, -cy)


def scan(c, a=0.16):
    c.set_source_rgba(0, 0, 0, a)
    for y in range(0, H, 8):
        c.rectangle(0, y, W, 3)
    c.fill()


def officer(c, x, y, s, look=(0, 0), opn=1.0, mouth='flat', pupil=8):
    char(c, x, y, s, look=look, opn=opn, mouth=mouth, shirt=OLIVE, pupil=pupil)
    c.save(); c.translate(x, y); c.scale(s, s); c.set_line_join(cairo.LINE_JOIN_ROUND)
    rr(c, -100, -112, 200, 62, 26); fill_stroke(c, (0.16, 0.2, 0.15), 7)          # cap crown
    rr(c, -108, -58, 216, 22, 10); fill_stroke(c, (0.05, 0.05, 0.06), 6)          # visor
    c.arc(0, -84, 13, 0, 7); c.set_source_rgb(*RED); c.fill()
    for sx in (-70, 70):                                                             # shoulder boards
        rr(c, sx - 28, 66, 56, 20, 6); fill_stroke(c, (0.55, 0.45, 0.2), 5)
    c.restore()


def a1(c, t):
    c.set_source_rgb(0.03, 0.02, 0.03); c.paint(); zoom(c, 1 + 0.08 * t / 3.9, 900)
    glow(c, 540, 700, 1000, RED, 0.5 + 0.08 * math.sin(t * 5))
    officer(c, 540, 900, 2.5, look=(0, 0), opn=1.05, pupil=7)
    g = cairo.LinearGradient(0, 0, W, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.8); g.add_color_stop_rgba(0.55, 0, 0, 0, 0.0)
    c.set_source(g); c.paint()
    c.set_source_rgba(*RED, 0.14); c.paint()
    scan(c)


def a2(c, t):
    c.set_source_rgb(0.02, 0.02, 0.03); c.paint()
    if t < 3.1:
        s1 = '26 SEPTEMBER 1983'
        n = min(len(s1), int(max(0, t - 0.2) / 2.3 * len(s1)) + 1)
        text(c, s1[:n], 540, 900, 84, (0.92, 0.9, 0.85))
        if int(t * 4) % 2 == 0:
            c.rectangle(940, 835, 10, 80); c.set_source_rgb(*RED); c.fill()
        text(c, 'Serpukhov-15 bunker, USSR', 540, 1000, 44, (0.6, 0.6, 0.62), bold=False, a=min(1, max(0, (t - 1.4) / 0.5)))
        scan(c); return
    u = t - 3.1
    zoom(c, 1 + 0.05 * u / 4.8, 800)
    strobe = 0.5 + 0.5 * math.sin(u * 14)
    rr(c, 90, 330, 900, 760, 20); fill_stroke(c, (0.05, 0.09, 0.1), 14)               # wall screen
    c.set_source_rgba(0.2, 0.6, 0.55, 0.25); c.set_line_width(2)
    for k in range(1, 9):
        c.move_to(90 + k * 100, 330); c.line_to(90 + k * 100, 1090); c.move_to(90, 330 + k * 85); c.line_to(990, 330 + k * 85)
    c.stroke()
    rr(c, 250, 400, 580, 150, 14); c.set_source_rgba(*RED, 0.35 + 0.6 * strobe); c.fill()
    text(c, 'LAUNCH', 540, 510, 110, (1, 1, 1))
    for i in range(5):                                                                 # five tracks appear
        ti = 2.46 + i * 0.36
        if u > ti:
            p = min(1, (u - ti) / 1.6)
            x0, y0 = 190 + i * 30, 1020 - i * 22
            x1, y1 = x0 + 560 * p, y0 - (300 + i * 20) * math.sin(p * math.pi * 0.55)
            c.set_source_rgba(*RED, 0.9); c.set_line_width(6); c.set_dash([14, 10])
            c.move_to(x0, y0); c.curve_to(x0 + 150 * p, y0 - 260 * p, x1 - 100 * p, y1 - 60 * p, x1, y1); c.stroke(); c.set_dash([])
            c.arc(x1, y1, 13, 0, 7); c.set_source_rgb(1, 0.85, 0.8); c.fill()
    n = sum(1 for i in range(5) if u > 2.46 + i * 0.36)
    if n:
        text(c, str(n), 880, 1040, 150, RED, stroke=10)
    for k in range(3):                                                                 # operators, from behind
        xx = 200 + k * 340
        rr(c, xx - 130, 1560, 260, 500, 70); fill_stroke(c, (0.07, 0.09, 0.08), 8)
        c.arc(xx, 1500, 105, 0, 7); fill_stroke(c, (0.05, 0.05, 0.06), 8)
        rr(c, xx - 115, 1385, 230, 60, 26); fill_stroke(c, (0.1, 0.13, 0.1), 7)
    c.set_source_rgba(*RED, 0.10 + 0.16 * strobe); c.paint()
    scan(c)


def a3(c, t):
    c.set_source_rgb(0.03, 0.02, 0.03); c.paint(); zoom(c, 1 + 0.07 * t / 6.4, 1000)
    strobe = 0.5 + 0.5 * math.sin(t * 14)
    m = min(1, max(0, (t - 3.3) / 1.5))                                               # mushroom cloud fades in
    if m > 0:
        c.save(); c.translate(540, 760)
        c.set_source_rgba(0.95, 0.35, 0.1, 0.42 * m)
        rr(c, -60, -60, 120, 420, 40); c.fill()
        c.save(); c.scale(1, 0.55); c.arc(0, -250, 290, 0, 7); c.restore(); c.fill()
        c.save(); c.scale(1, 0.3); c.arc(0, 1150, 330, 0, 7); c.restore(); c.fill()
        c.restore()
        glow(c, 540, 640, 800, (1, 0.5, 0.1), 0.3 * m)
    c.rectangle(0, 1380, W, 600); c.set_source_rgb(0.08, 0.06, 0.05); c.fill()        # desk
    glow(c, 540, 1250, 420 + 40 * strobe, RED, 0.55)
    rr(c, 330, 1210, 420, 210, 50); fill_stroke(c, (0.7, 0.08, 0.07), 9)              # red telephone
    rr(c, 280, 1120, 520, 100, 50); fill_stroke(c, (0.8, 0.1, 0.08), 9)
    c.arc(540, 1320, 62, 0, 7); fill_stroke(c, (0.9, 0.85, 0.8), 7)
    hy = 760 + 230 * min(1, t / 3.0) + 6 * math.sin(t * 30)                            # trembling hand
    rr(c, 620, hy - 500, 150, 520, 60); fill_stroke(c, OLIVE, 9)
    c.arc(695, hy, 92, 0, 7); fill_stroke(c, SKIN, 9)
    for k in range(4):
        rr(c, 612 + k * 44, hy + 40, 36, 90, 18); fill_stroke(c, SKIN, 7)
    c.set_source_rgba(*RED, 0.06 + 0.1 * strobe); c.paint()
    scan(c)


def a4(c, t):
    calm = t > 1.22
    c.set_source_rgb(0.03, 0.02, 0.03); c.paint()
    col = (0.2, 0.75, 0.65) if calm else RED
    glow(c, 540, 700, 1000, col, 0.45)
    officer(c, 540 + (0 if calm else 3 * math.sin(t * 60)), 900, 2.5, opn=0 if t < 0.75 else 1.0, pupil=8)
    c.set_source_rgba(*col, 0.12); c.paint()
    if calm:
        p = min(1, (t - 1.22) / 0.15)
        c.save(); c.translate(540, 430); c.rotate(-0.08); c.scale(2 - p, 2 - p)
        rr(c, -400, -90, 800, 170, 16); c.set_source_rgba(0.2, 0.85, 0.7, p); c.set_line_width(12); c.stroke()
        text(c, 'FALSE ALARM', 0, 40, 104, (0.3, 0.95, 0.8), a=p); c.restore()
    scan(c)


def a5(c, t):
    vgrad(c, (0.01, 0.01, 0.04), (0.03, 0.05, 0.12)); zoom(c, 1 + 0.06 * t / 4, 1100)
    for x, y, r in STARS:
        c.new_sub_path(); c.arc(x, y, r, 0, 7)
    c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    glow(c, 900, 330, 620, (1, 0.9, 0.6), 0.8); c.arc(900, 330, 90, 0, 7); c.set_source_rgb(1, 0.97, 0.85); c.fill()
    c.arc(540, 3900, 2600, 0, 7); c.set_source_rgb(0.05, 0.13, 0.25); c.fill()        # Earth limb
    c.arc(540, 3900, 2600, 0, 7); c.set_source_rgba(0.4, 0.7, 1, 0.5); c.set_line_width(10); c.stroke()
    for k in range(9):                                                                 # cloud deck
        cx = 60 + k * 125
        cy = 1390 - 0.00018 * (cx - 540) ** 2 * -1 + 30 * math.sin(k * 1.7)
        c.new_sub_path(); c.save(); c.translate(cx, cy); c.scale(1, 0.38); c.arc(0, 0, 120, 0, 7); c.restore()
    c.set_source_rgba(0.85, 0.88, 0.95, 0.85); c.fill()
    c.save(); c.translate(190, 420); c.rotate(0.5)                                    # satellite
    rr(c, -40, -30, 80, 60, 8); fill_stroke(c, (0.5, 0.52, 0.56), 6)
    for sx in (-150, 50):
        rr(c, sx, -22, 100, 44, 4); fill_stroke(c, (0.15, 0.25, 0.5), 5)
    c.restore()
    k = min(1, max(0, (t - 1.6) / 0.9))                                               # red "missiles" become glints
    for i in range(5):
        x, y = 300 + i * 120, 1385 + 25 * math.sin(i * 1.7 + 1)
        col = tuple(RED[j] * (1 - k) + (1.0, 0.95, 0.75)[j] * k for j in range(3))
        c.set_source_rgba(1, 0.9, 0.6, 0.25 * k); c.set_line_width(5); c.move_to(900, 330); c.line_to(x, y); c.stroke()
        c.set_source_rgba(1, 0.3, 0.25, 0.5); c.set_line_width(3); c.set_dash([10, 12]); c.move_to(190, 420); c.line_to(x, y); c.stroke(); c.set_dash([])
        glow(c, x, y, 70 + 25 * k * math.sin(t * 9 + i), col, 0.9)
        c.arc(x, y, 14, 0, 7); c.set_source_rgb(*col); c.fill()


def a6(c, t):
    vgrad(c, (0.05, 0.06, 0.09), (0.02, 0.02, 0.03)); zoom(c, 1 + 0.05 * t / 6.1, 900)
    rr(c, 250, 330, 580, 700, 12); fill_stroke(c, (0.12, 0.17, 0.26), 14)             # window
    c.save(); rr(c, 257, 337, 566, 686, 8); c.clip()
    for x, y, v, r in SNOW:
        yy = (y + v * t) % 1100 + 250
        c.new_sub_path(); c.arc(250 + (x % 580) + 12 * math.sin(t + y), yy, r, 0, 7)
    c.set_source_rgba(1, 1, 1, 0.75); c.fill(); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(12); c.move_to(540, 330); c.line_to(540, 1030); c.move_to(250, 680); c.line_to(830, 680); c.stroke()
    glow(c, 930, 1080, 420, (1, 0.75, 0.4), 0.3)                                       # lamp
    c.rectangle(0, 1500, W, 500); c.set_source_rgb(0.04, 0.035, 0.04); c.fill()
    rr(c, 330, 1130, 420, 470, 40); fill_stroke(c, (0.16, 0.11, 0.09), 10)             # armchair back
    a = 1 - min(1, max(0, (t - 2.67) / 1.3))                                           # he fades away
    if a > 0:
        c.push_group()
        rr(c, 395, 1175, 290, 420, 80); fill_stroke(c, (0.1, 0.11, 0.12), 9)
        c.arc(540, 1090, 112, 0, 7); fill_stroke(c, (0.62, 0.62, 0.64), 9)
        c.pop_group_to_source(); c.paint_with_alpha(a)
    rr(c, 280, 1420, 520, 150, 50); fill_stroke(c, (0.2, 0.14, 0.11), 10)              # seat / arms
    b = min(1, max(0, (t - 4.2) / 0.6))
    text(c, 'STANISLAV PETROV', 540, 190, 76, (0.95, 0.93, 0.88), a=b)
    text(c, '1939 - 2017', 540, 270, 52, (0.7, 0.7, 0.72), bold=False, a=b)


SCENES = [
    (3.9, a1, [(0.25, 'Is aadmi ne niyam toda...', False, 1.22), (1.89, 'aur shayad isiliye, tum zinda ho.', False, 1.62)]),
    (7.9, a2, [(3.3, 'Soviet computer ne chetavani di:', False, 1.71), (5.56, 'America ne 5 missilein daag di hain.', False, 1.92)]),
    (6.4, a3, [(0.15, 'Stanislav Petrov ka kaam tha, khabar upar bhejna.', False, 2.85),
               (3.32, 'Jawab mein... parmanu yuddh chhid sakta tha.', False, 2.7)]),
    (2.7, a4, [(0.15, 'Usne kaha...', False, 0.59), (1.22, '"Yeh jhootha alarm hai."', True, 0.98)]),
    (4.0, a5, [(0.2, 'Missilein kabhi thi hi nahi.', False, 1.3), (2.05, 'Woh baadlon par chamakti dhoop thi.', False, 1.46)]),
    (6.1, a6, [(0.3, '2017 mein woh chupchaap chala gaya.', False, 2.0), (2.67, 'Duniya ko... mahino tak pata bhi nahi chala.', False, 2.3)]),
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
                           '-c', 'copy', f'{OUT}/video_only3.mp4'])
