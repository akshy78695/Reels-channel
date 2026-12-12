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


def room_bg(c, moon=True):
    vgrad(c, (0.07, 0.10, 0.14), (0.03, 0.04, 0.06))
    # floor
    c.rectangle(0, 1250, W, 700); c.set_source_rgb(0.05, 0.06, 0.08); c.fill()
    # window
    rr(c, 110, 260, 360, 460, 14); fill_stroke(c, (0.13, 0.19, 0.27), 10)
    if moon:
        glow(c, 330, 400, 190, (0.8, 0.85, 0.7), 0.35)
        c.arc(330, 400, 52, 0, 7); c.set_source_rgb(0.88, 0.88, 0.74); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(10)
    c.move_to(290, 260); c.line_to(290, 720); c.move_to(110, 490); c.line_to(470, 490); c.stroke()


# ---------- scenes: (duration, draw(c, t), caption lines) ----------

def s1(c, t):
    z = 1 + 0.05 * t / 5.5
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    room_bg(c)
    # moonlight on floor
    c.move_to(140, 1250); c.line_to(520, 1250); c.line_to(760, 1920); c.line_to(200, 1920); c.close_path()
    c.set_source_rgba(0.6, 0.7, 0.75, 0.06); c.fill()
    # bed
    rr(c, 40, 880, 150, 520, 30); fill_stroke(c, (0.2, 0.15, 0.12), 9)       # headboard
    rr(c, 90, 1090, 700, 330, 40); fill_stroke(c, (0.3, 0.3, 0.33), 9)         # mattress
    rr(c, 130, 1010, 250, 140, 50); fill_stroke(c, (0.72, 0.72, 0.7), 8)       # pillow
    char(c, 270, 1060, 0.95, opn=0 if t < 1.2 else 1.0, body=False, look=(0.8, 0.2))
    rr(c, 330, 1075, 480, 360, 50); fill_stroke(c, (0.16, 0.26, 0.3), 9)       # blanket
    # nightstand + phone
    rr(c, 830, 1130, 220, 300, 14); fill_stroke(c, (0.2, 0.15, 0.12), 9)
    ring = t > 0.5
    jx = 5 * math.sin(t * 70) if ring else 0
    if ring:
        glow(c, 940 + jx, 1110, 330 + 40 * math.sin(t * 9), (0.55, 0.8, 1.0), 0.33)
    c.save(); c.translate(940 + jx, 1108); c.rotate(-0.12)
    rr(c, -70, -24, 140, 40, 10); fill_stroke(c, (0.75, 0.9, 1.0) if ring else (0.1, 0.1, 0.12), 6); c.restore()
    # clock on wall
    rr(c, 640, 420, 300, 130, 18); fill_stroke(c, (0.05, 0.05, 0.06), 8)
    text(c, '2:13', 790, 518, 92, (0.95, 0.2, 0.15))


def s2(c, t):
    vgrad(c, (0.04, 0.05, 0.08), (0.02, 0.02, 0.03))
    jx, jy = 6 * math.sin(t * 70), 3 * math.cos(t * 55)
    z = 0.96 + 0.06 * t / 5
    c.translate(W / 2 + jx, 880 + jy); c.scale(z, z); c.rotate(0.03 * math.sin(t * 2))
    glow(c, 0, 0, 900, (0.4, 0.65, 0.95), 0.28)
    rr(c, -330, -640, 660, 1280, 80); fill_stroke(c, (0.03, 0.03, 0.04), 12)
    rr(c, -300, -610, 600, 1220, 56); c.set_source_rgb(0.07, 0.11, 0.17); c.fill()
    text(c, '2:13 AM', 0, -520, 44, (0.7, 0.78, 0.86), bold=False)
    text(c, 'Incoming call...', 0, -400, 50, (0.7, 0.78, 0.86), bold=False)
    for k in range(3):
        r = 150 + ((t * 90 + k * 60) % 180)
        c.arc(0, -170, r, 0, 7); c.set_source_rgba(0.5, 0.75, 1, 0.25 * (1 - (r - 150) / 180)); c.set_line_width(5); c.stroke()
    c.arc(0, -170, 150, 0, 7); c.set_source_rgb(0.12, 0.17, 0.25); c.fill()
    char(c, 0, -180, 1.15, body=False, opn=1.0)
    a = min(1, max(0, (t - 1.9) / 0.3))
    text(c, 'ARJUN', 0, 120, 110, (1, 1, 1))
    text(c, '(aapka apna number)', 0, 200, 46, YEL, a=a)
    for sx, col in ((-150, (0.85, 0.22, 0.2)), (150, (0.2, 0.75, 0.4))):
        r = 78 + (6 * math.sin(t * 8) if sx > 0 else 0)
        c.arc(sx, 345, r * 0.8, 0, 7); c.set_source_rgb(*col); c.fill()


def s3(c, t):
    z = 1 + 0.06 * t / 6.5
    c.translate(W / 2, 900); c.scale(z, z); c.translate(-W / 2, -900)
    room_bg(c)
    rr(c, -40, 760, 200, 700, 30); fill_stroke(c, (0.2, 0.15, 0.12), 9)
    shock = t > 3.9
    sh = 3 * math.sin(t * 60) if shock else 0
    glow(c, 760, 940, 520, (0.55, 0.8, 1.0), 0.3)
    char(c, 540 + sh, 940, 2.6, look=(0.9, 0) if not shock else (0, 0), opn=1.0 if not shock else 1.25,
         mouth='o' if shock else 'flat', pupil=9 if not shock else 5)
    # hand + phone at ear
    c.save(); c.translate(800 + sh, 960); c.rotate(0.12)
    rr(c, -40, -150, 90, 290, 20); fill_stroke(c, (0.05, 0.05, 0.06), 8)
    c.arc(10, 80, 58, 0, 7); fill_stroke(c, SKIN, 8); c.restore()
    if t > 3.9:
        for k in range(3):
            r = 60 + ((t * 140 + k * 70) % 210)
            c.arc(880, 900, r, -0.7, 0.7); c.set_source_rgba(1, 0.86, 0.2, 0.7 * (1 - (r - 60) / 210)); c.set_line_width(9); c.stroke()
    rr(c, -20, 1500, W + 40, 500, 60); fill_stroke(c, (0.16, 0.26, 0.3), 9)


KNOCKS = (1.3, 1.75, 2.2)


def s4(c, t):
    vgrad(c, (0.07, 0.06, 0.07), (0.02, 0.02, 0.03))
    k = min((abs(t - kt) for kt in KNOCKS))
    hit = max(0, 1 - k / 0.18)
    c.translate(10 * hit * math.sin(t * 90), 0)
    z = 1 + 0.07 * t / 5.5
    c.translate(W / 2, 1000); c.scale(z, z); c.translate(-W / 2, -1000)
    c.rectangle(0, 1560, W, 400); c.set_source_rgb(0.04, 0.035, 0.04); c.fill()
    rr(c, 250, 380, 580, 1190, 8); fill_stroke(c, (0.1, 0.08, 0.07), 14)         # frame
    rr(c, 285, 415, 510, 1150, 4); fill_stroke(c, (0.24, 0.16, 0.12), 8)         # door
    for yy in (480, 1010):
        rr(c, 345, yy, 390, 450, 6); c.set_source_rgba(0, 0, 0, 0.22); c.fill()
    c.arc(730, 1010, 24, 0, 7); fill_stroke(c, (0.75, 0.62, 0.3), 6)
    # light under door with two feet shadows
    glow(c, 540, 1580, 520, (1.0, 0.8, 0.45), 0.35)
    c.rectangle(290, 1560, 500, 12); c.set_source_rgb(1, 0.85, 0.55); c.fill()
    a = min(1, max(0, (t - 0.5) / 0.5))
    for fx in (455, 575):
        c.rectangle(fx, 1558, 70, 16); c.set_source_rgba(0, 0, 0, a); c.fill()
    for i, kt in enumerate(KNOCKS):
        if 0 <= t - kt < 0.4:
            p = (t - kt) / 0.4
            x, y = (300, 820, 560)[i], (700, 560, 900)[i]
            c.save(); c.translate(x, y); c.rotate((-0.2, 0.15, -0.05)[i]); c.scale(1 + 0.3 * p, 1 + 0.3 * p)
            text(c, 'THAK!', 0, 0, 120, (0.9, 0.15, 0.12), a=1 - p * 0.6, stroke=14); c.restore()


def s5(c, t):
    room_bg(c, moon=False)
    z = 1 + 0.08 * t / 8
    c.translate(W / 2, 950); c.scale(z, z); c.translate(-W / 2, -950)
    pl = 0.5 + 0.5 * math.sin(t * 6)
    glow(c, 60, 1000, 600, (0.55, 0.8, 1.0), 0.22 + 0.1 * pl)       # phone side
    glow(c, 1040, 1000, 600, (1.0, 0.75, 0.4), 0.3 - 0.1 * pl)      # door side
    lx = math.sin(t * 2.4)
    lx = max(-1, min(1, lx * 2.5))
    char(c, 540 + 2 * math.sin(t * 50), 980, 2.3, look=(lx, 0), opn=1.25, mouth='o', pupil=5)
    # sweat drop
    yy = 760 + ((t * 120) % 240)
    c.arc(770, yy, 12, 0, 7); c.set_source_rgba(0.7, 0.85, 1, 0.8); c.fill()
    rr(c, -20, 1560, W + 40, 500, 60); fill_stroke(c, (0.16, 0.26, 0.3), 9)
    text(c, 'PHONE', 150, 620, 54, (0.6, 0.82, 1.0), a=0.85, stroke=10)
    text(c, 'DARWAZA', 900, 620, 54, (1.0, 0.8, 0.5), a=0.85, stroke=10)


def s6(c, t):
    c.set_source_rgb(0.015, 0.015, 0.02); c.paint()
    blink = 0.05 if (t % 2.2) > 2.05 else 1
    for sx in (-70, 70):
        c.save(); c.translate(540 + sx, 560); c.scale(1, 0.55 * blink); c.arc(0, 0, 34, 0, 7); c.restore()
        c.set_source_rgba(1, 0.86, 0.2, min(1, t / 0.6)); c.fill()
    a = lambda t0: min(1, max(0, (t - t0) / 0.4))
    text(c, 'TUM KISKI', 540, 900, 110, a=a(0.3))
    text(c, 'BAAT MAANTE?', 540, 1030, 110, YEL, a=a(0.3))
    text(c, 'Comment karo', 540, 1220, 64, (0.85, 0.85, 0.85), bold=False, a=a(1.6))
    text(c, 'Part 2 ke liye follow karo', 540, 1330, 56, (0.6, 0.6, 0.65), bold=False, a=a(2.1))


SCENES = [
    (5.0, s1, [(0.7, 'Raat ke 2:13 baje', False, 1.87), (3.1, 'mera phone baja.', False, 0.75)]),
    (4.2, s2, [(0.5, 'Screen par number tha...', False, 1.12), (1.9, 'mera apna.', False, 0.65)]),
    (6.5, s3, [(0.3, 'Maine call uthaya.', False, 0.89), (1.67, 'Udhar se meri hi awaaz aayi:', False, 1.77),
               (4.2, '"Darwaza mat kholna."', True, 1.45)]),
    (5.0, s4, [(0.3, 'Aur tabhi...', False, 0.64), (2.9, 'darwaze par dastak hui.', False, 1.32)]),
    (7.0, s5, [(0.3, 'Bahar se bhi meri hi awaaz thi:', False, 1.9), (3.0, '"Kholo! Phone par jo hai,', True, 1.45),
               (5.02, 'woh main nahi hoon."', True, 0.93)]),
    (4.0, s6, []),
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
                           '-c', 'copy', f'{OUT}/video_only.mp4'])
